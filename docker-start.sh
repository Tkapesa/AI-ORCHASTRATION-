#!/bin/bash

# AI Orchestrator Docker Quick Start Script
# This script builds and runs the complete AI Orchestrator stack using Docker

set -e  # Exit on any error

echo "🐳 AI Orchestrator Docker Setup"
echo "================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Docker and Docker Compose are available${NC}"

# Function to cleanup on exit
cleanup() {
    echo -e "\n${YELLOW}🧹 Cleaning up...${NC}"
    docker-compose down 2>/dev/null || true
}

# Set trap to cleanup on script exit
trap cleanup EXIT

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo -e "${BLUE}📁 Working directory: $SCRIPT_DIR${NC}"

# Check for environment file
if [[ ! -f .env ]]; then
    echo -e "${YELLOW}⚠️  No .env file found. Using default values.${NC}"
    echo -e "${BLUE}💡 Copy .env.example to .env for custom configuration${NC}"
fi

# Option menu
echo -e "\n${BLUE}🚀 Choose deployment option:${NC}"
echo "1) Production mode (Nginx + Frontend + Backend) - Port 80"
echo "2) Development mode (All services exposed) - Ports 80, 3000, 8000"
echo "3) Backend only"
echo "4) Frontend only"
echo "5) Build images only (no run)"
echo "6) Clean up existing containers"

read -p "Enter your choice (1-6): " choice

case $choice in
    1)
        echo -e "\n${BLUE}🚀 Starting production stack (Nginx reverse proxy)...${NC}"
        docker-compose up --build
        ;;
    2)
        echo -e "\n${BLUE}🔧 Starting development stack (all ports exposed)...${NC}"
        docker-compose -f docker-compose.yml -f docker-compose.dev.yml up --build
        ;;
    3)
        echo -e "\n${BLUE}🔧 Starting backend only...${NC}"
        docker-compose -f docker-compose.backend.yml up --build
        ;;
    4)
        echo -e "\n${BLUE}🎨 Starting frontend only...${NC}"
        docker build -t ai-orchestrator-frontend ./frontend/orchestrator-ui
        docker run -p 3000:3000 ai-orchestrator-frontend
        ;;
    5)
        echo -e "\n${BLUE}🔨 Building images...${NC}"
        echo "Building backend..."
        docker build -t ai-orchestrator-backend ./backend
        echo "Building frontend..."
        docker build -t ai-orchestrator-frontend ./frontend/orchestrator-ui
        echo "Building nginx..."
        docker build -t ai-orchestrator-nginx ./nginx
        echo -e "${GREEN}✅ Images built successfully${NC}"
        echo "Backend: ai-orchestrator-backend"
        echo "Frontend: ai-orchestrator-frontend"
        echo "Nginx: ai-orchestrator-nginx"
        ;;
    6)
        echo -e "\n${YELLOW}🧹 Cleaning up containers and images...${NC}"
        docker-compose down --rmi all --volumes --remove-orphans 2>/dev/null || true
        docker-compose -f docker-compose.backend.yml down --rmi all --volumes --remove-orphans 2>/dev/null || true
        docker system prune -f
        echo -e "${GREEN}✅ Cleanup completed${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}❌ Invalid choice${NC}"
        exit 1
        ;;
esac

# If we reach here, containers should be running
echo -e "\n${GREEN}🎉 Setup completed!${NC}"
echo -e "\n${BLUE}📋 Service URLs:${NC}"

if [[ $choice == "1" ]]; then
    echo "🌐 Main Application: http://localhost"
    echo "🔍 Health Check: http://localhost/health"
    echo "🚀 API Access: http://localhost/api/"
elif [[ $choice == "2" ]]; then
    echo "🌐 Main Application (Nginx): http://localhost:8080"
    echo "🎨 Frontend Direct: http://localhost:3000"
    echo "🔧 Backend Direct: http://localhost:8000"
    echo "🚀 API via Nginx: http://localhost:8080/api/"
    echo "🚀 API Direct: http://localhost:8000/"
else
    echo "Frontend: http://localhost:3000"
    echo "Backend API: http://localhost:8000"
    echo "Backend Health: http://localhost:8000/"
fi

echo -e "\n${BLUE}🔧 Useful commands:${NC}"
echo "View logs: docker-compose logs -f"
echo "Stop services: docker-compose down"
echo "Restart: docker-compose restart"
echo "Check status: docker-compose ps"

echo -e "\n${YELLOW}💡 Press Ctrl+C to stop the services${NC}"
