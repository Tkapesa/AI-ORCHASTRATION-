# AI Orchestrator - Project Structure & Docker Guide

## 🏗️ Project Architecture

```
ai-orchestrator-phase1/
├── 📁 backend/                     # FastAPI Backend Service
│   ├── Dockerfile                  # Backend container configuration
│   ├── main.py                     # FastAPI application
│   ├── requirements.txt            # Python dependencies
│   └── utils/                      # GitHub & HuggingFace tools
├── 📁 frontend/orchestrator-ui/    # React Frontend Service
│   ├── Dockerfile                  # Frontend container configuration
│   ├── src/App.js                  # Main React component
│   ├── package.json               # Node.js dependencies
│   └── public/                     # Static assets
├── 📁 nginx/                       # Reverse Proxy Service
│   ├── Dockerfile                  # Nginx container configuration
│   ├── nginx.conf                  # Main nginx configuration
│   ├── default.conf               # Server routing rules
│   └── logs/                       # Nginx access logs
├── docker-compose.yml              # Production orchestration
├── docker-compose.dev.yml          # Development overrides
├── docker-compose.backend.yml      # Backend-only deployment
├── docker-start.sh                 # Interactive deployment script
└── .env.example                    # Environment configuration template
```

## 🚀 Quick Start

### Production Mode (Recommended)
```bash
# Start the complete stack with Nginx reverse proxy
./docker-start.sh
# Choose option 1

# Or directly with docker-compose
docker-compose up --build
```

**Access Points:**
- **Main Application**: http://localhost (Frontend)
- **API Endpoints**: http://localhost/api/ (Backend via proxy)
- **Health Check**: http://localhost/health

### Development Mode
```bash
# Start with all services exposed for development
./docker-start.sh
# Choose option 2

# Or directly with docker-compose
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

**Access Points:**
- **Nginx Proxy**: http://localhost:8080
- **Frontend Direct**: http://localhost:3000
- **Backend Direct**: http://localhost:8000

## 🔀 Service Architecture

### Routing Structure

```
http://localhost/
├── / (root)                    → Frontend (React SPA)
├── /api/*                      → Backend (FastAPI) 
├── /health                     → Nginx health check
└── /static/*                   → Frontend assets (cached)
```

### Container Communication

```
Internet → Nginx (Port 80) → Frontend (Port 3000)
                           → Backend (Port 8000) via /api/*
```

## 🐳 Docker Services

### 1. Backend Service (`ai-orchestrator-backend`)
- **Base Image**: python:3.13-slim
- **Port**: 8000 (internal)
- **Features**:
  - FastAPI with GitHub & HuggingFace integration
  - Health checks and CORS configuration
  - Non-root user execution for security

### 2. Frontend Service (`ai-orchestrator-frontend`)
- **Base Image**: node:18-alpine (multi-stage)
- **Port**: 3000 (internal)
- **Features**:
  - React 19 with n8n-style professional UI
  - Environment-based API configuration
  - Static asset optimization

### 3. Nginx Service (`ai-orchestrator-nginx`)
- **Base Image**: nginx:alpine
- **Port**: 80 (exposed)
- **Features**:
  - Reverse proxy with API routing
  - Static asset caching
  - Security headers and GZIP compression

## ⚙️ Environment Configuration

### Production Environment
```bash
# Copy and modify environment file
cp .env.example .env

# Key variables:
REACT_APP_API_URL=/api          # Use proxy path in production
CORS_ORIGINS=http://localhost   # Set allowed origins
```

### Development Environment
```bash
# Development uses direct service communication
REACT_APP_API_URL=http://localhost:8000  # Direct backend access
```

## 🔧 Common Operations

### View Service Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f nginx
```

### Restart Services
```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart nginx
```

### Scale Services (Production)
```bash
# Scale frontend replicas
docker-compose up --scale frontend=3

# Scale backend replicas  
docker-compose up --scale backend=2
```

### Development Workflow
```bash
# Start development environment
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# Code changes are live-reloaded via volume mounts
# Backend: ./backend → /app
# Frontend: ./frontend/orchestrator-ui/src → /app/src
```

## 🔍 Health Monitoring

### Service Health Checks
- **Backend**: `GET http://backend:8000/`
- **Frontend**: `GET http://frontend:3000/`
- **Nginx**: `GET http://localhost/health`

### Manual Health Verification
```bash
# Check all services
docker-compose ps

# Test API through proxy
curl http://localhost/api/

# Test direct health endpoint
curl http://localhost/health
```

## 🛠️ Troubleshooting

### Common Issues

1. **Port conflicts**:
   ```bash
   # Check what's using port 80
   lsof -i :80
   
   # Use development mode with different ports
   docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
   ```

2. **API not accessible**:
   ```bash
   # Check nginx configuration
   docker-compose exec nginx nginx -t
   
   # Check backend connectivity
   docker-compose exec nginx curl http://backend:8000/
   ```

3. **Frontend not loading**:
   ```bash
   # Check frontend service
   docker-compose exec frontend curl http://localhost:3000/
   
   # Rebuild with no cache
   docker-compose build --no-cache frontend
   ```

### Debugging Commands
```bash
# Execute into running containers
docker-compose exec backend bash
docker-compose exec frontend sh
docker-compose exec nginx sh

# Check container resource usage
docker stats

# View detailed service information
docker-compose config
```

## 🚀 Production Deployment

### Environment Setup
```bash
# 1. Clone repository
git clone https://github.com/Tkapesa/AI-ORCHASTRATION-.git
cd AI-ORCHASTRATION-

# 2. Configure environment
cp .env.example .env
# Edit .env with production values

# 3. Deploy
docker-compose up -d --build
```

### Production Considerations
- Set secure CORS origins in environment
- Configure proper domain names in nginx
- Use SSL/TLS termination (add certificates to nginx)
- Set up log rotation for nginx logs
- Configure resource limits in docker-compose

### SSL/HTTPS Setup (Optional)
```bash
# Add SSL configuration to nginx/default.conf
server {
    listen 443 ssl;
    ssl_certificate /etc/ssl/certs/cert.pem;
    ssl_certificate_key /etc/ssl/private/key.pem;
    # ... rest of configuration
}
```

## 📊 Performance Optimization

### Production Optimizations
- Nginx serves static assets with caching headers
- GZIP compression enabled for text-based content
- Multi-stage Docker builds minimize image sizes
- Health checks ensure service reliability

### Monitoring Integration
```yaml
# Add to docker-compose.yml for monitoring
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
  
  grafana:
    image: grafana/grafana
    ports:
      - "3001:3000"
```

**Status: ✅ Complete Project Structure with Production-Ready Container Orchestration**
