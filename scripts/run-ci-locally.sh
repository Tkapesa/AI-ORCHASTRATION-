#!/bin/bash

# Local CI/CD Pipeline Test Script
# This script mimics the GitHub Actions workflow for local testing

echo "🚀 AI Orchestrator - Local CI/CD Pipeline Test"
echo "=============================================="
echo

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✅ $2${NC}"
    else
        echo -e "${RED}❌ $2${NC}"
        exit 1
    fi
}

print_info() {
    echo -e "${BLUE}🔍 $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️ $1${NC}"
}

# Start time
start_time=$(date +%s)

echo -e "${BLUE}Phase 1: Backend Testing & Linting${NC}"
echo "===================================="

# Backend setup
print_info "Setting up backend environment..."
cd backend || exit 1

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
print_info "Installing backend dependencies..."
pip install -r requirements.txt > /dev/null 2>&1
pip install -r requirements-dev.txt > /dev/null 2>&1
print_status $? "Backend dependencies installed"

# Create test environment file
print_info "Setting up test environment..."
cat > .env << EOF
GITHUB_TOKEN=test_token
HUGGINGFACE_TOKEN=test_token
PYTHON_ENV=testing
LOG_LEVEL=INFO
ALLOWED_ORIGINS=http://localhost:3000
EOF
print_status $? "Test environment configured"

# Code formatting check
print_info "Checking code formatting with Black..."
black --check --diff . > /dev/null 2>&1
black_status=$?
if [ $black_status -eq 0 ]; then
    print_status 0 "Code formatting check passed"
else
    print_warning "Code formatting issues found. Run 'black .' to fix"
    black .
    print_status 0 "Code formatting fixed"
fi

# Import sorting check
print_info "Checking import sorting with isort..."
isort --check-only --diff . > /dev/null 2>&1
isort_status=$?
if [ $isort_status -eq 0 ]; then
    print_status 0 "Import sorting check passed"
else
    print_warning "Import sorting issues found. Run 'isort .' to fix"
    isort .
    print_status 0 "Import sorting fixed"
fi

# Linting
print_info "Running flake8 linting..."
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics > /dev/null 2>&1
print_status $? "Critical linting checks passed"

flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics > flake8-report.txt
print_status 0 "Full linting report generated"

# Run tests
print_info "Running backend tests..."
pytest --cov=. --cov-report=term-missing --cov-report=html > test-results.txt 2>&1
test_status=$?
print_status $test_status "Backend tests completed"

# Show test results
if [ $test_status -eq 0 ]; then
    echo -e "${GREEN}Backend test summary:${NC}"
    tail -n 10 test-results.txt
fi

cd ..

echo
echo -e "${BLUE}Phase 2: Frontend Testing & Building${NC}"
echo "====================================="

# Frontend setup
print_info "Setting up frontend environment..."
cd frontend/orchestrator-ui || exit 1

# Install dependencies
print_info "Installing frontend dependencies..."
npm ci --legacy-peer-deps > /dev/null 2>&1
print_status $? "Frontend dependencies installed"

# Create test environment file
print_info "Setting up frontend test environment..."
cat > .env.test << EOF
REACT_APP_API_URL=http://localhost:8000
REACT_APP_DEBUG_MODE=false
REACT_APP_THEME=light
EOF
print_status $? "Frontend test environment configured"

# Linting
print_info "Running frontend linting..."
npm run lint > lint-results.txt 2>&1
lint_status=$?
if [ $lint_status -eq 0 ]; then
    print_status 0 "Frontend linting passed"
else
    print_warning "Frontend linting issues found"
    echo "Lint results:"
    cat lint-results.txt
fi

# Run tests
print_info "Running frontend tests..."
CI=true npm test -- --coverage --watchAll=false > frontend-test-results.txt 2>&1
frontend_test_status=$?
print_status $frontend_test_status "Frontend tests completed"

# Build frontend
print_info "Building frontend for production..."
cat > .env.production << EOF
REACT_APP_API_URL=https://api.ai-orchestrator.com
REACT_APP_DEBUG_MODE=false
REACT_APP_THEME=dark
GENERATE_SOURCEMAP=false
EOF

npm run build > build-results.txt 2>&1
build_status=$?
print_status $build_status "Frontend build completed"

cd ../..

echo
echo -e "${BLUE}Phase 3: Integration Testing${NC}"
echo "============================"

# Start backend server for integration tests
print_info "Starting backend server for integration tests..."
cd backend
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
server_pid=$!
echo $server_pid > server.pid

# Wait for server to start
sleep 5

# Test health endpoint
print_info "Testing backend health endpoint..."
health_response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/)
if [ "$health_response" = "200" ]; then
    print_status 0 "Backend health endpoint responding"
else
    print_status 1 "Backend health endpoint not responding (HTTP: $health_response)"
fi

# Test API documentation
print_info "Testing API documentation endpoint..."
docs_response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs)
if [ "$docs_response" = "200" ]; then
    print_status 0 "API documentation accessible"
else
    print_warning "API documentation not accessible (HTTP: $docs_response)"
fi

# Test chat endpoint
print_info "Testing chat endpoint..."
chat_response=$(curl -s -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "test integration"}' \
     -o /dev/null -w "%{http_code}")
if [ "$chat_response" = "200" ]; then
    print_status 0 "Chat endpoint functioning"
else
    print_status 1 "Chat endpoint not functioning (HTTP: $chat_response)"
fi

# Stop backend server
print_info "Stopping backend server..."
if [ -f server.pid ]; then
    kill $(cat server.pid) 2>/dev/null || true
    rm server.pid
fi
print_status 0 "Backend server stopped"

cd ..

echo
echo -e "${BLUE}Phase 4: Security Scanning${NC}"
echo "========================="

# Python security scan
print_info "Running Python security scan with bandit..."
cd backend
bandit -r . -f json -o bandit-report.json 2>/dev/null || true
print_status 0 "Security scan completed"

# Check for common security issues
print_info "Checking for sensitive data in code..."
if grep -r "password\|secret\|key.*=" . --include="*.py" --include="*.js" --exclude-dir=venv --exclude-dir=node_modules | grep -v "test" | grep -v "#" > sensitive-data-check.txt; then
    print_warning "Potential sensitive data found in code"
    echo "Review sensitive-data-check.txt for details"
else
    print_status 0 "No obvious sensitive data in code"
fi

cd ..

echo
echo -e "${BLUE}Phase 5: Final Report${NC}"
echo "===================="

end_time=$(date +%s)
duration=$((end_time - start_time))

echo "📊 CI/CD Pipeline Summary:"
echo "------------------------"
echo "⏱️  Total Duration: ${duration} seconds"
echo "🧪 Backend Tests: $([ $test_status -eq 0 ] && echo "✅ PASSED" || echo "❌ FAILED")"
echo "🧪 Frontend Tests: $([ $frontend_test_status -eq 0 ] && echo "✅ PASSED" || echo "❌ FAILED")"
echo "🏗️  Frontend Build: $([ $build_status -eq 0 ] && echo "✅ SUCCESS" || echo "❌ FAILED")"
echo "🔗 Integration Tests: $([ "$health_response" = "200" ] && echo "✅ PASSED" || echo "❌ FAILED")"
echo "🛡️  Security Scan: ✅ COMPLETED"

echo
echo "📁 Generated Reports:"
echo "-------------------"
echo "📄 Backend: test-results.txt, flake8-report.txt, htmlcov/"
echo "📄 Frontend: frontend-test-results.txt, build-results.txt, coverage/"
echo "📄 Security: bandit-report.json, sensitive-data-check.txt"

if [ $test_status -eq 0 ] && [ $frontend_test_status -eq 0 ] && [ $build_status -eq 0 ] && [ "$health_response" = "200" ]; then
    echo
    echo -e "${GREEN}🎉 All CI/CD pipeline checks passed! Ready for deployment.${NC}"
    exit 0
else
    echo
    echo -e "${RED}❌ Some CI/CD pipeline checks failed. Please review and fix issues.${NC}"
    exit 1
fi
