# PhishGuard — AI-Powered Email Threat Detection

A machine learning system that detects phishing emails using Natural Language Processing.
Built with Python, scikit-learn (TF-IDF + Logistic Regression), and Flask.

---

## Features

- **TF-IDF vectorization** with bigram support for rich text features
- **Keyword & heuristic analysis** — URL patterns, urgency phrases, threat language
- **Multiple ML backends** — Logistic Regression, Naive Bayes, LinearSVC
- **REST API** via Flask for real-time classification
- **Web interface** with live demo, signal breakdown, and feature stats
- **Portable** — falls back to rule-based classifier if scikit-learn is unavailable

---

## Project Structure

```
phishguard/
├── app.py                  # Flask web application & REST API
├── train.py                # Training script with CLI
├── requirements.txt
│
├── models/
│   ├── __init__.py
│   └── classifier.py       # TF-IDF + ML pipeline (sklearn)
│
├── utils/
│   ├── __init__.py
│   ├── preprocessor.py     # Text cleaning & tokenization
│   └── feature_extractor.py # Keyword, URL, and heuristic signals
│
├── templates/
│   └── index.html          # Web frontend
│
└── static/
    ├── css/style.css
    └── js/app.js
```

---

## Setup

```bash
# 1. Clone or unzip the project
cd phishguard

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Train the model (uses built-in sample data)
python train.py

# 5. Run the Flask app
python app.py
```

Open your browser at **http://localhost:5000**

---

## Training with Your Own Dataset

Provide a CSV file with `text` and `label` columns (0 = safe, 1 = phishing):

```csv
text,label
"URGENT: Verify your account now at http://phish.xyz",1
"Hi, please review the attached budget report.",0
```

```bash
python train.py --data path/to/dataset.csv --model logistic_regression
```

Available models: `logistic_regression` (default), `naive_bayes`, `svm`

---

## API Reference

### `POST /predict`

Classify an email as phishing or safe.

**Request:**
```json
{ "email": "URGENT: Your account has been suspended..." }
```

**Response:**
```json
{
  "verdict": "Phishing Detected",
  "label": "phishing",
  "confidence": 94.2,
  "features": {
    "phishing_keywords": ["urgent", "suspended", "verify"],
    "url_count": 1,
    "suspicious_urls": ["http://secure-login-verify.net"],
    "risk_score": 12.0,
    ...
  }
}
```

### `GET /health`

Returns model status and version.

---

## Detection Pipeline

```
Raw Email
   ↓
Preprocessor    → lowercase, remove HTML/URLs/punctuation, strip stopwords
   ↓
TF-IDF          → unigram + bigram feature matrix (10,000 features)
   ↓
ML Classifier   → Logistic Regression / Naive Bayes / LinearSVC
   ↓
Feature Extractor → keyword hits, URL analysis, urgency/threat signals
   ↓
Verdict + Confidence Score
```

---

## Tech Stack

| Layer       | Technology                        |
|-------------|-----------------------------------|
| Language    | Python 3.9+                       |
| NLP         | scikit-learn TF-IDF, regex        |
| ML Model    | Logistic Regression / NB / SVM    |
| Web API     | Flask                             |
| Frontend    | HTML, CSS, Vanilla JS             |

---

## License

MIT License. Built for educational and portfolio purposes.
