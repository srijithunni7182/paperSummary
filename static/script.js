document.addEventListener('DOMContentLoaded', async () => {
    const grid = document.getElementById('papers-grid');
    const categorySelect = document.getElementById('category-select');

    // Initial load
    loadPapers(grid, categorySelect.value);

    // Category change listener
    categorySelect.addEventListener('change', (e) => {
        loadPapers(grid, e.target.value);
    });
});

async function loadPapers(grid, category) {
    // Show loader
    grid.innerHTML = `
        <div class="loader-container">
            <div class="loader"></div>
            <p class="loading-text">Fetching latest papers...</p>
        </div>
    `;

    try {
        // 1. Fetch list of papers
        const response = await fetch(`/api/papers?category=${category}`);
        if (!response.ok) throw new Error('Failed to fetch papers list');

        const papers = await response.json();

        // Clear loader
        grid.innerHTML = '';

        if (papers.length === 0) {
            grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; color: #94a3b8;">No papers found.</div>';
            return;
        }

        // 2. Render cards
        papers.forEach((paper, index) => {
            // Stagger animation delay
            const delay = index * 0.1;
            const card = createPaperCard(paper, index, delay);
            grid.appendChild(card);

            // 3. Lazy load summary
            fetchSummary(paper, index);
        });

    } catch (error) {
        grid.innerHTML = `
            <div style="grid-column: 1/-1; text-align: center; color: #ef4444;">
                <h2>Oops!</h2>
                <p>Something went wrong.</p>
                <p style="font-size: 0.9rem; opacity: 0.8;">${error.message}</p>
            </div>
        `;
    }
}

function createPaperCard(paper, index, delay) {
    const div = document.createElement('div');
    div.className = 'paper-card';
    div.id = `card-${index}`;
    div.style.animationDelay = `${delay}s`;

    const date = new Date(paper.published).toLocaleDateString();

    div.innerHTML = `
        <h3 class="paper-title">${paper.title}</h3>
        <span class="paper-date">${date}</span>
        
        <div class="summary-container" id="summary-${index}">
            <div class="loading-summary">
                <div class="mini-loader"></div>
                <span>Generating summary...</span>
            </div>
        </div>
        
        <div class="actions">
            <button class="btn btn-sm btn-icon hidden" id="listen-${index}" onclick="speakSummary('${index}')">
                <span>🔊</span> Listen
            </button>
            <a href="${paper.link}" target="_blank" class="btn btn-primary btn-sm">Read Paper</a>
        </div>
    `;
    return div;
}

async function fetchSummary(paper, index) {
    const summaryContainer = document.getElementById(`summary-${index}`);
    const listenBtn = document.getElementById(`listen-${index}`);

    try {
        const params = new URLSearchParams({
            pdf_link: paper.pdf_link,
            title: paper.title,
            abstract: paper.abstract
        });

        const response = await fetch(`/api/paper/summary?${params}`);
        if (!response.ok) throw new Error('Failed to generate summary');

        const data = await response.json();

        // Store summary text for TTS
        summaryContainer.dataset.summary = data.summary;

        // Format summary (newlines to <br>)
        const formattedSummary = data.summary.replace(/\n/g, '<br>');

        summaryContainer.innerHTML = `<div class="summary-text">${formattedSummary}</div>`;

        // Show listen button
        if (listenBtn) listenBtn.classList.remove('hidden');

    } catch (error) {
        summaryContainer.innerHTML = `
            <div style="color: #ef4444; font-size: 0.9rem;">
                Failed to load summary.
            </div>
        `;
    }
}

let currentSpeech = null;

function speakSummary(index) {
    const summaryContainer = document.getElementById(`summary-${index}`);
    const text = summaryContainer.dataset.summary;

    if (!text) return;

    // Stop any current speech
    if (window.speechSynthesis.speaking) {
        window.speechSynthesis.cancel();
        if (currentSpeech === index) {
            currentSpeech = null;
            return; // Toggle off
        }
    }

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;

    window.speechSynthesis.speak(utterance);
    currentSpeech = index;
}
