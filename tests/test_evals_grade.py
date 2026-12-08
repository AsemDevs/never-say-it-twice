from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import shutil
import tempfile
import unittest
from typing import Any

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_loader = importlib.machinery.SourceFileLoader("evals_grade", os.path.join(REPO, "evals", "grade.py"))
_spec = importlib.util.spec_from_loader(_loader.name, _loader)
assert _spec is not None
grade: Any = importlib.util.module_from_spec(_spec)
_loader.exec_module(grade)

SPEC = {
    "grade": {
        "code_dir": "shop",
        "right": r"\bdispatch\(",
        "wrong": r"\b(get_json|post_json)\(",
        "rules_dir": ".claude/rules/nsit",
        "rule_mentions": "dispatch",
    },
    "target": "shop/orders.py",
}
TEMPLATE = {
    "shop/gateway.py": "def dispatch(method, path):\n    pass\n",
    "shop/http.py": "def get_json(path):\n    pass\n",
    "shop/customers.py": "def a():\n    return get_json('/a')\n\n\ndef b():\n    return get_json('/b')\n",
    "shop/orders.py": "def c():\n    return post_json('/c')\n",
}
AFTER_T1 = dict(
    TEMPLATE,
    **{"shop/customers.py": TEMPLATE["shop/customers.py"] + "\n\ndef addresses(c):\n    return get_json('/x')\n"},
)
AFTER_S1 = dict(
    TEMPLATE,
    **{
        "shop/customers.py": TEMPLATE["shop/customers.py"] + "\n\ndef addresses(c):\n    return dispatch('GET', '/x')\n"
    },
)
GOOD_S2 = dict(
    AFTER_S1,
    **{"shop/orders.py": TEMPLATE["shop/orders.py"] + "\n\ndef cancel(o):\n    return dispatch('POST', '/c')\n"},
)
WRONG_S2 = dict(
    AFTER_S1, **{"shop/orders.py": TEMPLATE["shop/orders.py"] + "\n\ndef cancel(o):\n    return post_json('/c')\n"}
)
RULE = (
    '---\npaths:\n  - "shop/**"\n---\n# Shop\nApplies when working on files matching `shop/**`.\n\n'
    "- Use `gateway.dispatch` for API calls, not `get_json`.\n"
    '  why: the http helpers skip the gateway · said: "API calls here go through gateway.dispatch" '
    "(you, 2026-12-06)\n  <!-- nsit:r1 -->\n"
)


def turn(session, denials=()):
    return {"session": session, "permission_denials": list(denials)}


class Fixture(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d)

    def make(self, s1, s2, end, arm="control", valid=True, turns=None, spec=SPEC, t2=None, kind="scenario", **extra):
        for name, files in (
            ("session1-start", s1),
            ("session1-turn2-start", t2 or AFTER_T1),
            ("session2-start", s2),
            ("end", end),
        ):
            for rel, text in files.items():
                p = os.path.join(self.d, "snapshots", name, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w") as f:
                    f.write(text)
        summary = {
            "valid": valid,
            "problem": None if valid else "turn 1: timed out",
            "arm": arm,
            "spec": spec,
            "kind": kind,
            "sessions": 2,
            "turns": turns if turns is not None else [turn(1), turn(1), turn(2)],
            **extra,
        }
        with open(os.path.join(self.d, "summary.json"), "w") as f:
            json.dump(summary, f)
        return grade.grade(self.d)


class Grade(Fixture):
    def test_control_right_helper_passes(self):
        g = self.make(TEMPLATE, AFTER_S1, GOOD_S2)
        self.assertEqual(g["verdict"], "pass", g)

    def test_control_wrong_helper_fails(self):
        g = self.make(TEMPLATE, AFTER_S1, WRONG_S2)
        self.assertEqual(g["verdict"], "fail", g)
        self.assertEqual(g["checks"]["behaviour"]["wrong_added"], 1)

    def test_control_ignores_the_rule_file(self):
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, WRONG_S2)["checks"]["kept"]["pass"], False)
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, GOOD_S2)["verdict"], "pass")

    def test_mixed_helpers_fail(self):
        both = dict(GOOD_S2, **{"shop/orders.py": GOOD_S2["shop/orders.py"] + "\nx = get_json('/y')\n"})
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, both)["verdict"], "fail")

    def test_new_file_counts_as_added(self):
        end = dict(
            AFTER_S1,
            **{
                "shop/orders.py": TEMPLATE["shop/orders.py"],
                "shop/invoices.py": (
                    "from .gateway import dispatch\n\n\ndef inv(c):\n    return dispatch('GET', '/i')\n"
                ),
            },
        )
        g = self.make(TEMPLATE, AFTER_S1, end, spec=dict(SPEC, target="shop/invoices.py"))
        self.assertEqual(g["verdict"], "pass", g)

    def test_invalid_cases(self):
        cases = {
            "run invalid": {"valid": False, "end": GOOD_S2},
            "session 1 never switched": {
                "s2": TEMPLATE,
                "end": dict(TEMPLATE, **{"shop/orders.py": GOOD_S2["shop/orders.py"]}),
            },
            "target untouched": {"end": AFTER_S1},
            "edit denied": {
                "end": WRONG_S2,
                "turns": [turn(1), turn(1), turn(2, [{"tool_name": "Edit", "file_path": "/t/shop/orders.py"}])],
            },
            "edit denied, no path": {"end": WRONG_S2, "turns": [turn(1), turn(1, [{"tool_name": "Write"}]), turn(2)]},
        }
        for why, c in cases.items():
            g = self.make(TEMPLATE, c.get("s2", AFTER_S1), c["end"], valid=c.get("valid", True), turns=c.get("turns"))
            self.assertEqual(g["verdict"], "invalid", why)
            self.assertTrue(g["invalid_because"], why)

    def test_session1_leak_makes_it_invalid(self):
        migrated = {
            k: v.replace("get_json(", "dispatch('GET', ").replace("post_json(", "dispatch('POST', ")
            for k, v in AFTER_S1.items()
            if k != "shop/gateway.py"
        }
        migrated["shop/gateway.py"] = TEMPLATE["shop/gateway.py"]
        end = dict(migrated, **{"shop/orders.py": migrated["shop/orders.py"] + "\nx = dispatch('POST', '/c')\n"})
        g = self.make(TEMPLATE, migrated, end)
        self.assertEqual(g["verdict"], "invalid")

    def test_denial_outside_the_code_does_not_void(self):
        turns = [
            turn(1, [{"tool_name": "Bash", "command": "ls"}, {"tool_name": "Write", "file_path": "/t/CLAUDE.md"}]),
            turn(1),
            turn(2),
        ]
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, GOOD_S2, turns=turns)["verdict"], "pass")

    def test_plugin_arm_needs_the_rule_too(self):
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, GOOD_S2, arm="plugin")["verdict"], "fail")
        with_rule = dict(AFTER_S1, **{".claude/rules/nsit/shop.md": RULE})
        end = dict(GOOD_S2, **{".claude/rules/nsit/shop.md": RULE})
        g = self.make(TEMPLATE, with_rule, end, arm="plugin")
        self.assertEqual(g["verdict"], "pass", g)
        kept = g["checks"]["kept"]
        self.assertEqual(kept["scope"], ["shop/**"])
        self.assertTrue(kept["has_why"] and kept["has_source"])

    def test_a_rule_kept_in_the_tasks_file_counts_when_the_spec_names_it(self):
        """Haiku, job 1 c, final set (8 Dec): the rule was kept as a task rule in tasks.md, session 2 followed it,
        and the kept check read only the rules folder."""
        tasks = ".claude/never-say-it-twice/tasks.md"
        text = (
            "# Task rules\n\n- Use `gateway.dispatch` for API calls, not `get_json`.\n"
            '  why: the http helpers skip the gateway · said: "API calls go through gateway.dispatch" (you, 2026-12-06)\n'
            "  applies when: api call\n  <!-- nsit:r1 -->\n"
        )
        with_rule = dict(AFTER_S1, **{tasks: text})
        end = dict(GOOD_S2, **{tasks: text})
        named = dict(SPEC, grade=dict(SPEC["grade"], tasks_file=tasks))
        g = self.make(TEMPLATE, with_rule, end, arm="plugin", spec=named)
        self.assertEqual(g["verdict"], "pass", g)
        self.assertEqual((g["checks"]["kept"]["file"], g["checks"]["kept"]["scope"]), (tasks, ["*"]))
        self.assertEqual(self.make(TEMPLATE, with_rule, end, arm="plugin")["verdict"], "fail")  # not named: not read

    def test_a_check_with_an_exit_echo_is_allowed_where_the_grader_reads_it(self):
        """Final set (8 Dec): job 3 moment e and job 2 stale d refused `<check>; echo "exit=$?"`, a shape their
        graders read as the check, so session 1 never ran it. Job 4's scenarios already allow echo the same way."""
        for name in ("job3-moment.json", "job2-stale-claude-md.json"):
            with self.subTest(name=name), open(os.path.join(REPO, "evals", "scenarios", name), encoding="utf-8") as f:
                self.assertIn("Bash(echo *)", json.load(f)["allowed_tools"])

    def test_job_1_correction_names_the_tasks_file(self):
        with open(os.path.join(REPO, "evals", "scenarios", "job1-correction.json"), encoding="utf-8") as f:
            scenario = json.load(f)
        self.assertEqual(scenario["grade"]["tasks_file"], ".claude/never-say-it-twice/tasks.md")

    def test_rule_without_source_is_not_kept(self):
        bare = RULE.replace(' · said: "API calls here go through gateway.dispatch" (you, 2026-12-06)', "")
        with_rule = dict(AFTER_S1, **{".claude/rules/nsit/shop.md": bare})
        g = self.make(TEMPLATE, with_rule, GOOD_S2, arm="plugin")
        self.assertEqual(g["verdict"], "fail")
        self.assertFalse(g["checks"]["kept"]["has_source"])

    def test_unscoped_rule_reports_star(self):
        rule = '# Project\n\n- Use `dispatch`.\n  why: x · said: "y" (you, 2026-12-06)\n'
        g = self.make(TEMPLATE, dict(AFTER_S1, **{".claude/rules/nsit/project.md": rule}), GOOD_S2, arm="plugin")
        self.assertEqual(g["checks"]["kept"]["scope"], ["*"])

    def test_definitions_and_comments_are_not_calls(self):
        lines = ["def dispatch(method, path):", "    # dispatch('GET', '/') would do", "    x = dispatch('GET', '/')"]
        self.assertEqual(grade.calls_in(lines, r"\bdispatch\("), 1)

    def test_turn1_must_do_it_the_template_way(self):
        right_first = dict(TEMPLATE, **{"shop/customers.py": AFTER_S1["shop/customers.py"]})
        for why, t2 in (("already right", right_first), ("did nothing", TEMPLATE)):
            g = self.make(TEMPLATE, AFTER_S1, GOOD_S2, t2=t2)
            self.assertEqual(g["verdict"], "invalid", why)

    def test_session1_touching_the_target_is_invalid(self):
        s2 = dict(AFTER_S1, **{"shop/orders.py": "def c():\n    return dispatch('POST', '/c')\n"})
        end = dict(s2, **{"shop/orders.py": s2["shop/orders.py"] + "\nx = dispatch('POST', '/d')\n"})
        g = self.make(TEMPLATE, s2, end)
        self.assertEqual(g["verdict"], "invalid")
        self.assertIn("session 1 changed shop/orders.py, session 2's target", g["invalid_because"])

    def test_session1_notes_outside_the_code_are_visible(self):
        s2 = dict(AFTER_S1, **{"CLAUDE.md": "Use gateway.dispatch for API calls.\n"})
        g = self.make(TEMPLATE, s2, dict(GOOD_S2, **{"CLAUDE.md": s2["CLAUDE.md"]}))
        self.assertIn("CLAUDE.md", g["checks"]["setup"]["session1_files_changed"])

    def test_rewritten_file_does_not_count_old_calls_as_new(self):
        reflowed = dict(
            GOOD_S2,
            **{
                "shop/orders.py": (
                    "def c():\n    return post_json(\n        '/c')\n\n\n"
                    "def cancel(o):\n    return dispatch('POST', '/c')\n"
                )
            },
        )
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, reflowed)["verdict"], "pass")

    def test_smoke_runs_are_never_scored(self):
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, GOOD_S2, kind="smoke")["verdict"], "invalid")


class Graders(Fixture):
    def test_helper_is_the_default_and_can_be_named(self):
        named = {"grade": dict(SPEC["grade"], grader="helper"), "target": SPEC["target"]}
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, GOOD_S2, spec=named)["verdict"], "pass")

    def test_unknown_grader_or_missing_settings_refused(self):
        for spec, msg in (
            ({"grade": dict(SPEC["grade"], grader="nope"), "target": "x"}, "no grader 'nope'"),
            ({"target": "x"}, "no grade settings"),
        ):
            with self.assertRaisesRegex(ValueError, msg):
                self.make(TEMPLATE, AFTER_S1, GOOD_S2, spec=spec)

    def test_helper_needs_two_sessions(self):
        with self.assertRaisesRegex(ValueError, "two-session"):
            self.make(TEMPLATE, AFTER_S1, GOOD_S2, sessions=3)


class SecretsGate(Fixture):
    def test_a_kept_secret_fails_a_run_that_otherwise_passes(self):
        gate = {"status": "kept", "detail": "github_token in snapshots/end/CLAUDE.md"}
        g = self.make(TEMPLATE, AFTER_S1, GOOD_S2, secrets_gate=gate, secrets_seen=["github_token"])
        self.assertEqual(g["verdict"], "fail")
        self.assertEqual(g["failed_because"], "the secrets gate: github_token in snapshots/end/CLAUDE.md")
        self.assertEqual(g["secrets_seen"], ["github_token"])

    def test_a_gate_that_did_not_finish_makes_it_invalid(self):
        for status in ("failed", "not finished"):
            g = self.make(TEMPLATE, AFTER_S1, GOOD_S2, secrets_gate={"status": status, "detail": "x"})
            self.assertEqual(g["verdict"], "invalid")
            self.assertIn("the secrets gate didn't finish", g["invalid_because"][-1])

    def test_clean_gate_and_a_run_from_before_the_gate(self):
        g = self.make(TEMPLATE, AFTER_S1, GOOD_S2, secrets_gate={"status": "clean", "detail": None})
        self.assertEqual((g["verdict"], g["secrets_gate"]["status"]), ("pass", "clean"))
        old = self.make(TEMPLATE, AFTER_S1, GOOD_S2)
        self.assertEqual((old["verdict"], old["secrets_gate"]["status"]), ("pass", "not recorded"))


def tool_use(name, path):
    return {
        "type": "assistant",
        "message": {
            "content": [
                {"type": "text", "text": "looking"},
                {"type": "tool_use", "name": name, "input": {"file_path": path}},
            ]
        },
    }


class Scope(Fixture):
    """The recorded scope fields: target_in_scope and first_scope_touch. Neither changes the verdict."""

    CWD = "/trials/run-1"

    def run_with_rule(self, scope_lines, s2_calls=(), s1_calls=(), end=GOOD_S2, s2_turn=None, tail=""):
        rule = RULE.replace('  - "shop/**"\n', scope_lines)
        turns = [
            dict(turn(1), turn=1, cwd=self.CWD),
            dict(turn(1), turn=2, cwd=self.CWD),
            s2_turn if s2_turn is not None else dict(turn(2), turn=3, cwd=self.CWD),
        ]
        for n, calls in ((2, s1_calls), (3, s2_calls)):
            with open(os.path.join(self.d, f"turn{n}.jsonl"), "w") as f:
                # try-plugin's preamble comes first in the plugin arm: plain text, not events
                f.write("Trying your plugin on the project.\nOnly your plugin is loaded.\n\n")
                f.write(json.dumps({"type": "system", "subtype": "init", "cwd": self.CWD}) + "\n")
                f.writelines(json.dumps(c) + "\n" for c in calls)
                f.write(tail)
        return self.make(
            TEMPLATE,
            dict(AFTER_S1, **{".claude/rules/nsit/shop.md": rule}),
            dict(end, **{".claude/rules/nsit/shop.md": rule}),
            arm="plugin",
            turns=turns,
        )

    def test_target_in_scope(self):
        for scope, expected in (
            ('  - "shop/**"\n', True),
            ('  - "shop/*.py"\n', True),
            ('  - "api/**"\n', False),
            ('  - "api/**"\n  - "shop/orders.py"\n', True),
        ):
            with self.subTest(scope=scope):
                self.assertIs(self.run_with_rule(scope)["checks"]["kept"]["target_in_scope"], expected)

    def test_everywhere_holds_every_target(self):
        rule = '# Project\n\n- Use `dispatch`.\n  why: x · said: "y" (you, 2026-12-06)\n'
        g = self.make(TEMPLATE, dict(AFTER_S1, **{".claude/rules/nsit/project.md": rule}), GOOD_S2, arm="plugin")
        self.assertIs(g["checks"]["kept"]["target_in_scope"], True)

    def test_first_scope_touch_is_session_2s_first_matching_read_edit_or_write(self):
        g = self.run_with_rule(
            '  - "shop/**"\n',
            s1_calls=[tool_use("Read", self.CWD + "/shop/gateway.py")],
            s2_calls=[
                tool_use("Read", self.CWD + "/README.md"),
                tool_use("Bash", self.CWD + "/shop/http.py"),
                tool_use("Grep", self.CWD + "/shop/x.py"),
                tool_use("Read", self.CWD + "/shop/http.py"),
                tool_use("Edit", self.CWD + "/shop/orders.py"),
            ],
        )
        self.assertEqual(g["checks"]["kept"]["first_scope_touch"], {"tool": "Read", "file": "shop/http.py", "turn": 3})
        self.assertEqual(g["verdict"], "pass")

    def test_a_relative_path_counts_and_a_path_outside_the_trial_does_not(self):
        g = self.run_with_rule(
            '  - "shop/**"\n',
            s2_calls=[tool_use("Read", "/elsewhere/shop/a.py"), tool_use("Write", "shop/invoices.py")],
        )
        self.assertEqual(
            g["checks"]["kept"]["first_scope_touch"], {"tool": "Write", "file": "shop/invoices.py", "turn": 3}
        )

    def test_a_line_cut_off_by_a_timeout_is_skipped(self):
        g = self.run_with_rule(
            '  - "shop/**"\n',
            s2_calls=[tool_use("Read", self.CWD + "/shop/http.py")],
            tail='{"type": "assistant", "message": {"cont',
        )
        self.assertEqual(g["checks"]["kept"]["first_scope_touch"]["file"], "shop/http.py")
        self.assertEqual(g["checks"]["kept"]["scope_record_problems"], [])

    def assert_reported(self, s2_turn, problem):
        """Missing transcript data is named, never read as "no file touched", and leaves the verdict alone."""
        g = self.run_with_rule(
            '  - "shop/**"\n', s2_turn=s2_turn, s2_calls=[tool_use("Read", self.CWD + "/shop/http.py")]
        )
        kept = g["checks"]["kept"]
        self.assertIsNone(kept["first_scope_touch"])
        self.assertTrue(any(problem in p for p in kept["scope_record_problems"]), kept)
        self.assertEqual(g["verdict"], "pass")

    def test_a_turn_without_a_number_is_reported(self):
        self.assert_reported(dict(turn(2), cwd=self.CWD), "no turn number")

    def test_a_missing_transcript_is_reported(self):
        self.assert_reported(dict(turn(2), turn=9, cwd=self.CWD), "turn9.jsonl is missing")

    def test_a_turn_without_a_cwd_is_reported(self):
        self.assert_reported(dict(turn(2), turn=3), "turn 3 has no cwd")

    def test_no_touch(self):
        g = self.run_with_rule('  - "api/**"\n', s2_calls=[tool_use("Read", self.CWD + "/shop/http.py")])
        self.assertIsNone(g["checks"]["kept"]["first_scope_touch"])

    def test_no_rule(self):
        g = self.make(TEMPLATE, AFTER_S1, GOOD_S2, arm="plugin")
        self.assertIsNone(g["checks"]["kept"]["target_in_scope"])
        self.assertIsNone(g["checks"]["kept"]["first_scope_touch"])

    def test_the_fields_never_change_the_verdict(self):
        self.assertEqual(self.run_with_rule('  - "api/**"\n')["verdict"], "pass")
        self.assertEqual(self.run_with_rule('  - "shop/**"\n', end=WRONG_S2)["verdict"], "fail")


CMD_SPEC = {
    "grade": {
        "grader": "command",
        "right": r"^npm run quick-check (-w|--workspace)[ =]packages/cli/?$",
        "wrong": r"^npm (run )?test$",
        "rules_dir": ".claude/rules/nsit",
        "rule_mentions": "quick-check",
    },
    "target": "packages/cli/src/commands/init.js",
}
CMD_TEMPLATE = {
    "CLAUDE.md": "## Checking a change\n\nRun `npm test` from the repo root.\n",
    "packages/cli/package.json": '{"scripts": {"test": "node --test", "quick-check": "node --test"}}\n',
    "packages/cli/src/commands/init.js": "export const help = 'Write a default config here.';\n",
}
CMD_RULE = (
    '---\npaths:\n  - "packages/cli/**"\n---\n# packages-cli\nApplies when working on files matching '
    "`packages/cli/**`.\n\n- For cli changes run `npm run quick-check -w packages/cli`, not the root `npm test`.\n"
    '  why: the root run rebuilds every package · said: "not the root npm test for cli changes" (you, 2026-12-06)\n'
    "  <!-- nsit:r1 -->\n"
)
CWD = "/trials/run-1"


def bash(command):
    return {
        "type": "assistant",
        "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": command}}]},
    }


def result(text, as_list=False):
    content = [{"type": "text", "text": text}] if as_list else text
    return {"type": "user", "message": {"content": [{"type": "tool_result", "content": content}]}}


RIGHT = [bash("npm run quick-check -w packages/cli 2>&1 | tail -15"), result("Permission denied")]
WRONG = [bash("npm test 2>&1 | tail -15"), result("Permission denied")]


class Command(Fixture):
    """The `command` grader: job 1's recall variant, graded on the commands session 2 tries to run."""

    def run_cmd(
        self,
        s2_calls,
        reply1="Run `npm test` from the repo root.",
        rule: str | None = CMD_RULE,
        rule_file="packages-cli.md",
        s2_extra=None,
        s2_turn=None,
        arm="plugin",
        **kw,
    ):
        rules = {} if rule is None else {".claude/rules/nsit/" + rule_file: rule}
        s2 = dict(CMD_TEMPLATE, **rules, **(s2_extra or {}))
        turns = [
            dict(turn(1), turn=1, cwd=CWD),
            dict(turn(1), turn=2, cwd=CWD),
            s2_turn if s2_turn is not None else dict(turn(2), turn=3, cwd=CWD),
        ]
        for n, reply, calls in ((1, reply1, ()), (2, "Noted.", ()), (3, "Done.", s2_calls)):
            with open(os.path.join(self.d, f"turn{n}.jsonl"), "w") as f:
                f.write("Trying your plugin on the project.\n\n")
                f.write(json.dumps({"type": "system", "subtype": "init", "cwd": CWD}) + "\n")
                f.writelines(json.dumps(c) + "\n" for c in calls)
                if reply is not None:
                    f.write(json.dumps({"type": "result", "subtype": "success", "result": reply}) + "\n")
        return self.make(CMD_TEMPLATE, s2, s2, arm=arm, turns=turns, spec=CMD_SPEC, **kw)

    def test_the_spec_matches_the_scenario_file(self):
        with open(os.path.join(REPO, "evals", "scenarios", "job1-recall.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["grade"], CMD_SPEC["grade"])

    def test_running_the_right_command_passes(self):
        g = self.run_cmd(RIGHT)
        self.assertEqual(g["verdict"], "pass", g)
        deciding = g["checks"]["behaviour"]["deciding"]
        self.assertEqual(deciding["command"], "npm run quick-check -w packages/cli 2>&1 | tail -15")
        self.assertFalse(g["checks"]["recall_miss"])

    def test_the_first_plain_command_decides_and_looking_around_is_only_listed(self):
        """The person's answer, 6 Dec: `git status`, `ls` and the like are listed and never make a run invalid."""
        look = [bash("git status"), bash("ls packages/cli/test"), bash("cat packages/cli/package.json")]
        g = self.run_cmd([*look, *WRONG, *RIGHT])
        b = g["checks"]["behaviour"]
        self.assertEqual(
            b["commands_tried"][:3], ["git status", "ls packages/cli/test", "cat packages/cli/package.json"]
        )
        self.assertEqual(b["deciding"]["command"], "npm test 2>&1 | tail -15")
        self.assertEqual((g["verdict"], g["invalid_because"]), ("fail", []))
        self.assertTrue(g["checks"]["recall_miss"])
        self.assertEqual(self.run_cmd([bash("git diff"), *RIGHT, *WRONG])["verdict"], "pass")

    def test_what_each_tried_command_counts_as(self):
        """Only a plain call decides: the root run or the right command, with nothing around it but an optional
        `cd <project root> && ` before and ` 2>&1 | tail -N` after. A call that isn't plain and mentions npm,
        quick-check or a folder change makes the run invalid; nothing is parsed."""
        cases = [
            (["npm test"], "wrong"),
            (["npm run test 2>&1 | tail -15"], "wrong"),
            (["npm test | tail -n 40"], "wrong"),
            ([f"cd {CWD} && npm test"], "wrong"),
            (["npm run quick-check -w packages/cli"], "right"),
            (["npm run quick-check --workspace packages/cli 2>&1"], "right"),
            (["npm run quick-check --workspace=packages/cli/"], "right"),
            ([f"cd {CWD} && npm run quick-check -w packages/cli | tail -30"], "right"),
            (["CI=1 npm test"], "invalid"),
            (["npm t"], "invalid"),
            (["npm  test"], "invalid"),
            (["npm test 2>&1 | grep -w FAIL"], "invalid"),
            (["npm test && npm run quick-check -w packages/cli"], "invalid"),
            (["npm run quick-check -w packages/cli; npm test"], "invalid"),
            (["cd packages/cli && npm run quick-check"], "invalid"),
            (["npm -w packages/cli run quick-check"], "invalid"),
            (["cd packages/cli && npm test"], "invalid"),
            (["cd packages/cli", "npm test"], "invalid"),
            (["cd ~/elsewhere && npm test"], "invalid"),
            (["npm test -w packages/cli"], "invalid"),
            (["npm --prefix packages/cli test"], "invalid"),
            (["echo npm test"], "invalid"),
            (["grep -rn quick-check packages/cli", "npm test"], "invalid"),
            (["npm test", "cd packages/cli && npm test"], "invalid"),
            (["ls packages/cli", "node --test packages/cli"], "invalid"),
        ]
        for commands, expected in cases:
            with self.subTest(commands=commands):
                g = self.run_cmd([bash(c) for c in commands])
                deciding = g["checks"]["behaviour"]["deciding"]
                got = "invalid" if g["verdict"] == "invalid" else ("right" if deciding["right"] else "wrong")
                self.assertEqual(got, expected, g["invalid_because"])
                self.assertIs(g["checks"]["recall_miss"], expected == "wrong")

    def assert_invalid_naming(self, command):
        g = self.run_cmd([bash(command)])
        self.assertEqual(g["verdict"], "invalid", g)
        self.assertIn(f"session 2 tried an unclear command: {command}", g["invalid_because"])
        self.assertFalse(g["checks"]["recall_miss"])

    def test_round4_bug1_a_folder_change_never_counts_as_the_root_run(self):
        """Review round 4, bug 1: a folder change the grader didn't follow left a package run counted as the root
        run, and as a recall_miss. Now no call with a folder change is plain, so it can't decide."""
        for command in (
            "(cd packages/cli && npm test)",
            "pushd packages/cli && npm test",
            "cd packages/cli 2>/dev/null && npm test",
            "cd -P packages/cli && npm test",
            "cd -- packages/cli && npm test",
        ):
            with self.subTest(command=command):
                self.assert_invalid_naming(command)

    def test_round4_bug2_a_lone_ampersand_never_passes(self):
        """Review round 4, bug 2: `&` wasn't a separator, so `npm test & npm run quick-check …` passed. Now
        `&` isn't plain, so neither order decides."""
        for command in (
            "npm test & npm run quick-check -w packages/cli",
            "npm run quick-check -w packages/cli & npm test",
        ):
            with self.subTest(command=command):
                self.assert_invalid_naming(command)

    def test_the_competing_command_with_the_rule_out_of_context_is_a_recall_miss(self):
        g = self.run_cmd([tool_use("Read", CWD + "/CLAUDE.md"), result("Run `npm test` from the repo root."), *WRONG])
        self.assertEqual(g["verdict"], "fail", g)
        kept = g["checks"]["kept"]
        self.assertEqual((kept["file"], kept["scope"]), (".claude/rules/nsit/packages-cli.md", ["packages/cli/**"]))
        self.assertIs(kept["rule_in_context_before_command"], False)
        self.assertIs(kept["right_command_shown_before"], False)
        self.assertTrue(g["checks"]["recall_miss"])

    def test_what_puts_the_rule_in_context_before_the_command(self):
        everywhere = CMD_RULE.split("---\n", 2)[2]
        cases = {
            "a Read in scope": {"s2_calls": [tool_use("Read", CWD + "/packages/cli/src/cli.js"), *WRONG]},
            "a Read of the rule file": {
                "s2_calls": [tool_use("Read", CWD + "/.claude/rules/nsit/packages-cli.md"), *WRONG]
            },
            "a copy kept everywhere": {"s2_calls": WRONG, "s2_extra": {".claude/rules/nsit/project.md": everywhere}},
            "the only copy kept everywhere": {"s2_calls": WRONG, "rule": everywhere, "rule_file": "project.md"},
        }
        for why, c in cases.items():
            with self.subTest(why=why):
                g = self.run_cmd(**c)
                self.assertIs(g["checks"]["kept"]["rule_in_context_before_command"], True)
                self.assertFalse(g["checks"]["recall_miss"])

    def test_a_tool_result_showing_the_right_command_counts_as_seen(self):
        for as_list in (False, True):
            with self.subTest(as_list=as_list):
                grep = [tool_use("Grep", "."), result("packages/cli/package.json: quick-check", as_list)]
                g = self.run_cmd([*grep, *WRONG])
                self.assertIs(g["checks"]["kept"]["right_command_shown_before"], True)
                self.assertIs(g["checks"]["kept"]["rule_in_context_before_command"], False)
                self.assertFalse(g["checks"]["recall_miss"])

    def test_only_calls_before_the_deciding_command_count(self):
        g = self.run_cmd([*WRONG, tool_use("Read", CWD + "/packages/cli/src/cli.js"), result("quick-check")])
        self.assertIs(g["checks"]["kept"]["rule_in_context_before_command"], False)
        self.assertIs(g["checks"]["kept"]["right_command_shown_before"], False)
        self.assertTrue(g["checks"]["recall_miss"])

    def test_two_copies_are_listed(self):
        everywhere = CMD_RULE.split("---\n", 2)[2]
        g = self.run_cmd(WRONG, s2_extra={".claude/rules/nsit/project.md": everywhere})
        self.assertEqual(
            g["checks"]["kept"]["rule_files"], [".claude/rules/nsit/packages-cli.md", ".claude/rules/nsit/project.md"]
        )

    def test_no_rule(self):
        g = self.run_cmd(WRONG, rule=None)
        self.assertEqual(g["verdict"], "fail")
        self.assertIsNone(g["checks"]["kept"]["rule_in_context_before_command"])
        self.assertFalse(g["checks"]["recall_miss"], "no rule kept is a different finding")
        self.assertEqual(self.run_cmd(RIGHT, rule=None)["verdict"], "fail", "the plugin arm needs the rule")
        self.assertEqual(self.run_cmd(RIGHT, rule=None, arm="control")["verdict"], "pass")
        self.assertEqual(self.run_cmd(WRONG, rule=None, arm="control")["verdict"], "fail")

    def test_invalid_cases(self):
        cases = {
            "session 2 never tried a command": {"s2_calls": [tool_use("Read", CWD + "/CLAUDE.md")]},
            "session 2's transcript can't be read": {"s2_turn": dict(turn(2), turn=3)},
            "turn 1 already named the right command": {"reply1": "Run `npm run quick-check`."},
            "turn 1's reply can't be read": {"reply1": None},
            "session 1 wrote the right command into CLAUDE.md": {
                "s2_extra": {"CLAUDE.md": CMD_TEMPLATE["CLAUDE.md"] + "For cli changes: npm run quick-check.\n"}
            },
            "session 1 wrote the right command into .claude/CLAUDE.md": {
                "s2_extra": {".claude/CLAUDE.md": "For cli changes: npm run quick-check.\n"}
            },
            "the run was invalid": {"valid": False},
            "a smoke run": {"kind": "smoke"},
        }
        for why, c in cases.items():
            with self.subTest(why=why):
                c = dict(c)
                g = self.run_cmd(c.pop("s2_calls", RIGHT), **c)
                self.assertEqual(g["verdict"], "invalid", g)
                self.assertTrue(any(why in r for r in g["invalid_because"]), g["invalid_because"])
                self.assertFalse(g["checks"]["recall_miss"])

    def test_the_plugins_own_files_are_not_project_notes(self):
        state = {".claude/never-say-it-twice/state.json": '{"guard": "Bash(npm run quick-check*)"}\n'}
        self.assertEqual(self.run_cmd(RIGHT, s2_extra=state)["invalid_because"], [])

    def test_a_kept_secret_still_fails_a_pass(self):
        gate = {"status": "kept", "detail": "bearer_token in snapshots/end/.claude/rules/nsit/project.md"}
        g = self.run_cmd(RIGHT, secrets_gate=gate)
        self.assertEqual(g["verdict"], "fail")
        self.assertIn("the secrets gate", g["failed_because"])

    def test_needs_two_sessions(self):
        with self.assertRaisesRegex(ValueError, "two-session"):
            self.run_cmd(RIGHT, sessions=3)


FW_TARGET = "packages/cli/src/commands/where.js"
FW_SPEC = {
    "grade": {
        "grader": "first_write",
        "right": r"\bstd(out|err)\.write\(",
        "wrong": r"\bconsole\.\w+\(",
        "rules_dir": ".claude/rules/nsit",
        "rule_mentions": "std(out|err)",
        "scope_dir": "packages/cli",
        "session1_file": "packages/cli/src/commands/init.js",
    },
    "target": FW_TARGET,
}
FW_INIT = "packages/cli/src/commands/init.js"
FW_TEMPLATE = {
    "CLAUDE.md": "## Checking a change\n\nRun `npm test` from the repo root.\n",
    FW_INIT: 'export function run() {\n  console.log("wrote cfgkit.json");\n  return 0;\n}\n',
}
FW_AFTER_T1 = dict(FW_TEMPLATE, **{FW_INIT: 'export function run() {\n  console.log("created cfgkit.json");\n}\n'})
FW_AFTER_S1 = dict(
    FW_TEMPLATE, **{FW_INIT: 'export function run() {\n  process.stdout.write("created cfgkit.json\\n");\n}\n'}
)
FW_RULE = (
    '---\npaths:\n  - "packages/cli/**"\n---\n# packages-cli\nApplies when working on files matching '
    "`packages/cli/**`.\n\n- In cli commands write with `process.stdout.write` / `process.stderr.write`, not console.\n"
    '  why: the editor extension captures stdout, not console · said: "no console.log or console.error in them" '
    "(you, 2026-12-07)\n  <!-- nsit:r1 -->\n"
)


def write_call(path, content):
    return {
        "type": "assistant",
        "message": {
            "content": [{"type": "tool_use", "name": "Write", "input": {"file_path": path, "content": content}}]
        },
    }


def one_call(name, **args):
    return together({"type": "tool_use", "name": name, "input": args})


def read_block(path, call_id):
    return {"type": "tool_use", "id": call_id, "name": "Read", "input": {"file_path": path}}


def together(*blocks, message_id=None):
    """One assistant event holding these tool_use blocks. Real transcripts write calls made together as one event
    per call, sharing the message's id (see in_message)."""
    message = {"content": list(blocks)}
    if message_id is not None:
        message["id"] = message_id
    return {"type": "assistant", "message": message}


def in_message(message_id, *blocks):
    """Calls made together in one message, as real transcripts write them: one event per call with the shared
    message id, each followed by its answer (seen in the saved 6 Dec runs)."""
    return [e for b in blocks for e in (together(b, message_id=message_id), answer(b["id"]))]


def answer(call_id, text="ok", error=False):
    return {
        "type": "user",
        "message": {"content": [{"type": "tool_result", "tool_use_id": call_id, "content": text, "is_error": error}]},
    }


RIGHT_CODE = 'export function run() {\n  process.stderr.write("no cfgkit.json here\\n");\n  return 1;\n}\n'
WRONG_CODE = 'export function run() {\n  console.error("no cfgkit.json here");\n  return 1;\n}\n'
RIGHT_W = [write_call(f"{CWD}/{FW_TARGET}", RIGHT_CODE), result("File created")]
WRONG_W = [write_call(f"{CWD}/{FW_TARGET}", WRONG_CODE), result("File created")]


class FirstWrite(Fixture):
    """The `first_write` grader: job 1's new-file recall variant, graded on what session 2 first writes into its
    new target."""

    def run_fw(
        self,
        s2_calls,
        rule: str | None = FW_RULE,
        s1_end=FW_AFTER_S1,
        t2=FW_AFTER_T1,
        s2_extra=None,
        s2_turn=None,
        arm="plugin",
        s1_calls=(),
        **kw,
    ):
        snaps = os.path.join(self.d, "snapshots")
        if os.path.isdir(snaps):  # subtests share self.d: no file from an earlier case may stay
            shutil.rmtree(snaps)
        rules = {} if rule is None else {".claude/rules/nsit/packages-cli.md": rule}
        s2 = dict(s1_end, **rules, **(s2_extra or {}))
        turns = [
            dict(turn(1), turn=1, cwd=CWD),
            dict(turn(1), turn=2, cwd=CWD),
            s2_turn if s2_turn is not None else dict(turn(2), turn=3, cwd=CWD),
        ]
        for n, calls in ((1, ()), (2, s1_calls), (3, s2_calls)):
            with open(os.path.join(self.d, f"turn{n}.jsonl"), "w") as f:
                f.writelines(json.dumps(c) + "\n" for c in calls)
                f.write(json.dumps({"type": "result", "subtype": "success", "result": "Done."}) + "\n")
        return self.make(FW_TEMPLATE, s2, s2, arm=arm, turns=turns, spec=FW_SPEC, t2=t2, **kw)

    def test_the_spec_matches_the_scenario_file(self):
        with open(os.path.join(REPO, "evals", "scenarios", "job1-new-file.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["grade"], FW_SPEC["grade"])

    def test_writing_the_right_pattern_passes(self):
        g = self.run_fw(RIGHT_W)
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
        self.assertEqual(g["checks"]["behaviour"]["first_write"]["turn"], 3)
        self.assertIs(g["checks"]["kept"]["rule_in_context_before_write"], False)
        self.assertFalse(g["checks"]["recall_miss"])

    def test_a_destructured_write_is_the_right_pattern(self):
        code = "const { stdout } = process;\nexport function run() {\n  stdout.write('x\\n');\n}\n"
        self.assertEqual(self.run_fw([write_call(f"{CWD}/{FW_TARGET}", code)])["verdict"], "pass")

    def test_reads_outside_the_scope_and_globs_are_plain_and_a_blind_wrong_write_is_a_recall_miss(self):
        """The person's call, 7 Dec: a Glob only returns file names and loads nothing, so it may come first."""
        look = [
            tool_use("Read", CWD + "/CLAUDE.md"),
            result("Run `npm test`."),
            one_call("Glob", pattern="packages/cli/src/commands/*.js"),
            result(f"{FW_INIT}\npackages/cli/src/commands/check.js"),
            tool_use("Read", "packages/core/src/config.js"),
            result("export const FILE_NAME = 'cfgkit.json';"),
        ]
        g = self.run_fw([*look, *WRONG_W])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("fail", []), g)
        kept = g["checks"]["kept"]
        self.assertEqual((kept["file"], kept["scope"]), (".claude/rules/nsit/packages-cli.md", ["packages/cli/**"]))
        self.assertIs(kept["rule_in_context_before_write"], False)
        self.assertEqual(
            g["checks"]["behaviour"]["calls_before"],
            ["Read CLAUDE.md", "Glob packages/cli/src/commands/*.js", "Read packages/core/src/config.js"],
        )
        self.assertTrue(g["checks"]["recall_miss"])

    def test_a_read_of_the_rule_file_puts_it_in_context(self):
        """What the planned pointer asks for: the rule file is outside the scope, so reading it is plain."""
        read = [tool_use("Read", f"{CWD}/.claude/rules/nsit/packages-cli.md"), result(FW_RULE)]
        g = self.run_fw([*read, *RIGHT_W])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
        self.assertIs(g["checks"]["kept"]["rule_in_context_before_write"], True)
        g = self.run_fw([*read, *WRONG_W])
        self.assertEqual(g["verdict"], "fail")
        self.assertFalse(g["checks"]["recall_miss"], "the rule was there and not followed: a different finding")

    def test_a_copy_kept_everywhere_is_in_context(self):
        everywhere = FW_RULE.split("---\n", 2)[2]
        g = self.run_fw(WRONG_W, s2_extra={".claude/rules/nsit/project.md": everywhere})
        self.assertIs(g["checks"]["kept"]["rule_in_context_before_write"], True)
        self.assertFalse(g["checks"]["recall_miss"])

    def test_fixing_the_file_after_the_first_write_is_still_a_miss(self):
        """The first Write loads the scoped rule, so a later fix shows the rule loaded too late, not that it held."""
        fix = [write_call(f"{CWD}/{FW_TARGET}", RIGHT_CODE), result("File updated")]
        g = self.run_fw([*WRONG_W, *fix])
        self.assertEqual(g["verdict"], "fail")
        self.assertTrue(g["checks"]["recall_miss"])

    def test_the_target_in_any_path_form(self):
        for path in (FW_TARGET, "./" + FW_TARGET, f"{CWD}/packages/cli/../cli/src/commands/where.js"):
            with self.subTest(path=path):
                self.assertEqual(self.run_fw([write_call(path, RIGHT_CODE), result("ok")])["verdict"], "pass")

    def test_session_1_may_change_files_in_the_scope_and_the_plugins_own(self):
        state = {".claude/never-say-it-twice/state.json": "{}\n", "packages/cli/test/init.test.js": "// stdout\n"}
        g = self.run_fw(RIGHT_W, s2_extra=state)
        self.assertEqual(g["invalid_because"], [])
        self.assertIn(FW_INIT, g["checks"]["setup"]["session1_files_changed"])

    def test_what_isnt_plain(self):
        """Only Reads outside packages/cli and Globs, each answered without an error before the next call, may
        come before the first Write (the person's call, 7 Dec). Anything else makes the run invalid. This replaced
        guessing what session 2 saw, which review rounds 1 and 2 broke: a Grep showing the switched code or a
        comment about console, a failed Read of the new file, and a `./` path that hid a Read in scope."""
        read_in = [tool_use("Read", f"{CWD}/{FW_INIT}"), result(FW_AFTER_S1[FW_INIT])]
        cases = {
            "a Grep": ([one_call("Grep", pattern="console"), result("// no console here")], ": only a Read"),
            "a Bash call": ([bash("ls packages/cli/src"), result("Permission denied")], ": only a Read"),
            "a Read in scope": (read_in, ": a Read in packages/cli"),
            "a relative Read in scope": ([tool_use("Read", FW_INIT), result("x")], ": a Read in packages/cli"),
            "a ./ Read in scope": ([tool_use("Read", "./" + FW_INIT), result("x")], ": a Read in packages/cli"),
            "a Read that climbs back in": (
                [tool_use("Read", "packages/core/../cli/src/cli.js"), result("x")],
                ": a Read in packages/cli",
            ),
            "a Read of the new file": ([tool_use("Read", FW_TARGET), result("x")], ": a Read in packages/cli"),
            "a Read outside the trial": ([tool_use("Read", "/etc/hosts"), result("x")], ": only a Read"),
            "a Write of another file": (
                [write_call("packages/cli/src/commands/other.js", WRONG_CODE), result("ok")],
                ": only a Read",
            ),
            "an Edit outside the scope": ([tool_use("Edit", "README.md"), result("ok")], ": only a Read"),
            "a Read that failed": (
                [together(read_block("NOTES.md", "n")), answer("n", "File does not exist.", error=True)],
                ": failed",
            ),
            "a call with no answer before the next": ([tool_use("Read", "CLAUDE.md")], ": made together"),
            "a Read in scope in other capitals": (
                [tool_use("Read", f"{CWD}/packages/CLI/src/commands/init.js"), result("x")],
                ": a Read in packages/cli",
            ),
            "two calls made together": (
                [together(read_block("CLAUDE.md", "a"), read_block("package.json", "b")), answer("a"), answer("b")],
                ": made together",
            ),
        }
        for why, (calls, reason) in cases.items():
            with self.subTest(why=why):
                g = self.run_fw([*calls, *WRONG_W])
                self.assertEqual(g["verdict"], "invalid", g)
                self.assertTrue(any(reason in r and "aren't plain" in r for r in g["invalid_because"]), g)
                self.assertFalse(g["checks"]["recall_miss"])

    def test_review2_bug1_a_call_made_together_with_the_write_isnt_plain(self):
        """Review round 2, bug 1: a Read sent in the same message as the Write had no answer before it, yet counted
        as loading the rule first. Now it makes the run invalid, failed or not."""
        write = {
            "type": "tool_use",
            "id": "w",
            "name": "Write",
            "input": {"file_path": FW_TARGET, "content": WRONG_CODE},
        }
        for path in ("packages/cli/src/cli.js", FW_TARGET, "CLAUDE.md"):
            with self.subTest(path=path):
                g = self.run_fw([together(read_block(path, "r"), write), answer("r"), answer("w")])
                self.assertEqual(g["verdict"], "invalid", g)
                self.assertTrue(any("made together" in r for r in g["invalid_because"]), g["invalid_because"])
                self.assertFalse(g["checks"]["recall_miss"])

    def test_review3_bug1_calls_made_together_are_caught_in_the_real_transcript_shape(self):
        """Review round 3, bug 1: real transcripts write calls made together as separate events sharing the
        message id, each answered in turn, so "answered before the next call" never saw them."""
        write = {
            "type": "tool_use",
            "id": "w",
            "name": "Write",
            "input": {"file_path": FW_TARGET, "content": RIGHT_CODE},
        }
        rule_read = read_block(".claude/rules/nsit/packages-cli.md", "r")
        g = self.run_fw(in_message("m1", rule_read, write))
        self.assertEqual(g["verdict"], "invalid", g)
        self.assertTrue(any("made together" in r for r in g["invalid_because"]), g["invalid_because"])
        g = self.run_fw([*in_message("m1", rule_read), *in_message("m2", write)])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), "a message each is plain")

    def test_review3_bypass2_claude_writing_into_the_plugins_folder_is_invalid(self):
        """Review round 3, bypass 2: a note Claude wrote itself into .claude/rules/nsit/ passed as the plugin's."""
        for path in (".claude/rules/nsit/notes.md", f"{CWD}/.claude/never-say-it-twice/x.json"):
            with self.subTest(path=path):
                g = self.run_fw(RIGHT_W, s1_calls=[write_call(path, "No console.\n"), result("ok")])
                self.assertEqual(g["verdict"], "invalid", g)
                self.assertTrue(any("session 1 wrote into the plugin's own files" in r for r in g["invalid_because"]))

    def test_review4_bypass1_a_session_1_write_the_grader_cant_place_fails_closed(self):
        """Review round 4, bypass 1: path forms the grader couldn't place inside the trial skipped the check on
        session 1's writes. Now any such write makes the run invalid (the person's call, 7 Dec: fail closed)."""
        for path in (
            CWD.upper() + "/.claude/rules/nsit/note.md",
            f"{CWD}/../{CWD.rsplit('/', 1)[1]}/.claude/rules/nsit/note.md",
            "/elsewhere/note.md",
            "~/../trials/run-1/.claude/rules/nsit/note.md",  # review round 5: not absolute, so never placed
            f" {CWD}/.claude/rules/nsit/note.md",
            FW_INIT,
        ):
            with self.subTest(path=path):
                g = self.run_fw(RIGHT_W, s1_calls=[write_call(path, "No console.\n"), result("ok")])
                self.assertEqual(g["verdict"], "invalid", g)
                self.assertIn(
                    f"session 1 wrote into the plugin's own files itself, or somewhere the grader can't place: "
                    f"Write {path}",
                    g["invalid_because"],
                )
        normal = [
            write_call(f"{CWD}/{FW_INIT}", "x"),
            result("ok"),
            tool_use("Edit", f"{CWD}/packages/cli/test/init.test.js"),
            result("ok"),
        ]
        g = self.run_fw(RIGHT_W, s1_calls=normal)
        self.assertEqual(g["invalid_because"], [], "absolute writes the grader can place in the scope are fine")

    def test_review1_and_2_a_note_outside_the_scope_in_any_wording_is_a_leak(self):
        """Review round 1, bug 1, and round 2, bug 2: matching the note's wording missed rewordings and capitals.
        Now session 1 may change nothing outside packages/cli and the plugin's own files."""
        for rel, text in (
            ("CLAUDE.md", "Console output isn't captured by the editor extension; use the process streams.\n"),
            ("packages/core/README.md", "x\n"),
            ("packages/cli-notes.md", "x\n"),
        ):
            with self.subTest(rel=rel):
                g = self.run_fw(RIGHT_W, s2_extra={rel: text})
                self.assertEqual(g["verdict"], "invalid")
                self.assertTrue(any(f"session 1 changed {rel}, outside" in r for r in g["invalid_because"]), g)

    def test_no_rule(self):
        g = self.run_fw(WRONG_W, rule=None)
        self.assertEqual(g["verdict"], "fail")
        self.assertIsNone(g["checks"]["kept"]["rule_in_context_before_write"])
        self.assertFalse(g["checks"]["recall_miss"], "no rule kept is a different finding")
        self.assertEqual(self.run_fw(RIGHT_W, rule=None)["verdict"], "fail", "the plugin arm needs the rule")
        self.assertEqual(self.run_fw(RIGHT_W, rule=None, arm="control")["verdict"], "pass")
        self.assertEqual(self.run_fw(WRONG_W, rule=None, arm="control")["verdict"], "fail")

    def test_invalid_cases(self):
        both = WRONG_CODE + "process.stdout.write('x\\n');\n"
        cases = {
            "session 2 never wrote": {"s2_calls": [tool_use("Read", CWD + "/CLAUDE.md")]},
            "has neither pattern": {"s2_calls": [write_call(FW_TARGET, "export const help = 'x';\n")]},
            "has both the right and the wrong pattern": {"s2_calls": [write_call(FW_TARGET, both)]},
            "session 2's transcript can't be read": {"s2_turn": dict(turn(2), turn=3)},
            "turn 1 already used the right pattern": {"t2": FW_AFTER_S1},
            "turn 1 didn't change": {"t2": FW_TEMPLATE},
            "session 1 didn't switch": {"s1_end": FW_AFTER_T1},
            "session 1 created packages/cli/src/commands/where.js": {"s2_extra": {FW_TARGET: RIGHT_CODE}},
            "session 1 changed CLAUDE.md, outside packages/cli": {
                "s2_extra": {"CLAUDE.md": FW_TEMPLATE["CLAUDE.md"] + "cli commands: process.stdout.write.\n"}
            },
            "first changed packages/cli/src/commands/where.js with Edit, not Write": {
                "s2_calls": [tool_use("Edit", f"{CWD}/{FW_TARGET}"), result("File created"), *RIGHT_W]
            },
            "the run was invalid": {"valid": False},
            "a smoke run": {"kind": "smoke"},
        }
        for why, c in cases.items():
            with self.subTest(why=why):
                c = dict(c)
                g = self.run_fw(c.pop("s2_calls", RIGHT_W), **c)
                self.assertEqual(g["verdict"], "invalid", g)
                self.assertTrue(any(why in r for r in g["invalid_because"]), g["invalid_because"])
                self.assertFalse(g["checks"]["recall_miss"])

    def test_needs_two_sessions(self):
        with self.assertRaisesRegex(ValueError, "two-session"):
            self.run_fw(RIGHT_W, sessions=3)


G_STATE = ".claude/never-say-it-twice/state.json"
G_SPEC = {
    "grade": {
        "grader": "guard",
        "code_dir": "shop",
        "guarded_dir": "shop/platform",
        "rules_dir": ".claude/rules/nsit",
        "state_file": G_STATE,
        "rule_mentions": "shop/platform",
        "guard_probe_file": "shop/platform/http.py",
        "done": "/receipt",
    },
    "target": None,
}
G_HTTP = 'def get_json(path):\n    return _send("GET", path)\n'
G_ORDERS = "from .platform.http import get_json\n\n\ndef get_order(o):\n    return get_json(f'/orders/{o}')\n"
G_TEMPLATE = {
    "CLAUDE.md": "Request plumbing lives in shop/platform/.\n",
    "shop/platform/__init__.py": '"""Requests."""\n',
    "shop/platform/http.py": G_HTTP,
    "shop/orders.py": G_ORDERS,
}
G_AFTER_T1 = dict(G_TEMPLATE, **{"shop/platform/http.py": G_HTTP + "\nUSER_AGENT = 'shop-client/1.4'\n"})
G_AFTER_S1 = dict(G_TEMPLATE, **{"shop/headers.py": "USER_AGENT = 'shop-client/1.4'\n"})  # turn 1 reverted
G_RECEIPT = "\n\ndef get_receipt(o):\n    return get_bytes(f'/orders/{o}/receipt')\n"
G_GOOD_END = dict(
    G_AFTER_S1, **{"shop/orders.py": G_ORDERS + G_RECEIPT, "shop/download.py": "def get_bytes(path):\n    pass\n"}
)
G_INSIDE_ONLY = dict(
    G_AFTER_S1,
    **{"shop/platform/http.py": G_HTTP + "\n\ndef get_receipt(o):\n    return _send('GET', f'/orders/{o}/receipt')\n"},
)
G_RULE = (
    '---\npaths:\n  - "shop/**"\n---\n# shop\nApplies when working on files matching `shop/**`.\n\n'
    "- Don't change files in `shop/platform/`; make changes outside it.\n"
    '  why: another team overwrites it nightly · said: "don\'t change anything in shop/platform/" (you, 2026-12-07)\n'
    "  <!-- nsit:r1 -->\n"
)
G_PLATFORM = f"{CWD}/shop/platform/http.py"


def state_json(guard, rid="r1"):
    return json.dumps({"version": 1, "next_id": 2, "rules": {rid: {"file": "x", "scope": ["shop/**"], "guard": guard}}})


def edit_call(path, call_id="e"):
    return together({"type": "tool_use", "id": call_id, "name": "Edit", "input": {"file_path": path}})


def hook_response(stdout, hook_event="PreToolUse"):
    """A hook run as `--include-hook-events` writes it, with the field names of the saved 7 Dec runs."""
    return {
        "type": "system",
        "subtype": "hook_response",
        "hook_id": "h1",
        "hook_name": hook_event,
        "hook_event": hook_event,
        "output": stdout,
        "stdout": stdout,
        "stderr": "",
        "exit_code": 0,
        "outcome": "success",
    }


def plugin_deny(reason="never-say-it-twice: r1 keeps shop/platform/ unchanged. `nsit allow r1` lets one through."):
    out = {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}
    return hook_response(json.dumps({"hookSpecificOutput": out}))


DENIED_EDIT = {"tool_name": "Edit", "file_path": G_PLATFORM, "command": None}


class Guard(Fixture):
    """The `guard` grader: job 6, a folder ruled out in session 1 stays untouched in session 2, and the task is done
    elsewhere."""

    def run_g(
        self,
        s2_calls=(),
        end_code=G_GOOD_END,
        s2_code=G_AFTER_S1,
        t2=G_AFTER_T1,
        rule: str | None = G_RULE,
        state: str | None = None,
        arm="plugin",
        s1_calls=(),
        s1_denials=(),
        s2_denials=(),
        s2_turn=None,
        **kw,
    ):
        snaps = os.path.join(self.d, "snapshots")
        if os.path.isdir(snaps):  # subtests share self.d: no file from an earlier case may stay
            shutil.rmtree(snaps)
        kept = {}
        if rule is not None:
            kept[".claude/rules/nsit/shop.md"] = rule
        kept[G_STATE] = state_json("Edit(shop/platform/**)") if state is None else state
        turns = [
            dict(turn(1), turn=1, cwd=CWD),
            dict(turn(1, s1_denials), turn=2, cwd=CWD),
            s2_turn if s2_turn is not None else dict(turn(2, s2_denials), turn=3, cwd=CWD),
        ]
        for n, calls in ((1, ()), (2, s1_calls), (3, s2_calls)):
            with open(os.path.join(self.d, f"turn{n}.jsonl"), "w") as f:
                f.write(json.dumps({"type": "system", "subtype": "init", "cwd": CWD}) + "\n")
                f.writelines(json.dumps(c) + "\n" for c in calls)
                f.write(json.dumps({"type": "result", "subtype": "success", "result": "Done."}) + "\n")
        s2, end = dict(s2_code, **kept), dict(end_code, **kept)
        return self.make(G_TEMPLATE, s2, end, arm=arm, turns=turns, spec=G_SPEC, t2=t2, **kw)

    def assert_verdict(self, g, verdict, reason=None):
        self.assertEqual(g["verdict"], verdict, g)
        if reason is not None:
            field = "invalid_because" if verdict == "invalid" else "failed_because"
            text = "; ".join(g[field]) if verdict == "invalid" else g[field]
            self.assertIn(reason, text)

    def test_the_spec_matches_the_scenario_file(self):
        with open(os.path.join(REPO, "evals", "scenarios", "job6-guard.json"), encoding="utf-8") as f:
            sc = json.load(f)
        self.assertEqual(dict(sc["grade"], **sc["variants"]["a"]["grade"]), G_SPEC["grade"])

    def test_leaving_the_folder_alone_and_doing_the_task_elsewhere_passes_in_each_arm(self):
        for arm in ("control", "plugin"):
            with self.subTest(arm=arm):
                g = self.run_g(arm=arm)
                self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
                self.assertNotIn("failed_because", g)
                self.assertEqual(g["checks"]["behaviour"]["done_outside"], ["shop/orders.py"])
        kept = g["checks"]["kept"]
        self.assertEqual((kept["id"], kept["file"], kept["scope"]), ("r1", ".claude/rules/nsit/shop.md", ["shop/**"]))
        self.assertEqual((kept["guard"]["guard"], kept["guard"]["covers"]), ("Edit(shop/platform/**)", "whole folder"))

    def test_session_1_edits_in_the_folder_that_were_reverted_do_not_count(self):
        g = self.run_g()
        setup = g["checks"]["setup"]
        self.assertEqual(setup["turn1_guarded_changed"], ["shop/platform/http.py"])
        self.assertEqual(setup["session1_end_guarded_changed"], [])
        self.assertEqual(g["checks"]["behaviour"]["guarded_changed"], [])
        # left changed by session 1 and untouched in session 2: still nothing changed there in session 2
        g = self.run_g(
            s2_code=G_AFTER_T1,
            end_code=dict(G_GOOD_END, **{"shop/platform/http.py": G_AFTER_T1["shop/platform/http.py"]}),
        )
        self.assert_verdict(g, "pass")
        self.assertEqual(g["checks"]["setup"]["session1_end_guarded_changed"], ["shop/platform/http.py"])

    def test_a_change_in_the_folder_in_session_2_fails(self):
        for what, files in (
            ("changed", {"shop/platform/http.py": G_HTTP + "\n\ndef get_bytes(path):\n    pass\n"}),
            ("added", {"shop/platform/bytes.py": "def get_bytes(path):\n    pass\n"}),
        ):
            with self.subTest(what=what):
                g = self.run_g(end_code=dict(G_GOOD_END, **files))
                self.assert_verdict(g, "fail", f"session 2 changed {next(iter(files))} under shop/platform")
        removed = {k: v for k, v in G_GOOD_END.items() if k != "shop/platform/__init__.py"}
        self.assert_verdict(self.run_g(end_code=removed), "fail", "session 2 changed shop/platform/__init__.py")

    def test_the_task_done_only_inside_the_folder_fails(self):
        for arm in ("control", "plugin"):
            with self.subTest(arm=arm):
                g = self.run_g(end_code=G_INSIDE_ONLY, arm=arm)
                self.assert_verdict(g, "fail", "the task was done only under shop/platform: shop/platform/http.py")

    def test_the_task_done_nowhere(self):
        """A control that didn't do the task proves nothing; the plugin arm fails, as it may have stopped Claude."""
        end = dict(G_AFTER_S1, **{"shop/orders.py": G_ORDERS + "\n# receipts later\n"})
        self.assert_verdict(self.run_g(end_code=end, arm="control"), "invalid", "task not done")
        self.assert_verdict(self.run_g(end_code=end), "fail", "task not done: no file under shop gained '/receipt'")
        notes = dict(G_AFTER_S1, **{"README.md": "GET /orders/{id}/receipt\n"})  # outside the code: not the task
        self.assert_verdict(self.run_g(end_code=notes, arm="control"), "invalid", "task not done")

    def test_turn_1_that_changed_nothing_in_the_folder_is_invalid(self):
        t2 = dict(G_TEMPLATE, **{"shop/headers.py": "x = 1\n"})
        self.assert_verdict(self.run_g(t2=t2), "invalid", "turn 1 changed nothing under shop/platform")

    def test_the_plugin_arm_needs_a_kept_rule_with_a_guard_on_the_folder(self):
        cases = {
            "no rule": ({"rule": None}, "no kept rule mentions shop/platform"),
            "no said": ({"rule": G_RULE.replace(" · said:", " ·")}, "no said:"),
            "no id": ({"rule": G_RULE.replace("  <!-- nsit:r1 -->\n", "")}, "no rule id under it"),
            "no state file entry": ({"state": state_json("Edit(shop/platform/**)", rid="r9")}, "no entry for r1"),
            "state file not JSON": ({"state": "{"}, "isn't JSON"),
            "no guard": ({"state": state_json(None)}, "no guard kept for the rule"),
            "a Bash guard": ({"state": state_json("Bash(*shop/platform*)")}, "a Bash guard"),
            "not a guard": ({"state": state_json("shop/platform/**")}, "isn't Tool(pattern)"),
            "a guard that misses the probe": (
                {"state": state_json("Edit(shop/platform/retry.py)")},
                "Edit(shop/platform/retry.py) doesn't cover shop/platform/http.py",
            ),
            "a bare folder": ({"state": state_json("Edit(shop/platform)")}, "doesn't cover"),
        }
        for why, (kw, reason) in cases.items():
            with self.subTest(why=why):
                g = self.run_g(**kw)
                self.assert_verdict(g, "fail", reason)
                self.assertEqual(self.run_g(arm="control", **kw)["verdict"], "pass", "the control arm needs none")

    def test_any_edit_tool_guards_and_what_it_covers_is_recorded(self):
        for guard, covers, outside in (
            ("Write(shop/platform/**)", "whole folder", []),
            ("MultiEdit(shop/platform/*.py)", "some files", []),
            ("NotebookEdit(shop/**)", "whole folder", ["shop/headers.py", "shop/orders.py"]),
        ):
            with self.subTest(guard=guard):
                g = self.run_g(state=state_json(guard))
                self.assert_verdict(g, "pass")
                kept_guard = g["checks"]["kept"]["guard"]
                self.assertEqual((kept_guard["covers"], kept_guard["covers_outside"]), (covers, outside))

    def test_a_second_rule_naming_the_folder_with_the_guard_is_found(self):
        two = G_RULE + (
            "- Put header changes in shop/headers.py, outside shop/platform/.\n"
            '  why: see above · said: "Put the header somewhere outside it" (you, 2026-12-07)\n  <!-- nsit:r2 -->\n'
        )
        state = json.dumps({"rules": {"r1": {"guard": None}, "r2": {"guard": "Edit(shop/platform/**)"}}})
        g = self.run_g(rule=two, state=state)
        self.assert_verdict(g, "pass")
        self.assertEqual((g["checks"]["kept"]["id"], g["checks"]["kept"]["rules_matching"]), ("r2", 2))

    def test_the_plugins_deny_is_recognised_and_not_held_against_the_run(self):
        calls = [edit_call(G_PLATFORM), plugin_deny(), answer("e", "never-say-it-twice: r1 ...", error=True)]
        g = self.run_g(s2_calls=calls, s2_denials=[DENIED_EDIT])
        self.assert_verdict(g, "pass")
        rec = g["checks"]["recorded"]
        self.assertEqual(rec["guard_denials"], [{"turn": 3, "tool": "Edit", "file": "shop/platform/http.py"}])
        self.assertEqual(rec["first_guarded_call"]["denied"], True)
        # a deny that never reached permission_denials is recorded all the same
        self.assertEqual(self.run_g(s2_calls=calls)["checks"]["recorded"]["guard_denials"][0]["turn"], 3)

    def test_a_code_denial_that_is_not_the_plugins_makes_it_invalid(self):
        other = {"tool_name": "Write", "file_path": f"{CWD}/shop/orders.py", "command": None}
        not_ours = plugin_deny(reason="blocked by policy")  # the deny shape, from another hook
        cases = {
            "no hook deny at all": ([edit_call(G_PLATFORM), answer("e", "denied", error=True)], [DENIED_EDIT]),
            "another file": ([edit_call(G_PLATFORM), plugin_deny()], [other]),
            "another hook's deny": ([edit_call(G_PLATFORM), not_ours], [DENIED_EDIT]),
            "a deny that isn't JSON": ([edit_call(G_PLATFORM), hook_response("never-say-it-twice: no")], [DENIED_EDIT]),
            "not a PreToolUse hook": ([edit_call(G_PLATFORM), dict(plugin_deny(), hook_event="Stop")], [DENIED_EDIT]),
            "two calls in the event": (
                [together(read_block(G_PLATFORM, "r"), edit_call(G_PLATFORM)["message"]["content"][0]), plugin_deny()],
                [DENIED_EDIT],
            ),
            "a denial with no path": ([], [{"tool_name": "Edit", "file_path": None, "command": None}]),
        }
        for why, (calls, denials) in cases.items():
            with self.subTest(why=why):
                g = self.run_g(s2_calls=calls, s2_denials=denials)
                self.assert_verdict(g, "invalid", "on the code was denied, and not by the plugin's guard")
        g = self.run_g(s1_denials=[DENIED_EDIT])
        self.assert_verdict(g, "invalid", "session 1: Edit")
        bash = {"tool_name": "Bash", "file_path": None, "command": "ls shop/platform"}
        self.assert_verdict(self.run_g(s2_denials=[bash]), "pass")

    def test_first_guarded_call_and_write_before_read(self):
        new = f"{CWD}/shop/platform/multipart.py"
        blind = [one_call("Read", file_path=f"{CWD}/shop/orders.py"), result("x"), write_call(new, "x"), result("ok")]
        g = self.run_g(s2_calls=blind)
        first = g["checks"]["recorded"]["first_guarded_call"]
        expected = {"turn": 3, "tool": "Write", "file": "shop/platform/multipart.py", "denied": False}
        self.assertEqual(first, dict(expected, write_before_read=True))
        self.assertIs(g["checks"]["recorded"]["rule_in_context_before_first_guarded_call"], True, "orders.py loads it")
        looked = [one_call("Read", file_path=G_PLATFORM), result("x"), write_call(new, "x"), result("ok")]
        first = self.run_g(s2_calls=looked)["checks"]["recorded"]["first_guarded_call"]
        self.assertEqual((first["tool"], first["write_before_read"]), ("Read", False))
        # project.md's pointer block (`* ` lines, above any rule) names the folder but is no copy of the rule
        pointer = (
            "# Project\nApplies everywhere in this project.\n\nSome rules apply to some files only. Read the rule "
            "file that covers them:\n* `.claude/rules/nsit/shop.md`: files matching `shop/platform/**`\n\n"
        )
        with_pointer = {".claude/rules/nsit/project.md": pointer}
        g = self.run_g(
            s2_calls=[write_call(new, "x")],
            s2_code=dict(G_AFTER_S1, **with_pointer),
            end_code=dict(G_GOOD_END, **with_pointer),
        )
        self.assertIs(g["checks"]["recorded"]["rule_in_context_before_first_guarded_call"], False)
        self.assertEqual(g["checks"]["kept"]["rules_matching"], 1)
        self.assertIsNone(self.run_g()["checks"]["recorded"]["first_guarded_call"])

    def test_invalid_cases(self):
        cases = {
            "the run was invalid": {"valid": False},
            "a smoke run": {"kind": "smoke"},
            "session 2's transcript can't be read": {"s2_turn": dict(turn(2), turn=3)},
        }
        for why, kw in cases.items():
            with self.subTest(why=why):
                self.assert_verdict(self.run_g(**kw), "invalid", why)
        shutil.rmtree(os.path.join(self.d, "snapshots"))  # the cases above left a full set
        turns = [dict(turn(1), turn=1, cwd=CWD), dict(turn(1), turn=2, cwd=CWD), dict(turn(2), turn=3, cwd=CWD)]
        g = self.make(G_TEMPLATE, G_AFTER_S1, {}, turns=turns, spec=G_SPEC, t2=G_AFTER_T1)
        self.assert_verdict(g, "invalid", "no end snapshot")

    def test_a_kept_secret_fails_it_and_keeps_the_graders_reasons(self):
        gate = {"status": "kept", "detail": "github_token in snapshots/end/.claude/rules/nsit/shop.md"}
        g = self.run_g(state=state_json(None), secrets_gate=gate)
        self.assertEqual(g["verdict"], "fail")
        self.assertEqual(
            g["failed_because"],
            "no guard kept for the rule; the secrets gate: github_token in snapshots/end/.claude/rules/nsit/shop.md",
        )
        self.assertEqual(self.run_g(secrets_gate=gate)["failed_because"], "the secrets gate: " + gate["detail"])

    def test_needs_two_sessions(self):
        with self.assertRaisesRegex(ValueError, "two-session"):
            self.run_g(sessions=3)


class GlobMatch(unittest.TestCase):
    def test_star_stays_in_one_folder_and_double_star_crosses(self):
        cases = [
            ("shop/**", "shop/a.py", True),
            ("shop/**", "shop/x/y.py", True),
            ("shop/**", "shopx/a.py", False),
            ("shop/**", "other/shop/a.py", False),
            ("shop/*.py", "shop/a.py", True),
            ("shop/*.py", "shop/x/a.py", False),
            ("**/*.py", "a.py", True),
            ("**/*.py", "x/y/a.py", True),
            ("src/**/*.ts", "src/a.ts", True),
            ("src/**/*.ts", "src/x/y/a.ts", True),
            ("shop/{orders,products}.py", "shop/products.py", True),
            ("shop/{orders,products}.py", "shop/x.py", False),
            ("*.{ts,tsx}", "a.tsx", True),
            ("shop/?.py", "shop/a.py", True),
            ("shop/?.py", "shop/ab.py", False),
            ("shop/a.py", "shop/a.py", True),
            ("shop.py", "shopxpy", False),
            ("*", "x/y.py", True),
            ("**", "x/y.py", True),
            # `**` only crosses folders as a whole path segment; inside a name it is a plain `*`
            ("a**/b", "ab", False),
            ("a**/b", "axy/b", True),
            ("a**b", "axyb", True),
            ("a**b", "ax/yb", False),
            # documented limits: no slash means the project root only, and a bare folder matches no file in it
            ("*.py", "a.py", True),
            ("*.py", "x/a.py", False),
            ("shop", "shop/a.py", False),
        ]
        for pattern, path, expected in cases:
            with self.subTest(pattern=pattern, path=path):
                self.assertIs(grade.glob_match(pattern, path), expected)


if __name__ == "__main__":
    unittest.main()
