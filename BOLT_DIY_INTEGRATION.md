# 🔧 Bolt.diy Integration Guide

## Overview

The AI Orchestrator now includes **Bolt.diy** as a specialized LLM provider for code generation and development workflows. This integration provides enhanced coding capabilities through the Bolt.diy platform.

## 🚀 Features

### ✅ **Core Integration**
- **Bolt.diy as LLM Provider** - Use Bolt.diy models alongside OpenAI, Anthropic, and HuggingFace
- **Token/Cost Tracking** - Same cost tracking system as other providers
- **Frontend Provider Toggle** - Select Bolt.diy models from the UI
- **Automatic Code Detection** - Smart routing for code-related requests

### ✅ **Available Models**
- **bolt-gpt-4** - GPT-4 optimized for code generation
- **bolt-claude-3** - Claude 3 optimized for development workflows  
- **bolt-codellama** - CodeLlama specialized for coding tasks

### ✅ **Capabilities**
- Code generation
- Project scaffolding  
- Debugging assistance
- Code refactoring
- Documentation generation
- Testing frameworks
- Deployment scripts

## 🔧 Setup Instructions

### 1. **Backend Configuration**

Add Bolt.diy configuration to your environment file:

```bash
# Backend/.env
BOLT_DIY_API_URL=http://localhost:8001
BOLT_DIY_API_KEY=your_bolt_diy_api_key_here
```

### 2. **Start Bolt.diy Service**

Ensure Bolt.diy is running and accessible:

```bash
# Check if Bolt.diy is running
curl http://localhost:8001/health

# Expected response
{
  "status": "healthy",
  "service": "bolt_diy"
}
```

### 3. **Verify Integration**

Check the integration status:

```bash
# Backend health check
curl http://localhost:8000/health

# Response should include bolt_diy: true
{
  "status": "healthy",
  "services": {
    "bolt_diy": true
  }
}
```

## 🎯 API Endpoints

### **General Chat with Bolt.diy Models**
```bash
POST /chat
{
  "message": "Create a React component for user authentication",
  "model_id": "bolt-gpt-4",
  "temperature": 0.7,
  "max_tokens": 2000
}
```

### **Dedicated Code Generation**
```bash
POST /bolt/generate
{
  "prompt": "Create a Python function for data validation",
  "model": "bolt-gpt-4",
  "language": "python",
  "temperature": 0.7
}
```

### **Project Creation**
```bash
POST /bolt/project
{
  "description": "A modern web application with authentication",
  "technology_stack": ["React", "Node.js", "Express", "MongoDB"],
  "project_type": "web_app"
}
```

### **Available Models**
```bash
GET /bolt/models
```

### **Health Check**
```bash
GET /bolt/health
```

### **Capabilities**
```bash
GET /bolt/capabilities
```

## 🎨 Frontend Usage

### **Model Selection**
The frontend automatically includes Bolt.diy models in the model selector:

```javascript
// Available in model dropdown
- Bolt GPT-4 (Bolt.diy)
- Bolt Claude 3 (Bolt.diy)  
- Bolt CodeLlama (Bolt.diy)
```

### **Dedicated Bolt.diy Tab**
When Bolt.diy is healthy, a dedicated tab appears with:

- **Quick Code Generation** - Generate components, functions, etc.
- **Project Creation** - Scaffold complete projects
- **Capability Overview** - See available features
- **Quick Actions** - Pre-built coding prompts

### **Smart Code Detection**
The system automatically routes code-related requests to Bolt.diy when using Bolt.diy models:

```javascript
// Triggers code generation mode
"Create a React component"
"Implement a sorting algorithm"
"Debug this function"
"Write unit tests"
```

## 📊 Cost Tracking

Bolt.diy models include the same cost tracking as other providers:

```json
{
  "token_info": {
    "input_tokens": 45,
    "output_tokens": 256,
    "total_tokens": 301,
    "estimated_cost": 0.0182,
    "cost_per_input_token": 0.00003,
    "cost_per_output_token": 0.00006
  }
}
```

## 🔧 Advanced Configuration

### **Custom Bolt.diy URL**
```bash
# For remote Bolt.diy instances
BOLT_DIY_API_URL=https://your-bolt-instance.com
```

### **API Key Authentication**
```bash
# If your Bolt.diy instance requires authentication
BOLT_DIY_API_KEY=your_secret_api_key
```

### **Timeout Configuration**
```bash
# Adjust timeout for large code generation
BOLT_DIY_TIMEOUT=60
```

## 🧪 Testing the Integration

### **1. Basic Health Check**
```bash
curl http://localhost:8000/bolt/health
```

### **2. Generate Simple Code**
```bash
curl -X POST http://localhost:8000/bolt/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Create a Hello World function in Python",
    "model": "bolt-gpt-4",
    "language": "python"
  }'
```

### **3. Frontend Test**
1. Open the AI Orchestrator UI
2. Look for the ⚡ Bolt.diy tab (appears when healthy)
3. Try the "Generate Component" quick action
4. Verify code appears in chat

## 🐛 Troubleshooting

### **Bolt.diy Not Available**
```bash
# Check if service is running
lsof -i :8001

# Check logs
curl http://localhost:8001/health
```

### **No Bolt.diy Tab in Frontend**
- Verify `boltDiyHealthy` state is true
- Check browser console for errors
- Confirm backend `/bolt/health` returns healthy

### **Code Generation Fails**
- Check Bolt.diy service logs
- Verify API key if required
- Test with simple prompts first

### **Models Not Loading**
- Confirm `/bolt/models` endpoint works
- Check network connectivity
- Verify CORS settings

## 📚 Example Use Cases

### **React Component Generation**
```javascript
// Frontend usage
generateCodeWithBolt('Create a responsive navbar component', 'javascript')
```

### **Python Function Creation**
```bash
# API usage
POST /bolt/generate
{
  "prompt": "Create a function to validate email addresses",
  "language": "python",
  "model": "bolt-codellama"
}
```

### **Full Project Scaffolding**
```bash
# API usage
POST /bolt/project
{
  "description": "A task management application with real-time updates",
  "technology_stack": ["React", "TypeScript", "Socket.io", "Node.js"],
  "project_type": "web_app"
}
```

## 🎉 Benefits

- **Specialized Code Generation** - Purpose-built for development tasks
- **Seamless Integration** - Works alongside existing LLM providers
- **Cost Effective** - Competitive pricing for code generation
- **Rich Capabilities** - Beyond simple code generation to full project creation
- **Developer Friendly** - Optimized for developer workflows

Your AI Orchestrator now has enhanced coding capabilities through Bolt.diy integration! 🚀
