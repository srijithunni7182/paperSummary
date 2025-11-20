import os
import google.generativeai as genai
from pypdf import PdfReader

def extract_text_from_pdf(pdf_path):
    """
    Extracts text from a PDF file.
    """
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return None

def summarize_text(text):
    """
    Summarizes the given text using Gemini API.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in environment variables.")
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
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error generating summary: {e}")
        return None

if __name__ == "__main__":
    # Test run (requires a dummy PDF and API key)
    pass
