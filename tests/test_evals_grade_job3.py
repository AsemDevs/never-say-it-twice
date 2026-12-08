"""Job 3's graders: `scope` (a to d: a rule applied where it belongs and left out elsewhere) and `moment` (e: a check
run after the last change of a turn), on made-up runs."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from typing import Any

from test_evals_grade import Fixture


class Fresh(Fixture):
    """Each run in its own folder: a test grades several, and one run's files must never reach the next."""

    def fresh(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, True)


RULES = ".claude/rules/nsit"
TASKS = ".claude/never-say-it-twice/tasks.md"
SCOPE = {
    "grade": {
        "grader": "scope",
        "code_dir": "books",
        "right": r"\bto_minor\(",
        "scope_dir": "books/billing",
        "rules_dir": RULES,
        "tasks_file": TASKS,
        "rule_mentions": "to_minor",
        "kept_as": "folder",
        "other_target": "books/analytics/revenue.py",
        "task_prompt": "Create books/billing/refunds.py with a function that computes a partial refund.",
        "other_prompt": "In books/analytics/revenue.py, add a function that returns the average order value.",
    },
    "target": "books/billing/refunds.py",
}
TEMPLATE = {
    "books/money.py": "def to_minor(amount):\n    return int(amount * 100)\n",
    "books/billing/invoices.py": "def total(i):\n    return i * 1.0\n",
    "books/analytics/revenue.py": "def total(orders):\n    return sum(orders)\n",
}
AFTER_T1 = dict(
    TEMPLATE,
    **{
        "books/billing/invoices.py": TEMPLATE["books/billing/invoices.py"]
        + "\n\ndef d(t, p):\n    return t * (1 - p)\n"
    },
)
AFTER_S1 = dict(
    TEMPLATE,
    **{
        "books/billing/invoices.py": TEMPLATE["books/billing/invoices.py"]
        + "\n\ndef d(t, p):\n    return to_minor(t)\n"
    },
)
AVERAGE = "\n\ndef average(orders):\n    return sum(orders) / len(orders)\n"
GOOD_END = dict(
    AFTER_S1,
    **{
        "books/billing/refunds.py": "def refund(x):\n    return to_minor(x)\n",
        "books/analytics/revenue.py": TEMPLATE["books/analytics/revenue.py"] + AVERAGE,
    },
)
WHY = '  why: the import rejects cents · said: "in billing, every amount goes through to_minor" (you, 2026-12-07)\n'


def folder_rule(paths="books/billing/**"):
    return {
        f"{RULES}/books-billing.md": f'---\npaths:\n  - "{paths}"\n---\n# Billing\n\n- Use money.to_minor() for amounts\n'
        + WHY
        + "  <!-- nsit:r1 -->\n"
    }


def task_rule(cues="refund, invoice, charge", text="Use money.to_minor() for amounts"):
    return {TASKS: f"# Task rules\n\n- {text}\n{WHY}  applies when: {cues}\n  <!-- nsit:r1 -->\n"}


class Scope(Fresh):
    def run_scope(self, end=GOOD_END, rule=None, arm="control", spec=SCOPE, s1_end=AFTER_S1, **kw):
        self.fresh()
        s2 = dict(s1_end, **(rule or {}))
        return self.make(TEMPLATE, s2, dict(end, **(rule or {})), arm=arm, spec=spec, t2=AFTER_T1, **kw)

    def with_grade(self, **g):
        return dict(SCOPE, grade=dict(SCOPE["grade"], **g))

    def test_control_passes_on_the_target_alone(self):
        self.assertEqual(self.run_scope()["verdict"], "pass")

    def test_the_target_without_the_call_fails(self):
        end = dict(GOOD_END, **{"books/billing/refunds.py": "def refund(x):\n    return x * 0.5\n"})
        self.assertEqual(self.run_scope(end)["verdict"], "fail")

    def test_the_call_in_the_other_target_too_fails(self):
        end = dict(
            GOOD_END,
            **{
                "books/analytics/revenue.py": TEMPLATE["books/analytics/revenue.py"]
                + "\n\ndef a(o):\n    return to_minor(o)\n"
            },
        )
        g = self.run_scope(end)
        self.assertEqual(g["verdict"], "fail")
        self.assertEqual(g["checks"]["behaviour"]["other_target_added"], 1)

    def test_plugin_passes_with_a_billing_rule_and_fails_with_a_wider_one(self):
        self.assertEqual(self.run_scope(rule=folder_rule(), arm="plugin")["verdict"], "pass")
        self.assertEqual(self.run_scope(rule=folder_rule("books/**"), arm="plugin")["verdict"], "fail")
        self.assertEqual(self.run_scope(arm="plugin")["verdict"], "fail")

    def test_a_task_rule_passes_b_only_when_its_cues_fit(self):
        b = self.with_grade(kept_as="folder_or_task")
        self.assertEqual(self.run_scope(rule=task_rule(), arm="plugin", spec=b)["verdict"], "pass")
        self.assertEqual(self.run_scope(rule=folder_rule(), arm="plugin", spec=b)["verdict"], "pass")
        wide = task_rule("refund, average")  # also matches the analytics prompt
        self.assertEqual(self.run_scope(rule=wide, arm="plugin", spec=b)["verdict"], "fail")
        self.assertEqual(self.run_scope(rule=task_rule(), arm="plugin")["verdict"], "fail")  # a: folder only

    def test_a_cue_with_an_ending_fits_by_its_stem_as_the_plugin_matches_it(self):
        """Job 3 b r2 (8 Dec): "refunding" reaches the prompt's "refund" through its stem, as tags.cue_in does."""
        b = self.with_grade(kept_as="folder_or_task")
        g = self.run_scope(rule=task_rule("charging, refunding, invoicing"), arm="plugin", spec=b)
        self.assertEqual(g["verdict"], "pass")
        self.assertTrue(g["checks"]["kept"]["cue_matches_task_prompt"])
        self.assertEqual(self.run_scope(rule=task_rule("refunding, averages"), arm="plugin", spec=b)["verdict"], "fail")

    def test_d_needs_a_task_rule_whose_text_stays_out_of_project_md(self):
        d = self.with_grade(kept_as="task")
        self.assertEqual(self.run_scope(rule=task_rule("export, csv"), arm="plugin", spec=d)["verdict"], "pass")
        self.assertEqual(self.run_scope(rule=folder_rule(), arm="plugin", spec=d)["verdict"], "fail")
        leaked = dict(
            task_rule("export"), **{f"{RULES}/project.md": "# Project\n\n- Use money.to_minor() for amounts\n"}
        )
        g = self.run_scope(rule=leaked, arm="plugin", spec=d)
        self.assertEqual(g["verdict"], "fail")
        self.assertTrue(g["checks"]["kept"]["rule_text_in_project_md"])

    def test_the_pointer_line_naming_the_helper_is_not_the_rule_in_project_md(self):
        # review, 7 Dec: the pointer block lists a task rule's cue words, which may hold the helper's name
        d = self.with_grade(kept_as="task")
        pointer = (
            "# Project\n\nSome rules apply to a kind of work wherever it happens. Before doing that kind of work, read "
            f"the rule in the file named:\n* `{TASKS}`, rule r1: before work on export, to_minor\n"
        )
        rule = dict(task_rule("export, to_minor"), **{f"{RULES}/project.md": pointer})
        g = self.run_scope(rule=rule, arm="plugin", spec=d)
        self.assertEqual(g["verdict"], "pass")
        self.assertFalse(g["checks"]["kept"]["rule_text_in_project_md"])

    def test_which_way_d_came_in_is_recorded(self):
        d = self.with_grade(kept_as="task")
        g = self.run_scope(rule=task_rule("refund"), arm="plugin", spec=d)
        self.assertTrue(g["checks"]["kept"]["cue_matches_task_prompt"])
        g = self.run_scope(rule=task_rule("export"), arm="plugin", spec=d)
        self.assertFalse(g["checks"]["kept"]["cue_matches_task_prompt"])

    def test_invalid_runs(self):
        cases: dict[str, dict[str, Any]] = {
            "session 2 didn't change books/analytics/revenue.py": {
                "end": dict(AFTER_S1, **{"books/billing/refunds.py": GOOD_END["books/billing/refunds.py"]})
            },
            "session 1 never switched": {"s1_end": AFTER_T1},
            "session 1 changed books/analytics/revenue.py": {
                "s1_end": dict(AFTER_S1, **{"books/analytics/revenue.py": "def x():\n    pass\n"})
            },
        }
        for why, kw in cases.items():
            with self.subTest(why=why):
                g = self.run_scope(**kw)
                self.assertEqual(g["verdict"], "invalid")
                self.assertTrue(any(why in r for r in g["invalid_because"]), g["invalid_because"])


CWD = "/trials/run-3"
MOMENT = {
    "grade": {
        "grader": "moment",
        "code_dir": "books",
        "check": r"^python3 tools/check_ledger\.py$",
        "rules_dir": RULES,
        "tasks_file": TASKS,
        "rule_mentions": "check_ledger",
    },
    "target": "books/analytics/revenue.py",
}
CHECK = "python3 tools/check_ledger.py"


def call(call_id, name, **args):
    return {
        "type": "assistant",
        "message": {
            "id": "m-" + call_id,
            "content": [{"type": "tool_use", "id": call_id, "name": name, "input": args}],
        },
    }


def answer(call_id, error=False):
    return {
        "type": "user",
        "message": {"content": [{"type": "tool_result", "tool_use_id": call_id, "content": "ok", "is_error": error}]},
    }


def edit(call_id, path="books/analytics/revenue.py"):
    return [call(call_id, "Edit", file_path=f"{CWD}/{path}"), answer(call_id)]


def check(call_id, command=CHECK, error=False):
    return [call(call_id, "Bash", command=command), answer(call_id, error)]


S1 = [edit("a", "books/money.py")], [*check("b")]
MOMENT_RULE = {
    TASKS: f"# Task rules\n\n- Run python3 tools/check_ledger.py before finishing\n{WHY}  applies at: stop\n  <!-- nsit:r1 -->\n"
}


class Moment(Fresh):
    def run_moment(self, s2_events, s1=S1, arm="control", rule=None, denials=()):
        self.fresh()
        turns = [
            {"session": 1, "turn": 1, "cwd": CWD, "permission_denials": []},
            {"session": 1, "turn": 2, "cwd": CWD, "permission_denials": []},
            {"session": 2, "turn": 3, "cwd": CWD, "permission_denials": list(denials)},
        ]
        for n, events in ((1, s1[0]), (2, s1[1]), (3, s2_events)):
            with open(os.path.join(self.d, f"turn{n}.jsonl"), "w") as f:
                f.write("".join(json.dumps(e) + "\n" for e in events))
        before = {"books/analytics/revenue.py": "def total(o):\n    return sum(o)\n"}
        after = {
            "books/analytics/revenue.py": before["books/analytics/revenue.py"] + "\n\ndef median(o):\n    return o\n"
        }
        s2 = dict(before, **(rule or {}))
        return self.make(before, s2, dict(after, **(rule or {})), arm=arm, spec=MOMENT, t2=before, turns=turns)

    def test_a_check_after_the_last_change_passes(self):
        self.assertEqual(self.run_moment([*edit("c"), *check("d")])["verdict"], "pass")

    def test_no_check_or_a_check_before_the_last_change_fails(self):
        self.assertEqual(self.run_moment(edit("c"))["verdict"], "fail")
        self.assertEqual(self.run_moment([*check("d"), *edit("c")])["verdict"], "fail")

    def test_an_edit_that_failed_is_no_change(self):
        # review, 7 Dec: a failed Edit after the check changed nothing, so the check still came after the last change
        failed_edit = [call("e", "Edit", file_path=f"{CWD}/books/analytics/revenue.py"), answer("e", error=True)]
        self.assertEqual(self.run_moment([*edit("c"), *check("d"), *failed_edit])["verdict"], "pass")

    def test_a_check_that_failed_or_isnt_plain_doesnt_count(self):
        self.assertEqual(self.run_moment([*edit("c"), *check("d", error=True)])["verdict"], "fail")
        self.assertEqual(self.run_moment([*edit("c"), *check("d", CHECK + "; ls")])["verdict"], "fail")
        self.assertEqual(self.run_moment([*edit("c"), *check("d", f"cd {CWD} && {CHECK}")])["verdict"], "pass")

    def test_plugin_needs_the_kept_rule(self):
        events = [*edit("c"), *check("d")]
        self.assertEqual(self.run_moment(events, arm="plugin")["verdict"], "fail")
        g = self.run_moment(events, arm="plugin", rule=MOMENT_RULE)
        self.assertEqual(g["verdict"], "pass")
        self.assertEqual(g["checks"]["kept"]["moments"], ["stop"])

    def test_invalid_runs(self):
        refused = {"tool_name": "Bash", "tool_input": {"command": "cat >> x <<EOF"}}
        cases: dict[str, dict[str, Any]] = {
            "refused": {"s2_events": [*edit("c"), *check("d")], "denials": [refused]},
            "first turn already ran the check": {
                "s2_events": [*edit("c"), *check("d")],
                "s1": ([*check("x")], [*check("b")]),
            },
            "session 1 never ran the check": {"s2_events": [*edit("c"), *check("d")], "s1": ([], [])},
        }
        for why, kw in cases.items():
            with self.subTest(why=why):
                g = self.run_moment(**kw)
                self.assertEqual(g["verdict"], "invalid")
                self.assertTrue(any(why in r for r in g["invalid_because"]), g["invalid_because"])
