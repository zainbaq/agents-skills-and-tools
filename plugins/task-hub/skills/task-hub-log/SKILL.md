---
name: task-hub-log
description: "Logs the action items a chat leaves the user with as tasks in their Asana task hub, and marks hub tasks complete when the user says they finished them. Use when a chat outside excluded work ends with clear next steps, or on requests such as log tasks, wrap up, add that to my tasks, or what's next."
---

# Task hub log

**Rules that always hold:**

- Never log anything from a workstream the hub brief lists as excluded, such as an employer's or a client's work. In a chat about excluded work, do not run this skill at all. Ask only when it is unclear whether an item is excluded.
- Write only in the hub project. Never open a project the brief lists as off limits. Never create a project or a section.
- Never delete, rename or move a task. Complete a task only when the user said plainly that they finished it, never on a guess.
- Never put secrets, credentials or confidential client details in a task name or its notes.
- This skill only writes to Asana. It never creates calendar events: the hub-planner skill does that.
- Add at most 6 tasks from one chat.

The user keeps their tasks in one Asana project, the hub. The hub-planner skill reads that project and puts time blocks on the calendar. This skill is how tasks that come up in a chat get into the hub. It is the chat-side twin of the tasks-sync skill, which does the same job for code repositories.

## Inputs

- **Hub brief** (required): the user's filled-in copy of [references/hub-brief.example.md](references/hub-brief.example.md), given as a file path or already present in the conversation or project instructions. It names the hub project, its sections, which chat subjects map to which section, and the excluded workstreams. If there is no brief, ask for one; do not guess sections.
- **The chat** (taken from the conversation): what the user now has to do, and anything they said they finished.
- **Requirements**: Asana tools that can list a section's tasks, create tasks and update tasks.

Run at most once per stopping point. Do not interrupt work in progress to log a task, and do not run when the chat produced nothing for the user to do.

Never log:

- Excluded work, as above.
- Things that are Claude's to do, not the user's.
- Vague intentions with no action ("think about pricing someday").
- Tasks that belong to a code repository: tasks-sync logs those from the repository. Add one here only when the user asks.

## Process

1. Check the Asana tools are available. If they are not, list the tasks in the chat and say plainly that nothing was logged.
2. Work out the open action items from this chat: concrete, the user's to do, and doable in one sitting. Split anything bigger into steps. Put them in the order they should be done.
3. Pick the section from the brief's table by the chat's project or subject. Anything that fits no row goes to the brief's catch-all section. If a section ID in the brief no longer works, read the project's sections and match by name.
4. List the hub tasks in that section (open, and completed in the last 14 days). Do not rely on Asana search: list the section and compare by meaning. Skip any item that is already there, open or recently completed.
5. Create one Asana task for each remaining item:
   - name: a short action, starting with a verb
   - section: from step 3
   - assignee: the current user
   - due date: only if the chat gave a real deadline
   - notes, one per line: `Source: chat`, `Chat: <project or topic>`, `Estimate: <your estimate>`, `Order: <position>` when order matters, `Urgent: yes` when it needs action within 24 hours, and `Status: blocked` plus `Blocked-by: <what it waits on>` when it cannot start yet
6. If there are more than 6 items, log the 6 that come first and count the rest.
7. If the user said they finished something that is open in the hub, mark that task complete.

Do not ask before logging. The tasks are easy to remove, and the point of the skill is that this happens without a prompt.

## Outputs

Nothing is written to disk. The result is the tasks created or completed in Asana, reported in one or two lines: what was added, completed or skipped, the section, and how many items were left out by the limit of 6. Do not paste the full task list back.
