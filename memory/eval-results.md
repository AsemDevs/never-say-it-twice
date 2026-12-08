# Eval results

- The scored record is the final set on `6f7dbd6`: README.md, "How it was tested", sums up the counts and the cause of each fail; `evals/README.md` has the same counts with run ids and times. The run folders (`evals/results/`) are not committed; one public record per scored 8 Dec run is, in `evals/graded/` (`evals/README.md`, "Committed results").
- 3 Sonnet plugin runs per variant; a variant passes when 2 of its first 3 valid runs pass. Every scored variant passed.
- Job 3 scope c: 7 of 12 on `6f7dbd6`, against 11 of 12 on `6e73aa8`, the commit before the reminder went out on every message. All 5 fails wrote no tag. This points at that change but isn't proven, and the person left the change as landed.
- Haiku runs are a smoke check, reported apart and never scored.
- The rules for a run, and the ask-first rule, are in `evals/CLAUDE.md`.
