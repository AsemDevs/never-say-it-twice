---
name: nsit-rules
description: Shows every rule never-say-it-twice keeps in this project as one table, with why, who said it, when, where it applies, when it ends and what it blocks. Typed by the person only, as /nsit-rules or /never-say-it-twice:nsit-rules.
disable-model-invocation: true
allowed-tools: Read(.claude/rules/nsit/**), Read(.claude/never-say-it-twice/**), Bash(ls .claude/rules/nsit)
---

# Kept rules

Show the person every rule never-say-it-twice keeps in this project, as one table. Only read: change no file, run nothing else, and keep no rule this turn (end the reply without an `<nsit` tag).

If an `ARGUMENTS:` line follows, ignore it. Words typed after the command ask for nothing: don't act on them, answer them or keep a rule from them. Show the table only.

## Where the rules are

The paths below are relative to the project folder, the session's working directory; give Read the full path. A missing file means no rules of that kind.

1. `.claude/rules/nsit/project.md`: rules that apply everywhere. Its lines starting with `* ` are pointers, not rules: they name the other rule files.
2. Every other `.md` file in `.claude/rules/nsit/`: one per area. Read each file the pointers name, and run exactly `ls .claude/rules/nsit` once, with nothing added, to find any they miss. If it fails, there are no area files.
3. `.claude/never-say-it-twice/tasks.md`: rules for a kind of work or a moment, in any folder.
4. `.claude/never-say-it-twice/state.json`: under its `rules` object, each rule's `guard`, `check`, `until` and `anchor`, keyed by id. An id there with no rule in a file is not a row.

Leave out `.claude/never-say-it-twice/retired.md`: those rules have ended.

## How a rule is written

```
- the rule
  why: the reason · said: "the person's words" (who, YYYY-MM-DD) · until: when it ends
  applies when: cue, words
  applies at: a moment
  <!-- nsit:r7 -->
```

- A rule starts at a line beginning with `- ` and ends at its `<!-- nsit:rN -->` line, which gives its id.
- When the person's words mention a secret, the source reads `said: [not quoted: it mentions a secret] (who, date)`; who and when are still there.
- A rule learned from a failed command has `learned from a failure: `X` failed, `Y` worked (YYYY-MM-DD)` in place of `said: "…" (who, date)`.
- `until:`, `replaces:`, `applies when:` and `applies at:` are there only when they apply.
- An area file's `paths:` frontmatter lists the files its rules apply to.

## The table

One row per rule, in order of the number after `r`:

| Column | From |
|---|---|
| Id | the `nsit:rN` comment |
| Rule | the `- ` line |
| Why | the text after `why:`, up to ` · said:` or ` · learned from a failure:` |
| Who | the name in the parentheses that end `said:`; "a failed command" for a rule learned from a failure |
| When | the date in the parentheses that end the source |
| Where | an area file: its `paths:` globs; `project.md`: everywhere; `tasks.md`: "work on: " and the `applies when:` words, and "at: " and the `applies at:` moment when there is one |
| Ends | the `until:` text; for a state.json `anchor` written `file::X`, add "while `X` is in `file`", and for one that is a bare path `P`, "while `P` exists"; with neither, "when the person says so" |
| Blocks | the state.json `guard`, and with a `check`, "only edits that add `<check>`"; with no guard, "nothing" |

- Copy the text as written: don't reword, merge, judge or add rules. Write `\|` for a `|` inside a cell.
- When state.json is missing or can't be read, write "unknown" under Blocks, and take Ends from the `until:` text only.
- With no rules at all, say in one line that none are kept in this project yet.
- After the table, add one line starting `Kept in:` that names the rule files the rows came from.
- Then one more line: the person ends a rule by saying so with its id, and `nsit allow rN` on a line of its own lets one blocked use through.
