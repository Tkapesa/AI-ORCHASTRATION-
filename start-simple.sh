#!/bin/bash

# Simple Docker Compose Startup Script
# Uses docker-compose.simple.yml for basic frontend + backend deployment

set -e

echo "🚀 Simple AI Orchestrator Setup"
echo "==============================="

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Check Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker and Docker Compose available${NC}"

# Check for .env file
if [[ ! -f .env ]]; then
    echo -e "${YELLOW}⚠️  No .env file found. Creating from template...${NC}"
    if [[ -f .env.example ]]; then
        cp .env.example .env
        echo -e "${GREEN}✅ Created .env from .env.example${NC}"
    else
        echo -e "${RED}❌ No .env.example found. Please create .env file manually${NC}"
        exit 1
    fi
fi

# Cleanup function
cleanup() {
    echo -e "\n${YELLOW}🧹 Stopping services...${NC}"
    docker-compose -f docker-compose.simple.yml down
}

trap cleanup EXIT

# Start services
echo -e "\n${BLUE}🚀 Starting AI Orchestrator services...${NC}"
echo -e "${BLUE}📋 Configuration:${NC}"
echo "  - Backend: ./backend → Port 8000"
echo "  - Frontend: ./frontend/orchestrator-ui → Port 3000"
echo "  - Network: Bridge network (ai-orchestrator-network)"
echo "  - Environment: .env file"
echo "  - Health checks: Enabled with backend dependency"

echo -e "\n${BLUE}🔨 Building and starting services...${NC}"
docker-compose -f docker-compose.simple.yml up --build

echo -e "\n${GREEN}🎉 Setup completed!${NC}"
echo -e "\n${BLUE}📋 Service URLs:${NC}"
echo "🎨 Frontend: http://localhost:3000"
echo "🔧 Backend: http://localhost:8000"
echo "🔍 Backend Health: http://localhost:8000/"

echo -e "\n${BLUE}🔧 Useful commands:${NC}"
echo "View logs: docker-compose -f docker-compose.simple.yml logs -f"
echo "Stop: docker-compose -f docker-compose.simple.yml down"
echo "Status: docker-compose -f docker-compose.simple.yml ps"
