# Working rules for this repository (from the owner)

This is the private content library (`wm-content`). The plan and the work items live in the website repository
`webmagicinformatica/wm-lms`: read its `docs/BLUEPRINT.md` (Phase 10 and "How we work") and `docs/TRACKER.md`
(every work item and what's waiting on the owner), then this repository's `README.md` (layout, tools, tests).

1. **Plan first.** Before building a phase, improve its plan in wm-lms `docs/BLUEPRINT.md` ("Improved before
   building"), bump the version, and turn it into tracker items.
2. **One tracker.** wm-lms `docs/TRACKER.md`: IDs (`P10-10`), statuses `todo` / `in_progress` / `blocked` / `done`,
   owner Claude or You, a "Waiting on you" box. **Update it before starting a task** (set `in_progress`) and when it
   ships (`done` with the PR number). New owner requests become items right away.
3. **Decisions as questions with options.** Record answers in BLUEPRINT "Decisions agreed" and as a decision row in
   the tracker.
4. **Documentation ships with the change**: this `README.md`, wm-lms `docs/HANDOFF.md` and `docs/CHANGELOG.md` when
   the way content flows changes.
5. **Tested before done**: `python3 tools/validate.py --renderer .renderer` and
   `python3 -m unittest discover -s tools/tests -t .` pass, CI is green, and a different agent reviews the work; fix
   findings and re-check.
6. **Content has to impress**: accurate, current, calm and plain English, consistent with the rest of the library.
7. **Multi-agent builds with model routing** (owner approved 29 Nov): parallel streams, a different agent reviews
   finished work; stronger models for architecture, security and writing, lighter ones for mechanical sweeps.
8. **Work autonomously, phase by phase.** Owner-only items go to "Waiting on you" and work continues around them.
9. **Ship**: feature branch → PR → merge. The owner has authorised merging without asking each time, unless a task
   says to wait for a review.
10. **Only build what is sold now**: self-paced courses, mock tests and Premium Career. No content for live classes,
    classrooms or events unless asked.
11. **Reuse before writing**: a new course is mostly a list of existing keys; write only the lessons that are missing,
    and never change a key a course already uses.
12. Never put secrets in files, commits or chat (the Anthropic key is only the `ANTHROPIC_API_KEY` environment
    variable or Actions secret). No LMS hostnames or tokens in content; the public site URL is fine.
