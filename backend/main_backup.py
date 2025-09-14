import os
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from utils.github_tools import search_github_repos
from utils.hf_tools import search_hf_models
from utils.llm_providers import LLMManager
from utils.tool_suggestions import ToolSuggestionEngine
from utils.model_downloader import ModelDownloader
from utils.repo_cloner import RepositoryCloner

# Initialize components
llm_manager = LLMManager()
tool_engine = ToolSuggestionEngine()
model_downloader = ModelDownloader()
repo_cloner = RepositoryCloner()

# Load environment variables
APP_ENV = os.getenv("APP_ENV", "development")
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_TITLE = os.getenv("API_TITLE", "AI Orchestrator API - Enhanced LLM Chat")
API_VERSION = os.getenv("API_VERSION", "2.0.0")
API_DESCRIPTION = os.getenv("API_DESCRIPTION", "Enhanced AI tools and models recommendation API with multi-LLM support")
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

# API Token warnings
if not GITHUB_API_TOKEN or GITHUB_API_TOKEN == "your_github_token_here":
    print("⚠️  WARNING: GITHUB_API_TOKEN not set. GitHub search may be limited.")

if not HUGGINGFACE_API_TOKEN or HUGGINGFACE_API_TOKEN == "your_huggingface_token_here":
    print("⚠️  WARNING: HUGGINGFACE_API_TOKEN not set. HuggingFace search may be limited.")

if not OPENAI_API_KEY:
    print("⚠️  WARNING: OPENAI_API_KEY not set. OpenAI models will not be available.")

if not ANTHROPIC_API_KEY:
    print("⚠️  WARNING: ANTHROPIC_API_KEY not set. Anthropic models will not be available.")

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
                # Get tool suggestions and user intent
                # Get tool suggestions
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
        suggestions = tool_suggestion_engine.suggest_tools(query, max_results)
        intent = tool_suggestion_engine.analyze_user_intent(query)
        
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
        alternatives = tool_suggestion_engine.get_tool_alternatives(tool_name)
        return {
            "tool_name": tool_name,
            "alternatives": alternatives,
            "total_alternatives": len(alternatives)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching alternatives: {str(e)}")

@app.get("/")
async def root():
    """
    Root endpoint for health check with enhanced information.
    """
    return {
        "message": "AI Orchestrator API - Enhanced LLM Chat",
        "version": API_VERSION,
        "environment": APP_ENV,
        "features": {
            "multi_llm_support": True,
            "token_cost_tracking": True,
            "tool_suggestions": True,
            "github_integration": bool(GITHUB_API_TOKEN and GITHUB_API_TOKEN != "your_github_token_here"),
            "huggingface_integration": bool(HUGGINGFACE_API_TOKEN and HUGGINGFACE_API_TOKEN != "your_huggingface_token_here"),
            "openai_integration": bool(OPENAI_API_KEY),
            "anthropic_integration": bool(ANTHROPIC_API_KEY)
        },
        "available_models": len(LLMModelConfig.get_available_models()),
        "available_tools": len(tool_suggestion_engine.tool_db.get_all_tools())
    }

@app.get("/health")
async def health_check():
    """
    Detailed health check endpoint with API status.
    """
    return {
        "status": "healthy",
        "environment": APP_ENV,
        "version": API_VERSION,
        "cors_origins": CORS_ORIGINS,
        "api_integrations": {
            "github": {
                "configured": bool(GITHUB_API_TOKEN and GITHUB_API_TOKEN != "your_github_token_here"),
                "status": "available" if GITHUB_API_TOKEN else "missing_token"
            },
            "huggingface": {
                "configured": bool(HUGGINGFACE_API_TOKEN and HUGGINGFACE_API_TOKEN != "your_huggingface_token_here"),
                "status": "available" if HUGGINGFACE_API_TOKEN else "missing_token"
            },
            "openai": {
                "configured": bool(OPENAI_API_KEY),
                "status": "available" if OPENAI_API_KEY else "missing_token"
            },
            "anthropic": {
                "configured": bool(ANTHROPIC_API_KEY),
                "status": "available" if ANTHROPIC_API_KEY else "missing_token"
            }
        },
        "llm_providers": {
            "total_models": len(LLMModelConfig.get_available_models()),
            "openai_models": len(LLMModelConfig.get_models_by_provider(LLMModelConfig.MODELS["openai-gpt-4"]["provider"])),
            "anthropic_models": len(LLMModelConfig.get_models_by_provider(LLMModelConfig.MODELS["anthropic-claude-3-sonnet"]["provider"])),
            "huggingface_models": len(LLMModelConfig.get_models_by_provider(LLMModelConfig.MODELS["hf-mistral-7b"]["provider"])),
            "local_models": len(LLMModelConfig.get_models_by_provider(LLMModelConfig.MODELS["local-llama2"]["provider"]))
        },
        "tool_database": {
            "total_tools": len(tool_suggestion_engine.tool_db.get_all_tools()),
            "categories": len(set(tool.category for tool in tool_suggestion_engine.tool_db.get_all_tools().values()))
        }
    }

@app.get("/")
async def root():
    """
    Root endpoint for health check.
    """
    return {
        "message": "AI Orchestrator API is running",
        "environment": APP_ENV,
        "version": API_VERSION,
        "github_token_configured": bool(GITHUB_API_TOKEN and GITHUB_API_TOKEN != "your_github_token_here"),
        "huggingface_token_configured": bool(HUGGINGFACE_API_TOKEN and HUGGINGFACE_API_TOKEN != "your_huggingface_token_here")
    }

@app.get("/health")
async def health_check():
    """
    Detailed health check endpoint.
    """
    return {
        "status": "healthy",
        "environment": APP_ENV,
        "version": API_VERSION,
        "cors_origins": CORS_ORIGINS,
        "api_tokens": {
            "github": bool(GITHUB_API_TOKEN and GITHUB_API_TOKEN != "your_github_token_here"),
            "huggingface": bool(HUGGINGFACE_API_TOKEN and HUGGINGFACE_API_TOKEN != "your_huggingface_token_here")
        }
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
