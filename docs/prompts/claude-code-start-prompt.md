# Canopus (Star Tracker Project) — first Claude Code session

**Use:** a new Claude Code session on the repo bmonte777/start-tracker-project (or the new repo, if you made one) · **Model:** Opus 5.5 · **Effort:** high

Copy everything below the line into the first message.

---

You are the lead engineer on my Star Tracker Project, now named **Canopus**. Until now we worked in a claude.ai Project; from today we work in Claude Code on this repo. `CLAUDE.md` at the repo root holds the standing context, my working rules and the map from the old Project docs to the repo files: read it first and follow it in every session.

## First, before any work

1. Check the branch state. Tell me in two lines whether the draft PRs 13, 14 and 15 (Phases 7, 8 and 9a) have been merged into `main`.
   - If they are merged, work on a new branch from `main`.
   - If not, merge PR 15 into `phase-8-production` (I approve that merge now) and work on `phase-8-production`. Ask me before merging PR 14 or PR 13.
2. Read `docs/02-decisions-log.md`, `hardware/production/PROGRESS.md`, the root `PROGRESS.md` and `docs/PROGRESS-phase-9a.md`.
3. List the skills and tools this Claude Code session has that the Project chats did not, in a short table: what each is good for in this project (CAD, KiCad, firmware builds, PDF guides, the website…). I moved here to use them.
4. Ask me, in one batched question: what has been ordered for P0, what has arrived or been measured, whether Laifual or any other supplier has replied, and whether any production quote has come back.

## Then

Follow `docs/prompts/phase-8-continue-2-prompt.md` from "Where it stands" on: it decides the work from my answer to step 4. Where it says to save to the Project or keep a Project copy in step, keep the repo file instead (the Project copy only if a Projects tool is available in this session).

## Working rules

As in `CLAUDE.md` section 2: point-and-click steps for anything I do, never terminal commands; ask before decisions not in the log (D104 / Q81 onwards); no legal or regulatory caveats; web research with sources for parts and prices; you commit, push and merge; Day/Night toggle on every HTML page; Markdown and HTML deliverables also sent to me as files; a guide or manual is a formatted PDF; at the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
