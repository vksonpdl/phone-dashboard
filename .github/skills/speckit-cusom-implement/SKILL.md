---
name: "speckit-cusom-implement"
description: "Orchestrate /speckit-specify, /speckit-clarify, /speckit-plan, /speckit-tasks, and /speckit-implement sequentially from a feature prompt with interactive clarification handling and fail-fast error handling."
compatibility: "Requires spec-kit project structure with .specify/ directory"
metadata:
  author: "phone-dashboard"
  source: "custom/speckit-cusom-implement"
---

## User Input

```text
$ARGUMENTS
```

You **MUST** treat `$ARGUMENTS` as the raw feature prompt/description.
- If `$ARGUMENTS` is empty or whitespace-only, **ask the user to provide the feature description** and wait for their reply before starting Step 1.

## Purpose

Accept a feature prompt directly from the user and chain `/speckit-specify` → `/speckit-clarify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement` in strict sequential order, pausing for interactive clarification answers when needed and halting immediately on any stage failure.

## Pre-Flight Check

1. Confirm `.specify/` exists in the repository root.
2. If `.specify/` is missing, **halt immediately** and output the Fail-Fast Error Report.

## Five-Stage Sequential Execution Pipeline

Execute the following five stages **strictly in order**. Do **not** skip ahead or run stages in parallel.

### Step 1 — Specification (`/speckit-specify`)

1. Read and execute the complete `/speckit-specify` workflow (`.github/skills/speckit-specify/SKILL.md`), passing the user's exact feature prompt (`$ARGUMENTS`) as its input.
2. **Gate 1 (Verify Step 1 Success)**:
   - Confirm `.specify/feature.json` was updated with the new `feature_directory`.
   - Confirm `<FEATURE_DIR>/spec.md` and `<FEATURE_DIR>/checklists/requirements.md` were created without script/command errors.
   - Confirm any `before_specify` / `after_specify` extension hooks succeeded (or were skipped cleanly if none exist).
3. **Fail-Fast**: If Step 1 fails or encounters any error, **STOP immediately** — do **not** run Steps 2–5 — and output the Fail-Fast Error Report.

### Step 2 — Interactive Clarification (`/speckit-clarify`)

1. Only after Gate 1 passes, read and execute the complete `/speckit-clarify` workflow (`.github/skills/speckit-clarify/SKILL.md`) against the newly created `spec.md`.
2. **Interactive User Pause & Resolution**:
   - If `/speckit-clarify` identifies ambiguities requiring user input, present the clarification question(s) clearly following `/speckit-clarify`'s format and **pause pipeline execution** until the user answers.
   - Record and integrate every accepted answer into `spec.md` (and re-validate `checklists/requirements.md`) before advancing. Do **not** proceed to Step 3 while any clarification remains unresolved.
3. **Zero-Clarification Fast-Pass**:
   - If `/speckit-clarify` finds no critical ambiguities requiring user input, output its compact coverage summary and proceed directly to Step 3.
4. **Gate 2 (Verify Step 2 Success)**:
   - Confirm `spec.md` contains no unresolved `[NEEDS CLARIFICATION]` markers and any `before_clarify` / `after_clarify` hooks succeeded.
5. **Fail-Fast**: If Step 2 fails or encounters any error, **STOP immediately** — do **not** run Steps 3–5 — and output the Fail-Fast Error Report.

### Step 3 — Technical Planning (`/speckit-plan`)

1. Only after Gate 2 passes, read and execute the complete `/speckit-plan` workflow (`.github/skills/speckit-plan/SKILL.md`).
2. **Gate 3 (Verify Step 3 Success)**:
   - Confirm `setup-plan` completed with exit code `0`.
   - Confirm `plan.md`, `research.md`, `data-model.md`, `quickstart.md`, and `contracts/` (when applicable) were generated without unresolved `[NEEDS CLARIFICATION]` markers or Constitution Check gate failures.
   - Confirm any `before_plan` / `after_plan` extension hooks succeeded (or were skipped cleanly if none exist).
3. **Fail-Fast**: If Step 3 fails or encounters any error, **STOP immediately** — do **not** run Steps 4–5 — and output the Fail-Fast Error Report.

### Step 4 — Task Breakdown (`/speckit-tasks`)

1. Only after Gate 3 passes, read and execute the complete `/speckit-tasks` workflow (`.github/skills/speckit-tasks/SKILL.md`).
2. **Gate 4 (Verify Step 4 Success)**:
   - Confirm `setup-tasks` completed with exit code `0`.
   - Confirm `tasks.md` was generated with valid `- [ ] T00X ...` checklist items, exact file paths, and coverage for all user stories in `spec.md`.
   - Confirm any `before_tasks` / `after_tasks` extension hooks succeeded (or were skipped cleanly if none exist).
3. **Fail-Fast**: If Step 4 fails or encounters any error, **STOP immediately** — do **not** run Step 5 — and output the Fail-Fast Error Report.

### Step 5 — Implementation (`/speckit-implement`)

1. Only after Gate 4 passes, read and execute the complete `/speckit-implement` workflow (`.github/skills/speckit-implement/SKILL.md`).
2. **Gate 5 (Verify Step 5 Success)**:
   - Confirm prerequisite and checklist checks passed (or user explicitly approved proceeding if a checklist had unchecked items).
   - Confirm all tasks in `tasks.md` are completed and marked `[X]`.
   - Confirm relevant tests/verification checks pass after the final edit.
   - Confirm any `before_implement` / `after_implement` extension hooks succeeded (or were skipped cleanly if none exist).
3. **Fail-Fast**: If Step 5 fails or encounters any error, **STOP immediately** and output the Fail-Fast Error Report.

## Fail-Fast Error Handling

Whenever any stage fails, halt immediately and present:

```markdown
## Pipeline Halted — Error Report

- **Failed Step**: `<Step 1: /speckit-specify | Step 2: /speckit-clarify | Step 3: /speckit-plan | Step 4: /speckit-tasks | Step 5: /speckit-implement>`
- **Exact Error / Blocker**: <exact command failure, missing file, validation error, or test failure>
- **Skipped Steps**: <list of subsequent /speckit-* steps that were NOT executed>
- **Resolution Required**: <specific action(s) needed before re-running /speckit-cusom-implement>
```

## Complete End-to-End Execution Summary

Once all five stages (`/speckit-specify` → `/speckit-clarify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`) finish successfully, present a comprehensive final report covering:

- **Feature Prompt & Specification**: Initial user prompt, created feature branch/directory, and `spec.md` path
- **Clarifications**: Questions asked and resolved in `spec.md` (or confirmation of zero-clarification fast-pass)
- **Planning & Task Artifacts**: `plan.md`, `research.md`, `data-model.md`, `contracts/*`, `quickstart.md`, and `tasks.md` (total tasks completed `[X]`)
- **Implementation & Verification**: Summary of all code, configuration, UI, test, and documentation changes delivered during `/speckit-implement`, along with observed test/verification results
