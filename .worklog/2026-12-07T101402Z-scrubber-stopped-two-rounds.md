**Their words:**

(none since the last entry; this follows the fix check on the escape-letter fix)

**What I did:**

- **The fix check's report:** one bug, and no verdict run.
  - **Octal and NUL escapes:** a value glued between two `\0` (or `\1`–`\7`, `\042`) is still kept, where before the unit it was dropped. A digit isn't in the escape-letter set.
  - **Regex and Perl escapes:** the same holds for escapes outside the set, such as `\s`, `\d`, `\w`, `\Q…\E`, `\c`.
  - **Where such text reaches the scrubber:** Bash commands the plugin logs or keeps as guards (`printf 'svc\0<token>\0'`), and pasted prompts (strace output, C strings).
  - **It also noted** that the path test I changed now pins digit-led hex and UUID folders as kept, which pulls against closing the octal case.
- This is the second failed round on the backslash-path fix (the first review, then this fix check), so I stopped, as CLAUDE.md says. No edits since the report.
- **My reading:** a list of escape letters can't tell an escape from a path folder, because a path folder can start with any letter or digit. Any exception for text between two `\` re-opens a leak that the pass closed before.
- **What stands:**
  - the anchor fix (`config/api_key::…`), which passed review with nits only;
  - the backslash fix as it is now, with an open bug.

**Files changed:** this entry. Unstaged and unchanged since the report: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`.

**Where it stands:** stopped, waiting for the person's call on the backslash fix.
