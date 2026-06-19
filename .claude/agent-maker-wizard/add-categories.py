#!/usr/bin/env python3
"""
Add Category Wizard
===================
Reads add-category.md, processes all Status: TO DO blocks,
and merges confirmed entries into agent-categories.json.

Usage:
    python .claude/agent-maker-wizard/add-category.py

Dependencies:
    Required:  colorama  (pip install colorama)

Validation: ask Claude directly in the Claude Code chat before running.
  "Validate my categories in add-category.md against CATEGORY_SPEC.md"

Windows: run in any terminal (cmd, PowerShell, Git Bash)
"""

import json
import os
import re
import sys
from pathlib import Path

# Force UTF-8 output and input on Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stdin.encoding and sys.stdin.encoding.lower() != 'utf-8':
    sys.stdin.reconfigure(encoding='utf-8', errors='replace')

# ── Optional dependencies ────────────────────────────────────────────────────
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
SPEC_FILE       = SCRIPT_DIR / "CATEGORY_SPEC.md"
DRAFT_FILE      = SCRIPT_DIR / "category-draft.json"
CATEGORY_MD     = SCRIPT_DIR / "add-categories.md"
INSTRUCTIONS_DIR = SCRIPT_DIR.parent / "instructions"
LOG_FILE        = SCRIPT_DIR / "add-categories.log"

# ── UI helpers ────────────────────────────────────────────────────────────────
def clear():
    os.system("cls" if os.name == "nt" else "clear")

def log_to_file(message: str):
    """Append a log message to the log file with timestamp."""
    try:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {message}\n")
    except Exception as e:
        # Silent fail on logging errors
        pass

def clear_log():
    """Clear the log file at program start."""
    try:
        LOG_FILE.write_text("", encoding="utf-8")
        log_to_file("=== New session started ===")
    except Exception:
        pass

def header():
    clear()
    print(f"{BOLD}{BLUE}================================================{RESET}")
    print(f"{BOLD}{BLUE}         Add Category Wizard                    {RESET}")
    print(f"{BOLD}{BLUE}================================================{RESET}")
    print()

def step(num: int, total: int, title: str):
    print(f"{CYAN}{BOLD}Step {num}/{total} — {title}{RESET}")
    print(f"{DIM}────────────────────────────────────────────────{RESET}")
    print()

def strip_ansi_escape_codes(text: str) -> str:
    """Remove ANSI escape sequences and control characters from text."""
    # Remove ANSI escape sequences (CSI sequences)
    ansi_escape = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')
    text = ansi_escape.sub('', text)
    
    # Remove other common escape sequences
    text = re.sub(r'\x1b\([0-9A-Z]', '', text)  # G0/G1 charset selection
    text = re.sub(r'\x1b\][^\x07]*\x07', '', text)  # OSC sequences
    
    # Remove bracket-style sequences (like [D, [C, [3~)
    text = re.sub(r'\[[0-9;]*[A-Za-z~]', '', text)
    text = re.sub(r'\[[\dDC3~-]+', '', text)
    
    # Remove common control characters except newline and tab
    text = ''.join(c for c in text if ord(c) >= 32 or c in '\n\t')
    
    return text

def prompt(msg: str) -> str:
    try:
        raw_input = input(f"{CYAN}{msg}{RESET}").strip()
        cleaned = strip_ansi_escape_codes(raw_input)
        log_to_file(f"PROMPT [{msg}] => '{cleaned}'")
        return cleaned
    except (KeyboardInterrupt, EOFError):
        log_to_file(f"PROMPT [{msg}] => CANCELLED")
        print(f"\n{RED}Input cancelled.{RESET}")
        return ""
    except UnicodeDecodeError:
        log_to_file(f"PROMPT [{msg}] => UNICODE ERROR")
        print(f"\n{YELLOW}Warning: Input contained invalid characters. Please try again.{RESET}")
        return ""

def multiline_input(label: str) -> str:
    """Read lines until two consecutive empty lines."""
    log_to_file(f"MULTILINE INPUT STARTED [{label}]")
    print(f"{CYAN}{label}{RESET}")
    print(f"{DIM}  (Press Enter twice on an empty line to finish){RESET}")
    lines = []
    empty_count = 0
    line_num = 0
    while True:
        try:
            line = input()
            line = strip_ansi_escape_codes(line)
            line_num += 1
            if line == "":
                empty_count += 1
                if empty_count >= 2:
                    break
                lines.append("")
            else:
                empty_count = 0
                lines.append(line)
        except (KeyboardInterrupt, EOFError):
            log_to_file(f"MULTILINE INPUT CANCELLED after {line_num} lines")
            print(f"\n{YELLOW}Input cancelled. Returning what was entered so far.{RESET}")
            break
        except UnicodeDecodeError:
            log_to_file(f"MULTILINE INPUT line {line_num} => UNICODE ERROR")
            print(f"{YELLOW}Warning: Line contained invalid characters, skipping.{RESET}")
            continue
    
    result = "\n".join(lines).strip()
    log_to_file(f"MULTILINE INPUT COMPLETE [{label}] => {len(lines)} lines, {len(result)} chars")
    return result

# ── Block parsing ─────────────────────────────────────────────────────────────
def extract_blocks(text: str) -> list[dict]:
    """Return list of dicts for every block between --- markers."""
    raw_blocks = re.findall(r'---\n(.*?)---', text, re.DOTALL)
    blocks = []
    for raw in raw_blocks:
        if 'Status:' not in raw:
            continue
        b = {"_raw": raw}

        # heading: ## N. category : Name
        m = re.search(r'^##\s+(.*)', raw, re.MULTILINE)
        b["heading"] = m.group(1).strip() if m else ""

        # single-line fields
        for field in ("id", "name", "shortDescription", "defaultModel",
                      "modelDescription", "suggestedTools", "Status"):
            m = re.search(rf'^{re.escape(field)}:\s*(.*)', raw, re.MULTILINE)
            b[field] = m.group(1).strip() if m else ""

        # corporateInstructionFiles: YAML list
        m = re.search(r'^corporateInstructionFiles:\s*\n((?:  - .*\n)*)', raw, re.MULTILINE)
        if m:
            files_text = m.group(1)
            b["corporateInstructionFiles"] = [
                line.strip()[2:].strip()
                for line in files_text.splitlines() if line.strip()
            ]
        else:
            b["corporateInstructionFiles"] = []

        # corporateInstructions: multi-line text block
        m = re.search(r'^corporateInstructions:\s*\n(.*?)(?=^[a-zA-Z]+:|^---)', raw,
                      re.DOTALL | re.MULTILINE)
        b["corporateInstructions"] = m.group(1).strip() if m else ""

        # userDetailedDescription: everything after the key line
        m = re.search(r'^userDetailedDescription:\s*\n(.*?)(?=^[a-zA-Z]+:|^---)', raw,
                      re.DOTALL | re.MULTILINE)
        if m:
            b["userDetailedDescription"] = m.group(1).strip()
        else:
            # Fallback: try old detailedDescription for backward compat
            m = re.search(r'^detailedDescription:\s*\n(.*?)(?=^---)', raw,
                          re.DOTALL | re.MULTILINE)
            b["userDetailedDescription"] = m.group(1).strip() if m else ""

        # Generate combined detailedDescription
        b["detailedDescription"] = generate_combined_description(
            b["userDetailedDescription"],
            b["corporateInstructions"]
        )

        blocks.append(b)
    return blocks

def generate_combined_description(user_desc: str, corporate_instr: str) -> str:
    """Combine userDetailedDescription + corporateInstructions."""
    if not corporate_instr:
        return user_desc
    
    return f"{user_desc}\n\n---\n\n# Corporate Standards\n\n{corporate_instr}"

def todo_blocks(blocks: list[dict]) -> list[dict]:
    return [b for b in blocks if b.get("Status", "").upper() == "TO DO"]

# ── JSON helpers ──────────────────────────────────────────────────────────────
def load_json(path: Path) -> dict | list:
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def save_json(path: Path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def is_duplicate(agent_id: str) -> bool:
    try:
        registry = load_json(CATEGORIES_FILE)
        return any(c.get("id") == agent_id for c in registry.get("categories", []))
    except Exception:
        return False

def write_draft(b: dict):
    tools = b["suggestedTools"]
    if tools.upper() == "N/A" or tools == "":
        tools_list = []
    else:
        tools_list = [t.strip() for t in tools.split(",") if t.strip()]

    entry = {
        "id":                 b["id"],
        "name":               b["name"],
        "shortDescription":   b["shortDescription"],
        "detailedDescription": b["detailedDescription"],
        "defaultModel":       b["defaultModel"],
        "modelDescription":   b["modelDescription"],
        "suggestedTools":     tools_list,
    }
    save_json(DRAFT_FILE, entry)
    return entry

def merge_into_registry(entry: dict):
    log_to_file(f"MERGE: Adding category '{entry['id']}' to agent-categories.json")
    registry = load_json(CATEGORIES_FILE)
    registry["categories"].append(entry)
    save_json(CATEGORIES_FILE, registry)
    save_json(DRAFT_FILE, {})
    log_to_file(f"SUCCESS: Category '{entry['id']}' merged into registry")

def mark_done(agent_id: str):
    log_to_file(f"MARK DONE: Updating status for '{agent_id}' in add-categories.md")
    text = CATEGORY_MD.read_text(encoding="utf-8")

    def replacer(match):
        block = match.group(0)
        if re.search(rf'^id:\s*{re.escape(agent_id)}\s*$', block, re.MULTILINE):
            block = block.replace("Status: TO DO", "Status: DONE", 1)
        return block

    updated = re.sub(r'---\n.*?---', replacer, text, flags=re.DOTALL)
    CATEGORY_MD.write_text(updated, encoding="utf-8")
    log_to_file(f"SUCCESS: Status changed to DONE for '{agent_id}'")

# ── Corporate Instructions Helpers ───────────────────────────────────────────
def scan_instruction_files() -> dict[str, list[str]]:
    """Scan .claude/instructions/ and return files grouped by folder."""
    if not INSTRUCTIONS_DIR.exists():
        return {}
    
    result = {}
    for folder in sorted(INSTRUCTIONS_DIR.iterdir()):
        if folder.is_dir() and not folder.name.startswith('.'):
            files = sorted([f.name for f in folder.glob("*.md")])
            if files:
                result[folder.name] = files
    return result

def format_as_chapters(selected_files: list[str]) -> str:
    """Read selected files and format as numbered chapters."""
    if not selected_files:
        return ""
    
    chapters = []
    for i, rel_path in enumerate(selected_files, 1):
        full_path = INSTRUCTIONS_DIR / rel_path
        if not full_path.exists():
            continue
        
        content = full_path.read_text(encoding='utf-8')
        chapter = f"# Chapter {i}: {rel_path}\n---\n{content}\n---\n"
        chapters.append(chapter)
    
    return "\n".join(chapters)

def select_instruction_files(current_files: list[str]) -> tuple[list[str], str]:
    """Interactive file selection. Returns (file_list, formatted_chapters)."""
    instruction_files = scan_instruction_files()
    
    if not instruction_files:
        print(f"{YELLOW}No instruction files found in {INSTRUCTIONS_DIR}{RESET}")
        return [], ""
    
    # Build numbered list
    file_map = {}
    idx = 1
    print(f"{BOLD}Available Corporate Instruction Files:{RESET}")
    print()
    
    for folder, files in instruction_files.items():
        print(f"{CYAN}{folder}/{RESET}")
        for fname in files:
            rel_path = f"{folder}/{fname}"
            is_selected = rel_path in current_files
            marker = "✓" if is_selected else " "
            print(f"  {YELLOW}{idx:2d}){RESET} [{marker}] {fname}")
            file_map[idx] = rel_path
            idx += 1
        print()
    
    print(f"{DIM}Enter selection:{RESET}")
    print(f"{DIM}  - Numbers: 1,3,5-7,12{RESET}")
    print(f"{DIM}  - 'all' to select all files{RESET}")
    print(f"{DIM}  - 'none' or 'skip' for no corporate instructions{RESET}")
    print(f"{DIM}  - Enter to keep current selection{RESET}")
    print()
    
    choice = prompt("Selection: ")
    
    if not choice:
        # Keep current
        return current_files, format_as_chapters(current_files)
    
    if choice.lower() in ('none', 'skip'):
        return [], ""
    
    if choice.lower() == 'all':
        selected = list(file_map.values())
        return selected, format_as_chapters(selected)
    
    # Parse number selection (1,3,5-7,12)
    selected = []
    try:
        for part in choice.split(','):
            part = part.strip()
            if '-' in part:
                start, end = part.split('-')
                for n in range(int(start), int(end) + 1):
                    if n in file_map:
                        selected.append(file_map[n])
            else:
                n = int(part)
                if n in file_map:
                    selected.append(file_map[n])
    except ValueError:
        print(f"{RED}Invalid selection format.{RESET}")
        return current_files, format_as_chapters(current_files)
    
    return selected, format_as_chapters(selected)

# ── Field Validation ─────────────────────────────────────────────────────────
def validate_fields(b: dict) -> list[str]:
    errors = []
    if not b["id"]:
        errors.append("id is empty")
    elif not re.match(r'^[a-z][a-z0-9-]+$', b["id"]):
        errors.append(f"id '{b['id']}' must be lowercase letters, numbers, hyphens only")
    if not b["name"]:
        errors.append("name is empty")
    if not b["shortDescription"]:
        errors.append("shortDescription is empty")
    if not b["modelDescription"]:
        errors.append("modelDescription is empty")
    if not b["userDetailedDescription"]:
        errors.append("userDetailedDescription is empty")
    if b["id"] and is_duplicate(b["id"]):
        errors.append(f"id '{b['id']}' already exists in agent-categories.json")
    return errors

# ── Model picker ──────────────────────────────────────────────────────────────
def pick_model(current: str) -> str:
    models = load_json(MODELS_FILE).get("models", [])
    print(f"{BOLD}Available models:{RESET}")
    print()
    for i, m in enumerate(models, 1):
        marker = f"  {GREEN}<-- current{RESET}" if m["id"] == current else ""
        print(f"  {YELLOW}{i}){RESET} {BOLD}{m['name']}{RESET}  {DIM}[{m['speed']}]{RESET}{marker}")
        print(f"       {DIM}{m['description']}{RESET}")
        print()
    choice = prompt(f"Model choice [1-{len(models)}]: ")
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(models):
            selected = models[idx]["id"]
            log_to_file(f"MODEL SELECTED: {selected} ({models[idx]['name']})")
            return selected
    except ValueError:
        pass
    log_to_file(f"MODEL SELECTION: Kept default {current}")
    return current

# ── Step 1 — Show parsed summary ──────────────────────────────────────────────
def step_read(b: dict, block_num: int, total: int) -> bool:
    """Display parsed fields. Returns False if user wants to skip."""
    header()
    print(f"{DIM}Block: {CYAN}{b['heading']}{RESET}")
    print()
    step(1, 4, "Reading Block")

    errors = validate_fields(b)
    if errors:
        print(f"{RED}{BOLD}Issues found:{RESET}")
        for e in errors:
            print(f"  {RED}•{RESET} {e}")
        print()
        print(f"{YELLOW}You can fix these in the next step (Review).{RESET}")
        print()
    else:
        print(f"{GREEN}All required fields present.{RESET}")
        print()

    print(f"  {DIM}id:{RESET}               {CYAN}{b['id']}{RESET}")
    print(f"  {DIM}name:{RESET}             {CYAN}{b['name']}{RESET}")
    print(f"  {DIM}shortDescription:{RESET} {CYAN}{b['shortDescription']}{RESET}")
    print(f"  {DIM}defaultModel:{RESET}     {CYAN}{b['defaultModel']}{RESET}")
    print(f"  {DIM}suggestedTools:{RESET}   {CYAN}{b['suggestedTools']}{RESET}")
    print()

    choice = prompt("Press Enter to select corporate instructions, or 's' to skip: ")
    return choice.lower() != "s"

# ── Step 2 — Select Corporate Instructions ────────────────────────────────────
def step_select_instructions(b: dict) -> bool:
    """Let user select corporate instruction files. Returns False if user wants to skip."""
    header()
    print(f"{DIM}Block: {CYAN}{b['heading']}{RESET}")
    print()
    step(2, 4, "Select Corporate Instructions")
    
    current_count = len(b.get("corporateInstructionFiles", []))
    if current_count > 0:
        print(f"{GREEN}Current selection: {current_count} file(s){RESET}")
        print()
    else:
        print(f"{YELLOW}No corporate instructions currently selected.{RESET}")
        print(f"{DIM}You can select company coding standards to include in this agent.{RESET}")
        print()
    
    selected_files, formatted_chapters = select_instruction_files(
        b.get("corporateInstructionFiles", [])
    )
    
    b["corporateInstructionFiles"] = selected_files
    b["corporateInstructions"] = formatted_chapters
    b["detailedDescription"] = generate_combined_description(
        b["userDetailedDescription"],
        b["corporateInstructions"]
    )
    
    print()
    if selected_files:
        print(f"{GREEN}Selected {len(selected_files)} file(s):{RESET}")
        for f in selected_files:
            print(f"  • {f}")
    else:
        print(f"{DIM}No corporate instructions selected.{RESET}")
    print()
    
    choice = prompt("Press Enter to continue to review, or 's' to skip this block: ")
    return choice.lower() != "s"

# ── Step 3 — Review & edit ────────────────────────────────────────────────────
def step_review(b: dict) -> bool:
    """Edit loop. Returns False if user wants to skip."""
    while True:
        header()
        print(f"{DIM}Block: {CYAN}{b['heading']}{RESET}")
        print()
        step(3, 4, "Review & Edit")

        desc_lines = b["userDetailedDescription"].splitlines()
        instr_count = len(b.get("corporateInstructionFiles", []))
        desc_preview = "\n       ".join(desc_lines[:4])
        more = f"\n       {DIM}... ({len(desc_lines)} lines total){RESET}" \
               if len(desc_lines) > 4 else ""

        print(f"  {YELLOW}1){RESET} {BOLD}ID:{RESET}")
        print(f"       {CYAN}{b['id']}{RESET}")
        print()
        print(f"  {YELLOW}2){RESET} {BOLD}Name:{RESET}")
        print(f"       {CYAN}{b['name']}{RESET}")
        print()
        print(f"  {YELLOW}3){RESET} {BOLD}Short Description:{RESET}")
        print(f"       {CYAN}{b['shortDescription']}{RESET}")
        print()
        print(f"  {YELLOW}4){RESET} {BOLD}User Description:{RESET} {DIM}({len(desc_lines)} lines){RESET}")
        print(f"       {desc_preview}{more}")
        print()
        print(f"  {YELLOW}5){RESET} {BOLD}Corporate Instructions:{RESET} {CYAN}{instr_count} file(s){RESET}")
        if instr_count > 0:
            for f in b["corporateInstructionFiles"][:3]:
                print(f"       • {DIM}{f}{RESET}")
            if instr_count > 3:
                print(f"       {DIM}... and {instr_count - 3} more{RESET}")
        print()
        print(f"  {YELLOW}6){RESET} {BOLD}Default Model:{RESET}")
        print(f"       {CYAN}{b['defaultModel']}{RESET}")
        print()
        print(f"  {YELLOW}7){RESET} {BOLD}Model Rationale:{RESET}")
        print(f"       {CYAN}{b['modelDescription']}{RESET}")
        print()
        print(f"  {YELLOW}8){RESET} {BOLD}Tools:{RESET}")
        print(f"       {CYAN}{b['suggestedTools']}{RESET}")
        print()
        print(f"{DIM}{'─' * 50}{RESET}")
        print(f"  {GREEN}9){RESET} {BOLD}Continue to validate & confirm{RESET}")
        print(f"  {YELLOW}0){RESET} {DIM}Skip this block{RESET}")
        print()

        choice = prompt("Edit field (1-8), continue (9), skip (0): ")

        if choice == "1":
            while True:
                val = prompt("New id: ")
                if not re.match(r'^[a-z][a-z0-9-]+$', val):
                    print(f"{RED}Invalid format — lowercase letters, numbers, hyphens only.{RESET}")
                    continue
                if is_duplicate(val) and val != b["id"]:
                    print(f"{RED}ID '{val}' already exists.{RESET}")
                    continue
                b["id"] = val
                break
        elif choice == "2":
            b["name"] = prompt("New name: ")
        elif choice == "3":
            b["shortDescription"] = prompt("New short description: ")
        elif choice == "4":
            b["userDetailedDescription"] = multiline_input("New user description:")
            b["detailedDescription"] = generate_combined_description(
                b["userDetailedDescription"], b["corporateInstructions"]
            )
        elif choice == "5":
            print()
            print(f"{DIM}Re-select corporate instruction files...{RESET}")
            print()
            selected_files, formatted_chapters = select_instruction_files(
                b.get("corporateInstructionFiles", [])
            )
            b["corporateInstructionFiles"] = selected_files
            b["corporateInstructions"] = formatted_chapters
            b["detailedDescription"] = generate_combined_description(
                b["userDetailedDescription"], b["corporateInstructions"]
            )
        elif choice == "6":
            b["defaultModel"] = pick_model(b["defaultModel"])
        elif choice == "7":
            b["modelDescription"] = prompt("New model rationale: ")
        elif choice == "8":
            print(f"{DIM}Current: {b['suggestedTools']}{RESET}")
            print(f"{DIM}Enter comma-separated list or N/A:{RESET}")
            val = prompt("New tools: ")
            if val:
                b["suggestedTools"] = val
        elif choice == "9":
            errors = validate_fields(b)
            if errors:
                print(f"\n{RED}Fix these before continuing:{RESET}")
                for e in errors:
                    print(f"  {RED}•{RESET} {e}")
                input("\nPress Enter to continue editing...")
            else:
                return True
        elif choice == "0":
            return False
        # any other key — redraw

# ── Step 4 — Validate & confirm ───────────────────────────────────────────────
def step_confirm(b: dict) -> str:
    """
    Returns:
        'done'   — merged and marked DONE
        'skip'   — user skipped
        'back'   — user wants to go back to review
        'cancel' — abort all
    """
    while True:
        entry = write_draft(b)

        header()
        print(f"{DIM}Block: {CYAN}{b['heading']}{RESET}")
        print()
        step(4, 4, "Validate & Confirm")

        # Preview
        print(f"{BOLD}Target file:{RESET}  {CYAN}{CATEGORIES_FILE}{RESET}")
        print()
        print(f"{BOLD}New category entry:{RESET}")
        print(f"{DIM}{'═' * 50}{RESET}")
        print(json.dumps(entry, indent=2, ensure_ascii=False))
        print(f"{DIM}{'═' * 50}{RESET}")
        print()
        print(f"  {GREEN}1){RESET} {BOLD}Confirm — add to agent-categories.json{RESET}")
        print(f"  {YELLOW}2){RESET} Back to edit (Step 2)")
        print(f"  {RED}3){RESET} Skip this block")
        print(f"  {RED}4){RESET} Cancel all")
        print()

        choice = prompt("Choice: ")

        if choice == "1":
            merge_into_registry(entry)
            mark_done(b["id"])
            print()
            print(f"{GREEN}{BOLD}Category added — Status set to DONE.{RESET}")
            print(f"  {CYAN}{b['id']}{RESET} is now in {CYAN}agent-categories.json{RESET}")
            print()
            input("Press Enter to continue...")
            return "done"
        elif choice == "2":
            return "back"
        elif choice == "3":
            save_json(DRAFT_FILE, {})
            return "skip"
        elif choice == "4":
            save_json(DRAFT_FILE, {})
            return "cancel"

# ── Process one block ─────────────────────────────────────────────────────────
def process_block(b: dict, block_num: int, total: int) -> str:
    """Returns 'done', 'skip', or 'cancel'."""
    if not step_read(b, block_num, total):
        return "skip"
    
    if not step_select_instructions(b):
        return "skip"

    while True:
        if not step_review(b):
            return "skip"

        result = step_confirm(b)
        if result == "back":
            continue   # back to review
        return result

# ── Create New Category from Scratch ─────────────────────────────────────────
def create_new_category() -> dict:
    """Interactively create a new category block from scratch."""
    log_to_file("ACTION: Creating new category from scratch")
    header()
    step(1, 1, "Create New Category")
    
    print(f"{BOLD}Creating a new category from scratch.{RESET}")
    print(f"{DIM}You'll be asked for all required fields.{RESET}")
    print()
    
    b = {
        "_raw": "",
        "heading": "",
        "Status": "TO DO",
        "corporateInstructionFiles": [],
        "corporateInstructions": "",
    }
    
    # Collect basic fields
    while True:
        user_input = prompt("Category ID (use hyphens for spaces, any case OK): ").strip().lower()
        b["id"] = user_input
        log_to_file(f"ID input received and converted to lowercase: '{b['id']}'")
        if not b["id"]:
            log_to_file("VALIDATION ERROR: ID is empty")
            print(f"{RED}ID cannot be empty.{RESET}")
            continue
        if not re.match(r'^[a-z][a-z0-9-]+$', b["id"]):
            log_to_file(f"VALIDATION ERROR: ID format invalid '{b['id']}'")
            print(f"{RED}Invalid format — letters, numbers, hyphens only (no spaces).{RESET}")
            continue
        if is_duplicate(b["id"]):
            log_to_file(f"VALIDATION ERROR: ID '{b['id']}' already exists")
            print(f"{RED}ID '{b['id']}' already exists.{RESET}")
            continue
        log_to_file(f"ID validated: '{b['id']}'")
        break
    
    while True:
        user_name = prompt("Category Name: ").strip()
        if user_name:
            b["name"] = user_name
            log_to_file(f"Name set: '{b['name']}'")
            break
        log_to_file("VALIDATION ERROR: Name is empty")
        print(f"{RED}Name cannot be empty.{RESET}")
    
    while True:
        b["shortDescription"] = prompt("Short Description (one line): ").strip()
        if b["shortDescription"]:
            log_to_file(f"Short description set ({len(b['shortDescription'])} chars)")
            break
        log_to_file("VALIDATION ERROR: Short description is empty")
        print(f"{RED}Short description cannot be empty.{RESET}")
    
    print()
    while True:
        b["userDetailedDescription"] = multiline_input("Detailed Description (agent prompt):")
        if b["userDetailedDescription"]:
            break
        log_to_file("VALIDATION ERROR: Detailed description is empty")
        print(f"{RED}Detailed description cannot be empty.{RESET}")
        print()
    print()
    
    b["defaultModel"] = pick_model("claude-sonnet-4-6")
    print()
    
    while True:
        b["modelDescription"] = prompt("Model Rationale (why this model?): ").strip()
        if b["modelDescription"]:
            log_to_file(f"Model rationale set ({len(b['modelDescription'])} chars)")
            break
        log_to_file("VALIDATION ERROR: Model rationale is empty")
        print(f"{RED}Model rationale cannot be empty.{RESET}")
    print()
    
    print(f"{DIM}Suggested tools (e.g., 'Read, Write, Edit, Bash' or 'N/A'):{RESET}")
    b["suggestedTools"] = prompt("Tools: ").strip() or "N/A"
    log_to_file(f"Tools set: {b['suggestedTools']}")
    
    b["heading"] = f"New: {b['name']}"
    b["detailedDescription"] = b["userDetailedDescription"]
    
    return b

def append_category_to_md(b: dict):
    """Append a new category block to add-categories.md with Status: TO DO."""
    # Validate required fields before writing
    if not b.get("id") or not b.get("name") or not b.get("userDetailedDescription"):
        log_to_file(f"ERROR: Cannot write category - missing required fields (id={b.get('id')}, name={b.get('name')})")
        print(f"{RED}Error: Cannot write category with missing required fields.{RESET}")
        return False
    
    log_to_file(f"=" * 80)
    log_to_file(f"OPERATION: append_category_to_md() - PRE-WRITE FIELD VALIDATION")
    log_to_file(f"=" * 80)
    log_to_file(f"FIELD: id")
    log_to_file(f"  VALUE: {b['id']}")
    log_to_file(f"-" * 80)
    log_to_file(f"FIELD: name")
    log_to_file(f"  VALUE: {b['name']}")
    log_to_file(f"-" * 80)
    log_to_file(f"FIELD: shortDescription")
    log_to_file(f"  VALUE: {b['shortDescription']}")
    log_to_file(f"  LENGTH: {len(b['shortDescription'])} chars")
    log_to_file(f"-" * 80)
    log_to_file(f"FIELD: defaultModel")
    log_to_file(f"  VALUE: {b['defaultModel']}")
    log_to_file(f"-" * 80)
    log_to_file(f"FIELD: modelDescription")
    log_to_file(f"  VALUE: {b['modelDescription']}")
    log_to_file(f"  LENGTH: {len(b['modelDescription'])} chars")
    log_to_file(f"-" * 80)
    log_to_file(f"FIELD: suggestedTools")
    log_to_file(f"  VALUE: {b['suggestedTools']}")
    log_to_file(f"-" * 80)
    log_to_file(f"FIELD: corporateInstructionFiles")
    if b.get("corporateInstructionFiles"):
        log_to_file(f"  COUNT: {len(b['corporateInstructionFiles'])} files")
        for i, file in enumerate(b["corporateInstructionFiles"], 1):
            log_to_file(f"  FILE {i}: {file}")
    else:
        log_to_file(f"  VALUE: (none)")
    log_to_file(f"-" * 80)
    log_to_file(f"FIELD: userDetailedDescription")
    log_to_file(f"  LENGTH: {len(b['userDetailedDescription'])} chars")
    log_to_file(f"  LINE COUNT: {b['userDetailedDescription'].count(chr(10)) + 1} lines")
    log_to_file(f"  CONTENT START:")
    for line in b['userDetailedDescription'].split('\n'):
        log_to_file(f"    {line}")
    log_to_file(f"  CONTENT END")
    log_to_file(f"=" * 80)
    log_to_file(f"ALL FIELDS CAPTURED - PROCEEDING TO FILE WRITE")
    log_to_file(f"=" * 80)
    
    # Read current file
    log_to_file(f"OPERATION: Reading existing file: {CATEGORY_MD}")
    text = CATEGORY_MD.read_text(encoding="utf-8")
    log_to_file(f"  - Current file size: {len(text)} chars")
    
    # Calculate next block number
    log_to_file(f"OPERATION: Extracting existing blocks to calculate next number")
    all_blocks = extract_blocks(text)
    next_number = len(all_blocks) + 1
    log_to_file(f"  - Found {len(all_blocks)} existing blocks")
    log_to_file(f"  - Next block number: {next_number}")
    
    # Generate block text with format matching existing blocks: "## N. category : Name"
    log_to_file(f"OPERATION: Building markdown block with format '## N. category : Name'")
    block = f"\n---\n## {next_number}. category : {b['name']}\n"
    block += f"Status: TO DO\n"
    block += f"id: {b['id']}\n"
    block += f"name: {b['name']}\n"
    block += f"shortDescription: {b['shortDescription']}\n"
    block += f"defaultModel: {b['defaultModel']}\n"
    block += f"modelDescription: {b['modelDescription']}\n"
    block += f"suggestedTools: {b['suggestedTools']}\n"
    
    if b.get("corporateInstructionFiles"):
        block += "corporateInstructionFiles:\n"
        for file in b["corporateInstructionFiles"]:
            block += f"  - {file}\n"
        log_to_file(f"  - Added {len(b['corporateInstructionFiles'])} corporate instruction files")
    
    block += "corporateInstructions:\n"
    
    block += "userDetailedDescription:\n"
    block += b["userDetailedDescription"] + "\n"
    block += "---\n"
    
    log_to_file(f"  - Generated block size: {len(block)} chars")
    log_to_file(f"  - Block content preview:")
    for line in block.split('\n')[:5]:  # Log first 5 lines
        log_to_file(f"    {line}")
    
    # Append to file using Python's append mode ('a') - like Java FileWriter append mode
    try:
        log_to_file(f"OPERATION: Opening {CATEGORY_MD} in APPEND mode ('a')")
        with open(CATEGORY_MD, 'a', encoding='utf-8') as f:
            log_to_file(f"  - File opened successfully for append")
            log_to_file(f"  - Writing {len(block)} chars to end of file")
            f.write(block)
            log_to_file(f"  - Write operation completed")
        log_to_file(f"OPERATION: File closed successfully")
        log_to_file(f"SUCCESS: Category '{b['id']}' (block #{next_number}) appended to add-categories.md")
        return True
    except Exception as e:
        log_to_file(f"ERROR: Failed to append category '{b['id']}' - {e}")
        print(f"{RED}Error writing to file: {e}{RESET}")
        return False

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    # Clear all module-level variables and reset state
    import gc
    gc.collect()  # Force garbage collection to clear any lingering objects
    
    clear_log()
    clear()
    
    if not CATEGORY_MD.exists():
        print(f"{RED}{BOLD}add-category.md not found at:{RESET}")
        print(f"  {CYAN}{CATEGORY_MD}{RESET}")
        sys.exit(1)

    if not CATEGORIES_FILE.exists():
        print(f"{RED}{BOLD}agent-categories.json not found at:{RESET}")
        print(f"  {CYAN}{CATEGORIES_FILE}{RESET}")
        sys.exit(1)

    text = CATEGORY_MD.read_text(encoding="utf-8")
    all_blocks = extract_blocks(text)
    todos = todo_blocks(all_blocks)

    log_to_file(f"Loaded add-categories.md: {len(all_blocks)} total blocks, {len(todos)} TO DO")
    header()

    if not todos:
        log_to_file("No TO DO blocks found - presenting new category creation option")
        print(f"{GREEN}{BOLD}No TO DO blocks found in add-category.md.{RESET}")
        print()
        print(f"{DIM}All existing categories are marked DONE.{RESET}")
        print()
        print(f"{BOLD}Options:{RESET}")
        print(f"  {GREEN}1){RESET} Create a new category")
        print(f"  {YELLOW}2){RESET} Exit")
        print()
        
        choice = prompt("Choice: ")
        
        if choice != "1":
            log_to_file("User chose to exit - no TO DO blocks")
            print(f"{DIM}Exiting.{RESET}")
            sys.exit(0)
        
        log_to_file("User chose to create new category")
        # Create new category
        new_block = create_new_category()
        
        # Optionally add corporate instructions
        header()
        print(f"{DIM}New category: {CYAN}{new_block['name']}{RESET}")
        print()
        step(2, 2, "Corporate Instructions (Optional)")
        print()
        
        add_corp = prompt("Add corporate instruction files? (y/n): ")
        if add_corp.lower() == 'y':
            log_to_file("User chose to add corporate instructions")
            selected_files, formatted_chapters = select_instruction_files([])
            new_block["corporateInstructionFiles"] = selected_files
            new_block["corporateInstructions"] = formatted_chapters
            new_block["detailedDescription"] = generate_combined_description(
                new_block["userDetailedDescription"],
                new_block["corporateInstructions"]
            )
            log_to_file(f"Selected {len(selected_files)} corporate instruction files")
        else:
            log_to_file("User skipped corporate instructions")
        
        # Append to markdown file
        if append_category_to_md(new_block):
            print()
            print(f"{GREEN}{BOLD}New category added to add-categories.md!{RESET}")
            print(f"{DIM}Run this script again to process it.{RESET}")
            print(f"{DIM} {RESET}")
            print(f"{DIM}To edit the add-categories.md file run this command:{RESET}")
            print(f"{BOLD}nano add-categories.md{RESET}")
            print()
        else:
            print()
            print(f"{RED}{BOLD}Failed to add category to file.{RESET}")
            print()
        sys.exit(0)

    print(f"{BOLD}Found {CYAN}{len(todos)}{RESET}{BOLD} block(s) with Status: TO DO{RESET}")
    print()

    print(f"{DIM}Tip: ask Claude in chat to validate add-category.md before running.{RESET}")
    print()
    input("Press Enter to begin processing...")

    confirmed = 0
    skipped = 0

    for i, block in enumerate(todos, 1):
        log_to_file(f"Processing block {i}/{len(todos)}: id={block.get('id', 'unknown')}")
        result = process_block(block, i, len(todos))
        if result == "done":
            confirmed += 1
            log_to_file(f"Block {i} CONFIRMED: {block.get('id')}")
        elif result == "skip":
            skipped += 1
            log_to_file(f"Block {i} SKIPPED: {block.get('id')}")
        elif result == "cancel":
            log_to_file(f"Block {i} CANCELLED - stopping processing")
            break

    log_to_file(f"Processing complete: {confirmed} confirmed, {skipped} skipped")
    header()
    print(f"{BOLD}All blocks processed.{RESET}")
    print()
    print(f"  {GREEN}Confirmed:{RESET} {confirmed}")
    print(f"  {YELLOW}Skipped:{RESET}   {skipped}")
    print()
    if confirmed > 0:
        print(f"{DIM}Run create-agent.sh to generate agents from the new categories:{RESET}")
        print(f"  {BOLD}bash .claude/agent-maker-wizard/create-agent.sh{RESET}")
    print()
    print(f"{DIM}To edit the add-categories.md file run this command:{RESET}")
    print(f"  {BOLD}nano add-categories.md{RESET}")
    print()
    log_to_file("=== Session ended ===")

if __name__ == "__main__":
    main()
