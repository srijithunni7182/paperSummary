import feedparser
import requests
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def get_latest_papers(limit=10, category="cs.AI"):
    """
    Fetches the latest papers from the specified Arxiv category RSS feed.
    
    Args:
        limit (int): Number of papers to fetch.
        category (str): Arxiv category code.
        
    Returns:
        list: List of dicts containing paper metadata.
    """
    rss_url = f"http://export.arxiv.org/rss/{category}"
    logger.info(f"Fetching RSS feed from: {rss_url}")
    
    try:
        feed = feedparser.parse(rss_url)
    except Exception as e:
        logger.error(f"Error parsing RSS feed: {str(e)}", exc_info=True)
        return []
    
    if not feed.entries:
        logger.warning("No entries found in RSS feed.")
        return []
        
    papers = []
    for entry in feed.entries[:limit]:
        # Arxiv RSS 'link' usually points to the abstract page: http://arxiv.org/abs/2310.xxxxx
        # PDF link is: http://arxiv.org/pdf/2310.xxxxx.pdf
        pdf_link = entry.link.replace("/abs/", "/pdf/") + ".pdf"
        
        papers.append({
            "title": entry.title,
            "link": entry.link,
            "abstract": entry.summary,
            "pdf_link": pdf_link,
            "published": entry.published
        })
    
    logger.info(f"Successfully fetched {len(papers)} papers from {category}")
    return papers

def download_pdf(pdf_link, save_dir="papers"):
    """
    Downloads a PDF from a URL.
    """
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        
    # Generate filename from link (last part)
    filename = pdf_link.split("/")[-1]
    file_path = os.path.join(save_dir, filename)
    
    if os.path.exists(file_path):
        logger.info(f"File already exists: {file_path}")
        return file_path

    logger.info(f"Downloading PDF from: {pdf_link}")
    try:
        response = requests.get(pdf_link, stream=True)
        response.raise_for_status()
        
        with open(file_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                
        logger.info(f"Downloaded to: {file_path}")
        return file_path
        
    except Exception as e:
        logger.error(f"Error downloading PDF from {pdf_link}: {str(e)}", exc_info=True)
        return None

if __name__ == "__main__":
    # Test run
    papers = get_latest_papers(limit=2)
    for p in papers:
        print(f"Title: {p['title']}")
        download_pdf(p['pdf_link'])
