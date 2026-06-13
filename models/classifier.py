import pickle
import os
from typing import Dict, Any

try:
    from sklearn.pipeline import Pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.svm import LinearSVC
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


class PhishingClassifier:
    """
    Phishing email classifier using TF-IDF + ML pipeline.

    Supports Logistic Regression, Naive Bayes, and LinearSVC backends.
    Falls back to a rule-based classifier if scikit-learn is unavailable.
    """

    PHISH_KEYWORDS = [
        "urgent", "verify", "suspended", "click", "winner", "prize",
        "congratulations", "free", "claim", "confirm", "update", "password",
        "account", "expire", "immediately", "act now", "limited time",
        "bank", "paypal", "login", "locked", "transfer", "bitcoin"
    ]

    def __init__(self, model_type: str = "logistic_regression"):
        self.model_type = model_type
        self.pipeline = None
        self.is_trained = False
        self.labels = {0: "safe", 1: "phishing"}

        if SKLEARN_AVAILABLE:
            self._build_pipeline()

    def _build_pipeline(self):
        """Construct TF-IDF + classifier sklearn pipeline."""
        tfidf = TfidfVectorizer(
            max_features=10000,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95,
            sublinear_tf=True
        )

        if self.model_type == "naive_bayes":
            clf = MultinomialNB(alpha=0.1)
        elif self.model_type == "svm":
            clf = LinearSVC(C=1.0, max_iter=1000)
        else:
            clf = LogisticRegression(C=1.0, max_iter=1000, solver="lbfgs")

        self.pipeline = Pipeline([
            ("tfidf", tfidf),
            ("classifier", clf)
        ])

    def train(self, texts: list, labels: list):
        """
        Train the classifier.

        Args:
            texts: List of preprocessed email strings
            labels: List of integer labels (0=safe, 1=phishing)
        """
        if not SKLEARN_AVAILABLE:
            raise RuntimeError("scikit-learn is required for training. Run: pip install scikit-learn")

        self.pipeline.fit(texts, labels)
        self.is_trained = True
        print(f"[INFO] Model trained on {len(texts)} samples.")

    def predict(self, text: str) -> Dict[str, Any]:
        """
        Predict whether an email is phishing or safe.

        Args:
            text: Preprocessed email text

        Returns:
            dict with verdict, label, and confidence score
        """
        if SKLEARN_AVAILABLE and self.is_trained:
            return self._sklearn_predict(text)
        else:
            return self._rule_based_predict(text)

    def _sklearn_predict(self, text: str) -> Dict[str, Any]:
        label_idx = self.pipeline.predict([text])[0]
        label = self.labels[label_idx]

        clf = self.pipeline.named_steps["classifier"]
        if hasattr(clf, "predict_proba"):
            proba = self.pipeline.predict_proba([text])[0]
            confidence = round(float(max(proba)) * 100, 1)
        elif hasattr(clf, "decision_function"):
            score = self.pipeline.decision_function([text])[0]
            import math
            confidence = round(min(99, 50 + abs(score) * 15), 1)
        else:
            confidence = 85.0

        verdict = "Phishing Detected" if label == "phishing" else "Likely Safe"
        return {"verdict": verdict, "label": label, "confidence": confidence}

    def _rule_based_predict(self, text: str) -> Dict[str, Any]:
        """Fallback rule-based classifier when sklearn is not available."""
        text_lower = text.lower()
        hits = sum(1 for kw in self.PHISH_KEYWORDS if kw in text_lower)

        if hits >= 4:
            return {"verdict": "Phishing Detected", "label": "phishing", "confidence": min(95, 60 + hits * 5)}
        elif hits >= 2:
            return {"verdict": "Suspicious", "label": "suspicious", "confidence": 40 + hits * 8}
        else:
            return {"verdict": "Likely Safe", "label": "safe", "confidence": max(70, 95 - hits * 10)}

    def save(self, path: str):
        """Save trained model to disk."""
        if not self.is_trained:
            raise RuntimeError("Model has not been trained yet.")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({"pipeline": self.pipeline, "model_type": self.model_type}, f)
        print(f"[INFO] Model saved to {path}")

    def load(self, path: str):
        """Load a trained model from disk."""
        with open(path, "rb") as f:
            data = pickle.load(f)
        self.pipeline = data["pipeline"]
        self.model_type = data["model_type"]
        self.is_trained = True
        print(f"[INFO] Model loaded from {path}")
