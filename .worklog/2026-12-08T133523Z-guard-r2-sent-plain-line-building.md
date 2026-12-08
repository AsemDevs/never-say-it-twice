**Their words:**

yes plain line scenario. yes screen run. the line shows the rule as stored, never my raw words

**What I did:**

- Slice 3's landing review sent guard-forms back with two bugs:
  - an absolute project path kept as a glob that matches nothing;
  - lists with other joiners or other tools kept as one dead pattern.

  Tests came first (12 failures, 3 errors), then the fix. My fix-check stand-in found nothing open, with three notes, which I wrote into DECISIONS.md as known limits along with the earlier ones. I didn't do a further round, because the list shape had come back twice.
- Proof on a fresh clone of `a6ab55b`: `./test` passes six of seven checks, and `./check` has no FAIL. I sent guard-forms-r2-on-a6ab55b.patch (sha256 `1e63150e…`) to slice 3, asking it to bring anything more to me, not to a new round.
- Plain line, tests first in a new clone; 8 of 9 failed on main, and the no-change test passed, as it should.
  - The hooks now add a `systemMessage` line each time a rule is kept, ended or turned down. It shows the rule as stored, and "you said it ended" in place of the person's words.
  - The store records each end.
  - The SessionStart note now tells Claude when an ended rule's file went with it, and to say nothing about it.
- Existing tests that expected silence or a `reason` broke (27). I updated their helpers so "quiet" means nothing reaches Claude. The full suite is rerunning.

**Files changed:** this entry. In scratch clones: guards.py, test_plugin_guards.py and DECISIONS.md (guard-forms); main.py, store.py and four test files (plain line). In the shared trials folder: guard-forms r2 patch and README.

**Where it stands:** not finished. Waiting for the plain-line suite, then its review and the screen run. Guard-forms r2 is with slice 3.
