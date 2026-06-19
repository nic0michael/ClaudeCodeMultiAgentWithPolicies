# Agent Maker Wizard — Bootstrap Prompt

Paste this prompt into Claude Code to regenerate or repair the `create-agent.sh` wizard script.

---

I have an agent-maker-wizard setup in `.claude/agent-maker-wizard/` with the following files:
- `agent-categories.json` — category registry with fields: id, name, shortDescription, detailedDescription, defaultModel, modelDescription, suggestedTools
- `llm-models.json` — model registry with fields: id, name, speed, description, bestFor
- `validation-prompt.md` — the prompt used by Claude to lint agent definitions
- `PROMPT.md` — this file

Please generate `create-agent.sh` in the same folder. It must be a bash script that runs in Git Bash on Windows and standard bash on Mac/Linux.

## Wizard Flow (6 steps with back-navigation)

**Step 1 — Select Category**
- Read `.claude/agent-maker-wizard/agent-categories.json` using `jq`
- Display a numbered list showing: index, name, shortDescription
- Last option is "+ Create New Category"
- If existing category selected: load id, shortDescription, detailedDescription, modelDescription, defaultModel, suggestedTools into state variables
- If "Create New": prompt for agent name (ID format: lowercase-with-hyphens), shortDescription, detailedDescription (multi-line, double-Enter to finish), modelDescription. Default model to claude-sonnet-4-6, default tools to Read, Write, Edit, Bash, Grep, Glob

**Step 2 — Select Model**
- Read `.claude/agent-maker-wizard/llm-models.json` using `jq`
- Display numbered list with: name, speed tag, description
- Mark the category's defaultModel with "← recommended"
- Allow user to press Enter to accept default
- Optionally update model rationale text

**Step 3 — Configure Tools**
- Show current SELECTED_TOOLS
- Show numbered list of available tools: Read, Write, Edit, Bash, Grep, Glob, Agent, WebFetch, WebSearch, TodoWrite, NotebookEdit
- Press Enter to keep current, or type new comma-separated list

**Step 4 — Review & Edit Details**
- Display all current values: agent name, short description, detailed description (truncated to 4 lines with line count), model rationale
- Menu: 1) Edit name, 2) Edit short desc, 3) Edit detailed desc, 4) Edit model rationale, 5) Continue
- Loop until user chooses Continue

**Step 5 — Claude Validation**
- Check if `claude` CLI is available
- If not: display "Claude CLI not detected — skipping" and advance to Step 6
- If available: read `validation-prompt.md`, append the draft agent definition, call `claude --print "<full prompt>"`, display the structured feedback
- Options: 1) Go back to Step 4, 2) Continue to preview

**Step 6 — Preview & Confirm**
- Call generate_draft() to assemble the final .md content
- Display output file path: `.claude/agents/<agent-name>.md`
- Display the full generated .md in a bordered box
- Options: 1) Confirm and write file, 2) Back to Step 4, 3) Cancel
- On confirm: mkdir -p the agents directory, write the file, print success message with usage hint

## Generated .md format

```
---
name: <AGENT_NAME>
description: <SHORT_DESC>
model: <SELECTED_MODEL>
tools: <SELECTED_TOOLS>
---

<DETAILED_DESC>
```

## Technical requirements

- Dependency check at startup: require `jq`, warn if `claude` CLI not found (non-fatal)
- ANSI colours throughout (BOLD, CYAN, YELLOW, GREEN, RED, DIM) with NC reset
- Printed header with box-drawing characters on every step (clear screen each step)
- Step counter displayed as "Step X/6 — Title"
- STEP variable controls navigation (integer 1–7, 7 = done), main while loop runs while STEP <= 6
- Multi-line input via function that reads until two consecutive empty lines, outputs via stdout (prompts to stderr)
- generate_draft() uses printf to safely handle special characters in variables
- OUTPUT_DIR resolves to `<script_dir>/../agents` (i.e., `.claude/agents/`)
- Do NOT use `set -euo pipefail` — handle errors explicitly
- Claude CLI call wrapped in if-statement to handle failures gracefully
- No external dependencies beyond `jq` and optionally `claude`

Please write the complete script to `.claude/agent-maker-wizard/create-agent.sh`. After writing, remind the user to make it executable with: `chmod +x .claude/agent-maker-wizard/create-agent.sh`
