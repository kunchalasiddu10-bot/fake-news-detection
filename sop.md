# VeritasAI - Technical Standard Operating Procedures (SOPs)

This document establishes the official file structure, code layout, API contracts, coding standards, and testing procedures for VeritasAI.

---

## 1. Project Directory Structure

All paths must remain absolute and consistent. The project layout is organized as follows:

```
C:\Users\SUDHESHNA DEVI\.gemini\antigravity\scratch\fake-news-detector/
├── agents.md (Agent tracking sheet)
├── sop.md (This SOP document)
├── run.py (Entry point script to start the web server)
├── backend/
│   ├── __init__.py
│   ├── classifier.py (Naive Bayes AI Classifier & TF-IDF Vectorizer)
│   ├── heuristics.py (Linguistic metrics, clickbait scoring)
│   ├── credibility.py (Domain database & Claim similarity index)
│   ├── server.py (API Handler and static file router)
│   ├── dataset.json (Training corpus for classification)
│   └── tests/
│       ├── __init__.py
│       ├── test_classifier.py
│       ├── test_heuristics.py
│       ├── test_credibility.py
│       └── test_server.py
└── frontend/
    ├── index.html (Main SPA markup)
    ├── style.css (Vanilla styling - Premium, glassmorphic dark mode)
    └── app.js (AJAX logic, UI updates, simulated agent logs)
```

---

## 2. Coding Standards

### Python Backend
1. **No External ML Dependencies**: Do not use `scikit-learn`, `nltk`, `pandas`, etc. Write all vectorization (TF-IDF), classification (Naive Bayes), similarity (Cosine), and sentence parsing logic using Python's standard library.
2. **Error Isolation**: Wrap all file reads, JSON loading, server execution, and endpoint logic in robust `try/except` blocks with descriptive error propagation.
3. **Structured Logs**: Implement explicit, timestamped logging to stdout (e.g., `[INFO]`, `[WARNING]`, `[ERROR]`) for all core functions.
4. **Modularity**: Separate concerns strictly. The server must delegate computation to components inside `classifier.py`, `heuristics.py`, and `credibility.py`.

### Frontend Assets
1. **Vanilla Core**: Implement using modern HTML5, CSS3, and ES6+ modules (`app.js`).
2. **Premium Design Language**:
   - Palette: Glowing neons against a deep slate background (e.g., dark `#0a0f1d`, card `#151e33`, neon accents `#00f2fe` / `#4facfe`).
   - UI: Use standard Google fonts (e.g., Outfit), custom backdrop-filter blur for glassmorphic cards, smooth scales on hover, and active state animations.
   - Interactive Log Console: Embed an active console widget displaying mock and real API logs as analysis proceeds.
3. **Response Handling**: Gracefully handle server loading, connection losses, and empty inputs with custom styled modal errors and status messages.

---

## 3. Test-Driven Development (TDD) Protocols

All feature components must follow the Test-Driven Development flow:
1. **Write**: The Test Engineer writes the target unit test suite in `backend/tests/test_*.py` using Python's `unittest` module.
2. **Code**: The Feature Engineer develops the feature inside `backend/*.py` to satisfy the tests.
3. **Test**: Execute using `python -m unittest discover -s backend/tests -p "test_*.py"`.
4. **Correct**: Read error stack traces, update feature implementation, and iterate until 100% test coverage and success are achieved.

---

## 4. API Endpoints

### `POST /api/analyze`
Accepts a JSON payload detailing the text content or a URL.
- **Request Format**:
  ```json
  {
    "text": "String content of the article or claim",
    "url": "Optional source URL"
  }
  ```
- **Response Format (200 OK)**:
  ```json
  {
    "success": true,
    "credibility_score": 78,
    "bias": "Left-Center",
    "classification": "REAL",
    "linguistics": {
      "clickbait_score": 15,
      "loaded_language_score": 10,
      "readability_score": 82,
      "highlighted_segments": [
        {"text": "sensational phrase", "type": "clickbait", "start": 12, "end": 30}
      ]
    },
    "source_reputation": {
      "domain": "nytimes.com",
      "rating": "HIGH_CREDIBILITY",
      "bias_direction": "LEFT_CENTER"
    },
    "fact_check_matches": [
      {
        "claim": "Claim details...",
        "verdict": "FALSE",
        "source": "FactCheck.org",
        "similarity": 0.85
      }
    ],
    "logs": [
      "Linguistic analyzer active...",
      "AI Classification score computed: 0.78"
    ]
  }
  ```
- **Response Format (500 Error)**:
  ```json
  {
    "success": false,
    "error": "Error message details"
  }
  ```

### `GET /api/factchecks`
Returns a list of pre-configured or dynamically aggregated claims in the local database.
- **Response Format (200 OK)**:
  ```json
  [
    {
      "claim": "5G towers cause COVID-19",
      "verdict": "FALSE",
      "details": "Scientific consensus shows no links between radio frequencies and viruses.",
      "source": "World Health Organization"
    }
  ]
  ```
