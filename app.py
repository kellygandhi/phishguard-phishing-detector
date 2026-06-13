from flask import Flask, render_template, request, jsonify
import os
from utils.preprocessor import preprocess_text
from utils.feature_extractor import extract_features
from models.classifier import PhishingClassifier

app = Flask(__name__)

classifier = PhishingClassifier()
MODEL_PATH = "models/phishguard_model.pkl"

if os.path.exists(MODEL_PATH):
    classifier.load(MODEL_PATH)
else:
    print("[INFO] No saved model found. Train the model first using train.py")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    if not data or "email" not in data:
        return jsonify({"error": "Missing 'email' field in request body"}), 400

    email_text = data["email"].strip()
    if not email_text:
        return jsonify({"error": "Email text cannot be empty"}), 400

    cleaned = preprocess_text(email_text)
    features = extract_features(email_text)

    result = classifier.predict(cleaned)

    return jsonify({
        "verdict": result["verdict"],
        "confidence": result["confidence"],
        "label": result["label"],
        "features": features,
        "processed_text": cleaned[:200] + "..." if len(cleaned) > 200 else cleaned
    })


@app.route("/train", methods=["POST"])
def train():
    from train import run_training
    metrics = run_training()
    return jsonify({"message": "Model trained successfully", "metrics": metrics})


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "model_loaded": classifier.is_trained,
        "version": "1.0.0"
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
