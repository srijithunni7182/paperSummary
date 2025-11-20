import pytest
from unittest.mock import patch, MagicMock
from socials import get_social_mentions


class TestGetSocialMentions:
    """Test cases for get_social_mentions function."""
    
    @patch('socials.DDGS')
    def test_get_social_mentions_success(self, mock_ddgs):
        """Test successful social media search."""
        mock_result = {
            'title': 'Discussion on Twitter',
            'href': 'https://twitter.com/test',
            'body': 'Great paper about AI'
        }
        
        mock_instance = MagicMock()
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=False)
        mock_instance.text.return_value = [mock_result]
        mock_ddgs.return_value = mock_instance
        
        results = get_social_mentions("Test Paper", limit=5)
        
        assert len(results) == 1
        assert results[0]['title'] == 'Discussion on Twitter'
        assert results[0]['link'] == 'https://twitter.com/test'
        assert results[0]['source'] == 'Social/Web'
    
    @patch('socials.DDGS')
    def test_get_social_mentions_empty(self, mock_ddgs):
        """Test handling of no results."""
        mock_instance = MagicMock()
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=False)
        mock_instance.text.return_value = []
        mock_ddgs.return_value = mock_instance
        
        results = get_social_mentions("Obscure Paper", limit=5)
        
        assert results == []
    
    @patch('socials.DDGS')
    def test_get_social_mentions_exception(self, mock_ddgs):
        """Test handling of search exception."""
        mock_ddgs.side_effect = Exception("Search API error")
        
        results = get_social_mentions("Test Paper", limit=5)
        
        assert results == []
