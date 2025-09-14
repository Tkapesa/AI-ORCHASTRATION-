# GitHub Actions CI/CD Pipeline Documentation

This document explains the comprehensive CI/CD pipeline setup for the AI Orchestrator project using GitHub Actions.

## 🎯 Pipeline Overview

The CI/CD pipeline automatically runs on every push and pull request to the `main` branch, ensuring code quality, running tests, and preparing for deployment.

### Pipeline Structure

```mermaid
graph TD
    A[Push/PR to main] --> B[Backend Tests & Linting]
    A --> C[Frontend Tests & Build]
    B --> D[Integration Tests]
    C --> D
    D --> E[Security Scanning]
    D --> F[Docker Build]
    E --> G[Deploy to Staging]
    F --> G
    G --> H[Smoke Tests]
```

## 🔧 Workflow Configuration

### File Location
- **Workflow File**: `.github/workflows/ci.yml`
- **Triggers**: Push to `main`/`develop`, Pull Requests to `main`

### Environment Variables
```yaml
env:
  NODE_VERSION: '18'
  PYTHON_VERSION: '3.10'
```

## 🏗️ Pipeline Jobs

### 1. Backend Tests & Linting
**Purpose**: Validates Python code quality and functionality

**Steps**:
- ✅ **Setup Python 3.10**: Uses `actions/setup-python@v4`
- ✅ **Cache Dependencies**: Caches pip packages for faster builds
- ✅ **Install Dependencies**: Installs from `requirements.txt` + dev tools
- ✅ **Lint with flake8**: Checks for syntax errors and style issues
- ✅ **Format Check**: Validates code formatting with Black
- ✅ **Import Sorting**: Checks import organization with isort
- ✅ **Run Tests**: Executes pytest with coverage reporting
- ✅ **Upload Coverage**: Sends coverage data to Codecov

**Key Commands**:
```bash
# Critical linting (fails build)
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics

# Full linting (warnings only)
flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127

# Code formatting check
black --check --diff .

# Import sorting check
isort --check-only --diff .

# Run tests with coverage
pytest --cov=. --cov-report=xml --cov-report=term-missing
```

### 2. Frontend Tests & Build
**Purpose**: Validates React application and builds production version

**Steps**:
- ✅ **Setup Node.js 18**: Uses `actions/setup-node@v4` with npm caching
- ✅ **Cache Dependencies**: Caches npm packages
- ✅ **Install Dependencies**: Runs `npm ci --legacy-peer-deps`
- ✅ **Lint Code**: Executes ESLint with zero warnings policy
- ✅ **Run Tests**: Executes Jest tests with coverage
- ✅ **Build Production**: Creates optimized production build
- ✅ **Upload Artifacts**: Stores build artifacts for deployment

**Key Commands**:
```bash
# Install dependencies
npm ci --legacy-peer-deps

# Lint with zero warnings
npm run lint

# Run tests with coverage
npm test -- --coverage --watchAll=false

# Build for production
npm run build
```

### 3. Integration Tests
**Purpose**: Tests full-stack functionality and API endpoints

**Dependencies**: Requires both backend and frontend jobs to pass

**Services**:
- **Redis**: For caching and session management

**Steps**:
- ✅ **Setup Environment**: Configures Python and Node.js
- ✅ **Start Backend**: Launches FastAPI server in background
- ✅ **Test Endpoints**: Validates health, docs, and chat endpoints
- ✅ **Stop Server**: Gracefully shuts down test server

**Test Commands**:
```bash
# Health check
curl -f http://localhost:8000/

# API documentation
curl -f http://localhost:8000/docs

# Chat endpoint
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "test integration"}'
```

### 4. Security Scanning
**Purpose**: Identifies security vulnerabilities and sensitive data

**Tools**:
- **Trivy**: Filesystem vulnerability scanner
- **Bandit**: Python security linter

**Steps**:
- ✅ **Trivy Scan**: Scans entire filesystem for vulnerabilities
- ✅ **Upload SARIF**: Sends results to GitHub Security tab
- ✅ **Bandit Scan**: Analyzes Python code for security issues
- ✅ **Upload Reports**: Stores security scan artifacts

### 5. Docker Build
**Purpose**: Creates containerized application images

**Conditions**: Only runs on `main` branch pushes

**Steps**:
- ✅ **Setup Docker Buildx**: Enables advanced Docker features
- ✅ **Login to Registry**: Authenticates with Docker Hub
- ✅ **Extract Metadata**: Generates image tags and labels
- ✅ **Build & Push**: Creates and publishes Docker images
- ✅ **Cache Layers**: Uses GitHub Actions cache for faster builds

### 6. Deploy to Staging
**Purpose**: Automatically deploys successful builds to staging

**Conditions**: 
- Only on `main` branch
- All previous jobs must pass
- Uses `staging` environment protection

**Steps**:
- ✅ **Deploy**: Placeholder for deployment commands
- ✅ **Smoke Tests**: Basic functionality validation
- ✅ **Notifications**: Success/failure alerts

## 🔐 Required Secrets

Configure these secrets in your GitHub repository settings:

### Docker Registry
```bash
DOCKERHUB_USERNAME=your_dockerhub_username
DOCKERHUB_TOKEN=your_dockerhub_access_token
```

### API Tokens (Optional - for enhanced functionality)
```bash
GITHUB_TOKEN=your_github_personal_access_token
HUGGINGFACE_TOKEN=your_huggingface_api_token
```

### Deployment (When implementing)
```bash
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
STAGING_SERVER_HOST=your_staging_server
PRODUCTION_SERVER_HOST=your_production_server
```

## 📊 Monitoring & Reporting

### Code Coverage
- **Backend**: Reports sent to Codecov with `backend` flag
- **Frontend**: Reports sent to Codecov with `frontend` flag
- **Threshold**: Maintains current coverage levels

### Artifacts Generated
- **Frontend Build**: Production-ready React application
- **Security Reports**: Trivy SARIF and Bandit JSON reports
- **Test Results**: Coverage reports and test outputs

### GitHub Integration
- **Status Checks**: Required for merge protection
- **Security Tab**: Vulnerability reports automatically uploaded
- **Artifacts**: Build outputs stored for 7 days

## 🚀 Local Testing

Test the CI pipeline locally before pushing:

```bash
# Run complete local CI simulation
./scripts/run-ci-locally.sh

# Quick backend tests only
cd backend && pytest

# Quick frontend tests only
cd frontend/orchestrator-ui && npm test
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Backend Tests Failing
```bash
# Check Python version
python --version

# Verify dependencies
pip list

# Run tests with verbose output
pytest -v
```

#### 2. Frontend Build Errors
```bash
# Clear npm cache
npm cache clean --force

# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install --legacy-peer-deps

# Check for linting errors
npm run lint
```

#### 3. Integration Tests Timeout
```bash
# Verify backend is starting
curl -v http://localhost:8000/health

# Check server logs
tail -f backend/server.log
```

#### 4. Docker Build Failures
```bash
# Test Docker build locally
docker build -t ai-orchestrator-test .

# Check Docker daemon
docker info
```

### Performance Optimization

#### 1. Dependency Caching
- **Backend**: pip cache based on `requirements.txt` hash
- **Frontend**: npm cache based on `package-lock.json` hash
- **Docker**: Layer caching with GitHub Actions cache

#### 2. Parallel Execution
- Backend and frontend jobs run in parallel
- Only integration tests wait for both to complete

#### 3. Conditional Execution
- Docker build only on `main` branch
- Deployment only after all tests pass
- Security scans run independently

## 📈 Best Practices

### 1. Code Quality Gates
- **Zero tolerance** for critical linting errors
- **Code formatting** enforced automatically
- **Test coverage** monitored and reported

### 2. Security First
- **Vulnerability scanning** on every commit
- **Sensitive data detection** prevents accidental commits
- **Dependency auditing** catches known vulnerabilities

### 3. Fast Feedback
- **Parallel jobs** for quick results
- **Intelligent caching** reduces build times
- **Early failure** stops unnecessary work

### 4. Production Readiness
- **Staging deployment** validates real-world functionality
- **Smoke tests** ensure deployment success
- **Artifact management** enables rollbacks

## 🔄 Workflow Customization

### Adding New Jobs
```yaml
new-job:
  name: Custom Job
  runs-on: ubuntu-latest
  needs: [backend-tests, frontend-tests]
  steps:
    - uses: actions/checkout@v4
    - name: Custom Step
      run: echo "Custom logic here"
```

### Environment-Specific Deployment
```yaml
deploy-production:
  if: github.ref == 'refs/heads/main' && startsWith(github.ref, 'refs/tags/')
  environment: production
  # Production deployment steps
```

### Custom Test Environments
```yaml
test-multiple-versions:
  strategy:
    matrix:
      python-version: [3.9, 3.10, 3.11]
      node-version: [16, 18, 20]
```

## 📚 Additional Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Codecov Integration](https://docs.codecov.com/docs/github-actions)
- [Docker Build Push Action](https://github.com/docker/build-push-action)
- [Security Scanning with Trivy](https://github.com/aquasecurity/trivy-action)

---

**Pipeline Status**: ✅ **Ready for Production**

**Last Updated**: September 11, 2025

**Maintained By**: AI Orchestrator Team
