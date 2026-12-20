"""
app.py
------
Flask application for the CodeAlpha Language Translation Tool.

Routes:
    GET  /                -> chat-style translator page
    GET  /api/languages   -> list of supported languages
    POST /api/translate   -> translate text (JSON in, JSON out)
"""

import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from translator import LANGUAGES, TranslationError, translate_text

load_dotenv()  # reads optional settings from a local .env file

MAX_CHARS = int(os.getenv("MAX_CHARS", "5000"))

app = Flask(__name__)


@app.route("/")
def index():
    """Serve the main page."""
    return render_template("index.html", max_chars=MAX_CHARS)


@app.route("/api/languages")
def languages():
    """Return supported languages as a list of {name, code}."""
    items = [{"name": n, "code": c} for n, c in LANGUAGES.items()]
    return jsonify({"languages": items})


@app.route("/api/translate", methods=["POST"])
def translate():
    """
    Expected JSON body:
        {"text": "Hello", "source": "auto", "target": "ta"}
    Returns:
        {"translation": "..."}  or  {"error": "..."} with an HTTP error code.
    """
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request. Send JSON."}), 400

    text = str(data.get("text", "")).strip()
    source = str(data.get("source", "auto"))
    target = str(data.get("target", ""))

    if not text:
        return jsonify({"error": "Please enter some text to translate."}), 400
    if len(text) > MAX_CHARS:
        return jsonify({"error": f"Text is too long (max {MAX_CHARS} characters)."}), 400

    try:
        translation = translate_text(text, source, target)
    except TranslationError as err:
        return jsonify({"error": str(err)}), 400
    except Exception:
        app.logger.exception("Unhandled error during translation")
        return jsonify({"error": "Something went wrong on the server."}), 500

    return jsonify({"translation": translation})


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "1") == "1")
