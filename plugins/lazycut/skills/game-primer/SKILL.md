---
name: game-primer
description: "Researches a game and writes a video event primer: the game facts, the combat and non-combat events to look for in footage, where the HUD sits, and the rules for honest titles, in one file the other video skills read. Use when footage of a new game is about to be analysed, when a game primer or event list is wanted for a game, or when the video skills keep misreading what happens in a game's footage."
---

# Game primer

**Rules that always hold:**

- Research the game fresh with web search every time. Never fill in names, mechanics, or numbers from memory. Games are patched and wikis change.
- Every fact in the primer comes from a source you opened, and the primer lists those sources. Skip thin AI-written guide sites.
- When sources disagree (a boss total, a difficulty name, a payout), record the disagreement and tell the skills not to state the figure. Do not pick one.
- Screen positions come only from a frame of the creator's own footage. Without one, list every HUD position under "Confirm" and leave it unfilled.
- The primer describes the game, not the channel. No channel names, handles, or run-quality claims go in it.
- Run-quality rules are fixed: the primer never authorises No Hit, No Damage, First Try, or a count without the creator's confirmation.

Write one reference file per game so that video-analyst, clip-finder, voiceover-script, and post-package all read the same account of what the game looks like on screen. A primer turns "a flash, then the enemy staggers" into a named event the skills can report and title correctly.

## Inputs

- **Game name** (required): for example "Phantom Blade Zero". If the name is ambiguous or may be misspelled, search before writing and say what was corrected.
- **Output path** (required from a caller; default `lazycut-out/primers/<game-name-in-kebab-case>.md` in the working directory).
- **Sample frames or a video path** (optional): one or more of the creator's own frames, or a video to sample with `../video-analyst/scripts/analyze.py`. Used only to fill in HUD positions.
- **Existing primer path** (optional): a primer to update after a patch or after the creator answers the confirm list.
- **Creator notes** (optional): platform, difficulty recorded on, anything the creator already knows about how the game reads on screen.
- **Requirements**: web search and web fetch. Python 3 and `ffmpeg` only when sampling frames from a video.

## Process

1. **Identify the game.** Confirm the canonical title, developer, platforms, release state, and whether it is single-player. Note early-access or pre-release status, since facts move fastest there.
2. **Research the core loop.** What does one encounter look like from start to finish? Name the resources on screen (health, stamina or its equivalent, special meters) and what spends and refills each.
3. **List the events worth detecting.** For each event give its in-game name, the visible cue (colour of a flash, a prompt, a bar change, an animation), and what it means for a clip. Sort into:
   - Combat or core-action events (parry, dodge, special move, heal, hit taken, phase change, kill, death and retry).
   - Non-combat events (checkpoint, stealth, cutscene, loot, travel).
   For open-world or story games, replace the combat list with the events that carry a clip: mission start and end, payouts, wanted or alert states, failure screens.
4. **Mark each event's clip value.** Say which are highlight moments, which are mistake beats, which are cut points for long-form, and which to avoid in short-form.
5. **Record what qualifies a claim.** List the events that would make a "clean run" title false (heals, hits, retries from a checkpoint) and how each shows on screen.
6. **HUD anchors.** With a sample frame, give each element's position in plain terms (bottom-left, top-centre) and, where it helps the analyst zoom, in source pixels. Without one, list every position under "Confirm".
7. **Genre and tags.** State the game's real genre and the genre labels that are wrong for it, so titles and tags stay honest. List mechanic terms that are safe to tag.
8. **Rules for skills.** Close with the short list of rules that follow from this game: what to report only as an estimate, what never to state without confirmation, and where names must be read from.
9. **Confirm list.** End with the questions only the creator can answer (HUD positions, difficulty, anything the sources hinted at but did not settle). Keep it to five or fewer.

Use the layout in [references/game-primer.example.md](references/game-primer.example.md). Keep the primer under two pages: one line per event, no prose paragraphs.

When updating an existing primer, change only what the new research or the creator's answers support, and say what changed.

## Outputs

One Markdown file at the output path. Report the path back, then give in the reply:

- The primer itself.
- Any place the sources disagreed and what the primer tells the skills to do about it.
- The confirm list, as questions for the creator.

Pass the primer's path as the **Game primer path** input to video-analyst, clip-finder, clip-batch-planner, and post-package.

## Notes

- A primer is a working file for one creator's footage. Keep it with the footage, not inside the installed pod.
- Re-run the skill after a major patch or expansion; note the date researched at the top of the file.
