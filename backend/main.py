import os
import json
import asyncio
import time
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from utils.github_tools import search_github_repos
from utils.hf_tools import search_hf_models
from utils.llm_providers import LLMManager
from utils.tool_suggestions import ToolSuggestionEngine
from utils.bolt_diy_client import bolt_diy_client
from utils.metrics_collector import metrics_collector

from utils.model_downloader import ModelDownloader
from utils.repo_cloner import RepositoryCloner
from utils.workflow_system import WorkflowSuggestionEngine, NodeTemplateLibrary, WorkflowNode, WorkflowConnection
from utils.workflow_executor import WorkflowExecutor

# Initialize components
llm_manager = LLMManager()
tool_engine = ToolSuggestionEngine()
model_downloader = ModelDownloader()
repo_cloner = RepositoryCloner()
workflow_engine = WorkflowSuggestionEngine()
workflow_executor = WorkflowExecutor()
node_library = NodeTemplateLibrary()

# Load environment variables
APP_ENV = os.getenv("APP_ENV", "development")
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_TITLE = os.getenv("API_TITLE", "AI Orchestrator API - Enhanced with Auto-Download")
API_VERSION = os.getenv("API_VERSION", "3.0.0")
API_DESCRIPTION = os.getenv("API_DESCRIPTION", "Enhanced AI tools API with multi-LLM support, HuggingFace model auto-download, and GitHub repo cloning")
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# CORS configuration from environment
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
CORS_METHODS = os.getenv("CORS_METHODS", "GET,POST,PUT,DELETE,OPTIONS").split(",")
CORS_HEADERS = os.getenv("CORS_HEADERS", "Content-Type,Authorization,X-Requested-With").split(",")

# Validate API tokens
GITHUB_API_TOKEN = os.getenv("GITHUB_API_TOKEN")
HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Bolt.diy configuration
BOLT_DIY_API_URL = os.getenv("BOLT_DIY_API_URL", "http://localhost:8001")
BOLT_DIY_API_KEY = os.getenv("BOLT_DIY_API_KEY", "")

# API Token warnings
if not GITHUB_API_TOKEN or GITHUB_API_TOKEN == "your_github_token_here":
    print("⚠️  WARNING: GITHUB_API_TOKEN not set. GitHub search may be limited.")

if not HUGGINGFACE_API_TOKEN or HUGGINGFACE_API_TOKEN == "your_huggingface_token_here":
    print("⚠️  WARNING: HUGGINGFACE_API_TOKEN not set. HuggingFace search may be limited.")

if not OPENAI_API_KEY:
    print("⚠️  WARNING: OPENAI_API_KEY not set. OpenAI models will not be available.")

if not ANTHROPIC_API_KEY:
    print("⚠️  WARNING: ANTHROPIC_API_KEY not set. Anthropic models will not be available.")

if not BOLT_DIY_API_URL:
    print("⚠️  WARNING: BOLT_DIY_API_URL not set. Bolt.diy integration will not be available.")

# Create FastAPI app with enhanced configuration
app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=API_DESCRIPTION,
    debug=DEBUG
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=CORS_METHODS,
    allow_headers=CORS_HEADERS,
)

# Enhanced request/response models
class ChatRequest(BaseModel):
    message: str = Field(..., description="User message to process")
    model_id: str = Field(default="openai-gpt-3.5-turbo", description="LLM model to use")
    max_tokens: Optional[int] = Field(default=None, description="Maximum tokens to generate")
    temperature: float = Field(default=0.7, description="Sampling temperature (0.0 to 1.0)")
    include_tools: bool = Field(default=True, description="Include tool suggestions")
    include_github: bool = Field(default=True, description="Include GitHub repository search")
    include_hf: bool = Field(default=True, description="Include HuggingFace model search")

class TokenInfoResponse(BaseModel):
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: float
    model_limits: Dict[str, int]
    cost_per_input_token: float
    cost_per_output_token: float

class LLMResponseData(BaseModel):
    content: str
    provider: str
    model: str
    processing_time: float
    success: bool
    error_message: Optional[str] = None

class ChatResponse(BaseModel):
    # LLM Response
    llm_response: LLMResponseData
    token_info: TokenInfoResponse
    
    # Traditional AI Orchestrator data
    tools: List[str]
    license: str
    github_links: List[str]
    huggingface_models: List[str]
    
    # Enhanced tool suggestions
    suggested_tools: List[Dict[str, Any]]
    user_intent: Dict[str, float]
    processing_metadata: Dict[str, Any]

class ModelListResponse(BaseModel):
    available_models: List[Dict[str, Any]]
    providers: List[str]
    default_model: str

# HuggingFace Model Download Models
class ModelDownloadRequest(BaseModel):
    model_id: str = Field(..., description="HuggingFace model ID (e.g., 'microsoft/DialoGPT-medium')")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Download options")

class DownloadApprovalResponse(BaseModel):
    approval_request: Dict[str, Any]
    approval_id: str
    requires_confirmation: bool

class DownloadStartRequest(BaseModel):
    approval_id: str = Field(..., description="Approval ID from the approval request")
    model_id: str = Field(..., description="HuggingFace model ID")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Download options")

# GitHub Repository Clone Models
class RepoCloneRequest(BaseModel):
    github_url: str = Field(..., description="GitHub repository URL")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Clone options")

class CloneValidationResponse(BaseModel):
    validation: Dict[str, Any]
    requires_confirmation: bool

class CloneStartRequest(BaseModel):
    github_url: str = Field(..., description="GitHub repository URL")
    options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Clone options")

# Bolt.diy specific models
class BoltDiyCodeRequest(BaseModel):
    prompt: str = Field(..., description="Code generation prompt")
    model: str = Field(default="bolt-gpt-4", description="Bolt.diy model to use")
    language: Optional[str] = Field(default=None, description="Programming language")
    max_tokens: Optional[int] = Field(default=None, description="Maximum tokens to generate")
    temperature: float = Field(default=0.7, description="Sampling temperature")

class BoltDiyProjectRequest(BaseModel):
    description: str = Field(..., description="Project description")
    technology_stack: List[str] = Field(..., description="Technology stack to use")
    project_type: str = Field(default="web_app", description="Type of project to create")

class BoltDiyResponse(BaseModel):
    content: str
    tokens_used: int
    processing_time: float
    success: bool
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

@app.post("/chat", response_model=ChatResponse)
async def enhanced_chat_endpoint(request: ChatRequest):
    """
    Enhanced chat endpoint with multi-LLM support, token cost tracking, and tool suggestions.
    """
    start_time = time.time()
    
    try:
        # Generate LLM response
        llm_response = await llm_manager.generate_response(
            message=request.message,
            model_id=request.model_id,
            max_tokens=request.max_tokens,
            temperature=request.temperature
        )
        
        # Prepare token info response
        token_info = TokenInfoResponse(
            input_tokens=llm_response.token_info.input_tokens,
            output_tokens=llm_response.token_info.output_tokens,
            total_tokens=llm_response.token_info.total_tokens,
            estimated_cost=llm_response.token_info.estimated_cost,
            model_limits=llm_response.token_info.model_limits,
            cost_per_input_token=llm_response.token_info.cost_per_input_token,
            cost_per_output_token=llm_response.token_info.cost_per_output_token
        )
        
        # Prepare LLM response data
        llm_response_data = LLMResponseData(
            content=llm_response.content,
            provider=llm_response.provider,
            model=llm_response.model,
            processing_time=llm_response.processing_time,
            success=llm_response.success,
            error_message=llm_response.error_message
        )
        
        # Traditional orchestrator functionality (parallel execution)
        github_repos = []
        hf_models = []
        suggested_tools = []
        user_intent = {}
        
        # Use the message as search keyword
        keyword = request.message
        
        # Execute searches in parallel if requested
        if request.include_github:
            try:
                github_repos = search_github_repos(keyword)
            except Exception as e:
                print(f"GitHub search error: {e}")
                github_repos = []
        
        if request.include_hf:
            try:
                hf_models = search_hf_models(keyword)
            except Exception as e:
                print(f"HuggingFace search error: {e}")
                hf_models = []
        
        if request.include_tools:
            try:
                suggested_tools = tool_engine.suggest_tools(request.message)
                user_intent = tool_engine.analyze_user_intent(request.message)
            except Exception as e:
                print(f"Tool suggestion error: {e}")
                suggested_tools = []
                user_intent = {}
        
        # Enhanced hardcoded tools (now more comprehensive)
        base_tools = [
            "FastAPI", "Docker", "LangChain", "LlamaIndex", "Streamlit", 
            "Gradio", "ChromaDB", "Pinecone", "Ollama", "AutoGen"
        ]
        
        # Processing metadata
        processing_metadata = {
            "total_processing_time": time.time() - start_time,
            "llm_model_used": request.model_id,
            "github_results_count": len(github_repos),
            "hf_results_count": len(hf_models),
            "tool_suggestions_count": len(suggested_tools),
            "detected_intents": list(user_intent.keys()),
            "timestamp": time.time()
        }
        
        # Construct response
        response_data = ChatResponse(
            llm_response=llm_response_data,
            token_info=token_info,
            tools=base_tools,
            license="MIT",
            github_links=github_repos,
            huggingface_models=hf_models,
            suggested_tools=suggested_tools,
            user_intent=user_intent,
            processing_metadata=processing_metadata
        )
        
        return response_data
        
    except Exception as e:
        # Handle errors gracefully
        error_time = time.time() - start_time
        
        # Create error response with fallback data
        error_token_info = TokenInfoResponse(
            input_tokens=0,
            output_tokens=0,
            total_tokens=0,
            estimated_cost=0.0,
            model_limits={},
            cost_per_input_token=0.0,
            cost_per_output_token=0.0
        )
        
        error_llm_response = LLMResponseData(
            content=f"Error processing request: {str(e)}",
            provider="error",
            model=request.model_id,
            processing_time=error_time,
            success=False,
            error_message=str(e)
        )
        
        return ChatResponse(
            llm_response=error_llm_response,
            token_info=error_token_info,
            tools=["FastAPI", "Docker", "Error Handling"],
            license="MIT",
            github_links=[],
            huggingface_models=[],
            suggested_tools=[],
            user_intent={},
            processing_metadata={
                "total_processing_time": error_time,
                "error": True,
                "error_message": str(e)
            }
        )

@app.get("/models", response_model=ModelListResponse)
async def get_available_models():
    """
    Get list of available LLM models with their configurations.
    """
    try:
        models = await llm_manager.get_available_models()
        providers = list(set(model["provider"] for model in models))
        
        return ModelListResponse(
            available_models=models,
            providers=providers,
            default_model="openai-gpt-3.5-turbo"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching models: {str(e)}")

@app.get("/tools/suggest")
async def suggest_tools_endpoint(query: str, max_results: int = 6):
    """
    Get tool suggestions based on a query string.
    """
    try:
        suggestions = tool_engine.suggest_tools(query, max_results)
        intent = tool_engine.analyze_user_intent(query)
        
        return {
            "query": query,
            "suggested_tools": suggestions,
            "detected_intent": intent,
            "total_suggestions": len(suggestions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating tool suggestions: {str(e)}")

@app.get("/tools/alternatives/{tool_name}")
async def get_tool_alternatives(tool_name: str):
    """
    Get alternative tools for a specific tool.
    """
    try:
        alternatives = tool_engine.get_tool_alternatives(tool_name)
        return {
            "tool_name": tool_name,
            "alternatives": alternatives,
            "total_alternatives": len(alternatives)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching alternatives: {str(e)}")

# HuggingFace Model Download Endpoints
@app.post("/models/hf/validate", response_model=DownloadApprovalResponse)
async def validate_model_download(request: ModelDownloadRequest):
    """
    Validate HuggingFace model for download and request user approval.
    """
    try:
        approval_request = await model_downloader.request_download_approval(request.model_id)
        
        return DownloadApprovalResponse(
            approval_request=approval_request,
            approval_id=approval_request["approval_id"],
            requires_confirmation=True
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Model validation failed: {str(e)}")

@app.post("/models/hf/download")
async def start_model_download(request: DownloadStartRequest):
    """
    Start HuggingFace model download after user approval.
    """
    try:
        download_id = await model_downloader.start_download(
            request.approval_id,
            request.model_id,
            request.options
        )
        
        return {
            "download_id": download_id,
            "status": "started",
            "message": f"Download started for model: {request.model_id}",
            "approval_id": request.approval_id
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Download start failed: {str(e)}")

@app.get("/models/hf/download/{download_id}")
async def get_download_status(download_id: str):
    """
    Get status of a HuggingFace model download.
    """
    try:
        status = await model_downloader.get_download_status(download_id)
        return status
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Download not found: {str(e)}")

@app.get("/models/hf/downloads")
async def list_downloads():
    """
    List all HuggingFace model downloads (active and completed).
    """
    try:
        downloads = await model_downloader.list_downloads()
        return {
            "downloads": downloads,
            "total": len(downloads)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing downloads: {str(e)}")

@app.get("/models/local")
async def get_local_models():
    """
    Get list of locally downloaded models.
    """
    try:
        models = await model_downloader.get_local_models()
        return {
            "local_models": models,
            "total": len(models)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching local models: {str(e)}")

# GitHub Repository Clone Endpoints
@app.post("/repos/validate", response_model=CloneValidationResponse)
async def validate_repo_clone(request: RepoCloneRequest):
    """
    Validate GitHub repository for cloning and show requirements.
    """
    try:
        validation = await repo_cloner.validate_clone_request(request.github_url, request.options)
        
        return CloneValidationResponse(
            validation=validation,
            requires_confirmation=True
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Repository validation failed: {str(e)}")

@app.post("/repos/clone")
async def start_repo_clone(request: CloneStartRequest):
    """
    Start GitHub repository clone with optional post-setup.
    """
    try:
        clone_id = await repo_cloner.start_clone(request.github_url, request.options)
        
        return {
            "clone_id": clone_id,
            "status": "started",
            "message": f"Clone started for repository: {request.github_url}",
            "github_url": request.github_url
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Clone start failed: {str(e)}")

@app.get("/repos/clone/{clone_id}")
async def get_clone_status(clone_id: str):
    """
    Get status of a repository clone operation.
    """
    try:
        status = await repo_cloner.get_clone_status(clone_id)
        return status
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Clone not found: {str(e)}")

@app.get("/repos/clones")
async def list_clones():
    """
    List all repository clones (active and completed).
    """
    try:
        clones = await repo_cloner.list_clones()
        return {
            "clones": clones,
            "total": len(clones)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing clones: {str(e)}")

@app.get("/repos/local")
async def get_local_repositories():
    """
    Get list of locally cloned repositories.
    """
    try:
        repos = await repo_cloner.get_local_repositories()
        return {
            "local_repositories": repos,
            "total": len(repos)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching local repositories: {str(e)}")

# Bolt.diy Integration Endpoints

@app.get("/bolt/health")
async def bolt_diy_health():
    """Check Bolt.diy service health"""
    try:
        is_healthy = await bolt_diy_client.health_check()
        return {
            "service": "bolt_diy",
            "status": "healthy" if is_healthy else "unhealthy",
            "api_url": bolt_diy_client.api_url,
            "available_models": len(bolt_diy_client.models)
        }
    except Exception as e:
        return {
            "service": "bolt_diy",
            "status": "error",
            "error": str(e)
        }

@app.get("/bolt/models")
async def get_bolt_diy_models():
    """Get available Bolt.diy models"""
    try:
        models = await bolt_diy_client.get_models()
        return {
            "models": models,
            "total": len(models),
            "provider": "bolt_diy"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching Bolt.diy models: {str(e)}")

@app.post("/bolt/generate", response_model=BoltDiyResponse)
async def generate_code_with_bolt(request: BoltDiyCodeRequest):
    """Generate code using Bolt.diy"""
    try:
        response = await bolt_diy_client.generate_code(
            prompt=request.prompt,
            model=request.model,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            language=request.language
        )
        
        return BoltDiyResponse(
            content=response.content,
            tokens_used=response.tokens_used,
            processing_time=response.processing_time,
            success=response.success,
            error_message=response.error_message,
            metadata=response.metadata
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Code generation failed: {str(e)}")

@app.post("/bolt/project", response_model=BoltDiyResponse)
async def create_project_with_bolt(request: BoltDiyProjectRequest):
    """Create a new project using Bolt.diy"""
    try:
        response = await bolt_diy_client.create_project(
            description=request.description,
            technology_stack=request.technology_stack,
            project_type=request.project_type
        )
        
        return BoltDiyResponse(
            content=response.content,
            tokens_used=response.tokens_used,
            processing_time=response.processing_time,
            success=response.success,
            error_message=response.error_message,
            metadata=response.metadata
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Project creation failed: {str(e)}")

@app.get("/bolt/capabilities")
async def get_bolt_diy_capabilities():
    """Get Bolt.diy capabilities and features"""
    try:
        all_capabilities = set()
        for model_config in bolt_diy_client.models.values():
            all_capabilities.update(model_config.get("capabilities", []))
        
        return {
            "capabilities": list(all_capabilities),
            "supported_languages": [
                "JavaScript", "TypeScript", "Python", "Java", "C++", "C#", 
                "Go", "Rust", "PHP", "Ruby", "Swift", "Kotlin"
            ],
            "project_types": [
                "web_app", "mobile_app", "desktop_app", "api", "library", 
                "microservice", "cli_tool", "data_science", "machine_learning"
            ],
            "features": [
                "code_generation", "project_scaffolding", "debugging", 
                "refactoring", "documentation", "testing", "deployment"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching capabilities: {str(e)}")

@app.get("/")
async def root():
    """
    Root endpoint for health check with enhanced information.
    """
    return {
        "message": "AI Orchestrator API - Enhanced with Auto-Download & Cloning",
        "version": API_VERSION,
        "environment": APP_ENV,
        "features": {
            "multi_llm_support": True,
            "token_cost_tracking": True,
            "tool_suggestions": True,
            "hf_model_download": True,
            "github_repo_cloning": True,
            "github_integration": bool(GITHUB_API_TOKEN and GITHUB_API_TOKEN != "your_github_token_here"),
            "huggingface_integration": bool(HUGGINGFACE_API_TOKEN and HUGGINGFACE_API_TOKEN != "your_huggingface_token_here"),
            "openai_integration": bool(OPENAI_API_KEY),
            "anthropic_integration": bool(ANTHROPIC_API_KEY),
            "bolt_diy_integration": bool(BOLT_DIY_API_URL)
        },
        "endpoints": {
            "chat": "/chat",
            "models": "/models",
            "tools": "/tools/suggest",
            "hf_download": "/models/hf/download",
            "repo_clone": "/repos/clone",
            "bolt_diy": "/bolt"
        }
    }

@app.get("/health")
async def health_check():
    """Check system health"""
    try:
        # Check Bolt.diy health
        bolt_diy_healthy = await bolt_diy_client.health_check() if BOLT_DIY_API_URL else False
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "services": {
                "llm_providers": True,
                "model_downloader": True,
                "repository_cloning": True,
                "workflow_system": True,
                "bolt_diy": bolt_diy_healthy
            }
        }
    except Exception as e:
        return {
            "status": "degraded",
            "error": str(e),
            "message": "Some services may be unavailable"
        }

# Workflow System API Endpoints

# Pydantic models for workflow requests
class WorkflowNodeRequest(BaseModel):
    id: str
    name: str
    type: str
    position: Dict[str, float]
    config_values: Dict[str, Any] = {}

class WorkflowConnectionRequest(BaseModel):
    id: str
    source_node_id: str
    source_port_id: str
    target_node_id: str
    target_port_id: str

class WorkflowExecuteRequest(BaseModel):
    workflow_id: str
    nodes: List[WorkflowNodeRequest]
    connections: List[WorkflowConnectionRequest]
    initial_data: Optional[Dict[str, Any]] = None

class WorkflowSuggestionRequest(BaseModel):
    goal: str
    max_suggestions: int = 3

@app.get("/workflows/templates")
async def get_node_templates():
    """Get available workflow node templates"""
    try:
        templates = node_library.get_all_templates()
        return {
            "templates": templates,
            "categories": node_library.get_node_categories()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/workflows/suggest")
async def suggest_workflows(request: WorkflowSuggestionRequest):
    """Generate workflow suggestions based on user goal"""
    try:
        suggestions = workflow_engine.suggest_workflows(
            goal=request.goal,
            max_suggestions=request.max_suggestions
        )
        return {"suggestions": suggestions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/workflows/execute")
async def execute_workflow(request: WorkflowExecuteRequest):
    """Execute a complete workflow"""
    try:
        # Convert request models to workflow objects
        nodes = []
        for node_req in request.nodes:
            node = WorkflowNode(
                id=node_req.id,
                name=node_req.name,
                type=node_req.type,
                position=node_req.position,
                config_values=node_req.config_values
            )
            nodes.append(node)
        
        connections = []
        for conn_req in request.connections:
            connection = WorkflowConnection(
                id=conn_req.id,
                source_node_id=conn_req.source_node_id,
                source_port_id=conn_req.source_port_id,
                target_node_id=conn_req.target_node_id,
                target_port_id=conn_req.target_port_id
            )
            connections.append(connection)
        
        # Execute workflow
        execution_id = await workflow_executor.execute_workflow(
            workflow_id=request.workflow_id,
            nodes=nodes,
            connections=connections,
            initial_data=request.initial_data
        )
        
        return {
            "execution_id": execution_id,
            "status": "started",
            "workflow_id": request.workflow_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/workflows/executions/{execution_id}")
async def get_execution_status(execution_id: str):
    """Get status of workflow execution"""
    try:
        status = workflow_executor.get_execution_status(execution_id)
        if status is None:
            raise HTTPException(status_code=404, detail="Execution not found")
        return status
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/workflows/executions")
async def list_active_executions():
    """List all active workflow executions"""
    try:
        executions = workflow_executor.list_active_executions()
        return {"executions": executions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/workflows/validate")
async def validate_workflow(request: WorkflowExecuteRequest):
    """Validate workflow structure and configuration"""
    try:
        # Basic validation
        node_ids = set(node.id for node in request.nodes)
        
        # Check connections reference valid nodes
        for connection in request.connections:
            if connection.source_node_id not in node_ids:
                raise ValueError(f"Connection references invalid source node: {connection.source_node_id}")
            if connection.target_node_id not in node_ids:
                raise ValueError(f"Connection references invalid target node: {connection.target_node_id}")
        
        # Check for cycles (simplified)
        # TODO: Implement proper cycle detection
        
        return {
            "valid": True,
            "node_count": len(request.nodes),
            "connection_count": len(request.connections),
            "validation_messages": []
        }
        
    except ValueError as e:
        return {
            "valid": False,
            "error": str(e),
            "validation_messages": [str(e)]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Add monitoring endpoints
from monitoring_endpoints import add_monitoring_endpoints
add_monitoring_endpoints(app)

# ======================================
# AI SERVICE ROUTING FOR DEMO
# ======================================

import httpx
import aiofiles
from fastapi import Request
from fastapi.responses import JSONResponse, FileResponse

# Service URLs configuration
AI_SERVICES = {
    "stable-diffusion": os.getenv("STABLE_DIFFUSION_URL", "http://localhost:7860"),
    "animatediff": os.getenv("ANIMATEDIFF_URL", "http://localhost:8083"),
    "story-ai": os.getenv("STORY_AI_URL", "http://localhost:8085"),
    "character-chat": os.getenv("CHARACTER_CHAT_URL", "http://localhost:8086"),
    "voice-ai": os.getenv("VOICE_AI_URL", "http://localhost:8087"),
    "ai-collab": os.getenv("AI_COLLAB_URL", "http://localhost:8084")
}

async def proxy_request(service_url: str, path: str, method: str, request: Request):
    """Proxy requests to AI services"""
    async with httpx.AsyncClient(timeout=300.0) as client:
        # Prepare request data
        body = None
        if method in ["POST", "PUT", "PATCH"]:
            body = await request.body()
        
        # Make request to service
        url = f"{service_url}{path}"
        response = await client.request(
            method=method,
            url=url,
            content=body,
            headers={k: v for k, v in request.headers.items() 
                    if k.lower() not in ['host', 'content-length']},
            params=request.query_params
        )
        
        return JSONResponse(
            content=response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text,
            status_code=response.status_code,
            headers={k: v for k, v in response.headers.items() 
                    if k.lower() not in ['content-length', 'transfer-encoding', 'connection']}
        )

# Stable Diffusion routes
@app.post("/stable-diffusion/generate")
async def stable_diffusion_generate(request: Request):
    """Proxy image generation to Stable Diffusion service"""
    return await proxy_request(AI_SERVICES["stable-diffusion"], "/generate", "POST", request)

@app.get("/stable-diffusion/health")
async def stable_diffusion_health():
    """Check Stable Diffusion service health"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['stable-diffusion']}/health")
            return response.json()
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

@app.get("/stable-diffusion/models")
async def stable_diffusion_models():
    """Get available Stable Diffusion models"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['stable-diffusion']}/models")
            return response.json()
    except Exception as e:
        return {"models": [], "error": str(e)}

# AnimateDiff routes
@app.post("/animatediff/generate")
async def animatediff_generate(request: Request):
    """Proxy video generation to AnimateDiff service"""
    return await proxy_request(AI_SERVICES["animatediff"], "/generate", "POST", request)

@app.get("/animatediff/health")
async def animatediff_health():
    """Check AnimateDiff service health"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['animatediff']}/health")
            return response.json()
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

# Story AI routes
@app.post("/story-ai/generate")
async def story_ai_generate(request: Request):
    """Proxy story generation to Story AI service"""
    return await proxy_request(AI_SERVICES["story-ai"], "/generate", "POST", request)

@app.get("/story-ai/story/{story_id}")
async def story_ai_get_story(story_id: str):
    """Get specific story from Story AI service"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['story-ai']}/story/{story_id}")
            return response.json()
    except Exception as e:
        return {"error": str(e)}

@app.get("/story-ai/stories")
async def story_ai_list_stories():
    """List all stories from Story AI service"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['story-ai']}/stories")
            return response.json()
    except Exception as e:
        return {"stories": [], "error": str(e)}

@app.get("/story-ai/health")
async def story_ai_health():
    """Check Story AI service health"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['story-ai']}/health")
            return response.json()
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

# Character Chat routes
@app.post("/character-chat/chat")
async def character_chat_chat(request: Request):
    """Proxy chat to Character Chat service"""
    return await proxy_request(AI_SERVICES["character-chat"], "/chat", "POST", request)

@app.get("/character-chat/characters")
async def character_chat_characters():
    """Get available characters from Character Chat service"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['character-chat']}/characters")
            return response.json()
    except Exception as e:
        return {"characters": [], "error": str(e)}

@app.get("/character-chat/character/{character_id}")
async def character_chat_get_character(character_id: str):
    """Get specific character details"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['character-chat']}/character/{character_id}")
            return response.json()
    except Exception as e:
        return {"error": str(e)}

@app.get("/character-chat/health")
async def character_chat_health():
    """Check Character Chat service health"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['character-chat']}/health")
            return response.json()
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

# Voice AI routes
@app.post("/voice-ai/tts")
async def voice_ai_tts(request: Request):
    """Proxy text-to-speech to Voice AI service"""
    return await proxy_request(AI_SERVICES["voice-ai"], "/tts", "POST", request)

@app.post("/voice-ai/stt")
async def voice_ai_stt(request: Request):
    """Proxy speech-to-text to Voice AI service"""
    return await proxy_request(AI_SERVICES["voice-ai"], "/stt", "POST", request)

@app.get("/voice-ai/languages")
async def voice_ai_languages():
    """Get supported languages from Voice AI service"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['voice-ai']}/languages")
            return response.json()
    except Exception as e:
        return {"languages": [], "error": str(e)}

@app.get("/voice-ai/health")
async def voice_ai_health():
    """Check Voice AI service health"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['voice-ai']}/health")
            return response.json()
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

# AI Collaboration routes
@app.post("/ai-collab/agents")
async def ai_collab_create_agent(request: Request):
    """Create agent in AI Collaboration service"""
    return await proxy_request(AI_SERVICES["ai-collab"], "/agents", "POST", request)

@app.post("/ai-collab/messages/send")
async def ai_collab_send_message(request: Request):
    """Send message between agents"""
    return await proxy_request(AI_SERVICES["ai-collab"], "/messages/send", "POST", request)

@app.post("/ai-collab/collaboration/orchestrate")
async def ai_collab_orchestrate(request: Request):
    """Orchestrate collaboration between agents"""
    return await proxy_request(AI_SERVICES["ai-collab"], "/collaboration/orchestrate", "POST", request)

@app.get("/ai-collab/agents")
async def ai_collab_list_agents():
    """List all agents"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['ai-collab']}/agents")
            return response.json()
    except Exception as e:
        return {"agents": {}, "error": str(e)}

@app.get("/ai-collab/health")
async def ai_collab_health():
    """Check AI Collaboration service health"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['ai-collab']}/health")
            return response.json()
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

# Unified health check for all AI services
@app.get("/ai-services/health")
async def all_ai_services_health():
    """Check health of all AI services"""
    health_status = {}
    
    for service_name, service_url in AI_SERVICES.items():
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{service_url}/health")
                health_status[service_name] = {
                    "status": "healthy" if response.status_code == 200 else "unhealthy",
                    "url": service_url,
                    "response_time_ms": response.elapsed.total_seconds() * 1000,
                    "details": response.json() if response.status_code == 200 else None
                }
        except Exception as e:
            health_status[service_name] = {
                "status": "unreachable",
                "url": service_url,
                "error": str(e)
            }
    
    # Overall system health
    healthy_services = sum(1 for status in health_status.values() if status["status"] == "healthy")
    total_services = len(AI_SERVICES)
    
    return {
        "overall_health": "healthy" if healthy_services == total_services else "degraded",
        "healthy_services": healthy_services,
        "total_services": total_services,
        "services": health_status,
        "timestamp": datetime.now().isoformat()
    }

# ======================================
# API PREFIX ROUTES FOR FRONTEND
# ======================================

# Stable Diffusion API routes
@app.post("/api/stable-diffusion/generate")
async def api_stable_diffusion_generate(request: Request):
    """API: Proxy image generation to Stable Diffusion service"""
    return await proxy_request(AI_SERVICES["stable-diffusion"], "/generate", "POST", request)

@app.get("/api/stable-diffusion/models")
async def api_stable_diffusion_models():
    """API: Get Stable Diffusion models"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['stable-diffusion']}/models")
            return response.json()
    except Exception as e:
        return {"models": [], "error": str(e)}

# AnimateDiff API routes
@app.post("/api/animatediff/generate")
async def api_animatediff_generate(request: Request):
    """API: Proxy video generation to AnimateDiff service"""
    return await proxy_request(AI_SERVICES["animatediff"], "/generate", "POST", request)

@app.get("/api/animatediff/models")
async def api_animatediff_models():
    """API: Get AnimateDiff models"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['animatediff']}/models")
            return response.json()
    except Exception as e:
        return {"models": [], "error": str(e)}

# Story AI API routes
@app.post("/api/story-ai/generate")
async def api_story_ai_generate(request: Request):
    """API: Proxy story generation to Story AI service"""
    return await proxy_request(AI_SERVICES["story-ai"], "/generate", "POST", request)

# Character Chat API routes
@app.post("/api/character-chat/chat")
async def api_character_chat_send(request: Request):
    """API: Proxy chat to Character Chat service"""
    return await proxy_request(AI_SERVICES["character-chat"], "/chat", "POST", request)

@app.get("/api/character-chat/characters")
async def api_character_chat_characters():
    """API: Get characters from Character Chat service"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['character-chat']}/characters")
            return response.json()
    except Exception as e:
        return {"characters": [], "error": str(e)}

# Voice AI API routes
@app.post("/api/voice-ai/speak")
async def api_voice_ai_speak(request: Request):
    """API: Proxy TTS to Voice AI service"""
    return await proxy_request(AI_SERVICES["voice-ai"], "/tts", "POST", request)

@app.get("/api/voice-ai/voices")
async def api_voice_ai_voices():
    """API: Get voices from Voice AI service"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['voice-ai']}/voices")
            return response.json()
    except Exception as e:
        return {"voices": [], "error": str(e)}

# AI Collab API routes
@app.get("/api/ai-collab/accounts")
async def api_ai_collab_accounts():
    """API: Get accounts from AI Collab service"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{AI_SERVICES['ai-collab']}/agents")
            return response.json()
    except Exception as e:
        return {"accounts": [], "error": str(e)}

@app.post("/api/ai-collab/execute")
async def api_ai_collab_execute(request: Request):
    """API: Execute collaboration via AI Collab service"""
    return await proxy_request(AI_SERVICES["ai-collab"], "/collaboration/orchestrate", "POST", request)

# Demo endpoints for quick testing
@app.get("/demo/status")
async def demo_status():
    """Quick demo status check"""
    return {
        "demo_ready": True,
        "services_configured": len(AI_SERVICES),
        "timestamp": datetime.now().isoformat(),
        "message": "AI Orchestrator Demo Ready! 🚀"
    }

if __name__ == "__main__":
    import uvicorn
    reload = os.getenv("API_RELOAD", "true").lower() == "true" if APP_ENV == "development" else False
    uvicorn.run(
        app, 
        host=API_HOST, 
        port=API_PORT,
        reload=reload,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )
