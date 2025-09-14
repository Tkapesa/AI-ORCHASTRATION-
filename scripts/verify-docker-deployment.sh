#!/bin/bash

# Docker Registry & Deployment Verification Script
# This script helps verify Docker images are built and accessible

echo "🐳 Docker Registry & Deployment Verification"
echo "============================================="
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
        return 1
    fi
}

print_info() {
    echo -e "${BLUE}🔍 $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️ $1${NC}"
}

# Check if required environment variables are set
check_env_vars() {
    print_info "Checking environment variables..."
    
    if [ -z "$DOCKERHUB_USERNAME" ]; then
        print_warning "DOCKERHUB_USERNAME not set. Please set it for verification."
        export DOCKERHUB_USERNAME="your-username"
    fi
    
    if [ -z "$GITHUB_USERNAME" ]; then
        print_warning "GITHUB_USERNAME not set. Using repository owner."
        export GITHUB_USERNAME="Tkapesa"
    fi
    
    echo "Docker Hub Username: $DOCKERHUB_USERNAME"
    echo "GitHub Username: $GITHUB_USERNAME"
    echo
}

# Check if Docker is installed and running
check_docker() {
    print_info "Checking Docker installation..."
    
    if command -v docker &> /dev/null; then
        docker --version
        print_status 0 "Docker is installed"
    else
        print_status 1 "Docker is not installed"
        return 1
    fi
    
    if docker info &> /dev/null; then
        print_status 0 "Docker daemon is running"
    else
        print_status 1 "Docker daemon is not running"
        return 1
    fi
    echo
}

# Check Docker Hub images
check_dockerhub_images() {
    print_info "Checking Docker Hub images..."
    
    # Backend image
    if docker manifest inspect ${DOCKERHUB_USERNAME}/ai-orchestrator-backend:latest &> /dev/null; then
        print_status 0 "Backend image exists on Docker Hub"
        
        # Get image information
        echo "Backend image details:"
        docker manifest inspect ${DOCKERHUB_USERNAME}/ai-orchestrator-backend:latest | jq -r '.mediaType, .schemaVersion' 2>/dev/null || echo "  Image manifest available"
    else
        print_status 1 "Backend image not found on Docker Hub"
    fi
    
    # Frontend image
    if docker manifest inspect ${DOCKERHUB_USERNAME}/ai-orchestrator-frontend:latest &> /dev/null; then
        print_status 0 "Frontend image exists on Docker Hub"
        
        # Get image information
        echo "Frontend image details:"
        docker manifest inspect ${DOCKERHUB_USERNAME}/ai-orchestrator-frontend:latest | jq -r '.mediaType, .schemaVersion' 2>/dev/null || echo "  Image manifest available"
    else
        print_status 1 "Frontend image not found on Docker Hub"
    fi
    echo
}

# Check GitHub Container Registry images
check_ghcr_images() {
    print_info "Checking GitHub Container Registry images..."
    
    # Backend image
    if docker manifest inspect ghcr.io/${GITHUB_USERNAME}/ai-orchestrator-backend:latest &> /dev/null; then
        print_status 0 "Backend image exists on GHCR"
    else
        print_status 1 "Backend image not found on GHCR"
    fi
    
    # Frontend image
    if docker manifest inspect ghcr.io/${GITHUB_USERNAME}/ai-orchestrator-frontend:latest &> /dev/null; then
        print_status 0 "Frontend image exists on GHCR"
    else
        print_status 1 "Frontend image not found on GHCR"
    fi
    echo
}

# Test image pull and basic functionality
test_image_functionality() {
    print_info "Testing image functionality..."
    
    # Test backend image
    print_info "Testing backend image..."
    if docker run --rm -d --name test-backend -p 8001:8000 ${DOCKERHUB_USERNAME}/ai-orchestrator-backend:latest; then
        # Wait for container to start
        sleep 5
        
        # Test health endpoint
        if curl -s -f http://localhost:8001/health &> /dev/null; then
            print_status 0 "Backend image functional"
        else
            print_status 1 "Backend image not responding"
        fi
        
        # Stop test container
        docker stop test-backend &> /dev/null
    else
        print_status 1 "Failed to start backend test container"
    fi
    
    # Test frontend image (basic container start test)
    print_info "Testing frontend image..."
    if docker run --rm -d --name test-frontend -p 3001:3000 ${DOCKERHUB_USERNAME}/ai-orchestrator-frontend:latest; then
        # Wait for container to start
        sleep 10
        
        # Test if frontend is serving content
        if curl -s -f http://localhost:3001 &> /dev/null; then
            print_status 0 "Frontend image functional"
        else
            print_status 1 "Frontend image not responding"
        fi
        
        # Stop test container
        docker stop test-frontend &> /dev/null
    else
        print_status 1 "Failed to start frontend test container"
    fi
    echo
}

# Check GitHub Actions workflow status
check_github_actions() {
    print_info "GitHub Actions workflow verification..."
    
    if command -v gh &> /dev/null; then
        print_info "Getting latest workflow run status..."
        gh run list --workflow=ci.yml --limit=1 --json status,conclusion,headBranch
        print_status 0 "GitHub CLI available for workflow checking"
    else
        print_warning "GitHub CLI not installed. Please check Actions tab manually."
        echo "Visit: https://github.com/${GITHUB_USERNAME}/AI-ORCHASTRATION-/actions"
    fi
    echo
}

# Generate deployment commands
generate_deployment_commands() {
    print_info "Generating deployment commands..."
    
    cat > deployment-commands.md << EOF
# AI Orchestrator Deployment Commands

## Docker Compose Deployment
\`\`\`bash
# Create production environment file
cat > .env.production << 'EOL'
DOCKERHUB_USERNAME=${DOCKERHUB_USERNAME}
PYTHON_ENV=production
REACT_APP_API_URL=https://your-domain.com/api
GITHUB_TOKEN=your_github_token
HUGGINGFACE_TOKEN=your_huggingface_token
EOL

# Deploy with Docker Compose
docker-compose -f docker-compose.production.yml up -d
\`\`\`

## Individual Container Deployment
\`\`\`bash
# Backend
docker run -d \\
  --name ai-orchestrator-backend \\
  -p 8000:8000 \\
  -e PYTHON_ENV=production \\
  -e GITHUB_TOKEN=your_token \\
  -e HUGGINGFACE_TOKEN=your_token \\
  ${DOCKERHUB_USERNAME}/ai-orchestrator-backend:latest

# Frontend
docker run -d \\
  --name ai-orchestrator-frontend \\
  -p 3000:3000 \\
  -e REACT_APP_API_URL=http://localhost:8000 \\
  ${DOCKERHUB_USERNAME}/ai-orchestrator-frontend:latest
\`\`\`

## Kubernetes Deployment
\`\`\`bash
# Apply Kubernetes manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/ingress.yaml
\`\`\`

## Health Check Commands
\`\`\`bash
# Backend health
curl -f http://localhost:8000/health

# Frontend availability
curl -f http://localhost:3000

# API functionality
curl -X POST http://localhost:8000/chat \\
     -H "Content-Type: application/json" \\
     -d '{"message": "deployment test"}'
\`\`\`
EOF

    print_status 0 "Deployment commands generated in deployment-commands.md"
    echo
}

# Main execution
main() {
    echo "Starting Docker registry and deployment verification..."
    echo
    
    check_env_vars
    
    if ! check_docker; then
        echo "Docker is required for verification. Please install and start Docker."
        exit 1
    fi
    
    check_dockerhub_images
    check_ghcr_images
    check_github_actions
    
    # Only test functionality if images exist
    if docker manifest inspect ${DOCKERHUB_USERNAME}/ai-orchestrator-backend:latest &> /dev/null; then
        test_image_functionality
    else
        print_warning "Skipping functionality tests - images not found"
        echo "Run the GitHub Actions workflow to build and push images."
        echo
    fi
    
    generate_deployment_commands
    
    echo -e "${BLUE}Verification Summary${NC}"
    echo "==================="
    echo "📦 Docker Hub Images: https://hub.docker.com/u/${DOCKERHUB_USERNAME}"
    echo "📦 GitHub Container Registry: https://github.com/${GITHUB_USERNAME}?tab=packages"
    echo "🔧 GitHub Actions: https://github.com/${GITHUB_USERNAME}/AI-ORCHASTRATION-/actions"
    echo "📖 Deployment Commands: deployment-commands.md"
    echo
    echo "🎉 Verification complete!"
}

# Script execution
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi
