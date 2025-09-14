#!/bin/bash
# GPU Configuration and Health Check Script

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🖥️  GPU Configuration Health Check${NC}"
echo "=================================================="

# Check NVIDIA GPU presence
check_nvidia_gpu() {
    echo -e "${BLUE}🔍 Checking NVIDIA GPU...${NC}"
    
    if command -v nvidia-smi &> /dev/null; then
        echo -e "${GREEN}✅ NVIDIA GPU detected${NC}"
        echo
        nvidia-smi --query-gpu=name,memory.total,memory.free,utilization.gpu --format=csv,noheader
        echo
        return 0
    else
        echo -e "${RED}❌ No NVIDIA GPU detected or nvidia-smi not available${NC}"
        return 1
    fi
}

# Check Docker GPU support
check_docker_gpu() {
    echo -e "${BLUE}🐳 Checking Docker GPU Support...${NC}"
    
    if docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi &> /dev/null; then
        echo -e "${GREEN}✅ Docker GPU support working${NC}"
        return 0
    else
        echo -e "${RED}❌ Docker GPU support not configured${NC}"
        echo
        echo -e "${YELLOW}To install NVIDIA Container Toolkit:${NC}"
        echo "1. Ubuntu/Debian:"
        echo "   curl -s -L https://nvidia.github.io/nvidia-container-runtime/gpgkey | sudo apt-key add -"
        echo "   distribution=\$(. /etc/os-release;echo \$ID\$VERSION_ID)"
        echo "   curl -s -L https://nvidia.github.io/nvidia-container-runtime/\$distribution/nvidia-container-runtime.list | sudo tee /etc/apt/sources.list.d/nvidia-container-runtime.list"
        echo "   sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit"
        echo "   sudo systemctl restart docker"
        echo
        echo "2. CentOS/RHEL:"
        echo "   sudo dnf install -y nvidia-container-toolkit"
        echo "   sudo systemctl restart docker"
        return 1
    fi
}

# Test GPU container
test_gpu_container() {
    echo -e "${BLUE}🧪 Testing GPU Container...${NC}"
    
    echo "Running CUDA test container..."
    docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 bash -c "nvidia-smi && echo 'GPU test successful!'"
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ GPU container test passed${NC}"
        return 0
    else
        echo -e "${RED}❌ GPU container test failed${NC}"
        return 1
    fi
}

# Check system requirements
check_system_requirements() {
    echo -e "${BLUE}💻 Checking System Requirements...${NC}"
    
    # Check RAM
    total_ram=$(free -g | awk '/^Mem:/{print $2}')
    if [ "$total_ram" -ge 8 ]; then
        echo -e "${GREEN}✅ RAM: ${total_ram}GB (sufficient)${NC}"
    else
        echo -e "${YELLOW}⚠️  RAM: ${total_ram}GB (recommended: 8GB+)${NC}"
    fi
    
    # Check CPU cores
    cpu_cores=$(nproc)
    if [ "$cpu_cores" -ge 4 ]; then
        echo -e "${GREEN}✅ CPU Cores: $cpu_cores (sufficient)${NC}"
    else
        echo -e "${YELLOW}⚠️  CPU Cores: $cpu_cores (recommended: 4+)${NC}"
    fi
    
    # Check disk space
    available_space=$(df -BG . | awk 'NR==2 {print $4}' | sed 's/G//')
    if [ "$available_space" -ge 50 ]; then
        echo -e "${GREEN}✅ Disk Space: ${available_space}GB available (sufficient)${NC}"
    else
        echo -e "${YELLOW}⚠️  Disk Space: ${available_space}GB available (recommended: 50GB+)${NC}"
    fi
}

# Main execution
main() {
    gpu_available=0
    
    check_system_requirements
    echo
    
    if check_nvidia_gpu; then
        echo
        if check_docker_gpu; then
            echo
            if test_gpu_container; then
                gpu_available=1
                echo
                echo -e "${GREEN}🎉 GPU configuration is ready for AI model inference!${NC}"
            fi
        fi
    fi
    
    echo
    echo -e "${BLUE}📋 Summary:${NC}"
    echo "=================================================="
    
    if [ $gpu_available -eq 1 ]; then
        echo -e "${GREEN}✅ GPU Support: Fully configured${NC}"
        echo -e "${GREEN}✅ AI Models Service: Can use GPU acceleration${NC}"
        echo -e "${GREEN}✅ Deployment: Use docker-compose.enhanced.yml${NC}"
    else
        echo -e "${YELLOW}⚠️  GPU Support: Not available${NC}"
        echo -e "${YELLOW}⚠️  AI Models Service: Will use CPU only${NC}"
        echo -e "${YELLOW}⚠️  Deployment: Remove GPU runtime from ai-models service${NC}"
    fi
    
    echo
    echo -e "${BLUE}🚀 Next Steps:${NC}"
    if [ $gpu_available -eq 1 ]; then
        echo "1. Run: ./deploy-enhanced.sh"
        echo "2. Access AI Models API at: http://localhost/ai/"
        echo "3. Monitor GPU usage in Grafana dashboard"
    else
        echo "1. Modify docker-compose.enhanced.yml to remove 'runtime: nvidia' from ai-models service"
        echo "2. Run: ./deploy-enhanced.sh"
        echo "3. AI models will run on CPU (slower but functional)"
    fi
}

main "$@"
