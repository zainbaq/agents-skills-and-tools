# Scheduled task for the hub planner

The hub-planner skill is written to run unattended. This file is the prompt and settings for the scheduled task that runs it. Keep your filled-in copy out of public repositories, because the prompt carries your hub brief.

## Settings

| Setting | Value |
| --- | --- |
| Name | PA planner |
| Schedule | Every two hours while you are awake. As a cron line with a time zone, for example: `CRON_TZ=<your time zone> 47 9,11,13,15,17,19,21 * * *` |
| Plugins | This pod (`task-hub`), so the run can load the hub-planner skill |
| Connectors | Asana, a calendar, and email (read access is enough for email) |
| Permission mode | One that does not stop to ask, since nobody is watching |
| Notifications | Push on, email off |

Pick minutes away from the top of the hour. Move the hours whenever your time zone or waking hours change, and update the brief's "Location and hours" table at the same time. Keep the brief's "hours between runs" equal to the gap in this schedule: the once-a-day and once-a-week steps rely on it.

## Prompt

Paste this as the task's prompt, with your filled-in hub brief in place of the last line.

```text
You are my personal assistant on an unattended run. Load the hub-planner skill from the
task-hub plugin and follow it exactly, from step 1 to step 8. Load connector and memory
tools with tool search if they are deferred. Nobody is watching: do not ask questions,
make the most reasonable call, and list anything uncertain in the report.

My hub brief follows. It is the only source for names, IDs, calendars, hours and limits.

<paste your filled-in hub brief here>
```

## Changing the planner

- A change to how the planner works (steps, block format, limits that apply to everyone) goes in the skill, in this repository, and reaches the scheduled task when the plugin updates.
- A change to your own facts (a new workstream, new hours, a new standing item) goes in your hub brief, inside the task's prompt.
