document.addEventListener('DOMContentLoaded', async () => {
    const grid = document.getElementById('papers-grid');
    const categorySelect = document.getElementById('category-select');
    const refreshBtn = document.getElementById('refresh-btn');

    // Initial load
    loadPapers(grid, categorySelect.value);

    // Category change listener
    categorySelect.addEventListener('change', (e) => {
        loadPapers(grid, e.target.value);
    });

    // Refresh button listener
    refreshBtn.addEventListener('click', () => {
        if (!refreshBtn.classList.contains('loading')) {
            loadPapers(grid, categorySelect.value);
        }
    });
});

async function loadPapers(grid, category) {
    const refreshBtn = document.getElementById('refresh-btn');

    // Show loader and disable refresh button
    refreshBtn.classList.add('loading');
    refreshBtn.disabled = true;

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

        // Re-enable refresh button
        refreshBtn.classList.remove('loading');
        refreshBtn.disabled = false;

    } catch (error) {
        grid.innerHTML = `
            <div style="grid-column: 1/-1; text-align: center; color: #ef4444;">
                <h2>Oops!</h2>
                <p>Something went wrong.</p>
                <p style="font-size: 0.9rem; opacity: 0.8;">${error.message}</p>
            </div>
        `;

        // Re-enable refresh button even on error
        refreshBtn.classList.remove('loading');
        refreshBtn.disabled = false;
    }
}

function createPaperCard(paper, index, delay) {
    const div = document.createElement('div');
    div.className = 'paper-card';
    div.id = `card-${index}`;
    div.style.animationDelay = `${delay}s`;

    // Add click handler to the whole card
    div.onclick = (e) => {
        // Prevent opening modal if clicking a link
        if (e.target.closest('a')) return;
        openModal(paper, index);
    };
    div.style.cursor = 'pointer';

    const date = new Date(paper.published).toLocaleDateString();

    div.innerHTML = `
        <h3 class="paper-title">${paper.title}</h3>
        <span class="paper-date">${date}</span>
        
        <div class="summary-container" id="summary-${index}">
            <div class="loading-summary">
                <div class="mini-loader"></div>
                <span>Loading excerpt...</span>
            </div>
        </div>
        
        <div class="actions">
            <span class="read-more">Click to read more</span>
            <a href="${paper.link}" target="_blank" class="btn btn-primary btn-sm">📄 Paper</a>
        </div>
    `;

    // Store paper data for modal
    div.dataset.paperData = JSON.stringify(paper);

    return div;
}

async function fetchSummary(paper, index) {
    const summaryContainer = document.getElementById(`summary-${index}`);

    try {
        const params = new URLSearchParams({
            pdf_link: paper.pdf_link,
            title: paper.title,
            abstract: paper.abstract
        });

        const response = await fetch(`/api/paper/summary?${params}`);
        if (!response.ok) throw new Error('Failed to generate summary');

        const data = await response.json();

        // Store full summary in dataset
        summaryContainer.dataset.summary = data.summary;

        // Show excerpt (first 150 chars)
        const excerpt = data.summary.substring(0, 150) + (data.summary.length > 150 ? '...' : '');
        summaryContainer.innerHTML = `<div class="summary-excerpt">${excerpt}</div>`;

    } catch (error) {
        summaryContainer.innerHTML = `
            <div style="color: #ef4444; font-size: 0.8rem;">
                ⚠️ Summary unavailable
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

// Modal Logic
const modal = document.getElementById('social-modal');
const closeModal = document.querySelector('.close-modal');
const modalSummary = document.getElementById('modal-summary');
const modalSocials = document.getElementById('modal-socials');
const modalTitle = document.getElementById('modal-title');

if (closeModal) {
    closeModal.addEventListener('click', () => {
        modal.classList.remove('show');
        setTimeout(() => {
            modal.classList.add('hidden');
        }, 300);
    });
}

window.addEventListener('click', (event) => {
    if (event.target === modal) {
        modal.classList.remove('show');
        setTimeout(() => {
            modal.classList.add('hidden');
        }, 300);
    }
});

async function openModal(paper, index) {
    const card = document.getElementById(`card-${index}`);
    const summaryContainer = document.getElementById(`summary-${index}`);

    modal.classList.remove('hidden');
    requestAnimationFrame(() => {
        modal.classList.add('show');
    });

    modalTitle.innerText = paper.title;

    // Load full summary
    const fullSummary = summaryContainer.dataset.summary;
    if (fullSummary) {
        const formattedSummary = fullSummary.replace(/\n/g, '<br>');
        modalSummary.innerHTML = formattedSummary;
    } else {
        modalSummary.innerHTML = `
            <div class="loader-container">
                <div class="loader"></div>
                <p>Loading summary...</p>
            </div>
        `;

        // Fetch summary if not loaded
        try {
            const params = new URLSearchParams({
                pdf_link: paper.pdf_link,
                title: paper.title,
                abstract: paper.abstract
            });
            const response = await fetch(`/api/paper/summary?${params}`);
            if (response.ok) {
                const data = await response.json();
                const formattedSummary = data.summary.replace(/\n/g, '<br>');
                modalSummary.innerHTML = formattedSummary;
            } else {
                modalSummary.innerHTML = '<p style="color:#ef4444;">Failed to load summary.</p>';
            }
        } catch (error) {
            modalSummary.innerHTML = '<p style="color:#ef4444;">Failed to load summary.</p>';
        }
    }

    // Load socials
    modalSocials.innerHTML = `
        <div class="loader-container">
            <div class="loader"></div>
            <p>Searching for discussions...</p>
        </div>
    `;

    try {
        const response = await fetch(`/api/paper/socials?title=${encodeURIComponent(paper.title)}`);
        if (!response.ok) throw new Error('Failed to fetch socials');

        const data = await response.json();

        if (data.length === 0) {
            modalSocials.innerHTML = '<p style="text-align:center; color:#94a3b8;">No recent discussions found.</p>';
            return;
        }

        modalSocials.innerHTML = data.map(item => `
            <div class="social-item">
                <a href="${item.link}" target="_blank">
                    <span class="social-title">${item.title}</span>
                    <p class="social-snippet">${item.snippet}</p>
                    <span class="social-source">${item.source}</span>
                </a>
            </div>
        `).join('');

    } catch (error) {
        modalSocials.innerHTML = `
            <div style="text-align:center; color:#ef4444;">
                <p>Failed to load discussions.</p>
            </div>
        `;
    }
}
