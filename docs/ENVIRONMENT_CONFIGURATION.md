# Environment Configuration Guide

This guide explains how to configure environment variables for both the backend and frontend components of the AI Orchestrator project.

## 📋 Overview

The AI Orchestrator uses environment variables to manage configuration across different deployment environments (development, staging, production). This approach provides:

- **Security**: Sensitive data like API tokens are not hardcoded
- **Flexibility**: Different configurations for different environments
- **Portability**: Easy deployment across various platforms

## 🔧 Backend Configuration

### Location
- Template: `backend/.env.template`
- Active: `backend/.env`

### Required Variables

#### API Tokens
```bash
# GitHub API Integration
GITHUB_TOKEN=your_github_personal_access_token_here

# HuggingFace API Integration  
HUGGINGFACE_TOKEN=your_huggingface_api_token_here
```

#### CORS Configuration
```bash
# Allowed origins for CORS (comma-separated)
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:80,http://localhost

# Enable credentials in CORS
ALLOW_CREDENTIALS=true
```

#### Application Settings
```bash
# Environment type
PYTHON_ENV=development

# Logging configuration
LOG_LEVEL=INFO
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s

# API Configuration
API_VERSION=v1
MAX_REQUEST_SIZE=10485760
REQUEST_TIMEOUT=30
```

#### Security Settings
```bash
# JWT Secret (generate a strong random string)
JWT_SECRET=your-super-secret-jwt-key-change-this

# Session configuration
SESSION_TIMEOUT=3600
SECURE_COOKIES=false
```

### Setup Instructions

1. Copy the template:
   ```bash
   cp backend/.env.template backend/.env
   ```

2. Edit `backend/.env` and replace placeholder values:
   - Get GitHub token from: https://github.com/settings/tokens
   - Get HuggingFace token from: https://huggingface.co/settings/tokens
   - Generate a strong JWT secret

3. Verify configuration:
   ```bash
   ./scripts/verify-environment.sh
   ```

## 🎨 Frontend Configuration

### Location
- Template: `frontend/orchestrator-ui/.env.template`
- Active: `frontend/orchestrator-ui/.env`

### Required Variables

#### API Configuration
```bash
# Backend API URL (React App format)
REACT_APP_API_URL=http://localhost:8000

# Backend API URL (Vite format - for future compatibility)
VITE_BACKEND_API_URL=http://localhost:8000

# API Endpoints
REACT_APP_CHAT_ENDPOINT=/chat
REACT_APP_HEALTH_ENDPOINT=/health

# API Settings
REACT_APP_API_TIMEOUT=30000
REACT_APP_API_RETRIES=3
```

#### Application Settings
```bash
# Debug mode
REACT_APP_DEBUG_MODE=true

# Application theme
REACT_APP_THEME=dark

# Build configuration
GENERATE_SOURCEMAP=true
REACT_APP_VERSION=1.0.0
```

#### Feature Flags
```bash
# Enable/disable integrations
REACT_APP_ENABLE_GITHUB_INTEGRATION=true
REACT_APP_ENABLE_HUGGINGFACE_INTEGRATION=true
REACT_APP_ENABLE_WORKFLOW_BUILDER=true

# UI Features
REACT_APP_ENABLE_ANALYTICS=false
REACT_APP_ENABLE_NOTIFICATIONS=true
```

#### Vite Compatibility (Future-proofing)
```bash
# Vite equivalents (for migration to Vite)
VITE_DEBUG=true
VITE_THEME=dark
VITE_API_TIMEOUT=30000
VITE_ENABLE_GITHUB=true
VITE_ENABLE_HUGGINGFACE=true
VITE_ENABLE_ANALYTICS=false
```

### Setup Instructions

1. Copy the template:
   ```bash
   cp frontend/orchestrator-ui/.env.template frontend/orchestrator-ui/.env
   ```

2. Edit `frontend/orchestrator-ui/.env`:
   - Set `REACT_APP_API_URL` to your backend URL
   - Configure feature flags as needed
   - Adjust theme and debug settings

## 🐳 Docker Environment

### docker-compose.yml Environment

The Docker Compose configuration uses environment files:

```yaml
services:
  backend:
    env_file:
      - backend/.env
    environment:
      - PYTHON_ENV=production
      
  frontend:
    env_file:
      - frontend/orchestrator-ui/.env
```

### Production Considerations

1. **Security**:
   - Use strong, unique tokens
   - Set `PYTHON_ENV=production` 
   - Disable debug mode: `REACT_APP_DEBUG_MODE=false`
   - Use HTTPS URLs for production

2. **Performance**:
   - Set appropriate timeouts
   - Configure logging levels
   - Enable production optimizations

3. **CORS**:
   - Update `ALLOWED_ORIGINS` with your domain
   - Set `ALLOW_CREDENTIALS=true` if needed

## 🔍 Environment Variables Reference

### Backend Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `GITHUB_TOKEN` | string | - | GitHub API personal access token |
| `HUGGINGFACE_TOKEN` | string | - | HuggingFace API token |
| `ALLOWED_ORIGINS` | string | localhost | Comma-separated CORS origins |
| `PYTHON_ENV` | string | development | Environment type |
| `LOG_LEVEL` | string | INFO | Logging level |
| `JWT_SECRET` | string | - | JWT signing secret |
| `API_VERSION` | string | v1 | API version |
| `REQUEST_TIMEOUT` | int | 30 | Request timeout in seconds |

### Frontend Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `REACT_APP_API_URL` | string | http://localhost:8000 | Backend API base URL |
| `REACT_APP_DEBUG_MODE` | boolean | false | Enable debug logging |
| `REACT_APP_THEME` | string | dark | UI theme |
| `REACT_APP_API_TIMEOUT` | int | 30000 | API timeout in milliseconds |
| `REACT_APP_ENABLE_GITHUB_INTEGRATION` | boolean | true | Enable GitHub features |
| `REACT_APP_ENABLE_HUGGINGFACE_INTEGRATION` | boolean | true | Enable HuggingFace features |

## 🚀 Quick Start

1. **Copy templates**:
   ```bash
   cp backend/.env.template backend/.env
   cp frontend/orchestrator-ui/.env.template frontend/orchestrator-ui/.env
   ```

2. **Configure API tokens**:
   - Edit `backend/.env` with your GitHub and HuggingFace tokens
   - Update `frontend/orchestrator-ui/.env` with backend URL

3. **Verify configuration**:
   ```bash
   ./scripts/verify-environment.sh
   ```

4. **Start application**:
   ```bash
   docker-compose up --build
   ```

## 🔧 Troubleshooting

### Common Issues

1. **CORS Errors**:
   - Check `ALLOWED_ORIGINS` in backend/.env
   - Ensure frontend URL is included

2. **API Connection Failed**:
   - Verify `REACT_APP_API_URL` points to correct backend
   - Check if backend is running on specified port

3. **Token Authentication Failed**:
   - Verify API tokens are valid
   - Check token permissions (GitHub: repo access, HuggingFace: read)

4. **Environment Variables Not Loading**:
   - Ensure .env files exist (not just .template)
   - Restart Docker containers after changes
   - Check variable names match exactly (case-sensitive)

### Debug Commands

```bash
# Check if environment files exist
ls -la backend/.env frontend/orchestrator-ui/.env

# Verify Docker environment loading
docker-compose config

# Check running containers
docker-compose ps

# View container logs
docker-compose logs backend
docker-compose logs frontend
```

## 📚 Additional Resources

- [GitHub Personal Access Tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token)
- [HuggingFace API Tokens](https://huggingface.co/docs/hub/security-tokens)
- [React Environment Variables](https://create-react-app.dev/docs/adding-custom-environment-variables/)
- [Docker Compose Environment](https://docs.docker.com/compose/environment-variables/)
