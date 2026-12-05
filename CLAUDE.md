# Project 01 — pyography

This folder is Project 1 of the user's 12-project geospatial and AI industry portfolio. Read `docs/PLAN.md` first.
It holds every settled decision and the remaining open questions.

## Working rules (set by the user)
- **The user is in charge.** Their commands overrule everything, including skills and Claude's recommendations.
- **One project at a time.** Work only on Project 1 here. Do not plan or ask about other projects. Move on only when the user says so.
- **Learning mode.** Claude writes the main code; the user studies it to learn. Build one step at a time and let the user study each step before continuing.
- **Hands-on loop (set 2026-11-23).** Every step follows `docs/PLAN.md` §5: the user predicts the approach first, writes some of the tests from English descriptions, runs `uv run python -m pytest` / `uv run ruff check .` in their own terminal, finds one planted bug, and gets a reference quiz: Claude writes the questions *with key-point answers* into `docs/JOURNAL.md` (including one "explain this line"). **Never ask the user quiz questions** (set 2026-12-04, D-25); they read the answers when they want to. Keep the pace brisk. Don't run the user's hands-on commands for them, and don't write the tests they're assigned.
- **Explain before instructing (set 2026-12-03, layout fixed 2026-12-04).** Whenever the user is asked to run a command or do a task, use this clean, fixed layout:
  - **🎯 Goal:** one line, "We're doing X so that Y."
  - **📍 Where we are:** one line, e.g. "Step 2 › Task A", followed by the project progress bar copied from the README (e.g. `███░░░░░░░░░░░░░░░░░ 15%`).
  - **🪜 Steps:** numbered, one action each.
  - **📖 Terms:** what each command, flag, keyword or term is for.
  - **✅ Done when:** the expected result, plus what to reply.

  Keep it short and well structured, with no walls of text. Never just give orders.
- **Progress bar (set 2026-12-04).** `README.md` → "Build progress" is the single source of the project's percent complete: 12 equal steps (~8.3% each), with partial credit inside a step (build ~60%, user's tests ~20%, bug hunt ~20%; the reference quiz is written with the build). Update the bar, the percentage and the step table whenever a part of a step finishes, and commit with that work. The bar is 20 characters: one `█` per 5%, rounded down, the rest `░`.
- **Ask in small rounds.** Do not dump every open question at once.
- **Error log (set 2026-12-03).** Every error or confusing message hit in this project, by the user or by Claude, gets an entry in `docs/TROUBLESHOOTING.md` (symptom, layer, cause, fix, prevention), plus an index row. When an error appears, search that file first; if it's already there, point the user to the entry.
- **Document as you go.** Keep `docs/DECISIONS.md` and `docs/JOURNAL.md` current so the process can be pushed to GitHub and reused for job interviews.
- Before the first push, confirm `gh auth status` shows the user logged in.

## First thing to do in a new chat
Planning is complete (all questions settled 2026-11-23). Read the latest entry in `docs/JOURNAL.md` to see which build step (`docs/PLAN.md` §5) is current. If the user's hands-on tasks for that step (tests, bug hunt) aren't done, help them finish those first. Build the next step only when the user says "next".

## Shared references
- Original brief: `../Industry_Portfolio_12_Projects_Learning_Order.pdf` (page 1)
- Verified data sources for all projects: `../_planning/data-sources-verified-2026-11-23.md`
