# Deployment Guide

This application is containerized using Docker, making it easy to deploy to various cloud platforms like Render, Railway, Fly.io, or Google Cloud Run.

## Prerequisites

1.  **Git**: Ensure your code is pushed to a GitHub repository.
2.  **Gemini API Key**: You will need your `GEMINI_API_KEY` ready to set as an environment variable.

## Option 1: Deploy to Render (Recommended for Ease)

1.  **Sign up** at [render.com](https://render.com).
2.  Click **"New +"** and select **"Web Service"**.
3.  Connect your GitHub repository.
4.  **Settings**:
    *   **Runtime**: Docker
    *   **Region**: Choose one close to you.
    *   **Instance Type**: Free (for hobby projects).
5.  **Environment Variables**:
    *   Add a key `GEMINI_API_KEY` with your actual API key value.
6.  Click **"Create Web Service"**.

Render will build the Docker image and deploy it. Your app will be live at a URL like `https://paper-reader.onrender.com`.

## Option 2: Deploy to Railway

1.  **Sign up** at [railway.app](https://railway.app).
2.  Click **"New Project"** -> **"Deploy from GitHub repo"**.
3.  Select your repository.
4.  Railway will automatically detect the `Dockerfile`.
5.  Go to the **"Variables"** tab and add `GEMINI_API_KEY`.
6.  Railway will redeploy with the key.

## Important Note on Data Persistence

This application currently stores:
*   **Summaries** in a local file `database.json`.
*   **PDFs** in a local folder `papers/`.

In most cloud "serverless" or container platforms (like Render/Railway free tiers), the file system is **ephemeral**. This means:
*   **If the app restarts, your cached summaries and downloaded PDFs will be lost.**
*   The app will simply re-fetch and re-summarize papers as needed. This is fine for a personal tool, but be aware that it might consume more Gemini API quota if the app restarts frequently.

To fix this for a production app, you would typically use a database (like PostgreSQL) and cloud storage (like AWS S3), but that requires more setup.
