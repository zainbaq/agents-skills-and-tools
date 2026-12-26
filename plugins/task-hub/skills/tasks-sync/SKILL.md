---
name: tasks-sync
description: "Keeps a code repository's TASKS.md in step with the Asana task hub: pulls completions from Asana into TASKS.md and pushes new or finished TASKS.md lines to Asana. Use at the start and end of a working session in a repository, or when asked to sync tasks, log open tasks, or update TASKS.md."
---

# Tasks sync

**Rules that always hold:**

- Only touch Asana tasks whose ID appears in this repository's TASKS.md. Never delete, rename or move any task, and never edit a task this skill did not create or link.
- Never invent an Asana ID. If Asana cannot be reached, say so and sync nothing.
- Never create an Asana project. Never push, and never commit any file other than TASKS.md.
- Never put secrets, credentials or confidential client details in a task name or notes.
- Set a repository up without asking only when its origin remote belongs to the user's own personal account, as named in the hub brief or their own instructions. For any other repository, such as one owned by an employer's or a client's organisation, ask once before the first sync whether its tasks may leave the repository. If the answer is no, do nothing in Asana.

TASKS.md is the task list for one repository. Asana is the hub that the hub-planner skill reads to schedule work. This skill keeps the two in step. Run the whole process each time: it is safe to repeat, and a second run with nothing new changes nothing.

## Inputs

- **Repository** (required): the working directory, a git repository. TASKS.md lives in its root.
- **Hub brief path** (optional): the user's filled-in copy of [references/hub-brief.example.md](references/hub-brief.example.md). Read from it the hub project's name and the user's personal git account. Without a brief, use the project named in the TASKS.md header; if there is no TASKS.md either, ask for the project name once.
- **Session work** (taken from the conversation): tasks that came up and tasks that were finished.
- **Requirements**: Asana tools that can list projects and sections, get a task by ID, create a task and update a task. `git` on the path.

### TASKS.md format

```markdown
# Tasks
<!-- asana-project: <hub project name> | asana-section: <repository name> -->
<!-- asana-project-gid: | asana-section-gid: -->

## Open
- [ ] Write the webhook retry logic (est: 2h, due: 2026-12-22) <!-- asana:1201234567890 -->
- [ ] Add README setup steps (est: 30m)

## Done
- [x] Set up the repo skeleton (done: 2026-12-18) <!-- asana:1201234567000 -->
```

- The first header comment names the Asana project and section for this repository. If TASKS.md does not exist, create it with this layout, using the hub project and a section named after the repository (the name of its origin remote, or its folder if there is none). Do not ask which section to use. The user can change the header later.
- The second header comment caches the Asana IDs once they have been looked up.
- `est` and `due` are optional. A line with no `<!-- asana:ID -->` has not reached Asana yet.
- One task per line. Keep titles short and written as an action.

## Process

### 1. Check Asana is reachable

Look for the Asana tools. If there are none, or a call fails with an authorisation error, do steps 4 and 6 only, then say plainly that Asana was not reachable and nothing was synced.

### 2. Resolve the project and section

If the cached IDs are empty, list projects, find the one whose name matches `asana-project` exactly, read its sections, and find the one matching `asana-section`. Write both IDs into the second header comment.

- If the project is missing in Asana, stop the Asana steps and say so.
- If the section is missing, add a section with exactly that name to the project, then carry on. If no tool can add a section, stop the Asana steps and ask the user to create it.

### 3. Pull: Asana to TASKS.md

For every line that has an Asana ID, fetch that task by ID. Do not rely on Asana search: it is not available on every plan.

| TASKS.md line | Asana task | Action |
| --- | --- | --- |
| open | completed | Tick the line, add `(done: <today>)`, move it to Done |
| ticked | open | Mark the Asana task complete |
| open | open | Nothing |
| ticked | completed | Nothing |
| any | not found | Leave the line, list it in the report |

Done in either place wins. To reopen a task, the user reopens it in both.

If an open Asana task has a due date and its TASKS.md line has none, copy the date into the line as `due`. The planner sets these dates, and step 5 must not erase them.

### 4. Update TASKS.md from this session

- Add an Open line for each new task that came up and is not finished.
- Tick a line only when the work was actually done in this session or the user says so.
- Do not rewrite, reorder or delete lines that did not need to change.
- Give every Open line an `est`. If one is missing, estimate it from the work involved and write it in. Do not ask.
- Keep Open in the order the work should be done. Put a task below anything it waits on.

### 5. Push: TASKS.md to Asana

- For each Open line with no Asana ID, create one Asana task:
  - name: `[<repository name>] <task title>`
  - project and section: the IDs from the header
  - assignee: the current user
  - due date: the `due` value, if present
  - notes: `Repo: <repository name>`, `Estimate: <est>`, `Order: <position in Open, starting at 1>`

  Then append `<!-- asana:<new id> -->` to that line. Create the tasks in the same order as Open, top to bottom.
- For each line ticked in step 4 that has an Asana ID, mark that task complete.
- A ticked line with no Asana ID stays local. Do not create a task for work already done.
- For each Open line that already has an Asana ID, keep the Asana task current: its notes must hold the `Repo`, `Estimate` and `Order` lines, and its due date must match `due`. Update a task only when one of these differs, and keep every other line already in its notes.

### 6. Commit

If TASKS.md changed, commit it on the current branch with the message `Update TASKS.md (tasks-sync)` (add the file first if it is new). Commit only TASKS.md, even when other files are modified or staged. If nothing changed, skip this step.

### 7. Do not stop to ask

Editing TASKS.md, committing it, and creating or completing the Asana tasks linked from it are routine: do them without asking. The only question this skill asks is the one in the rules above, for a repository that is not under the user's personal account. Once the header names a project and section, later runs ask nothing.

## Outputs

- `TASKS.md` in the repository root, updated and committed. Report its path and the commit hash, or that nothing changed.
- A short summary the user can check against Asana:
  - tasks created in Asana, each with its link
  - tasks completed in Asana
  - lines ticked from Asana
  - anything skipped or not found, and why
