#!/bin/bash
# ============================================================
# Agent Maker Wizard
# Generates Claude Code subagent .md files from templates
#
# Usage:  bash .claude/agent-maker-wizard/create-agent.sh
# Requires: jq  (https://jqlang.github.io/jq/)
# Optional: claude CLI for definition validation (Step 5)
#
# Windows: run in Git Bash or WSL
# ============================================================

# ---- Colours ----
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
DIM='\033[2m'
NC='\033[0m'

# ---- Paths ----
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CATEGORIES_FILE="$SCRIPT_DIR/agent-categories.json"
MODELS_FILE="$SCRIPT_DIR/llm-models.json"
VALIDATION_PROMPT_FILE="$SCRIPT_DIR/validation-prompt.md"
OUTPUT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)/agents"

# ---- State ----
STEP=1
AGENT_NAME=""
SHORT_DESC=""
DETAILED_DESC=""
MODEL_DESC=""
SELECTED_MODEL=""
SELECTED_TOOLS=""
CLAUDE_AVAILABLE=false

# ============================================================
# Dependency Check
# ============================================================
check_dependencies() {
    if ! command -v jq &>/dev/null; then
        echo -e "${RED}${BOLD}ERROR: jq is required but not installed.${NC}"
        echo ""
        echo "Install options:"
        echo "  Windows (winget):  winget install jqlang.jq"
        echo "  Windows (choco):   choco install jq"
        echo "  Mac (brew):        brew install jq"
        echo "  Linux (apt):       sudo apt install jq"
        echo ""
        exit 1
    fi

    if command -v claude &>/dev/null; then
        CLAUDE_AVAILABLE=true
    fi
}

# ============================================================
# UI Helpers
# ============================================================
print_header() {
    clear
    echo -e "${BOLD}${BLUE}╔══════════════════════════════════════════════╗${NC}"
    echo -e "${BOLD}${BLUE}║           Agent Maker Wizard                 ║${NC}"
    echo -e "${BOLD}${BLUE}╚══════════════════════════════════════════════╝${NC}"
    echo ""
}

print_step() {
    local num=$1
    local title=$2
    echo -e "${CYAN}${BOLD}Step ${num}/6 — ${title}${NC}"
    echo -e "${DIM}────────────────────────────────────────────────${NC}"
    echo ""
}

# Read multi-line input — double empty line to finish.
# Writes result to stdout; prompts go to stderr.
read_multiline() {
    local result=""
    local line
    local prev_empty=false
    echo -e "${DIM}  (Press Enter twice on an empty line to finish)${NC}" >&2
    while IFS= read -r line; do
        if [[ -z "$line" ]]; then
            if [[ "$prev_empty" == true ]]; then
                break
            fi
            prev_empty=true
            result+=$'\n'
        else
            prev_empty=false
            result+="${line}"$'\n'
        fi
    done
    printf '%s' "$result"
}

# Build the final agent .md content safely using printf
generate_draft() {
    printf '%s\n' "---"
    printf 'name: %s\n' "$AGENT_NAME"
    printf 'description: %s\n' "$SHORT_DESC"
    printf 'model: %s\n' "$SELECTED_MODEL"
    if [[ "$SELECTED_TOOLS" != "N/A" && -n "$SELECTED_TOOLS" ]]; then
        printf 'tools: %s\n' "$SELECTED_TOOLS"
    fi
    printf '%s\n' "---"
    printf '\n'
    printf '%s\n' "$DETAILED_DESC"
}

# ============================================================
# Step 1 — Select Category
# ============================================================
step_select_category() {
    print_header
    print_step 1 "Select Agent Category"

    local count
    count=$(jq '.categories | length' "$CATEGORIES_FILE")

    echo -e "${BOLD}Available Categories:${NC}"
    echo ""

    for i in $(seq 0 $((count - 1))); do
        local name short
        name=$(jq -r ".categories[$i].name" "$CATEGORIES_FILE")
        short=$(jq -r ".categories[$i].shortDescription" "$CATEGORIES_FILE")
        printf "  ${YELLOW}%2d)${NC} ${BOLD}%-46s${NC} ${DIM}%s${NC}\n" $((i + 1)) "$name" "$short"
    done

    echo ""
    printf "  ${GREEN}%2d)${NC} ${BOLD}+ Create New Category${NC}\n" $((count + 1))
    echo ""

    local choice
    while true; do
        read -rp "$(echo -e "${CYAN}Enter choice [1-$((count + 1))]: ${NC}")" choice
        if [[ "$choice" =~ ^[0-9]+$ ]] && ((choice >= 1 && choice <= count + 1)); then
            break
        fi
        echo -e "${RED}Invalid. Please enter a number between 1 and $((count + 1)).${NC}"
    done

    if ((choice == count + 1)); then
        _create_new_category
    else
        local idx=$((choice - 1))
        AGENT_NAME=$(jq -r ".categories[$idx].id" "$CATEGORIES_FILE")
        SHORT_DESC=$(jq -r ".categories[$idx].shortDescription" "$CATEGORIES_FILE")
        DETAILED_DESC=$(jq -r ".categories[$idx].detailedDescription" "$CATEGORIES_FILE")
        MODEL_DESC=$(jq -r ".categories[$idx].modelDescription" "$CATEGORIES_FILE")
        SELECTED_MODEL=$(jq -r ".categories[$idx].defaultModel" "$CATEGORIES_FILE")
        SELECTED_TOOLS=$(jq -r ".categories[$idx].suggestedTools | if length == 0 then \"N/A\" else join(\", \") end" "$CATEGORIES_FILE")
    fi

    STEP=2
}

_create_new_category() {
    echo ""
    echo -e "${GREEN}${BOLD}New Category Setup${NC}"
    echo ""

    read -rp "$(echo -e "${CYAN}Agent ID (lowercase-with-hyphens, e.g. backend-specialist-rust): ${NC}")" AGENT_NAME
    read -rp "$(echo -e "${CYAN}Short description (one line): ${NC}")" SHORT_DESC

    echo ""
    echo -e "${CYAN}Detailed description:${NC}"
    DETAILED_DESC=$(read_multiline)

    echo ""
    read -rp "$(echo -e "${CYAN}Model rationale (why a specific model fits this agent): ${NC}")" MODEL_DESC

    SELECTED_MODEL="claude-sonnet-4-6"
    SELECTED_TOOLS="Read, Write, Edit, Bash, Grep, Glob"
}

# ============================================================
# Step 2 — Select Model
# ============================================================
step_select_model() {
    print_header
    print_step 2 "Select LLM Model"

    local count
    count=$(jq '.models | length' "$MODELS_FILE")

    echo -e "${BOLD}Available Models:${NC}"
    echo ""

    local recommended_idx=1
    for i in $(seq 0 $((count - 1))); do
        local id name speed desc
        id=$(jq -r ".models[$i].id" "$MODELS_FILE")
        name=$(jq -r ".models[$i].name" "$MODELS_FILE")
        speed=$(jq -r ".models[$i].speed" "$MODELS_FILE")
        desc=$(jq -r ".models[$i].description" "$MODELS_FILE")

        local marker=""
        if [[ "$id" == "$SELECTED_MODEL" ]]; then
            marker=" ${GREEN}<-- recommended${NC}"
            recommended_idx=$((i + 1))
        fi

        echo -e "  ${YELLOW}$((i + 1)))${NC} ${BOLD}${name}${NC}  ${DIM}[${speed}]${NC}${marker}"
        echo -e "       ${DIM}${desc}${NC}"
        echo ""
    done

    local choice
    while true; do
        read -rp "$(echo -e "${CYAN}Enter choice [1-${count}] (default ${recommended_idx}): ${NC}")" choice
        choice="${choice:-$recommended_idx}"
        if [[ "$choice" =~ ^[0-9]+$ ]] && ((choice >= 1 && choice <= count)); then
            break
        fi
        echo -e "${RED}Invalid choice.${NC}"
    done

    SELECTED_MODEL=$(jq -r ".models[$((choice - 1))].id" "$MODELS_FILE")
    echo ""
    echo -e "${GREEN}Selected: ${BOLD}${SELECTED_MODEL}${NC}"
    echo ""

    read -rp "$(echo -e "${CYAN}Update model rationale (press Enter to keep current): ${NC}")" new_model_desc
    if [[ -n "$new_model_desc" ]]; then
        MODEL_DESC="$new_model_desc"
    fi

    STEP=3
}

# ============================================================
# Step 3 — Configure Tools
# ============================================================
step_edit_tools() {
    print_header
    print_step 3 "Configure Tools"

    local available_tools=("Read" "Write" "Edit" "Bash" "Grep" "Glob" "Agent" "WebFetch" "WebSearch" "TodoWrite" "NotebookEdit")

    echo -e "${BOLD}Current tools:${NC}  ${CYAN}${SELECTED_TOOLS}${NC}"
    echo ""
    echo -e "${BOLD}Available tools:${NC}"
    for i in "${!available_tools[@]}"; do
        printf "  ${YELLOW}%2d)${NC} %s\n" $((i + 1)) "${available_tools[$i]}"
    done
    echo ""
    echo -e "${DIM}Press Enter to keep current tools, or type a new comma-separated list.${NC}"
    echo -e "${DIM}Type 'N/A' if this agent does not require any tools (pure reasoning/writing agent).${NC}"
    echo ""

    read -rp "$(echo -e "${CYAN}Tools: ${NC}")" new_tools
    if [[ -n "$new_tools" ]]; then
        SELECTED_TOOLS="$new_tools"
    fi

    STEP=4
}

# ============================================================
# Step 4 — Review & Edit Details
# ============================================================
step_edit_details() {
    local editing=true

    while $editing; do
        print_header
        print_step 4 "Review & Edit Details"

        local line_count
        line_count=$(printf '%s' "$DETAILED_DESC" | wc -l)

        echo -e "  ${YELLOW}1)${NC} ${BOLD}Agent Name:${NC}"
        echo -e "       ${CYAN}${AGENT_NAME}${NC}"
        echo ""
        echo -e "  ${YELLOW}2)${NC} ${BOLD}Short Description:${NC}"
        echo -e "       ${CYAN}${SHORT_DESC}${NC}"
        echo ""
        echo -e "  ${YELLOW}3)${NC} ${BOLD}Detailed Description:${NC} ${DIM}(${line_count} lines)${NC}"
        printf '%s' "$DETAILED_DESC" | head -4 | sed 's/^/       /'
        if ((line_count > 4)); then
            echo -e "       ${DIM}... (${line_count} lines total — edit to see full content)${NC}"
        fi
        echo ""
        echo -e "  ${YELLOW}4)${NC} ${BOLD}Model Rationale:${NC}"
        echo -e "       ${CYAN}${MODEL_DESC}${NC}"
        echo ""
        echo -e "${DIM}────────────────────────────────────────────────${NC}"
        echo -e "  ${GREEN}5)${NC} ${BOLD}Continue to validation${NC}"
        echo ""

        local choice
        read -rp "$(echo -e "${CYAN}Edit field (1-4) or continue (5): ${NC}")" choice

        case $choice in
            1)
                echo ""
                read -rp "$(echo -e "${CYAN}New agent name: ${NC}")" AGENT_NAME
                ;;
            2)
                echo ""
                read -rp "$(echo -e "${CYAN}New short description: ${NC}")" SHORT_DESC
                ;;
            3)
                echo ""
                echo -e "${CYAN}New detailed description:${NC}"
                DETAILED_DESC=$(read_multiline)
                ;;
            4)
                echo ""
                read -rp "$(echo -e "${CYAN}New model rationale: ${NC}")" MODEL_DESC
                ;;
            5)
                editing=false
                ;;
            *)
                echo -e "${RED}Invalid choice. Enter 1-5.${NC}"
                sleep 1
                ;;
        esac
    done

    STEP=5
}

# ============================================================
# Step 5 — Claude Validation
# ============================================================
step_validate() {
    print_header
    print_step 5 "Claude Validation"

    if [[ "$CLAUDE_AVAILABLE" == false ]]; then
        echo -e "${YELLOW}Claude CLI not detected — skipping validation step.${NC}"
        echo -e "${DIM}Install Claude Code CLI to enable agent definition linting.${NC}"
        echo ""
        read -rp "$(echo -e "${CYAN}Press Enter to continue to preview...${NC}")"
        STEP=6
        return
    fi

    echo -e "${BOLD}Sending agent definition to Claude for review...${NC}"
    echo -e "${DIM}(This may take a few seconds)${NC}"
    echo ""

    local draft
    draft=$(generate_draft)

    local validation_content
    validation_content=$(cat "$VALIDATION_PROMPT_FILE")

    local full_prompt
    full_prompt="${validation_content}

---
AGENT DEFINITION TO REVIEW:

${draft}"

    local feedback
    if feedback=$(claude --print "$full_prompt" 2>/dev/null); then
        echo -e "${BOLD}${BLUE}Claude Feedback:${NC}"
        echo -e "${DIM}════════════════════════════════════════════════${NC}"
        echo "$feedback"
        echo -e "${DIM}════════════════════════════════════════════════${NC}"
    else
        echo -e "${YELLOW}Validation call did not return a response. Continuing without feedback.${NC}"
        echo ""
        read -rp "$(echo -e "${CYAN}Press Enter to continue...${NC}")"
        STEP=6
        return
    fi

    echo ""
    echo -e "  ${YELLOW}1)${NC} Go back and edit details (Step 4)"
    echo -e "  ${GREEN}2)${NC} Looks good — continue to preview"
    echo -e "  ${DIM}3)  Skip — continue anyway${NC}"
    echo ""

    local choice
    read -rp "$(echo -e "${CYAN}Choice: ${NC}")" choice

    case $choice in
        1) STEP=4 ;;
        *) STEP=6 ;;
    esac
}

# ============================================================
# Step 6 — Preview & Confirm
# ============================================================
step_preview_confirm() {
    print_header
    print_step 6 "Preview & Confirm"

    local draft
    draft=$(generate_draft)
    local output_file="${OUTPUT_DIR}/${AGENT_NAME}.md"

    echo -e "${BOLD}Output file:${NC}  ${CYAN}${output_file}${NC}"
    echo ""
    echo -e "${BOLD}Generated agent definition:${NC}"
    echo -e "${DIM}════════════════════════════════════════════════${NC}"
    echo "$draft"
    echo -e "${DIM}════════════════════════════════════════════════${NC}"
    echo ""
    echo -e "  ${GREEN}1)${NC} ${BOLD}Confirm — write file${NC}"
    echo -e "  ${YELLOW}2)${NC} Back to edit details (Step 4)"
    echo -e "  ${RED}3)${NC} Cancel"
    echo ""

    local choice
    read -rp "$(echo -e "${CYAN}Choice: ${NC}")" choice

    case $choice in
        1)
            mkdir -p "$OUTPUT_DIR"
            generate_draft > "$output_file"
            echo ""
            echo -e "${GREEN}${BOLD}Agent created successfully!${NC}"
            echo -e "  ${CYAN}${output_file}${NC}"
            echo ""
            echo -e "${DIM}Invoke it in Claude Code with:${NC}"
            echo -e "  ${BOLD}@\"${AGENT_NAME} (agent)\"${NC}"
            echo ""
            STEP=7
            ;;
        2)
            STEP=4
            ;;
        3)
            echo ""
            echo -e "${RED}Cancelled. No file was written.${NC}"
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid choice.${NC}"
            sleep 1
            ;;
    esac
}

# ============================================================
# Main
# ============================================================
main() {
    check_dependencies

    while ((STEP <= 6)); do
        case $STEP in
            1) step_select_category ;;
            2) step_select_model ;;
            3) step_edit_tools ;;
            4) step_edit_details ;;
            5) step_validate ;;
            6) step_preview_confirm ;;
        esac
    done
}

main
