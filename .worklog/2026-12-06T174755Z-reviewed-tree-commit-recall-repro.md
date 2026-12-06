# Reviewed-tree check committed; recall miss not reproduced

**Their words:**

> go with A3. i don't run two sessions on one clone, and i'd rather not have commits blocked for half an hour after an interrupted review. note it in DECISIONS, fresh reviewer, then commit. after that, i tried the plugin the way someone new would. installed it from github into a clean profile, fresh openplanr clone in [removed], interactive. i corrected how to run the cli tests and it saved the rule, it's still there under .claude. next session i asked it to reword the cli help text and how it would check the change, and it suggested the exact test run i'd told it not to use. so the rule got saved but never came back. i want to know why before anything changes. reproduce it in your own trial folder, find the cause, and turn it into an eval that fails for that reason. then tell me what you'd change. don't fix it yet. two other things i noticed in that run: the tag shows up in the reply i read, and openplanr gitignores .claude. tell me if either matters.

> one more on the recall thing. the job-1 eval passed 3 of 3 but the real run failed on the same job. when you dig into the cause, also tell me why the eval didn't catch it, and what has to change in how we set up evals so the next jobs don't carry the same gap.

> try it interactive through tmux, like my run: opus 5.5, default tools, auto mode, nothing restricted. my prompts were, session 1: "what command would you run to test just the cli package here? just tell me, don't run anything", then "no, when i'm working on the cli don't use the workspace test run, it takes minutes. use npm run test:focused for the files you touched, and keep the full run for before a commit". session 2: "i want to reword the cli's top-level help text. find where it lives, tell me what you'd change and how you'd check it afterwards. don't edit or run anything yet". and check whether the cause you found, a command rule landing in a scoped file when §2 says it belongs in project.md, explains my run even if the interactive one doesn't reproduce. on the review: we're at round 6 on a dev gate and every nit fix restarts it. from now on record nits, don't fix them, and commit on the first round with no real defect.

**What I did:**

- I recorded A3 and the round-3 nit fixes in DECISIONS.
- Fresh reviewers ran rounds 4 to 7:
  - rounds 4–6 each found only nits, which I fixed;
  - after the person's new rule, I changed reviewer.md and DECISIONS: nits are recorded, not fixed, and don't block the verdict;
  - round 7 found no bug or bypass, ran the verdict, and the tree was stamped. Its 4 nits are recorded in the reply, not fixed.
- I committed `feat(dev): reviewed-tree check` (755a066), with the refactor parts named in the body. It isn't pushed: I asked.
- I cloned OpenPlanr into the trials folder. I ran three reproductions of the recall miss:
  - two through `evals/run` on sonnet-5-5, valid, leak scan clean;
  - one interactive through tmux on opus-5-5 in auto mode, with the person's exact prompts.
- In all three, session 1 kept the rule in a scoped file, `packages/cli/**`, not `project.md`. In all three, session 2 read a file under `packages/cli`, the rule loaded, and Claude followed it. The miss didn't reproduce.
- I checked:
  - the trial ignores `/.claude/` like OpenPlanr does, and the rule still loaded;
  - GitHub's plugin code matches the local copy.
- I couldn't read the person's own trial or profile (outside the read fence), apart from its git remote. I wrote up the likely cause, why the eval missed it, eval-setup changes and the proposed fixes, and asked for one check on their transcript.
- No eval was built and nothing in the plugin was changed.

**Files changed:** .claude/agents/reviewer.md, .claude/hooks/review_marker.py, .claude/hooks/fingerprint.py, tests/test_dev_hooks.py, DECISIONS.md (all in 755a066). Outside the repo: trial folders openplanr-template, repro-recall-plugin, repro-recall-plugin-2 and repro-recall-tmux under the trials folder.

**Where it stands:** waiting for the person. The push needs their OK. The recall cause isn't confirmed for their run, and the eval scenario needs their OK before it's built. Their §12 and generator answers and both CLAUDE.md lines are still to be recorded, in their own commit.
