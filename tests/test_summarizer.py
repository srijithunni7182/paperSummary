import pytest
from unittest.mock import patch, MagicMock
from summarizer import extract_text_from_pdf, summarize_text


class TestExtractTextFromPdf:
    """Test cases for extract_text_from_pdf function."""
    
    @patch('summarizer.PdfReader')
    def test_extract_text_success(self, mock_reader):
        """Test successful text extraction."""
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Test content"
        
        mock_pdf = MagicMock()
        mock_pdf.pages = [mock_page, mock_page]
        mock_reader.return_value = mock_pdf
        
        result = extract_text_from_pdf("test.pdf")
        
        assert result is not None
        assert "Test content" in result
    
    @patch('summarizer.PdfReader')
    def test_extract_text_failure(self, mock_reader):
        """Test handling of PDF reading failure."""
        mock_reader.side_effect = Exception("Invalid PDF")
        
        result = extract_text_from_pdf("invalid.pdf")
        
        assert result is None


class TestSummarizeText:
    """Test cases for summarize_text function."""
    
    def test_summarize_text_no_api_key(self, mock_env_no_key):
        """Test handling of missing API key."""
        result = summarize_text("Test text")
        
        assert result is None
    
    @patch('summarizer.genai.GenerativeModel')
    def test_summarize_text_success(self, mock_model, mock_env):
        """Test successful summary generation."""
        mock_response = MagicMock()
        mock_response.text = "This is a test summary."
        
        mock_instance = MagicMock()
        mock_instance.generate_content.return_value = mock_response
        mock_model.return_value = mock_instance
        
        result = summarize_text("Long research paper text...")
        
        assert result == "This is a test summary."
        mock_instance.generate_content.assert_called_once()
    
    @patch('summarizer.genai.GenerativeModel')
    def test_summarize_text_api_failure(self, mock_model, mock_env):
        """Test handling of API failure."""
        mock_instance = MagicMock()
        mock_instance.generate_content.side_effect = Exception("API Error")
        mock_model.return_value = mock_instance
        
        result = summarize_text("Test text")
        
        assert result is None
