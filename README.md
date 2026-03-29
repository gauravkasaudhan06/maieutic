# PROJECT MAIEUTIC — Phase 1 Prototype
**Building the "Socratic" GenAI Tutor**
*Shifting from Answer-Engines to Cognitive-Architects*

Presented by Alok Kumar Mishra | IIT Patna

---

## What It Does

MAIEUTIC is a Socratic AI tutor that **refuses to give direct answers**.
Instead, it uses a 3-agent pipeline to guide students to discover answers themselves — exactly like a great human tutor would.

---

## 3-Agent Architecture

| Agent | Role | What It Does |
|-------|------|-------------|
| **Agent 1 · Listener** | Diagnosis | Analyzes the student's message to detect *why* they're stuck: missing prerequisite, conceptual gap, procedural error, or notation confusion |
| **Agent 2 · Probing Guide** | Question Generation | Selects the ideal next Socratic question using subject × stuck-reason question banks. Detects frustration and adapts hint difficulty |
| **Agent 3 · Guardrail** | Safety Check | Scans the proposed response for any direct answer leaks. If detected, replaces with a safe fallback. Ensures every response ends with a question |

---

## Subjects Covered (Phase 1)
- 🐍 Python Programming
- 🌲 Data Structures & Algorithms
- ∫ Mathematics / Calculus
- ⚛️ Physics

---

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2a. Run the CLI version
python cli.py

# 2b. Run the Web UI version
python app.py
# Then open: http://localhost:5000
```

---

## Project Structure

```
maieutic/
├── agents/
│   └── socratic_engine.py   ← Core 3-agent pipeline
├── web/
│   └── templates/
│       └── index.html       ← Web UI
├── cli.py                   ← Terminal interface
├── app.py                   ← Flask web server
├── requirements.txt
└── README.md
```

---

## CLI Commands

| Command   | Action |
|-----------|--------|
| `profile` | View your Thinking Profile |
| `debug`   | Toggle agent reasoning visibility |
| `new`     | Start a new session |
| `quit`    | Exit |

---

## Thinking Profile

After each session, MAIEUTIC generates a **Thinking Profile** showing:
- Number of hints needed
- Frustration level (0–10)
- Concepts explored
- Stuck pattern (missing prereq / conceptual gap / procedural error)

This is the foundation for the **"Cognitive Proof of Skill"** feature planned for Phase 3.

---

## Roadmap

| Phase | Focus |
|-------|-------|
| **Phase 1 (current)** | STEM & Coding — text-based interaction |
| Phase 2 | Multi-modal — AI reads handwritten steps |
| Phase 3 | Peer-to-Peer — AI facilitated debates |

---

*"Education is not the filling of a pail, but the lighting of a fire." — W.B. Yeats*