**Their words:**

colon: clear values only

**What I did:**

- **Colon unit** ("clear values only"), built in a fresh scratchpad clone on 0e41a34, tests first.
  - New `scrub._drop_clear_values` cuts a word after password, passphrase, pass/pw/pwd, token, key or secret (also at a name's end) and a link, only when it is clearly a secret. Plain words and passphrases stay.
  - Measured on four blind sets of value and ordinary lines, each written by a general-purpose agent that never saw the pass. Set 4 was fresh for this unit (sha-256 2c0b2f2e1d587f4069513d1dd9759a3a2b53e993555b680bd5cf28841803d769), and the colon set was never opened before.
  - Before fixing causes, set 4 showed 1 clear value kept and 1 line changed. After: 0 and 0 on all four, except two listed values in set 2 (`avocado-toast-19`, `whsec-local-1234`).
  - The colon set also shows main's existing `name: value` pass cutting 31 of its 80 ordinary lines, mostly code. That's not this unit; I'll tell the person.
  - Clone ./test passes except the clone's git-hooks check. Started a general-purpose review.
- **Shell check.** It landed as 1cfee9c, CI green, per slice 3. Slice 3 passed on two notes for the person: one big folder can make every guard's check skip and slow each Bash call; and `.claude` named by one guard lets `**/*.json` see the plugin's own state file.
- **Said line r3.**
  - Slice 3 said the person asked it for "third round said line" to fix the excerpt-only bug.
  - I made the prompt note keep `mentions_secret`, judged on the whole prompt, and used it in the said line and the end why. Tests first.
  - Sent said-line-r3.patch, sha-256 91dfb35907860e20d59a07fc34c3a54b3f2a15d606be1f2d932672e7dd3a470b, base 1cfee9c. Slice 3 says ./test passes there and its fix check is running.

**Files changed:** this entry only in this checkout. In clones: scrub.py, store.py, main.py, DECISIONS.md, README.md and tests.

**Where it stands:**
- The colon unit waits for its review.
- Said line r3 is in slice 3's fix check.
- Open for the person: slice 3's notes on the shell check and the said line, and main's `name: value` pass cutting code lines.
