document.addEventListener("DOMContentLoaded", () => {
    // DOM Selectors
    const analyzeForm = document.getElementById("analyze-form");
    const articleUrlInput = document.getElementById("article-url");
    const articleTextInput = document.getElementById("article-text");
    const clearBtn = document.getElementById("clear-btn");
    const submitBtn = document.getElementById("submit-btn");
    const btnText = submitBtn.querySelector(".btn-text");
    const btnLoader = submitBtn.querySelector(".btn-loader");
    
    const resultsPlaceholder = document.getElementById("results-placeholder");
    const resultsContainer = document.getElementById("results-container");
    const credibilityScore = document.getElementById("credibility-score");
    const scoreRating = document.getElementById("score-rating");
    const gaugeFillCircle = document.getElementById("gauge-fill-circle");
    
    const classificationBadge = document.getElementById("classification-badge");
    const biasBadge = document.getElementById("bias-badge");
    
    const domainSection = document.getElementById("domain-section");
    const domainName = document.getElementById("domain-name");
    const domainRatingBadge = document.getElementById("domain-rating-badge");
    const domainMeta = document.getElementById("domain-meta");
    
    const clickbaitVal = document.getElementById("clickbait-val");
    const loadedVal = document.getElementById("loaded-val");
    const readabilityVal = document.getElementById("readability-val");
    const highlightedTextViewer = document.getElementById("highlighted-text-viewer");
    
    const factMatchesList = document.getElementById("fact-matches-list");
    const liveNewsList = document.getElementById("live-news-list");
    const terminalBody = document.getElementById("terminal-body");
    const consoleActivity = document.getElementById("console-activity");
    const claimsBrowser = document.getElementById("claims-browser");

    const API_BASE = ""; // Relative paths since server acts as static host

    // Circle gauge properties
    const CIRCUMFERENCE = 251.2;

    // Initialize Gauge to 0
    gaugeFillCircle.style.strokeDashoffset = CIRCUMFERENCE;

    // Fetch Pre-seeded Fact Checks on Load
    async function loadPreseededClaims() {
        writeTerminalLine("System", "Fetching database fact-checks...");
        try {
            const response = await fetch(`${API_BASE}/api/factchecks`);
            if (!response.ok) throw new Error("Server responded with error status");
            const claims = await response.json();
            
            claimsBrowser.innerHTML = "";
            claims.forEach(claimObj => {
                const card = document.createElement("button");
                card.className = "claim-loader-card";
                card.type = "button";
                
                const verdictClass = claimObj.verdict.toUpperCase() === "TRUE" ? "text-success" : "text-danger";
                
                card.innerHTML = `
                    <div class="claim-loader-title">${escapeHtml(claimObj.claim)}</div>
                    <div class="claim-loader-meta">
                        <span>Source: ${escapeHtml(claimObj.source)}</span>
                        <span class="${verdictClass}">${escapeHtml(claimObj.verdict)}</span>
                    </div>
                `;
                
                card.addEventListener("click", () => {
                    articleTextInput.value = claimObj.claim;
                    articleUrlInput.value = getMockUrlForClaim(claimObj.claim);
                    // Scroll to top/form smoothly
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                    // Auto-submit analysis
                    submitAnalysis();
                });
                
                claimsBrowser.appendChild(card);
            });
            writeTerminalLine("System", "Database fact-checks loaded successfully.", "text-success");
        } catch (error) {
            writeTerminalLine("Error", `Failed to load pre-seeded claims: ${error.message}`, "text-danger");
            claimsBrowser.innerHTML = `<p class="text-danger">Failed to load database claims. Ensure the backend server is running.</p>`;
        }
    }

    function getMockUrlForClaim(claim) {
        if (claim.includes("5G")) return "https://www.infowars.com/5g-mind-control";
        if (claim.includes("bleach")) return "https://www.miraclejuices.co/cure-all";
        if (claim.includes("moon")) return "https://www.theonion.com/moon-staged-hollywood";
        if (claim.includes("internet")) return "https://www.nationalenquirer.com/internet-shutdown";
        if (claim.includes("Vaccines")) return "https://www.nytimes.com/vaccines-cdc-safety";
        return "";
    }

    // Helper: Escape HTML
    function escapeHtml(str) {
        return str
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    // Write line to log console
    function writeTerminalLine(sender, message, cssClass = "") {
        const line = document.createElement("div");
        line.className = `terminal-line ${cssClass}`;
        const timeStr = new Date().toTimeString().split(' ')[0];
        line.innerHTML = `<span class="text-muted">[${timeStr}]</span> <span class="text-info">${sender}:</span> ${message}`;
        terminalBody.appendChild(line);
        terminalBody.scrollTop = terminalBody.scrollHeight;
    }

    // Clear Form & Results
    clearBtn.addEventListener("click", () => {
        analyzeForm.reset();
        resultsPlaceholder.classList.remove("hidden");
        resultsContainer.classList.add("hidden");
        gaugeFillCircle.style.strokeDashoffset = CIRCUMFERENCE;
        writeTerminalLine("System", "Workspace cleared.");
    });

    // Form Submit Handler
    analyzeForm.addEventListener("submit", (e) => {
        e.preventDefault();
        submitAnalysis();
    });

    // Trigger Analysis
    async function submitAnalysis() {
        const text = articleTextInput.value.trim();
        const url = articleUrlInput.value.trim();

        if (!text) {
            alert("Please paste text to analyze.");
            return;
        }

        // Enter loading state
        submitBtn.disabled = true;
        clearBtn.disabled = true;
        btnText.textContent = "Analyzing...";
        btnLoader.classList.remove("hidden");
        consoleActivity.textContent = "ANALYZING";
        consoleActivity.style.backgroundColor = "rgba(245, 158, 11, 0.2)";
        consoleActivity.style.color = "var(--warning)";
        
        // Hide container, show placeholder during prep
        resultsContainer.classList.add("hidden");
        resultsPlaceholder.classList.remove("hidden");
        
        writeTerminalLine("Network", `Dispatching payload to /api/analyze...`);

        try {
            const response = await fetch(`${API_BASE}/api/analyze`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ text, url })
            });

            if (!response.ok) {
                const errData = await response.json().catch(() => ({}));
                throw new Error(errData.error || `HTTP ${response.status}`);
            }

            const data = await response.json();
            
            // Progressive Console Logging Animation
            await displayLogsProgressively(data.logs);

            // Populate Report Results
            resultsPlaceholder.classList.add("hidden");
            resultsContainer.classList.remove("hidden");
            
            // Score circle animation
            animateGauge(data.credibility_score);
            
            // Classification Badge
            classificationBadge.textContent = data.classification;
            classificationBadge.className = "badge"; // Reset classes
            if (data.classification === "REAL") {
                classificationBadge.classList.add("badge-real");
            } else {
                classificationBadge.classList.add("badge-fake");
            }
            
            // Bias Badge
            biasBadge.textContent = data.bias || "Neutral";

            // Domain Reputation Section
            if (url) {
                domainSection.classList.remove("hidden");
                domainName.textContent = data.source_reputation.domain;
                domainRatingBadge.textContent = data.source_reputation.rating;
                
                // Add color matching based on domain rating
                domainRatingBadge.className = "badge";
                const rating = data.source_reputation.rating;
                if (rating === "HIGH_CREDIBILITY") {
                    domainRatingBadge.classList.add("badge-real");
                    domainMeta.textContent = `This source (${data.source_reputation.domain}) has an established reputation for reliable factual reporting.`;
                } else if (rating === "LOW_CREDIBILITY") {
                    domainRatingBadge.classList.add("badge-fake");
                    domainMeta.textContent = `Warning: This source is recognized for propagating disinformation, conspiracy theories, or highly biased reports.`;
                } else if (rating === "SATIRE") {
                    domainRatingBadge.classList.add("badge-bias");
                    domainMeta.textContent = `This source produces satirical content. It is not intended to represent factual reports.`;
                } else {
                    domainRatingBadge.classList.add("badge-secondary");
                    domainMeta.textContent = `No verified records found in our credibility database for this domain.`;
                }
            } else {
                domainSection.classList.add("hidden");
            }

            // Heuristic Values
            clickbaitVal.textContent = `${data.linguistics.clickbait_score}%`;
            loadedVal.textContent = `${data.linguistics.loaded_language_score}%`;
            readabilityVal.textContent = `${data.linguistics.readability_score}/100`;

            // Inline Text Highlighting
            renderLexicalHighlights(text, data.linguistics.highlighted_segments);

            // Fact Checks
            renderFactMatches(data.fact_check_matches);

            // Live News Results
            renderLiveNews(data.live_news || []);

        } catch (error) {
            writeTerminalLine("Error", `Analysis Pipeline Fault: ${error.message}`, "text-danger");
            alert(`Analysis failed: ${error.message}`);
        } finally {
            // Restore button state
            submitBtn.disabled = false;
            clearBtn.disabled = false;
            btnText.textContent = "Compute Verification";
            btnLoader.classList.add("hidden");
            consoleActivity.textContent = "IDLE";
            consoleActivity.style.backgroundColor = "rgba(255, 255, 255, 0.05)";
            consoleActivity.style.color = "var(--text-secondary)";
        }
    }

    // Animate Circular Gauge
    function animateGauge(score) {
        credibilityScore.textContent = `${score}%`;
        
        // Map score description text
        if (score >= 75) {
            scoreRating.textContent = "High Credibility";
            scoreRating.style.color = "var(--success)";
        } else if (score >= 45) {
            scoreRating.textContent = "Mixed / Satirical";
            scoreRating.style.color = "var(--warning)";
        } else {
            scoreRating.textContent = "Low Credibility / Fake";
            scoreRating.style.color = "var(--danger)";
        }

        // Animate stroke dash offset
        // 100 score -> offset 0
        // 0 score -> offset CIRCUMFERENCE
        const offset = CIRCUMFERENCE * (1 - score / 100);
        gaugeFillCircle.style.strokeDashoffset = offset;
    }

    // Highlight lexical items inside text
    function renderLexicalHighlights(rawText, segments) {
        if (!segments || segments.length === 0) {
            highlightedTextViewer.innerHTML = `<p>${escapeHtml(rawText)}</p>`;
            return;
        }

        let resultHTML = "";
        let currentIndex = 0;

        // Ensure sorted segments (should be from server)
        segments.sort((a, b) => a.start - b.start);

        segments.forEach(seg => {
            const start = seg.start;
            const end = seg.end;
            const type = seg.type; // "clickbait" or "loaded_language"
            const wordText = seg.text;

            // Append plain text up to segment start
            resultHTML += escapeHtml(rawText.substring(currentIndex, start));
            
            // Append highlighted element
            const typeLabel = type === "clickbait" ? "Clickbait" : "Loaded Language";
            resultHTML += `<span class="highlight-${type}" title="${typeLabel}: '${escapeHtml(wordText)}'">${escapeHtml(wordText)}</span>`;
            
            currentIndex = end;
        });

        // Append remaining text
        resultHTML += escapeHtml(rawText.substring(currentIndex));
        highlightedTextViewer.innerHTML = `<p>${resultHTML}</p>`;
    }

    // Render Similar Fact Checked Claims
    function renderFactMatches(matches) {
        factMatchesList.innerHTML = "";
        if (!matches || matches.length === 0) {
            factMatchesList.innerHTML = `<div class="text-muted" style="font-size: 0.85rem; padding: 0.5rem 0;">No matching claims exceeding similarity thresholds found in database.</div>`;
            return;
        }

        matches.forEach(match => {
            const card = document.createElement("div");
            card.className = "fact-match-item";
            
            const verdictClass = match.verdict.toUpperCase() === "TRUE" ? "verdict-true" : "verdict-false";
            const simPercentage = Math.round(match.similarity * 100);
            
            card.innerHTML = `
                <div class="fact-match-text">
                    <div class="fact-match-claim">${escapeHtml(match.claim)}</div>
                    <div class="fact-match-details">Source: ${escapeHtml(match.source)}</div>
                </div>
                <div class="fact-match-meta">
                    <div class="fact-match-verdict ${verdictClass}">${escapeHtml(match.verdict)}</div>
                    <div class="fact-match-sim">${simPercentage}% Match</div>
                </div>
            `;
            
            factMatchesList.appendChild(card);
        });
    }

    // Render Live World News Results
    function renderLiveNews(articles) {
        liveNewsList.innerHTML = "";
        if (!articles || articles.length === 0) {
            liveNewsList.innerHTML = `<div class="text-muted" style="font-size: 0.85rem; padding: 0.5rem 0;">No live news articles found matching this query.</div>`;
            return;
        }

        articles.forEach(article => {
            const item = document.createElement("div");
            item.className = "live-news-item";

            const dateStr = article.published_at
                ? new Date(article.published_at).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })
                : "Recently published";

            item.innerHTML = `
                <div style="flex: 1">
                    <a class="live-news-title" href="${escapeHtml(article.url)}" target="_blank" rel="noopener noreferrer">
                        ${escapeHtml(article.title)}
                    </a>
                    <div class="live-news-meta">
                        📅 ${dateStr} &nbsp;|&nbsp;
                        🔍 Matched via ${escapeHtml(article.search_engine || "Web")}
                    </div>
                </div>
                <span class="live-news-source-chip">${escapeHtml(article.source)}</span>
            `;

            liveNewsList.appendChild(item);
        });
    }

    // Typing Delay console visualizer
    async function displayLogsProgressively(logs) {
        for (const logLine of logs) {
            // Find keyword to color logs
            let colorClass = "";
            if (logLine.includes("REAL")) colorClass = "text-success";
            if (logLine.includes("FAKE")) colorClass = "text-danger";
            if (logLine.includes("Warning") || logLine.includes("Low Credibility")) colorClass = "text-danger";
            if (logLine.includes("Verification Complete")) colorClass = "text-success";
            
            writeTerminalLine("Pipeline", logLine, colorClass);
            
            // 150ms delay per line for dynamic premium presentation feel
            await new Promise(resolve => setTimeout(resolve, 150));
        }
    }

    // Initial Load
    loadPreseededClaims();
});
