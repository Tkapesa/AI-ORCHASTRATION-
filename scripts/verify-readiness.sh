#!/bin/bash

# 🚀 AI Orchestrator - Automated Readiness Verification Script
# This script runs through key readiness checks automatically

set -e

echo "🚀 AI Orchestrator Deployment Readiness Verification"
echo "=================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Track overall status
OVERALL_STATUS=0
CHECKS_PASSED=0
TOTAL_CHECKS=0

# Function to print status
print_status() {
    local status=$1
    local message=$2
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
    
    if [ $status -eq 0 ]; then
        echo -e "${GREEN}✅ PASS${NC}: $message"
        CHECKS_PASSED=$((CHECKS_PASSED + 1))
    else
        echo -e "${RED}❌ FAIL${NC}: $message"
        OVERALL_STATUS=1
    fi
}

print_info() {
    echo -e "${BLUE}ℹ️  INFO${NC}: $1"
}

print_warning() {
    echo -e "${YELLOW}⚠️  WARN${NC}: $1"
}

print_section() {
    echo ""
    echo -e "${BLUE}📋 $1${NC}"
    echo "----------------------------------------"
}

# Check if required tools are installed
check_prerequisites() {
    print_section "Prerequisites Check"
    
    command -v docker >/dev/null 2>&1
    print_status $? "Docker is installed"
    
    command -v docker-compose >/dev/null 2>&1
    print_status $? "Docker Compose is installed"
    
    command -v node >/dev/null 2>&1
    print_status $? "Node.js is installed"
    
    command -v python3 >/dev/null 2>&1
    print_status $? "Python 3 is installed"
    
    command -v curl >/dev/null 2>&1
    print_status $? "curl is installed"
}

# Check project structure
check_project_structure() {
    print_section "Project Structure Check"
    
    [ -f "README.md" ]
    print_status $? "README.md exists"
    
    [ -d "backend" ]
    print_status $? "Backend directory exists"
    
    [ -d "frontend" ]
    print_status $? "Frontend directory exists"
    
    [ -f "docker-compose.yml" ]
    print_status $? "Docker Compose file exists"
    
    [ -f ".github/workflows/ci.yml" ]
    print_status $? "GitHub Actions workflow exists"
    
    [ -d "docs" ]
    print_status $? "Documentation directory exists"
}

# Check environment files
check_environment_files() {
    print_section "Environment Configuration Check"
    
    [ -f "backend/.env.example" ]
    print_status $? "Backend .env.example exists"
    
    [ -f "frontend/orchestrator-ui/.env.example" ]
    print_status $? "Frontend .env.example exists"
    
    if [ -f "backend/.env" ]; then
        print_status 0 "Backend .env file exists"
        
        # Check for required variables
        grep -q "GITHUB_TOKEN=" backend/.env
        print_status $? "GITHUB_TOKEN configured in backend .env"
        
        grep -q "HUGGINGFACE_TOKEN=" backend/.env
        print_status $? "HUGGINGFACE_TOKEN configured in backend .env"
        
        grep -q "ALLOWED_ORIGINS=" backend/.env
        print_status $? "ALLOWED_ORIGINS configured in backend .env"
    else
        print_status 1 "Backend .env file exists"
        print_warning "Copy backend/.env.example to backend/.env and configure"
    fi
    
    if [ -f "frontend/orchestrator-ui/.env" ]; then
        print_status 0 "Frontend .env file exists"
        
        grep -q "REACT_APP_API_URL=" frontend/orchestrator-ui/.env
        print_status $? "REACT_APP_API_URL configured in frontend .env"
    else
        print_status 1 "Frontend .env file exists"
        print_warning "Copy frontend/orchestrator-ui/.env.example to frontend/orchestrator-ui/.env and configure"
    fi
}

# Check backend dependencies
check_backend_dependencies() {
    print_section "Backend Dependencies Check"
    
    [ -f "backend/requirements.txt" ]
    print_status $? "Backend requirements.txt exists"
    
    [ -f "backend/Dockerfile" ]
    print_status $? "Backend Dockerfile exists"
    
    [ -f "backend/main.py" ]
    print_status $? "Backend main.py exists"
    
    if [ -f "backend/requirements.txt" ]; then
        local req_count=$(wc -l < backend/requirements.txt)
        [ $req_count -gt 5 ]
        print_status $? "Backend has reasonable number of dependencies ($req_count packages)"
    fi
}

# Check frontend dependencies
check_frontend_dependencies() {
    print_section "Frontend Dependencies Check"
    
    [ -f "frontend/orchestrator-ui/package.json" ]
    print_status $? "Frontend package.json exists"
    
    [ -f "frontend/orchestrator-ui/Dockerfile" ]
    print_status $? "Frontend Dockerfile exists"
    
    [ -d "frontend/orchestrator-ui/src" ]
    print_status $? "Frontend src directory exists"
    
    [ -f "frontend/orchestrator-ui/src/App.js" ] || [ -f "frontend/orchestrator-ui/src/App.jsx" ] || [ -f "frontend/orchestrator-ui/src/App.tsx" ]
    print_status $? "Frontend App component exists"
    
    if [ -f "frontend/orchestrator-ui/package.json" ]; then
        grep -q '"react"' frontend/orchestrator-ui/package.json
        print_status $? "React dependency found in package.json"
    fi
}

# Check Docker configuration
check_docker_configuration() {
    print_section "Docker Configuration Check"
    
    # Check if Docker is running
    docker info >/dev/null 2>&1
    print_status $? "Docker daemon is running"
    
    # Check backend Dockerfile
    if [ -f "backend/Dockerfile" ]; then
        grep -q "FROM python:" backend/Dockerfile
        print_status $? "Backend Dockerfile uses Python base image"
        
        grep -q "COPY requirements.txt" backend/Dockerfile
        print_status $? "Backend Dockerfile copies requirements.txt"
        
        grep -q "RUN pip install" backend/Dockerfile
        print_status $? "Backend Dockerfile installs dependencies"
    fi
    
    # Check frontend Dockerfile
    if [ -f "frontend/orchestrator-ui/Dockerfile" ]; then
        grep -q "FROM node:" frontend/orchestrator-ui/Dockerfile
        print_status $? "Frontend Dockerfile uses Node base image"
        
        grep -q "COPY package" frontend/orchestrator-ui/Dockerfile
        print_status $? "Frontend Dockerfile copies package files"
        
        grep -q "RUN npm install\|RUN yarn install" frontend/orchestrator-ui/Dockerfile
        print_status $? "Frontend Dockerfile installs dependencies"
    fi
    
    # Check docker-compose configuration
    if [ -f "docker-compose.yml" ]; then
        grep -q "backend:" docker-compose.yml
        print_status $? "Docker Compose defines backend service"
        
        grep -q "frontend:" docker-compose.yml
        print_status $? "Docker Compose defines frontend service"
        
        grep -q "ports:" docker-compose.yml
        print_status $? "Docker Compose configures port mappings"
    fi
}

# Test Docker builds
test_docker_builds() {
    print_section "Docker Build Testing"
    
    print_info "Testing backend Docker build..."
    if docker build -t ai-orchestrator-backend-test ./backend/ >/dev/null 2>&1; then
        print_status 0 "Backend Docker image builds successfully"
        
        # Get image size
        local backend_size=$(docker images ai-orchestrator-backend-test --format "{{.Size}}")
        print_info "Backend image size: $backend_size"
    else
        print_status 1 "Backend Docker image builds successfully"
    fi
    
    print_info "Testing frontend Docker build..."
    if docker build -t ai-orchestrator-frontend-test ./frontend/orchestrator-ui/ >/dev/null 2>&1; then
        print_status 0 "Frontend Docker image builds successfully"
        
        # Get image size
        local frontend_size=$(docker images ai-orchestrator-frontend-test --format "{{.Size}}")
        print_info "Frontend image size: $frontend_size"
    else
        print_status 1 "Frontend Docker image builds successfully"
    fi
    
    # Clean up test images
    docker rmi ai-orchestrator-backend-test ai-orchestrator-frontend-test >/dev/null 2>&1 || true
}

# Check testing configuration
check_testing_configuration() {
    print_section "Testing Configuration Check"
    
    # Backend tests
    if [ -f "backend/test_main.py" ] || [ -d "backend/tests" ]; then
        print_status 0 "Backend tests exist"
    else
        print_status 1 "Backend tests exist"
    fi
    
    # Frontend tests
    if [ -f "frontend/orchestrator-ui/src/App.test.js" ] || [ -d "frontend/orchestrator-ui/src/__tests__" ]; then
        print_status 0 "Frontend tests exist"
    else
        print_status 1 "Frontend tests exist"
    fi
    
    # Check for testing dependencies
    if [ -f "backend/requirements.txt" ]; then
        grep -q "pytest\|unittest" backend/requirements.txt
        print_status $? "Backend testing framework configured"
    fi
    
    if [ -f "frontend/orchestrator-ui/package.json" ]; then
        grep -q '"test"' frontend/orchestrator-ui/package.json
        print_status $? "Frontend test script configured"
    fi
}

# Check CI/CD configuration
check_cicd_configuration() {
    print_section "CI/CD Configuration Check"
    
    [ -f ".github/workflows/ci.yml" ]
    print_status $? "GitHub Actions workflow exists"
    
    if [ -f ".github/workflows/ci.yml" ]; then
        grep -q "python-version.*3\.10" .github/workflows/ci.yml
        print_status $? "CI workflow uses Python 3.10"
        
        grep -q "node-version.*18" .github/workflows/ci.yml
        print_status $? "CI workflow uses Node.js 18"
        
        grep -q "pytest\|python -m pytest" .github/workflows/ci.yml
        print_status $? "CI workflow runs backend tests"
        
        grep -q "npm test\|yarn test" .github/workflows/ci.yml
        print_status $? "CI workflow runs frontend tests"
        
        grep -q "docker build\|docker-compose" .github/workflows/ci.yml
        print_status $? "CI workflow includes Docker builds"
    fi
}

# Check documentation
check_documentation() {
    print_section "Documentation Check"
    
    [ -f "README.md" ]
    print_status $? "README.md exists"
    
    if [ -f "README.md" ]; then
        grep -qi "installation\|setup" README.md
        print_status $? "README includes installation instructions"
        
        grep -qi "docker" README.md
        print_status $? "README mentions Docker usage"
        
        grep -qi "environment\|\.env" README.md
        print_status $? "README mentions environment configuration"
    fi
    
    [ -f "DEPLOYMENT_READINESS_CHECKLIST.md" ]
    print_status $? "Deployment readiness checklist exists"
    
    # Check for documentation files
    local doc_files=("docs/ENVIRONMENT_CONFIGURATION.md" "docs/GITHUB_ACTIONS_CI_CD.md" "docs/DOCKER_DEPLOYMENT_SECRETS.md")
    for doc_file in "${doc_files[@]}"; do
        if [ -f "$doc_file" ]; then
            print_status 0 "$(basename "$doc_file") exists"
        else
            print_status 1 "$(basename "$doc_file") exists"
        fi
    done
}

# Run basic functionality tests
run_basic_tests() {
    print_section "Basic Functionality Tests"
    
    # Try to start services with docker-compose
    print_info "Testing Docker Compose startup..."
    if docker-compose up -d --build >/dev/null 2>&1; then
        print_status 0 "Docker Compose services start successfully"
        
        # Wait a moment for services to initialize
        sleep 5
        
        # Test backend health endpoint
        if curl -f http://localhost:8000/health >/dev/null 2>&1; then
            print_status 0 "Backend health endpoint responds"
        else
            print_status 1 "Backend health endpoint responds"
        fi
        
        # Test frontend accessibility
        if curl -f http://localhost:3000 >/dev/null 2>&1; then
            print_status 0 "Frontend is accessible"
        else
            print_status 1 "Frontend is accessible"
        fi
        
        # Stop services
        docker-compose down >/dev/null 2>&1
        print_info "Stopped Docker Compose services"
    else
        print_status 1 "Docker Compose services start successfully"
    fi
}

# Generate summary report
generate_summary() {
    print_section "Summary Report"
    
    local pass_rate=$((CHECKS_PASSED * 100 / TOTAL_CHECKS))
    
    echo "Total Checks: $TOTAL_CHECKS"
    echo "Passed: $CHECKS_PASSED"
    echo "Failed: $((TOTAL_CHECKS - CHECKS_PASSED))"
    echo "Pass Rate: ${pass_rate}%"
    echo ""
    
    if [ $OVERALL_STATUS -eq 0 ]; then
        echo -e "${GREEN}🎉 All checks passed! Your AI Orchestrator is ready for deployment.${NC}"
        echo ""
        echo "Next steps:"
        echo "1. Complete the full deployment readiness checklist"
        echo "2. Run integration tests in staging environment"
        echo "3. Deploy to production"
    else
        echo -e "${RED}❌ Some checks failed. Please address the issues before deployment.${NC}"
        echo ""
        echo "To fix issues:"
        echo "1. Review the failed checks above"
        echo "2. Check the documentation in the docs/ folder"
        echo "3. Run this script again after making fixes"
    fi
    
    echo ""
    echo "For detailed deployment instructions, see:"
    echo "- DEPLOYMENT_READINESS_CHECKLIST.md"
    echo "- docs/DOCKER_DEPLOYMENT_SECRETS.md"
    echo "- README.md"
}

# Main execution
main() {
    echo "Starting automated readiness verification..."
    echo "This may take a few minutes..."
    echo ""
    
    check_prerequisites
    check_project_structure
    check_environment_files
    check_backend_dependencies
    check_frontend_dependencies
    check_docker_configuration
    test_docker_builds
    check_testing_configuration
    check_cicd_configuration
    check_documentation
    run_basic_tests
    
    generate_summary
    
    exit $OVERALL_STATUS
}

# Run main function
main "$@"
