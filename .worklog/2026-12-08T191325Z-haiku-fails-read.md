# Why the Haiku smoke runs fail job 2 expiry and job 3 scope b

**Their words:** "a smaller model may be the one running this plugin, so the haiku result matters. from the kept haiku runs of the final set in grades-8dec, say why job 2 expiry a, b, c and e and job 3 scope b fail their behaviour check: one cause or several, and how small each fix is. read only: no eval runs, no code, no patch"

**What I did:** read only. I read the grades and session transcripts of the five Haiku runs (one run each) in the kept grades folder, the rule files left in their trial projects, three Sonnet expiry c trials for comparison, the plugin's tag wording, and the held single-file ask patch. I found three causes:
1. Job 2 a, b, c, e: Haiku kept the rule for the one file `shop/orders.py`, where Sonnet used `shop/**`. Session 2 writes a new file, so the rule either never loaded (a) or loaded and was read as not covering that file (c, e). The fix is small and already built: the held single-file ask, unproven on Haiku.
2. Job 2 b also: Haiku's first tag carried a double quote inside the anchor value and was refused. The refusal gave the wrong reason ("no closing </nsit>"), and the kept rule ended up being the side preference, not the path. The fix is small: name the inner quote in the refusal.
3. Job 3 scope b: the rule was kept right, but Haiku read the task file on the analytics prompt and applied it there. No plugin bug. A wording tweak to the pointer is tiny but uncertain; otherwise it's a Haiku known limit.

**Files changed:** this entry only.

**Where it stands:** answered; waiting for the person to pick a direction. Nothing was run, built or patched.
