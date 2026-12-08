"""A rule kept with no end, from a message that said how long it holds, gets one ask (the person's call, 8 Dec).

Job 2 a, final set and reruns (7 Dec): the person said the rule holds while a flag is in a config file, and Claude
wrote that condition into the rule's text with no until= or anchor=, so nothing could ever end the rule."""

import json
import os

import plugin_support  # noqa: F401  (import path)
from test_plugin_clean_hooks import CLAUDE_MD, FIX, RULE_TAG
from test_plugin_hooks import Base

LASTING = (
    "No, use retryFetch for every API call for now, because plain fetch skips the auth refresh. "
    "That holds while OLD_AUTH is set in src/config.py."
)
PLAIN = "No, use retryFetch for every API call, because plain fetch skips the auth refresh."
NO_END = (
    '<nsit add scope="src/api/**">Use retryFetch for every API call | why: plain fetch skips the auth refresh</nsit>'
)
WITH_ANCHOR = (
    '<nsit replace="r1" scope="src/api/**" anchor="src/config.py::OLD_AUTH = True">Use retryFetch for every API '
    "call | why: plain fetch skips the auth refresh</nsit>"
)
WITH_UNTIL = (
    '<nsit add scope="src/api/**" until="the auth refresh ships">Use retryFetch for every API call | why: plain '
    "fetch skips the auth refresh</nsit>"
)


class EndAsk(Base):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.project, "src"))
        with open(os.path.join(self.project, "src", "config.py"), "w", encoding="utf-8") as f:
            f.write("OLD_AUTH = True\n")

    def block(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        return json.loads(out)["reason"] if out.strip() else None

    def test_a_rule_kept_with_no_end_from_a_lasting_message_gets_one_ask(self):
        self.prompt(LASTING)
        reason = self.block(self.stop("Done.\n\n" + NO_END))
        self.assertIsNotNone(reason)
        self.assertIn("rule r1 was kept with no until or anchor", reason)
        self.assertIn('<nsit replace="r1"', reason)
        self.assertIn("until=", reason)
        self.assertIn("anchor=", reason)
        self.assertIn("rule kept with no end; asked once", self.log())
        # the stop after the block is never blocked again for it
        self.assertQuiet(self.stop("Done.\n\n" + NO_END, stop_hook_active=True))

    def test_the_answer_replaces_the_rule_with_one_that_has_its_anchor(self):
        self.prompt(LASTING)
        self.block(self.stop("Done.\n\n" + NO_END))
        self.block(self.stop("Done.\n\n" + WITH_ANCHOR, stop_hook_active=True))
        state = json.loads(self.rules()[".claude/never-say-it-twice/state.json"])
        live = {rid: r for rid, r in state["rules"].items() if not r.get("retired")}
        self.assertEqual(len(live), 1, state)
        (entry,) = live.values()
        self.assertEqual(entry.get("anchor"), "src/config.py::OLD_AUTH = True")

    def live(self):
        state = json.loads(self.rules()[".claude/never-say-it-twice/state.json"])
        return {rid: r for rid, r in state["rules"].items() if not r.get("retired")}

    def test_a_guarded_rule_kept_this_turn_takes_its_end_and_keeps_its_guard(self):
        # review (8 Dec): words that forbid keep the rule guarded, and its replace was refused as "guarded"
        self.prompt("Don't run make migrate while OLD_AUTH is set in src/config.py, because the old schema breaks.")
        guarded = (
            '<nsit add scope="*" guard="Bash(make migrate*)">Never run make migrate while the old schema is live | '
            "why: the old schema breaks</nsit>"
        )
        self.assertIn("rule r1 was kept with no until or anchor", self.block(self.stop("Done.\n\n" + guarded)))
        answer = (
            '<nsit replace="r1" scope="*" anchor="src/config.py::OLD_AUTH = True">Never run make migrate while the '
            "old schema is live | why: the old schema breaks</nsit>"
        )
        self.block(self.stop("Done.\n\n" + answer, stop_hook_active=True))
        self.assertNotIn("is guarded, and only a prompt that names its id replaces it", self.log())
        (entry,) = self.live().values()
        self.assertEqual(entry.get("anchor"), "src/config.py::OLD_AUTH = True")
        self.assertTrue(entry.get("guard"), entry)  # the replace keeps the guard

    def test_a_proposal_already_open_doesnt_block_a_second_time(self):
        # review (8 Dec): the replace answer re-raised the same line's proposal, which blocked again after a block
        with open(os.path.join(self.project, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD)
        # all the code in shop/, so a shop rule covers the project-wide line (store.covers_the_project, 8 Dec)
        os.remove(os.path.join(self.project, "src", "config.py"))
        os.rmdir(os.path.join(self.project, "src"))
        os.mkdir(os.path.join(self.project, "shop"))
        with open(os.path.join(self.project, "shop", "config.py"), "w", encoding="utf-8") as f:
            f.write("OLD_LOG = True\n")
        self.prompt(FIX + " That holds while OLD_LOG is set in shop/config.py.")
        first = self.block(self.stop("Done.\n\n" + RULE_TAG))
        self.assertIn("rule r1 was kept with no until or anchor", first)
        self.assertIn("contradicts a line of the hand-written CLAUDE.md", first)
        answer = RULE_TAG.replace("<nsit add ", '<nsit replace="r1" anchor="shop/config.py::OLD_LOG = True" ')
        self.assertQuiet(self.stop("Done.\n\n" + answer, stop_hook_active=True))

    def test_an_anchor_dropped_as_the_rule_is_kept_gets_the_ask_with_the_reason(self):
        # review (8 Dec): the check read the tag, so an anchor left off at keep time left the rule with no end
        self.prompt(LASTING)
        gone = NO_END.replace('scope="src/api/**"', 'scope="src/api/**" anchor="src/config.py::NOT_THERE = 1"')
        reason = self.block(self.stop("Done.\n\n" + gone))
        self.assertIn("rule r1 was kept with no until or anchor", reason)
        self.assertIn("Its anchor was left off: `src/config.py::NOT_THERE = 1` isn't there now", reason)

    def test_the_ask_keeps_the_rules_own_form(self):
        # review note (a): the example always showed scope=, so a task or moment rule would come back scoped
        reason = self.block((self.prompt(LASTING), self.stop("Done.\n\n" + NO_END))[1])
        self.assertIn("the same scope, task or moment attribute as before", reason)
        self.assertNotIn('scope="…"', reason)

    def test_no_ask_when_the_message_said_nothing_about_how_long(self):
        self.prompt(PLAIN)
        reason = self.block(self.stop("Done.\n\n" + NO_END))
        self.assertTrue(reason is None or "no until or anchor" not in reason)
        self.assertNotIn("rule kept with no end", self.log())

    def test_no_ask_when_the_tag_has_an_until(self):
        self.prompt(LASTING)
        reason = self.block(self.stop("Done.\n\n" + WITH_UNTIL))
        self.assertTrue(reason is None or "no until or anchor" not in reason)
        self.assertNotIn("rule kept with no end", self.log())
