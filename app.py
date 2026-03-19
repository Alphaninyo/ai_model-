"""
app.py — Flask web application
At-Risk Student Identification System
"""

import sys
import os

# ── Check Python version ──────────────────────────────────
print("\n" + "="*55)
print("  AT-RISK STUDENT IDENTIFICATION SYSTEM")
print("="*55)
print(f"  Python: {sys.version.split()[0]}")
print(f"  Folder: {os.path.abspath('.')}")
print("="*55)

# ── Check required packages are installed ─────────────────
missing = []
for pkg in ["flask", "sklearn", "pandas", "numpy", "imblearn"]:
    try:
        __import__(pkg)
    except ImportError:
        missing.append(pkg)

if missing:
    print("\n❌ MISSING PACKAGES DETECTED:")
    print("   Run this command in your terminal first:\n")
    print("   pip install -r requirements.txt\n")
    print("   Then run:  python app.py  again.\n")
    sys.exit(1)

from flask import Flask, render_template, request, jsonify

app = Flask(__name__, template_folder='views')

# ── Train model on startup ────────────────────────────────
try:
    from model import train_and_save, predict_student, model_ready
    if not model_ready():
        print("\n🔧  Training model for the first time — please wait...")
        train_and_save()
    print("✅  Model is ready!")
except Exception as e:
    print(f"\n❌  Model error: {e}")
    print("    Make sure model.py is in the SAME folder as app.py\n")
    sys.exit(1)

# ─────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/train", methods=["POST"])
def train():
    try:
        # Get dataset from request JSON (default: synthetic)
        req_data = request.get_json() or {}
        dataset = req_data.get("dataset", "synthetic")
        
        metrics = train_and_save(dataset=dataset)
        return jsonify({"success": True, "metrics": metrics})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data received"}), 400

        attendance = float(data.get("attendance", 0))
        ca         = float(data.get("ca", 0))
        midsem     = float(data.get("midsem", 0))

        if not (0 <= attendance <= 100 and
                0 <= ca         <= 100 and
                0 <= midsem     <= 100):
            return jsonify({"error": "All values must be between 0 and 100"}), 400

        pred, proba = predict_student(attendance, ca, midsem)
        return jsonify({
            "at_risk":     pred,
            "probability": proba,
            "label":       "AT-RISK" if pred == 1 else "NOT AT-RISK",
            "attendance":  attendance,
            "ca":          ca,
            "midsem":      midsem,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n  🌐  Open your browser and go to:")
    print("      ➜  http://localhost:5000\n")
    print("  🛑  To stop the app press CTRL + C in this terminal\n")
    app.run(debug=False, port=5000, host="0.0.0.0")
