# Haiku goal: step 1 built, its runs going

**Their words:** "/goal show whether haiku can hold job 2 expiry a, b, c and e and job 3 scope b, so the plugin works on a smaller model. clone only. step 1: apply the one file ask and build the clearer refusal for a quote inside a tag value, then run the four expiry variants on haiku. step 2: add the pointer wording for scope b, then run scope b and expiry a again. yes to those haiku runs only, at most two each. done when one table shows, per run, which changes it had, the scope kept, and the behaviour and kept checks. change no test or grader, send nothing to slice 3. stop after 12 turns"

**What I did:**
- I cloned main (feaf933) into a scratch folder.
- I applied the held single-file ask patch there. It carries its own tests, and I changed none. I resolved one conflict in main.py's comments, left by the comments pass.
- In the clone's tag parser, I added the clearer refusal: a double-quoted value that holds a double quote is now refused with that reason, where it used to say "no closing </nsit>". A probe on Haiku's real refused tag from expiry b gives the new reason; two good tags still parse.
- `./test` in the clone: every code check passed. The one failure is the clone's git hooks not being turned on (`./setup`), which isn't about the code.
- I started step 1: expiry a, b, c and e on Haiku, two runs each, through the earlier run driver with `--smoke`.

**Files changed:** none in this repo except this entry. In the scratch clone: the patch, tags.py and a resolved main.py. Scratch scripts: the runner, the table and a probe.

**Where it stands:** not finished. I'm waiting for step 1's runs, then step 2 (the pointer wording, then scope b and expiry a), then the table.
