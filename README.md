# BrainBrew ☕

Your daily dose of research - a beautiful, AI-powered tool that fetches the latest research papers from Arxiv, generates concise summaries using Google Gemini, and presents them in a modern, fun interface.

## Features

*   **Daily Feed**: Automatically fetches the latest papers from Arxiv categories (AI, CV, ML, Robotics, NLP).
*   **AI Summaries**: Uses Google Gemini 2.0 Flash to generate quick, readable summaries avoiding jargon.
*   **Text-to-Speech**: Listen to summaries with a built-in "Listen" button.
*   **Lazy Loading**: Instant page loads with on-demand summarization.
*   **Responsive Design**: A "cool looking" dark mode interface with glassmorphism effects.

## Setup

1.  **Clone the repository**:
    ```bash
    git clone <your-repo-url>
    cd BrainBrew
    ```

2.  **Create a virtual environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment**:
    Create a `.env` file in the root directory:
    ```env
    GEMINI_API_KEY=your_api_key_here
    ```

5.  **Run Locally**:
    ```bash
    uvicorn server:app --reload --port 8000
    ```
    Open [http://localhost:8000](http://localhost:8000) in your browser.

## Deployment

This project includes a `Dockerfile` and is ready for deployment on platforms like Render, Railway, or Fly.io.

See [deployment_guide.md](deployment_guide.md) for detailed instructions.

## Testing

Run the test suite to verify everything is working:

```bash
pytest tests/ -v
```

All 21 tests should pass. The test suite covers:
- RSS feed fetching and PDF downloads
- Text extraction and summarization
- Social media search
- API endpoint integration

## Troubleshooting

### Summary Not Loading

**Issue**: Papers load but summaries show "Generating summary..." indefinitely.

**Solution**: 
1. Check if `GEMINI_API_KEY` is set in your `.env` file
2. Check the server logs in `app.log` or terminal output
3. Look for error messages like "GEMINI_API_KEY not found"
4. Verify your API key is valid at [Google AI Studio](https://makersuite.google.com/app/apikey)

### Social Media Discussions Not Loading

**Issue**: Modal opens but shows "Searching the web..." indefinitely.

**Solution**:
1. Check server logs for errors from the `ddgs` library
2. Verify internet connectivity
3. The search may return no results for very new or obscure papers
4. Check browser console (F12) for JavaScript errors

### Viewing Logs

Logs are written to:
- **Console**: Real-time logs when running `uvicorn`
- **File**: `app.log` in the project directory

Example log check:
```bash
tail -f app.log
```

### Common Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| `GEMINI_API_KEY not found` | Missing API key | Add key to `.env` file |
| `Failed to download paper` | Network issue or invalid PDF URL | Check internet connection |
| `Failed to fetch papers` | Arxiv RSS feed unavailable | Try again later |
| `Failed to fetch social mentions` | DuckDuckGo search error | Check internet connection |
