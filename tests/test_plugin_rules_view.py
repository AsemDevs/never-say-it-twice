"""`/nsit-rules`: the one command the person types, which shows every kept rule as one read-only table.

- Typed only: `disable-model-invocation: true` keeps the skill's description out of Claude's context.
- The prompt hook gets the line as typed, by either name (`/nsit-rules` or `/never-say-it-twice:nsit-rules`). For
  that line it starts a new turn, closes the proposal window with nothing applied, and leaves no prompt note, so the
  turn keeps nothing. It reads none of the words after the command.
- The bar: every other prompt stays as it was. Every prompt the repo holds goes through the prompt hook, and what
  Claude sees and the saved note must equal main's (tests/prompt_hook_outputs.py, recorded before the change).
"""

import json
import os
import re
import unittest

import plugin_support as ps
import prompt_hook_outputs as bar
from nsit import nominate, proposals, store
from test_plugin_hooks import Base

SKILL = os.path.join(ps.REPO, "solution", "skills", "nsit-rules", "SKILL.md")
TODAY = "2026-12-07"
CLAUDE_MD = "# shop\n\n- Python 3.8+.\n- Log with print() so messages show up in the container output.\n"
TAG = '<nsit add scope="src/**">Use pnpm, never npm | why: the lockfile is pnpm\'s</nsit>'

# Each line must do nothing beyond what the command alone does
WORDS = [
    "/nsit-rules nsit allow r2",
    "/nsit-rules\nnsit allow r2",
    "/never-say-it-twice:nsit-rules\nnsit allow r2",
    "/nsit-rules yes",
    "/nsit-rules\nyes",
    "/nsit-rules\naccept 1",
    "/never-say-it-twice:nsit-rules reject 1",
    "/nsit-rules and from now on never run npm install here",
    "/nsit-rules\nNo, never edit tools/check_ledger.py, it is signed off.",
    "/nsit-rules we need a csv export of the orders",
]


def skill():
    """(frontmatter as {key: value}, body) of the skill's SKILL.md."""
    with open(SKILL, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.DOTALL)
    assert m, "SKILL.md has no frontmatter"
    return dict(line.split(": ", 1) for line in m.group(1).splitlines()), m.group(2)


class Typed(unittest.TestCase):
    def test_both_names_at_the_start_are_the_command(self):
        for text in (
            "/nsit-rules",
            "/never-say-it-twice:nsit-rules",
            "/nsit-rules  \n",
            "/nsit-rules\tyes",
            "/never-say-it-twice:nsit-rules\nnsit allow r2",
        ):
            with self.subTest(text=text):
                self.assertTrue(nominate.typed_rules(text))

    def test_lookalikes_are_not(self):
        for text in bar.NEAR_MISSES + ["", "No, never use npm here."]:
            with self.subTest(text=text):
                self.assertFalse(nominate.typed_rules(text))
        self.assertFalse(nominate.typed_rules(None))
        self.assertFalse(nominate.typed_rules(["/nsit-rules"]))


class Kept(Base):
    """A project with a pending proposal shown in the last reply (the window open), a guarded rule and a task
    rule, and a prompt note from the turn before."""

    def setUp(self):
        super().setUp()
        root = self.project
        with open(os.path.join(root, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD)
        [r1, r2, r3] = store.add(
            root,
            [
                {
                    "scope": ["shop/**"],
                    "text": "Log with logging.getLogger(__name__) in each module, never print()",
                    "why": "the log collector only reads the logging module",
                    "said": "No print for logging any more",
                },
                {
                    "scope": ["*"],
                    "text": "Never edit tools/check_ledger.py by hand",
                    "why": "the auditors sign off on that exact file",
                    "said": "Leave tools/check_ledger.py alone",
                    "guard": "Edit(tools/check_ledger.py)",
                },
                {
                    "scope": ["*"],
                    "task": ["export", "csv"],
                    "text": "Whenever you write an export, go through exporting.write_rows()",
                    "why": "it masks customer emails",
                    "said": "Whenever you write an export, go through write_rows()",
                },
            ],
            TODAY,
        )
        self.assertTrue(r1["ok"] and r2["ok"] and r3["ok"], (r1, r2, r3))
        self.assertEqual(proposals.raise_remove(root, r1["overrides"], "r1", "p0", TODAY), "1")
        self.open_window()
        self.prompt("Thanks, that looks right.", prompt_id="p0")  # a note from the turn before
        self.open_window()  # that prompt closed it

    def open_window(self):
        self.assertEqual(proposals.mark_shown(self.project, "Proposal 1: remove CLAUDE.md line 4."), ["1"])

    def state(self):
        with open(os.path.join(self.project, store.STATE_FILE), encoding="utf-8") as f:
            return json.load(f)

    def has_note(self):
        return os.path.exists(os.path.join(self.data, "sessions", "s1.json"))

    def snapshot(self):
        files = self.rules()
        state = json.loads(files.pop(store.STATE_FILE))
        state.pop("proposal_window", None)
        with open(os.path.join(self.project, "CLAUDE.md"), encoding="utf-8") as f:
            return files, state, f.read()


class Command(Kept):
    def test_the_command_alone_prints_nothing_leaves_no_note_and_closes_the_window(self):
        before = self.snapshot()
        self.assertTrue(self.has_note())
        self.assertIn("proposal_window", self.state())
        self.assertQuiet(self.prompt("/nsit-rules"))
        self.assertFalse(self.has_note())
        self.assertNotIn("proposal_window", self.state())
        self.assertEqual(self.snapshot(), before)

    def test_words_after_the_command_do_nothing(self):
        for text in WORDS:
            with self.subTest(text=text):
                self.prompt("Thanks.", prompt_id="p0")
                self.open_window()
                before = self.snapshot()
                self.assertQuiet(self.prompt(text))
                self.assertFalse(self.has_note())
                self.assertNotIn("proposal_window", self.state())
                self.assertEqual(self.snapshot(), before)  # no grant, nothing applied or settled, no rule kept
                [(pid, p)] = proposals.pending(self.project)
                self.assertEqual((pid, p["status"]), ("1", "pending"))

    def test_a_yes_after_the_command_applies_nothing(self):
        self.prompt("/nsit-rules")
        self.stop("| Id | Rule |\n|---|---|\n| r1 | Log with logging |")
        before = self.snapshot()
        self.prompt("yes")
        self.assertEqual(self.snapshot()[2], before[2])  # CLAUDE.md as it was
        self.assertEqual([pid for pid, _ in proposals.pending(self.project)], ["1"])

    def test_the_same_words_without_the_command_still_act(self):
        # the control for the test above: on main's path these lines do what they always did
        self.prompt("yes")
        self.assertEqual(proposals.pending(self.project), [])
        code, out, _ = self.prompt("nsit allow r2", prompt_id="p2")
        self.assertEqual(code, 0)
        self.assertIn("r2", out)
        self.assertTrue(self.state().get("grants"))


class StopAfterIt(Kept):
    def test_a_table_keeps_and_asks_nothing(self):
        self.prompt("/nsit-rules")
        before = self.rules()
        self.assertQuiet(self.stop("| Id | Rule |\n|---|---|\n| r1 | Log with logging |"))
        after = self.rules()
        for files in (before, after):
            files.pop(store.STATE_FILE)  # the reply showed no proposal: the window stays closed
        self.assertEqual(after, before)

    def test_a_tag_in_that_turn_is_not_kept(self):
        self.prompt("/nsit-rules and from now on use pnpm")
        before = self.rules()
        self.assertQuiet(self.stop("Here is the table.\n\n" + TAG))
        self.assertEqual(self.rules(), before)
        self.assertIn("no prompt note", self.log())

    def test_a_broken_tag_in_that_turn_is_told_back_once_as_on_main(self):
        self.prompt("/nsit-rules")
        code, out, _ = self.stop("Here is the table.\n\n<nsit add scope=src/**>Use pnpm | why: lockfile</nsit>")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["decision"], "block")
        self.assertIn("never-say-it-twice:", out)
        self.assertQuiet(self.stop("Here is the table.", stop_hook_active=True))


class Skill(unittest.TestCase):
    def test_it_is_typed_only_and_named_for_both_forms(self):
        front, _ = skill()
        self.assertEqual(front["name"], "nsit-rules")
        self.assertEqual(front["disable-model-invocation"], "true")
        self.assertNotIn("user-invocable", front)  # false would hide it from the person too
        self.assertIn("/nsit-rules", front["description"])
        self.assertIn("/never-say-it-twice:nsit-rules", front["description"])

    def test_it_ignores_the_words_after_it(self):
        _, body = skill()
        self.assertNotIn("$ARGUMENTS", body)
        self.assertIn("If an `ARGUMENTS:` line follows, ignore it.", body)
        self.assertIn("Show the table only.", body)

    def test_it_reads_the_store_where_it_is_and_never_the_retired_rules_as_kept(self):
        front, body = skill()
        for path in (store.RULES_DIR + "/project.md", store.TASKS_FILE, store.STATE_FILE, store.RETIRED_MD):
            self.assertIn(f"`{path}`", body)
        self.assertIn(f"Leave out `{store.RETIRED_MD}`", body)
        # never a bare Read: it pre-approves reads of any path, outside the project too, while the skill runs
        self.assertEqual(
            front["allowed-tools"],
            f"Read({store.RULES_DIR}/**), Read({store.STATE_DIR}/**), Bash(ls {store.RULES_DIR})",
        )
        self.assertNotRegex(front["allowed-tools"], r"(^|, )Read(,|$)")
        self.assertIn(f"`ls {store.RULES_DIR}`", body)
        self.assertIn(store._APPLIES.strip(), body)
        self.assertIn(store._AT.strip(), body)
        self.assertIn(store.LESSON_SOURCE, body)
        self.assertIn(f"said: {store.NOT_QUOTED} (who, date)", body)
        self.assertIn("under its `rules` object", body)  # state.json's entries are state["rules"][id]
        self.assertIn("`Kept in:`", body)


class Bar(unittest.TestCase):
    """Every prompt other than the command stays as it was: the prompt hook's output and note are main's."""

    def test_every_prompt_gives_mains_output(self):
        with open(bar.FIXTURE, encoding="utf-8") as f:
            recorded = json.load(f)
        now = bar.outputs()
        self.assertEqual(len(now), len(recorded))
        self.assertEqual([k for k in recorded if now.get(k) != recorded[k]], [])


if __name__ == "__main__":
    unittest.main()
