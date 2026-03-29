"""
PROJECT MAIEUTIC — Flask Web Server
Run: python app.py
Then open: http://localhost:5000
"""

import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, render_template, session
from agents.socratic_engine import MaieuticOrchestrator, Subject

app = Flask(__name__, template_folder="web/templates")
app.secret_key = "maieutic-phase1-secret"

orchestrator = MaieuticOrchestrator()


def subject_from_str(s: str) -> Subject:
    mapping = {
        "python":  Subject.PYTHON,
        "dsa":     Subject.DSA,
        "math":    Subject.MATH,
        "physics": Subject.PHYSICS,
        "general": Subject.GENERAL,
    }
    return mapping.get(s.lower(), Subject.GENERAL)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/start", methods=["POST"])
def start_session():
    data       = request.json or {}
    subject_str = data.get("subject", "general")
    subject    = subject_from_str(subject_str)
    session_id = str(uuid.uuid4())[:8]

    orchestrator.create_session(session_id, subject)
    session["session_id"] = session_id

    welcome = orchestrator.get_welcome_message(subject)
    return jsonify({
        "session_id": session_id,
        "welcome":    welcome,
        "subject":    subject.value,
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    data       = request.json or {}
    session_id = data.get("session_id") or session.get("session_id")
    message    = data.get("message", "").strip()

    if not session_id or session_id not in orchestrator.sessions:
        return jsonify({"error": "Session not found. Please start a new session."}), 400

    if not message:
        return jsonify({"error": "Empty message"}), 400

    response = orchestrator.process(session_id, message)

    return jsonify({
        "response":           response.socratic_question,
        "reasoning":          response.reasoning,
        "stuck_reason":       response.stuck_reason.value,
        "frustration":        response.frustration_detected,
        "hint_depth":         response.hint_depth,
    })


@app.route("/api/profile", methods=["GET"])
def get_profile():
    session_id = request.args.get("session_id") or session.get("session_id")
    if not session_id:
        return jsonify({"error": "No session"}), 400

    profile = orchestrator.get_thinking_profile(session_id)
    return jsonify(profile)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
