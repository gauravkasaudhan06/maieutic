"""
PROJECT MAIEUTIC — CLI Interface
Run: python cli.py
"""

import uuid
import sys
import os

# Make sure the agents module is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.socratic_engine import MaieuticOrchestrator, Subject


# ── ANSI color codes ────────────────────────────────────────────────────────
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    RED     = "\033[91m"
    MAGENTA = "\033[95m"
    BG_DARK = "\033[40m"


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    banner = f"""
{C.GREEN}{C.BOLD}
 ███╗   ███╗ █████╗ ██╗███████╗██╗   ██╗████████╗██╗ ██████╗
 ████╗ ████║██╔══██╗██║██╔════╝██║   ██║╚══██╔══╝██║██╔════╝
 ██╔████╔██║███████║██║█████╗  ██║   ██║   ██║   ██║██║
 ██║╚██╔╝██║██╔══██║██║██╔══╝  ██║   ██║   ██║   ██║██║
 ██║ ╚═╝ ██║██║  ██║██║███████╗╚██████╔╝   ██║   ██║╚██████╗
 ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝╚══════╝ ╚═════╝    ╚═╝   ╚═╝ ╚═════╝
{C.RESET}
{C.YELLOW}  Building the "Socratic" GenAI Tutor
  Shifting from Answer-Engines to Cognitive-Architects{C.RESET}
{C.DIM}  Phase 1 Prototype | IIT Patna{C.RESET}
"""
    print(banner)


def print_divider(char="─", width=60):
    print(f"{C.DIM}{char * width}{C.RESET}")


def select_subject() -> Subject:
    subjects = list(Subject)
    subjects = [s for s in subjects if s != Subject.GENERAL]

    print(f"\n{C.CYAN}{C.BOLD}Select your subject:{C.RESET}\n")
    for i, s in enumerate(subjects, 1):
        print(f"  {C.GREEN}[{i}]{C.RESET} {s.value}")
    print(f"  {C.GREEN}[5]{C.RESET} General / Other\n")

    while True:
        try:
            choice = input(f"{C.YELLOW}Enter number (1-5): {C.RESET}").strip()
            idx = int(choice) - 1
            if idx == 4:
                return Subject.GENERAL
            if 0 <= idx < len(subjects):
                return subjects[idx]
        except (ValueError, IndexError):
            pass
        print(f"{C.RED}  Please enter a number between 1 and 5{C.RESET}")


def print_tutor_message(message: str, hint_depth: int):
    print(f"\n{C.GREEN}╔═══ MAIEUTIC TUTOR ════════════════════════════════════{C.RESET}")
    print(f"{C.GREEN}║{C.RESET}")

    # Word-wrap the message
    words = message.split()
    line = f"{C.GREEN}║{C.RESET}  "
    for word in words:
        if len(line) + len(word) + 1 > 75:
            print(line)
            line = f"{C.GREEN}║{C.RESET}  " + word + " "
        else:
            line += word + " "
    if line.strip():
        print(line)

    print(f"{C.GREEN}║{C.RESET}")
    print(f"{C.GREEN}╚══ Hint #{hint_depth} ══════════════════════════════════════════{C.RESET}\n")


def print_debug_info(reasoning: str):
    print(f"{C.DIM}  [DEBUG] {reasoning}{C.RESET}")


def print_thinking_profile(profile: dict):
    print(f"\n{C.MAGENTA}{C.BOLD}{'═'*55}")
    print("  📊  YOUR THINKING PROFILE")
    print(f"{'═'*55}{C.RESET}\n")

    items = [
        ("Subject",           profile.get("subject", "—")),
        ("Conversation turns", str(profile.get("turns", 0))),
        ("Hints given",       str(profile.get("hints_given", 0))),
        ("Frustration level", f"{profile.get('frustration_level', 0)}/10"),
        ("Stuck pattern",     profile.get("stuck_pattern", "—")),
        ("Concepts explored", ", ".join(profile.get("concepts_explored", [])) or "—"),
    ]
    for label, value in items:
        print(f"  {C.YELLOW}{label:<22}{C.RESET} {value}")

    print(f"\n{C.DIM}  This profile can be shared with instructors/recruiters.{C.RESET}\n")


def run_cli():
    clear()
    print_banner()
    print_divider("═", 65)
    print(f"\n{C.WHITE}Welcome to Project MAIEUTIC — your Socratic AI tutor.{C.RESET}")
    print(f"{C.DIM}I will NEVER give you the answer. I will only ask the right questions.{C.RESET}\n")
    print(f"{C.DIM}Commands: 'quit' | 'exit' | 'profile' | 'new'{C.RESET}\n")

    orchestrator = MaieuticOrchestrator()

    # Session setup
    subject     = select_subject()
    session_id  = str(uuid.uuid4())[:8]
    state       = orchestrator.create_session(session_id, subject)

    print_divider()
    welcome = orchestrator.get_welcome_message(subject)
    print_tutor_message(welcome, hint_depth=0)

    debug_mode = False

    while True:
        try:
            user_input = input(f"{C.CYAN}You: {C.RESET}").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if not user_input:
            continue

        cmd = user_input.lower()

        # ── Commands ─────────────────────────────────────
        if cmd in ("quit", "exit"):
            print(f"\n{C.YELLOW}Ending session...{C.RESET}")
            break

        if cmd == "profile":
            profile = orchestrator.get_thinking_profile(session_id)
            print_thinking_profile(profile)
            continue

        if cmd == "new":
            clear()
            print_banner()
            subject    = select_subject()
            session_id = str(uuid.uuid4())[:8]
            state      = orchestrator.create_session(session_id, subject)
            welcome    = orchestrator.get_welcome_message(subject)
            print_tutor_message(welcome, hint_depth=0)
            continue

        if cmd == "debug":
            debug_mode = not debug_mode
            status = "ON" if debug_mode else "OFF"
            print(f"{C.DIM}  Debug mode: {status}{C.RESET}")
            continue

        if cmd == "help":
            print(f"""
{C.YELLOW}Commands:{C.RESET}
  {C.GREEN}profile{C.RESET}  — View your Thinking Profile
  {C.GREEN}new{C.RESET}      — Start a new session
  {C.GREEN}debug{C.RESET}    — Toggle debug info (shows agent reasoning)
  {C.GREEN}quit{C.RESET}     — Exit the tutor
""")
            continue

        # ── Normal conversation ───────────────────────────
        response = orchestrator.process(session_id, user_input)

        if debug_mode:
            print_debug_info(response.reasoning)

        print_tutor_message(response.socratic_question, response.hint_depth)

        # Auto-show profile every 10 turns
        current_state = orchestrator.get_session(session_id)
        if current_state and len(current_state.conversation_history) % 20 == 0:
            print(f"{C.DIM}  💡 Tip: Type 'profile' to see your Thinking Profile{C.RESET}")

    # Show profile on exit
    profile = orchestrator.get_thinking_profile(session_id)
    if profile.get("turns", 0) > 0:
        print_thinking_profile(profile)

    print(f"\n{C.GREEN}Thank you for learning with Project MAIEUTIC!{C.RESET}")
    print(f"{C.DIM}Remember: the struggle IS the learning.{C.RESET}\n")


if __name__ == "__main__":
    run_cli()
