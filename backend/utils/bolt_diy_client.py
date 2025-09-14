"""
Bolt.diy API Client
Integrates Bolt.diy AI coding assistant as an LLM provider.
"""

import os
import json
import asyncio
import aiohttp
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class BoltDiyResponse:
    """Response from Bolt.diy API"""
    content: str
    tokens_used: int
    processing_time: float
    success: bool
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = None

class BoltDiyClient:
    """Client for Bolt.diy API integration"""
    
    def __init__(self):
        self.api_url = os.getenv("BOLT_DIY_API_URL", "http://localhost:8001")
        self.api_key = os.getenv("BOLT_DIY_API_KEY", "")
        self.timeout = int(os.getenv("BOLT_DIY_TIMEOUT", "30"))
        
        # Bolt.diy specific configuration
        self.models = {
            "bolt-gpt-4": {
                "name": "Bolt GPT-4",
                "description": "GPT-4 optimized for code generation via Bolt.diy",
                "max_tokens": 4096,
                "context_length": 8192,
                "cost_per_input_token": 0.00003,
                "cost_per_output_token": 0.00006,
                "capabilities": ["code_generation", "debugging", "refactoring", "documentation"]
            },
            "bolt-claude-3": {
                "name": "Bolt Claude 3",
                "description": "Claude 3 optimized for development workflows via Bolt.diy",
                "max_tokens": 4096,
                "context_length": 200000,
                "cost_per_input_token": 0.000015,
                "cost_per_output_token": 0.000075,
                "capabilities": ["code_generation", "architecture", "code_review", "testing"]
            },
            "bolt-codellama": {
                "name": "Bolt CodeLlama",
                "description": "CodeLlama specialized for coding tasks via Bolt.diy",
                "max_tokens": 2048,
                "context_length": 16384,
                "cost_per_input_token": 0.000001,
                "cost_per_output_token": 0.000001,
                "capabilities": ["code_completion", "code_explanation", "bug_fixing"]
            }
        }
        
        if not self.api_url.startswith('http'):
            self.api_url = f"http://{self.api_url}"
        
        logger.info(f"Bolt.diy client initialized for {self.api_url}")

    async def health_check(self) -> bool:
        """Check if Bolt.diy service is available"""
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
                async with session.get(f"{self.api_url}/health") as response:
                    return response.status == 200
        except Exception as e:
            logger.warning(f"Bolt.diy health check failed: {e}")
            return False

    async def generate_code(
        self,
        prompt: str,
        model: str = "bolt-gpt-4",
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        language: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> BoltDiyResponse:
        """Generate code using Bolt.diy API"""
        
        model_config = self.models.get(model, self.models["bolt-gpt-4"])
        max_tokens = max_tokens or model_config["max_tokens"]
        
        payload = {
            "prompt": prompt,
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
            "options": {
                "language": language,
                "context": context or {},
                "capabilities": model_config.get("capabilities", [])
            }
        }
        
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "AI-Orchestrator/1.0"
        }
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as session:
                async with session.post(
                    f"{self.api_url}/api/generate",
                    json=payload,
                    headers=headers
                ) as response:
                    
                    if response.status != 200:
                        error_text = await response.text()
                        return BoltDiyResponse(
                            content="",
                            tokens_used=0,
                            processing_time=0.0,
                            success=False,
                            error_message=f"Bolt.diy API error ({response.status}): {error_text}"
                        )
                    
                    response_data = await response.json()
                    
                    return BoltDiyResponse(
                        content=response_data.get("content", ""),
                        tokens_used=response_data.get("tokens_used", 0),
                        processing_time=response_data.get("processing_time", 0.0),
                        success=True,
                        metadata=response_data.get("metadata", {})
                    )
                    
        except asyncio.TimeoutError:
            return BoltDiyResponse(
                content="",
                tokens_used=0,
                processing_time=0.0,
                success=False,
                error_message="Bolt.diy API timeout"
            )
        except Exception as e:
            logger.error(f"Bolt.diy API error: {e}")
            return BoltDiyResponse(
                content="",
                tokens_used=0,
                processing_time=0.0,
                success=False,
                error_message=str(e)
            )

    async def create_project(
        self,
        description: str,
        technology_stack: List[str],
        project_type: str = "web_app"
    ) -> BoltDiyResponse:
        """Create a new project using Bolt.diy"""
        
        payload = {
            "description": description,
            "technology_stack": technology_stack,
            "project_type": project_type,
            "options": {
                "generate_structure": True,
                "include_tests": True,
                "include_docs": True
            }
        }
        
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "AI-Orchestrator/1.0"
        }
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        try:
            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout * 2)  # Longer timeout for project creation
            ) as session:
                async with session.post(
                    f"{self.api_url}/api/projects/create",
                    json=payload,
                    headers=headers
                ) as response:
                    
                    if response.status != 200:
                        error_text = await response.text()
                        return BoltDiyResponse(
                            content="",
                            tokens_used=0,
                            processing_time=0.0,
                            success=False,
                            error_message=f"Bolt.diy project creation error ({response.status}): {error_text}"
                        )
                    
                    response_data = await response.json()
                    
                    return BoltDiyResponse(
                        content=response_data.get("project_structure", ""),
                        tokens_used=response_data.get("tokens_used", 0),
                        processing_time=response_data.get("processing_time", 0.0),
                        success=True,
                        metadata={
                            "project_id": response_data.get("project_id"),
                            "files_created": response_data.get("files_created", []),
                            "project_url": response_data.get("project_url")
                        }
                    )
                    
        except Exception as e:
            logger.error(f"Bolt.diy project creation error: {e}")
            return BoltDiyResponse(
                content="",
                tokens_used=0,
                processing_time=0.0,
                success=False,
                error_message=str(e)
            )

    async def get_models(self) -> List[Dict[str, Any]]:
        """Get available Bolt.diy models"""
        models = []
        for model_id, config in self.models.items():
            models.append({
                "id": f"bolt-{model_id}",
                "name": config["name"],
                "description": config["description"],
                "provider": "bolt_diy",
                "max_tokens": config["max_tokens"],
                "context_length": config["context_length"],
                "cost_per_input_token": config["cost_per_input_token"],
                "cost_per_output_token": config["cost_per_output_token"],
                "capabilities": config.get("capabilities", [])
            })
        return models

    async def estimate_tokens(self, text: str) -> int:
        """Estimate token count for text (rough approximation)"""
        # Simple estimation: ~4 characters per token
        return len(text) // 4

    def calculate_cost(self, input_tokens: int, output_tokens: int, model: str) -> float:
        """Calculate estimated cost for token usage"""
        model_config = self.models.get(model, self.models["bolt-gpt-4"])
        input_cost = input_tokens * model_config["cost_per_input_token"]
        output_cost = output_tokens * model_config["cost_per_output_token"]
        return input_cost + output_cost

# Global instance
bolt_diy_client = BoltDiyClient()
