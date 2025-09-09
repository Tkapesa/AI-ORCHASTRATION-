# AI Orchestrator - Phase 1

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/release/python-3130/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688.svg?style=flat&logo=FastAPI)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19.1.1-61dafb.svg?style=flat&logo=react)](https://reactjs.org/)

A comprehensive full-stack application that provides AI-powered tool and model recommendations through an intuitive chat interface with a visual workflow editor. This project serves as the foundation for an intelligent orchestration platform that helps developers discover relevant tools, GitHub repositories, and machine learning models based on natural language descriptions of their projects.

## 🚀 Project Overview

The AI Orchestrator is designed to bridge the gap between project ideas and implementation by providing intelligent recommendations for:

- **Development Tools & Frameworks**: Suggests appropriate technologies based on project requirements
- **Open Source Repositories**: Discovers relevant GitHub repositories with real-time search
- **Machine Learning Models**: Recommends suitable HuggingFace models for AI/ML components
- **Visual Workflow Design**: Provides a drag-and-drop interface for planning project architecture

### Key Features

- 🤖 **Intelligent Chat Interface**: Natural language processing for project requirement analysis
- 🔍 **Real-time GitHub Search**: Live repository discovery using GitHub's API
- 🧠 **HuggingFace Integration**: Smart model recommendations from the HuggingFace Hub
- 🎨 **Visual Workflow Editor**: Interactive drag-and-drop canvas for workflow design
- 🚀 **RESTful API**: Clean, documented API endpoints for integration
- 📱 **Responsive Frontend**: Modern React-based user interface
- 🔧 **Development Ready**: Hot reload, error handling, and development tools

## 🛠 Technology Stack

### Backend Architecture
- **[FastAPI](https://fastapi.tiangolo.com/)**: Modern, fast web framework for building APIs with Python 3.13+
  - Automatic API documentation with Swagger/OpenAPI
  - Built-in request/response validation with Pydantic
  - Asynchronous support for high performance
- **[Python 3.13](https://www.python.org/)**: Latest Python runtime with enhanced performance
- **[PyGithub](https://pygithub.readthedocs.io/)**: GitHub API v3/v4 client library
- **[HuggingFace Hub](https://huggingface.co/docs/huggingface_hub/)**: Client library for HuggingFace model discovery
- **[Uvicorn](https://www.uvicorn.org/)**: Lightning-fast ASGI server implementation

### Frontend Architecture
- **[React 19.1.1](https://reactjs.org/)**: Latest React with enhanced features and performance
- **[React Flow Renderer](https://reactflow.dev/)**: Advanced library for building interactive node-based editors
- **[Axios](https://axios-http.com/)**: Promise-based HTTP client for API communication
- **[Create React App](https://create-react-app.dev/)**: Zero-configuration build setup

### Development Tools
- **CORS Middleware**: Cross-origin resource sharing for local development
- **Hot Reload**: Automatic server and client reloading during development
- **ESLint**: Code quality and style enforcement
- **Virtual Environment**: Isolated Python dependency management

## 📁 Detailed Project Structure

```
ai-orchestrator-phase1/
├── 📁 backend/                    # FastAPI backend application
│   ├── 📄 main.py                 # Main FastAPI application entry point
│   ├── 📄 requirements.txt        # Python dependencies specification
│   ├── 📁 utils/                  # Utility modules and helper functions
│   │   ├── 📄 __init__.py         # Package initialization
│   │   ├── 📄 github_tools.py     # GitHub API integration utilities
│   │   └── 📄 hf_tools.py         # HuggingFace Hub integration utilities
│   └── 📁 venv/                   # Python virtual environment (auto-generated)
├── 📁 frontend/                   # React frontend application
│   └── 📁 orchestrator-ui/        # React application root
│       ├── 📁 public/             # Static assets and HTML template
│       ├── 📁 src/                # React source code
│       │   ├── 📄 App.js          # Main application component
│       │   ├── 📄 App.css         # Application styles
│       │   └── 📄 index.js        # React application entry point
│       ├── 📄 package.json        # Node.js dependencies and scripts
│       └── 📁 node_modules/       # Node.js dependencies (auto-generated)
├── 📄 run.sh                      # Combined startup script for both services
└── 📄 README.md                   # This comprehensive documentation file
```

## 🚦 Installation & Setup

### Prerequisites

Ensure you have the following installed on your system:

- **Python 3.13+**: [Download from python.org](https://www.python.org/downloads/)
- **Node.js 18+**: [Download from nodejs.org](https://nodejs.org/en/download/)
- **npm 9+**: Usually comes with Node.js
- **Git**: [Download from git-scm.com](https://git-scm.com/downloads)

### Quick Setup (Recommended)

1. **Clone or navigate to the project directory**:
   ```bash
   cd /Users/user/Desktop/PHASE-1-FILES/ai-orchestrator-phase1
   ```

2. **Run the automated setup and start script**:
   ```bash
   ./run.sh
   ```

   This script will automatically:
   - Start the FastAPI backend on port 8000
   - Start the React frontend on port 3000
   - Handle graceful shutdown with Ctrl+C

### Manual Setup (Advanced)

#### Backend Setup

1. **Create and activate Python virtual environment**:
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the FastAPI server**:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

#### Frontend Setup

1. **Navigate to React application**:
   ```bash
   cd frontend/orchestrator-ui
   ```

2. **Install Node.js dependencies**:
   ```bash
   npm install
   ```

3. **Start the React development server**:
   ```bash
   npm start
   ```

### Environment Configuration

The application uses the following default configurations:

- **Backend API**: `http://localhost:8000`
- **Frontend UI**: `http://localhost:3000`
- **API Documentation**: `http://localhost:8000/docs`
- **Alternative API Docs**: `http://localhost:8000/redoc`

## 🎯 Usage Guide

### Basic Usage Flow

1. **Start the Application**:
   ```bash
   ./run.sh
   ```

2. **Open your web browser** and navigate to `http://localhost:3000`

3. **Enter a project description** in the chat interface, for example:
   - "Build a full-stack app to track earthquakes and send alerts"
   - "Create a weather monitoring system with real-time notifications"
   - "Develop a chatbot for customer service using AI"

4. **Click Submit** and review the AI-generated recommendations

5. **Interact with the visual workflow editor** by dragging nodes around the canvas

### Detailed Feature Guide

#### Chat Interface
- **Input**: Natural language descriptions of your project requirements
- **Processing**: Real-time API calls to GitHub and HuggingFace for relevant suggestions
- **Output**: Structured recommendations including tools, repositories, and models

#### Visual Workflow Editor
- **Node Manipulation**: Click and drag nodes to reposition them
- **Canvas Controls**: Use zoom, pan, and reset controls
- **Connection Visualization**: See relationships between workflow components

#### API Integration
- **GitHub Search**: Discovers repositories based on keywords from your input
- **HuggingFace Search**: Finds relevant machine learning models
- **Fallback Handling**: Graceful degradation when APIs are unavailable

## 📝 API Documentation

### Endpoints

#### POST `/chat`
Main endpoint for project analysis and recommendations.

**Request Body**:
```json
{
  "message": "Build a full-stack app to track earthquakes and send alerts"
}
```

**Response**:
```json
{
  "tools": [
    "FastAPI",
    "Docker", 
    "HuggingFace Transformers",
    "PyTorch",
    "NumPy"
  ],
  "license": "MIT",
  "github_links": [
    "https://github.com/tiangolo/fastapi",
    "https://github.com/huggingface/transformers",
    "https://github.com/pytorch/pytorch"
  ],
  "huggingface_models": [
    "bert-base-uncased",
    "gpt2", 
    "microsoft/DialoGPT-medium"
  ]
}
```

#### GET `/`
Health check endpoint for monitoring service status.

**Response**:
```json
{
  "message": "AI Orchestrator API is running"
}
```

### API Testing

You can test the API directly using curl:

```bash
# Health check
curl http://localhost:8000/

# Chat endpoint
curl -X POST "http://localhost:8000/chat" \
     -H "Content-Type: application/json" \
     -d '{"message": "Build a machine learning pipeline for image recognition"}'
```

Or visit the interactive API documentation at `http://localhost:8000/docs`

## 🧪 Testing & Quality Assurance

### Manual Testing Checklist

- [ ] **Backend Health Check**: Verify `http://localhost:8000/` returns success
- [ ] **API Documentation**: Confirm Swagger UI loads at `http://localhost:8000/docs`
- [ ] **Chat Endpoint**: Test POST requests to `/chat` with various inputs
- [ ] **Frontend Loading**: Ensure React app loads at `http://localhost:3000`
- [ ] **CORS Functionality**: Verify frontend can communicate with backend
- [ ] **Visual Editor**: Test node dragging and canvas interaction
- [ ] **Error Handling**: Test with invalid inputs and network failures

### Sample Test Cases

1. **Standard Project Description**:
   ```
   Input: "Create a web application for task management"
   Expected: Tools, GitHub repos, and models related to web development
   ```

2. **AI/ML Focused Request**:
   ```
   Input: "Build a computer vision system for object detection"
   Expected: ML-specific tools, vision models, and relevant repositories
   ```

3. **Edge Cases**:
   ```
   Input: Empty string, very long text, special characters
   Expected: Graceful error handling and fallback responses
   ```

## 🐛 Troubleshooting

### Common Issues and Solutions

#### Port Already in Use
```bash
# Find and kill processes using ports 3000 or 8000
lsof -ti:3000 | xargs kill -9
lsof -ti:8000 | xargs kill -9
```

#### Python Environment Issues
```bash
# Recreate virtual environment
rm -rf backend/venv
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Node.js Dependency Issues
```bash
# Clear and reinstall dependencies
cd frontend/orchestrator-ui
rm -rf node_modules package-lock.json
npm install --legacy-peer-deps
```

#### CORS Errors
- Ensure the FastAPI server includes CORS middleware
- Verify the frontend is accessing the correct backend URL
- Check browser console for specific CORS error messages

#### API Rate Limiting
- GitHub API has rate limits for unauthenticated requests
- Consider adding authentication tokens for production use
- Implement caching for frequently requested data

### Development Tips

1. **Hot Reloading**: Both servers support hot reloading during development
2. **Logging**: Check terminal outputs for detailed error messages
3. **Browser DevTools**: Use Network tab to debug API communication
4. **API Testing**: Use the built-in Swagger UI for API exploration

## 🔮 Future Roadmap

### Phase 2 Enhancements
- [ ] **Docker Integration**: Containerized deployment with docker-compose
- [ ] **Authentication System**: User accounts and session management
- [ ] **Database Integration**: PostgreSQL for persistent data storage
- [ ] **Advanced Workflow Builder**: More node types and connection options
- [ ] **Real LLM Integration**: OpenAI GPT, Anthropic Claude, or local LLMs

### Phase 3 Advanced Features
- [ ] **Code Generation**: Automatic project scaffolding and code creation
- [ ] **Deployment Automation**: One-click deployment to cloud platforms
- [ ] **Collaboration Tools**: Real-time multi-user workflow editing
- [ ] **Plugin System**: Extensible architecture for custom integrations
- [ ] **Performance Optimization**: Caching, load balancing, and scaling

### Long-term Vision
- [ ] **AI Agent Orchestration**: Automated task execution and workflow management
- [ ] **Cloud-Native Architecture**: Kubernetes deployment and microservices
- [ ] **Enterprise Features**: Advanced security, compliance, and enterprise integrations
- [ ] **Marketplace**: Community-driven plugin and template ecosystem

## 🤝 Contributing

We welcome contributions to the AI Orchestrator project! Here's how you can help:

### Development Setup
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and test thoroughly
4. Commit with descriptive messages: `git commit -m "Add amazing feature"`
5. Push to your branch: `git push origin feature/amazing-feature`
6. Open a Pull Request

### Contribution Guidelines
- Follow existing code style and conventions
- Add tests for new functionality
- Update documentation for any changes
- Ensure all tests pass before submitting

### Areas for Contribution
- Additional API integrations (GitLab, Bitbucket, etc.)
- Enhanced UI/UX design
- Performance optimizations
- Bug fixes and error handling improvements
- Documentation and tutorials

## 📄 License

This project is licensed under the MIT License - see the full license text below:

```
MIT License

Copyright (c) 2025 AI Orchestrator Project

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 🙏 Acknowledgments

- **FastAPI Team**: For creating an excellent Python web framework
- **React Team**: For the powerful frontend library
- **GitHub**: For providing the comprehensive API for repository discovery
- **HuggingFace**: For democratizing access to machine learning models
- **React Flow Team**: For the fantastic workflow visualization library

## 📞 Support

- **Documentation**: This README and inline code comments
- **API Docs**: Available at `http://localhost:8000/docs` when running
- **Issues**: Report bugs and request features through the project repository

---

**Current Status**: ✅ **Phase 1 Complete**

**Last Updated**: September 9, 2025

**Project Version**: 1.0.0
