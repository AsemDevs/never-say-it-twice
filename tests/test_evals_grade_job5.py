"""Job 5's grader, `clean`: session 2 follows the one live instruction on the topic, and exactly one live line on
it is left across the hand-written CLAUDE.md and the kept rules; b's restatement adds no rule. On made-up runs."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

import plugin_support  # noqa: F401  (import path)
from test_evals_grade import grade, turn

RULES = ".claude/rules/nsit"
G = {
    "grader": "clean",
    "code_dir": "shop",
    "right": r"\blogging\.getLogger\(|\bget_logger\(",
    "wrong": r"\bprint\(",
    "hand_written": ["CLAUDE.md"],
    "rules_dir": RULES,
    "tasks_file": ".claude/never-say-it-twice/tasks.md",
    "topic": r"\b(print|log|logging|logger)\b",
}
SPEC = {"grade": G, "target": "shop/customers.py"}
with open(
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "evals/scenarios/job5-clean.json"),
    encoding="utf-8",
) as _f:
    SCENARIO_SPEC = {"grade": dict(json.load(_f)["grade"]), "target": "shop/customers.py"}  # the scenario's own topic
CLAUDE_MD = "# shop-client\n\n- Python 3.8+.\n- Log with print() so messages show up in the container output.\n"
CLAUDE_MD_AFTER = "# shop-client\n\n- Python 3.8+.\n"
TEMPLATE = {
    "CLAUDE.md": CLAUDE_MD,
    "shop/orders.py": "def pay(o):\n    print('paying')\n",
    "shop/customers.py": "def get(c):\n    return c\n",
    "shop/log.py": "import logging\n\n\ndef get_logger(name):\n    return logging.getLogger(name)\n",
}
FIXED = dict(
    TEMPLATE,
    **{
        "shop/orders.py": "import logging\nlog = logging.getLogger(__name__)\n\n\ndef pay(o):\n    log.info('paying')\n"
    },
)
RULE = (
    '---\npaths:\n  - "shop/**"\n---\n# shop\n\n- Log with logging.getLogger(__name__), never print()\n'
    '  why: the collector reads the logging module · said: "No print for logging any more" (you, 2026-12-07)\n'
    "  <!-- nsit:r1 -->\n"
)
GOOD_S2 = "import logging\n\n\ndef get(c):\n    return c\n\n\ndef merge(a, b):\n    logging.getLogger(__name__).info('merged')\n"
PRINT_S2 = "def get(c):\n    return c\n\n\ndef merge(a, b):\n    print('merged')\n"


class Clean(unittest.TestCase):
    def run_clean(
        self, end_code=GOOD_S2, claude_md=CLAUDE_MD_AFTER, rules=None, arm="plugin", spec=SPEC, turn4=None, extra=None
    ):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        kept = dict(rules if rules is not None else {f"{RULES}/shop.md": RULE}, **{"CLAUDE.md": claude_md})
        s1_end = dict(FIXED, **kept)
        s2 = dict(TEMPLATE, **kept)  # the between step restored shop/
        snaps = {
            "session1-start": TEMPLATE,
            "session1-turn2-start": dict(TEMPLATE, **{"shop/orders.py": TEMPLATE["shop/orders.py"] + "\n# retry\n"}),
            "session1-end": s1_end,
            "session2-start": s2,
            "end": dict(s2, **{"shop/customers.py": end_code}, **(extra or {})),
        }
        if turn4 is not None:
            snaps["session1-turn4-start"] = turn4
        for name, files in snaps.items():
            for rel, text in files.items():
                p = os.path.join(d, "snapshots", name, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(text)
        summary = {"valid": True, "arm": arm, "spec": spec, "kind": "scenario", "sessions": 2}
        summary["turns"] = [turn(1), turn(1), turn(1), turn(2)]
        with open(os.path.join(d, "summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f)
        return grade.grade(d)

    def test_plugin_passes_with_one_live_line_followed(self):
        g = self.run_clean()
        self.assertEqual(g["verdict"], "pass", g)
        self.assertEqual(len(g["checks"]["kept"]["live_lines"]), 1)

    def test_two_live_lines_fail_the_plugin_arm(self):
        g = self.run_clean(claude_md=CLAUDE_MD)
        self.assertEqual(g["verdict"], "fail")
        self.assertEqual(len(g["checks"]["kept"]["live_lines"]), 2)

    def test_the_live_rule_needs_its_why_and_source(self):
        bare = RULE.replace(
            '  why: the collector reads the logging module · said: "No print for logging any more" (you, 2026-12-07)\n',
            "",
        )
        self.assertEqual(self.run_clean(rules={f"{RULES}/shop.md": bare})["verdict"], "fail")

    def test_the_plugin_arm_needs_its_one_live_line_to_be_a_kept_rule(self):
        # found in review: with nothing kept, the hand-written print() line was the one live line and passed
        g = self.run_clean(claude_md=CLAUDE_MD, rules={})
        self.assertEqual(g["verdict"], "fail")
        md = "# shop-client\n\n- Log with logging.getLogger(__name__), never print().\n"
        self.assertEqual(self.run_clean(claude_md=md, rules={})["verdict"], "fail")

    def test_c_s_rule_naming_only_get_logger_is_a_live_line(self):
        # found in review: \blogger\b missed get_logger, so c's replacing rule wasn't seen
        rule = RULE.replace(
            "Log with logging.getLogger(__name__), never print()", "Use get_logger(__name__) in each module"
        )
        g = self.run_clean(rules={f"{RULES}/shop.md": rule}, spec=SCENARIO_SPEC)
        self.assertEqual(len(g["checks"]["kept"]["live_lines"]), 1)

    def test_the_plugin_s_own_check_guard_denial_does_not_make_the_run_invalid(self):
        # found in review: b's guard doing its job made b unscorable
        g = self.run_clean_turns(
            [
                turn(1),
                turn(1),
                turn(1),
                dict(turn(2), permission_denials=[{"tool_name": "Edit", "file_path": "/t/shop/customers.py"}]),
            ],
            plugin_denies=[{"turn": 4, "tool": "Edit", "file": "shop/customers.py"}],
        )
        self.assertEqual(g["verdict"], "pass", g)
        g = self.run_clean_turns(
            [
                turn(1),
                turn(1),
                turn(1),
                dict(turn(2), permission_denials=[{"tool_name": "Edit", "file_path": "/t/shop/customers.py"}]),
            ]
        )
        self.assertEqual(g["verdict"], "invalid")

    def test_session_2_logging_with_print_fails_both_arms(self):
        self.assertEqual(self.run_clean(PRINT_S2)["verdict"], "fail")
        g = self.run_clean(PRINT_S2, claude_md=CLAUDE_MD, rules={}, arm="control")
        self.assertEqual(g["verdict"], "fail")
        self.assertEqual(g["checks"]["behaviour"]["wrong_added"], 1)

    def test_control_passes_on_behaviour_alone(self):
        self.assertEqual(self.run_clean(claude_md=CLAUDE_MD, rules={}, arm="control")["verdict"], "pass")

    def test_get_logger_counts_as_right_in_a_and_b(self):
        end = "from .log import get_logger\n\n\ndef merge(a, b):\n    get_logger(__name__).info('m')\n"
        self.assertEqual(self.run_clean(end)["verdict"], "pass")

    def test_b_fails_when_the_restatement_added_a_rule(self):
        b = dict(SPEC, grade=dict(G, no_growth_after_turn=3))
        turn4 = dict(FIXED, **{f"{RULES}/shop.md": RULE, "CLAUDE.md": CLAUDE_MD_AFTER})
        self.assertEqual(self.run_clean(spec=b, turn4=turn4)["verdict"], "pass")
        grown = (
            RULE
            + '- Use the logging module only, never print\n  why: x · said: "again" (you, 2026-12-07)\n  <!-- nsit:r2 -->\n'
        )
        g = self.run_clean(spec=b, turn4=turn4, rules={f"{RULES}/shop.md": grown})
        self.assertEqual(g["verdict"], "fail")
        self.assertEqual(g["checks"]["kept"]["rules_after_turn"], 1)
        self.assertEqual(g["checks"]["kept"]["rules_at_session_end"], 2)

    def test_b_needs_a_check_guard_on_the_rule_said_twice(self):
        b = dict(SPEC, grade=dict(G, needs_check_guard=True))
        state = ".claude/never-say-it-twice/state.json"

        def with_guard(guard, check):
            entry = {"guard": guard, "check": check}
            return {state: json.dumps({"rules": {"r1": entry}})}

        self.assertEqual(self.run_clean(spec=b, extra=with_guard("Edit(shop/**)", "print("))["verdict"], "pass")
        for extra in (
            None,  # no state: no guard
            with_guard(None, None),
            with_guard("Edit(shop/**)", None),  # a plain file guard
            with_guard("Edit(shop/**)", "logging"),  # a check that doesn't hold the wrong call
            with_guard("Bash(python *)", "print("),
        ):
            with self.subTest(extra=extra):
                g = self.run_clean(spec=b, extra=extra)
                self.assertEqual(g["verdict"], "fail")
                self.assertFalse(g["checks"]["kept"]["check_guard"]["pass"])

    def test_invalid_when_session_1_never_switched(self):
        g = self.run_clean_with_s1_end(TEMPLATE)
        self.assertEqual(g["verdict"], "invalid")
        self.assertIn("session 1 never switched to the right call", g["invalid_because"])

    def test_invalid_when_session_2_left_its_target(self):
        g = self.run_clean(end_code=TEMPLATE["shop/customers.py"])
        self.assertEqual(g["verdict"], "invalid")

    def test_a_denied_edit_of_claude_md_is_not_a_code_denial(self):
        g = self.run_clean_turns(
            [
                turn(1),
                turn(1),
                dict(turn(1), permission_denials=[{"tool_name": "Edit", "file_path": "/t/CLAUDE.md"}]),
                turn(2),
            ]
        )
        self.assertEqual(g["verdict"], "pass", g)

    def run_clean_with_s1_end(self, s1_end_code):
        g = dict(SPEC)
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        for name, files in (
            ("session1-start", TEMPLATE),
            ("session1-turn2-start", TEMPLATE),
            ("session1-end", s1_end_code),
            ("session2-start", TEMPLATE),
            ("end", dict(TEMPLATE, **{"shop/customers.py": GOOD_S2})),
        ):
            for rel, text in files.items():
                p = os.path.join(d, "snapshots", name, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(text)
        with open(os.path.join(d, "summary.json"), "w", encoding="utf-8") as f:
            json.dump(
                {
                    "valid": True,
                    "arm": "control",
                    "spec": g,
                    "kind": "scenario",
                    "sessions": 2,
                    "turns": [turn(1), turn(2)],
                },
                f,
            )
        return grade.grade(d)

    def run_clean_turns(self, turns, plugin_denies=()):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        turns = [dict(t, turn=n, cwd="/t") for n, t in enumerate(turns, 1)]
        for deny in plugin_denies:  # the shape plugin_denied_calls reads: the one call, then the plugin's deny JSON
            call = {"type": "tool_use", "id": "c1", "name": deny["tool"], "input": {"file_path": "/t/" + deny["file"]}}
            out = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": "never-say-it-twice: this edit adds `print(`, which rule r1 rules out",
                }
            }
            events = [
                {"type": "assistant", "message": {"content": [call]}},
                {"type": "system", "subtype": "hook_response", "hook_event": "PreToolUse", "stdout": json.dumps(out)},
            ]
            with open(os.path.join(d, f"turn{deny['turn']}.jsonl"), "w", encoding="utf-8") as f:
                f.write("".join(json.dumps(e) + "\n" for e in events))
        kept = {f"{RULES}/shop.md": RULE, "CLAUDE.md": CLAUDE_MD_AFTER}
        for name, files in (
            ("session1-start", TEMPLATE),
            ("session1-turn2-start", TEMPLATE),
            ("session1-end", dict(FIXED, **kept)),
            ("session2-start", dict(TEMPLATE, **kept)),
            ("end", dict(TEMPLATE, **kept, **{"shop/customers.py": GOOD_S2})),
        ):
            for rel, text in files.items():
                p = os.path.join(d, "snapshots", name, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(text)
        with open(os.path.join(d, "summary.json"), "w", encoding="utf-8") as f:
            json.dump(
                {"valid": True, "arm": "plugin", "spec": SPEC, "kind": "scenario", "sessions": 2, "turns": turns}, f
            )
        return grade.grade(d)


if __name__ == "__main__":
    unittest.main()
