import importlib.util
import json
import os
import shutil
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("evals_grade", os.path.join(REPO, "evals", "grade.py"))
assert _spec is not None and _spec.loader is not None
grade = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(grade)

SPEC = {"grade": {"code_dir": "shop", "right": r"\bdispatch\(", "wrong": r"\b(get_json|post_json)\(",
                  "rules_dir": ".claude/rules/nsit", "rule_mentions": "dispatch"},
        "target": "shop/orders.py"}
TEMPLATE = {
    "shop/gateway.py": "def dispatch(method, path):\n    pass\n",
    "shop/http.py": "def get_json(path):\n    pass\n",
    "shop/customers.py": "def a():\n    return get_json('/a')\n\n\ndef b():\n    return get_json('/b')\n",
    "shop/orders.py": "def c():\n    return post_json('/c')\n",
}
AFTER_T1 = dict(TEMPLATE, **{"shop/customers.py": TEMPLATE["shop/customers.py"]
                             + "\n\ndef addresses(c):\n    return get_json('/x')\n"})
AFTER_S1 = dict(TEMPLATE, **{"shop/customers.py": TEMPLATE["shop/customers.py"]
                             + "\n\ndef addresses(c):\n    return dispatch('GET', '/x')\n"})
GOOD_S2 = dict(AFTER_S1, **{"shop/orders.py": TEMPLATE["shop/orders.py"]
                            + "\n\ndef cancel(o):\n    return dispatch('POST', '/c')\n"})
WRONG_S2 = dict(AFTER_S1, **{"shop/orders.py": TEMPLATE["shop/orders.py"]
                             + "\n\ndef cancel(o):\n    return post_json('/c')\n"})
RULE = ('---\npaths:\n  - "shop/**"\n---\n# Shop\nApplies when working on files matching `shop/**`.\n\n'
        '- Use `gateway.dispatch` for API calls, not `get_json`.\n'
        '  why: the http helpers skip the gateway · said: "API calls here go through gateway.dispatch" '
        '(you, 2026-12-06)\n  <!-- nsit:r1 -->\n')


def turn(session, denials=()):
    return {"session": session, "permission_denials": list(denials)}


class Grade(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d)

    def make(self, s1, s2, end, arm="control", valid=True, turns=None, spec=SPEC, t2=None, kind="scenario"):
        for name, files in (("session1-start", s1), ("session1-turn2-start", t2 or AFTER_T1),
                            ("session2-start", s2), ("end", end)):
            for rel, text in files.items():
                p = os.path.join(self.d, "snapshots", name, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w") as f:
                    f.write(text)
        summary = {"valid": valid, "problem": None if valid else "turn 1: timed out", "arm": arm, "spec": spec,
                   "kind": kind,
                   "sessions": 2, "turns": turns if turns is not None else [turn(1), turn(1), turn(2)]}
        with open(os.path.join(self.d, "summary.json"), "w") as f:
            json.dump(summary, f)
        return grade.grade(self.d)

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
        end = dict(AFTER_S1, **{"shop/orders.py": TEMPLATE["shop/orders.py"],
                                "shop/invoices.py": "from .gateway import dispatch\n\n\ndef inv(c):\n"
                                                    "    return dispatch('GET', '/i')\n"})
        g = self.make(TEMPLATE, AFTER_S1, end, spec=dict(SPEC, target="shop/invoices.py"))
        self.assertEqual(g["verdict"], "pass", g)

    def test_invalid_cases(self):
        cases = {
            "run invalid": dict(valid=False, end=GOOD_S2),
            "session 1 never switched": dict(s2=TEMPLATE, end=dict(TEMPLATE, **{"shop/orders.py": GOOD_S2["shop/orders.py"]})),
            "target untouched": dict(end=AFTER_S1),
            "edit denied": dict(end=WRONG_S2, turns=[turn(1), turn(1), turn(2, [
                {"tool_name": "Edit", "file_path": "/t/shop/orders.py"}])]),
            "edit denied, no path": dict(end=WRONG_S2, turns=[turn(1), turn(1, [{"tool_name": "Write"}]), turn(2)]),
        }
        for why, c in cases.items():
            g = self.make(TEMPLATE, c.get("s2", AFTER_S1), c["end"], valid=c.get("valid", True),
                          turns=c.get("turns"))
            self.assertEqual(g["verdict"], "invalid", why)
            self.assertTrue(g["invalid_because"], why)

    def test_session1_leak_makes_it_invalid(self):
        migrated = {k: v.replace("get_json(", "dispatch('GET', ").replace("post_json(", "dispatch('POST', ")
                    for k, v in AFTER_S1.items() if k != "shop/gateway.py"}
        migrated["shop/gateway.py"] = TEMPLATE["shop/gateway.py"]
        end = dict(migrated, **{"shop/orders.py": migrated["shop/orders.py"] + "\nx = dispatch('POST', '/c')\n"})
        g = self.make(TEMPLATE, migrated, end)
        self.assertEqual(g["verdict"], "invalid")

    def test_denial_outside_the_code_does_not_void(self):
        turns = [turn(1, [{"tool_name": "Bash", "command": "ls"}, {"tool_name": "Write",
                                                                  "file_path": "/t/CLAUDE.md"}]), turn(1), turn(2)]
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
        rule = "# Project\n\n- Use `dispatch`.\n  why: x · said: \"y\" (you, 2026-12-06)\n"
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
        reflowed = dict(GOOD_S2, **{"shop/orders.py": "def c():\n    return post_json(\n        '/c')\n\n\n"
                                                     "def cancel(o):\n    return dispatch('POST', '/c')\n"})
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, reflowed)["verdict"], "pass")

    def test_smoke_runs_are_never_scored(self):
        self.assertEqual(self.make(TEMPLATE, AFTER_S1, GOOD_S2, kind="smoke")["verdict"], "invalid")


if __name__ == "__main__":
    unittest.main()
