# Backend Environment Configuration Guide

## 🎯 **Overview**

This guide explains the environment configuration for the FastAPI backend, including required API tokens and optional settings.

## 📋 **Required Environment Variables**

✅ **GITHUB_API_TOKEN** - GitHub API access token  
✅ **HUGGINGFACE_API_TOKEN** - HuggingFace API access token  
✅ **APP_ENV** - Application environment (development/production)  
✅ **FRONTEND_URL** - Frontend URL for CORS configuration  

## 📁 **Configuration Files**

```
backend/
├── .env.template          # Comprehensive template with all options
├── .env                   # Minimal working configuration
└── main.py               # Updated to use environment variables
```

## 🔑 **API Token Setup**

### **GitHub API Token**

1. **Get your token**: https://github.com/settings/tokens
2. **Permissions needed**: `public_repo` (for public repositories)
3. **Rate limits**: 
   - **Authenticated**: 5,000 requests/hour
   - **Unauthenticated**: 60 requests/hour

```bash
# Set in .env
GITHUB_API_TOKEN=ghp_your_actual_token_here
```

### **HuggingFace API Token**

1. **Get your token**: https://huggingface.co/settings/tokens
2. **Permissions needed**: Read access to public models
3. **Rate limits**: Higher limits with authentication

```bash
# Set in .env
HUGGINGFACE_API_TOKEN=hf_your_actual_token_here
```

## ⚙️ **Environment Configuration**

### **Minimal Setup (.env)**

```bash
# Required API Tokens
GITHUB_API_TOKEN=your_github_token_here
HUGGINGFACE_API_TOKEN=your_huggingface_token_here

# Application Environment
APP_ENV=development
FRONTEND_URL=http://localhost:3000

# Server Settings
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Python Runtime
PYTHONPATH=/app
PYTHONUNBUFFERED=1
```

### **Production Configuration**

```bash
# API Tokens (keep these secure!)
GITHUB_API_TOKEN=ghp_production_token
HUGGINGFACE_API_TOKEN=hf_production_token

# Production Environment
APP_ENV=production
FRONTEND_URL=https://yourdomain.com

# Server Settings
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=false

# CORS for Production
CORS_ORIGINS=https://yourdomain.com

# Security
DEBUG=false
LOG_LEVEL=WARNING
```

## 🚀 **Backend Code Updates**

### **Environment Loading**

The backend now automatically loads and validates environment variables:

```python
# Environment validation with warnings
GITHUB_API_TOKEN = os.getenv("GITHUB_API_TOKEN")
if not GITHUB_API_TOKEN or GITHUB_API_TOKEN == "your_github_token_here":
    print("⚠️  WARNING: GITHUB_API_TOKEN not set. GitHub search may be limited.")
```

### **Dynamic CORS Configuration**

```python
# CORS origins from environment
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, ...)
```

### **Health Check Endpoint**

New `/health` endpoint shows configuration status:

```json
{
  "status": "healthy",
  "environment": "development",
  "version": "1.0.0",
  "api_tokens": {
    "github": true,
    "huggingface": true
  }
}
```

## 🔍 **API Integration Updates**

### **GitHub Search Enhancement**

- **Authenticated API**: Uses token for higher rate limits
- **Configurable results**: `GITHUB_MAX_RESULTS` environment variable
- **Rate limit awareness**: Logs authentication status

### **HuggingFace Search Enhancement**

- **Authenticated API**: Uses token for better access
- **Configurable results**: `HUGGINGFACE_MAX_RESULTS` environment variable
- **Fallback handling**: Graceful degradation if API fails

## 🛠️ **Setup Instructions**

### **Step 1: Get API Tokens**

```bash
# 1. GitHub Token
# Go to: https://github.com/settings/tokens
# Create token with 'public_repo' scope

# 2. HuggingFace Token  
# Go to: https://huggingface.co/settings/tokens
# Create token with read access
```

### **Step 2: Configure Environment**

```bash
# Copy template to working file
cp backend/.env.template backend/.env

# Edit with your actual tokens
nano backend/.env
```

### **Step 3: Verify Configuration**

```bash
# Start the backend
cd backend
python main.py

# Check health endpoint
curl http://localhost:8000/health

# Should show:
# "api_tokens": {"github": true, "huggingface": true}
```

## 📊 **Environment Validation**

### **Startup Checks**

The backend now performs validation on startup:

```
⚠️  WARNING: GITHUB_API_TOKEN not set. GitHub search may be limited.
⚠️  WARNING: HUGGINGFACE_API_TOKEN not set. HuggingFace search may be limited.
```

### **Health Check Response**

```bash
curl http://localhost:8000/health
```

```json
{
  "status": "healthy",
  "environment": "development", 
  "version": "1.0.0",
  "cors_origins": ["http://localhost:3000"],
  "api_tokens": {
    "github": false,
    "huggingface": false
  }
}
```

## 🔧 **Troubleshooting**

### **Common Issues**

1. **API tokens not working**:
   ```bash
   # Check if tokens are set correctly
   echo $GITHUB_API_TOKEN
   
   # Verify token permissions
   curl -H "Authorization: token $GITHUB_API_TOKEN" https://api.github.com/user
   ```

2. **CORS errors**:
   ```bash
   # Check CORS origins configuration
   curl http://localhost:8000/health | jq .cors_origins
   
   # Update CORS_ORIGINS in .env
   CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
   ```

3. **Environment not loading**:
   ```bash
   # Check .env file location (must be in backend/ directory)
   ls -la backend/.env
   
   # Verify no spaces around = in .env
   cat backend/.env | grep "="
   ```

### **Debug Commands**

```bash
# Check environment loading
python -c "
import os
from dotenv import load_dotenv
load_dotenv()
print('GitHub token:', bool(os.getenv('GITHUB_API_TOKEN')))
print('HF token:', bool(os.getenv('HUGGINGFACE_API_TOKEN')))
"

# Test API endpoints
curl http://localhost:8000/
curl http://localhost:8000/health
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"message":"test"}'
```

## 🌍 **Docker Integration**

The environment configuration works seamlessly with Docker:

```yaml
# docker-compose.yml
services:
  backend:
    build: ./backend
    env_file:
      - ./backend/.env
    environment:
      - APP_ENV=production
```

## 🔒 **Security Best Practices**

1. **Never commit tokens**: Add `.env` to `.gitignore`
2. **Use different tokens**: Separate dev/prod tokens
3. **Rotate regularly**: Update tokens periodically
4. **Monitor usage**: Check API usage in GitHub/HF dashboards
5. **Limit permissions**: Use minimal required scopes

## ✅ **Verification Checklist**

- [ ] GitHub API token obtained and set
- [ ] HuggingFace API token obtained and set
- [ ] `.env` file created from template
- [ ] Backend starts without warnings
- [ ] Health check shows tokens configured
- [ ] API endpoints work with authentication
- [ ] CORS configured for frontend URL
- [ ] Production environment variables set

**Status: ✅ Complete Backend Environment Configuration with API Token Integration!**
