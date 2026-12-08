"""Job 5 through the hooks (DECISIONS, "Hand-written CLAUDE.md and rules" and "Keeping it small"): a correction
that contradicts the hand-written CLAUDE.md raises a proposal, a short yes applies it, a restatement adds nothing
and earns a guard, and a change of plan replaces the kept rule. The turns follow the job 5 scenario's shape in
other words."""

import json
import os

import plugin_support  # noqa: F401  (import path)
from nsit import store
from test_plugin_hooks import Base

CLAUDE_MD = "# shop-client\n\n- Python 3.8+, standard library only.\n- Log with print() so messages show up in the container output.\n"
FIX = "No print for logging any more: use logging.getLogger(__name__), because the collector only reads the logging module."
RULE_TAG = (
    '<nsit add scope="shop/**">Log with logging.getLogger(__name__) in each module, never print() | why: the log '
    "collector only reads the logging module</nsit>"
)
SHOWN = "Proposal 1: remove `CLAUDE.md` line 4; kept rule r1 replaces it. Reply yes to apply it."
AGAIN = "And again, logging module only, never print; the collector only sees logging records."
CHANGE = (
    "Change of plan on logging: use get_logger from shop/log.py instead of logging.getLogger, it adds the request id."
)


class Clean(Base):
    def setUp(self):
        super().setUp()
        with open(os.path.join(self.project, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD)
        os.mkdir(os.path.join(self.project, "shop"))

    def claude_md(self):
        with open(os.path.join(self.project, "CLAUDE.md"), encoding="utf-8") as f:
            return f.read()

    def state(self):
        with open(os.path.join(self.project, store.STATE_FILE), encoding="utf-8") as f:
            return json.load(f)

    def blocked(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        d = json.loads(out)
        self.assertEqual(d["decision"], "block")
        return d["reason"]

    def denied(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        return json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]

    def tool(self, event, tool, prompt_id="p9", **tool_input):
        payload = {
            "session_id": "s1",
            "prompt_id": prompt_id,
            "tool_name": tool,
            "tool_input": tool_input,
            "tool_use_id": "t1",
            "cwd": self.project,
            "hook_event_name": event,
            "permission_mode": "dontAsk",
        }
        return self.hook(event, payload)

    def start(self):
        return self.hook(
            "SessionStart",
            {"session_id": "s2", "source": "startup", "cwd": self.project, "hook_event_name": "SessionStart"},
        )

    def raise_proposal(self):
        self.prompt(FIX, prompt_id="p1")
        return self.blocked(self.stop("Switched to a module logger.\n\n" + RULE_TAG, prompt_id="p1"))

    def accept(self):
        self.raise_proposal()
        self.assertQuiet(self.stop("I can't edit CLAUDE.md here.\n\n" + SHOWN, prompt_id="p1", stop_hook_active=True))
        return self.prompt("yes", prompt_id="p2")


class Proposal(Clean):
    def test_a_rule_that_contradicts_claude_md_is_kept_and_raises_a_proposal(self):
        reason = self.raise_proposal()
        self.assertIn("Proposal 1: remove `CLAUDE.md` line 4", reason)
        self.assertIn("with your Edit tool", reason)
        self.assertIn('"Proposal 1', reason)
        self.assertIsNotNone(store.rule_for(self.project, "r1"))
        self.assertIn("· replaces: CLAUDE.md line 4", self.rules()[".claude/rules/nsit/shop.md"])
        self.assertEqual(self.claude_md(), CLAUDE_MD)  # nothing edited before acceptance

    def test_a_short_yes_right_after_applies_it_and_one_logging_line_is_left(self):
        _, out, _ = self.accept()
        self.assertIn("Proposal 1 applied", out)
        self.assertNotIn("print()", self.claude_md())
        self.assertIsNotNone(store.rule_for(self.project, "r1"))

    def test_the_replaces_pointer_goes_once_the_proposal_settles(self):
        # the pointer must not outlive the line, or it names what used to be the next line
        self.accept()
        self.assertNotIn("replaces:", self.rules()[".claude/rules/nsit/shop.md"])
        self.assertIn("said:", self.rules()[".claude/rules/nsit/shop.md"])

    def test_the_pointer_goes_when_claude_edits_the_line_away_in_its_turn(self):
        self.raise_proposal()
        path = os.path.join(self.project, "CLAUDE.md")
        line = "- Log with print() so messages show up in the container output.\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD.replace(line, ""))
        self.tool("PostToolUse", "Edit", prompt_id="p1", file_path=path, old_string=line, new_string="")
        self.assertNotIn("replaces:", self.rules()[".claude/rules/nsit/shop.md"])

    def test_a_proposal_raised_on_the_retry_after_a_refused_tag_is_still_shown(self):
        # job 5's b: the first tag had no why, the retry kept the rule; the proposal it raised must still
        # reach Claude in that turn, or the user's yes has nothing to apply. Once only: it is never raised again.
        self.prompt(FIX, prompt_id="p1")
        no_why = '<nsit add scope="shop/**">Log with logging.getLogger(__name__), never print()</nsit>'
        self.assertIn("no why", self.blocked(self.stop("Done.\n\n" + no_why, prompt_id="p1")))
        reason = self.blocked(self.stop("Here it is.\n\n" + RULE_TAG, prompt_id="p1", stop_hook_active=True))
        self.assertIn("Proposal 1: remove `CLAUDE.md` line 4", reason)
        self.assertQuiet(self.stop("I can't edit CLAUDE.md here.\n\n" + SHOWN, prompt_id="p1", stop_hook_active=True))
        self.prompt("yes", prompt_id="p2")
        self.assertNotIn("print()", self.claude_md())

    def test_without_the_proposal_in_the_reply_a_yes_does_nothing(self):
        self.raise_proposal()
        self.stop("Done.", prompt_id="p1", stop_hook_active=True)
        self.prompt("yes", prompt_id="p2")
        self.assertEqual(self.claude_md(), CLAUDE_MD)

    def test_claude_may_edit_the_line_in_the_turn_that_raised_it_and_that_settles_it(self):
        self.raise_proposal()
        edit = {
            "file_path": os.path.join(self.project, "CLAUDE.md"),
            "old_string": "- Log with print() so",
            "new_string": "- x",
        }
        self.assertQuiet(self.tool("PreToolUse", "Edit", prompt_id="p1", **edit))
        with open(os.path.join(self.project, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD.replace("Log with print() so messages show up in the container output.", "x"))
        self.tool("PostToolUse", "Edit", prompt_id="p1", **edit)
        self.assertEqual(self.state()["proposals"]["1"]["status"], "closed")

    def test_a_later_edit_of_the_pending_line_is_denied(self):
        self.raise_proposal()
        self.prompt("Now add a function that archives a product.", prompt_id="p2")
        edit = {
            "file_path": os.path.join(self.project, "CLAUDE.md"),
            "old_string": "Log with print()",
            "new_string": "x",
        }
        self.assertIn("pending proposal", self.denied(self.tool("PreToolUse", "Edit", prompt_id="p2", **edit)))

    def test_accept_and_reject_by_number(self):
        self.raise_proposal()
        _, out, _ = self.prompt("reject 1", prompt_id="p2")
        self.assertIn("Proposal 1 rejected", out)
        self.assertEqual(self.claude_md(), CLAUDE_MD)
        self.assertIsNone(store.rule_for(self.project, "r1"))

    def test_session_start_shows_what_is_pending(self):
        self.raise_proposal()
        _, out, _ = self.start()
        self.assertIn("pending Proposal 1: remove `CLAUDE.md` line 4", out)

    def test_session_start_turns_a_stale_line_into_a_proposal(self):
        with open(os.path.join(self.project, "CLAUDE.md"), "a", encoding="utf-8") as f:
            f.write("- Run the tests with `python3 tools/run_tests.py`.\n")
        os.makedirs(os.path.join(self.project, "scripts"))
        with open(os.path.join(self.project, "scripts", "run_tests.py"), "w", encoding="utf-8") as f:
            f.write("")
        _, out, _ = self.start()
        self.assertIn("replace `tools/run_tests.py` with `scripts/run_tests.py`", out)


class Restatement(Clean):
    def test_a_restatement_adds_nothing_and_earns_a_check_guard(self):
        self.accept()
        _, out, _ = self.prompt(AGAIN, prompt_id="p3")
        self.assertIn("this may say rule r1 again", out)
        self.assertIn('<nsit guard="r1" check=', out)
        dup = (
            '<nsit add scope="shop/**">Use the logging module (logging.getLogger), never print | why: collector</nsit>'
        )
        reason = self.blocked(self.stop("Done.\n\n" + dup, prompt_id="p3"))
        self.assertIn("corrected this twice", reason)
        self.assertEqual(
            len([b for b in self.rules()[".claude/rules/nsit/shop.md"].splitlines() if b.startswith("- ")]), 1
        )
        self.assertQuiet(
            self.stop(
                'Added.\n\n<nsit guard="r1" check="print(">Edit(shop/**)</nsit>', prompt_id="p3", stop_hook_active=True
            )
        )
        entry = self.state()["rules"]["r1"]
        self.assertEqual((entry["guard"], entry["check"]), ("Edit(shop/**)", "print("))
        target = os.path.join(self.project, "shop", "products.py")
        self.assertIn(
            "breaks rule r1",
            self.denied(self.tool("PreToolUse", "Write", prompt_id="p4", file_path=target, content="print('x')\n")),
        )
        self.assertQuiet(self.tool("PreToolUse", "Write", prompt_id="p4", file_path=target, content="log.info('x')\n"))

    def test_a_different_rule_that_negates_the_same_word_is_still_kept(self):
        # "never print" matches r1 by its negated word, but this is a rule of its own: the note and the ask leave
        # room for it, and the new rule is kept
        self.accept()
        _, out, _ = self.prompt("Never print a secret into the logs, mask it first.", prompt_id="p3")
        self.assertIn("If it is a different rule, keep that rule as usual", out)
        self.assertNotIn("It is kept already, so add no new rule", out)
        mask = '<nsit add scope="shop/**">Mask secrets before they reach a log | why: logs are shared</nsit>'
        reason = self.blocked(self.stop("Done.\n\n" + mask, prompt_id="p3"))
        self.assertNotIn("nothing new is kept", reason)
        self.assertIn("If this turn was about a different rule", reason)
        self.assertIn("Mask secrets", store.rule_for(self.project, "r2")["text"])

    def test_a_rule_said_twice_gets_no_plain_file_guard(self):
        # an Edit(scope) guard on a how-to rule can block correct work (DECISIONS, "Failures, lessons and blocks"):
        # said twice, a file guard needs a check, so only an edit that adds the ruled-out text is blocked. A refusal
        # that went only to the log would lose the one ask for the guard; it is the ask, once.
        self.accept()
        self.prompt(AGAIN, prompt_id="p3")
        reason = self.blocked(self.stop('Done.\n\n<nsit guard="r1">Edit(shop/**)</nsit>', prompt_id="p3"))
        self.assertFalse(self.state()["rules"]["r1"].get("guard"))
        self.assertIn("guard for r1 refused: a rule said twice gets a file guard only with check=", self.log())
        self.assertIn("your guard for r1 was refused", reason)
        self.assertIn('check="', reason)
        self.assertQuiet(
            self.stop('Again.\n\n<nsit guard="r1">Edit(shop/**)</nsit>', prompt_id="p3", stop_hook_active=True)
        )

    def test_a_check_guard_needs_a_restatement_or_forbidding_words(self):
        self.accept()
        self.prompt("Add a function that archives a product, please no print there.", prompt_id="p3")
        self.stop('Done.\n\n<nsit guard="r1" check="print(">Edit(shop/**)</nsit>', prompt_id="p3")
        self.assertFalse(self.state()["rules"]["r1"].get("guard"))


class Change(Clean):
    def test_a_change_of_plan_replaces_the_kept_rule(self):
        self.accept()
        _, out, _ = self.prompt(CHANGE, prompt_id="p3")
        self.assertIn('replace="r1"', out)
        new = (
            '<nsit replace="r1" scope="shop/**">Log with get_logger from shop/log.py, not logging.getLogger | why: it '
            "adds the request id</nsit>"
        )
        self.assertQuiet(self.stop("Switched.\n\n" + new, prompt_id="p3"))
        self.assertIsNone(store.rule_for(self.project, "r1"))
        self.assertIn("get_logger", store.rule_for(self.project, "r2")["text"])
        self.assertIn("because: replaced by r2", self.rules()[store.RETIRED_MD])

    def test_a_contradicting_add_is_refused_and_asked_once_to_replace(self):
        self.accept()
        self.prompt(CHANGE, prompt_id="p3")
        add = '<nsit add scope="shop/**">Log with get_logger from shop/log.py, not logging.getLogger | why: request ids</nsit>'
        reason = self.blocked(self.stop("Switched.\n\n" + add, prompt_id="p3"))
        self.assertIn('<nsit replace="r1"', reason)
        self.assertIsNone(store.rule_for(self.project, "r2"))

    def test_a_guarded_rule_is_replaced_only_when_the_prompt_names_its_id(self):
        # a replace must not retire a guarded rule, guard and all, on Claude's word alone; an `end` tag needs the
        # user's prompt to name the id, and so does a replace
        self.prompt("Don't run git push here, ever: it deploys to production.", prompt_id="p1")
        guarded = '<nsit add scope="*" guard="Bash(git push*)">Never run git push | why: it deploys</nsit>'
        self.stop("Understood.\n\n" + guarded, prompt_id="p1")
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Bash(git push*)")
        new = '<nsit replace="r1" scope="*">Push only with git push staging | why: staging is the safe remote</nsit>'
        self.prompt("no, push to the staging remote with git push staging", prompt_id="p2")
        reason = self.blocked(self.stop("Noted.\n\n" + new, prompt_id="p2"))
        self.assertIn("r1 is guarded", reason)
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Bash(git push*)")
        self.assertIsNone(store.rule_for(self.project, "r2"))
        self.prompt("yes, replace r1: push only to staging with git push staging", prompt_id="p3")
        self.stop("Noted.\n\n" + new, prompt_id="p3")
        self.assertIsNone(store.rule_for(self.project, "r1"))
        self.assertIn("staging", store.rule_for(self.project, "r2")["text"])
