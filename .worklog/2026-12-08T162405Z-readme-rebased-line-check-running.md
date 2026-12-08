**Their words:**

main is at 6f7dbd6 and code is on hold while the full set runs, so start the readme pass now. the extensions section names four: a rule backed by a check, a failing command turned into an instruction, a rule that follows moved code, the one time pass with its log. name only what you can show working on main. final numbers come when the set is done

after the readme patch is sent: a test showed a secret after a single dash flag is kept whole, for example keytool -storepass followed by the value, in the lesson record, the rule file and what claude is told. from your unreviewed box 3 patch take only that fix, test first, bar the 466 line check unchanged. patch to slice 3, it waits for my word

(Also, from slice 3, the landing session: main is final for code at 6f7dbd6, so rebase the README pass onto it and send it. Box 1 and boxes 2–3 are out of its order.)

**What I did:**

- I cloned main 6f7dbd6 into a scratchpad folder and three-way applied the README patch. DECISIONS.md applied cleanly; README.md had three conflicts with what landed since: the every-message reminder, the launcher's session-start line and the TMPDIR limit. I resolved them by hand.
- **Main's changes I carried into the README:**
  - job 1's step 1 now says the reminder goes on every message;
  - Known limits takes main's "Claude decides what to keep" (22 of 30) in place of the old word-list bullet;
  - the duplicate bullet now says a duplicate isn't kept and Claude is told it kept nothing new;
  - the python3 step-aside and its session-start line moved into Install.
- **Extensions:** I rewrote them to the person's four. Seven tests on main show them working, and I ran them in the clone: the check guard, the lesson's block naming the working command, the anchor and scope moves, and `nsit allow` with its `log.md` line. Moments and the wide-scope ask, now with its task option, moved into the job 3 detail section.
- **DECISIONS:**
  - secret c's call 17 is in, with its cause in the "Known limits kept here, not in the README" list;
  - keep-dash-s's §17 sentence is in, and the TMPDIR pointer is changed to that list. TMPDIR and the hanging start-up file are in that list, as a user rarely meets them;
  - the repeat exception is corrected to main's;
  - the Unknowns table, which the patch had split, is whole again.
- **The `./check` line from slice 3:** I put it after Repo layout. I took out the count "eight", because `./check` on main already flags nine entries and more will come. I checked the three kinds of match: `/Users/Shared`, `/home/u` in a test case and `eval@example.invalid`.
- Known limits stays at six bullets. Box 1 gets no README line.
- I ran the clone's `./test`. Everything passed but the git-hooks check, which a clone without `./setup` always fails.
- I started a general agent to check every README line, and the changed DECISIONS lines, against the code. It is still running, and I don't know its result.

**Files changed:** this entry. In the scratchpad clone: README.md, DECISIONS.md.

**Where it stands:** not finished. I'm waiting on the line check, then I'll send the patch to slice 3. The keytool `-storepass` fix from box 3 comes after, test first, held for the person's word.
