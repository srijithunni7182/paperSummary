from ddgs import DDGS
import time
import logging

logger = logging.getLogger(__name__)

def get_social_mentions(query, limit=5):
    """
    Searches for social media mentions and news using DuckDuckGo.
    """
    results = []
    try:
        # Search for Twitter/X mentions
        with DDGS() as ddgs:
            # Search for "Paper Title" + twitter/news
            # Simplified query to ensure results
            search_query = f"{query} twitter news discussion"
            logger.info(f"Searching socials with query: {search_query}")
            
            ddgs_gen = ddgs.text(search_query, max_results=limit)
            for r in ddgs_gen:
                results.append({
                    "title": r['title'],
                    "link": r['href'],
                    "snippet": r['body'],
                    "source": "Social/Web"
                })
        
        logger.info(f"Found {len(results)} social mentions")
                
    except Exception as e:
        logger.error(f"Error searching socials: {str(e)}", exc_info=True)
        
    return results

if __name__ == "__main__":
    # Test
    mentions = get_social_mentions("Attention is All You Need")
    for m in mentions:
        print(m)
