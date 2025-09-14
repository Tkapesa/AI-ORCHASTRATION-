"""
Tool Suggestion System
Analyzes user input and suggests relevant AI/ML tools, frameworks, and platforms.
"""

import json
import re
from typing import List, Dict, Set, Tuple
from dataclasses import dataclass
from enum import Enum

class ToolCategory(Enum):
    """Categories for different types of tools"""
    LLM_FRAMEWORK = "llm_framework"
    AGENT_PLATFORM = "agent_platform"
    VECTOR_DATABASE = "vector_database"
    MODEL_SERVING = "model_serving"
    WORKFLOW = "workflow"
    UI_BUILDER = "ui_builder"
    DATA_PROCESSING = "data_processing"
    DEPLOYMENT = "deployment"
    MONITORING = "monitoring"
    TRAINING = "training"

@dataclass
class ToolSuggestion:
    """Individual tool suggestion with metadata"""
    name: str
    description: str
    category: ToolCategory
    github_url: str
    documentation_url: str
    use_cases: List[str]
    difficulty_level: str  # "beginner", "intermediate", "advanced"
    popularity_score: int  # 1-10
    tags: List[str]
    alternatives: List[str]

class ToolDatabase:
    """Database of AI/ML tools with search capabilities"""
    
    TOOLS = {
        # LLM Frameworks
        "langchain": ToolSuggestion(
            name="LangChain",
            description="Framework for developing applications powered by language models with chains, agents, and memory",
            category=ToolCategory.LLM_FRAMEWORK,
            github_url="https://github.com/langchain-ai/langchain",
            documentation_url="https://python.langchain.com/docs/get_started/introduction.html",
            use_cases=["chatbots", "document qa", "agents", "chain reasoning", "memory systems"],
            difficulty_level="intermediate",
            popularity_score=10,
            tags=["python", "llm", "chains", "agents", "rag", "memory"],
            alternatives=["llamaindex", "haystack", "semantic-kernel"]
        ),
        
        "llamaindex": ToolSuggestion(
            name="LlamaIndex",
            description="Data framework for LLM applications to ingest, structure, and access private or domain-specific data",
            category=ToolCategory.LLM_FRAMEWORK,
            github_url="https://github.com/run-llama/llama_index",
            documentation_url="https://docs.llamaindex.ai/en/stable/",
            use_cases=["rag", "document indexing", "knowledge graphs", "semantic search"],
            difficulty_level="intermediate",
            popularity_score=9,
            tags=["python", "rag", "indexing", "embeddings", "search"],
            alternatives=["langchain", "haystack", "chroma"]
        ),
        
        "semantic-kernel": ToolSuggestion(
            name="Semantic Kernel",
            description="Microsoft's SDK for integrating AI services like OpenAI, Azure OpenAI, and Hugging Face",
            category=ToolCategory.LLM_FRAMEWORK,
            github_url="https://github.com/microsoft/semantic-kernel",
            documentation_url="https://learn.microsoft.com/en-us/semantic-kernel/",
            use_cases=["enterprise ai", "azure integration", "function calling", "planning"],
            difficulty_level="intermediate",
            popularity_score=8,
            tags=["csharp", "python", "microsoft", "azure", "enterprise"],
            alternatives=["langchain", "llamaindex", "autogen"]
        ),
        
        # Agent Platforms
        "autogpt": ToolSuggestion(
            name="Auto-GPT",
            description="Autonomous AI agent that can perform tasks and achieve goals using GPT-4",
            category=ToolCategory.AGENT_PLATFORM,
            github_url="https://github.com/Significant-Gravitas/AutoGPT",
            documentation_url="https://docs.agpt.co/",
            use_cases=["autonomous agents", "task automation", "goal-oriented ai", "web browsing"],
            difficulty_level="advanced",
            popularity_score=9,
            tags=["autonomous", "gpt4", "agents", "automation", "web"],
            alternatives=["crewai", "autogen", "babyagi"]
        ),
        
        "crewai": ToolSuggestion(
            name="CrewAI",
            description="Framework for orchestrating role-playing, autonomous AI agents for collaborative task execution",
            category=ToolCategory.AGENT_PLATFORM,
            github_url="https://github.com/joaomdmoura/crewAI",
            documentation_url="https://docs.crewai.com/",
            use_cases=["multi-agent systems", "role playing", "collaborative ai", "task delegation"],
            difficulty_level="intermediate",
            popularity_score=8,
            tags=["multi-agent", "collaboration", "roles", "delegation"],
            alternatives=["autogen", "autogpt", "langchain-agents"]
        ),
        
        "autogen": ToolSuggestion(
            name="AutoGen",
            description="Microsoft's library for multi-agent conversational AI systems",
            category=ToolCategory.AGENT_PLATFORM,
            github_url="https://github.com/microsoft/autogen",
            documentation_url="https://microsoft.github.io/autogen/",
            use_cases=["multi-agent chat", "code generation", "collaborative problem solving"],
            difficulty_level="intermediate",
            popularity_score=9,
            tags=["microsoft", "multi-agent", "conversation", "code-generation"],
            alternatives=["crewai", "langchain", "semantic-kernel"]
        ),
        
        # UI Builders
        "streamlit": ToolSuggestion(
            name="Streamlit",
            description="Fast way to build and share data apps and AI interfaces with Python",
            category=ToolCategory.UI_BUILDER,
            github_url="https://github.com/streamlit/streamlit",
            documentation_url="https://docs.streamlit.io/",
            use_cases=["data apps", "ml demos", "dashboards", "prototypes"],
            difficulty_level="beginner",
            popularity_score=10,
            tags=["python", "webapp", "dashboard", "data-viz", "prototyping"],
            alternatives=["gradio", "panel", "dash", "chainlit"]
        ),
        
        "gradio": ToolSuggestion(
            name="Gradio",
            description="Build and share machine learning demos and web applications",
            category=ToolCategory.UI_BUILDER,
            github_url="https://github.com/gradio-app/gradio",
            documentation_url="https://gradio.app/docs/",
            use_cases=["ml demos", "model interfaces", "quick prototypes", "sharing models"],
            difficulty_level="beginner",
            popularity_score=9,
            tags=["python", "ml-demos", "interface", "huggingface", "sharing"],
            alternatives=["streamlit", "chainlit", "panel"]
        ),
        
        "chainlit": ToolSuggestion(
            name="Chainlit",
            description="Build conversational AI interfaces in minutes",
            category=ToolCategory.UI_BUILDER,
            github_url="https://github.com/Chainlit/chainlit",
            documentation_url="https://docs.chainlit.io/",
            use_cases=["chatbots", "conversational ai", "langchain ui", "chat interfaces"],
            difficulty_level="beginner",
            popularity_score=8,
            tags=["chat", "conversational", "langchain", "ui", "python"],
            alternatives=["streamlit", "gradio", "chat-ui"]
        ),
        
        # Workflow Platforms
        "dify": ToolSuggestion(
            name="Dify",
            description="Open-source LLM app development platform with visual workflow builder",
            category=ToolCategory.WORKFLOW,
            github_url="https://github.com/langgenius/dify",
            documentation_url="https://docs.dify.ai/",
            use_cases=["llm apps", "workflow automation", "no-code ai", "rag systems"],
            difficulty_level="beginner",
            popularity_score=8,
            tags=["no-code", "workflow", "llm", "rag", "visual"],
            alternatives=["flowise", "langflow", "n8n"]
        ),
        
        "flowise": ToolSuggestion(
            name="Flowise",
            description="Drag and drop UI to build LLM flows using LangChain",
            category=ToolCategory.WORKFLOW,
            github_url="https://github.com/FlowiseAI/Flowise",
            documentation_url="https://docs.flowiseai.com/",
            use_cases=["visual langchain", "drag-drop flows", "llm workflows", "no-code"],
            difficulty_level="beginner",
            popularity_score=7,
            tags=["langchain", "visual", "drag-drop", "workflow", "no-code"],
            alternatives=["langflow", "dify", "n8n"]
        ),
        
        "langflow": ToolSuggestion(
            name="LangFlow",
            description="Visual framework for building multi-agent and RAG applications",
            category=ToolCategory.WORKFLOW,
            github_url="https://github.com/logspace-ai/langflow",
            documentation_url="https://docs.langflow.org/",
            use_cases=["visual rag", "multi-agent flows", "langchain gui", "flow building"],
            difficulty_level="beginner",
            popularity_score=7,
            tags=["langchain", "visual", "rag", "multi-agent", "gui"],
            alternatives=["flowise", "dify", "chainlit"]
        ),
        
        # Vector Databases
        "chroma": ToolSuggestion(
            name="Chroma",
            description="Open-source embedding database for AI applications",
            category=ToolCategory.VECTOR_DATABASE,
            github_url="https://github.com/chroma-core/chroma",
            documentation_url="https://docs.trychroma.com/",
            use_cases=["embeddings", "semantic search", "rag", "similarity search"],
            difficulty_level="intermediate",
            popularity_score=8,
            tags=["embeddings", "vector-db", "semantic-search", "python"],
            alternatives=["pinecone", "weaviate", "qdrant", "faiss"]
        ),
        
        "pinecone": ToolSuggestion(
            name="Pinecone",
            description="Managed vector database for AI applications",
            category=ToolCategory.VECTOR_DATABASE,
            github_url="https://github.com/pinecone-io/pinecone-python-client",
            documentation_url="https://docs.pinecone.io/",
            use_cases=["production rag", "semantic search", "recommendation engines"],
            difficulty_level="intermediate",
            popularity_score=9,
            tags=["managed", "vector-db", "production", "semantic-search"],
            alternatives=["weaviate", "qdrant", "chroma"]
        ),
        
        "weaviate": ToolSuggestion(
            name="Weaviate",
            description="Open-source vector database with built-in ML models",
            category=ToolCategory.VECTOR_DATABASE,
            github_url="https://github.com/weaviate/weaviate",
            documentation_url="https://weaviate.io/developers/weaviate",
            use_cases=["semantic search", "hybrid search", "knowledge graphs", "rag"],
            difficulty_level="intermediate",
            popularity_score=8,
            tags=["vector-db", "ml-models", "semantic-search", "graphql"],
            alternatives=["pinecone", "qdrant", "chroma"]
        ),
        
        # Model Serving
        "ollama": ToolSuggestion(
            name="Ollama",
            description="Get up and running with large language models locally",
            category=ToolCategory.MODEL_SERVING,
            github_url="https://github.com/ollama/ollama",
            documentation_url="https://ollama.ai/",
            use_cases=["local llms", "offline ai", "privacy", "development"],
            difficulty_level="beginner",
            popularity_score=9,
            tags=["local", "llm", "offline", "privacy", "easy-setup"],
            alternatives=["lmstudio", "gpt4all", "localai"]
        ),
        
        "vllm": ToolSuggestion(
            name="vLLM",
            description="High-throughput and memory-efficient LLM serving engine",
            category=ToolCategory.MODEL_SERVING,
            github_url="https://github.com/vllm-project/vllm",
            documentation_url="https://docs.vllm.ai/en/latest/",
            use_cases=["llm inference", "high throughput", "production serving"],
            difficulty_level="advanced",
            popularity_score=8,
            tags=["inference", "performance", "production", "optimization"],
            alternatives=["text-generation-inference", "tensorrt-llm", "deepspeed"]
        ),
        
        # Development Platforms
        "bolt-diy": ToolSuggestion(
            name="Bolt.diy",
            description="AI-powered full-stack development platform for rapid prototyping",
            category=ToolCategory.UI_BUILDER,
            github_url="https://github.com/stackblitz-labs/bolt.diy",
            documentation_url="https://bolt.diy/",
            use_cases=["rapid prototyping", "ai coding", "full-stack apps", "code generation"],
            difficulty_level="beginner",
            popularity_score=7,
            tags=["ai-coding", "prototyping", "full-stack", "code-generation"],
            alternatives=["v0", "cursor", "github-copilot"]
        )
    }
    
    # Keywords for intent recognition
    INTENT_KEYWORDS = {
        "chatbot": ["chat", "conversation", "dialogue", "bot", "assistant"],
        "rag": ["rag", "retrieval", "document", "knowledge", "search", "qa", "question"],
        "agent": ["agent", "autonomous", "task", "planning", "delegation", "multi-agent"],
        "ui": ["interface", "ui", "frontend", "app", "demo", "prototype", "web"],
        "workflow": ["workflow", "automation", "pipeline", "flow", "orchestration"],
        "vector": ["embedding", "vector", "similarity", "semantic", "search"],
        "local": ["local", "offline", "private", "self-hosted", "on-premise"],
        "production": ["production", "deployment", "scale", "performance", "enterprise"],
        "training": ["train", "fine-tune", "model", "dataset", "learning"],
        "analytics": ["analytics", "dashboard", "visualization", "monitoring", "metrics"]
    }

    @classmethod
    def get_all_tools(cls) -> Dict[str, ToolSuggestion]:
        """Get all available tools"""
        return cls.TOOLS
    
    @classmethod
    def get_tools_by_category(cls, category: ToolCategory) -> List[ToolSuggestion]:
        """Get tools filtered by category"""
        return [tool for tool in cls.TOOLS.values() if tool.category == category]
    
    @classmethod
    def search_tools_by_keywords(cls, keywords: List[str]) -> List[ToolSuggestion]:
        """Search tools by matching keywords"""
        keywords = [k.lower() for k in keywords]
        matching_tools = []
        
        for tool in cls.TOOLS.values():
            score = 0
            # Check name match
            if any(keyword in tool.name.lower() for keyword in keywords):
                score += 3
            
            # Check description match
            if any(keyword in tool.description.lower() for keyword in keywords):
                score += 2
            
            # Check tags match
            if any(keyword in tag for tag in tool.tags for keyword in keywords):
                score += 2
            
            # Check use cases match
            if any(keyword in use_case for use_case in tool.use_cases for keyword in keywords):
                score += 1
            
            if score > 0:
                matching_tools.append((tool, score))
        
        # Sort by score (highest first)
        matching_tools.sort(key=lambda x: x[1], reverse=True)
        return [tool for tool, score in matching_tools]

class ToolSuggestionEngine:
    """Main engine for analyzing user input and suggesting tools"""
    
    def __init__(self):
        self.tool_db = ToolDatabase()
    
    def analyze_user_intent(self, user_input: str) -> Dict[str, float]:
        """Analyze user input to determine intent"""
        user_input_lower = user_input.lower()
        intent_scores = {}
        
        for intent, keywords in self.tool_db.INTENT_KEYWORDS.items():
            score = 0
            for keyword in keywords:
                if keyword in user_input_lower:
                    # Weight longer keywords more highly
                    score += len(keyword)
            
            if score > 0:
                # Normalize score
                intent_scores[intent] = min(score / 10.0, 1.0)
        
        return intent_scores
    
    def extract_keywords_from_input(self, user_input: str) -> List[str]:
        """Extract relevant keywords from user input"""
        # Remove common stop words
        stop_words = {
            "i", "want", "to", "build", "create", "make", "develop", "need", "help",
            "with", "for", "a", "an", "the", "and", "or", "but", "in", "on", "at",
            "is", "are", "was", "were", "be", "been", "have", "has", "had", "do",
            "does", "did", "will", "would", "could", "should", "can", "may", "might"
        }
        
        # Extract words and filter out stop words
        words = re.findall(r'\b[a-zA-Z][a-zA-Z0-9]*\b', user_input.lower())
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        # Add common technology terms that might be split
        tech_terms = ["ai", "ml", "llm", "gpt", "api", "ui", "ux", "db", "sql"]
        for term in tech_terms:
            if term in user_input.lower():
                keywords.append(term)
        
        return list(set(keywords))  # Remove duplicates
    
    def suggest_tools(self, user_input: str, max_suggestions: int = 6) -> List[Dict]:
        """Main method to suggest tools based on user input"""
        # Analyze intent
        intents = self.analyze_user_intent(user_input)
        
        # Extract keywords
        keywords = self.extract_keywords_from_input(user_input)
        
        # Get tool suggestions based on keywords
        suggested_tools = self.tool_db.search_tools_by_keywords(keywords)
        
        # If we don't have enough suggestions, add popular tools based on intent
        if len(suggested_tools) < max_suggestions:
            self._add_intent_based_suggestions(suggested_tools, intents, max_suggestions)
        
        # Format the response
        formatted_suggestions = []
        for tool in suggested_tools[:max_suggestions]:
            formatted_suggestions.append({
                "name": tool.name,
                "description": tool.description,
                "category": tool.category.value,
                "github_url": tool.github_url,
                "documentation_url": tool.documentation_url,
                "use_cases": tool.use_cases,
                "difficulty_level": tool.difficulty_level,
                "popularity_score": tool.popularity_score,
                "tags": tool.tags,
                "alternatives": tool.alternatives
            })
        
        return formatted_suggestions
    
    def _add_intent_based_suggestions(self, current_suggestions: List[ToolSuggestion], 
                                    intents: Dict[str, float], max_suggestions: int):
        """Add suggestions based on detected intents"""
        current_names = {tool.name for tool in current_suggestions}
        
        # Intent to tool mapping
        intent_tool_mapping = {
            "chatbot": ["langchain", "chainlit", "streamlit", "autogen"],
            "rag": ["llamaindex", "langchain", "chroma", "weaviate"],
            "agent": ["autogpt", "crewai", "autogen", "langchain"],
            "ui": ["streamlit", "gradio", "chainlit", "bolt-diy"],
            "workflow": ["dify", "flowise", "langflow"],
            "vector": ["chroma", "pinecone", "weaviate"],
            "local": ["ollama", "chroma", "dify"],
            "production": ["pinecone", "vllm", "weaviate"]
        }
        
        # Sort intents by score
        sorted_intents = sorted(intents.items(), key=lambda x: x[1], reverse=True)
        
        for intent, score in sorted_intents:
            if len(current_suggestions) >= max_suggestions:
                break
                
            if intent in intent_tool_mapping:
                for tool_name in intent_tool_mapping[intent]:
                    if tool_name in self.tool_db.TOOLS and tool_name not in current_names:
                        current_suggestions.append(self.tool_db.TOOLS[tool_name])
                        current_names.add(tool_name)
                        if len(current_suggestions) >= max_suggestions:
                            break
    
    def get_tool_alternatives(self, tool_name: str) -> List[Dict]:
        """Get alternative tools for a given tool"""
        tool_name_lower = tool_name.lower()
        for name, tool in self.tool_db.TOOLS.items():
            if name.lower() == tool_name_lower or tool.name.lower() == tool_name_lower:
                alternatives = []
                for alt_name in tool.alternatives:
                    if alt_name in self.tool_db.TOOLS:
                        alt_tool = self.tool_db.TOOLS[alt_name]
                        alternatives.append({
                            "name": alt_tool.name,
                            "description": alt_tool.description,
                            "category": alt_tool.category.value,
                            "github_url": alt_tool.github_url,
                            "difficulty_level": alt_tool.difficulty_level,
                            "popularity_score": alt_tool.popularity_score
                        })
                return alternatives
        return []

# Global tool suggestion engine instance
tool_suggestion_engine = ToolSuggestionEngine()
