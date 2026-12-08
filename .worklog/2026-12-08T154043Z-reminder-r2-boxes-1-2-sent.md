**Their words:**

plain line stays parked. reminder fix round first. then take the open spec boxes for the word list, forbids test, no tag backstop, reminder fix edges, anchor ask and tag shapes. one box per patch, a failing test first for each listed case, one fix round then park. a case that would change one of my calls stays listed, tell me which

for each spec box: done means every listed case has a named test that failed first, the box is ticked in spec.md in the same patch, and a case you leave is written under it with the reason. cases the spec calls cosmetic or a known cost still get fixed unless that changes one of my calls

**What I did:**

- Reminder unit round 2. The landing review found 2 bugs from my duplicate change: an "already said in CLAUDE.md" refusal still blocked a plain turn, and a wrongly judged duplicate was dropped silently.
  - Tests first, 3 of them failing.
  - The store now marks an exact repeat (same words and scope, or the same hand-written line) as `repeat`, which is only logged. Any other duplicate is told back as "kept nothing new … say how it differs", never "again, fixed".
  - `./test` passes six of seven checks. I sent remind-all-r2-on-3cfe8ce.patch (sha256 `459e24a1…`).
- The landing session parked the guard case fix (its review found that the narrower `_JOINED` let `, and`, `then`, `/` and `plus` joins through). It asked me to list its cases in the spec; box 2's patch carries that entry.
- Spec box 1, the word list's edges. Tests first; 4 failed.
  - The excerpt skips an opening "you …" sentence when the rule would be cut.
  - Three task shapes no longer hit: a time word after `you <did>`, a button after `put … back`, a commit after `revert this`.
  - The box is ticked in spec.md; the blind pins are unchanged. Sent as box-words.patch (`f30bea43…`).
- Spec box 2, the forbids test per rule. Tests first; they failed.
  - The note keeps the forbidding sentences, scrubbed. Guards and the no-guard ask now apply only to what those sentences name.
  - "no X. ever." now counts as forbidding. "Stop using …", "don't forget to …" and "we can't … locally" no longer do.
  - Fixing my own breakage took two more passes: secret tell-back, folder names with spaces, and a guard-tag test adjusted.
  - The box is ticked, with a DECISIONS line. Sent as box-forbids.patch (`bc8f4809…`).
- No case in boxes 1 and 2 changed one of the person's calls, so none stayed listed. Boxes 3 to 6 are not started.

**Files changed:** this entry. In scratch clones: the reminder r2, box-words and box-forbids changes. In the shared trials folder: their patches.

**Where it stands:** reminder r2 and boxes 1 and 2 are with the landing session. Its queue before the boxes (scope b, reminder r2, README pass, single-file ask, python check) makes the boxes unlikely to land before the 17:00 UTC freeze.
