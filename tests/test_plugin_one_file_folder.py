"""A rule kept for one file the person's words never named is kept for that file's folder instead, and Claude is
told so once (the person's call, 8 Dec: "do not ask, keep it for that file's folder and say so in the told line").

Job 2 expiry on Haiku: the rule "use /legacy/orders/ for order calls" was kept for `shop/orders.py` alone, the one
file session 1 edited, and session 2 wrote a new file the rule never reached. Asking to widen it was answered with
the one file again in about half the runs."""

import json
import os

import plugin_support  # noqa: F401  (import path)
from test_plugin_hooks import Base

CORRECTION = "Use /legacy/orders/ instead of /orders/ for order calls: the new service isn't live yet."
RULE = "Use the /legacy/orders/ path for order calls | why: the new service isn't live yet"


def tag(scope, extra=""):
    return f'<nsit add scope="{scope}"{extra}>{RULE}</nsit>'


class OneFileFolder(Base):
    def setUp(self):
        super().setUp()
        for rel in ("shop/orders.py", "shop/customers.py", "Makefile"):
            path = os.path.join(self.project, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write("x = 1\n")

    def block(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        return json.loads(out)["reason"] if out.strip() else None

    def keep(self, scope, extra="", said=CORRECTION, active=False):
        if not active:
            self.prompt(said)
        return self.block(self.stop("Done.\n\n" + tag(scope, extra), stop_hook_active=active))

    def live(self):
        state = json.loads(self.rules()[".claude/never-say-it-twice/state.json"])
        return [r for r in state["rules"].values() if not r.get("retired")]

    def test_kept_for_the_folder_and_told_once(self):
        reason = self.keep("shop/orders.py")
        (entry,) = self.live()
        self.assertEqual(entry["scope"], ["shop/**"])
        self.assertIn("rule r1 was kept for `shop/**`, the folder of `shop/orders.py`", reason)
        self.assertIn('<nsit replace="r1" scope="shop/orders.py">', reason)
        self.assertNotIn("?", reason.split("never-say-it-twice: rule r1 was kept")[1].split("\n\n")[0])
        # the stop after the block is never blocked again for it
        self.assertIsNone(self.block(self.stop("Done.", stop_hook_active=True)))

    def test_its_end_is_kept(self):
        self.keep("shop/orders.py", extra=' until="branch-merged:new-orders"')
        (entry,) = self.live()
        self.assertEqual((entry["scope"], entry["until"]), (["shop/**"], "branch-merged:new-orders"))

    def test_kept_on_the_retry_after_a_block_is_told_once_per_reply_chain(self):
        self.prompt(CORRECTION)
        refused = self.block(self.stop('Done.\n\n<nsit add scope="shop/orders.py" | why: not live yet</nsit>'))
        self.assertIn("refused", refused)
        reason = self.keep("shop/orders.py", active=True)
        self.assertIn("rule r1 was kept for `shop/**`", reason)
        self.assertEqual([r["scope"] for r in self.live()], [["shop/**"]])
        # a second stop in the same chain is not blocked again, though another rule is widened too
        other = '<nsit add scope="shop/customers.py">Name customer ids cid | why: the old schema</nsit>'
        self.assertIsNone(self.block(self.stop("Done.\n\n" + other, stop_hook_active=True)))

    def test_after_the_way_back_a_re_tag_stays_a_plain_repeat(self):
        # the unit's review, round 1: once narrowed back to the one file, a later re-tag of the rule was widened again,
        # missed the repeat and blocked as a duplicate
        self.keep("shop/orders.py")
        back = f'<nsit replace="r1" scope="shop/orders.py">{RULE}</nsit>'
        self.assertIsNone(self.block(self.stop("Done.\n\n" + back, stop_hook_active=True)))
        self.assertEqual([r["scope"] for r in self.live()], [["shop/orders.py"]])
        self.assertIsNone(self.keep("shop/orders.py", said="Now add a list_orders helper."))
        self.assertEqual([r["scope"] for r in self.live()], [["shop/orders.py"]])

    def test_with_the_end_ask_one_ask_names_the_folder_scope(self):
        # the unit's review, round 1: the end ask and the told line went out together, and the end ask's replace
        # ("the same scope as before") narrowed the rule back to the one file
        reason = self.keep("shop/orders.py", said="Use /legacy/orders/ for order calls until the new service ships.")
        self.assertIn("nothing will end it", reason)
        self.assertIn('with scope="shop/**"', reason)
        self.assertNotIn("Nothing to do", reason)
        self.assertEqual(reason.count('<nsit replace="r1"'), 1)
        answer = f'<nsit replace="r1" scope="shop/**" until="the new service ships">{RULE}</nsit>'
        self.assertIsNone(self.block(self.stop("Done.\n\n" + answer, stop_hook_active=True)))
        self.assertEqual([r["scope"] for r in self.live()], [["shop/**"]])

    def test_a_rule_kept_for_its_folder_gets_no_wide_scope_ask(self):
        # the unit's review, round 1: the wide-scope ask read the folder scope and asked for a second replace
        os.makedirs(os.path.join(self.project, "shop", "api"), exist_ok=True)
        os.makedirs(os.path.join(self.project, "shop", "web"), exist_ok=True)
        for rel in ("shop/api/client.py", "shop/web/views.py"):
            with open(os.path.join(self.project, rel), "w", encoding="utf-8") as f:
                f.write("x = 1\n")
        payload = {
            "session_id": "s1",
            "prompt_id": "p1",
            "tool_name": "Edit",
            "tool_input": {"file_path": os.path.join(self.project, "shop/api/client.py"), "old_string": "x"},
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
            "permission_mode": "dontAsk",
        }
        self.assertQuiet(self.hook("PreToolUse", payload))
        self.prompt(CORRECTION)
        reason = self.block(self.stop("Done.\n\n" + tag("shop/orders.py")))
        self.assertIn("rule r1 was kept for `shop/**`", reason)
        self.assertNotIn("also covers", reason)

    def test_the_file_stays_when_the_words_name_it(self):
        for said in (
            "In orders.py use /legacy/orders/ for order calls, the new service isn't live yet.",
            "In `shop/orders.py`, use /legacy/orders/ for order calls: the new service isn't live yet.",
        ):
            with self.subTest(said=said):
                self.tearDown()
                self.setUp()
                reason = self.keep("shop/orders.py", said=said)
                self.assertEqual([r["scope"] for r in self.live()], [["shop/orders.py"]])
                self.assertTrue(reason is None or "the folder of" not in reason)

    def test_globs_task_moment_guarded_and_top_level_rules_stay(self):
        for scope, extra in (
            ("shop/**", ""),
            ("shop/orders.py, shop/customers.py", ""),
            ("shop/missing.py", ""),
            ("Makefile", ""),
            ("shop/orders.py", ' task="orders"'),
            ("shop/orders.py", ' guard="Edit(shop/orders.py)"'),
        ):
            with self.subTest(scope=scope, extra=extra):
                self.tearDown()
                self.setUp()
                reason = self.keep(scope, extra=extra)
                self.assertTrue(reason is None or "the folder of" not in reason)
                if scope != "shop/**":
                    for r in self.live():
                        self.assertNotEqual(r.get("scope"), ["shop/**"])
