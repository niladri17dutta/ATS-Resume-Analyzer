"""
app.py
------
Flask REST API for the Resume Analyzer / ATS Checker.

Endpoints:
  POST /analyze   — Upload a resume PDF + job description, get ATS score back.
  GET  /health    — Simple liveness probe.
"""

import os
import sys
import tempfile
import importlib.util

from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.utils import secure_filename
from analyzer import compare_resume_to_job
from ai_feedback import get_resume_feedback

# Load parser.py explicitly by path to avoid shadowing Python's stdlib 'parser' module
_parser_path = os.path.join(os.path.dirname(__file__), "parser.py")
_spec = importlib.util.spec_from_file_location("resume_parser", _parser_path)
_resume_parser = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_resume_parser)
extract_text_from_pdf = _resume_parser.extract_text_from_pdf

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from the frontend

ALLOWED_EXTENSIONS = {"pdf"}
MAX_CONTENT_LENGTH_MB = 5
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH_MB * 1024 * 1024  # 5 MB


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/health", methods=["GET"])
def health():
    """Liveness probe — always returns 200 when the server is up."""
    return jsonify({"status": "ok"}), 200


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Analyze a resume PDF against a job description.

    Expects multipart/form-data with:
      - resume       : PDF file (required)
      - job_description : plain text (required)

    Returns JSON:
      {
        "score": 72.41,
        "matched": ["python", "flask", ...],
        "missing": ["kubernetes", "terraform", ...],
        "resume_keywords": [...],
        "jd_keywords": [...]
      }
    """
    # ── Validate inputs ────────────────────────────────────────────────────
    if "resume" not in request.files:
        return jsonify({"error": "No resume file provided."}), 400

    resume_file = request.files["resume"]

    if resume_file.filename == "":
        return jsonify({"error": "Resume filename is empty."}), 400

    if not _allowed_file(resume_file.filename):
        return jsonify({"error": "Only PDF files are accepted."}), 415

    job_description: str = request.form.get("job_description", "").strip()
    if not job_description:
        return jsonify({"error": "job_description field is required and must not be empty."}), 400

    # ── Save PDF to a temp file, extract text, then clean up ───────────────
    filename = secure_filename(resume_file.filename)
    tmp_dir = tempfile.mkdtemp()
    tmp_path = os.path.join(tmp_dir, filename)

    try:
        resume_file.save(tmp_path)
        resume_text: str = extract_text_from_pdf(tmp_path)
    except Exception as exc:
        return jsonify({"error": f"Failed to read PDF: {exc}"}), 422
    finally:
        # Always remove the temp file, even on error
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        os.rmdir(tmp_dir)

    if not resume_text.strip():
        return jsonify({"error": "Could not extract any text from the uploaded PDF."}), 422

    # ── Run comparison ─────────────────────────────────────────────────────
    result = compare_resume_to_job(resume_text, job_description)

    # ── Run AI Feedback ────────────────────────────────────────────────────
    ai_suggestions = get_resume_feedback(resume_text, job_description)
    
    # TypedDict doesn't support dynamic assignment natively in older python without cast, 
    # but we are returning a normal Flask jsonify dict which handles it fine. We'll dump to dict first.
    final_response = dict(result)
    final_response["ai_feedback"] = ai_suggestions

    return jsonify(final_response), 200


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
