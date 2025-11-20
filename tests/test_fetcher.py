import pytest
from unittest.mock import patch, MagicMock
import feedparser
from fetcher import get_latest_papers, download_pdf


class TestGetLatestPapers:
    """Test cases for get_latest_papers function."""
    
    @patch('fetcher.feedparser.parse')
    def test_get_latest_papers_success(self, mock_parse):
        """Test successful paper fetching."""
        # Mock RSS feed response
        mock_entry = MagicMock()
        mock_entry.title = "Test Paper"
        mock_entry.link = "http://arxiv.org/abs/2310.12345"
        mock_entry.summary = "Test abstract"
        mock_entry.published = "2024-01-01"
        
        mock_feed = MagicMock()
        mock_feed.entries = [mock_entry]
        mock_parse.return_value = mock_feed
        
        papers = get_latest_papers(limit=1, category="cs.AI")
        
        assert len(papers) == 1
        assert papers[0]['title'] == "Test Paper"
        assert papers[0]['pdf_link'] == "http://arxiv.org/pdf/2310.12345.pdf"
    
    @patch('fetcher.feedparser.parse')
    def test_get_latest_papers_empty(self, mock_parse):
        """Test handling of empty RSS feed."""
        mock_feed = MagicMock()
        mock_feed.entries = []
        mock_parse.return_value = mock_feed
        
        papers = get_latest_papers(limit=10, category="cs.AI")
        
        assert papers == []
    
    @patch('fetcher.feedparser.parse')
    def test_get_latest_papers_exception(self, mock_parse):
        """Test handling of RSS parsing exception."""
        mock_parse.side_effect = Exception("Network error")
        
        papers = get_latest_papers(limit=10, category="cs.AI")
        
        assert papers == []


class TestDownloadPdf:
    """Test cases for download_pdf function."""
    
    @patch('fetcher.os.path.exists')
    def test_download_pdf_already_exists(self, mock_exists):
        """Test when PDF already exists locally."""
        mock_exists.return_value = True
        
        result = download_pdf("http://arxiv.org/pdf/2310.12345.pdf")
        
        assert result == "papers/2310.12345.pdf"
    
    @patch('fetcher.os.path.exists')
    @patch('fetcher.requests.get')
    @patch('builtins.open', create=True)
    @patch('fetcher.os.makedirs')
    def test_download_pdf_success(self, mock_makedirs, mock_open, mock_get, mock_exists):
        """Test successful PDF download."""
        mock_exists.return_value = False
        
        mock_response = MagicMock()
        mock_response.iter_content = lambda chunk_size: [b'test data']
        mock_get.return_value = mock_response
        
        result = download_pdf("http://arxiv.org/pdf/2310.12345.pdf")
        
        assert result == "papers/2310.12345.pdf"
        mock_get.assert_called_once()
    
    @patch('fetcher.os.path.exists')
    @patch('fetcher.requests.get')
    @patch('fetcher.os.makedirs')
    def test_download_pdf_failure(self, mock_makedirs, mock_get, mock_exists):
        """Test handling of download failure."""
        mock_exists.return_value = False
        mock_get.side_effect = Exception("Network error")
        
        result = download_pdf("http://arxiv.org/pdf/2310.12345.pdf")
        
        assert result is None
