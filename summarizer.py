import os
import logging
import google.generativeai as genai
from pypdf import PdfReader

logger = logging.getLogger(__name__)

def extract_text_from_pdf(pdf_path):
    """
    Extracts text from a PDF file.
    """
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        logger.info(f"Successfully extracted {len(text)} characters from PDF")
        return text
    except Exception as e:
        logger.error(f"Error extracting text from PDF {pdf_path}: {str(e)}", exc_info=True)
        return None

def summarize_text(text):
    """
    Summarizes the given text using Gemini API.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY not found in environment variables")
        return None
        
    genai.configure(api_key=api_key)
    
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        prompt = (
            "Please provide a concise summary of the following research paper text. "
            "Focus on the main problem, the proposed solution, and the key results. "
            "Keep it under 300 words.\n\n"
            f"{text[:30000]}" # Truncate to avoid token limits if necessary
        )
        
        logger.info("Sending request to Gemini API")
        response = model.generate_content(prompt)
        logger.info("Successfully received summary from Gemini API")
        return response.text
    except Exception as e:
        logger.error(f"Error generating summary with Gemini API: {str(e)}", exc_info=True)
        return None

if __name__ == "__main__":
    # Test run (requires a dummy PDF and API key)
    pass
