**Their words:**

next unit: a secret said in plain words is kept. i type: the staging password is hunter2, always export it as DB_PASS. the rule file then holds hunter2 in the said line, and the session note holds it too. same for: always set the token to Zk93pQ2mWx7Lr4Ta in the shell. same for: deploy passphrase is correct horse battery staple. the said line is copied from my words by the hook, so it leaks even when the tag leaves the value out. bar: the value that follows password, passphrase, token, key or secret is never written to any file, and a plain sentence like the token is kept in the keychain stays whole

add to the secret unit: ordinary sentences with those words must stay whole, like the primary key is uuid, the cache key is the user id, the api key comes from the keychain. only a value that is itself the secret gets removed

after the secret unit: a full readme pass, built as a patch in your clone and landed last, after everything else in slice 3's queue, so it is rebased once. the reader opens the repo cold. bars: what it does in two lines, then install, then one short real example of a correction and the rule file it produces, all before the first scroll. then the six jobs table. then a new section named extensions, four features beyond the six jobs: rules that fire at a moment, a rule that follows its code when a file moves, the ask when a rule's scope is wider than the work, the one time pass with its log. then what it writes where, complete, the sessions touched.json file is missing today. then secrets, known limits, how it was tested, video. the long how it works detail moves below those or into DECISIONS. plain short sentences, no filler, nothing claimed that a test or a run does not show. the line saying commits after 5b5008d change only docs is false now. leave the test numbers and the video link as the last fill in, they come after the final run

**What I did:**

- **Secret unit,** tests first in a scratch clone of main at 70165b5:
  - **The scrubber pass:** a new pass drops a value said in words after password, passphrase, token, key or secret and "is", "was", "'s" or "set … to".
    - After password or passphrase, plain words and multi-word passphrases go.
    - After key, token or secret, only a word that is itself a secret goes (random-looking, or 8+ characters mixing letters and digits or holding a symbol), so "the primary key is uuid" stays.
    - A sentence whose next word is prose stays whole.
  - **The session note:** its word digests are now made from the scrubbed prompt.
  - **Blind sets:** two agents that never saw the code wrote two sets of 60 value and 80 prose sentences.
    - First set: 5 values kept and 3 sentences changed. After fixing the causes, 0 and 0.
    - Fresh second set: 1 kept and 3 changed. After fixing the causes, 0 and 0.
    - Only the second set is in the repo, because some of the first set's made-up values have real providers' shapes.
  - **Tests and docs:**
    - one pinned known-gap test now uses a sentence without "the password is";
    - the `:` and `=` passphrase forms stay a known limit, from the person's earlier call;
    - added a DECISIONS bullet and narrowed the README line.
  - **Checks:** ./test in the clone passes except the hooks-path check. No eval scenario prompt has these shapes.
  - **The hand-over:** I sent spoken-secrets.patch (22c42bc4…) to slice 3. Slice 3 is asking its person to confirm the two calls, and queued it after walk-budget, unseen tags and the env-load reader.
- **README pass,** drafted in another scratch clone, on main at bb4a9c4:
  - the new order: two-line intro, install, a real example from a final-set run (the correction and the rule file it produced), the six jobs, the four extensions, the complete file table with touched.json, secrets, network, known limits, how it was tested, video;
  - "How it works" moved below these;
  - the false "only docs since 5b5008d" line is gone;
  - the final-set numbers and the video link are left as "to come".
  - The draft already describes the queued patches (walk budget, spaces, spoken secrets). It gets checked against main when it is rebased once after slice 3's queue empties. Its ./test passes except the hooks-path check.
- Didn't run ./test in this checkout, under "yes skip test while landing".

**Files changed:** none in this checkout except this entry.

**Where it stands:** the secret unit is with slice 3. The README patch waits for slice 3's queue to empty, then gets rebased once and sent.
