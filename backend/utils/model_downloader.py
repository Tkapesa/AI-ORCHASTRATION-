"""
HuggingFace Model Auto-Downloader
Handles automated model downloading with user approval workflow
"""

import os
import json
import asyncio
import aiofiles
import aiohttp
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import hashlib
from huggingface_hub import HfApi, snapshot_download, model_info
from huggingface_hub.utils import RepositoryNotFoundError, RevisionNotFoundError

class ModelDownloader:
    def __init__(self, models_dir: str = "./models"):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True)
        self.hf_api = HfApi()
        self.downloads_registry = self.models_dir / "downloads_registry.json"
        self.active_downloads = {}
        
    async def get_model_info(self, model_id: str) -> Dict[str, Any]:
        """Get comprehensive model information from HuggingFace"""
        try:
            # Get basic model info
            info = model_info(model_id)
            
            # Extract key information
            model_data = {
                "id": model_id,
                "name": info.modelId,
                "author": info.author,
                "downloads": info.downloads,
                "likes": info.likes,
                "tags": info.tags,
                "pipeline_tag": info.pipeline_tag,
                "library_name": info.library_name,
                "created_at": info.created_at.isoformat() if info.created_at else None,
                "last_modified": info.last_modified.isoformat() if info.last_modified else None,
                "private": info.private,
                "gated": getattr(info, 'gated', False),
                "disabled": getattr(info, 'disabled', False),
                "config": {},
                "files": [],
                "size_estimate": "Unknown"
            }
            
            # Get config if available
            try:
                if hasattr(info, 'config') and info.config:
                    model_data["config"] = info.config
            except:
                pass
                
            # Get file list and size estimates
            try:
                files = self.hf_api.list_repo_files(model_id)
                model_data["files"] = files[:20]  # Limit to first 20 files for display
                
                # Estimate size from key files
                key_files = [f for f in files if f.endswith(('.bin', '.safetensors', '.gguf', '.pt', '.pth'))]
                if key_files:
                    model_data["size_estimate"] = f"{len(key_files)} model files"
                else:
                    model_data["size_estimate"] = f"{len(files)} files"
                    
            except Exception as e:
                print(f"Warning: Could not get file list for {model_id}: {e}")
                
            return model_data
            
        except RepositoryNotFoundError:
            raise ValueError(f"Model '{model_id}' not found on HuggingFace Hub")
        except Exception as e:
            raise ValueError(f"Error fetching model info: {str(e)}")
    
    async def validate_model_for_download(self, model_id: str) -> Dict[str, Any]:
        """Validate model and return download requirements"""
        model_info = await self.get_model_info(model_id)
        
        # Check if model is gated or requires authentication
        requirements = {
            "model_info": model_info,
            "requires_auth": model_info.get("gated", False) or model_info.get("private", False),
            "is_disabled": model_info.get("disabled", False),
            "estimated_size": model_info.get("size_estimate", "Unknown"),
            "download_path": self.models_dir / model_id.replace("/", "_"),
            "already_downloaded": False,
            "warnings": [],
            "recommendations": []
        }
        
        # Check if already downloaded
        local_path = requirements["download_path"]
        if local_path.exists():
            requirements["already_downloaded"] = True
            requirements["warnings"].append("Model already exists locally")
            
        # Add warnings for gated models
        if requirements["requires_auth"]:
            requirements["warnings"].append("This model requires HuggingFace authentication")
            
        if requirements["is_disabled"]:
            requirements["warnings"].append("This model has been disabled by the author")
            
        # Add recommendations based on model type
        pipeline_tag = model_info.get("pipeline_tag")
        if pipeline_tag:
            if pipeline_tag == "text-generation":
                requirements["recommendations"].append("Suitable for text generation tasks")
            elif pipeline_tag == "text-to-image":
                requirements["recommendations"].append("Image generation model - may require GPU")
            elif pipeline_tag == "automatic-speech-recognition":
                requirements["recommendations"].append("Audio processing model")
                
        return requirements
    
    async def request_download_approval(self, model_id: str) -> Dict[str, Any]:
        """Generate download approval request with all necessary information"""
        try:
            validation = await self.validate_model_for_download(model_id)
            
            approval_request = {
                "model_id": model_id,
                "model_name": validation["model_info"]["name"],
                "author": validation["model_info"]["author"],
                "downloads": validation["model_info"]["downloads"],
                "likes": validation["model_info"]["likes"],
                "tags": validation["model_info"]["tags"],
                "pipeline_tag": validation["model_info"]["pipeline_tag"],
                "estimated_size": validation["estimated_size"],
                "download_path": str(validation["download_path"]),
                "requires_auth": validation["requires_auth"],
                "already_downloaded": validation["already_downloaded"],
                "warnings": validation["warnings"],
                "recommendations": validation["recommendations"],
                "approval_id": hashlib.md5(f"{model_id}_{datetime.now().isoformat()}".encode()).hexdigest()[:12],
                "created_at": datetime.now().isoformat()
            }
            
            return approval_request
            
        except Exception as e:
            raise ValueError(f"Failed to prepare download approval: {str(e)}")
    
    async def start_download(self, approval_id: str, model_id: str, options: Dict[str, Any] = None) -> str:
        """Start model download with progress tracking"""
        if approval_id in self.active_downloads:
            raise ValueError("Download already in progress for this approval")
            
        download_id = hashlib.md5(f"{model_id}_{datetime.now().isoformat()}".encode()).hexdigest()[:16]
        
        # Initialize download tracking
        self.active_downloads[download_id] = {
            "approval_id": approval_id,
            "model_id": model_id,
            "status": "initializing",
            "progress": 0,
            "started_at": datetime.now().isoformat(),
            "local_path": self.models_dir / model_id.replace("/", "_"),
            "error": None,
            "completed_at": None
        }
        
        # Start download in background
        asyncio.create_task(self._perform_download(download_id, model_id, options or {}))
        
        return download_id
    
    async def _perform_download(self, download_id: str, model_id: str, options: Dict[str, Any]):
        """Perform the actual model download"""
        try:
            download_info = self.active_downloads[download_id]
            local_path = download_info["local_path"]
            
            # Update status
            download_info["status"] = "downloading"
            download_info["progress"] = 10
            
            # Prepare download options
            download_kwargs = {
                "repo_id": model_id,
                "local_dir": str(local_path),
                "local_dir_use_symlinks": False
            }
            
            # Add optional parameters
            if options.get("revision"):
                download_kwargs["revision"] = options["revision"]
            if options.get("allow_patterns"):
                download_kwargs["allow_patterns"] = options["allow_patterns"]
            if options.get("ignore_patterns"):
                download_kwargs["ignore_patterns"] = options["ignore_patterns"]
                
            # Update progress
            download_info["progress"] = 25
            
            # Perform download
            downloaded_path = snapshot_download(**download_kwargs)
            
            # Update progress
            download_info["progress"] = 90
            
            # Create inference script
            await self._create_inference_script(model_id, local_path)
            
            # Update completion
            download_info["status"] = "completed"
            download_info["progress"] = 100
            download_info["completed_at"] = datetime.now().isoformat()
            download_info["downloaded_path"] = downloaded_path
            
            # Update registry
            await self._update_downloads_registry(download_id, download_info)
            
        except Exception as e:
            # Update error status
            download_info["status"] = "failed"
            download_info["error"] = str(e)
            print(f"Download failed for {model_id}: {e}")
    
    async def _create_inference_script(self, model_id: str, local_path: Path):
        """Create basic inference script for the downloaded model"""
        script_content = f'''#!/usr/bin/env python3
"""
Auto-generated inference script for {model_id}
Generated by AI Orchestrator Model Downloader
"""

import os
from pathlib import Path
from transformers import AutoTokenizer, AutoModel, pipeline

# Model configuration
MODEL_PATH = "{local_path}"
MODEL_ID = "{model_id}"

def load_model():
    """Load the model and tokenizer"""
    try:
        # Try loading with transformers
        tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
        model = AutoModel.from_pretrained(MODEL_PATH)
        return model, tokenizer
    except Exception as e:
        print(f"Error loading model: {{e}}")
        return None, None

def create_pipeline(task=None):
    """Create a pipeline for the model"""
    try:
        # Auto-detect task or use provided task
        pipe = pipeline(task, model=MODEL_PATH) if task else pipeline(model=MODEL_PATH)
        return pipe
    except Exception as e:
        print(f"Error creating pipeline: {{e}}")
        return None

def generate_text(prompt, max_length=50):
    """Generate text using the model"""
    pipe = create_pipeline("text-generation")
    if pipe:
        result = pipe(prompt, max_length=max_length, num_return_sequences=1)
        return result[0]["generated_text"]
    return None

if __name__ == "__main__":
    print(f"Testing model: {{MODEL_ID}}")
    print(f"Model path: {{MODEL_PATH}}")
    
    # Test basic loading
    model, tokenizer = load_model()
    if model and tokenizer:
        print("✅ Model loaded successfully")
    else:
        print("❌ Failed to load model")
        
    # Test pipeline
    pipe = create_pipeline()
    if pipe:
        print("✅ Pipeline created successfully")
        print(f"Pipeline task: {{pipe.task}}")
    else:
        print("❌ Failed to create pipeline")
'''
        
        script_path = local_path / "inference.py"
        async with aiofiles.open(script_path, 'w') as f:
            await f.write(script_content)
        
        # Make script executable
        os.chmod(script_path, 0o755)
    
    async def _update_downloads_registry(self, download_id: str, download_info: Dict[str, Any]):
        """Update the downloads registry with completed download"""
        registry = {}
        
        # Load existing registry
        if self.downloads_registry.exists():
            async with aiofiles.open(self.downloads_registry, 'r') as f:
                content = await f.read()
                try:
                    registry = json.loads(content)
                except:
                    registry = {}
        
        # Add download record
        registry[download_id] = {
            "model_id": download_info["model_id"],
            "local_path": str(download_info["local_path"]),
            "downloaded_at": download_info["completed_at"],
            "status": download_info["status"]
        }
        
        # Save registry
        async with aiofiles.open(self.downloads_registry, 'w') as f:
            await f.write(json.dumps(registry, indent=2))
    
    async def get_download_status(self, download_id: str) -> Dict[str, Any]:
        """Get current download status"""
        if download_id not in self.active_downloads:
            raise ValueError("Download ID not found")
        
        return self.active_downloads[download_id].copy()
    
    async def list_downloads(self) -> List[Dict[str, Any]]:
        """List all downloads (active and completed)"""
        downloads = []
        
        # Add active downloads
        for download_id, info in self.active_downloads.items():
            downloads.append({
                "download_id": download_id,
                "type": "active",
                **info
            })
        
        # Add completed downloads from registry
        if self.downloads_registry.exists():
            async with aiofiles.open(self.downloads_registry, 'r') as f:
                content = await f.read()
                try:
                    registry = json.loads(content)
                    for download_id, info in registry.items():
                        if download_id not in self.active_downloads:
                            downloads.append({
                                "download_id": download_id,
                                "type": "completed",
                                **info
                            })
                except:
                    pass
        
        return downloads
    
    async def get_local_models(self) -> List[Dict[str, Any]]:
        """Get list of locally downloaded models"""
        models = []
        
        for model_dir in self.models_dir.iterdir():
            if model_dir.is_dir() and model_dir.name != "downloads_registry.json":
                model_info = {
                    "name": model_dir.name,
                    "path": str(model_dir),
                    "size": self._get_dir_size(model_dir),
                    "files": len(list(model_dir.iterdir())),
                    "has_inference_script": (model_dir / "inference.py").exists(),
                    "modified": datetime.fromtimestamp(model_dir.stat().st_mtime).isoformat()
                }
                models.append(model_info)
        
        return sorted(models, key=lambda x: x["modified"], reverse=True)
    
    def _get_dir_size(self, path: Path) -> str:
        """Get human-readable directory size"""
        total_size = 0
        try:
            for file_path in path.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        except:
            return "Unknown"
        
        # Convert to human readable
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if total_size < 1024.0:
                return f"{total_size:.1f} {unit}"
            total_size /= 1024.0
        return f"{total_size:.1f} PB"
