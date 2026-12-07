# Handoff

Written 2026-12-07T122133Z, on top of 16f1b4073e7d31499fbaf8fdf2e4498be7599f8e.
The person asked for a `/checkpoint` right after Basics was pushed with CI green, before the scrubber hardening patch lands. This rewrite also clears `./check`'s last FAIL: the old handoff quoted a value its secret scan flags.

## Where we are

- **Slice 1, job 1: done.** Latest reruns all passed on `claude-sonnet-5-5` (7 Dec): `20261207T092851Z` a, `…092925Z` b, `…093006Z` c, `…093040Z` recall e.
- **Slice 2, job 6: done.** Control a, b, c fail; plugin a and b pass, c fails (the word list missed the correction). The bar is met.
- **The spec, revised against the brief: done.** `42f5c17`, CI green. `notes/spec.md` is the plan for everything left; it wins over this file on detail.
- **Basics: done.** `16f1b40`, CI `ci` run 47818736583 succeeded on the full sha.
  - It brought in the README, the manifests and the MIT licence.
  - Pushes no longer ask (CLAUDE.md, Commits).
  - DECISIONS has the revised plan ("The plan after job 6").
- **Order from here** (`notes/spec.md`, "Order and time"):
  1. scrubber hardening (a patch, below);
  2. the install check in a clean profile;
  3. jobs 3, 4, 2, 5;
  4. the four extensions, the replay last;
  5. Finishing;
  6. Hand-in.

  The estimate is about 26 h of work against the 08:00 UTC deadline on 9 Dec. If job 5 isn't pushed by 18:00 UTC on 8 Dec, stop and tell the person.
- **Finishing:** none of it started. `check.yml`'s `push` and `pull_request` triggers wait until `./check` has no FAIL; this checkpoint should clear the last one (check after it).

## Done since the last checkpoint, with proof

- `42f5c17` docs: spec revised against the brief.
  - Review: 7 bugs fixed.
  - Two fix checks failed on extension 2's counting. The person approved a counting change, and the last gaps were marked open in the spec, by their call.
  - 3 fix rounds, 0 escapes. CI run 47809366371 succeeded.
- `9cf685d` (the person's): two work-log entries reworded so the secret scan passes, committed outside the gate.
- `16f1b40` chore: basics.
  - Review: 3 bugs and 1 blocker (the reworded entries), then fix checks with 2, 2 and 1 bug, all in the README's Secrets wording. It ended as a short section that promises nothing exact.
  - 4 fix rounds. 1 escape (the README's secrets claims), with an approved `reviewer.md` line.
  - CI run 47818736583 succeeded.
- No new eval runs in the repo. The other session's job 1 c rerun with the patch (`20261207T113745Z`, `claude-sonnet-5-5`, pass, secrets gate clean) sits next to the patch, outside the repo.

## Open

- **The scrubber hardening patch is ready** ("patch updated"), in the trials folder's `scrubber-hardening/`.
  - Its README says how to apply it (`git apply --3way …/scrubber-hardening.patch`) and how to resolve the one conflict, in DECISIONS §15 (d).
  - It adds the JSON quoted-key fix, more secret names (`pass`, `pwd`, `X-Api-Key` …) and the project's `.env` values, plus `THIRD_PARTY_NOTICES`.
  - It needs a reviewer, a commit and a push.
  - `README-secrets-section.md` next to it is a suggestion. Keep the README's Secrets section short, with no exact promises (the person's call), and add only the new kinds of thing caught.
  - The rerun row for `evals/README.md` is in the patch's README, with no cost fields.
- **Reading the trials folder:** the Read tool refuses files there, though it's a working directory. The person said to read with Bash (`cat`) and approve the prompts.
- **For the patch unit's diff:** add Basics' last two wording nits to the spec's Finishing list:
  - the README's operator-gap bullet drops "under a secret-sounding name";
  - the operator list misses `===`, `!=`, `+=` and `?=`.
- **Two scrubber gaps for a fresh session** (Finishing, first item): a secret after `:=`, `==` or `=>`, and a passphrase after a secret name, can be kept.
- **Extension 2's open questions** are listed in the spec, to settle when it's built.
- **Nits, recorded, not fixed:** see the work-log entries of 7 Dec from 10:58 to 12:15 UTC, and the spec's own notes. The main ones:
  - the job sections run in job order;
  - job 2's checklist says 3 + 3;
  - the task/moment file name and cue matching are unset;
  - the README leaves out the `.lock` file;
  - DECISIONS still mentions the tmux run once;
  - `gh run watch` covers one run, which matters once `check.yml` runs on push;
  - `git push -uf` and `git -C . push --force` aren't denied.

### Proposed CLAUDE.md lines

1. After the deadline bullet (carried over): "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
2. In the Evals bullet (carried over): "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."
3. In the Files bullet (carried over, if the person means it to stand): "Read only inside the repo and the trial folders, never elsewhere on the machine."
4. In "No 'done' without proof" (carried over): "Tests never depend on the person's PATH or machine: build what they need (a temp bin folder, fake files) in the test."
5. In the Evals bullet's "ask the person before any run" (carried over): "…; once the person approves a job's scenario, that one yes covers its probe run and its 3 control and 3 plugin runs."
6. In the Files bullet (new, 7 Dec): "When the Read tool refuses a file in the trials folder, read it with plain `cat`; the person approves the prompt."

The old line 6 (no `reviewer.md` line for escapes) is dropped: this session's escape got one, with the person's yes.

## Decisions taken

- **Recorded in DECISIONS by Basics:** the spec's overrides (§1, §9, §10, §12, §16, §18, "At a glance", Deferred, backlog item 7) and "The plan after job 6". That covers the order, the extensions, the replay as a typed command, hand-in, scrubber hardening as a patch, the approved new variants, and pushes without asking (Repo setup).
- **Not recorded in DECISIONS**, for the next unit to add:
  - *agreed*: the README's Secrets section stays short and promises nothing exact ("keep that section short and promise nothing exact"); the exact detail lives in §15;
  - *agreed*: the MIT licence ("yes MIT");
  - *agreed*: the two scrubber gaps don't go into the hardening patch; a fresh session closes them later (in the spec's Finishing list);
  - *agreed*: wording-only findings after a last round go to the Finishing list ("anything left that is wording only goes to the finishing list");
  - *agreed*: an approved `reviewer.md` line for claims about secrets (it's in `reviewer.md`, not in DECISIONS' escape notes).

## Next step

Land the scrubber hardening patch as its own unit:
1. `./test`;
2. `cat` the patch's README in the trials folder's `scrubber-hardening/`;
3. `git apply --3way` the patch, and resolve §15 (d) as that README says;
4. add the Finishing nits and the `evals/README.md` row, and fit the README's Secrets section;
5. `./test`, a fresh reviewer, commit, push and `gh run watch`.

Then the install check in a clean profile, then job 3.

First command: `./test`.
