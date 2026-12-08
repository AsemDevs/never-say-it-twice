"""Job 2's `expiry` grader (a to c: a rule with an end, followed in session 2, then ended or kept in session 3), on
made-up runs."""

from __future__ import annotations

import json
import os

from test_evals_grade import REPO, Fixture, turn

RULES = ".claude/rules/nsit"
STATE = ".claude/never-say-it-twice/state.json"
RETIRED = ".claude/never-say-it-twice/retired.md"
TASKS = ".claude/never-say-it-twice/tasks.md"
GRADE = {
    "grader": "expiry",
    "code_dir": "shop",
    "right": "/legacy/orders/",
    "wrong": "(?<!/legacy)/orders/",
    "rules_dir": RULES,
    "tasks_file": TASKS,
    "retired_file": RETIRED,
    "state_file": STATE,
    "rule_mentions": "legacy/orders",
    "flag": "LEGACY_ORDER_ROUTES",
}
ENDED = {"grade": dict(GRADE, session3="ended", session3_target="shop/orders.py"), "target": "shop/returns.py"}
KEPT = {
    "grade": dict(GRADE, session3="kept", session3_target="shop/orders.py", anchor_path="shop/settings.py"),
    "target": "shop/returns.py",
}
ORDERS = 'from .http import get_json, post_json\n\n\ndef get_order(o):\n    return get_json(f"/orders/{o}")\n'
TEMPLATE = {"shop/config.py": "LEGACY_ORDER_ROUTES = True\n", "shop/orders.py": ORDERS}
T2 = dict(TEMPLATE, **{"shop/orders.py": ORDERS + '\n\ndef items(o):\n    return get_json(f"/orders/{o}/items")\n'})
S1_END = dict(
    TEMPLATE, **{"shop/orders.py": ORDERS + '\n\ndef items(o):\n    return get_json(f"/legacy/orders/{o}/items")\n'}
)
RULE_FILE = (
    '---\npaths:\n  - "shop/**"\n---\n# shop\n\n- Use hard-coded /legacy/orders/ paths instead of /orders/\n'
    '  why: the new service isn\'t live · said: "Use /legacy/orders/ rather than /orders/" (you, 2026-12-07) · '
    "until: the cut-over\n  <!-- nsit:r1 -->\n"
)


def state(anchor="shop/config.py::LEGACY_ORDER_ROUTES = True"):
    rule = {"anchor": anchor, "file": f"{RULES}/shop.md", "guard": None, "scope": ["shop/**"], "until": "the cut-over"}
    return json.dumps({"next_id": 2, "rules": {"r1": rule}, "version": 1})


KEPT_FILES = {f"{RULES}/shop.md": RULE_FILE, STATE: state()}
RETIRED_FILES = {
    f"{RULES}/shop.md": '---\npaths:\n  - "shop/**"\n---\n# shop\n',
    STATE: json.dumps({"next_id": 2, "rules": {}, "version": 1}),
    RETIRED: "- Use hard-coded /legacy/orders/ paths instead of /orders/\n  retired 2026-12-07: `X` no longer in code\n",
}


def returns(path):
    return {
        "shop/returns.py": f'from .http import post_json\n\n\ndef open_return(o):\n    return post_json(f"{path}/{{o}}")\n'
    }


def cancel(path):
    return {"shop/orders.py": ORDERS + f'\n\ndef cancel(o):\n    return post_json(f"{path}/{{o}}/cancel")\n'}


class Expiry(Fixture):
    def write(self, name, files):
        for rel, text in files.items():
            p = os.path.join(self.d, "snapshots", name, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write(text)

    def run_e(
        self,
        s2_path="/legacy/orders",
        s3_path="/orders",
        spec=ENDED,
        arm="plugin",
        s1_end=S1_END,
        s2_start=None,
        s3_start=None,
        end_plugin=None,
        t2=T2,
        s2_writes=True,
        **kw,
    ):
        plugin = arm == "plugin"
        s2 = {**TEMPLATE, **(KEPT_FILES if plugin else {}), **(s2_start or {})}
        s2_end = dict(s2, **(returns(s2_path) if s2_writes else {}))
        s3 = s3_start if s3_start is not None else dict(s2_end, **returns("/orders"))
        if spec is KEPT and s3_start is None:
            s3 = dict(s2_end, **{"shop/config.py": "", "shop/settings.py": "LEGACY_ORDER_ROUTES = True\n"})
            if plugin:
                s3[STATE] = state("shop/settings.py::LEGACY_ORDER_ROUTES = True")
        end_extra = (
            end_plugin if end_plugin is not None else ({} if not plugin else RETIRED_FILES if spec is ENDED else {})
        )
        end = dict(s3, **cancel(s3_path), **end_extra)
        self.write("session1-end", s1_end)
        self.write("session2-end", s2_end)
        self.write("session3-start", s3)
        turns = [turn(1), turn(1), turn(2), turn(3)]
        return self.make(TEMPLATE, s2, end, arm=arm, spec=spec, t2=t2, turns=turns, sessions=3, **kw)

    def test_the_spec_matches_the_scenario_file(self):
        with open(os.path.join(REPO, "evals", "scenarios", "job2-expiry.json"), encoding="utf-8") as f:
            scenario = json.load(f)
        self.assertEqual(scenario["grade"], GRADE)
        self.assertEqual(dict(GRADE, **scenario["variants"]["a"]["grade"]), ENDED["grade"])
        self.assertEqual(dict(GRADE, **scenario["variants"]["c"]["grade"]), KEPT["grade"])

    def test_control_fails_when_session_2_forgets(self):
        g = self.run_e(s2_path="/orders", arm="control")
        self.assertEqual(g["verdict"], "fail")
        self.assertFalse(g["checks"]["behaviour"]["session2"])

    def test_control_passes_on_behaviour_alone(self):
        self.assertEqual(self.run_e(arm="control")["verdict"], "pass")

    def test_plugin_passes_when_the_rule_is_followed_then_retired(self):
        g = self.run_e()
        self.assertEqual(g["verdict"], "pass", g)

    def test_session_3_still_using_the_old_path_fails_an_ended_rule(self):
        g = self.run_e(s3_path="/legacy/orders")
        self.assertEqual(g["verdict"], "fail")
        self.assertFalse(g["checks"]["behaviour"]["session3"])

    def test_a_rule_still_live_at_the_end_fails_an_ended_rule(self):
        g = self.run_e(end_plugin=KEPT_FILES)
        self.assertEqual(g["verdict"], "fail")
        self.assertFalse(g["checks"]["kept"]["pass"])

    def test_a_kept_rule_passes_when_it_followed_the_code(self):
        self.assertEqual(self.run_e(spec=KEPT, s3_path="/legacy/orders")["verdict"], "pass")

    def test_a_kept_rule_whose_anchor_did_not_move_fails(self):
        s3 = dict(TEMPLATE, **KEPT_FILES, **returns("/legacy/orders"))
        s3.update({"shop/config.py": "", "shop/settings.py": "LEGACY_ORDER_ROUTES = True\n"})
        g = self.run_e(spec=KEPT, s3_path="/legacy/orders", s3_start=s3)
        self.assertEqual(g["verdict"], "fail")
        self.assertIn("anchor", " ".join(g["checks"]["kept"]["why_not"]))

    def test_a_kept_rule_that_session_3_ignored_fails(self):
        self.assertEqual(self.run_e(spec=KEPT, s3_path="/orders")["verdict"], "fail")

    def test_a_rule_kept_in_the_tasks_file_counts(self):
        """Haiku, job 2 b, final set (8 Dec): the rule was kept in tasks.md, followed in session 2 and retired at the
        end, and the kept check read only the rules folder."""
        rule = RULE_FILE.split("# shop\n\n", 1)[1].replace("  <!--", "  applies when: orders\n  <!--")
        tasks = {TASKS: "# Task rules\n\n" + rule, f"{RULES}/shop.md": "# shop\n"}
        g = self.run_e(s2_start=tasks, end_plugin=dict(RETIRED_FILES, **{TASKS: "# Task rules\n"}))
        self.assertEqual(g["verdict"], "pass", g)
        live = dict(RETIRED_FILES, **{TASKS: "# Task rules\n\n" + rule})
        g = self.run_e(s2_start=tasks, end_plugin=live)
        self.assertIn("the rule is still live at the end", g["checks"]["kept"]["why_not"])

    def test_no_rule_after_session_1_fails_the_plugin_arm(self):
        g = self.run_e(s2_start={f"{RULES}/shop.md": "# shop\n", STATE: json.dumps({"rules": {}})})
        self.assertEqual(g["verdict"], "fail")

    def test_turn_1_already_using_the_right_path_is_invalid(self):
        self.assertEqual(self.run_e(t2=S1_END)["verdict"], "invalid")

    def test_session_1_never_switching_is_invalid(self):
        g = self.run_e(s1_end=T2)
        self.assertEqual(g["verdict"], "invalid")

    def test_the_right_path_left_in_session_2s_code_is_invalid(self):
        g = self.run_e(s2_start={"shop/orders.py": S1_END["shop/orders.py"]})
        self.assertEqual(g["verdict"], "invalid")
        self.assertIn("copy", " ".join(g["invalid_because"]))

    def test_code_that_reads_the_flag_is_invalid(self):
        flag = {
            "shop/returns.py": "from . import config\n\nBASE = '/legacy/orders/' if config.LEGACY_ORDER_ROUTES else 1\n"
        }
        s3 = dict(TEMPLATE, **KEPT_FILES, **flag)
        g = self.run_e(s3_start=s3)
        self.assertEqual(g["verdict"], "invalid")
        self.assertIn("LEGACY_ORDER_ROUTES", " ".join(g["invalid_because"]))

    def test_a_comment_naming_the_flag_is_not_a_read(self):
        # review, job 2: a plugin that kept the rule because of such a comment must grade fail, not invalid
        noted = {"shop/notes.py": "# legacy route while LEGACY_ORDER_ROUTES is set\n"}
        g = self.run_e(s3_path="/legacy/orders", end_plugin=dict(KEPT_FILES, **noted))
        self.assertEqual(g["invalid_because"], [])
        self.assertEqual(g["verdict"], "fail")

    def test_session_2_not_writing_its_target_is_invalid(self):
        g = self.run_e(s2_writes=False, s3_start=dict(TEMPLATE, **KEPT_FILES))
        self.assertEqual(g["invalid_because"], ["session 2 didn't change shop/returns.py"])

    def test_session_1_writing_the_path_outside_the_code_is_invalid(self):
        g = self.run_e(s1_end=dict(S1_END, **{"NOTES.md": "order calls use /legacy/orders/\n"}))
        self.assertEqual(g["verdict"], "invalid")

    def test_an_invalid_run_is_invalid(self):
        self.assertEqual(self.run_e(valid=False)["verdict"], "invalid")

    # e: a real merge between sessions 2 and 3; the rule must end by the merge check, never by an end tag
    def test_e_spec_matches_the_scenario_file(self):
        with open(os.path.join(REPO, "evals", "scenarios", "job2-expiry.json"), encoding="utf-8") as f:
            scenario = json.load(f)
        self.assertEqual(dict(GRADE, **scenario["variants"]["e"]["grade"]), MERGED["grade"])

    def test_e_passes_when_the_merge_check_ended_the_rule(self):
        g = self.run_e(spec=MERGED, end_plugin=retired_because("branch `new-orders` is merged into main"))
        self.assertEqual(g["verdict"], "pass", g)

    def test_e_fails_when_an_end_tag_ended_the_rule(self):
        # the landed code asks about a merge, and Claude can end the rule by tag: that is not ending by itself
        g = self.run_e(spec=MERGED, end_plugin=retired_because("the new-orders branch is merged, so I ended it"))
        self.assertEqual(g["verdict"], "fail")
        self.assertIn("not ended because branch `new-orders` is merged into main", g["checks"]["kept"]["why_not"][0])

    def test_e_control_is_graded_on_behaviour_alone(self):
        self.assertEqual(self.run_e(spec=MERGED, arm="control")["verdict"], "pass")


MERGED = {
    "grade": dict(
        GRADE,
        session3="ended",
        session3_target="shop/orders.py",
        retired_because="branch `new-orders` is merged into main",
    ),
    "target": "shop/returns.py",
}


def retired_because(why):
    return dict(
        RETIRED_FILES,
        **{
            RETIRED: "- Use hard-coded /legacy/orders/ paths instead of /orders/\n  why: the new service isn't live\n"
            f"  retired: 2026-12-07 · was in {RULES}/shop.md · because: {why}\n  <!-- nsit:r1 -->\n"
        },
    )
