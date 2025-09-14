#!/usr/bin/env python3
"""
AI Models Service - GPU-Enabled Local Model Inference
Provides local AI model inference capabilities with GPU acceleration
"""

import os
import json
import asyncio
import logging
from typing import Optional, Dict, Any, List
from contextlib import asynccontextmanager

import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    AutoConfig,
    pipeline
)
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global model cache
model_cache = {}
device = "cuda" if torch.cuda.is_available() else "cpu"

class ChatRequest(BaseModel):
    model: str
    messages: List[Dict[str, str]]
    temperature: float = 0.7
    max_tokens: int = 1000
    stream: bool = False

class ModelInfo(BaseModel):
    name: str
    size: str
    loaded: bool
    device: str
    memory_usage: Optional[float] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    logger.info(f"🚀 AI Models Service starting on device: {device}")
    
    # Load default models on startup
    await load_default_models()
    
    yield
    
    # Cleanup on shutdown
    logger.info("🛑 AI Models Service shutting down")
    clear_model_cache()

app = FastAPI(
    title="AI Models Service",
    description="GPU-enabled local AI model inference",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    gpu_available = torch.cuda.is_available()
    gpu_count = torch.cuda.device_count() if gpu_available else 0
    
    return {
        "status": "healthy",
        "device": device,
        "gpu_available": gpu_available,
        "gpu_count": gpu_count,
        "loaded_models": len(model_cache),
        "memory_usage": get_memory_usage() if gpu_available else None
    }

@app.get("/models", response_model=List[ModelInfo])
async def list_models():
    """List available and loaded models"""
    models = []
    
    # Default available models
    available_models = [
        {"name": "microsoft/DialoGPT-medium", "size": "355M"},
        {"name": "microsoft/DialoGPT-large", "size": "774M"},
        {"name": "distilgpt2", "size": "82M"},
        {"name": "gpt2", "size": "124M"},
        {"name": "facebook/blenderbot-400M-distill", "size": "400M"},
    ]
    
    for model_info in available_models:
        model_name = model_info["name"]
        loaded = model_name in model_cache
        
        models.append(ModelInfo(
            name=model_name,
            size=model_info["size"],
            loaded=loaded,
            device=device,
            memory_usage=get_model_memory_usage(model_name) if loaded else None
        ))
    
    return models

@app.post("/models/{model_name}/load")
async def load_model(model_name: str, background_tasks: BackgroundTasks):
    """Load a model into memory"""
    if model_name in model_cache:
        return {"status": "already_loaded", "model": model_name}
    
    # Add loading task to background
    background_tasks.add_task(load_model_background, model_name)
    
    return {"status": "loading", "model": model_name}

@app.delete("/models/{model_name}")
async def unload_model(model_name: str):
    """Unload a model from memory"""
    if model_name not in model_cache:
        raise HTTPException(status_code=404, detail="Model not loaded")
    
    del model_cache[model_name]
    
    # Force garbage collection
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    
    return {"status": "unloaded", "model": model_name}

@app.post("/chat/completions")
async def chat_completions(request: ChatRequest):
    """Generate chat completions using local models"""
    model_name = request.model
    
    if model_name not in model_cache:
        # Try to load model if not in cache
        await load_model_background(model_name)
        if model_name not in model_cache:
            raise HTTPException(status_code=404, detail=f"Model {model_name} not available")
    
    try:
        # Get model and tokenizer from cache
        model_data = model_cache[model_name]
        tokenizer = model_data["tokenizer"]
        model = model_data["model"]
        
        # Format messages for the model
        conversation = format_messages(request.messages)
        
        # Generate response
        inputs = tokenizer.encode(conversation, return_tensors="pt").to(device)
        
        with torch.no_grad():
            outputs = model.generate(
                inputs,
                max_new_tokens=request.max_tokens,
                temperature=request.temperature,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id,
                attention_mask=torch.ones_like(inputs)
            )
        
        # Decode response
        response = tokenizer.decode(outputs[0][inputs.shape[1]:], skip_special_tokens=True)
        
        return {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": response.strip()
                },
                "finish_reason": "stop"
            }],
            "model": model_name,
            "usage": {
                "prompt_tokens": inputs.shape[1],
                "completion_tokens": outputs.shape[1] - inputs.shape[1],
                "total_tokens": outputs.shape[1]
            }
        }
        
    except Exception as e:
        logger.error(f"Error generating response: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Generation error: {str(e)}")

@app.get("/system/status")
async def system_status():
    """Get detailed system status"""
    status = {
        "device": device,
        "cuda_available": torch.cuda.is_available(),
        "loaded_models": list(model_cache.keys()),
        "system_memory": get_system_memory_info(),
    }
    
    if torch.cuda.is_available():
        status.update({
            "gpu_count": torch.cuda.device_count(),
            "gpu_memory": get_gpu_memory_info(),
            "gpu_utilization": get_gpu_utilization()
        })
    
    return status

# Helper functions

async def load_default_models():
    """Load default models on startup"""
    default_models = ["distilgpt2"]  # Lightweight model for testing
    
    for model_name in default_models:
        try:
            await load_model_background(model_name)
            logger.info(f"✅ Loaded default model: {model_name}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to load default model {model_name}: {str(e)}")

async def load_model_background(model_name: str):
    """Load model in background"""
    try:
        logger.info(f"🔄 Loading model: {model_name}")
        
        # Load tokenizer
        tokenizer = AutoTokenizer.from_pretrained(
            model_name, 
            cache_dir="/app/cache/transformers"
        )
        
        # Set pad token if not present
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        
        # Load model
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            cache_dir="/app/cache/transformers",
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            device_map="auto" if device == "cuda" else None,
            low_cpu_mem_usage=True
        )
        
        # Move to device if not using device_map
        if device == "cuda" and model.device.type != "cuda":
            model = model.to(device)
        
        # Cache the model
        model_cache[model_name] = {
            "model": model,
            "tokenizer": tokenizer,
            "loaded_at": asyncio.get_event_loop().time()
        }
        
        logger.info(f"✅ Successfully loaded model: {model_name}")
        
    except Exception as e:
        logger.error(f"❌ Failed to load model {model_name}: {str(e)}")
        raise

def format_messages(messages: List[Dict[str, str]]) -> str:
    """Format chat messages for the model"""
    conversation = ""
    for message in messages:
        role = message.get("role", "user")
        content = message.get("content", "")
        
        if role == "user":
            conversation += f"User: {content}\n"
        elif role == "assistant":
            conversation += f"Assistant: {content}\n"
        elif role == "system":
            conversation = f"System: {content}\n" + conversation
    
    conversation += "Assistant:"
    return conversation

def clear_model_cache():
    """Clear all models from cache"""
    global model_cache
    model_cache.clear()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

def get_memory_usage() -> Optional[Dict[str, float]]:
    """Get GPU memory usage"""
    if not torch.cuda.is_available():
        return None
    
    allocated = torch.cuda.memory_allocated(0) / 1024**3  # GB
    cached = torch.cuda.memory_reserved(0) / 1024**3     # GB
    
    return {
        "allocated_gb": round(allocated, 2),
        "cached_gb": round(cached, 2)
    }

def get_model_memory_usage(model_name: str) -> Optional[float]:
    """Get memory usage for a specific model"""
    if model_name not in model_cache or not torch.cuda.is_available():
        return None
    
    # Approximate calculation - actual usage may vary
    model = model_cache[model_name]["model"]
    param_count = sum(p.numel() for p in model.parameters())
    bytes_per_param = 2 if model.dtype == torch.float16 else 4
    model_size_gb = (param_count * bytes_per_param) / 1024**3
    
    return round(model_size_gb, 2)

def get_system_memory_info() -> Dict[str, Any]:
    """Get system memory information"""
    try:
        import psutil
        memory = psutil.virtual_memory()
        return {
            "total_gb": round(memory.total / 1024**3, 2),
            "available_gb": round(memory.available / 1024**3, 2),
            "used_percent": memory.percent
        }
    except ImportError:
        return {"error": "psutil not available"}

def get_gpu_memory_info() -> Dict[str, Any]:
    """Get GPU memory information"""
    if not torch.cuda.is_available():
        return {}
    
    gpu_info = {}
    for i in range(torch.cuda.device_count()):
        props = torch.cuda.get_device_properties(i)
        allocated = torch.cuda.memory_allocated(i) / 1024**3
        cached = torch.cuda.memory_reserved(i) / 1024**3
        total = props.total_memory / 1024**3
        
        gpu_info[f"gpu_{i}"] = {
            "name": props.name,
            "total_gb": round(total, 2),
            "allocated_gb": round(allocated, 2),
            "cached_gb": round(cached, 2),
            "free_gb": round(total - cached, 2)
        }
    
    return gpu_info

def get_gpu_utilization() -> Dict[str, Any]:
    """Get GPU utilization (requires nvidia-ml-py if available)"""
    try:
        import pynvml
        pynvml.nvmlInit()
        
        utilization = {}
        for i in range(torch.cuda.device_count()):
            handle = pynvml.nvmlDeviceGetHandleByIndex(i)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            
            utilization[f"gpu_{i}"] = {
                "gpu_percent": util.gpu,
                "memory_percent": util.memory,
                "temperature_c": temp
            }
        
        return utilization
        
    except ImportError:
        return {"error": "pynvml not available"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    logger.info(f"🚀 Starting AI Models Service on {host}:{port}")
    logger.info(f"🔧 Device: {device}")
    logger.info(f"🖥️ CUDA Available: {torch.cuda.is_available()}")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        log_level="info",
        reload=False
    )
