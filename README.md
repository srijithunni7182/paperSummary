# Daily Paper Digest 📰

A beautiful, AI-powered tool that fetches the latest research papers from Arxiv, generates concise summaries using Google Gemini, and presents them in a modern card-deck interface.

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
    cd PaperReader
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
