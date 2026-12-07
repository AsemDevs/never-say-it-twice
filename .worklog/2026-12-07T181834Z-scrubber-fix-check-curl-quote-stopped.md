**Their words:**

(none since the last entry)

**What I did:**

- The fix-check stand-in reported that all four fixes do what they claim. It said it reproduced each with probes, including a 200k-string fuzz of the Basic pass that raised 0 times.
- It found one bypass, outside the four edits but in the curl pass they rely on: a login with only part of it quoted. It said it reproduced these:
  - `curl -u admin:"hunter2"` keeps the quoted password;
  - `curl -u "$USER":hunter2` and `curl -u 'admin':hunter2` are kept whole.
- Two notes came with it, both reproduced by the stand-in:
  - Windows `^` and PowerShell backtick continuations, and a flag whose value is on the next line (`curl --user \`), still keep the login;
  - `--token "$TOKEN"hunter2x9` is kept.
- This is the second round on the curl pass: the review, a fix round, and now a fix check with a new curl leak. Per the repo's two-round rule I stopped and made no edits. I'm asking the person before a second fix round.
- Proposed fix, not built: read a curl login or a flag value as one shell word (quoted and unquoted pieces joined), keep it only when every part is a reference, and read a continued command (`\`, `^` or a backtick at the line end) as one unit, so a value on the next line is read too. Tests first, then one more fix check on that fix only.

**Files changed:** this entry only. Nothing changed in the clone since the fix check.

**Where it stands:** blocked on the person: "yes curl word fix", or a different call.
