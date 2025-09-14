#!/bin/bash

# AI Orchestrator - Project Structure Verification Script
# This script verifies that all required files are in place

echo "🔍 AI Orchestrator Project Verification"
echo "======================================="

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Counter for verification
TOTAL_CHECKS=0
PASSED_CHECKS=0

# Function to check if file exists
check_file() {
    local file_path="$1"
    local description="$2"
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
    
    if [[ -f "$file_path" ]]; then
        echo -e "${GREEN}✅ $description${NC}"
        PASSED_CHECKS=$((PASSED_CHECKS + 1))
    else
        echo -e "${RED}❌ Missing: $file_path ($description)${NC}"
    fi
}

# Function to check if directory exists
check_directory() {
    local dir_path="$1"
    local description="$2"
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
    
    if [[ -d "$dir_path" ]]; then
        echo -e "${GREEN}✅ $description${NC}"
        PASSED_CHECKS=$((PASSED_CHECKS + 1))
    else
        echo -e "${RED}❌ Missing directory: $dir_path ($description)${NC}"
    fi
}

echo -e "${BLUE}📁 Checking Project Structure...${NC}"

# Core project files
check_file "README.md" "Main project documentation"
check_file "PROJECT_STRUCTURE.md" "Project structure guide"
check_file ".env.example" "Environment configuration template"

# Docker orchestration files
echo -e "\n${BLUE}🐳 Checking Docker Configuration...${NC}"
check_file "docker-compose.yml" "Production docker-compose"
check_file "docker-compose.dev.yml" "Development docker-compose override"
check_file "docker-compose.backend.yml" "Backend-only docker-compose"
check_file "docker-start.sh" "Interactive deployment script"

# Backend service
echo -e "\n${BLUE}🔧 Checking Backend Service...${NC}"
check_directory "backend" "Backend service directory"
check_file "backend/Dockerfile" "Backend container configuration"
check_file "backend/.dockerignore" "Backend Docker ignore file"
check_file "backend/main.py" "FastAPI application"
check_file "backend/requirements.txt" "Python dependencies"
check_directory "backend/utils" "Backend utilities directory"

# Frontend service
echo -e "\n${BLUE}🎨 Checking Frontend Service...${NC}"
check_directory "frontend/orchestrator-ui" "Frontend service directory"
check_file "frontend/orchestrator-ui/Dockerfile" "Frontend container configuration"
check_file "frontend/orchestrator-ui/.dockerignore" "Frontend Docker ignore file"
check_file "frontend/orchestrator-ui/package.json" "Node.js dependencies"
check_file "frontend/orchestrator-ui/src/App.js" "React main component"

# Nginx reverse proxy
echo -e "\n${BLUE}🌐 Checking Nginx Service...${NC}"
check_directory "nginx" "Nginx service directory"
check_file "nginx/Dockerfile" "Nginx container configuration"
check_file "nginx/nginx.conf" "Nginx main configuration"
check_file "nginx/default.conf" "Nginx server configuration"
check_directory "nginx/logs" "Nginx logs directory"

# Infrastructure documentation
echo -e "\n${BLUE}📚 Checking Documentation...${NC}"
check_directory "infra" "Infrastructure directory"
check_file "infra/audit_report.json" "DevOps audit report"
check_file "infra/AUDIT_SUMMARY.md" "Human-readable audit summary"

# Additional helpful files
echo -e "\n${BLUE}📋 Checking Additional Files...${NC}"
check_file "run.sh" "Original startup script"
check_file "frontend/orchestrator-ui/Dockerfile.vite" "Vite migration Dockerfile"

# Summary
echo -e "\n${BLUE}📊 Verification Summary${NC}"
echo "======================="
echo -e "Total checks: $TOTAL_CHECKS"
echo -e "Passed: ${GREEN}$PASSED_CHECKS${NC}"
echo -e "Failed: ${RED}$((TOTAL_CHECKS - PASSED_CHECKS))${NC}"

if [[ $PASSED_CHECKS -eq $TOTAL_CHECKS ]]; then
    echo -e "\n${GREEN}🎉 All checks passed! Project structure is complete.${NC}"
    echo -e "${GREEN}✅ Ready for deployment!${NC}"
    
    echo -e "\n${BLUE}🚀 Next Steps:${NC}"
    echo "1. Run './docker-start.sh' to start the application"
    echo "2. Access the app at http://localhost (production) or http://localhost:8080 (development)"
    echo "3. API available at http://localhost/api/"
    
else
    echo -e "\n${YELLOW}⚠️  Some files are missing. Please check the failed items above.${NC}"
    
    echo -e "\n${BLUE}🛠️  Quick fixes:${NC}"
    echo "- Missing directories: mkdir -p <directory_name>"
    echo "- Missing Docker files: Check the PROJECT_STRUCTURE.md guide"
    echo "- Missing config files: Copy from examples or regenerate"
fi

# Docker verification
echo -e "\n${BLUE}🐳 Docker Environment Check${NC}"
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✅ Docker is installed${NC}"
    if command -v docker-compose &> /dev/null; then
        echo -e "${GREEN}✅ Docker Compose is available${NC}"
        echo -e "\n${GREEN}🚀 Ready to run: ./docker-start.sh${NC}"
    else
        echo -e "${RED}❌ Docker Compose not found${NC}"
    fi
else
    echo -e "${RED}❌ Docker not installed${NC}"
fi

echo -e "\n${BLUE}📋 Quick Commands:${NC}"
echo "- Start production: ./docker-start.sh (option 1)"
echo "- Start development: ./docker-start.sh (option 2)"  
echo "- View logs: docker-compose logs -f"
echo "- Stop services: docker-compose down"
