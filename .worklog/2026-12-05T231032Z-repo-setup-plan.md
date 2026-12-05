# Repo setup plan

**Their words:**

> read DECISIONS.md first, then set up the repo for how we'll build this. plan it first. what would you put in place so mistakes get caught before i see them? my must-haves: tests pass after the last edit before any commit, a reviewer subagent that can read and run checks but can't edit, a researcher subagent that answers claude code questions from the docs with a link, deny reads outside the repo except the trial folders under /Users/Shared, ask before push, never touch the work-log block, commit straight to main. CLAUDE.md stays short and holds my working rules: smallest diff, no done without proof, errors surface, conventional commits, two failed rounds means stop. three things that will bite: git hooks need a committed folder with core.hooksPath, or a fresh clone runs nothing. the sandbox can't stop a claude -p run from reading its own login and config, or the evals won't start, so test that first. every claude -p run gets --max-turns, --max-budget-usd and a fixed --model so runs stay cheap and comparable. evals bill to the api key in the keychain under nsit-evals: the runner passes it only to each claude -p child, never exported or written anywhere, and this session stays on my login. the next-session part of DECISIONS.md is working rules and test notes, so move the rules into CLAUDE.md and
> the harness notes next to the harness. commit when tests pass, don't wait for me, and pick the model per run instead of opus for everything.

> two changes and five things missing. ignore my last sentence: commit at the end of a unit, once ./test passes and the reviewer has nothing open, not as soon as tests pass. and evals use one fixed model for every scenario run from baseline to the final round, or the numbers don't compare; haiku only for harness smoke tests. missing: CI on ubuntu and macos running ./test and ./check, with claude installed so plugin validate runs there too. a /checkpoint skill only i can start, that writes notes/handoff.md and tells me to /clear. my name as owner in marketplace.json. a line in CLAUDE.md that the plugin never calls a model or the network.

(Answers to my questions: "There are only four" missing things; eval model "Sonnet 5.5 (Recommended)".)

> run ./test and ./check as separate CI jobs, so ./test stays a clean green signal while ./check is red for the known reasons.

**What I did:**
- I read DECISIONS.md, CLAUDE.md, the project settings, `./check` and `./try-plugin`. I confirmed the Claude Code version, that the `nsit-evals` keychain item exists (without reading its value), and that no git hooks path or `.gitignore` is set up.
- A docs helper agent looked up Claude Code facts with links: the sandbox covers Bash only; a deny rule can't be carved out by an allow rule; ask beats allow; subagents with Bash can still change files; `--max-turns` is documented but absent from local `--help`; an API key in the environment beats the login in `-p`.
- I asked an advisor model to review the approach; it suggested probing first, keeping the key out of every environment via a per-child `apiKeyHelper`, and checking the work-log block against the kit commit.
- I wrote a plan (probes first, then commit gate, guards, two subagents, eval runner, docs move, CI, /checkpoint, owner name). The person sent two rounds of changes; I updated the plan and they approved it.

**Files changed:** none in the repo (the plan lives outside it).

**Where it stands:** plan approved; building starts next with the probes.
