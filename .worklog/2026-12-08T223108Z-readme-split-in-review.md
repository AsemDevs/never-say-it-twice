**Their words:** after your current patch, one more docs unit: the readme is 250 lines, make it under 130. move the whole how it works in detail section to docs/how-it-works.md and link it from the readme in one line. keep in the readme: intro, install, example, the six jobs, extensions, what it writes and where, secrets, network and model calls, known limits, a short how it was tested, video, layout, licence. one or two plain sentences per point, no repeated explanations. fix every link and anchor that pointed into the moved section, in decisions and elsewhere. keep every claim true to the code. patch and sha to slice 3

**What I did:**
- Built on the combined scratch clone: slice 3's staged batch 3 plus my README trim (sent, not landed), folded into the clone's index as the base. So this patch applies after the trim.
- Moved "How it works, in detail" whole to `docs/how-it-works.md`, with headings promoted. I restated its "Moved: see … above" line, since "above" no longer holds. I also moved there the full "What it writes" tables and the full secrets and local-calls text, so nothing a user needs is lost.
- Cut the README to 128 lines (from 253): one or two sentences per point, the results table turned into two sentences that keep every count and the cause of each fail. One line under the six jobs links the new doc, and a clause in the writes section links its full table. I narrowed two condensed sentences I'd made too wide: `.env` values, and what the plugin never writes.
- Fixed the references into the moved or reshaped text: DECISIONS (job 6's claim), `notes/spec.md` (the "backstop line"), `evals/README.md` and `memory/eval-results.md` ("the table"), and one test comment in `tests/test_plugin_guards.py`. That comment edit is a comment only, no code.
- The clone's `./test` and a fresh reviewer are running.

**Files changed:** in the combined scratch clone: `README.md`, `docs/how-it-works.md` (new), `DECISIONS.md`, `notes/spec.md`, `evals/README.md`, `memory/eval-results.md`, `tests/test_plugin_guards.py`. In this checkout: this entry.

**Where it stands:** not finished: waiting on the review and `./test`, then the patch and sha go to slice 3, to land after the README trim.
