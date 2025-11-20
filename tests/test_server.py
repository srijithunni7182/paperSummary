import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
import os

# Add parent directory to path to import server
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server import app

client = TestClient(app)


class TestServerEndpoints:
    """Integration tests for API endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint returns HTML."""
        response = client.get("/")
        assert response.status_code == 200
    
    @patch('server.get_latest_papers')
    def test_list_papers_success(self, mock_get_papers):
        """Test /api/papers endpoint."""
        mock_get_papers.return_value = [
            {
                "title": "Test Paper",
                "link": "http://arxiv.org/abs/2310.12345",
                "abstract": "Test abstract",
                "pdf_link": "http://arxiv.org/pdf/2310.12345.pdf",
                "published": "2024-01-01"
            }
        ]
        
        response = client.get("/api/papers?category=cs.AI")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]['title'] == "Test Paper"
    
    @patch('server.get_latest_papers')
    def test_list_papers_error(self, mock_get_papers):
        """Test /api/papers error handling."""
        mock_get_papers.side_effect = Exception("Network error")
        
        response = client.get("/api/papers?category=cs.AI")
        
        assert response.status_code == 500
        assert "Failed to fetch papers" in response.json()['detail']
    
    @patch('server.get_summary')
    def test_get_summary_cached(self, mock_get_summary):
        """Test /api/paper/summary with cached data."""
        mock_get_summary.return_value = {
            "title": "Test Paper",
            "summary": "Test summary"
        }
        
        response = client.get(
            "/api/paper/summary",
            params={
                "pdf_link": "http://arxiv.org/pdf/2310.12345.pdf",
                "title": "Test Paper",
                "abstract": "Test abstract"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['summary'] == "Test summary"
    
    @patch('server.get_summary')
    @patch('server.download_pdf')
    def test_get_summary_download_failure(self, mock_download, mock_get_summary):
        """Test /api/paper/summary with download failure."""
        mock_get_summary.return_value = None
        mock_download.return_value = None
        
        response = client.get(
            "/api/paper/summary",
            params={
                "pdf_link": "http://arxiv.org/pdf/2310.12345.pdf",
                "title": "Test Paper",
                "abstract": "Test abstract"
            }
        )
        
        assert response.status_code == 500
        assert "Failed to download paper" in response.json()['detail']
    
    @patch('server.get_social_mentions')
    def test_get_socials_success(self, mock_get_socials):
        """Test /api/paper/socials endpoint."""
        mock_get_socials.return_value = [
            {
                "title": "Twitter Discussion",
                "link": "https://twitter.com/test",
                "snippet": "Great paper!",
                "source": "Social/Web"
            }
        ]
        
        response = client.get("/api/paper/socials?title=Test Paper")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]['title'] == "Twitter Discussion"
    
    @patch('server.get_social_mentions')
    def test_get_socials_error(self, mock_get_socials):
        """Test /api/paper/socials error handling."""
        mock_get_socials.side_effect = Exception("Search error")
        
        response = client.get("/api/paper/socials?title=Test Paper")
        
        assert response.status_code == 500
        assert "Failed to fetch social mentions" in response.json()['detail']
