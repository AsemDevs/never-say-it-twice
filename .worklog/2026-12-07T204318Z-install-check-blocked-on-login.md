# Install check: the one-command install works; the smoke run is blocked on login. Branch-merged rebased again

**Their words:**
> do not start slice 1's leftovers. next unit instead: prove the plugin installs with one command through the marketplace from a fresh clone of main, in a throwaway profile, and that its hooks fire there. one smoke run is fine. report the exact steps and anything that breaks

**What I did:**
- **Read the install section, the marketplace and plugin manifests, `hooks.json`, `try-plugin` and the CLI help.** Asked the advisor. It said:
  - not to use the eval runner, since its flags bypass a user-scope install;
  - to set the profile inside a script file;
  - to stop at a login failure instead of copying credentials.
- **Wrote `check.sh` in an install-check folder** in the shared trials folder. It runs every `claude` command under a clean environment, with only the throwaway profile set.
- **Ran it:**
  - Fresh clone of main from GitHub at `56551c0`, the same as local main.
  - The new profile had only the built-in marketplace and built-in plugins.
  - The one command `claude plugin install never-say-it-twice --marketplace <clone>` added the marketplace and installed the plugin at user scope. It copied the plugin into the profile's cache and recorded the commit.
  - The smoke run stopped at "Not logged in · Please run /login". `claude auth status` confirms the new profile isn't logged in.
- **Wrote `github-form.sh` and ran the README's form in a second fresh profile:** `--marketplace AsemDevs/never-say-it-twice` installed fine. It cloned over SSH with the machine's keys, since the repo is still private, and recorded main at `3cdb8ba`.
- **My first `github-form.sh` stopped at `auth status`'s exit 1.** I changed it to report that exit code rather than stop.
- **Checked the session's own profile:** its installed-plugins, marketplaces and settings files have the same sha256 before and after.
- **Wrote `smoke.sh`,** which reruns only the smoke half once the throwaway profile is logged in.
- **Rebased the branch-merged patch** onto the other session's new main `3cdb8ba`, at its request:
  - fresh clone, `git apply --3way` clean;
  - I read the merged `_git`, which holds both units' changes;
  - `./setup`, then `./test`: 7/7;
  - `./check`: no FAIL, and one WARN about earlier work-log entries already in main.
- **Sent the other session** the new path and sha256.

**Files changed:** this entry in the repo. In the shared trials folder:
- the install-check scripts and the run folder;
- the branch-merged patch and README.

**Where it stands:** the install check is blocked on the person logging the throwaway profile in. The branch-merged patch is handed over again.
