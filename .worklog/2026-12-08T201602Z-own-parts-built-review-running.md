**Their words:**

next unit, small, a failing test first for each part: the check that protects the plugin's own rule files refuses git add of the rules joined to git commit with &&, and a cat of a rule piped to head, though the readme says those work. it also lets rm -rf .claude/rules and git diff with an output file onto a rule go through. judge each part of a joined command by itself. patch and sha to slice 3

**What I did:**

- The advisor reviewed the design before I built. It pointed out that shlex misreads a quoted `;`, a `\;` and a `#` inside a word, that a redirect must count per part, and that a parse failure must deny, not raise.
- In a scratch git repo I tried which `--output` spellings git 2.55 takes: `--output=F` and `--output F`, and no shorter one.
- Tests first, in tests/test_plugin_guards.py:
  - joined and piped looks go through;
  - folders holding the rules are protected (`.claude`, `.claude/rules`, with `./`, a trailing slash, quotes, the absolute path, globs, other letter case, `mv`, `cd`);
  - git looks with `--output` and `git grep -O` are refused, along with stages fed the files' names or text and what the reader can't follow.
  - All four parts of the brief failed on main.
- The fix is a new module, nsit/ownfiles.py. A small scanner splits the command at `&&`, `||`, `;` and `|` outside quotes. A part that names an own folder or a holder must be a look; in such a pipeline every stage must be one. main._own_files calls it.
- What the scanner can't follow falls back to a crude word check, so commands like `echo $X > .claude/settings.local.json` still go through.
- I updated README's own-files line and DECISIONS's own-folders paragraph, the how recorded as *mine*.
- I ran `git stash` in the note clone by mistake. I restored it with `stash pop`; the cut patch was untouched.
- Main moved to `3751c87`: slice 3 landed note-no-excerpt. This patch applies cleanly there, and `./test` on that tree passed 6 of 7 (the hooks check can't pass in a clone).
- I started one general-purpose reviewer, briefed with reviewer.md, in the clone only. It is still running.

**Files changed:** this entry. In the shared trials folder: own-parts/own-parts-on-3751c87.patch (sha256 `ad834515…`) and the earlier own-parts-on-b30227e.patch.

**Where it stands:** waiting for the review before sending to slice 3.
