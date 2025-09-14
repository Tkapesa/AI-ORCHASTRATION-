#!/bin/bash
# Enhanced DevOps Verification Script
# Comprehensive check of all Docker and orchestration components

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m'

echo -e "${PURPLE}🔍 Enhanced DevOps Infrastructure Verification${NC}"
echo "============================================================"

# Counters for summary
total_checks=0
passed_checks=0
failed_checks=0
warning_checks=0

# Function to track results
check_result() {
    total_checks=$((total_checks + 1))
    case $1 in
        "pass") passed_checks=$((passed_checks + 1)) ;;
        "fail") failed_checks=$((failed_checks + 1)) ;;
        "warning") warning_checks=$((warning_checks + 1)) ;;
    esac
}

# Check function with status tracking
check_component() {
    local name="$1"
    local command="$2"
    local type="${3:-pass}"
    
    echo -n "Checking $name... "
    
    if eval "$command" >/dev/null 2>&1; then
        echo -e "${GREEN}✅ PASS${NC}"
        check_result "pass"
        return 0
    else
        if [ "$type" = "warning" ]; then
            echo -e "${YELLOW}⚠️  WARNING${NC}"
            check_result "warning"
            return 1
        else
            echo -e "${RED}❌ FAIL${NC}"
            check_result "fail"
            return 1
        fi
    fi
}

# Section headers
section_header() {
    echo -e "\n${BLUE}📋 $1${NC}"
    echo "------------------------------------------------------------"
}

# 1. Docker Infrastructure
section_header "Docker Infrastructure"

check_component "Docker Engine" "docker --version"
check_component "Docker Compose V2" "docker compose version"
check_component "Docker Service Running" "docker info"

# 2. Existing Docker Configurations
section_header "Docker Configuration Files"

check_component "Base docker-compose.yml" "test -f docker-compose.yml"
check_component "Production compose" "test -f docker-compose.production.yml"
check_component "Development compose" "test -f docker-compose.dev.yml"
check_component "Enhanced compose" "test -f docker-compose.enhanced.yml"

check_component "Backend Dockerfile" "test -f backend/Dockerfile"
check_component "Frontend Dockerfile" "test -f frontend/orchestrator-ui/Dockerfile"
check_component "Nginx Dockerfile" "test -f nginx/Dockerfile"

# 3. Environment Configuration
section_header "Environment Configuration"

check_component "Environment example" "test -f .env.example"
check_component "Backend env template" "test -f backend/.env.template"
check_component "Frontend env template" "test -f frontend/orchestrator-ui/.env.template"
check_component "Enhanced env file" "test -f .env.enhanced" "warning"

# 4. Enhanced Services Structure
section_header "Enhanced Services Structure"

check_component "Services directory" "test -d services"
check_component "AI Models service" "test -d services/ai-models"
check_component "AI Models Dockerfile" "test -f services/ai-models/Dockerfile"
check_component "AI Models requirements" "test -f services/ai-models/requirements.txt"
check_component "AI Models main.py" "test -f services/ai-models/main.py"

# 5. Monitoring Configuration
section_header "Monitoring Configuration"

check_component "Monitoring directory" "test -d monitoring"
check_component "Prometheus config" "test -f monitoring/prometheus.yml"
check_component "Alert rules" "test -f monitoring/alert_rules.yml"
check_component "AlertManager config" "test -f monitoring/alertmanager.yml"
check_component "Grafana datasources" "test -f monitoring/grafana/datasources/datasources.yml"

# 6. Deployment Scripts
section_header "Deployment Scripts"

check_component "Enhanced deployment script" "test -x deploy-enhanced.sh"
check_component "GPU check script" "test -x scripts/check-gpu-config.sh"
check_component "Verification script" "test -x scripts/verify-readiness.sh" "warning"

# 7. GPU Support (Optional)
section_header "GPU Support (Optional)"

check_component "NVIDIA GPU detected" "command -v nvidia-smi" "warning"
check_component "NVIDIA Container Toolkit" "docker run --rm --gpus all hello-world" "warning"

# 8. Network and Storage
section_header "Network and Storage Preparation"

check_component "Models directory" "test -d models" "warning"
check_component "Cache directory" "test -d cache" "warning"
check_component "Logs directory" "test -d logs" "warning"
check_component "Nginx logs directory" "test -d nginx/logs" "warning"

# 9. ActivePieces Integration Readiness
section_header "ActivePieces Integration Readiness"

# Check if ActivePieces is configured in compose file
if grep -q "activepieces" docker-compose.enhanced.yml; then
    echo -e "${GREEN}✅ ActivePieces configured in compose file${NC}"
    check_result "pass"
else
    echo -e "${RED}❌ ActivePieces not found in compose file${NC}"
    check_result "fail"
fi

# 10. Bolt.diy Integration Readiness
section_header "Bolt.diy Integration Readiness"

# Check if Bolt.diy is configured in compose file
if grep -q "bolt-diy" docker-compose.enhanced.yml; then
    echo -e "${GREEN}✅ Bolt.diy configured in compose file${NC}"
    check_result "pass"
else
    echo -e "${RED}❌ Bolt.diy not found in compose file${NC}"
    check_result "fail"
fi

# 11. Security Configuration
section_header "Security Configuration"

check_component "Non-root users in Dockerfiles" "grep -r 'USER.*[^root]' */Dockerfile" "warning"
check_component "Health checks in services" "grep -c 'healthcheck' docker-compose.enhanced.yml"
check_component "Resource limits configured" "grep -c 'deploy:' docker-compose.enhanced.yml"

# 12. Production Readiness
section_header "Production Readiness Features"

check_component "SSL/TLS ready" "test -d nginx/ssl" "warning"
check_component "Backup strategy docs" "grep -r 'backup' *.md" "warning"
check_component "Monitoring alerts configured" "grep -c 'alert:' monitoring/alert_rules.yml"

# 13. API Keys and Secrets Management
section_header "API Keys and Secrets Management"

echo -n "Checking API key placeholders... "
if grep -q "your_.*_key_here" .env.enhanced 2>/dev/null; then
    echo -e "${YELLOW}⚠️  API keys need to be configured${NC}"
    check_result "warning"
else
    echo -e "${GREEN}✅ API keys appear to be configured${NC}"
    check_result "pass"
fi

# 14. Service Orchestration Completeness
section_header "Service Orchestration Completeness"

services_count=$(grep -c "^[[:space:]]*[a-zA-Z-]*:" docker-compose.enhanced.yml | head -1)
echo "Total services configured: $services_count"

expected_services=("backend" "frontend" "nginx" "ai-models" "activepieces" "bolt-diy" "redis" "postgres" "prometheus" "grafana" "alertmanager" "loki")

for service in "${expected_services[@]}"; do
    check_component "$service service" "grep -q \"$service:\" docker-compose.enhanced.yml"
done

# 15. Documentation and DevOps Audit
section_header "Documentation and DevOps Audit"

check_component "DevOps audit report" "test -f DEVOPS_AUDIT_REPORT.md"
check_component "Enhanced compose documentation" "grep -q 'Enhanced AI Orchestrator' docker-compose.enhanced.yml"
check_component "Deployment documentation" "grep -q 'Deployment' DEVOPS_AUDIT_REPORT.md"

# Final Summary
echo -e "\n${PURPLE}📊 VERIFICATION SUMMARY${NC}"
echo "============================================================"

# Calculate percentages
pass_percent=$((passed_checks * 100 / total_checks))
warn_percent=$((warning_checks * 100 / total_checks))
fail_percent=$((failed_checks * 100 / total_checks))

echo -e "Total Checks: $total_checks"
echo -e "${GREEN}✅ Passed: $passed_checks ($pass_percent%)${NC}"
echo -e "${YELLOW}⚠️  Warnings: $warning_checks ($warn_percent%)${NC}"
echo -e "${RED}❌ Failed: $failed_checks ($fail_percent%)${NC}"

echo -e "\n${BLUE}🎯 Overall Status:${NC}"
if [ $failed_checks -eq 0 ]; then
    if [ $warning_checks -eq 0 ]; then
        echo -e "${GREEN}🎉 EXCELLENT - Ready for production deployment!${NC}"
        deployment_status="PRODUCTION_READY"
    else
        echo -e "${YELLOW}🚀 GOOD - Ready for deployment with minor optimizations${NC}"
        deployment_status="DEPLOYMENT_READY"
    fi
else
    if [ $failed_checks -le 3 ]; then
        echo -e "${YELLOW}⚠️  ACCEPTABLE - Minor issues need attention${NC}"
        deployment_status="NEEDS_MINOR_FIXES"
    else
        echo -e "${RED}❌ NEEDS WORK - Several critical issues found${NC}"
        deployment_status="NEEDS_MAJOR_FIXES"
    fi
fi

echo -e "\n${BLUE}🚀 Recommended Next Steps:${NC}"
case $deployment_status in
    "PRODUCTION_READY")
        echo "1. Run: ./deploy-enhanced.sh"
        echo "2. Configure SSL certificates for production"
        echo "3. Set up automated backups"
        echo "4. Configure external monitoring alerts"
        ;;
    "DEPLOYMENT_READY")
        echo "1. Address warnings (optional optimizations)"
        echo "2. Run: ./deploy-enhanced.sh"
        echo "3. Test all service endpoints"
        echo "4. Configure production secrets"
        ;;
    "NEEDS_MINOR_FIXES")
        echo "1. Fix critical failed checks first"
        echo "2. Run verification again"
        echo "3. Then proceed with deployment"
        ;;
    "NEEDS_MAJOR_FIXES")
        echo "1. Address all failed checks"
        echo "2. Review DEVOPS_AUDIT_REPORT.md"
        echo "3. Re-run verification before deployment"
        ;;
esac

echo -e "\n${BLUE}📚 Key Resources:${NC}"
echo "• DevOps Audit: DEVOPS_AUDIT_REPORT.md"
echo "• Enhanced Compose: docker-compose.enhanced.yml"
echo "• Deployment Script: ./deploy-enhanced.sh"
echo "• GPU Check: ./scripts/check-gpu-config.sh"

# Return appropriate exit code
if [ $failed_checks -eq 0 ]; then
    exit 0
else
    exit 1
fi
