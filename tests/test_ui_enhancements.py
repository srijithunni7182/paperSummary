import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server import app

client = TestClient(app)


class TestUIEnhancements:
    """Tests for UI enhancements - summary excerpts and combined modal."""
    
    @patch('server.get_latest_papers')
    @patch('server.get_summary')
    @patch('server.download_pdf')
    @patch('server.extract_text_from_pdf')
    @patch('server.summarize_text')
    def test_summary_excerpt_generation(self, mock_summarize, mock_extract, mock_download, mock_get_summary, mock_get_papers):
        """Test that summary API returns full text for excerpt generation."""
        # Setup mocks
        mock_get_papers.return_value = [{
            "title": "Test Paper",
            "link": "http://arxiv.org/abs/2310.12345",
            "abstract": "Test abstract",
            "pdf_link": "http://arxiv.org/pdf/2310.12345.pdf",
            "published": "2024-01-01"
        }]
        
        mock_get_summary.return_value = None
        mock_download.return_value = "test.pdf"
        mock_extract.return_value = "Test paper content"
        
        # Create a long summary to test excerpt
        long_summary = "This is a test summary. " * 20  # > 150 chars
        mock_summarize.return_value = long_summary
        
        # Request summary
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
        assert 'summary' in data
        assert len(data['summary']) > 150  # Full summary returned
        assert data['summary'] == long_summary
    
    @patch('server.get_social_mentions')
    def test_socials_endpoint_for_modal(self, mock_get_socials):
        """Test that socials endpoint works for modal integration."""
        mock_get_socials.return_value = [
            {
                "title": "Twitter Discussion",
                "link": "https://twitter.com/test",
                "snippet": "Great paper!",
                "source": "Social/Web"
            },
            {
                "title": "Reddit Thread",
                "link": "https://reddit.com/r/test",
                "snippet": "Interesting findings",
                "source": "Social/Web"
            }
        ]
        
        response = client.get("/api/paper/socials?title=Test Paper")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]['title'] == "Twitter Discussion"
        assert data[1]['title'] == "Reddit Thread"
    
    def test_static_files_served(self):
        """Test that updated static files are served correctly."""
        # Test CSS
        response = client.get("/static/style.css")
        assert response.status_code == 200
        content = response.text
        assert '--accent-purple' in content  # New CSS variable
        assert '--accent-pink' in content  # New CSS variable
        assert 'refresh-btn' in content  # Refresh button styles
        
        # Test JS
        response = client.get("/static/script.js")
        assert response.status_code == 200
        content = response.text
        assert 'summary-excerpt' in content  # New excerpt class
        assert 'modal-summary' in content  # New modal element
        assert 'modal-socials' in content  # New modal element
        assert 'refresh-btn' in content  # Refresh button reference
        
        # Test HTML
        response = client.get("/static/index.html")
        assert response.status_code == 200
        content = response.text
        assert 'modal-section summary' in content  # New modal section
        assert 'modal-section socials' in content  # New modal section
        assert 'refresh-btn' in content  # Refresh button element
        assert '🔄 Refresh' in content  # Refresh button text
    
    @patch('server.get_summary')
    @patch('server.download_pdf')
    @patch('server.extract_text_from_pdf')
    @patch('server.summarize_text')
    def test_summary_caching_for_modal(self, mock_summarize, mock_extract, mock_download, mock_get_summary):
        """Test that cached summaries work for modal display."""
        cached_summary = "This is a cached summary for testing modal display."
        
        mock_get_summary.return_value = {
            "title": "Cached Paper",
            "summary": cached_summary,
            "link": "http://arxiv.org/pdf/2310.12345.pdf"
        }
        
        response = client.get(
            "/api/paper/summary",
            params={
                "pdf_link": "http://arxiv.org/pdf/2310.12345.pdf",
                "title": "Cached Paper",
                "abstract": "Test abstract"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['summary'] == cached_summary
        
        # Verify download/extract/summarize were NOT called (cache hit)
        mock_download.assert_not_called()
        mock_extract.assert_not_called()
        mock_summarize.assert_not_called()
