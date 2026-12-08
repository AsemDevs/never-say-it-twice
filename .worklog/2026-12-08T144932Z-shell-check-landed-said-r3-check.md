# Shell check landed; said line r3 in fix check

**Their words:** "third round said line"

**What I did:**
- The `reviewer`'s fix check of shell check r3 reported nothing open and recorded its verdict. It found the brace bug fixed through nested braces, a brace in a later folder and skipped folder names. Its two notes: one big folder such as node_modules can turn the check off for every guard and adds about 2 s per Bash call; a guard naming `.claude` makes `**/*.json` watch the plugin's own state file.
- I committed `1cfee9c` (`./test` passed in the hook, `git commit` exit 0) and pushed it. CI `ci` and `check` both succeeded.
- On the person's "third round said line", I asked the job 5 session for r3, and passed it the shell check's notes. It sent said-line-r3 (sha256 91dfb359…, matches) on 1cfee9c. I applied it, `./test` passed, and I started the `reviewer` on its fix check.
- Plain line no longer applied after the shell check, so I asked the finishing session to rebase. It sent plain-line-r2-on-1cfee9c (sha256 8e298da0…, matches), which waits behind the said line.

**Files changed:** in 1cfee9c: DECISIONS.md, README.md, guards.py, main.py, shellwatch.py, test_plugin_guards.py, test_plugin_shell_watch.py, work-log entries. Uncommitted: the said-line r3 patch (staged); this entry.

**Where it stands:** shell check done. Unit report: `./test` 0, `git commit` 0, reviewer: nothing open on the round 3 fix check (the landing review found 1 bug), fix rounds: 3 (two in the author's clone, one from my landing review), escapes: none. I'm waiting for the said-line fix check. Plain line and guard case come after.
