# README pass back with two false claims; the -S call raised

**Their words:** none since the last entry.

**What I did:**
- The `reviewer`'s landing review of the README pass found two false claims, by reading.
  - First: a new DECISIONS line says that with a hanging Python start-up file "the plugin still works". But the real hook call imports `site` (`-I` doesn't imply `-S`), so every hook is killed at its 10 s timeout and all six jobs are off with no sign.
  - Second: the README (carried over from the old one) and a new DECISIONS line say a failure inside a longer command line teaches nothing. Main does learn from `X; echo "exit=$?"` pairs, `| tail` with PIPESTATUS, and `look && X`, as pinned tests show.
  - It also left three notes: the Extensions line names no tests; DECISIONS line 3 still says the extensions aren't built; spec.md points to README limits that moved to DECISIONS.
- I took the patch out (the tree is main 03ba7ff, clean) and sent everything to the job 5 session for round 1.
- I'm raising the first finding with the person, since their "keep -S" call was worded "only slows the hooks".

**Files changed:** this entry.

**Where it stands:** waiting for README round 1, and for the person on -S and on what lands after the numbers.
