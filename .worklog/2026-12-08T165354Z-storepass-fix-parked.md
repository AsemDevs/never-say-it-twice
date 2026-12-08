**Their words:**

none (the fix-check agent reported back; before it, a stop hook asked about ./test, and I said why I didn't run it)

**What I did:**

- **The fix check** of the `-storepass` fix round came back from the general agent I started. It said items 1 to 3 from the first review are closed, the 466-line bar passes unchanged and speed stays linear. It also said it found:
  - two bypasses still open: keytool's `-NEW` or `-New` keeps the new password, because the `-new` check is case-sensitive; and PowerShell's usual `-Password (ConvertTo-SecureString "P@ssw0rd1" …)` keeps the password, because only the first word after the flag is read;
  - a note that single-dash names now cut ordinary values in real CLIs: `Xvfb -auth`, PowerShell's `-CimSession` and `-Credential`, `tmux -session`, `isql -dsn`, `-cookie`, `openssl -salt`, `-Password $env:PW`. The 466 lines hold none of these;
  - that the hook test's deny assert can't fail: the tag quotes the raw command, so no lesson forms;
  - that the stated trade-off is only half the story: a tag quoting the raw command forms no lesson at all.
- That was the one fix round, so I stopped instead of starting a second. I saved the work as `single-dash-flags-PARKED.patch` in the shared trials folder's reminder-fix folder (base 6f7dbd6, sha-256 8e151e62…). It is not sent to slice 3 and not for landing.

**Files changed:** this entry. In the shared trials folder: the parked patch.

**Where it stands:** parked; waiting on the person's call. I'll lay out the options in my reply. Separately, README round 1 is with slice 3, and the results patch waits for it to land.
