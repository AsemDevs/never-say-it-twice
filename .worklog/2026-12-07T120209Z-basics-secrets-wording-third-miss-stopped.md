**Their words:** none since the last entry.

**What I did:**
- The second fix check on Basics passed the `evals/README.md` bullet and the `reviewer.md` line.
- It found two more misstatements in the README's Secrets section, both by tracing `scrub.py`:
  - a value after a two-character operator (`:=`, `==`, `=>`) is kept, though the README says it is dropped;
  - a passphrase loses only its first word, not the whole phrase.
- It also listed four nits:
  - names joined with `-` (`X-Api-Key`);
  - a token used as a URL's user alone;
  - the commonest false positive (`tokenizer:`);
  - the dated probe row about the push ask rule.
- This is the third round on the same README section, so I stopped, as CLAUDE.md says, and made no edits.
- My report to the person proposes a different approach: Basics' README states categories with no exact promises. The exact wording is written once the hardening patch fixes the code, with each claim pinned by a test. The two code gaps, the two-character operators and the passphrase, also go to the hardening session.

**Files changed:** none

**Where it stands:** blocked: waiting for the person's call on how the README's Secrets section is handled.
