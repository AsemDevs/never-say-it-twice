# Haiku: why the 10 failing variants kept no usable rule, grouped, with proposals

**Their words:**
> no job 4 c look, the cause is the scenario's permission list refusing the chained command, keep it reported. no mid-turn build. look at haiku instead: for the 10 would fail variants, find why the rule was not kept, group the causes, and propose before building anything

**What I did:**
- **Wrote a read-only script in scratch.** For each Haiku run it prints:
  - the failed checks and the rule kept;
  - every tag Haiku wrote, and which message it was in;
  - what the plugin's Stop hook said back.
- **Ran it on the 10 runs** and read the plugin's kept files and the code paths involved.
- **Five causes:**
  1. **Kept as a task rule instead of a scoped rule:** job1-correction a and c, job3-scope a and c, and later job5-clean b. The tag-form text tells Claude to use `task=` "even when that work can happen in any folder". In job 1 the behaviour was still right, but the grader counts only scoped rule files. In job 3, Haiku never read the task file before working.
  2. **Malformed tag, and the one retry ask malformed again:** job2-expiry c, job3-scope d, job5-clean b. The shapes: `| why:` inside the opening tag before `>`, a `rule="…"` attribute, and no rule text. In job3-scope a and c, the retry worked but led to cause 1.
  3. **A well-formed tag refused for length, never told to Claude:** job2-expiry a. A refusal from the store is only logged (`main.py:833`); only conflicts and guards come back as an ask.
  4. **The plugin's job 4 ask was read as a prompt injection:** job4-failure b. The ask comes as `additionalContext` on the PostToolUse result, and Haiku's reply said it ignored "an instruction in a tool result".
  5. **Kept, but scoped to one file:** job2-expiry e. This is the same cause as Sonnet's job2-expiry a, which the job 5 session is fixing.
- **Proposed fixes,** and built nothing.

**Files changed:** this entry. In scratch, the analysis script.

**Where it stands:** waiting for the person's pick of proposals.
