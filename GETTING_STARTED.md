# 🚀 AI Orchestrator - Getting Started Guide

## 📋 What You Need to Know Before You Get Started

This is a complete AI orchestration system with multiple AI services running through a unified dashboard. Here's everything you need to know to get up and running.

## 🏗️ System Architecture

```
AI Orchestrator System
├── Frontend Dashboard (React/TypeScript) - Port 3000
├── Backend API Gateway (FastAPI) - Port 8000
└── AI Services:
    ├── AnimateDiff (Video Generation) - Port 8083
    ├── AI Collab (Multi-Agent) - Port 8084
    ├── Story AI (Story Generation) - Port 8085
    ├── Character Chat (Character AI) - Port 8086
    ├── Voice AI (TTS/STT) - Port 8087
    └── Stable Diffusion (Image Gen) - Port 7860 [Optional]
```

## 🔧 Prerequisites

### Required Software
- **Python 3.13+** (with virtual environment support)
- **Node.js 18+** and **npm**
- **Git** (for version control)
- **curl** (for testing APIs)

### System Requirements
- **RAM**: 8GB minimum (16GB recommended for all services)
- **Storage**: 5GB free space
- **OS**: macOS, Linux, or Windows with WSL
- **Network**: Internet connection for package downloads

## 📁 Directory Structure

```
PHASE-1-FILES/
├── README.md                    # Main project documentation
├── GETTING_STARTED.md          # This file
├── docker-compose.yaml          # Container orchestration
├── .venv/                      # Python virtual environment
├── ai-orchestrator-phase1/     # Main backend API gateway
│   └── backend/
│       ├── main.py            # FastAPI application
│       ├── requirements.txt    # Python dependencies
│       └── utils/             # Utility modules
├── frontend/                   # React dashboard
│   └── ai-dashboard/
│       ├── src/               # React source code
│       ├── package.json       # Node dependencies
│       └── vite.config.ts     # Vite configuration
├── services/                   # Individual AI services
│   ├── animatediff/           # Video generation service
│   ├── ai-collab/             # Multi-agent collaboration
│   ├── story-ai/              # Story generation service
│   ├── character-chat/        # Character interaction
│   ├── voice-ai/              # Text-to-speech service
│   └── stable-diffusion/      # Image generation [Optional]
├── configs/                    # Configuration documentation
├── generated_stories/          # Output from story AI
├── nginx/                     # Web server configuration
└── shared/                    # Shared utilities
```

## 🚀 Quick Start (5 Minutes)

### Step 1: Activate Python Environment
```bash
cd /Users/user/Desktop/PHASE-1-FILES
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
```

### Step 2: Start Backend API Gateway
```bash
cd ai-orchestrator-phase1/backend
PYTHONPATH=. uvicorn main:app --host 0.0.0.0 --port 8000
```
*Keep this terminal open - Backend runs on http://localhost:8000*

### Step 3: Start AI Services (New Terminal)
```bash
cd /Users/user/Desktop/PHASE-1-FILES

# Start all AI services (they auto-start on their ports)
# AnimateDiff: 8083, AI Collab: 8084, Story AI: 8085
# Character Chat: 8086, Voice AI: 8087
```
*These should already be running if you followed previous setup*

### Step 4: Start Frontend Dashboard (New Terminal)
```bash
cd frontend/ai-dashboard
npm run dev
```
*Frontend runs on http://localhost:3000*

### Step 5: Access Your AI Dashboard
Open your browser and go to: **http://localhost:3000**

## 🔍 Verify Everything is Working

### Check Service Status
```bash
# Check all ports are active
lsof -i :3000 -i :8000 -i :8083 -i :8084 -i :8085 -i :8086 -i :8087

# Check health via API
curl http://localhost:8000/ai-services/health
```

### Expected Output
You should see:
- ✅ **6 services running** (Frontend + Backend + 5 AI services)
- ✅ **5 healthy AI services** (all except Stable Diffusion)
- ✅ **Dashboard accessible** at localhost:3000

## 🧪 Test the System

### 1. Story AI Test
1. Go to **Story AI module** in dashboard
2. Enter prompt: `"A magical adventure in space"`
3. Click **Generate Story**
4. Should see a generated story appear

### 2. Character Chat Test
1. Go to **Character Chat module**
2. Select a character or create new one
3. Send message: `"Hello, how are you?"`
4. Should get character response

### 3. Voice AI Test
1. Go to **Voice AI module**
2. Enter text: `"Hello world"`
3. Click **Generate Speech**
4. Should get audio file download

## 🛠️ Common Commands

### Start All Services
```bash
# Terminal 1: Backend
cd ai-orchestrator-phase1/backend && uvicorn main:app --host 0.0.0.0 --port 8000

# Terminal 2: Frontend  
cd frontend/ai-dashboard && npm run dev

# AI Services should auto-start (ports 8083-8087)
```

### Stop All Services
```bash
# Stop processes on all ports
lsof -ti:3000,8000,8083,8084,8085,8086,8087 | xargs kill
```

### Check Logs
```bash
# Backend logs (in backend terminal)
# Frontend logs (in frontend terminal)
# AI service logs (check individual service terminals)
```

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Find what's using the port
lsof -i :PORT_NUMBER

# Kill the process
kill PID_NUMBER
```

### Frontend Not Loading
1. Check Node.js version: `node --version` (need 18+)
2. Clear npm cache: `npm cache clean --force`
3. Reinstall deps: `rm -rf node_modules && npm install`

### Backend API Errors
1. Check Python version: `python --version` (need 3.13+)
2. Verify virtual env: `which python` (should show .venv path)
3. Reinstall deps: `pip install -r requirements.txt`

### AI Services Down
1. Check service status: `curl http://localhost:PORT/health`
2. Restart individual service: `cd services/SERVICE_NAME && python server.py`

## 📊 Service Ports Reference

| Service | Port | URL | Purpose |
|---------|------|-----|---------|
| Frontend | 3000 | http://localhost:3000 | React Dashboard |
| Backend API | 8000 | http://localhost:8000 | API Gateway |
| AnimateDiff | 8083 | http://localhost:8083 | Video Generation |
| AI Collab | 8084 | http://localhost:8084 | Multi-Agent System |
| Story AI | 8085 | http://localhost:8085 | Story Generation |
| Character Chat | 8086 | http://localhost:8086 | Character AI |
| Voice AI | 8087 | http://localhost:8087 | Text-to-Speech |
| Stable Diffusion | 7860 | http://localhost:7860 | Image Generation |

## 🔑 Key Files to Know

### Configuration
- `ai-orchestrator-phase1/backend/main.py` - Main API gateway
- `frontend/ai-dashboard/src/lib/api.ts` - Frontend API client
- `services/*/server.py` - Individual AI service servers

### Dependencies
- `ai-orchestrator-phase1/backend/requirements.txt` - Python packages
- `frontend/ai-dashboard/package.json` - Node packages

### Data
- `generated_stories/` - Output from Story AI
- `.venv/` - Python virtual environment (don't modify)

## 🎯 What You Can Do

### Available AI Modules
1. **Story AI** - Generate creative stories, novels, scripts
2. **Character Chat** - Talk with AI characters with personalities  
3. **AnimateDiff** - Create animated videos from text prompts
4. **Voice AI** - Convert text to speech, speech to text
5. **AI Collab** - Multi-agent collaboration for complex tasks
6. **Stable Diffusion** - Generate images from text (optional)

### API Endpoints
- `POST /api/story-ai/generate` - Generate stories
- `POST /api/character-chat/chat` - Chat with characters
- `POST /api/animatediff/generate` - Create videos
- `POST /api/voice-ai/speak` - Text-to-speech
- `GET /api/ai-collab/accounts` - List AI agents

## 📚 Next Steps

1. **Explore the Dashboard** - Try each AI module
2. **Read the Configs** - Check `configs/` for detailed service info
3. **Customize Services** - Modify individual service settings
4. **Add New Features** - Extend the system with new AI services
5. **Deploy Production** - Use Docker Compose for deployment

## 🆘 Getting Help

### Check Status
```bash
# Overall system health
curl http://localhost:8000/ai-services/health

# Individual service health  
curl http://localhost:PORT/health
```

### Log Files
- Backend logs: Check terminal running uvicorn
- Frontend logs: Check terminal running npm dev
- Service logs: Check individual service terminals

### Common Issues
- **CORS errors**: Services not started or wrong ports
- **Form not working**: Backend API gateway not running
- **Services offline**: Check individual service health endpoints

---

## 🎉 You're Ready!

Once you have all services running, your AI orchestration system is ready to use. The dashboard provides a unified interface to interact with all AI services seamlessly.

**Happy AI orchestrating!** 🚀
