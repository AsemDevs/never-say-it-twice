**Their words:**

> yes e prompt nudge, one probe only. if it still never commits, score the stop moment instead and keep the commit deny as a unit test. start the task rules now, don't wait on e.

**What I did:**

- I added the nudge ("Edit files with the Edit and Write tools; use Bash only to run checks and git.") to the probe scenario and ran it once on Sonnet. The run was valid, but Sonnet wrote with a heredoc anyway; it was refused and Sonnet never committed. As the person decided, e now scores the stop moment. The spec's e has the new prompts, pass and control lines, and its risk; the commit moment stays built and unit-tested but unscored.
- The evals README records the finding: in dontAsk, one refused Bash call ends Bash for the turn on both models, and an allow pattern doesn't cover a redirect.
- I built the task rules:
  - tags: a `task` attribute (cue words); without a scope it applies everywhere;
  - store: task rules go to `.claude/never-say-it-twice/tasks.md` with an "applies when" line; `project.md`'s pointer names the file, the id and the cue words, never the rule; duplicate checks and `rule_for` read `tasks.md` too; a task with a folder scope stays in that folder's file;
  - UserPromptSubmit: a prompt with a cue word at the start of a word brings the rule in as context;
  - reminder: it teaches `task=`, with a neutral example rather than variant d's wording.
- Tests: a new task-rules test file (parsing, the file and pointer, context on a cue word, word starts, dedupe, a deleted rule). One store test now expects the new `task` field. `./test` passed. DECISIONS §1 records the details as mine.

**Files changed:** the plugin's tags, store, main and nominate modules; a new task-rules test; the store test; DECISIONS.md; the spec; the evals README.

**Where it stands:** not finished: the moments (stop scored, commit unit-tested), the d and e templates, scenario file and grader, the runs, then the reviewer.
