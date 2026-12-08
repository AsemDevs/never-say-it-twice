**Their words:**

the plain password unit gets this one last round. if its check finds one ordinary sentence cut, park it and start preparing the readme

**What I did:**

- **Colon unit, fix round 1** (the last, per the person). The review (a general-purpose agent) had found ordinary text cut: markdown, emails, curve and tokenizer names, `1Password`, `md5(salt`, CVE ids after "bypass". It had also found clear secrets kept after longer phrases.
  - My first tightening kept 32 clear values in the blind sets. I turned the rule round: a word mixing letters and digits, or holding a symbol inside it, goes unless it has a name's shape. After key, token or secret it also needs two mixed parts, three digit runs, a made-up looking part, or a symbol with a digit.
  - "pass/pw/pwd" count only on their own or after `_`. The noun phrase and "set … to" read longer phrases, and cuts are joined once (they were quadratic).
  - All four blind sets: no ordinary line changed, and six clear values kept and listed (word-number values after token or secret, plain words with `!` after password).
  - Clone ./test passes except the clone's git-hooks check.
  - The last check (a general-purpose agent) is running. One ordinary sentence cut parks the unit.
- **Said line r3** landed as 3cfe8ce (per slice 3: fix check clean, CI green).
- **README pass, prepared** in a scratchpad clone on 3cfe8ce from the old draft patch.
  - Resolved its three conflicts. Main's newer facts are merged into "How it works": the shell write, the env-load shape, the walk budget, folder names with spaces, the said line. The data-folder table gains the shell listing file and the mention flag.
  - Known limits cut to six user-facing lines, per the person's call. The rest moved to a DECISIONS list.
  - Test numbers and the video link stay "to come".
  - Clone ./test passes except the clone's git-hooks check; ./check has no FAIL (README 208 lines).
  - Saved as readme-pass.patch in the reminder-fix folder.

**Files changed:** this entry only in this checkout. In clones: scrub.py, tests and DECISIONS (colon); README.md and DECISIONS.md (readme).

**Where it stands:** waiting for the colon unit's last check. Then the colon unit goes to slice 3 or is parked, and the README goes to slice 3 after it. The README's line on secrets said in words depends on whether colon lands.
