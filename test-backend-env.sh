#!/bin/bash

# Backend Environment Configuration Test Script
# Verifies that all required environment variables are configured

echo "🔐 Backend Environment Configuration Test"
echo "========================================"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Test counter
TOTAL_TESTS=0
PASSED_TESTS=0

# Function to test environment variable
test_env_var() {
    local var_name="$1"
    local description="$2"
    local required="$3"
    
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    
    if grep -q "^$var_name=" backend/.env 2>/dev/null; then
        local value=$(grep "^$var_name=" backend/.env | cut -d'=' -f2-)
        if [[ -n "$value" && "$value" != "your_${var_name,,}_here" ]]; then
            echo -e "${GREEN}✅ $description: configured${NC}"
            PASSED_TESTS=$((PASSED_TESTS + 1))
        else
            if [[ "$required" == "true" ]]; then
                echo -e "${RED}❌ $description: needs actual value${NC}"
            else
                echo -e "${YELLOW}⚠️  $description: using default value${NC}"
                PASSED_TESTS=$((PASSED_TESTS + 1))
            fi
        fi
    else
        echo -e "${RED}❌ $description: not found in .env${NC}"
    fi
}

# Check if backend/.env exists
if [[ ! -f "backend/.env" ]]; then
    echo -e "${RED}❌ backend/.env file not found${NC}"
    echo -e "${BLUE}💡 Copy backend/.env.template to backend/.env and configure it${NC}"
    exit 1
fi

echo -e "${BLUE}🔍 Checking required environment variables...${NC}"

# Test required variables
test_env_var "GITHUB_API_TOKEN" "GitHub API Token" "true"
test_env_var "HUGGINGFACE_API_TOKEN" "HuggingFace API Token" "true"
test_env_var "APP_ENV" "Application Environment" "false"
test_env_var "FRONTEND_URL" "Frontend URL" "false"

echo -e "\n${BLUE}🔍 Checking optional configuration...${NC}"

# Test optional variables
test_env_var "API_HOST" "API Host" "false"
test_env_var "API_PORT" "API Port" "false"
test_env_var "CORS_ORIGINS" "CORS Origins" "false"
test_env_var "LOG_LEVEL" "Log Level" "false"

# Check file sizes
echo -e "\n${BLUE}📁 Configuration file information:${NC}"
if [[ -f "backend/.env" ]]; then
    echo "📄 .env: $(wc -l < backend/.env) lines"
fi
if [[ -f "backend/.env.template" ]]; then
    echo "📄 .env.template: $(wc -l < backend/.env.template) lines"
fi

# Summary
echo -e "\n${BLUE}📊 Test Summary${NC}"
echo "==============="
echo -e "Total tests: $TOTAL_TESTS"
echo -e "Passed: ${GREEN}$PASSED_TESTS${NC}"
echo -e "Failed: ${RED}$((TOTAL_TESTS - PASSED_TESTS))${NC}"

if [[ $PASSED_TESTS -eq $TOTAL_TESTS ]]; then
    echo -e "\n${GREEN}🎉 Environment configuration is complete!${NC}"
    echo -e "${GREEN}✅ Ready to start the backend${NC}"
    
    echo -e "\n${BLUE}🚀 Next steps:${NC}"
    echo "1. Set your actual API tokens in backend/.env"
    echo "2. Start the backend: cd backend && python main.py"
    echo "3. Test health check: curl http://localhost:8000/health"
    
else
    echo -e "\n${YELLOW}⚠️  Some configuration is missing or incomplete.${NC}"
    echo -e "\n${BLUE}🛠️  Required actions:${NC}"
    echo "1. Copy backend/.env.template to backend/.env (if not done)"
    echo "2. Get GitHub API token: https://github.com/settings/tokens"
    echo "3. Get HuggingFace token: https://huggingface.co/settings/tokens"
    echo "4. Update GITHUB_API_TOKEN and HUGGINGFACE_API_TOKEN in backend/.env"
fi

# Show API token setup instructions
echo -e "\n${BLUE}🔑 API Token Setup Instructions:${NC}"
echo ""
echo "📋 GitHub API Token:"
echo "   1. Go to: https://github.com/settings/tokens"
echo "   2. Create new token with 'public_repo' scope"
echo "   3. Copy token to GITHUB_API_TOKEN in backend/.env"
echo ""
echo "📋 HuggingFace API Token:"
echo "   1. Go to: https://huggingface.co/settings/tokens"
echo "   2. Create new token with read access"
echo "   3. Copy token to HUGGINGFACE_API_TOKEN in backend/.env"
echo ""
echo "📋 Example .env configuration:"
echo "   GITHUB_API_TOKEN=ghp_your_actual_github_token"
echo "   HUGGINGFACE_API_TOKEN=hf_your_actual_huggingface_token"

echo -e "\n${BLUE}🔍 Current token status:${NC}"
if grep -q "your_github_token_here" backend/.env 2>/dev/null; then
    echo -e "${YELLOW}⚠️  GitHub token: placeholder value (needs real token)${NC}"
else
    echo -e "${GREEN}✅ GitHub token: configured${NC}"
fi

if grep -q "your_huggingface_token_here" backend/.env 2>/dev/null; then
    echo -e "${YELLOW}⚠️  HuggingFace token: placeholder value (needs real token)${NC}"
else
    echo -e "${GREEN}✅ HuggingFace token: configured${NC}"
fi
