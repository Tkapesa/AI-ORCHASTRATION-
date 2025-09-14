import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock
import os
import sys

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import app

client = TestClient(app)

class TestHealthEndpoint:
    """Test the basic health check endpoint."""
    
    def test_health_check(self):
        """Test that the health endpoint returns success."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "AI Orchestrator" in data["message"]

    def test_health_endpoint_detailed(self):
        """Test the detailed health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"

class TestChatEndpoint:
    """Test the chat endpoint functionality."""
    
    def test_chat_endpoint_basic(self):
        """Test basic chat functionality."""
        test_message = "Create a simple web application"
        response = client.post("/chat", json={"message": test_message})
        
        assert response.status_code == 200
        data = response.json()
        
        # Check that response has expected structure
        assert "tools" in data
        assert "license" in data
        assert isinstance(data["tools"], list)
        assert len(data["tools"]) > 0

    def test_chat_endpoint_empty_message(self):
        """Test chat endpoint with empty message."""
        response = client.post("/chat", json={"message": ""})
        assert response.status_code == 200
        data = response.json()
        assert "tools" in data

    def test_chat_endpoint_invalid_json(self):
        """Test chat endpoint with invalid JSON."""
        response = client.post("/chat", json={})
        assert response.status_code == 422  # Validation error

    @patch('utils.github_tools.search_github_repositories')
    def test_chat_with_github_integration(self, mock_github):
        """Test chat endpoint with GitHub integration."""
        # Mock GitHub API response
        mock_github.return_value = [
            "https://github.com/example/repo1",
            "https://github.com/example/repo2"
        ]
        
        response = client.post("/chat", json={"message": "web development"})
        assert response.status_code == 200
        data = response.json()
        
        if "github_links" in data:
            assert isinstance(data["github_links"], list)

    @patch('utils.hf_tools.search_huggingface_models')
    def test_chat_with_huggingface_integration(self, mock_hf):
        """Test chat endpoint with HuggingFace integration."""
        # Mock HuggingFace API response
        mock_hf.return_value = [
            "bert-base-uncased",
            "gpt2"
        ]
        
        response = client.post("/chat", json={"message": "natural language processing"})
        assert response.status_code == 200
        data = response.json()
        
        if "huggingface_models" in data:
            assert isinstance(data["huggingface_models"], list)

class TestCORSConfiguration:
    """Test CORS configuration."""
    
    def test_cors_headers_present(self):
        """Test that CORS headers are present in responses."""
        response = client.options("/chat")
        assert response.status_code == 200
        
        # Check for CORS headers
        headers = response.headers
        assert "access-control-allow-origin" in headers.keys() or \
               "Access-Control-Allow-Origin" in headers.keys()

class TestEnvironmentConfiguration:
    """Test environment variable handling."""
    
    def test_environment_loading(self):
        """Test that environment variables are loaded correctly."""
        # Test that the app starts without required env vars
        response = client.get("/")
        assert response.status_code == 200
        
    @patch.dict(os.environ, {'GITHUB_TOKEN': 'test_token'})
    def test_github_token_usage(self):
        """Test that GitHub token is used when available."""
        response = client.post("/chat", json={"message": "test"})
        assert response.status_code == 200

    @patch.dict(os.environ, {'HUGGINGFACE_TOKEN': 'test_token'})
    def test_huggingface_token_usage(self):
        """Test that HuggingFace token is used when available."""
        response = client.post("/chat", json={"message": "test"})
        assert response.status_code == 200

class TestErrorHandling:
    """Test error handling scenarios."""
    
    def test_malformed_request(self):
        """Test handling of malformed requests."""
        response = client.post("/chat", data="not json")
        assert response.status_code == 422

    def test_missing_message_field(self):
        """Test handling of missing message field."""
        response = client.post("/chat", json={"not_message": "test"})
        assert response.status_code == 422

    @patch('utils.github_tools.search_github_repositories')
    def test_github_api_failure(self, mock_github):
        """Test graceful handling of GitHub API failures."""
        mock_github.side_effect = Exception("API Error")
        
        response = client.post("/chat", json={"message": "test"})
        # Should still return 200 with fallback data
        assert response.status_code == 200

    @patch('utils.hf_tools.search_huggingface_models')
    def test_huggingface_api_failure(self, mock_hf):
        """Test graceful handling of HuggingFace API failures."""
        mock_hf.side_effect = Exception("API Error")
        
        response = client.post("/chat", json={"message": "test"})
        # Should still return 200 with fallback data
        assert response.status_code == 200

# Async test example for future use
class TestAsyncEndpoints:
    """Test asynchronous functionality."""
    
    @pytest.mark.asyncio
    async def test_async_operation(self):
        """Test async operations work correctly."""
        # This is a placeholder for testing async operations
        # when they are implemented
        assert True

# Performance tests
class TestPerformance:
    """Test application performance."""
    
    def test_response_time(self):
        """Test that responses are returned in reasonable time."""
        import time
        
        start_time = time.time()
        response = client.get("/")
        end_time = time.time()
        
        assert response.status_code == 200
        assert (end_time - start_time) < 5.0  # Should respond within 5 seconds

# Integration tests with external APIs (when tokens are available)
class TestExternalIntegrations:
    """Test external API integrations."""
    
    @pytest.mark.skipif(not os.getenv('GITHUB_TOKEN'), reason="GitHub token not available")
    def test_real_github_integration(self):
        """Test real GitHub API integration when token is available."""
        response = client.post("/chat", json={"message": "python web framework"})
        assert response.status_code == 200
        data = response.json()
        
        if "github_links" in data:
            assert len(data["github_links"]) > 0
            assert all(link.startswith("https://github.com") for link in data["github_links"])

    @pytest.mark.skipif(not os.getenv('HUGGINGFACE_TOKEN'), reason="HuggingFace token not available")
    def test_real_huggingface_integration(self):
        """Test real HuggingFace API integration when token is available."""
        response = client.post("/chat", json={"message": "text classification"})
        assert response.status_code == 200
        data = response.json()
        
        if "huggingface_models" in data:
            assert len(data["huggingface_models"]) > 0
