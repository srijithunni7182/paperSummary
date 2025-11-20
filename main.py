import os
import sys
from dotenv import load_dotenv
from fetcher import get_daily_paper
from summarizer import extract_text_from_pdf, summarize_text
from notifier import send_email

# Load environment variables
load_dotenv()

def main():
    print("Starting Daily Paper Digest...")
    
    # 1. Fetch Paper
    print("\n--- Step 1: Fetching Paper ---")
    result = get_daily_paper()
    if not result:
        print("Failed to fetch paper. Exiting.")
        return
    
    pdf_path, title, abstract, link = result
    print(f"Paper fetched: {title}")
    
    # 2. Summarize Paper
    print("\n--- Step 2: Summarizing Paper ---")
    text = extract_text_from_pdf(pdf_path)
    if not text:
        print("Failed to extract text. Exiting.")
        return
        
    summary = summarize_text(text)
    if not summary:
        print("Failed to generate summary. Exiting.")
        return
        
    print("Summary generated successfully.")
    
    # 3. Send Email
    print("\n--- Step 3: Sending Email ---")
    to_email = "srijth.unni@gmail.com" # Hardcoded as per request, or could be env var
    subject = f"Daily Paper Digest: {title}"
    
    email_body = f"""
Here is your daily paper digest!

Title: {title}
Link: {link}

Summary:
{summary}

--------------------------------------------------
Abstract:
{abstract}
    """
    
    if send_email(subject, email_body, to_email):
        print("Process completed successfully!")
    else:
        print("Failed to send email.")

if __name__ == "__main__":
    main()
