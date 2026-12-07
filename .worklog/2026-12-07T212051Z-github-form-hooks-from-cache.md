# GitHub-form install: the hooks run from the cached copy

**Their words:**
> one more smoke run. in the logged in profile, remove the local install, install with the github form, run smoke.sh again and show the hook lines came from the cached copy. that is the form the kit names. tell me when done and i log the profile out

**What I did:**
- **Wrote `switch-to-github.sh`** in the install-check folder and ran it on the logged-in throwaway profile:
  - it uninstalled the local-folder install and removed its marketplace;
  - it ran `claude plugin install never-say-it-twice --marketplace AsemDevs/never-say-it-twice`. That cloned over SSH and installed at user scope, recording main at `6336baf` (main had moved).
- **Gave `smoke.sh` an optional label,** so this run got its own project and debug log. Ran it once with Haiku.
- **What the debug log shows:**
  - `hooks.json` was read from the profile's plugin cache;
  - SessionStart, UserPromptSubmit and Stop each ran the cached copy's `run.sh`, all status 0, in 76–89 ms;
  - no other plugin's hooks ran.
- **Found that logging in synced 12 plugins from the person's claude.ai account into the throwaway profile.** I didn't name them here. They loaded in both smoke runs, but neither debug log shows a hook from any plugin other than this one. One of them printed an MCP credential warning on stderr.
- **Uninstalling also removed the plugin's data folder** from the first install, which is the CLI's default.

**Files changed:** this entry. In the shared trials folder, `smoke.sh` (the label), the new `switch-to-github.sh`, and this run's project and debug log.

**Where it stands:** done. The person can log the profile out.
