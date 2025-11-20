from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
import logging
from dotenv import load_dotenv

from fetcher import get_latest_papers, download_pdf
from summarizer import extract_text_from_pdf, summarize_text
from storage import get_summary, save_summary
from socials import get_social_mentions

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log')
    ]
)
logger = logging.getLogger(__name__)

# Validate API key on startup
if not os.getenv("GEMINI_API_KEY"):
    logger.warning("⚠️  GEMINI_API_KEY not found in environment variables. Summary generation will fail.")

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return FileResponse('static/index.html')

@app.get("/api/papers")
async def list_papers(category: str = "cs.AI"):
    """Returns a list of the latest 10 papers from the specified category."""
    try:
        logger.info(f"Fetching papers for category: {category}")
        papers = get_latest_papers(limit=10, category=category)
        logger.info(f"Successfully fetched {len(papers)} papers")
        return papers
    except Exception as e:
        logger.error(f"Error fetching papers: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch papers: {str(e)}")

@app.get("/api/paper/summary")
async def get_paper_summary(pdf_link: str, title: str, abstract: str):
    """Returns the summary for a specific paper, generating it if necessary."""
    
    try:
        # 1. Check cache
        cached_data = get_summary(pdf_link)
        if cached_data:
            logger.info(f"Returning cached summary for: {title}")
            return cached_data

        # 2. Download Paper
        logger.info(f"Downloading paper: {title}")
        pdf_path = download_pdf(pdf_link)
        if not pdf_path:
            logger.error(f"Failed to download paper: {title}")
            raise HTTPException(status_code=500, detail="Failed to download paper")
        
        # 3. Summarize
        logger.info(f"Summarizing paper: {title}")
        text = extract_text_from_pdf(pdf_path)
        if not text:
            logger.error(f"Failed to extract text from PDF: {title}")
            raise HTTPException(status_code=500, detail="Failed to extract text from PDF")
            
        summary = summarize_text(text)
        if not summary:
            logger.error(f"Failed to generate summary for: {title}")
            raise HTTPException(status_code=500, detail="Failed to generate summary. Check if GEMINI_API_KEY is set.")

        # 4. Save and Return
        data = {
            "title": title,
            "link": pdf_link,
            "abstract": abstract,
            "summary": summary,
            "pdf_path": pdf_path
        }
        save_summary(pdf_link, data)
        logger.info(f"Successfully generated and cached summary for: {title}")
        return data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error generating summary for {title}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

@app.get("/api/paper/socials")
async def get_paper_socials(title: str):
    """Returns social media mentions and news for a paper."""
    try:
        logger.info(f"Fetching socials for: {title}")
        results = get_social_mentions(title)
        logger.info(f"Found {len(results)} social mentions for: {title}")
        return results
    except Exception as e:
        logger.error(f"Error fetching socials for {title}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to fetch social mentions: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
