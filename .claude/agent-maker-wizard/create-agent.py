#!/usr/bin/env python3
"""
Agent Maker Wizard
==================
Creates Claude Code subagent .md files from category templates.

Usage:
    python .claude/agent-maker-wizard/create-agent.py

Dependencies:
    Required:  colorama  (pip install colorama)

Validation: ask Claude in chat before running.
  "Validate my agent definition against validation-prompt.md"

Windows: run in any terminal (cmd, PowerShell, Git Bash)
"""

import json
import os
import re
import sys
from pathlib import Path

# Force UTF-8 output on Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# ── Optional dependencies ─────────────────────────────────────────────────────
try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    BOLD   = Style.BRIGHT
    DIM    = Style.DIM
    RED    = Fore.RED
    GREEN  = Fore.GREEN
    YELLOW = Fore.YELLOW
    CYAN   = Fore.CYAN
    BLUE   = Fore.BLUE
    RESET  = Style.RESET_ALL
except ImportError:
    BOLD = DIM = RED = GREEN = YELLOW = CYAN = BLUE = RESET = ""

# ── Paths ─────────────────────────────────────────────────────────────────────
SCRIPT_DIR      = Path(__file__).parent.resolve()
CATEGORIES_FILE = SCRIPT_DIR / "agent-categories.json"
MODELS_FILE     = SCRIPT_DIR / "llm-models.json"
OUTPUT_DIR      = SCRIPT_DIR.parent / "agents"

AVAILABLE_TOOLS = [
    "Read", "Write", "Edit", "Bash", "Grep", "Glob",
    "Agent", "WebFetch", "WebSearch", "TodoWrite", "NotebookEdit"
]

# ── UI helpers ────────────────────────────────────────────────────────────────
def clear():
    os.system("cls" if os.name == "nt" else "clear")

def header():
    clear()
    print(f"{BOLD}{BLUE}================================================{RESET}")
    print(f"{BOLD}{BLUE}           Agent Maker Wizard                   {RESET}")
    print(f"{BOLD}{BLUE}================================================{RESET}")
    print()

def step(num: int, total: int, title: str):
    print(f"{CYAN}{BOLD}Step {num}/{total} -- {title}{RESET}")
    print(f"{DIM}------------------------------------------------{RESET}")
    print()

def prompt(msg: str) -> str:
    return input(f"{CYAN}{msg}{RESET}").strip()

def multiline_input(label: str) -> str:
    print(f"{CYAN}{label}{RESET}")
    print(f"{DIM}  (Press Enter twice on an empty line to finish){RESET}")
    lines = []
    empty_count = 0
    while True:
        line = input()
        if line == "":
            empty_count += 1
            if empty_count >= 2:
                break
            lines.append("")
        else:
            empty_count = 0
            lines.append(line)
    return "\n".join(lines).strip()

# ── JSON helpers ──────────────────────────────────────────────────────────────
def load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

# ── Agent MD generator ────────────────────────────────────────────────────────
def generate_md(agent: dict) -> str:
    lines = ["---"]
    lines.append(f"name: {agent['name']}")
    lines.append(f"description: {agent['shortDescription']}")
    lines.append(f"model: {agent['selectedModel']}")
    tools = agent['selectedTools']
    if tools and tools.upper() != "N/A":
        lines.append(f"tools: {tools}")
    lines.append("---")
    lines.append("")
    lines.append(agent['detailedDescription'])
    return "\n".join(lines)

# ── Step 1 — Select Category ──────────────────────────────────────────────────
def step_select_category() -> dict:
    header()
    step(1, 5, "Select Agent Category")

    registry = load_json(CATEGORIES_FILE)
    categories = registry.get("categories", [])

    print(f"{BOLD}Available Categories:{RESET}")
    print()
    for i, cat in enumerate(categories, 1):
        print(f"  {YELLOW}{i:2d}){RESET} {BOLD}{cat['name']:<46}{RESET} {DIM}{cat['shortDescription']}{RESET}")

    print()
    print(f"  {GREEN}{len(categories)+1:2d}){RESET} {BOLD}+ Create New Category{RESET}")
    print()

    while True:
        choice = prompt(f"Enter choice [1-{len(categories)+1}]: ")
        try:
            n = int(choice)
            if 1 <= n <= len(categories) + 1:
                break
        except ValueError:
            pass
        print(f"{RED}Invalid. Enter a number between 1 and {len(categories)+1}.{RESET}")

    if n == len(categories) + 1:
        return _create_new()

    cat = categories[n - 1]
    tools = cat.get("suggestedTools", [])
    tools_str = ", ".join(tools) if tools else "N/A"
    return {
        "name":               cat["id"],
        "shortDescription":   cat["shortDescription"],
        "detailedDescription": cat["detailedDescription"],
        "modelDesc":          cat.get("modelDescription", ""),
        "selectedModel":      cat["defaultModel"],
        "selectedTools":      tools_str,
    }

def _create_new() -> dict:
    print()
    print(f"{GREEN}{BOLD}New Category Setup{RESET}")
    print()
    name       = prompt("Agent ID (lowercase-with-hyphens, e.g. backend-specialist-rust): ")
    short      = prompt("Short description (one line): ")
    print()
    detailed   = multiline_input("Detailed description:")
    print()
    model_desc = prompt("Model rationale: ")
    return {
        "name":               name,
        "shortDescription":   short,
        "detailedDescription": detailed,
        "modelDesc":          model_desc,
        "selectedModel":      "claude-sonnet-4-6",
        "selectedTools":      "Read, Write, Edit, Bash, Grep, Glob",
    }

# ── Step 2 — Select Model ─────────────────────────────────────────────────────
def step_select_model(agent: dict) -> dict:
    header()
    step(2, 5, "Select LLM Model")

    models = load_json(MODELS_FILE).get("models", [])
    recommended_idx = 1

    print(f"{BOLD}Available Models:{RESET}")
    print()
    for i, m in enumerate(models, 1):
        marker = f"  {GREEN}<-- recommended{RESET}" if m["id"] == agent["selectedModel"] else ""
        if m["id"] == agent["selectedModel"]:
            recommended_idx = i
        print(f"  {YELLOW}{i}){RESET} {BOLD}{m['name']}{RESET}  {DIM}[{m['speed']}]{RESET}{marker}")
        print(f"       {DIM}{m['description']}{RESET}")
        print()

    while True:
        choice = prompt(f"Enter choice [1-{len(models)}] (default {recommended_idx}): ")
        choice = choice or str(recommended_idx)
        try:
            n = int(choice)
            if 1 <= n <= len(models):
                break
        except ValueError:
            pass
        print(f"{RED}Invalid choice.{RESET}")

    agent["selectedModel"] = models[n - 1]["id"]
    print(f"\n{GREEN}Selected: {BOLD}{agent['selectedModel']}{RESET}\n")

    new_desc = prompt("Update model rationale (press Enter to keep current): ")
    if new_desc:
        agent["modelDesc"] = new_desc

    return agent

# ── Step 3 — Configure Tools ──────────────────────────────────────────────────
def step_edit_tools(agent: dict) -> dict:
    header()
    step(3, 5, "Configure Tools")

    print(f"{BOLD}Current tools:{RESET}  {CYAN}{agent['selectedTools']}{RESET}")
    print()
    print(f"{BOLD}Available tools:{RESET}")
    for i, t in enumerate(AVAILABLE_TOOLS, 1):
        print(f"  {YELLOW}{i:2d}){RESET} {t}")
    print()
    print(f"{DIM}Press Enter to keep current, or type a comma-separated list.{RESET}")
    print(f"{DIM}Type N/A if this agent does not require any tools.{RESET}")
    print()

    new_tools = prompt("Tools: ")
    if new_tools:
        agent["selectedTools"] = new_tools

    return agent

# ── Step 4 — Review & Edit ────────────────────────────────────────────────────
def step_edit_details(agent: dict) -> dict:
    while True:
        header()
        step(4, 5, "Review & Edit Details")

        desc_lines = agent["detailedDescription"].splitlines()
        preview = "\n       ".join(desc_lines[:4])
        more = f"\n       {DIM}... ({len(desc_lines)} lines total){RESET}" \
               if len(desc_lines) > 4 else ""

        print(f"  {YELLOW}1){RESET} {BOLD}Agent Name:{RESET}")
        print(f"       {CYAN}{agent['name']}{RESET}")
        print()
        print(f"  {YELLOW}2){RESET} {BOLD}Short Description:{RESET}")
        print(f"       {CYAN}{agent['shortDescription']}{RESET}")
        print()
        print(f"  {YELLOW}3){RESET} {BOLD}Detailed Description:{RESET} {DIM}({len(desc_lines)} lines){RESET}")
        print(f"       {preview}{more}")
        print()
        print(f"  {YELLOW}4){RESET} {BOLD}Model Rationale:{RESET}")
        print(f"       {CYAN}{agent['modelDesc']}{RESET}")
        print()
        print(f"{DIM}------------------------------------------------{RESET}")
        print(f"  {GREEN}5){RESET} {BOLD}Continue to preview{RESET}")
        print()

        choice = prompt("Edit field (1-4) or continue (5): ")

        if choice == "1":
            agent["name"] = prompt("New agent name: ")
        elif choice == "2":
            agent["shortDescription"] = prompt("New short description: ")
        elif choice == "3":
            agent["detailedDescription"] = multiline_input("New detailed description:")
        elif choice == "4":
            agent["modelDesc"] = prompt("New model rationale: ")
        elif choice == "5":
            break
        else:
            print(f"{RED}Invalid choice. Enter 1-5.{RESET}")
            input("Press Enter to continue...")

    return agent

# ── Step 5 — Preview & Confirm ────────────────────────────────────────────────
def step_preview_confirm(agent: dict) -> bool:
    """Returns True if agent was written, False to go back."""
    while True:
        header()
        step(5, 5, "Preview & Confirm")

        output_file = OUTPUT_DIR / f"{agent['name']}.md"
        md = generate_md(agent)

        print(f"{BOLD}Output file:{RESET}  {CYAN}{output_file}{RESET}")
        print()
        print(f"{BOLD}Generated agent definition:{RESET}")
        print(f"{DIM}{'=' * 50}{RESET}")
        print(md)
        print(f"{DIM}{'=' * 50}{RESET}")
        print()
        print(f"  {GREEN}1){RESET} {BOLD}Confirm -- write file{RESET}")
        print(f"  {YELLOW}2){RESET} Back to edit details (Step 4)")
        print(f"  {RED}3){RESET} Cancel")
        print()

        choice = prompt("Choice: ")

        if choice == "1":
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            output_file.write_text(md, encoding="utf-8")
            print()
            print(f"{GREEN}{BOLD}Agent created successfully!{RESET}")
            print(f"  {CYAN}{output_file}{RESET}")
            print()
            print(f"{DIM}Invoke it in Claude Code with:{RESET}")
            print(f"  {BOLD}@\"{agent['name']} (agent)\"{RESET}")
            print()
            return True
        elif choice == "2":
            return False   # signal: go back to step 4
        elif choice == "3":
            print(f"\n{RED}Cancelled. No file was written.{RESET}\n")
            sys.exit(0)
        else:
            print(f"{RED}Invalid choice.{RESET}")
            input("Press Enter to continue...")

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    if not CATEGORIES_FILE.exists():
        print(f"{RED}{BOLD}agent-categories.json not found:{RESET}")
        print(f"  {CYAN}{CATEGORIES_FILE}{RESET}")
        sys.exit(1)

    if not MODELS_FILE.exists():
        print(f"{RED}{BOLD}llm-models.json not found:{RESET}")
        print(f"  {CYAN}{MODELS_FILE}{RESET}")
        sys.exit(1)

    agent = step_select_category()
    agent = step_select_model(agent)
    agent = step_edit_tools(agent)

    while True:
        agent = step_edit_details(agent)
        done = step_preview_confirm(agent)
        if done:
            break
        # user chose "back" — loop back to edit details

if __name__ == "__main__":
    main()
