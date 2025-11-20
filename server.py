from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from dotenv import load_dotenv

from fetcher import get_latest_papers, download_pdf
from summarizer import extract_text_from_pdf, summarize_text
from storage import get_summary, save_summary

# Load environment variables
load_dotenv()

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return FileResponse('static/index.html')

@app.get("/api/papers")
async def list_papers(category: str = "cs.AI"):
    """Returns a list of the latest 10 papers from the specified category."""
    return get_latest_papers(limit=10, category=category)

@app.get("/api/paper/summary")
async def get_paper_summary(pdf_link: str, title: str, abstract: str):
    """Returns the summary for a specific paper, generating it if necessary."""
    
    # 1. Check cache
    cached_data = get_summary(pdf_link)
    if cached_data:
        print(f"Returning cached summary for: {title}")
        return cached_data

    # 2. Download Paper
    print(f"Downloading paper: {title}")
    pdf_path = download_pdf(pdf_link)
    if not pdf_path:
        raise HTTPException(status_code=500, detail="Failed to download paper")
    
    # 3. Summarize
    print(f"Summarizing paper: {title}")
    text = extract_text_from_pdf(pdf_path)
    if not text:
        raise HTTPException(status_code=500, detail="Failed to extract text from PDF")
        
    summary = summarize_text(text)
    if not summary:
        raise HTTPException(status_code=500, detail="Failed to generate summary")

    # 4. Save and Return
    data = {
        "title": title,
        "link": pdf_link, # Using PDF link as key/link for simplicity
        "abstract": abstract,
        "summary": summary,
        "pdf_path": pdf_path
    }
    save_summary(pdf_link, data)
    return data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
