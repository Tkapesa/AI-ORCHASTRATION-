#!/bin/bash

# AI Orchestrator - Quick Development Setup Script
# This script sets up the development environment with minimal configuration

echo "🚀 AI Orchestrator - Quick Development Setup"
echo "============================================"
echo

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to create .env from template with basic values
setup_env_file() {
    local template="$1"
    local target="$2"
    local description="$3"
    
    if [ -f "$template" ] && [ ! -f "$target" ]; then
        echo -e "${BLUE}Setting up $description...${NC}"
        cp "$template" "$target"
        echo -e "${GREEN}✅ Created $target${NC}"
        return 0
    elif [ -f "$target" ]; then
        echo -e "${YELLOW}⚠️  $target already exists, skipping${NC}"
        return 1
    else
        echo -e "${RED}❌ Template $template not found${NC}"
        return 1
    fi
}

# Create backend .env
echo -e "${BLUE}1. Setting up Backend Environment${NC}"
echo "--------------------------------"

if setup_env_file "backend/.env.template" "backend/.env" "Backend environment"; then
    # Set basic development values
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' 's/PYTHON_ENV=production/PYTHON_ENV=development/' backend/.env
        sed -i '' 's/LOG_LEVEL=WARNING/LOG_LEVEL=INFO/' backend/.env
    else
        # Linux
        sed -i 's/PYTHON_ENV=production/PYTHON_ENV=development/' backend/.env
        sed -i 's/LOG_LEVEL=WARNING/LOG_LEVEL=INFO/' backend/.env
    fi
    echo -e "${GREEN}✅ Configured for development mode${NC}"
fi

echo

# Create frontend .env
echo -e "${BLUE}2. Setting up Frontend Environment${NC}"
echo "---------------------------------"

if setup_env_file "frontend/orchestrator-ui/.env.template" "frontend/orchestrator-ui/.env" "Frontend environment"; then
    # Set development-friendly defaults
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' 's/REACT_APP_DEBUG_MODE=false/REACT_APP_DEBUG_MODE=true/' frontend/orchestrator-ui/.env
        sed -i '' 's/GENERATE_SOURCEMAP=false/GENERATE_SOURCEMAP=true/' frontend/orchestrator-ui/.env
    else
        # Linux
        sed -i 's/REACT_APP_DEBUG_MODE=false/REACT_APP_DEBUG_MODE=true/' frontend/orchestrator-ui/.env
        sed -i 's/GENERATE_SOURCEMAP=false/GENERATE_SOURCEMAP=true/' frontend/orchestrator-ui/.env
    fi
    echo -e "${GREEN}✅ Configured for development mode${NC}"
fi

echo

# Check for required tools
echo -e "${BLUE}3. Checking Development Tools${NC}"
echo "-----------------------------"

check_tool() {
    if command -v "$1" &> /dev/null; then
        echo -e "${GREEN}✅ $1 is installed${NC}"
        return 0
    else
        echo -e "${RED}❌ $1 is not installed${NC}"
        return 1
    fi
}

check_tool "docker"
check_tool "docker-compose"
check_tool "node"
check_tool "npm"
check_tool "python3"

echo

# Docker setup
echo -e "${BLUE}4. Docker Development Setup${NC}"
echo "---------------------------"

if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
    echo "Building Docker images for development..."
    if docker-compose build; then
        echo -e "${GREEN}✅ Docker images built successfully${NC}"
    else
        echo -e "${RED}❌ Failed to build Docker images${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Docker not available, skipping image build${NC}"
fi

echo

# Summary and next steps
echo -e "${BLUE}5. Setup Summary${NC}"
echo "----------------"

env_files=0
[ -f "backend/.env" ] && ((env_files++))
[ -f "frontend/orchestrator-ui/.env" ] && ((env_files++))

echo "📁 Environment files created: $env_files/2"

if [ $env_files -eq 2 ]; then
    echo -e "${GREEN}🎉 Environment setup complete!${NC}"
else
    echo -e "${YELLOW}⚠️  Some environment files missing${NC}"
fi

echo

echo -e "${BLUE}6. Next Steps${NC}"
echo "-------------"
echo "1. 📝 Edit backend/.env and add your API tokens:"
echo "   - GITHUB_TOKEN=your_github_token"
echo "   - HUGGINGFACE_TOKEN=your_huggingface_token"
echo
echo "2. 🚀 Start the application:"
echo "   docker-compose up --build"
echo
echo "3. 🌐 Access the application:"
echo "   - Frontend: http://localhost:3000"
echo "   - Backend API: http://localhost:8000"
echo "   - Nginx (production-like): http://localhost"
echo
echo "4. 🔧 For development without Docker:"
echo "   - Backend: cd backend && python -m uvicorn main:app --reload"
echo "   - Frontend: cd frontend/orchestrator-ui && npm start"
echo

echo -e "${BLUE}7. Getting API Tokens${NC}"
echo "--------------------"
echo "🔗 GitHub Token: https://github.com/settings/tokens"
echo "   Permissions needed: repo, read:user"
echo
echo "🔗 HuggingFace Token: https://huggingface.co/settings/tokens"
echo "   Permissions needed: read"
echo

echo -e "${GREEN}✨ Setup complete! Happy coding!${NC}"
