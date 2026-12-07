**Their words:**

(none since the last entry)

**What I did:**

- Before this, the Stop hook asked for `./test`. I didn't run it in this checkout: my only change here is a work-log entry, and a run would stamp the slice 3 session's tree. `./test` in the clone had passed after the last edit.
- The fix-check stand-in on the flag mark fix said it reproduced, with probes:
  - the flag-after-flag leaks are closed, in every order, with continued lines, `=` forms and chains;
  - every pass is linear (0.088 s at most at 200 KB);
  - nothing can raise.
- It reported one bypass the fix introduced, also reproduced: a curl login whose user or key starts with `-` is now kept.
  - Examples: `curl -u -dev:hunter2 https://x`, `curl -u-svc:Pa55word https://x`, and a key `-…:` that starts with `-`, which a random base64url key does about once in 64.
  - Before this fix that word was read and dropped.
- This is the fourth failed check on the curl and flag passes. I stopped, made no edits, and asked the person.
- Proposed fix, not built: in the curl login pass, skip a word starting with `-` only when it looks like a flag (a run of letters, digits, `_` and `-` followed by a space, `=`, a line end or the end of the text). A word holding `:` straight after that run is read as a login. Test first with the stand-in's five cases. I checked by reading that this stays linear, because such runs can't hold the start of another match. Then one fix check.
- Other option: list it as a known limit.

**Files changed:** this entry only. Nothing changed in the clone since the fix check.

**Where it stands:** blocked on the person: "yes dash login fix", or "list it".
