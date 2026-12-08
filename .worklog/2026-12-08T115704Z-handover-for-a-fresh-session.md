**Their words:**

drop colon passphrases too, as a follow up unit. before you start it: write a hand over entry in the work log for a fresh session. list your open units with patch paths and shas, the readme draft and where it lives, every standing call i gave you in my words, and the next step. do not touch notes/handoff.md, slice 3 owns it

**What I did:**

I wrote this hand-over for a fresh session. Main on origin is at 365c975 (spec boxes landed). I didn't touch notes/handoff.md.

**Open units.** Patches are in the shared trials folder, in its `reminder-fix` folder. Slice 3, the other session, lands them on main. Its address is the socket named 51196 in the cc-socks folder under the system tmp folder.

| Unit | Patch file | sha-256 | Base | State |
|---|---|---|---|---|
| Walk budget + folder names with spaces | `walk-budget-and-spaces.patch` | `9275a8669f77fc25fdbaa19f5979df55c32e5186cd0a97b0ab3823f47bc045c6` | 70165b5 | in slice 3's queue |
| Spoken secrets | `spoken-secrets.patch` | `22c42bc4d168d2301efc3d72ba031e8274ad8e9d4c684067684aefab65acb136` | 70165b5 | in slice 3's queue, after walk budget, unseen tags and the env-load reader. Slice 3 is asking its person to confirm the two calls I relayed. It may need a rebase, and slice 3 will say if it doesn't apply. |
| Colon passphrases (`password: correct horse battery staple`) | none yet | | | not started, a follow-up to spoken secrets |

**The README draft:**
- It's `readme-pass-draft.patch` in the same folder, sha-256 `912c54a8a05406372b0e04661fe0930e6d34022ae774d673f948864cf1c9761e`, base bb4a9c4. It touches only README.md.
- The working copy is a clone named `readme` in my session's scratchpad. The scratchpad is temporary, so the patch is the copy that lasts.
- It lands last, after everything in slice 3's queue, rebased once onto final main.
- At the rebase, check every line against final main. Lines that depend on queued or unverified work:
  - the walk budget's log line;
  - folder names with spaces;
  - the cue-word forms ("refunding" for "refund"): this may not be on main, and the old README said it isn't;
  - "the reason names the branch that holds the work".
- The final-set numbers and the video link are still "to come".

**Standing calls, in the person's words** (CLAUDE.md holds the repo's standing rules):
- "yes skip test while landing": don't run ./test in the main checkout while slice 3 lands; run it in the clones, where only the git-hooks check fails.
- "do not touch notes/handoff.md, slice 3 owns it"
- "drop colon passphrases too, as a follow up unit". This replaces the earlier "drop the passphrase half, land the operators only, and keep the passphrase line in the README known limits".
- Walk budget: "i don't want a file count limit, the time budget is the only limit that matters. if the time budget is ever hit, the log should say the check was skipped. tests first, then hand it to slice 3"
- Spaces: "folder names with spaces are normal in some projects and have to work, for the rule and for the block"
- Secrets: "bar: the value that follows password, passphrase, token, key or secret is never written to any file, and a plain sentence like the token is kept in the keychain stays whole"
- Secrets: "ordinary sentences with those words must stay whole, like the primary key is uuid, the cache key is the user id, the api key comes from the keychain. only a value that is itself the secret gets removed"
- README: "built as a patch in your clone and landed last, after everything else in slice 3's queue, so it is rebased once. the reader opens the repo cold. bars: what it does in two lines, then install, then one short real example of a correction and the rule file it produces, all before the first scroll. then the six jobs table. then a new section named extensions, four features beyond the six jobs: rules that fire at a moment, a rule that follows its code when a file moves, the ask when a rule's scope is wider than the work, the one time pass with its log. then what it writes where, complete, the sessions touched.json file is missing today. then secrets, known limits, how it was tested, video. the long how it works detail moves below those or into DECISIONS. plain short sentences, no filler, nothing claimed that a test or a run does not show. the line saying commits after 5b5008d change only docs is false now. leave the test numbers and the video link as the last fill in, they come after the final run"
- Models, in CLAUDE.md: "haiku stays at the end"

**Next step:** the colon-passphrase unit.
- Write the tests first, in a fresh clone of origin/main.
- Drop a passphrase after `password:` or `passphrase=`, and keep rules such as "Password: minimum twelve characters" whole.
- Measure it on a fresh blind set.
- Hand the patch to slice 3, and take the README's passphrase known-limit line out of the draft.
- Then wait for slice 3's queue to empty, rebase and send the README.
- Then comes the final run, which needs the person's yes, and the README's numbers and video link.

**Files changed:** none in this checkout except this entry. I also saved the README draft as a patch in the trials folder.

**Where it stands:** waiting for the person. The colon-passphrase unit is next, from a fresh session.
