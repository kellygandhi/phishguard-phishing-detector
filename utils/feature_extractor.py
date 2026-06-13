import re
from typing import Dict, Any

PHISHING_KEYWORDS = [
    "urgent", "immediately", "verify", "suspended", "account", "password",
    "click here", "act now", "limited time", "expire", "winner", "prize",
    "congratulations", "free", "claim", "confirm", "update", "unusual",
    "suspicious", "locked", "blocked", "compromised", "validate", "secure",
    "login", "bank", "paypal", "amazon", "apple", "microsoft", "irs",
    "refund", "reward", "selected", "lucky", "million", "inheritance",
    "transfer", "bitcoin", "crypto", "investment"
]

URGENCY_PHRASES = [
    "act now", "limited time", "expires soon", "24 hours", "immediately",
    "urgent", "asap", "do not delay", "right now", "today only", "hurry"
]

THREAT_PHRASES = [
    "will be deleted", "account suspended", "permanently closed",
    "legal action", "police report", "arrested", "banned", "terminated"
]


def extract_features(text: str) -> Dict[str, Any]:
    """
    Extract interpretable features from raw email text.

    Returns a dictionary of signal categories and their findings.
    """
    text_lower = text.lower()
    features = {}

    # URL analysis
    urls = re.findall(r"http\S+|www\.\S+", text_lower)
    suspicious_tlds = [u for u in urls if re.search(r"\.(xyz|tk|ml|ga|cf|gq|top|cc|pw)", u)]
    ip_urls = [u for u in urls if re.search(r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", u)]
    features["url_count"] = len(urls)
    features["suspicious_urls"] = suspicious_tlds
    features["ip_based_urls"] = ip_urls
    features["has_url_shortener"] = bool(re.search(r"bit\.ly|tinyurl|goo\.gl|t\.co|ow\.ly", text_lower))

    # Keyword signals
    found_keywords = [kw for kw in PHISHING_KEYWORDS if kw in text_lower]
    features["phishing_keywords"] = found_keywords
    features["keyword_count"] = len(found_keywords)

    # Urgency and threats
    found_urgency = [p for p in URGENCY_PHRASES if p in text_lower]
    found_threats = [p for p in THREAT_PHRASES if p in text_lower]
    features["urgency_phrases"] = found_urgency
    features["threat_phrases"] = found_threats

    # Stylistic signals
    exclamation_count = text.count("!")
    all_caps_words = re.findall(r"\b[A-Z]{3,}\b", text)
    features["exclamation_marks"] = exclamation_count
    features["all_caps_words"] = all_caps_words
    features["has_excessive_punctuation"] = exclamation_count > 2

    # Money/prize signals
    money_patterns = re.findall(r"\$[\d,]+|\d+\s*(dollars|usd|gbp|euros?)", text_lower)
    features["money_mentions"] = money_patterns

    # Email metadata signals
    features["has_email_spoofing_pattern"] = bool(
        re.search(r"(support|security|noreply|admin)@(?!legitimate)", text_lower)
    )

    # Overall risk signal count
    risk_score = (
        len(found_keywords) * 1
        + len(found_urgency) * 2
        + len(found_threats) * 3
        + len(suspicious_tlds) * 3
        + len(ip_urls) * 3
        + (2 if features["has_url_shortener"] else 0)
        + (1 if features["has_excessive_punctuation"] else 0)
        + len(money_patterns) * 1
        + len(all_caps_words) * 0.5
    )
    features["risk_score"] = round(risk_score, 1)

    return features
