"""
PROJECT MAIEUTIC - Multi-Agent Socratic Engine
Phase 1: STEM & Coding Focus (Text-based interaction)

Architecture:
  Agent 1 (Listener)      - Identifies WHY the student is stuck
  Agent 2 (Probing Guide) - Generates next Socratic question
  Agent 3 (Guardrail)     - Ensures NO direct answers leak
"""

import re
import json
import random
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


# ─────────────────────────────────────────────
# ENUMS & DATA STRUCTURES
# ─────────────────────────────────────────────

class Subject(Enum):
    PYTHON        = "Python Programming"
    MATH          = "Mathematics / Calculus"
    PHYSICS       = "Physics"
    DSA           = "Data Structures & Algorithms"
    GENERAL       = "General"


class StuckReason(Enum):
    MISSING_PREREQ     = "missing_prerequisite"
    CONCEPTUAL_GAP     = "conceptual_gap"
    PROCEDURAL_ERROR   = "procedural_error"
    NOTATION_CONFUSION = "notation_confusion"
    UNKNOWN            = "unknown"


@dataclass
class StudentState:
    session_id: str
    subject: Subject = Subject.GENERAL
    conversation_history: list = field(default_factory=list)
    stuck_reason: StuckReason = StuckReason.UNKNOWN
    frustration_level: int = 0          # 0-10 scale
    concepts_visited: list = field(default_factory=list)
    hint_depth: int = 0                 # how many hints given so far
    original_question: str = ""


@dataclass
class AgentResponse:
    socratic_question: str
    reasoning: str                      # internal reasoning (not shown to student)
    stuck_reason: StuckReason
    frustration_detected: bool
    hint_depth: int


# ─────────────────────────────────────────────
# AGENT 1: THE LISTENER
# Identifies WHY the student is stuck
# ─────────────────────────────────────────────

class ListenerAgent:
    """
    Analyzes student query patterns to identify the root cause of confusion.
    Uses heuristic + keyword analysis (mock LLM mode).
    """

    CONFUSION_KEYWORDS = [
        "don't understand", "confused", "don't know", "stuck", "lost",
        "what is", "how does", "why does", "i don't get", "help me",
        "not sure", "unclear", "??", "huh", "what do you mean"
    ]

    FRUSTRATION_MARKERS = [
        "ugh", "argh", "this is hard", "i give up", "impossible",
        "why won't", "still wrong", "doesn't work", "nothing works",
        "i hate", "this sucks", "frustrated"
    ]

    PREREQ_KEYWORDS = {
        Subject.PYTHON: ["variable", "function", "loop", "import", "class", "object"],
        Subject.DSA:    ["array", "pointer", "node", "tree", "graph", "stack", "queue"],
        Subject.MATH:   ["derivative", "integral", "limit", "function", "variable"],
        Subject.PHYSICS: ["force", "velocity", "acceleration", "energy", "momentum"],
    }

    def analyze(self, student_state: StudentState, new_message: str) -> StuckReason:
        msg = new_message.lower()

        # Check frustration level
        frustration_score = sum(1 for m in self.FRUSTRATION_MARKERS if m in msg)
        student_state.frustration_level = min(10,
            student_state.frustration_level + frustration_score * 2)

        # Identify stuck reason
        if any(k in msg for k in ["what is", "what does", "define", "meaning of"]):
            return StuckReason.CONCEPTUAL_GAP

        if any(k in msg for k in ["step", "how do i", "procedure", "next", "then what"]):
            return StuckReason.PROCEDURAL_ERROR

        if any(k in msg for k in ["notation", "symbol", "syntax", "what does this mean",
                                    "what does this symbol"]):
            return StuckReason.NOTATION_CONFUSION

        # Check for missing prerequisites
        prereqs = self.PREREQ_KEYWORDS.get(student_state.subject, [])
        if any(p in msg for p in prereqs) and any(c in msg for c in self.CONFUSION_KEYWORDS):
            return StuckReason.MISSING_PREREQ

        return StuckReason.UNKNOWN

    def detect_frustration(self, student_state: StudentState, message: str) -> bool:
        msg = message.lower()
        return (
            any(m in msg for m in self.FRUSTRATION_MARKERS)
            or student_state.frustration_level >= 6
            or len(message) < 10  # very short replies = disengagement
        )


# ─────────────────────────────────────────────
# AGENT 2: THE PROBING GUIDE
# Generates the next Socratic Chain-of-Thought question
# ─────────────────────────────────────────────

class ProbingGuideAgent:
    """
    Uses the Socratic method to formulate the NEXT guiding question.
    Never gives the answer — only questions that scaffold thinking.
    """

    # Question banks per subject × stuck-reason
    QUESTION_BANKS = {
        Subject.PYTHON: {
            StuckReason.CONCEPTUAL_GAP: [
                "Before we dive in — what do you think a {concept} is supposed to *do* in general terms?",
                "In your own words, what problem do you think {concept} was designed to solve?",
                "If you had to explain {concept} to a 10-year-old using a real-world analogy, what would you say?",
                "Let's back up: what was the *last* Python concept you felt completely confident about?",
                "What do you think would happen if {concept} simply didn't exist in Python?",
            ],
            StuckReason.PROCEDURAL_ERROR: [
                "Walk me through what you've tried so far — what was your very first step?",
                "What did you *expect* your code to do at that line, and what did it actually do?",
                "Can you identify which specific line is behaving unexpectedly?",
                "What would the simplest possible version of this problem look like?",
                "If you removed everything except the broken part, what is the smallest piece of code that shows the issue?",
            ],
            StuckReason.MISSING_PREREQ: [
                "Let's check the foundation — do you feel comfortable with how Python functions return values?",
                "Before loops: do you understand what happens to a variable after it's assigned?",
                "Can you trace through this simpler example first: `x = 5; x = x + 1` — what is `x` now and why?",
                "What's your understanding of how Python reads code — top to bottom, or in some other order?",
            ],
            StuckReason.UNKNOWN: [
                "Can you tell me more specifically *where* you feel lost? Is it the idea itself, or the code syntax?",
                "What have you already tried or thought about so far?",
                "Let's start with what you *do* know — tell me what part of this makes sense to you.",
                "If you had to make a guess at the answer, what would it be and why?",
            ],
        },

        Subject.DSA: {
            StuckReason.CONCEPTUAL_GAP: [
                "What real-world object or system do you think a {concept} is modeled after?",
                "What problem would become *harder* to solve if {concept} didn't exist?",
                "Can you think of a situation in daily life that works exactly like a {concept}?",
                "What's the difference between storing data in a list vs. in a {concept}? When would you choose one over the other?",
            ],
            StuckReason.PROCEDURAL_ERROR: [
                "Let's trace through manually — what happens at index 0? What does the algorithm do first?",
                "What's the *base case* of this recursion, and can you verify it by hand?",
                "At which step does your logic diverge from the expected output?",
                "Draw it out: what does the data structure look like at each step of your algorithm?",
            ],
            StuckReason.MISSING_PREREQ: [
                "Before recursion: can you explain in your own words what a call stack is?",
                "Let's revisit pointers — if two variables point to the same node, what happens if you change one?",
                "Do you understand Big-O notation? What does O(n) mean in plain English?",
            ],
            StuckReason.UNKNOWN: [
                "What part of the problem statement is unclear to you?",
                "Can you solve a simpler version first — say, with only 3 elements?",
                "What data structure have you used before that this reminds you of?",
            ],
        },

        Subject.MATH: {
            StuckReason.CONCEPTUAL_GAP: [
                "Before the formula — what does a derivative *represent* geometrically? Picture the graph.",
                "What does it mean intuitively when we say a function is 'continuous'?",
                "Can you describe what a limit is trying to capture — what question is it answering?",
                "If integration is the reverse of differentiation, what does that tell you about what an integral *measures*?",
            ],
            StuckReason.PROCEDURAL_ERROR: [
                "Which specific rule are you applying at this step — power rule, chain rule, or product rule?",
                "Let's verify your algebra: can you re-expand that bracket step by step?",
                "What is the derivative of a constant? Let's use that to check your first term.",
                "Did you apply the chain rule here? What is the 'inner function' in this expression?",
            ],
            StuckReason.MISSING_PREREQ: [
                "Before this: are you comfortable with what a function's slope means at a single point?",
                "Can you differentiate x² from first principles — without a formula?",
                "What does f(x+h) mean? Can you expand it for f(x) = x²?",
            ],
            StuckReason.UNKNOWN: [
                "What does the problem ask you to *find*? Restate it in your own words.",
                "What information are you given? Let's list every known quantity.",
                "Have you seen a simpler version of this type of problem before? What did you do then?",
            ],
        },

        Subject.PHYSICS: {
            StuckReason.CONCEPTUAL_GAP: [
                "Before the formula: what does Newton's second law *mean* in everyday terms?",
                "When we say an object is in 'equilibrium,' what does that tell us about the forces acting on it?",
                "What is the difference between speed and velocity — can you give an example where they differ?",
                "Energy conservation says energy can't be created or destroyed — so where does it *go* when friction acts?",
            ],
            StuckReason.PROCEDURAL_ERROR: [
                "Draw the free-body diagram first — what forces are acting on the object?",
                "Which direction did you choose as positive? Let's make sure you're consistent throughout.",
                "What are the *units* of your answer? Does that match what the problem is asking for?",
                "At what point does the object have maximum kinetic energy, and minimum potential energy?",
            ],
            StuckReason.MISSING_PREREQ: [
                "Before this: are you comfortable resolving forces into components?",
                "Can you remind me of the relationship between work, force, and displacement?",
                "What does it mean for a vector quantity to have a direction?",
            ],
            StuckReason.UNKNOWN: [
                "What physical scenario is this problem describing? Can you picture it?",
                "What quantity are you solving for — is it a force, energy, velocity, or something else?",
                "What law or principle do you think applies to this situation?",
            ],
        },

        Subject.GENERAL: {
            StuckReason.UNKNOWN: [
                "Can you tell me what you've already tried?",
                "In your own words, what is the problem asking you to do?",
                "What would you try if you had to make a guess?",
                "What part feels most confusing — can you point to the exact moment you got lost?",
            ],
        },
    }

    FRUSTRATION_RESPONSES = [
        "I hear you — this is genuinely tricky. Let's slow down. Forget the full problem for a moment: what's *one small thing* you do understand about this?",
        "It's okay to feel stuck. Every expert has been here. Let's zoom all the way out — can you tell me the problem in just one sentence?",
        "Let's take a breath. Instead of the full solution, can you just tell me: what do you think the *first* step might be?",
        "Frustration usually means we're close to a breakthrough. What's the *simplest* related thing you feel confident about?",
    ]

    def generate_question(
        self,
        student_state: StudentState,
        stuck_reason: StuckReason,
        is_frustrated: bool,
        concept_hint: str = ""
    ) -> str:

        if is_frustrated:
            return random.choice(self.FRUSTRATION_RESPONSES)

        subject = student_state.subject
        bank = self.QUESTION_BANKS.get(subject, self.QUESTION_BANKS[Subject.GENERAL])
        questions = bank.get(stuck_reason, bank.get(StuckReason.UNKNOWN, [
            "What do you think the next step might be?",
            "Can you explain your reasoning so far?"
        ]))

        # Cycle through questions based on hint_depth to avoid repetition
        idx = student_state.hint_depth % len(questions)
        question = questions[idx]

        # Fill in concept placeholder if available
        if concept_hint and "{concept}" in question:
            question = question.replace("{concept}", concept_hint)
        elif "{concept}" in question:
            question = question.replace("{concept}", "this concept")

        return question

    def extract_concept(self, message: str) -> str:
        """Best-effort extraction of the main concept from student's message."""
        # Look for quoted text or capitalized terms
        quoted = re.findall(r'"([^"]+)"', message)
        if quoted:
            return quoted[0]

        # Common patterns: "what is X", "how does X work", "I don't understand X"
        patterns = [
            r"what (?:is|are) (?:a |an |the )?(\w+)",
            r"how (?:does|do) (?:a |an |the )?(\w+)",
            r"don't understand (?:a |an |the )?(\w+)",
            r"confused (?:about )?(?:a |an |the )?(\w+)",
        ]
        for pat in patterns:
            m = re.search(pat, message.lower())
            if m:
                return m.group(1)

        return ""


# ─────────────────────────────────────────────
# AGENT 3: THE GUARDRAIL
# Ensures NO direct answers are leaked
# ─────────────────────────────────────────────

class GuardrailAgent:
    """
    Final check before any response reaches the student.
    Vetoes or rewrites any response that contains a direct answer.
    """

    ANSWER_LEAK_PATTERNS = [
        r"\bthe answer is\b",
        r"\bthe solution is\b",
        r"\bhere'?s? (?:how|the|a)",
        r"\byou should (?:use|do|write|try)\b",
        r"\bsimply\b",
        r"\bjust\b",
        r"\ball you need to do\b",
        r"\bit'?s? (?:because|due to|caused by)\b",
        r"```",                    # code blocks = giving away solution
        r"\buse (?:a |an |the )?\w+ function\b",
        r"\bthe (?:correct|right) (?:answer|approach|way)\b",
    ]

    SAFE_FALLBACKS = [
        "Rather than giving you the answer, let me ask: what do *you* think happens next?",
        "I want to help you discover this yourself — what's your current best guess?",
        "Before I respond to that, what do you already know about this topic?",
        "Let's approach this differently: can you describe the problem in your own words first?",
    ]

    def validate(self, proposed_response: str) -> tuple[bool, str]:
        """
        Returns (is_safe, final_response).
        If the proposed response leaks an answer, substitute a safe fallback.
        """
        lower = proposed_response.lower()

        for pattern in self.ANSWER_LEAK_PATTERNS:
            if re.search(pattern, lower):
                # Response is leaking an answer — replace with safe fallback
                fallback = random.choice(self.SAFE_FALLBACKS)
                return False, fallback

        return True, proposed_response

    def ensure_ends_with_question(self, response: str) -> str:
        """Every Socratic response MUST end with a question."""
        stripped = response.strip()
        if not stripped.endswith("?"):
            stripped += " What do you think?"
        return stripped


# ─────────────────────────────────────────────
# ORCHESTRATOR: Wires all 3 agents together
# ─────────────────────────────────────────────

class MaieuticOrchestrator:
    """
    The brain of Project MAIEUTIC.
    Routes student input through the 3-agent pipeline.
    """

    def __init__(self):
        self.listener      = ListenerAgent()
        self.probing_guide = ProbingGuideAgent()
        self.guardrail     = GuardrailAgent()
        self.sessions: dict[str, StudentState] = {}

    def create_session(self, session_id: str, subject: Subject) -> StudentState:
        state = StudentState(session_id=session_id, subject=subject)
        self.sessions[session_id] = state
        return state

    def get_session(self, session_id: str) -> Optional[StudentState]:
        return self.sessions.get(session_id)

    def process(self, session_id: str, student_message: str) -> AgentResponse:
        state = self.sessions[session_id]

        # Save original question
        if not state.original_question:
            state.original_question = student_message

        # ── Agent 1: Listener ──────────────────────
        stuck_reason     = self.listener.analyze(state, student_message)
        is_frustrated    = self.listener.detect_frustration(state, student_message)
        state.stuck_reason = stuck_reason

        # ── Agent 2: Probing Guide ─────────────────
        concept          = self.probing_guide.extract_concept(student_message)
        raw_question     = self.probing_guide.generate_question(
            state, stuck_reason, is_frustrated, concept
        )

        # ── Agent 3: Guardrail ─────────────────────
        is_safe, final_response = self.guardrail.validate(raw_question)
        final_response = self.guardrail.ensure_ends_with_question(final_response)

        # Update state
        state.hint_depth += 1
        state.conversation_history.append({
            "role": "student",
            "content": student_message
        })
        state.conversation_history.append({
            "role": "tutor",
            "content": final_response
        })
        if concept and concept not in state.concepts_visited:
            state.concepts_visited.append(concept)

        return AgentResponse(
            socratic_question  = final_response,
            reasoning          = f"[Listener: {stuck_reason.value}] [Frustrated: {is_frustrated}] [GuardPassed: {is_safe}]",
            stuck_reason       = stuck_reason,
            frustration_detected = is_frustrated,
            hint_depth         = state.hint_depth,
        )

    def get_welcome_message(self, subject: Subject) -> str:
        messages = {
            Subject.PYTHON:  "Welcome to Project MAIEUTIC! I'm your Socratic Python tutor. I won't give you answers — I'll help you *discover* them. What Python concept or problem are you working on today?",
            Subject.DSA:     "Welcome to Project MAIEUTIC! I'm your Socratic DSA tutor. I guide through questions, not answers. What data structure or algorithm are you exploring today?",
            Subject.MATH:    "Welcome to Project MAIEUTIC! I'm your Socratic Math tutor. I believe you already have the insight inside you — I'll just ask the right questions. What math problem shall we think through?",
            Subject.PHYSICS: "Welcome to Project MAIEUTIC! I'm your Socratic Physics tutor. Tell me what physical scenario is puzzling you and we'll reason through it together.",
            Subject.GENERAL: "Welcome to Project MAIEUTIC! I'm your Socratic tutor. What are you trying to understand today?",
        }
        return messages.get(subject, messages[Subject.GENERAL])

    def get_thinking_profile(self, session_id: str) -> dict:
        """Returns a 'Thinking Profile' for the student session."""
        state = self.sessions.get(session_id)
        if not state:
            return {}
        return {
            "session_id":        state.session_id,
            "subject":           state.subject.value,
            "hints_given":       state.hint_depth,
            "frustration_level": state.frustration_level,
            "concepts_explored": state.concepts_visited,
            "stuck_pattern":     state.stuck_reason.value,
            "turns":             len(state.conversation_history) // 2,
        }
