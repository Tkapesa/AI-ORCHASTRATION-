# Simple Docker Compose Setup

## 🎯 **Overview**

This is a straightforward Docker Compose configuration that builds and runs the AI Orchestrator with direct port mapping and bridge networking.

## 📋 **Specifications Met**

✅ **Builds backend from ./backend** - Uses `./backend` as build context  
✅ **Builds frontend from ./frontend** - Uses `./frontend/orchestrator-ui` as build context  
✅ **Bridge network connection** - Creates `ai-orchestrator-bridge` network  
✅ **Port mapping** - Backend on 8000, Frontend on 3000  
✅ **Environment variables via .env** - Uses `env_file` directive  
✅ **Backend readiness check** - Frontend waits for backend health check  

## 🚀 **Quick Start**

```bash
# Start the simple setup
./start-simple.sh

# Or manually with docker-compose
docker-compose -f docker-compose.simple.yml up --build
```

## 📁 **Configuration Files**

### `docker-compose.simple.yml`
```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend           # ✅ Builds from ./backend
    ports:
      - "8000:8000"               # ✅ Maps port 8000
    env_file:
      - .env                      # ✅ Uses .env file
    networks:
      - ai-orchestrator-bridge    # ✅ Bridge network

  frontend:
    build:
      context: ./frontend/orchestrator-ui  # ✅ Builds from ./frontend
    ports:
      - "3000:3000"               # ✅ Maps port 3000
    env_file:
      - .env                      # ✅ Uses .env file
    depends_on:
      backend:
        condition: service_healthy # ✅ Waits for backend readiness
    networks:
      - ai-orchestrator-bridge    # ✅ Bridge network

networks:
  ai-orchestrator-bridge:
    driver: bridge                # ✅ Bridge network driver
```

### `.env` File
```bash
# Backend Configuration
PYTHONPATH=/app
PYTHONUNBUFFERED=1
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Frontend Configuration
REACT_APP_API_URL=http://localhost:8000
REACT_APP_ENV=development

# Optional API Keys
# GITHUB_TOKEN=your_token_here
# HUGGINGFACE_TOKEN=your_token_here
```

## 🔧 **Service Details**

### Backend Service
- **Build Context**: `./backend`
- **Port**: 8000 (host) → 8000 (container)
- **Health Check**: `curl -f http://localhost:8000/`
- **Environment**: Loaded from `.env` file
- **Network**: Connected to `ai-orchestrator-bridge`

### Frontend Service
- **Build Context**: `./frontend/orchestrator-ui`
- **Port**: 3000 (host) → 3000 (container)
- **Health Check**: `wget http://localhost:3000/`
- **Dependency**: Waits for backend health check to pass
- **Environment**: Loaded from `.env` file
- **Network**: Connected to `ai-orchestrator-bridge`

## 🌐 **Network Architecture**

```
Host Machine
├── Port 3000 → Frontend Container
├── Port 8000 → Backend Container
└── ai-orchestrator-bridge network
    ├── backend:8000
    └── frontend:3000
```

## 🔍 **Health Checks & Dependencies**

### Backend Health Check
- **Command**: `curl -f http://localhost:8000/`
- **Interval**: 30 seconds
- **Timeout**: 10 seconds
- **Retries**: 3
- **Start Period**: 40 seconds

### Frontend Dependency
- **Waits for**: Backend service health check to pass
- **Condition**: `service_healthy`
- **Behavior**: Frontend starts only after backend is healthy

## 📊 **Access Points**

Once running, access the services at:

- **Frontend UI**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Backend Health**: http://localhost:8000/
- **API Test**: http://localhost:8000/chat

## 🔧 **Management Commands**

```bash
# Start services
docker-compose -f docker-compose.simple.yml up --build

# Start in background
docker-compose -f docker-compose.simple.yml up -d --build

# View logs
docker-compose -f docker-compose.simple.yml logs -f

# View specific service logs
docker-compose -f docker-compose.simple.yml logs -f backend
docker-compose -f docker-compose.simple.yml logs -f frontend

# Check service status
docker-compose -f docker-compose.simple.yml ps

# Stop services
docker-compose -f docker-compose.simple.yml down

# Stop and remove volumes
docker-compose -f docker-compose.simple.yml down -v

# Rebuild specific service
docker-compose -f docker-compose.simple.yml build backend
docker-compose -f docker-compose.simple.yml build frontend
```

## 🛠️ **Troubleshooting**

### Common Issues

1. **Port conflicts**:
   ```bash
   # Check what's using the ports
   lsof -i :3000
   lsof -i :8000
   
   # Stop conflicting services or change ports in docker-compose
   ```

2. **Frontend can't reach backend**:
   ```bash
   # Check if both services are on the same network
   docker network ls
   docker network inspect ai-orchestrator-network
   
   # Verify backend health
   curl http://localhost:8000/
   ```

3. **Environment variables not loading**:
   ```bash
   # Check .env file exists and has correct format
   cat .env
   
   # Verify variables are passed to containers
   docker-compose -f docker-compose.simple.yml exec backend env
   docker-compose -f docker-compose.simple.yml exec frontend env
   ```

### Debug Commands

```bash
# Execute into running containers
docker-compose -f docker-compose.simple.yml exec backend bash
docker-compose -f docker-compose.simple.yml exec frontend sh

# Check container logs in real-time
docker-compose -f docker-compose.simple.yml logs -f --tail=100

# Inspect network configuration
docker network inspect ai-orchestrator-network

# Check container resource usage
docker stats
```

## ⚙️ **Customization**

### Modify Ports
```yaml
services:
  backend:
    ports:
      - "8080:8000"  # Change host port to 8080
  frontend:
    ports:
      - "3001:3000"  # Change host port to 3001
```

### Add Environment Variables
```yaml
services:
  backend:
    environment:
      - CUSTOM_VAR=value
      - DEBUG=true
    env_file:
      - .env
      - .env.local  # Additional env file
```

### Development Overrides
```bash
# Create docker-compose.override.yml for development
version: '3.8'
services:
  backend:
    volumes:
      - ./backend:/app  # Live code reload
  frontend:
    volumes:
      - ./frontend/orchestrator-ui/src:/app/src  # Live reload
```

## 📈 **Performance Tips**

- **Build caching**: Use `.dockerignore` files to exclude unnecessary files
- **Multi-stage builds**: Already implemented in Dockerfiles for optimization
- **Resource limits**: Add memory/CPU limits for production:

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 512M
        reservations:
          memory: 256M
```

**Status: ✅ Simple Docker Compose Setup Complete - All Specifications Met!**
