**Their words:**

(none since the last entry)

**What I did:**

- I formatted three files in the clone with the repo's formatter. The clone's ./test then passed every check except "git hooks are on", which always fails in a clone.
- I saved the fix round's diff and the whole patch in my scratchpad, then started a reviewer on them.
- The Stop hook asked for ./test in the main checkout. I didn't run it, because of the standing call "yes skip test while landing", and showed the clone's run instead.
- Slice 3 asked whether the reviewer is mine. Its review mark landed in the main checkout's git folder, overlapped slice 3's recheck, and slice 3's commit check refused that verdict.
- I told slice 3 it is mine. Its working folder is my session's folder, the main checkout, even though it reads only the clone. I said I'll tell them when it finishes, and before I start any future reviewer. I didn't touch their git folder.

**Files changed:** this entry only. In the clone, formatting of scrub.py, store.py and test_plugin_scrub.py.

**Where it stands:** waiting for the reviewer. Then I tell slice 3 it's finished, and send the patch if nothing is open.
