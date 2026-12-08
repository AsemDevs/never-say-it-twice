# Handoff

Written 2026-12-08T112558Z, on top of 70165b5510419c0dc6d53b9fc7d8cd5fbd4a06df.
Rewritten by hand at the person's request, not by `/checkpoint`: the 7 Dec snapshot said job 3 was in progress and jobs 2 and 5 not started, which stopped being true.

## Where we are

- **All six jobs are built** in `solution/`, with unit tests (`./test`) and evals. Not built: the four extensions and the "kept: …" receipt (DECISIONS.md, line 3).
- **The final eval set** ran on `5b5008d`. Its results per job, with the cause of each fail, are in the README ("How it was tested"). Fixes since then landed with their own runs (work log, 8 Dec).
- **The person's interactive run** is done (8 Dec, on a real project).
- **Known limits** are in the README's Known limits; the final set's other fails are in its results. Of those fails, three runs stay known limits (the person, 8 Dec): job 3 scope d runs 3 and 6 (a task rule kept for every file), and job 2 expiry c run 1 (a rule kept for one file when its work moved to a file beside it).

## Open

- **Waiting to land:** the spec's checklist brought up to date; every `<nsit` tag told back when it can't be kept ("No nsit tag is unseen"), in another session's review.
- **Waiting on the person:** the file walk's time budget as its only limit, and folder names with spaces (their calls to confirm); shell writes checked against a path guard (job 6), stopped after its landing review found bypasses and wrong blocks.
- **Finishing** (`notes/spec.md`): the items that protect a scored job, the notes from reviews, test comments, eval results in the repo, the validator and security review, the standing calls.
- **Nine proposed `CLAUDE.md` lines** from 7 Dec, still waiting on the person: their text is in this file's 7 Dec version, `git show be6ffee:notes/handoff.md`, under "Proposed CLAUDE.md lines".

## Next step

Land the queue, work the Finishing list in order, then Hand-in (`notes/spec.md`). Deadline: Wed 9 Dec, 08:00 UTC.
