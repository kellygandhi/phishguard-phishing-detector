import re
import string

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "shall", "should", "may", "might", "must", "can", "could", "i", "you",
    "he", "she", "it", "we", "they", "me", "him", "her", "us", "them",
    "my", "your", "his", "its", "our", "their", "this", "that", "these",
    "those", "am", "not", "no"
}


def preprocess_text(text: str) -> str:
    """
    Clean and normalize email text for NLP processing.

    Steps:
        1. Lowercase
        2. Remove URLs
        3. Remove email addresses
        4. Remove HTML tags
        5. Remove punctuation and special characters
        6. Remove extra whitespace
        7. Remove stopwords
    """
    if not text:
        return ""

    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " urltoken ", text)
    text = re.sub(r"\S+@\S+", " emailtoken ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOPWORDS and len(t) > 1]
    text = " ".join(tokens)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def tokenize(text: str) -> list:
    """Split preprocessed text into tokens."""
    return text.split()


def get_ngrams(tokens: list, n: int = 2) -> list:
    """Generate n-grams from a list of tokens."""
    return [" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]
