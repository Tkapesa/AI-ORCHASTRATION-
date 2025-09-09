from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from utils.github_tools import search_github_repos
from utils.hf_tools import search_hf_models

app = FastAPI(title="AI Orchestrator API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    tools: List[str]
    license: str
    github_links: List[str]
    huggingface_models: List[str]

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Chat endpoint that accepts user input and returns AI orchestration suggestions.
    """
    # Use the message as search keyword for GitHub and HuggingFace
    keyword = request.message
    
    # Search GitHub repositories
    github_repos = search_github_repos(keyword)
    
    # Search HuggingFace models
    hf_models = search_hf_models(keyword)
    
    # Combine with hardcoded data
    response_data = {
        "tools": ["FastAPI", "Docker", "HuggingFace Transformers", "PyTorch", "NumPy"],
        "license": "MIT",
        "github_links": github_repos,
        "huggingface_models": hf_models
    }
    
    return ChatResponse(**response_data)

@app.get("/")
async def root():
    """
    Root endpoint for health check.
    """
    return {"message": "AI Orchestrator API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
