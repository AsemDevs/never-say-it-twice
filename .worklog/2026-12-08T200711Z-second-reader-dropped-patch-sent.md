**Their words:**

new unit, plan only, no code: an optional second reader at the end of a reply that catches a correction the tag missed. off by default. the plan must first show that off means no model call and hook output byte for byte as on main, else stop and say so. on, it must keep at least 4 more of 30 corrections, at most 1 of 12 plain requests, no secret in any kept file, and a median under 10 seconds added per reply. it lands after everything queued at slice 3

(answers to my two questions) Prompt set: "You write a new 42". Model rule: "Keep the rule, stop here".

(plan approved) yes, with one change: do not commit or push from here. build the decisions line as a patch in a clone on current main and send the patch and sha to slice 3 to land last. do not wait for its queue

**What I did:**

- Planned in plan mode. I read the handoff, DECISIONS §5, §11, §17 and §18, the Stop handler in the plugin's main.py, the launcher and hooks.json. I couldn't find the person's 30 corrections and 12 plain requests in the repo, the work log or the shared trials folder.
- A researcher agent read the Claude Code docs. It reported: a hook that hits its timeout has its output discarded; Stop hooks run in parallel; without `--bare` a child `claude -p` loads hooks as a session would (so this plugin's hooks likely run inside it, which it says is inferred); `--bare` needs an API key, not the login; a prompt- or agent-type hook can't be switched off on its own, only with `disableAllHooks`.
- My finding: off can be shown to match main, but on needs a child model call, which breaks the CLAUDE.md "never calls a model" line and DECISIONS §18. Asking the session's own Claude again isn't a reader: §5 records 31 such asks that kept no rule. I asked the person; they chose to keep the rule and drop the unit. The plan was approved with the change above.
- I cloned main 68ee42d into a second-reader folder in the shared trials folder and added one DECISIONS.md line under §18 "Not used". I saved the diff as second-reader-dropped-on-68ee42d.patch (sha256 29c6ccf6…703f) and sent the patch, its sha and base to the slice 3 session to land last. I did not run ./test or a reviewer in the clone. I didn't commit or push, and I didn't touch the main checkout, which has slice 3's landing in progress.
- This entry was owed for the planning reply too; plan mode blocked writing it then.

**Files changed:** this entry. In the trials clone: DECISIONS.md. In the shared trials folder: the patch file.

**Where it stands:** dropped (the person's call); the record patch is with slice 3 to land last. The delivery to slice 3 is confirmed; whether it has read the message isn't known yet.
