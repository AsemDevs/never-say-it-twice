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
