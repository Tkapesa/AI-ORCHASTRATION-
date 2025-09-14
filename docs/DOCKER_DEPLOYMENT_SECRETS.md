# Docker Registry & Deployment Secrets Setup

This guide explains how to configure the required secrets for Docker image building and deployment in your GitHub repository.

## 🔐 Required Secrets

### Docker Hub Configuration

1. **Go to Docker Hub**: https://hub.docker.com/
2. **Create Account**: If you don't have one already
3. **Create Access Token**:
   - Go to Account Settings → Security
   - Click "New Access Token"
   - Name: `GitHub Actions CI/CD`
   - Permissions: `Read, Write, Delete`
   - Copy the generated token

4. **Add to GitHub Secrets**:
   - Go to your GitHub repository
   - Settings → Secrets and variables → Actions
   - Add the following secrets:

```bash
# Docker Hub Credentials
DOCKERHUB_USERNAME=your_dockerhub_username
DOCKERHUB_TOKEN=your_dockerhub_access_token
```

### GitHub Container Registry (GHCR)

GitHub Container Registry is automatically configured using `GITHUB_TOKEN`. No additional setup required!

Your images will be available at:
- `ghcr.io/your-username/ai-orchestrator-backend`
- `ghcr.io/your-username/ai-orchestrator-frontend`

### Deployment Environment URLs

Add these secrets for staging and production deployment validation:

```bash
# Staging Environment
STAGING_BACKEND_URL=https://staging-api.ai-orchestrator.com
STAGING_FRONTEND_URL=https://staging.ai-orchestrator.com

# Production Environment  
PRODUCTION_BACKEND_URL=https://api.ai-orchestrator.com
PRODUCTION_FRONTEND_URL=https://ai-orchestrator.com
```

### Optional: Notification Secrets

```bash
# Slack Integration
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK

# Discord Integration
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/YOUR/DISCORD/WEBHOOK

# Email Notifications
SMTP_SERVER=smtp.gmail.com
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

## 🐳 Generated Docker Images

The CI/CD pipeline will create and push the following images:

### Docker Hub Images
```bash
# Backend Service
your-username/ai-orchestrator-backend:latest
your-username/ai-orchestrator-backend:main-abc1234
your-username/ai-orchestrator-backend:2025.09.11-abc1234

# Frontend Service
your-username/ai-orchestrator-frontend:latest
your-username/ai-orchestrator-frontend:main-abc1234
your-username/ai-orchestrator-frontend:2025.09.11-abc1234
```

### GitHub Container Registry Images
```bash
# Backend Service
ghcr.io/your-username/ai-orchestrator-backend:latest
ghcr.io/your-username/ai-orchestrator-backend:main-abc1234

# Frontend Service
ghcr.io/your-username/ai-orchestrator-frontend:latest
ghcr.io/your-username/ai-orchestrator-frontend:main-abc1234
```

## 🚀 Image Features

### Multi-Platform Support
- **Linux AMD64**: For standard x86_64 servers
- **Linux ARM64**: For ARM-based servers (AWS Graviton, Apple Silicon)

### Optimized Builds
- **Multi-stage builds**: Smaller production images
- **Layer caching**: Faster subsequent builds
- **Security scanning**: Vulnerability-free images
- **Metadata labels**: Proper image tagging and attribution

### Production Ready
- **Health checks**: Built-in container health monitoring
- **Non-root user**: Security best practices
- **Environment configuration**: Flexible deployment options
- **Graceful shutdown**: Proper signal handling

## 🔧 Using the Images

### Docker Compose (Recommended)

```yaml
version: '3.8'
services:
  backend:
    image: your-username/ai-orchestrator-backend:latest
    environment:
      - PYTHON_ENV=production
      - GITHUB_TOKEN=${GITHUB_TOKEN}
      - HUGGINGFACE_TOKEN=${HUGGINGFACE_TOKEN}
    ports:
      - "8000:8000"
    restart: unless-stopped
    
  frontend:
    image: your-username/ai-orchestrator-frontend:latest
    environment:
      - REACT_APP_API_URL=http://localhost:8000
    ports:
      - "3000:3000"
    restart: unless-stopped
    depends_on:
      - backend
```

### Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-orchestrator-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-orchestrator-backend
  template:
    metadata:
      labels:
        app: ai-orchestrator-backend
    spec:
      containers:
      - name: backend
        image: your-username/ai-orchestrator-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: PYTHON_ENV
          value: production
        - name: GITHUB_TOKEN
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: github-token
```

### Docker Run Commands

```bash
# Backend
docker run -d \
  --name ai-orchestrator-backend \
  -p 8000:8000 \
  -e PYTHON_ENV=production \
  -e GITHUB_TOKEN=your_token \
  -e HUGGINGFACE_TOKEN=your_token \
  your-username/ai-orchestrator-backend:latest

# Frontend
docker run -d \
  --name ai-orchestrator-frontend \
  -p 3000:3000 \
  -e REACT_APP_API_URL=http://localhost:8000 \
  your-username/ai-orchestrator-frontend:latest
```

## 🔍 Verification Steps

### 1. Check Secret Configuration
```bash
# In your GitHub repository
# Settings → Secrets and variables → Actions
# Verify these secrets exist:
# - DOCKERHUB_USERNAME
# - DOCKERHUB_TOKEN
```

### 2. Trigger Build
```bash
# Push to main branch
git push origin main

# Check Actions tab for workflow execution
# Verify Docker images are built and pushed
```

### 3. Verify Images
```bash
# Check Docker Hub
https://hub.docker.com/r/your-username/ai-orchestrator-backend
https://hub.docker.com/r/your-username/ai-orchestrator-frontend

# Check GitHub Container Registry
https://github.com/your-username/your-repo/pkgs/container/ai-orchestrator-backend
https://github.com/your-username/your-repo/pkgs/container/ai-orchestrator-frontend
```

### 4. Test Images Locally
```bash
# Pull and test backend
docker pull your-username/ai-orchestrator-backend:latest
docker run -p 8000:8000 your-username/ai-orchestrator-backend:latest

# Pull and test frontend
docker pull your-username/ai-orchestrator-frontend:latest
docker run -p 3000:3000 your-username/ai-orchestrator-frontend:latest
```

## 🛡️ Security Best Practices

### 1. Secret Management
- ✅ Use GitHub Secrets for sensitive data
- ✅ Never commit credentials to code
- ✅ Rotate tokens regularly
- ✅ Use least-privilege access tokens

### 2. Image Security
- ✅ Scan images for vulnerabilities
- ✅ Use minimal base images
- ✅ Run containers as non-root user
- ✅ Keep images updated

### 3. Registry Security
- ✅ Use private registries for sensitive applications
- ✅ Enable vulnerability scanning
- ✅ Implement image signing
- ✅ Monitor image access

## 🔄 Deployment Workflow

```mermaid
graph TD
    A[Push to main] --> B[Run Tests]
    B --> C[Security Scan]
    C --> D[Build Docker Images]
    D --> E[Push to Docker Hub]
    D --> F[Push to GHCR]
    E --> G[Deploy to Staging]
    F --> G
    G --> H[Smoke Tests]
    H --> I[Deploy to Production]
```

## 📞 Troubleshooting

### Docker Login Issues
```bash
# Test Docker Hub login locally
docker login
# Enter your DOCKERHUB_USERNAME and DOCKERHUB_TOKEN

# Test image pull
docker pull your-username/ai-orchestrator-backend:latest
```

### Build Failures
```bash
# Check GitHub Actions logs
# Go to Actions tab → Failed workflow → Docker build job
# Look for specific error messages

# Common issues:
# - Missing secrets
# - Invalid Dockerfile
# - Network timeouts
# - Insufficient permissions
```

### Deployment Issues
```bash
# Verify images exist
docker manifest inspect your-username/ai-orchestrator-backend:latest

# Test local deployment
docker-compose -f docker-compose.production.yml up
```

---

**Ready for Production Deployment** 🚀

Your Docker images are now automatically built, scanned, and published on every push to main branch!
