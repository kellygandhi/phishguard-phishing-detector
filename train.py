"""
train.py — Train and evaluate the PhishGuard phishing classifier.

Usage:
    python train.py                         # train with built-in sample data
    python train.py --data path/to/data.csv # train with your own CSV dataset
    python train.py --model svm             # choose model type: logistic_regression | naive_bayes | svm

CSV format expected:
    text,label
    "Email body here...",1
    "Legitimate email...",0
"""

import argparse
import os
import csv
import random
from utils.preprocessor import preprocess_text
from models.classifier import PhishingClassifier

try:
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

MODEL_PATH = "models/phishguard_model.pkl"

SAMPLE_PHISHING = [
    "URGENT: Your account has been suspended. Verify your identity immediately at http://secure-login-verify.net",
    "Congratulations! You've been selected as our lucky winner. Claim your $5,000 prize now. Act immediately!",
    "Your PayPal account has been limited. Click here to restore access before it expires in 24 hours.",
    "IMPORTANT NOTICE: Unusual login detected. Confirm your password now or your account will be permanently closed.",
    "You have won a free iPhone! Limited time offer. Click here to claim your prize before it expires.",
    "Your bank account shows suspicious activity. Verify your details immediately to avoid account termination.",
    "Dear customer, your Amazon order cannot be shipped. Update your payment information now at amazon-secure.xyz",
    "IRS Notice: You have a pending tax refund. Confirm your social security number to receive $1,247 refund.",
    "Alert! Your Netflix subscription will be cancelled. Update billing info here: netflix-update-billing.tk",
    "URGENT ACTION REQUIRED: Your Microsoft account is compromised. Reset password immediately.",
    "You have inherited $2,500,000 from a deceased relative. Contact us now to claim your inheritance.",
    "Final warning: Your email will be deactivated. Click the link to verify or lose access permanently.",
    "Exclusive offer for you! Transfer $500 to Bitcoin wallet and receive $5000 back in 24 hours. Act NOW!",
    "Your Apple ID has been locked due to too many failed attempts. Verify at apple-id-secure.ml immediately.",
    "CONGRATULATIONS! Lucky draw winner! You've won a brand new car. Claim now before offer expires.",
]

SAMPLE_SAFE = [
    "Hi team, please find attached the quarterly report for your review. Let me know if you have any questions.",
    "Your order #38291 has been shipped. Expected delivery is Thursday. Track your package in your account.",
    "Meeting reminder: Project sync tomorrow at 2pm in Conference Room B. Agenda attached.",
    "Thanks for subscribing to our newsletter! Here are this week's top articles on technology and design.",
    "Your invoice #INV-2024-0091 is ready. Total amount due: $120.00. Payment due by June 30.",
    "Hi Sarah, just following up on our conversation from Monday. Are you available for a call this week?",
    "Your password was successfully changed. If you did not make this change, contact support immediately.",
    "Welcome to the platform! Your account is now active. Get started by completing your profile setup.",
    "Reminder: Your annual subscription renews on July 15. No action needed unless you wish to cancel.",
    "Team update: The deployment is scheduled for Saturday 10pm. All services will be briefly offline.",
    "Please review the attached contract and send your feedback by end of week. Thank you.",
    "Your appointment with Dr. Smith is confirmed for June 20 at 10:30am. Reply to reschedule.",
    "Here are the minutes from today's board meeting. Action items and owners are listed at the bottom.",
    "Your GitHub pull request has been approved and merged into main. Great work on the refactor!",
    "Good news — your loan application has been pre-approved. A representative will contact you within 3 days.",
]


def load_csv_data(path: str):
    texts, labels = [], []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            texts.append(row["text"])
            labels.append(int(row["label"]))
    return texts, labels


def load_sample_data():
    texts = SAMPLE_PHISHING + SAMPLE_SAFE
    labels = [1] * len(SAMPLE_PHISHING) + [0] * len(SAMPLE_SAFE)
    combined = list(zip(texts, labels))
    random.shuffle(combined)
    texts, labels = zip(*combined)
    return list(texts), list(labels)


def run_training(data_path: str = None, model_type: str = "logistic_regression"):
    if data_path and os.path.exists(data_path):
        print(f"[INFO] Loading data from {data_path}")
        texts, labels = load_csv_data(data_path)
    else:
        print("[INFO] Using built-in sample dataset (30 emails)")
        texts, labels = load_sample_data()

    preprocessed = [preprocess_text(t) for t in texts]

    if SKLEARN_AVAILABLE and len(texts) >= 10:
        X_train, X_test, y_train, y_test = train_test_split(
            preprocessed, labels, test_size=0.2, random_state=42, stratify=labels
        )
    else:
        X_train, y_train = preprocessed, labels
        X_test, y_test = preprocessed[:5], labels[:5]

    print(f"[INFO] Training on {len(X_train)} samples, evaluating on {len(X_test)} samples")

    classifier = PhishingClassifier(model_type=model_type)
    classifier.train(X_train, y_train)

    metrics = {}
    if SKLEARN_AVAILABLE:
        y_pred = classifier.pipeline.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        report = classification_report(y_test, y_pred, target_names=["safe", "phishing"], output_dict=True)
        cm = confusion_matrix(y_test, y_pred)

        metrics = {
            "accuracy": round(acc * 100, 2),
            "precision_phishing": round(report["phishing"]["precision"] * 100, 2),
            "recall_phishing": round(report["phishing"]["recall"] * 100, 2),
            "f1_phishing": round(report["phishing"]["f1-score"] * 100, 2),
            "confusion_matrix": cm.tolist()
        }

        print(f"\n{'='*40}")
        print("  EVALUATION RESULTS")
        print(f"{'='*40}")
        print(f"  Accuracy:  {metrics['accuracy']}%")
        print(f"  Precision: {metrics['precision_phishing']}%")
        print(f"  Recall:    {metrics['recall_phishing']}%")
        print(f"  F1 Score:  {metrics['f1_phishing']}%")
        print(f"{'='*40}\n")

    classifier.save(MODEL_PATH)
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train PhishGuard classifier")
    parser.add_argument("--data", type=str, help="Path to CSV dataset (text, label columns)")
    parser.add_argument("--model", type=str, default="logistic_regression",
                        choices=["logistic_regression", "naive_bayes", "svm"],
                        help="Model type to train")
    args = parser.parse_args()
    run_training(data_path=args.data, model_type=args.model)
