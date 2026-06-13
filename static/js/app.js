const SAMPLES = {
  phish1: "URGENT: Your bank account has been suspended due to suspicious activity. Verify your identity IMMEDIATELY at http://secure-login-verify.net or your account will be permanently closed within 24 hours.",
  phish2: "CONGRATULATIONS!! You've been selected as our lucky winner! You've won a $5,000 cash prize! Act NOW — this exclusive offer expires in 24 hours. Click here to claim: bit.ly/w1nn3r-pr1ze",
  safe1:  "Hi team,\n\nPlease find attached the Q3 budget report for your review. Kindly send your feedback before Friday's 3pm meeting.\n\nBest regards,\nSarah",
  safe2:  "Your order #38291 has been shipped via FedEx. Estimated delivery: Thursday, June 16. You can track your package using the tracking number in your account dashboard.",
};

function loadSample(key) {
  document.getElementById("emailInput").value = SAMPLES[key] || "";
  hideResult();
}

function hideResult() {
  document.getElementById("resultSection").style.display = "none";
}

async function analyzeEmail() {
  const text = document.getElementById("emailInput").value.trim();
  if (!text) {
    alert("Please paste an email to analyze.");
    return;
  }

  const btn = document.getElementById("analyzeBtn");
  const btnContent = document.getElementById("btnContent");
  btn.disabled = true;
  btnContent.innerHTML = '<span class="spinner"></span> Analyzing...';

  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: text }),
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.error || "Server error");
    }

    const data = await response.json();
    renderResult(data);
  } catch (error) {
    alert("Error: " + error.message);
  } finally {
    btn.disabled = false;
    btnContent.textContent = "🔍 Analyze Email";
  }
}

function renderResult(data) {
  const { verdict, label, confidence, features } = data;

  const section = document.getElementById("resultSection");
  section.style.display = "block";
  section.scrollIntoView({ behavior: "smooth", block: "start" });

  // Result card
  const card = document.getElementById("resultCard");
  card.className = "result-card " + label;

  const icons = { phishing: "🚨", safe: "✅", suspicious: "⚠️" };
  document.getElementById("resultIcon").textContent = icons[label] || "🔍";

  const verdictEl = document.getElementById("resultVerdict");
  verdictEl.textContent = verdict;
  verdictEl.className = "result-verdict " + label;

  const confEl = document.getElementById("resultConf");
  confEl.textContent = `Confidence: ${confidence}%`;
  confEl.className = "result-conf " + label;

  const fill = document.getElementById("confidenceFill");
  fill.className = "confidence-fill " + label;
  fill.style.width = "0%";
  setTimeout(() => { fill.style.width = confidence + "%"; }, 50);

  // Signals
  renderSignals(features);

  // Feature stats
  renderFeatures(features);
}

function renderSignals(features) {
  const grid = document.getElementById("signalsGrid");
  const chips = [];

  if (features.phishing_keywords?.length) {
    features.phishing_keywords.slice(0, 6).forEach(kw => {
      chips.push(`<span class="signal-chip chip-red">⚑ ${kw}</span>`);
    });
  }
  if (features.urgency_phrases?.length) {
    features.urgency_phrases.forEach(p => {
      chips.push(`<span class="signal-chip chip-red">⏱ ${p}</span>`);
    });
  }
  if (features.threat_phrases?.length) {
    features.threat_phrases.forEach(p => {
      chips.push(`<span class="signal-chip chip-red">⚠ ${p}</span>`);
    });
  }
  if (features.suspicious_urls?.length) {
    chips.push(`<span class="signal-chip chip-red">🔗 suspicious URL detected</span>`);
  }
  if (features.has_url_shortener) {
    chips.push(`<span class="signal-chip chip-red">🔗 URL shortener used</span>`);
  }
  if (features.has_excessive_punctuation) {
    chips.push(`<span class="signal-chip chip-red">! excessive punctuation</span>`);
  }
  if (features.all_caps_words?.length) {
    chips.push(`<span class="signal-chip chip-red">⚡ all-caps words</span>`);
  }
  if (features.money_mentions?.length) {
    chips.push(`<span class="signal-chip chip-red">$ money/prize mention</span>`);
  }

  // Clean signals
  if (!features.phishing_keywords?.length) {
    chips.push(`<span class="signal-chip chip-green">✓ no phishing keywords</span>`);
  }
  if (!features.suspicious_urls?.length && !features.has_url_shortener) {
    chips.push(`<span class="signal-chip chip-green">✓ no suspicious links</span>`);
  }
  if (!features.has_excessive_punctuation) {
    chips.push(`<span class="signal-chip chip-green">✓ normal punctuation</span>`);
  }

  grid.innerHTML = chips.length
    ? chips.join("")
    : `<span class="signal-chip chip-gray">No strong signals detected</span>`;
}

function renderFeatures(features) {
  const grid = document.getElementById("featuresGrid");
  const items = [
    { label: "risk_score", value: features.risk_score ?? 0 },
    { label: "keyword_hits", value: features.keyword_count ?? 0 },
    { label: "url_count", value: features.url_count ?? 0 },
    { label: "exclamation_marks", value: features.exclamation_marks ?? 0 },
  ];

  grid.innerHTML = items.map(item => `
    <div class="feature-item">
      <div class="feature-label">${item.label}</div>
      <div class="feature-value">${item.value}</div>
    </div>
  `).join("");
}

// Allow Ctrl+Enter to submit
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("emailInput").addEventListener("keydown", (e) => {
    if (e.ctrlKey && e.key === "Enter") analyzeEmail();
  });
});
