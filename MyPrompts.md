# My prompts
```sh
We need to build a project based on these requirements:ProjectRequirements.md
Ask questions and recommend what we need
Ask one question at a time
Do not write yet
```
---

```sh
Now update this file:
ProjectRequirements.md
```
---

```sh
I want to use our companies corporate policy documents for how we write code coding standards ... etc
suggest different options for implementing this show pros and cons and make a recomendation
do not write yet
```
---

```sh
In the folder:
.claude\instructions\OldFiles
we have skill files
use these to create the instrction files you specified
you may also create aditional instrcution files based on these old skills
```
---

```sh

1 compulsory to select
2 relstive paths
3 compatable to current
4 give the user option to keep or change

In order to minimize impact if file add-categories.md
add fields 
- corporateInstructions
- userDetailedDescription

concatenate text of these two fiends and write to:detailedDescription:
This way the rest of the project uses this field

show non code files that will change with new fields md file/s with new field/s

dont halucinate or create new files
we are only changing

discuss dont write yet
```
---

```sh
This document is for instructing an Agent
it does contain unnessary human friendly content
Make this document a condensed RAG-optimized version of it self
do this with less noise in the context window
```

---

```sh
recommend what should go into this Specialist base document
make it Agent friendly and a condensed RAG-optimized version of it self
do this with less noise in the context window
```

---

```sh
read ths document:
add-categories.md

Each chapter has a heading starting with ##
in there you will find a filed :
corporateInstructionFiles:

If this field does not exist create it after field:
suggestedTools:

we need to select instruction files to put there like this example:
  - base/backend-specialist-base.md
  - Practices/testing-practices.md

## Instructions to select Instruction files

In the folder:
.claude\instructions
There are subfolders with markdown instruction files
choose the best appropriate instruction files (at least 1 but not more than 2)
example 
  - base/backend-specialist-base.md
  - Practices/testing-practices.md

Add these files to the field: corporateInstructionFiles
you may ask questions
Then do this with less noise in the context window
```

---

```sh
Now copy the content of each of these Instruction files: 
corporateInstructionFiles: for example:
  - base/backend-specialist-base.md
  - Standards/typescript-standards.md

To the bottom of the detailedDescription: field
add two emty lines between each block of text
Since this is a very big task update one chapter at a time
and make its status: COMPLETE
Then Look for the next chapter that is not Status:COMPLETE
at the completion of every third chapter prompt user to continue
Then do this with less noise in the context window
```

---

```sh
I want to create a prompt to generate all subagents based on the the categories in file:
add-categories.md
the should only be done where the Status is not Status:COMPLETE
You will only be allowed to change the Status field in file: add-categories.md and make it COMPLETE each time an appropriate SubAgent is created

In file add-categories.md these is a field: corporateInstructionFiles there are one or more references to instruction files for example:
  - base/backend-specialist-base.md
  - Standards/typescript-standards.md
these reference files in the .claude/instructions/ folder
we are currently in the .claude/agent-maker-wizard folder

When you create a SubTask you are to use the  following content:
1. the values in the detailedDescription: field in file: add-categories.md
2. the content of the files referenced by the field:  corporateInstructionFiles:  in file: add-categories.md
what else do you need to create this prompt?
```

---
## Create your prompt under this

```sh
Read the file .claude/agent-maker-wizard/add-categories.md

For each category that does not have Status: COMPLETE, create a subagent file in .claude/agents/ named after the id field with a .md extension.

The file starts with a frontmatter header block containing:
name from the id field
description from the shortDescription field
model from the defaultModel field
tools from the suggestedTools field

The body of the file has one chapter for each piece of content.
The first chapter is called Description and contains the detailedDescription text.
Each file listed under corporateInstructionFiles becomes its own chapter, named after its file path.
Read each of those files from .claude/instructions/ and place their content under the matching chapter.
Adjust the heading levels inside those files so they nest correctly under their chapter heading.

Once the agent file is written, update add-categories.md and change only the Status field of that category to COMPLETE.
You may not change anything else in add-categories.md.

Work through all non-COMPLETE categories in order, one at a time.updating this file every time
Then do this with less noise in the context window
```

```sh
I am using this to create an effective prompt: in document: MyPrompts.md
under chapter: ## Claude recomended prompt

based on project requirements: ProjectRequirements.md
We need these requirements to be be analysed and Tasks and Phases created in file:TasksAndPhases.md

we then need the appropriate SubAgents identified and chosen  from our Agents
to build this project
advise as to what you need to create a prompt we can use to create the subagents and orchistrator subagent to build this  project
You are only to give advice now
You are authorized to read files 
You are not to write to files

folder structure: frontend/ backend/
invoke task-breakdown-expert → populate TasksAndPhases.md → then hand off to project-orchestrator to get project built with parallel processing at that time
there should be sample data created by SubAgent and tested

only write an effective prompt now
Then do this with less noise in the context window
```
## Claude recomended prompt

```sh
Read ProjectRequirements.md. Create TasksAndPhases.md if it does not exist.

**Step 1 — Task Breakdown** (sequential — output feeds all phases)
Spawn subagent subagent_type: task-breakdown-expert. Wait for completion before proceeding.
- Analyse ProjectRequirements.md
- Populate TasksAndPhases.md: numbered phases, actionable tasks, owning subagent, dependencies

**Step 2 — Orchestrated Build**
Spawn subagent subagent_type: project-orchestrator. Folder layout: backend/  frontend/  contracts/

Phase 1 — Contract (sequential — unblocks all parallel phases):
Spawn subagent subagent_type: openapi-contract-author. Wait for completion before Phase 2.
- Write contracts/openapi.yaml covering all endpoints in ProjectRequirements.md §API Requirements
- This file is the shared source of truth for every downstream subagent

Phase 2 — PARALLEL: emit a single message containing three simultaneous Agent tool calls.
Do NOT wait for one subagent to finish before starting another.

  Subagent A  subagent_type: sqlalchemy-expert-developer → backend/
    - SQLite + SQLAlchemy ORM: Products, Categories, Inventory (schema per §Database Schema)
    - Seed: ≥3 categories, ≥10 products (Pocket Knives / Daggers / Swords, Damascus & Tempered Steel), inventory row per product
    - ZAR pricing (R prefix, 2 dp)

  Subagent B  subagent_type: python-fastapi-expert → backend/
    - FastAPI wired to Subagent A's DB; all endpoints from contracts/openapi.yaml
    - CORS localhost:4200; Swagger auto-docs; validation per §Validation Rules; errors per §Error Handling

  Subagent C  subagent_type: angular-expert-developer → frontend/
    - Storefront: product listing + category filter, product detail, cart, checkout (name + email), mock success page
    - Admin /admin: product CRUD, inventory update, category CRUD (no auth)
    - Currency "R 1,299.99"; placeholder image fallback; API base http://localhost:8000

Phase 3 — PARALLEL: emit a single message containing three simultaneous Agent tool calls.
Do NOT wait for one subagent to finish before starting another.

  Subagent D  subagent_type: python-pytest-expert → backend/ (all endpoints, validation, error responses)
  Subagent E  subagent_type: angular-expert-tester → frontend/ (cart logic, checkout form, category filtering)
  Subagent F  subagent_type: senior-business-analyst → validate Swagger docs against contracts/openapi.yaml

Constraints: SQLite only · no auth · guest checkout · mock payment · no scope beyond ProjectRequirements.md
Then do this with less noise in the context window
```
