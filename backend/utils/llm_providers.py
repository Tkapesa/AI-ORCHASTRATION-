"""
LLM Providers Module
Handles multiple LLM providers with token cost awareness and model selection.
"""

import os
import json
import asyncio
import aiohttp
import logging
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import tiktoken
import openai
import requests
from huggingface_hub import InferenceClient
from .bolt_diy_client import bolt_diy_client, BoltDiyResponse

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMProvider(Enum):
    """Supported LLM providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    HUGGINGFACE = "huggingface"
    LOCAL = "local"
    MISTRAL = "mistral"
    OLLAMA = "ollama"
    BOLT_DIY = "bolt_diy"

@dataclass
class TokenInfo:
    """Token usage and cost information"""
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: float
    model_limits: Dict[str, int]
    cost_per_input_token: float
    cost_per_output_token: float

@dataclass
class LLMResponse:
    """Standardized LLM response with metadata"""
    content: str
    provider: str
    model: str
    token_info: TokenInfo
    processing_time: float
    success: bool
    error_message: Optional[str] = None

class LLMModelConfig:
    """Configuration for different LLM models"""
    
    MODELS = {
        # OpenAI Models
        "openai-gpt-4": {
            "provider": LLMProvider.OPENAI,
            "model_name": "gpt-4",
            "max_tokens": 8192,
            "context_length": 8192,
            "cost_per_input_token": 0.00003,
            "cost_per_output_token": 0.00006,
            "description": "GPT-4 - Most capable model"
        },
        "openai-gpt-4-turbo": {
            "provider": LLMProvider.OPENAI,
            "model_name": "gpt-4-turbo-preview",
            "max_tokens": 4096,
            "context_length": 128000,
            "cost_per_input_token": 0.00001,
            "cost_per_output_token": 0.00003,
            "description": "GPT-4 Turbo - Faster and more cost effective"
        },
        "openai-gpt-3.5-turbo": {
            "provider": LLMProvider.OPENAI,
            "model_name": "gpt-3.5-turbo",
            "max_tokens": 4096,
            "context_length": 16385,
            "cost_per_input_token": 0.0000015,
            "cost_per_output_token": 0.000002,
            "description": "GPT-3.5 Turbo - Fast and cost effective"
        },
        
        # Anthropic Models
        "anthropic-claude-3-opus": {
            "provider": LLMProvider.ANTHROPIC,
            "model_name": "claude-3-opus-20240229",
            "max_tokens": 4096,
            "context_length": 200000,
            "cost_per_input_token": 0.000015,
            "cost_per_output_token": 0.000075,
            "description": "Claude 3 Opus - Most capable Anthropic model"
        },
        "anthropic-claude-3-sonnet": {
            "provider": LLMProvider.ANTHROPIC,
            "model_name": "claude-3-sonnet-20240229",
            "max_tokens": 4096,
            "context_length": 200000,
            "cost_per_input_token": 0.000003,
            "cost_per_output_token": 0.000015,
            "description": "Claude 3 Sonnet - Balanced performance and cost"
        },
        
        # HuggingFace Models
        "hf-mistral-7b": {
            "provider": LLMProvider.HUGGINGFACE,
            "model_name": "mistralai/Mistral-7B-Instruct-v0.1",
            "max_tokens": 2048,
            "context_length": 8192,
            "cost_per_input_token": 0.000001,
            "cost_per_output_token": 0.000001,
            "description": "Mistral 7B - Open source instruction model"
        },
        "hf-llama2-7b": {
            "provider": LLMProvider.HUGGINGFACE,
            "model_name": "meta-llama/Llama-2-7b-chat-hf",
            "max_tokens": 2048,
            "context_length": 4096,
            "cost_per_input_token": 0.000001,
            "cost_per_output_token": 0.000001,
            "description": "Llama 2 7B Chat - Meta's open source model"
        },
        "hf-codellama-7b": {
            "provider": LLMProvider.HUGGINGFACE,
            "model_name": "codellama/CodeLlama-7b-Instruct-hf",
            "max_tokens": 2048,
            "context_length": 16384,
            "cost_per_input_token": 0.000001,
            "cost_per_output_token": 0.000001,
            "description": "Code Llama 7B - Specialized for code generation"
        },
        
        # Local/Ollama Models
        "local-llama2": {
            "provider": LLMProvider.LOCAL,
            "model_name": "llama2",
            "max_tokens": 2048,
            "context_length": 4096,
            "cost_per_input_token": 0.0,
            "cost_per_output_token": 0.0,
            "description": "Local Llama 2 - Self-hosted model"
        },
        "local-mistral": {
            "provider": LLMProvider.LOCAL,
            "model_name": "mistral",
            "max_tokens": 2048,
            "context_length": 8192,
            "cost_per_input_token": 0.0,
            "cost_per_output_token": 0.0,
            "description": "Local Mistral - Self-hosted model"
        },
        
        # Bolt.diy Models
        "bolt-gpt-4": {
            "provider": LLMProvider.BOLT_DIY,
            "model_name": "bolt-gpt-4",
            "max_tokens": 4096,
            "context_length": 8192,
            "cost_per_input_token": 0.00003,
            "cost_per_output_token": 0.00006,
            "description": "GPT-4 optimized for code generation via Bolt.diy"
        },
        "bolt-claude-3": {
            "provider": LLMProvider.BOLT_DIY,
            "model_name": "bolt-claude-3",
            "max_tokens": 4096,
            "context_length": 200000,
            "cost_per_input_token": 0.000015,
            "cost_per_output_token": 0.000075,
            "description": "Claude 3 optimized for development workflows via Bolt.diy"
        },
        "bolt-codellama": {
            "provider": LLMProvider.BOLT_DIY,
            "model_name": "bolt-codellama",
            "max_tokens": 2048,
            "context_length": 16384,
            "cost_per_input_token": 0.000001,
            "cost_per_output_token": 0.000001,
            "description": "CodeLlama specialized for coding tasks via Bolt.diy"
        }
    }

    @classmethod
    def get_model_config(cls, model_id: str) -> Optional[Dict]:
        """Get configuration for a specific model"""
        return cls.MODELS.get(model_id)
    
    @classmethod
    async def get_available_models(self) -> List[Dict[str, Any]]:
        """Get list of available models with their configurations"""
        models = []
        for model_id, config in LLMModelConfig.MODELS.items():
            models.append({
                "id": model_id,
                "name": config["model_name"],
                "provider": config["provider"].value,
                "description": config["description"],
                "max_tokens": config["max_tokens"],
                "context_length": config["context_length"],
                "cost_per_input_token": config["cost_per_input_token"],
                "cost_per_output_token": config["cost_per_output_token"]
            })
        return models
    
    @classmethod
    def get_models_by_provider(cls, provider: LLMProvider) -> List[str]:
        """Get models for a specific provider"""
        return [
            model_id for model_id, config in cls.MODELS.items()
            if config["provider"] == provider
        ]

class TokenCounter:
    """Token counting utilities"""
    
    @staticmethod
    def count_tokens(text: str, model: str = "gpt-3.5-turbo") -> int:
        """Count tokens in text using tiktoken"""
        try:
            # Map model names to tiktoken encodings
            encoding_map = {
                "gpt-4": "cl100k_base",
                "gpt-4-turbo-preview": "cl100k_base",
                "gpt-3.5-turbo": "cl100k_base",
                "claude-3-opus-20240229": "cl100k_base",  # Approximate
                "claude-3-sonnet-20240229": "cl100k_base",  # Approximate
            }
            
            encoding_name = encoding_map.get(model, "cl100k_base")
            encoding = tiktoken.get_encoding(encoding_name)
            return len(encoding.encode(text))
        except Exception as e:
            logger.warning(f"Token counting failed: {e}. Using character approximation.")
            # Fallback: rough approximation (4 chars per token)
            return len(text) // 4

    @staticmethod
    def calculate_cost(input_tokens: int, output_tokens: int, model_config: Dict) -> float:
        """Calculate estimated cost based on token usage"""
        input_cost = input_tokens * model_config["cost_per_input_token"]
        output_cost = output_tokens * model_config["cost_per_output_token"]
        return input_cost + output_cost

class LLMManager:
    """Main LLM manager for handling multiple providers"""
    
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        self.hf_client = None
        self._setup_clients()
    
    def _setup_clients(self):
        """Initialize API clients with environment variables"""
        # OpenAI
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            try:
                from openai import OpenAI
                self.openai_client = OpenAI(api_key=openai_key)
                logger.info("OpenAI client initialized")
            except ImportError:
                logger.warning("OpenAI library not installed")
        
        # Anthropic
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        if anthropic_key:
            try:
                import anthropic
                self.anthropic_client = anthropic.Anthropic(api_key=anthropic_key)
                logger.info("Anthropic client initialized")
            except ImportError:
                logger.warning("Anthropic library not installed")
        
        # HuggingFace
        hf_token = os.getenv("HUGGINGFACE_API_TOKEN")
        if hf_token:
            self.hf_client = InferenceClient(token=hf_token)
            logger.info("HuggingFace client initialized")
        
        # Bolt.diy client is initialized globally
        logger.info("Bolt.diy client available")

    async def generate_response(
        self, 
        message: str, 
        model_id: str = "openai-gpt-3.5-turbo",
        max_tokens: Optional[int] = None,
        temperature: float = 0.7
    ) -> LLMResponse:
        """Generate response from specified LLM"""
        import time
        start_time = time.time()
        
        model_config = LLMModelConfig.get_model_config(model_id)
        if not model_config:
            return LLMResponse(
                content="",
                provider="unknown",
                model=model_id,
                token_info=TokenInfo(0, 0, 0, 0.0, {}, 0.0, 0.0),
                processing_time=0.0,
                success=False,
                error_message=f"Unknown model: {model_id}"
            )
        
        provider = model_config["provider"]
        
        try:
            if provider == LLMProvider.OPENAI:
                response = await self._call_openai(message, model_config, max_tokens, temperature)
            elif provider == LLMProvider.ANTHROPIC:
                response = await self._call_anthropic(message, model_config, max_tokens, temperature)
            elif provider == LLMProvider.HUGGINGFACE:
                response = await self._call_huggingface(message, model_config, max_tokens, temperature)
            elif provider == LLMProvider.LOCAL:
                response = await self._call_local(message, model_config, max_tokens, temperature)
            elif provider == LLMProvider.BOLT_DIY:
                response = await self._call_bolt_diy(message, model_config, max_tokens, temperature)
            else:
                raise ValueError(f"Unsupported provider: {provider}")
            
            response.processing_time = time.time() - start_time
            
            # Track metrics
            try:
                from .metrics_collector import metrics_collector
                metrics_collector.update_model_metrics(
                    model_name=model_config["model_name"],
                    provider=provider.value,
                    tokens=response.token_info.total_tokens,
                    cost=response.token_info.estimated_cost,
                    response_time=response.processing_time
                )
            except Exception as e:
                logger.warning(f"Failed to update metrics: {e}")
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response with {model_id}: {e}")
            return LLMResponse(
                content="",
                provider=provider.value,
                model=model_id,
                token_info=TokenInfo(0, 0, 0, 0.0, {}, 0.0, 0.0),
                processing_time=time.time() - start_time,
                success=False,
                error_message=str(e)
            )

    async def _call_openai(self, message: str, model_config: Dict, max_tokens: Optional[int], temperature: float) -> LLMResponse:
        """Call OpenAI API"""
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized. Set OPENAI_API_KEY environment variable.")
        
        max_tokens = max_tokens or model_config["max_tokens"]
        
        response = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: self.openai_client.chat.completions.create(
                model=model_config["model_name"],
                messages=[{"role": "user", "content": message}],
                max_tokens=max_tokens,
                temperature=temperature
            )
        )
        
        content = response.choices[0].message.content
        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens
        total_tokens = response.usage.total_tokens
        
        estimated_cost = TokenCounter.calculate_cost(input_tokens, output_tokens, model_config)
        
        token_info = TokenInfo(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            estimated_cost=estimated_cost,
            model_limits={
                "max_tokens": model_config["max_tokens"],
                "context_length": model_config["context_length"]
            },
            cost_per_input_token=model_config["cost_per_input_token"],
            cost_per_output_token=model_config["cost_per_output_token"]
        )
        
        return LLMResponse(
            content=content,
            provider=LLMProvider.OPENAI.value,
            model=model_config["model_name"],
            token_info=token_info,
            processing_time=0.0,
            success=True
        )

    async def _call_anthropic(self, message: str, model_config: Dict, max_tokens: Optional[int], temperature: float) -> LLMResponse:
        """Call Anthropic API"""
        if not self.anthropic_client:
            raise ValueError("Anthropic client not initialized. Set ANTHROPIC_API_KEY environment variable.")
        
        max_tokens = max_tokens or model_config["max_tokens"]
        
        response = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: self.anthropic_client.messages.create(
                model=model_config["model_name"],
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": message}]
            )
        )
        
        content = response.content[0].text
        input_tokens = response.usage.input_tokens
        output_tokens = response.usage.output_tokens
        total_tokens = input_tokens + output_tokens
        
        estimated_cost = TokenCounter.calculate_cost(input_tokens, output_tokens, model_config)
        
        token_info = TokenInfo(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            estimated_cost=estimated_cost,
            model_limits={
                "max_tokens": model_config["max_tokens"],
                "context_length": model_config["context_length"]
            },
            cost_per_input_token=model_config["cost_per_input_token"],
            cost_per_output_token=model_config["cost_per_output_token"]
        )
        
        return LLMResponse(
            content=content,
            provider=LLMProvider.ANTHROPIC.value,
            model=model_config["model_name"],
            token_info=token_info,
            processing_time=0.0,
            success=True
        )

    async def _call_huggingface(self, message: str, model_config: Dict, max_tokens: Optional[int], temperature: float) -> LLMResponse:
        """Call HuggingFace Inference API"""
        if not self.hf_client:
            raise ValueError("HuggingFace client not initialized. Set HUGGINGFACE_API_TOKEN environment variable.")
        
        max_tokens = max_tokens or model_config["max_tokens"]
        
        # Format the message for instruction models
        formatted_message = f"[INST] {message} [/INST]"
        
        response = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: self.hf_client.text_generation(
                formatted_message,
                model=model_config["model_name"],
                max_new_tokens=max_tokens,
                temperature=temperature,
                return_full_text=False
            )
        )
        
        content = response if isinstance(response, str) else response.get('generated_text', '')
        
        # Estimate tokens (HF doesn't always return usage)
        input_tokens = TokenCounter.count_tokens(message)
        output_tokens = TokenCounter.count_tokens(content)
        total_tokens = input_tokens + output_tokens
        
        estimated_cost = TokenCounter.calculate_cost(input_tokens, output_tokens, model_config)
        
        token_info = TokenInfo(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            estimated_cost=estimated_cost,
            model_limits={
                "max_tokens": model_config["max_tokens"],
                "context_length": model_config["context_length"]
            },
            cost_per_input_token=model_config["cost_per_input_token"],
            cost_per_output_token=model_config["cost_per_output_token"]
        )
        
        return LLMResponse(
            content=content,
            provider=LLMProvider.HUGGINGFACE.value,
            model=model_config["model_name"],
            token_info=token_info,
            processing_time=0.0,
            success=True
        )

    async def _call_local(self, message: str, model_config: Dict, max_tokens: Optional[int], temperature: float) -> LLMResponse:
        """Call local Ollama API"""
        max_tokens = max_tokens or model_config["max_tokens"]
        
        # Ollama API endpoint
        ollama_url = os.getenv("OLLAMA_API_URL", "http://localhost:11434")
        
        payload = {
            "model": model_config["model_name"],
            "prompt": message,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature
            }
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{ollama_url}/api/generate", json=payload) as resp:
                if resp.status != 200:
                    raise ValueError(f"Ollama API error: {resp.status}")
                
                response_data = await resp.json()
                content = response_data.get("response", "")
        
        # Estimate tokens for local models
        input_tokens = TokenCounter.count_tokens(message)
        output_tokens = TokenCounter.count_tokens(content)
        total_tokens = input_tokens + output_tokens
        
        token_info = TokenInfo(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            estimated_cost=0.0,  # Local models are free
            model_limits={
                "max_tokens": model_config["max_tokens"],
                "context_length": model_config["context_length"]
            },
            cost_per_input_token=0.0,
            cost_per_output_token=0.0
        )
        
        return LLMResponse(
            content=content,
            provider=LLMProvider.LOCAL.value,
            model=model_config["model_name"],
            token_info=token_info,
            processing_time=0.0,
            success=True
        )

    async def _call_bolt_diy(self, message: str, model_config: Dict, max_tokens: Optional[int], temperature: float) -> LLMResponse:
        """Call Bolt.diy API"""
        max_tokens = max_tokens or model_config["max_tokens"]
        
        # Check if Bolt.diy service is available
        if not await bolt_diy_client.health_check():
            raise ValueError("Bolt.diy service is not available. Please ensure it's running and accessible.")
        
        # Determine if this is a code-related request
        code_keywords = ["code", "function", "class", "implement", "debug", "fix", "create", "build", "develop"]
        is_code_request = any(keyword in message.lower() for keyword in code_keywords)
        
        if is_code_request:
            # Use generate_code for code-specific requests
            bolt_response = await bolt_diy_client.generate_code(
                prompt=message,
                model=model_config["model_name"],
                max_tokens=max_tokens,
                temperature=temperature
            )
        else:
            # Use general generation for other requests
            bolt_response = await bolt_diy_client.generate_code(
                prompt=message,
                model=model_config["model_name"],
                max_tokens=max_tokens,
                temperature=temperature,
                context={"type": "general"}
            )
        
        if not bolt_response.success:
            raise ValueError(bolt_response.error_message or "Bolt.diy API call failed")
        
        # Estimate input tokens
        input_tokens = await bolt_diy_client.estimate_tokens(message)
        output_tokens = bolt_response.tokens_used or await bolt_diy_client.estimate_tokens(bolt_response.content)
        total_tokens = input_tokens + output_tokens
        
        estimated_cost = bolt_diy_client.calculate_cost(input_tokens, output_tokens, model_config["model_name"])
        
        token_info = TokenInfo(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            estimated_cost=estimated_cost,
            model_limits={
                "max_tokens": model_config["max_tokens"],
                "context_length": model_config["context_length"]
            },
            cost_per_input_token=model_config["cost_per_input_token"],
            cost_per_output_token=model_config["cost_per_output_token"]
        )
        
        return LLMResponse(
            content=bolt_response.content,
            provider=LLMProvider.BOLT_DIY.value,
            model=model_config["model_name"],
            token_info=token_info,
            processing_time=bolt_response.processing_time,
            success=True
        )

# Global LLM manager instance
llm_manager = LLMManager()
