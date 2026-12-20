"""
app.py - the Flask web server for EcoBot.

Routes:
    GET  /         -> the chat page (templates/index.html)
    GET  /welcome  -> the welcome message as JSON
    POST /chat     -> receives {"message": "..."} and returns EcoBot's reply as JSON

Run it with:  python app.py   then open http://127.0.0.1:5000
"""

import os

from flask import Flask, jsonify, render_template, request

import chatbot

app = Flask(__name__)
# Refuse oversized requests (16 KB is far more than a chat message needs)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


@app.route("/")
def index():
    """Show the chat interface."""
    return render_template("index.html")


@app.route("/welcome")
def welcome():
    """Send the welcome message and starter suggestions."""
    return jsonify(chatbot.get_welcome())


@app.route("/chat", methods=["POST"])
def chat():
    """Receive a user message, ask the chatbot, return the reply."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Please send your message as JSON."), 400

    message = data.get("message", "")

    # --- Input validation ---
    if not isinstance(message, str) or not message.strip():
        return jsonify(error="Please type a question first."), 400
    if len(message) > chatbot.MAX_MESSAGE_LENGTH:
        return jsonify(
            error=f"Your message is too long. Please keep it under "
                  f"{chatbot.MAX_MESSAGE_LENGTH} characters."
        ), 400

    # --- Error handling: the app should never crash on strange input ---
    try:
        return jsonify(chatbot.get_response(message))
    except Exception:  # pragma: no cover - safety net
        app.logger.exception("EcoBot failed to answer")
        return jsonify(error="Sorry, something went wrong on my side. Please try again."), 500


@app.errorhandler(413)
def too_large(_error):
    """Handle oversized requests with a friendly JSON message."""
    return jsonify(error="That message is too large to send."), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    # debug=True reloads the server when you edit code (use only while developing)
    app.run(debug=True, port=port)
