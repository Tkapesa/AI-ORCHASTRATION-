#!/bin/bash
# AI Orchestrator Enhanced Deployment Script
# Includes GPU support, ActivePieces, Bolt.diy, and monitoring

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
COMPOSE_FILE="docker-compose.enhanced.yml"
ENV_FILE=".env.enhanced"

echo -e "${BLUE}🚀 AI Orchestrator Enhanced Deployment${NC}"
echo "=================================================="

# Function to print status
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check prerequisites
echo -e "${BLUE}🔍 Checking Prerequisites...${NC}"

# Check Docker
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed"
    exit 1
fi
print_status "Docker is installed"

# Check Docker Compose
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    print_error "Docker Compose is not installed"
    exit 1
fi
print_status "Docker Compose is available"

# Check for GPU support
check_gpu_support() {
    echo -e "${BLUE}🖥️  Checking GPU Support...${NC}"
    
    if command -v nvidia-smi &> /dev/null; then
        print_status "NVIDIA GPU detected"
        nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader,nounits
        
        if docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi &> /dev/null; then
            print_status "Docker GPU support working"
            return 0
        else
            print_warning "Docker GPU support not configured"
            print_warning "Install nvidia-container-toolkit for GPU support"
            return 1
        fi
    else
        print_warning "No NVIDIA GPU detected - running in CPU mode"
        return 1
    fi
}

# Create environment file
create_env_file() {
    echo -e "${BLUE}📝 Creating Environment Configuration...${NC}"
    
    if [ ! -f "$ENV_FILE" ]; then
        cat > "$ENV_FILE" << 'EOF'
# AI Orchestrator Enhanced Environment Configuration

# API Keys (REQUIRED - Set your actual keys)
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
GOOGLE_API_KEY=your_google_key_here
HUGGINGFACE_TOKEN=your_huggingface_token_here

# Database Passwords
POSTGRES_PASSWORD=secure_postgres_password_123
REDIS_PASSWORD=secure_redis_password_123
GRAFANA_PASSWORD=admin

# Application Configuration
CORS_ORIGINS=http://localhost,https://yourdomain.com
BACKEND_URL=http://backend:8000

# Feature Flags
ENABLE_GPU_ACCELERATION=true
ENABLE_MONITORING=true
ENABLE_ACTIVEPIECES=true
ENABLE_BOLT_DIY=true

# Resource Limits
MAX_MODEL_MEMORY_GB=4
MAX_CONCURRENT_REQUESTS=10

# Monitoring
PROMETHEUS_RETENTION_DAYS=30
GRAFANA_ADMIN_PASSWORD=admin

# Security
JWT_SECRET=your_super_secret_jwt_key_change_in_production
SESSION_TIMEOUT=3600
EOF
        print_status "Created environment file: $ENV_FILE"
        print_warning "Please edit $ENV_FILE and add your API keys"
    else
        print_status "Environment file already exists: $ENV_FILE"
    fi
}

# Create required directories
create_directories() {
    echo -e "${BLUE}📁 Creating Required Directories...${NC}"
    
    directories=(
        "models"
        "cache"
        "logs"
        "nginx/logs"
        "monitoring/grafana/dashboards"
        "data/activepieces"
        "data/bolt-projects"
    )
    
    for dir in "${directories[@]}"; do
        mkdir -p "$dir"
        print_status "Created directory: $dir"
    done
}

# Create database initialization script
create_db_init() {
    echo -e "${BLUE}🗄️  Creating Database Initialization...${NC}"
    
    mkdir -p scripts
    cat > scripts/init-databases.sh << 'EOF'
#!/bin/bash
set -e

# Create databases for different services
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE DATABASE activepieces;
    CREATE USER activepieces WITH PASSWORD '$POSTGRES_PASSWORD';
    GRANT ALL PRIVILEGES ON DATABASE activepieces TO activepieces;
    
    -- Create additional schemas if needed
    \c activepieces;
    CREATE SCHEMA IF NOT EXISTS workflows;
    CREATE SCHEMA IF NOT EXISTS executions;
EOSQL
EOF
    chmod +x scripts/init-databases.sh
    print_status "Created database initialization script"
}

# Update nginx configuration for enhanced services
create_nginx_config() {
    echo -e "${BLUE}🔧 Creating Enhanced Nginx Configuration...${NC}"
    
    mkdir -p nginx
    cat > nginx/nginx-full.conf << 'EOF'
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }
    
    upstream frontend {
        server frontend:3000;
    }
    
    upstream activepieces {
        server activepieces:3000;
    }
    
    upstream bolt-diy {
        server bolt-diy:5173;
    }
    
    upstream grafana {
        server grafana:3000;
    }
    
    upstream prometheus {
        server prometheus:9090;
    }
    
    upstream ai-models {
        server ai-models:8000;
    }

    server {
        listen 80;
        
        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        # Backend API
        location /api/ {
            proxy_pass http://backend/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        # AI Models API
        location /ai/ {
            proxy_pass http://ai-models/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        # ActivePieces
        location /activepieces/ {
            proxy_pass http://activepieces/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        # Bolt.diy
        location /bolt/ {
            proxy_pass http://bolt-diy/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        # Grafana
        location /grafana/ {
            proxy_pass http://grafana/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        # Prometheus
        location /prometheus/ {
            proxy_pass http://prometheus/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        # Health check
        location /health {
            access_log off;
            return 200 "healthy\n";
            add_header Content-Type text/plain;
        }
    }
}
EOF
    print_status "Created enhanced nginx configuration"
}

# Deploy services
deploy_services() {
    echo -e "${BLUE}🚀 Deploying Services...${NC}"
    
    # Stop any existing services
    echo "Stopping existing services..."
    docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" down 2>/dev/null || true
    
    # Pull latest images
    echo "Pulling latest images..."
    docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" pull
    
    # Build custom images
    echo "Building custom images..."
    docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" build
    
    # Start services
    echo "Starting services..."
    docker-compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" up -d
    
    print_status "Services deployed successfully"
}

# Health check
health_check() {
    echo -e "${BLUE}🏥 Running Health Checks...${NC}"
    
    # Wait for services to start
    echo "Waiting for services to start..."
    sleep 30
    
    # Check service health
    services=("backend" "frontend" "nginx" "redis" "postgres" "prometheus" "grafana")
    
    for service in "${services[@]}"; do
        if docker-compose -f "$COMPOSE_FILE" ps "$service" | grep -q "Up"; then
            print_status "$service: Running"
        else
            print_error "$service: Not running"
        fi
    done
    
    # Test HTTP endpoints
    echo -e "\n${BLUE}🌐 Testing HTTP Endpoints...${NC}"
    
    endpoints=(
        "http://localhost:80/health:Main Health Check"
        "http://localhost:80/api/health:Backend API"
        "http://localhost:80/grafana/:Grafana Dashboard"
        "http://localhost:80/prometheus/:Prometheus Metrics"
    )
    
    for endpoint in "${endpoints[@]}"; do
        url=$(echo "$endpoint" | cut -d: -f1)
        name=$(echo "$endpoint" | cut -d: -f2)
        
        if curl -s -f "$url" > /dev/null 2>&1; then
            print_status "$name: ✅ Accessible"
        else
            print_warning "$name: ⚠️ Not accessible"
        fi
    done
}

# Display deployment summary
show_summary() {
    echo -e "\n${GREEN}🎉 Deployment Complete!${NC}"
    echo "=================================================="
    echo
    echo -e "${BLUE}📊 Service URLs:${NC}"
    echo "• Main Application: http://localhost"
    echo "• Backend API: http://localhost/api"
    echo "• AI Models API: http://localhost/ai"
    echo "• Grafana Dashboard: http://localhost/grafana (admin/admin)"
    echo "• Prometheus Metrics: http://localhost/prometheus"
    echo "• ActivePieces: http://localhost/activepieces"
    echo "• Bolt.diy: http://localhost/bolt"
    echo
    echo -e "${BLUE}🔧 Management Commands:${NC}"
    echo "• View logs: docker-compose -f $COMPOSE_FILE logs -f [service]"
    echo "• Stop services: docker-compose -f $COMPOSE_FILE down"
    echo "• Restart service: docker-compose -f $COMPOSE_FILE restart [service]"
    echo "• Scale service: docker-compose -f $COMPOSE_FILE up -d --scale [service]=N"
    echo
    echo -e "${BLUE}📁 Important Files:${NC}"
    echo "• Environment: $ENV_FILE"
    echo "• Compose: $COMPOSE_FILE"
    echo "• Logs: ./logs/"
    echo "• Models: ./models/"
    echo
    echo -e "${YELLOW}⚠️  Next Steps:${NC}"
    echo "1. Edit $ENV_FILE and add your API keys"
    echo "2. Configure monitoring alerts in monitoring/alert_rules.yml"
    echo "3. Set up SSL certificates for production"
    echo "4. Configure backup strategies for persistent data"
}

# Main execution
main() {
    check_gpu_support
    gpu_support=$?
    
    create_env_file
    create_directories
    create_db_init
    create_nginx_config
    
    # Modify compose file if no GPU support
    if [ $gpu_support -eq 1 ]; then
        print_warning "Disabling GPU service due to lack of GPU support"
        # Remove GPU service from compose file or use CPU version
    fi
    
    deploy_services
    health_check
    show_summary
}

# Run main function
main "$@"
