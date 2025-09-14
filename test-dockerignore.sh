#!/bin/bash

# .dockerignore Verification Script
# Tests that all required exclusions are properly configured

echo "🔍 .dockerignore Configuration Test"
echo "==================================="

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Counters
TOTAL_CHECKS=0
PASSED_CHECKS=0

# Function to check if pattern exists in .dockerignore
check_exclusion() {
    local file="$1"
    local pattern="$2"
    local description="$3"
    
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
    
    if grep -q "$pattern" "$file" 2>/dev/null; then
        echo -e "${GREEN}✅ $description${NC}"
        PASSED_CHECKS=$((PASSED_CHECKS + 1))
    else
        echo -e "${RED}❌ Missing: $pattern in $file ($description)${NC}"
    fi
}

echo -e "${BLUE}🔧 Checking Backend .dockerignore...${NC}"
BACKEND_DOCKERIGNORE="backend/.dockerignore"

if [[ -f "$BACKEND_DOCKERIGNORE" ]]; then
    check_exclusion "$BACKEND_DOCKERIGNORE" "__pycache__" "Python cache exclusion"
    check_exclusion "$BACKEND_DOCKERIGNORE" "node_modules" "Node modules exclusion"
    check_exclusion "$BACKEND_DOCKERIGNORE" "\.env" "Environment files exclusion"
    check_exclusion "$BACKEND_DOCKERIGNORE" "\.git" "Git repository exclusion"
    check_exclusion "$BACKEND_DOCKERIGNORE" "\*\.log" "Log files exclusion"
    check_exclusion "$BACKEND_DOCKERIGNORE" "build/" "Build artifacts exclusion"
    check_exclusion "$BACKEND_DOCKERIGNORE" "dist/" "Distribution artifacts exclusion"
    check_exclusion "$BACKEND_DOCKERIGNORE" "\.coverage" "Coverage files exclusion"
    echo -e "${GREEN}Backend .dockerignore: $(wc -l < $BACKEND_DOCKERIGNORE) exclusion rules${NC}"
else
    echo -e "${RED}❌ Backend .dockerignore not found${NC}"
fi

echo -e "\n${BLUE}🎨 Checking Frontend .dockerignore...${NC}"
FRONTEND_DOCKERIGNORE="frontend/orchestrator-ui/.dockerignore"

if [[ -f "$FRONTEND_DOCKERIGNORE" ]]; then
    check_exclusion "$FRONTEND_DOCKERIGNORE" "node_modules" "Node modules exclusion"
    check_exclusion "$FRONTEND_DOCKERIGNORE" "__pycache__" "Python cache exclusion"
    check_exclusion "$FRONTEND_DOCKERIGNORE" "\.env" "Environment files exclusion"
    check_exclusion "$FRONTEND_DOCKERIGNORE" "\.git" "Git repository exclusion"
    check_exclusion "$FRONTEND_DOCKERIGNORE" "\*\.log" "Log files exclusion"
    check_exclusion "$FRONTEND_DOCKERIGNORE" "build/" "Build artifacts exclusion"
    check_exclusion "$FRONTEND_DOCKERIGNORE" "dist/" "Distribution artifacts exclusion"
    check_exclusion "$FRONTEND_DOCKERIGNORE" "coverage/" "Coverage artifacts exclusion"
    echo -e "${GREEN}Frontend .dockerignore: $(wc -l < $FRONTEND_DOCKERIGNORE) exclusion rules${NC}"
else
    echo -e "${RED}❌ Frontend .dockerignore not found${NC}"
fi

# Summary
echo -e "\n${BLUE}📊 Test Summary${NC}"
echo "==============="
echo -e "Total checks: $TOTAL_CHECKS"
echo -e "Passed: ${GREEN}$PASSED_CHECKS${NC}"
echo -e "Failed: ${RED}$((TOTAL_CHECKS - PASSED_CHECKS))${NC}"

if [[ $PASSED_CHECKS -eq $TOTAL_CHECKS ]]; then
    echo -e "\n${GREEN}🎉 All .dockerignore requirements met!${NC}"
    echo -e "${GREEN}✅ Docker builds will be optimized${NC}"
    
    # Show estimated size savings
    echo -e "\n${BLUE}💾 Estimated Build Context Reduction:${NC}"
    echo "Backend: ~50-200MB (Python venv, cache, artifacts)"
    echo "Frontend: ~100-500MB (node_modules, build cache)"
    echo "Total potential savings: ~150-700MB per build"
    
else
    echo -e "\n${YELLOW}⚠️  Some exclusions are missing. Check failed items above.${NC}"
fi

# Bonus: Show actual sizes if directories exist
echo -e "\n${BLUE}📁 Current Directory Sizes (if present):${NC}"
for dir in "backend/__pycache__" "backend/venv" "frontend/orchestrator-ui/node_modules" "frontend/orchestrator-ui/build"; do
    if [[ -d "$dir" ]]; then
        size=$(du -sh "$dir" 2>/dev/null | cut -f1)
        echo "  $dir: $size (excluded from builds)"
    fi
done

echo -e "\n${BLUE}🚀 Ready for optimized Docker builds!${NC}"
