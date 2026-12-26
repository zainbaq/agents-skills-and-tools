# task-hub trigger evals

Each skill has six cases: three prompts that should load it and three that should not.

| Case folder | What it checks |
| --- | --- |
| `<skill>-trigger-1` to `-3` | The prompt loads the skill. Grader: `graders/skill-fired.md`. |
| `<skill>-no-trigger-1` to `-3` | The prompt does not load the skill. Grader: `graders/must-not-fire.md`. |

The first two "no trigger" prompts for each skill are near misses that belong to a sibling skill in the pod. The third is unrelated to the pod.

These cases test only whether the skill is chosen, not what it does. No case touches Asana, a calendar or email.

## Running them

Running evals makes real model calls and spends tokens. Nothing here runs automatically.

```bash
claude plugin eval plugins/task-hub --ablation none --max-cost-usd 2
```

Results are written to `evals/results/`, which is listed in `.gitignore`.

## Last run

Not run yet.
