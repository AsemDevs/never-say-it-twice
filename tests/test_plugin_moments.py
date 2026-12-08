"""Moment rules (job 3): a rule for a point in the work. `moment="start"` comes in at session start, `moment="stop"`
blocks once before a turn that changed files ends, and a command moment (`moment="Bash(git commit*)"`) denies the
first matching call of a session once, with the rule. They share tasks.md with task rules and are read from it."""

import json
import os

import plugin_support as ps
from nsit import store, tags
from test_plugin_hooks import Base

RULE = "Run python3 tools/lint_docs.py before finishing any change"
WHY = "broken doc links fail the nightly build"
CORRECTION = "You forgot the docs lint: whenever you change something, run python3 tools/lint_docs.py. Run it now."


def tag(moment, extra=""):
    return f'<nsit add moment="{moment}"{extra}>{RULE} | why: {WHY}</nsit>'


class Parse(Base):
    def test_the_three_kinds_of_moment_in_their_one_form(self):
        for given, kept in (
            ("stop", "stop"),
            (" Start ", "start"),
            ("Bash(git commit*)", "Bash(git commit*)"),
            ("Bash(git  commit:*)", "Bash(git commit *)"),
        ):
            with self.subTest(given=given):
                adds, _, rejects = tags.parse_all("Done.\n" + tag(given))
                self.assertEqual(rejects, [])
                self.assertEqual((adds[0]["moment"], adds[0]["scope"]), (kept, ["*"]))

    def test_an_unusable_moment_refuses_the_tag(self):
        for given in ("later", "", "Edit(docs/**)", "Bash(*)", "Bash()", "x" * 201):
            with self.subTest(given=given):
                adds, _, rejects = tags.parse_all("Done.\n" + tag(given))
                self.assertEqual(adds, [])
                self.assertIn("unusable moment", rejects[0]["reason"])

    def test_a_moment_with_a_folder_scope_is_refused(self):
        adds, _, rejects = tags.parse_all("Done.\n" + tag("stop", ' scope="docs/**"'))
        self.assertEqual(adds, [])
        self.assertIn("a moment rule applies everywhere", rejects[0]["reason"])
        adds, _, _ = tags.parse_all("Done.\n" + tag("stop", ' scope="*"'))
        self.assertEqual(adds[0]["moment"], "stop")

    def test_a_moment_holding_a_secret_is_refused_and_nothing_is_kept(self):
        fakes = ps.fake_secrets()
        dapi = ("dapi" + "0123456789abcdef" * 2 + "-1").upper()
        for secret in (fakes["github"], fakes["aws"].lower(), dapi):
            with self.subTest(secret=secret[:6]):
                self.assertIsNone(tags.moment(f"Bash(deploy --token {secret}*)"))
        self.prompt(CORRECTION)
        self.stop("Done.\n" + tag(f"Bash(deploy --token {dapi}*)"))
        self.assertIn("unusable moment", self.log())
        self.assertEqual(ps.files_containing(self.tmp, [dapi, dapi.lower()]), [])


class Hooks(Base):
    def keep(self, moment="stop", extra=""):
        self.prompt(CORRECTION)
        return self.stop("Ran it, all clean.\n" + tag(moment, extra))

    def tasks_md(self):
        with open(os.path.join(self.project, store.TASKS_FILE), encoding="utf-8") as f:
            return f.read()

    def pretool(self, tool="Write", session="s1", **tool_input):
        tool_input = tool_input or {"file_path": os.path.join(self.project, "a.py"), "content": "x"}
        payload = {
            "session_id": session,
            "prompt_id": "p2",
            "tool_name": tool,
            "tool_input": tool_input,
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
            "permission_mode": "dontAsk",
        }
        return self.hook("PreToolUse", payload)

    def blocked(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        d = json.loads(out)
        self.assertEqual(d["decision"], "block")
        return d["reason"]

    def denied(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        d = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(d["permissionDecision"], "deny")
        return d["permissionDecisionReason"]

    def start(self, source="startup"):
        payload = {"session_id": "s2", "source": source, "cwd": self.project, "hook_event_name": "SessionStart"}
        return self.hook("SessionStart", payload)

    def test_a_moment_rule_goes_to_tasks_md_with_no_pointer(self):
        self.assertQuiet(self.keep())  # never blocks the stop that keeps it
        self.assertIn(f"- {RULE}\n", self.tasks_md())
        self.assertIn("  applies at: stop\n  <!-- nsit:r1 -->\n", self.tasks_md())
        with open(os.path.join(self.project, store.STATE_FILE), encoding="utf-8") as f:
            entry = json.load(f)["rules"]["r1"]
        self.assertEqual((entry["file"], entry["moment"], entry["task"]), (store.TASKS_FILE, "stop", None))
        self.assertEqual([p for p, text in self.rules().items() if RULE in text], [store.TASKS_FILE])

    def test_a_turn_that_changed_files_is_stopped_once_with_the_rule(self):
        self.keep()
        self.prompt("Add a helper to a.py.", prompt_id="p2")
        self.assertQuiet(self.pretool())
        reason = self.blocked(self.stop("Added it.", prompt_id="p2"))
        self.assertIn(f"Rule r1: {RULE} (why: {WHY}).", reason)
        self.assertQuiet(self.stop("Ran the lint, clean.", prompt_id="p2", stop_hook_active=True))

    def test_a_turn_with_no_file_change_is_not_stopped(self):
        self.keep()
        self.prompt("What does a.py do?", prompt_id="p2")
        self.assertQuiet(self.pretool("Bash", command="cat a.py"))
        self.assertQuiet(self.stop("It prints x.", prompt_id="p2"))

    def test_a_new_prompt_starts_with_no_change(self):
        self.keep()
        self.prompt("Add a helper to a.py.", prompt_id="p2")
        self.pretool()
        self.prompt("Thanks. What's left?", prompt_id="p3")
        self.assertQuiet(self.stop("Nothing.", prompt_id="p3"))

    def test_the_moment_joins_another_block_in_one(self):
        self.keep()
        self.prompt("No, don't do it that way, use the helper instead.", prompt_id="p2")
        self.pretool()
        broken = 'Switched to the helper.\n\n<nsit add scope="*">Use the helper | why: x'
        reason = self.blocked(self.stop(broken, prompt_id="p2"))
        self.assertIn("your reply kept no rule", reason)
        self.assertIn(f"Rule r1: {RULE}", reason)

    def test_a_rule_deleted_from_tasks_md_stops_nothing(self):
        self.keep()
        with open(os.path.join(self.project, store.TASKS_FILE), "w", encoding="utf-8") as f:
            f.write(store.TASKS_HEADER)
        self.prompt("Add a helper to a.py.", prompt_id="p2")
        self.pretool()
        self.assertQuiet(self.stop("Added it.", prompt_id="p2"))

    def test_a_hand_edited_moment_is_checked_again(self):
        self.keep()
        path = os.path.join(self.project, store.TASKS_FILE)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace("applies at: stop", "applies at: Edit(**)"))
        self.assertEqual(store.task_rules(self.project), [])

    def test_a_start_moment_comes_in_at_session_start(self):
        self.assertQuiet(self.start())
        self.keep("start")
        for source in ("startup", "resume", "compact"):
            with self.subTest(source=source):
                code, out, _ = self.start(source)
                self.assertEqual(code, 0)
                self.assertIn(f"never-say-it-twice: rule r1 applies to every session: {RULE} (why: {WHY})", out)

    def test_a_command_moment_denies_once_per_session(self):
        self.keep("Bash(git commit*)")
        reason = self.denied(self.pretool("Bash", command="git add -A && git commit -m wip"))
        self.assertIn(f"Rule r1: {RULE} (why: {WHY}).", reason)
        self.assertQuiet(self.pretool("Bash", command="git commit -m wip"))
        self.assertQuiet(self.pretool("Bash", command="git status"))
        self.denied(self.pretool("Bash", session="s9", command="git commit -m wip"))

    def test_a_command_moment_never_denies_when_it_cant_record_the_deny(self):
        self.keep("Bash(git commit*)")
        env = dict(self.env, CLAUDE_PLUGIN_DATA="")
        payload = {
            "session_id": "s1",
            "prompt_id": "p2",
            "tool_name": "Bash",
            "tool_input": {"command": "git commit -m wip"},
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
        }
        for _ in range(2):
            self.assertQuiet(self.hook("PreToolUse", payload, env=env))

    def test_a_moment_without_cue_words_leaves_task_rules_working(self):
        # review, 7 Dec: a cue-less moment rule crashed the prompt hook, so no task rule came in any more
        self.keep()
        self.prompt("Whenever you add a migration, name it by date. Redo it.", prompt_id="p2")
        self.stop('Renamed it.\n<nsit add task="migration">Name migrations by date | why: they sort</nsit>', "p2")
        _, out, _ = self.prompt("Add a migration for users.", prompt_id="p3")
        self.assertIn("never-say-it-twice: rule r2 applies to this work (migration)", out)
        self.assertNotIn("crashed", self.log())

    def test_a_moment_with_cue_words_also_comes_in_on_a_prompt(self):
        self.keep("Bash(git commit*)", ' task="commit"')
        _, out, _ = self.prompt("Commit what we have.", prompt_id="p2")
        self.assertIn("never-say-it-twice: rule r1 applies to this work (commit)", out)
