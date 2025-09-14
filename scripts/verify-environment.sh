#!/bin/bash

# Environment Configuration Verification Script
# This script validates that both backend and frontend environments are properly configured

echo "🔍 AI Orchestrator - Environment Configuration Verification"
echo "=========================================================="
echo

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check if file exists
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✅ Found: $1${NC}"
        return 0
    else
        echo -e "${RED}❌ Missing: $1${NC}"
        return 1
    fi
}

# Function to check environment variable in file
check_env_var() {
    local file="$1"
    local var="$2"
    local description="$3"
    
    if [ -f "$file" ]; then
        if grep -q "^${var}=" "$file" 2>/dev/null; then
            local value=$(grep "^${var}=" "$file" | cut -d'=' -f2- | tr -d '"' | tr -d "'")
            if [ -n "$value" ] && [ "$value" != "your_token_here" ] && [ "$value" != "change_me" ]; then
                echo -e "${GREEN}✅ $description: Set${NC}"
            else
                echo -e "${YELLOW}⚠️  $description: Placeholder value${NC}"
            fi
        else
            echo -e "${RED}❌ $description: Not found${NC}"
        fi
    fi
}

echo -e "${BLUE}1. Backend Environment Configuration${NC}"
echo "-----------------------------------"

# Check backend .env files
check_file "backend/.env.template"
check_file "backend/.env"

if [ -f "backend/.env" ]; then
    echo
    echo "Backend Environment Variables:"
    check_env_var "backend/.env" "GITHUB_TOKEN" "GitHub API Token"
    check_env_var "backend/.env" "HUGGINGFACE_TOKEN" "HuggingFace API Token"
    check_env_var "backend/.env" "ALLOWED_ORIGINS" "CORS Origins"
    check_env_var "backend/.env" "PYTHON_ENV" "Python Environment"
    check_env_var "backend/.env" "LOG_LEVEL" "Logging Level"
fi

echo
echo -e "${BLUE}2. Frontend Environment Configuration${NC}"
echo "------------------------------------"

# Check frontend .env files
check_file "frontend/orchestrator-ui/.env.template"
check_file "frontend/orchestrator-ui/.env"

if [ -f "frontend/orchestrator-ui/.env" ]; then
    echo
    echo "Frontend Environment Variables:"
    check_env_var "frontend/orchestrator-ui/.env" "REACT_APP_API_URL" "Backend API URL"
    check_env_var "frontend/orchestrator-ui/.env" "VITE_BACKEND_API_URL" "Vite Backend API URL"
    check_env_var "frontend/orchestrator-ui/.env" "REACT_APP_DEBUG_MODE" "Debug Mode"
    check_env_var "frontend/orchestrator-ui/.env" "REACT_APP_THEME" "Application Theme"
fi

echo
echo -e "${BLUE}3. Docker Configuration${NC}"
echo "-----------------------"

# Check Docker files
check_file "docker-compose.yml"
check_file "backend/Dockerfile"
check_file "frontend/Dockerfile"
check_file "nginx/nginx.conf"

echo
echo -e "${BLUE}4. Network Connectivity Test${NC}"
echo "------------------------------"

# Test backend health endpoint
echo "Testing backend connectivity..."
if command -v curl &> /dev/null; then
    if curl -s -f http://localhost:8000/health &> /dev/null; then
        echo -e "${GREEN}✅ Backend health endpoint responding${NC}"
    else
        echo -e "${YELLOW}⚠️  Backend health endpoint not responding (server may be down)${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  curl not available - skipping connectivity test${NC}"
fi

echo
echo -e "${BLUE}5. Configuration Summary${NC}"
echo "------------------------"

# Count configuration files
template_count=$(find . -name "*.template" -type f | wc -l)
env_count=$(find . -name ".env" -type f | wc -l)
docker_count=$(find . -name "Dockerfile" -o -name "docker-compose.yml" -o -name "nginx.conf" | wc -l)

echo "📁 Configuration Templates: $template_count"
echo "🔧 Environment Files: $env_count"
echo "🐳 Docker Configuration Files: $docker_count"

echo
echo -e "${BLUE}6. Next Steps${NC}"
echo "-------------"
echo "1. Copy .env.template files to .env and configure with your API tokens"
echo "2. Update CORS origins in backend/.env to match your deployment domain"
echo "3. Set REACT_APP_API_URL to your backend URL in frontend/.env"
echo "4. Run 'docker-compose up --build' to start the application"
echo "5. Access the application at http://localhost (nginx) or http://localhost:3000 (direct)"

echo
echo "🎉 Environment verification complete!"
