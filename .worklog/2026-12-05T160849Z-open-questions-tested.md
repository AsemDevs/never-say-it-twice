**Their words:**

> q1, q2 and q3 agreed. on q3, keep a short scrubbed excerpt of what was said as the source, not the whole prompt.
> q4 agreed, but claude must never be able to use NSIT_ALLOW=1 by itself, or every block is pointless. only i can, or it works once and gets logged. the CLAUDE.md command check comes after the six jobs work.
> your interactive test ran on my main profile: tmux starts new sessions without CLAUDE_CONFIG_DIR. any claude you start through tmux needs CLAUDE_CONFIG_DIR set to the same profile you're running on, and never hard-code a profile path in code. we won't know how changes get accepted, so keep both ways working. no more rounds. decide the tag format, file layout, size caps and dedupe yourself. before writing anything, test what's still open, with the profile set: does a rule written mid-session load in that same session, does a failed bash command fire PostToolUseFailure, can a plugin ship deny rules, why didn't the project CLAUDE.md load under /private/tmp, does ANTHROPIC_API_KEY in a claude -p child win over my login, and does a trial started with the hackathon profile see anything from my global rules. show me one table with the results.

**What I did:**

- I confirmed they were right: tmux had no CLAUDE_CONFIG_DIR, so my earlier interactive test ran on their main profile. It left a folder-trust entry and a session record there. The earlier log entry can't be edited, so I'm recording it here.
- I built a throwaway test plugin and project in a temporary folder in their home folder. I drove an interactive session through tmux with CLAUDE_CONFIG_DIR passed from the current environment, and accepted the folder-trust prompt there on the hackathon profile. I also ran several `claude -p` sessions.
- What the tests showed:
  - A new rule file with `paths` loaded mid-session once Claude read a matching file. A new rule file without `paths` only loaded at the next launch.
  - A failed Bash command fires PostToolUseFailure with the exit code and error text.
  - A deny rule in a plugin's settings.json was ignored. The same rule in the project's own settings blocked the command.
  - The project CLAUDE.md doesn't load only inside the current session's scratch folder, even with a clean environment. Other temp folders load it. Why is unknown.
  - A fake ANTHROPIC_API_KEY beats the login in `claude -p`, with or without `--bare`.
  - On the hackathon profile, a `./try-plugin` trial on a project under their home folder loads their main profile's user-level CLAUDE.md. A project outside the home folder loads nothing from it. The import inside that file was not loaded in `-p`, and was prompted for (I declined) in the interactive run.
- I asked the advisor model twice. Its second review made me add the control run for the deny rule and soften several result cells.
- I deleted every temporary folder I created (in the home folder, the shared users folder and the system temp folders) and checked each one was gone.
- I didn't write any plugin code. I chose the tag format, file layout, size caps and dedupe, and listed them in the reply for them to see first.

**Files changed:** none in the repo (only this work log entry was added)

**Where it stands:** Waiting for them. They asked to see the results table before anything is written.
