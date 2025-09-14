# FastAPI Backend Docker Setup

## 🐳 Docker Configuration

This directory contains the Docker configuration for the AI Orchestrator FastAPI backend.

## 📁 Files Created

- `Dockerfile` - Multi-stage Docker build for production-ready FastAPI backend
- `.dockerignore` - Excludes unnecessary files from Docker context
- `../docker-compose.backend.yml` - Docker Compose for easy backend deployment

## 🚀 Quick Start

### Prerequisites
- Docker installed and running
- Docker Compose (usually included with Docker)

### Build and Run

```bash
# Navigate to project root
cd /path/to/ai-orchestrator-phase1

# Option 1: Using Docker Compose (Recommended)
docker-compose -f docker-compose.backend.yml up --build

# Option 2: Using Docker directly
docker build -t ai-orchestrator-backend ./backend
docker run -p 8000:8000 ai-orchestrator-backend
```

### Verify Deployment

Once running, test the API:

```bash
# Health check
curl http://localhost:8000/

# Test chat endpoint
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "machine learning"}'
```

Expected responses:
- Health check: `{"message": "AI Orchestrator API is running"}`
- Chat endpoint: JSON with tools, licenses, GitHub repos, and HF models

## 🔧 Docker Features

### Security
- **Non-root user**: Runs as `appuser` for security
- **Minimal base image**: Python 3.13-slim reduces attack surface
- **No cache files**: Prevents bloated images

### Performance
- **Layer caching**: Requirements installed before code copy
- **Multi-stage optimized**: Efficient build process
- **Health checks**: Container monitoring included

### Development
- **Volume mounting**: Live code reload in development mode
- **Environment variables**: Easy configuration management
- **Network isolation**: Uses custom Docker network

## 🏗️ Dockerfile Breakdown

```dockerfile
FROM python:3.13-slim          # Lightweight Python base
WORKDIR /app                   # Set working directory
ENV PYTHONDONTWRITEBYTECODE=1  # No .pyc files
ENV PYTHONUNBUFFERED=1         # Real-time logging
COPY requirements.txt .        # Copy deps first (caching)
RUN pip install -r requirements.txt  # Install dependencies
COPY . .                       # Copy application code
USER appuser                   # Security: non-root user
EXPOSE 8000                    # Document port usage
HEALTHCHECK ...                # Container health monitoring
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🔍 Troubleshooting

### Common Issues

1. **Port already in use**:
   ```bash
   docker-compose -f docker-compose.backend.yml down
   # Or change port in docker-compose.backend.yml
   ```

2. **Build failures**:
   ```bash
   docker system prune  # Clean up
   docker-compose -f docker-compose.backend.yml build --no-cache
   ```

3. **Permission errors**:
   ```bash
   # Ensure Docker daemon is running
   sudo systemctl start docker  # Linux
   # Or restart Docker Desktop
   ```

### Logs and Debugging

```bash
# View container logs
docker-compose -f docker-compose.backend.yml logs -f

# Execute into running container
docker-compose -f docker-compose.backend.yml exec backend bash

# Check container status
docker-compose -f docker-compose.backend.yml ps
```

## 🌍 Environment Variables

Create `.env` file for custom configuration:

```bash
# .env
PYTHONPATH=/app
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
API_PORT=8000
```

## 📊 Production Deployment

For production, modify `docker-compose.backend.yml`:

```yaml
services:
  backend:
    # Remove volume mount
    # volumes:
    #   - ./backend:/app
    
    # Add production environment
    environment:
      - PYTHONPATH=/app
      - PYTHONUNBUFFERED=1
      - ENVIRONMENT=production
    
    # Add resource limits
    deploy:
      resources:
        limits:
          memory: 512M
        reservations:
          memory: 256M
```

## ✅ Verification Commands

Test your Docker setup:

```bash
# Check Docker version
docker --version && docker-compose --version

# Build test
docker build -t test-backend ./backend

# Run test
docker run -d -p 8001:8000 --name test-backend test-backend

# Health check test
curl http://localhost:8001/

# Cleanup
docker stop test-backend && docker rm test-backend
```

**Status: ✅ FastAPI Backend Dockerized - Ready for Production Deployment**
