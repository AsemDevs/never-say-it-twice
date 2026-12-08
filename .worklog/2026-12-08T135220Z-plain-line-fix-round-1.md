**Their words:**

(none since the last entry)

**What I did:**

- The plain-line review stand-in (general-purpose, in my clone only) reported one bug: `reject N` ends a rule from UserPromptSubmit, and no line showed. It gave three notes:
  - guard tags show no line, kept or turned down;
  - turned-down reasons go on screen whole, raw tag form included;
  - an add dropped when the prompt note is missing or from another turn shows nothing (older, rare).
- Fix round 1, tests first (3 errors, 1 failure before the fix):
  - UserPromptSubmit and SessionStart share one writer that adds the line;
  - guard tags now show "rN now blocks …" or "guard for rN not kept: …";
  - reasons are cut to their first sentence, with no tag form, at most 120 characters.

  The third note went into DECISIONS.md as a known limit. `./test` in the clone passes six of seven checks.
- I wrote plain-line-r1.patch (sha256 `73243def…`) and started a fix-check stand-in on these fixes only. It is running.

**Files changed:** this entry. In the scratch clone: main.py, test_plugin_screen.py, DECISIONS.md. In the shared trials folder: plain-line-r1.patch.

**Where it stands:** not finished. Waiting for the fix check, and for the person on one replace line versus two.
