---
name: handoff
description: >-
  Use this skill when starting a session to catch up from prior work, or when
  the user asks to save progress, prepare a handoff, or update project state for
  the next agent.
---

# Agent Handoff Workflow

Keep [`.agents/HANDOFF.md`](../../HANDOFF.md) accurate so any new agent can resume with zero prior conversation memory.

## Catching Up (Start of Session)

1. Read [`AGENTS.md`](../../../AGENTS.md) (if not already loaded) and [`.agents/HANDOFF.md`](../../HANDOFF.md).
2. Run `git status` and `git log -n 5 --oneline` to verify the actual working tree matches the handoff notes.
3. Summarize the current state and confirm the next goal with the user before making large edits.

## Saving State (End of Task or Before Switching)

1. Check if your changes or session learnings require doc updates (update only what actually changed):
   - Startup flow, invariants, file roles, or new workflow rules -> update [`AGENTS.md`](../../../AGENTS.md).
   - Routes, OCR/storage flow, auth precedence, or newly discovered gotchas -> update [`docs/ARCHITECTURE.md`](../../../docs/ARCHITECTURE.md).
   - User setup or visible features changed -> update [`README.md`](../../../README.md).
   - If the user corrected a mistake or you spotted drift between docs and code, fix the docs immediately so future sessions don't repeat the same error.
2. Update [`.agents/HANDOFF.md`](../../HANDOFF.md) with only verified facts from the current session (replacing stale entries rather than appending endlessly):
   - **Last Updated**: Date and current branch.
   - **Current Status & Recent Changes**: Bullet list of modified files, why they changed, and exact checks/tests run after the final edit.
   - **Key Architecture & Gotchas**: Any newly discovered constraints, failing tests, or uncommitted state.
   - **Active / Next Steps**: Clear checklist of what remains so a fresh agent can start immediately.
