**Their words:**

the verb list patch is held. one try to narrow it: the three write prompts still get a guard, and how tos caught by mistake go back to main's numbers on all three sets, 3, 0 and 0. tests first, no eval runs, hand it to slice 3. if one try does not get there, say so and i drop the patch

**What I did:**

- **The approach:** in my scratch clone of d7df21f, write, rewrite, create and add (all forms, passive too) now count only when files, a folder, a directory, "by hand", a path or a file name comes within the next four words.
- **Tests first:**
  - the forbid test now holds 9 prompts, including the person's three;
  - a new test holds 5 made-up how-tos with those verbs, which must forbid nothing;
  - the blind-set pins are back to main's.
  - Three of the new how-tos failed before the code change.
- **The result, first try:**
  - how-tos caught by mistake: 3 of 20 blind, 0 of 29 fresh, 0 of 13 held-out, the same as main;
  - keep-outs unchanged (19 of 20, 7 of 7); tasks 0.
- **DECISIONS §12:** I updated its verb list and "Measured" line in the clone.
- **Checks:** ./test in the clone passes except the hooks-path check. I ran no evals, as asked.
- **The patch:** forbids-write-narrow.patch (sha256 0d5e8ffe…). It applies cleanly with --3way on current main f84760f.
- **The hand-over:** I sent it to slice 3 to land in place of the held patch, and told it the job 6 runs were on the unnarrowed patch.

**Files changed:** none in this checkout except this entry. The patch is in the trials folder.

**Where it stands:** handed to slice 3. Whether it lands after the full set is the person's call, through slice 3.
