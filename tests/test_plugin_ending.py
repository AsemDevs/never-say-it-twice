"""Job 2 wired in (DECISIONS, "When a rule ends" and "Proof from the code"): the `end` tag, `until` and `anchor`
checked when a rule is kept, SessionStart ending rules (expiry, an anchor gone), moving anchors, asking about ends it
can't check, naming stale `CLAUDE.md` lines, and the anchor re-check after an edit. Every way a rule ends goes through
job 4's retire path, so its guard stops blocking."""

import json
import os
import unittest

import plugin_support as ps  # noqa: F401  (puts the plugin on the import path)
from nsit import expiry, lessons, nominate, store, tags
from test_plugin_hooks import Base

CORRECTION = (
    "That needs /legacy/orders/ instead of /orders/: the new order service isn't taking traffic yet. It stays that "
    "way while LEGACY_ORDER_ROUTES is in shop/config.py."
)
RULE = "Order calls use /legacy/orders/, not /orders/"
WHY = "the new order service isn't taking traffic yet"
FORBID = "Don't run make deploy here, ever: it ships to production."


def add(extra="", rule=RULE, why=WHY):
    return f'Done.\n<nsit add scope="shop/**"{extra}>{rule} | why: {why}</nsit>'


class Base2(Base):
    def setUp(self):
        super().setUp()
        self.write("shop/config.py", "LEGACY_ORDER_ROUTES = True\n")

    def write(self, rel, text):
        path = os.path.join(self.project, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def keep(self, extra="", prompt=CORRECTION, rule=RULE, session="s1", prompt_id="p1"):
        self.prompt(prompt, prompt_id=prompt_id, session=session)
        return self.stop(add(extra, rule), prompt_id=prompt_id, session=session)

    def state(self):
        path = os.path.join(self.project, store.STATE_FILE)
        if not os.path.isfile(path):
            return None
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def retired(self):
        path = os.path.join(self.project, store.RETIRED_MD)
        if not os.path.isfile(path):
            return ""
        with open(path, encoding="utf-8") as f:
            return f.read()

    def live(self):
        return "".join(t for p, t in self.rules().items() if p.startswith(store.RULES_DIR))

    def start(self, session="s2"):
        payload = {"session_id": session, "cwd": self.project, "hook_event_name": "SessionStart", "source": "startup"}
        return self.hook("SessionStart", payload)

    def bash(self, command, session="s2"):
        payload = {
            "session_id": session,
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_use_id": "t1",
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
        }
        return self.hook("PreToolUse", payload)

    def edited(self, rel, session="s1", tool="Edit"):
        payload = {
            "session_id": session,
            "tool_name": tool,
            "tool_input": {"file_path": os.path.join(self.project, rel)},
            "tool_response": {},
            "cwd": self.project,
            "hook_event_name": "PostToolUse",
        }
        return self.hook("PostToolUse", payload)

    def keep_guarded(self):
        """r1: a guarded rule (the words forbid running a command)."""
        self.prompt(FORBID)
        self.stop(
            'Done.\n<nsit add scope="*" guard="Bash(make deploy*)">Never run make deploy | why: it ships to production'
            "</nsit>"
        )
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Bash(make deploy*)")
        self.assertIn("deny", self.bash("make deploy")[1])


class EndTag(Base2):
    def test_the_end_tag_parses_in_the_form_the_ask_line_teaches(self):
        line = expiry.ask_line("r7", "the redesign ships", "Use the old checkout")
        taught = line[line.index("<nsit end") :]
        taught = taught[: taught.index("</nsit>") + len("</nsit>")]
        _, _, ends, rejects = tags.parse_every("Noted.\n" + taught)
        self.assertEqual((ends, rejects), (["r7"], []))

    def test_a_bad_end_tag_is_refused(self):
        _, _, ends, rejects = tags.parse_every('Noted.\n<nsit end="seven"></nsit>')
        self.assertEqual(ends, [])
        self.assertIn("rule id", rejects[0]["reason"])

    def test_an_end_tag_retires_the_rule_in_a_turn_with_no_correction_words(self):
        self.keep(' until="the cut-over"')
        self.assertIn(RULE, self.live())
        self.prompt("The order cut-over finished this morning. Add a gift-wrap function.", prompt_id="p2")
        self.assertQuiet(self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2"))
        self.assertNotIn(RULE, self.live())
        retired = self.retired()
        self.assertIn(RULE, retired)
        self.assertIn('the person said it ended: "The order cut-over finished this morning.', retired)
        self.assertNotIn("r1", self.state()["rules"])

    def test_an_end_tag_whose_words_mention_a_secret_does_not_quote_them(self):
        # as for the said line, the retired why leaves out the user's words when they mention a secret
        self.keep(' until="the cut-over"')
        self.prompt("The cut-over finished, the new token is live. Add a gift-wrap function.", prompt_id="p2")
        self.assertQuiet(self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2"))
        retired = self.retired()
        self.assertIn("the person said it ended: [not quoted: it mentions a secret]", retired)
        self.assertNotIn("the new token is live", retired)

    def test_an_end_tag_whose_prompt_mentions_a_secret_outside_the_excerpt_does_not_quote_it(self):
        self.keep(' until="the cut-over"')
        words = "The token rotated. " + "x " * 120 + "The order cut-over finished this morning, use Zz9."
        self.prompt(words, prompt_id="p2")
        self.assertQuiet(self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2"))
        self.assertIn("the person said it ended: [not quoted: it mentions a secret]", self.retired())

    def test_an_end_tag_from_another_turn_or_for_no_rule_changes_nothing(self):
        self.keep()
        self.assertIsNone(self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="old")[1] or None)
        self.assertIn(RULE, self.live())
        self.prompt("ok", prompt_id="p2")
        self.stop('Done.\n<nsit end="r9"></nsit>', prompt_id="p2")
        self.assertIn("r9", self.log())
        self.assertIn(RULE, self.live())

    def test_an_end_tag_ends_a_guarded_rule_only_when_the_prompt_names_its_id(self):
        # Claude's word alone never disarms a guard
        self.keep_guarded()
        self.prompt("The release freeze is over.", prompt_id="p2")
        self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2")
        self.assertIn("r1", self.state()["rules"])
        self.assertIn("names its id", self.log())
        self.assertIn("deny", self.bash("make deploy")[1])

    def refused_end_reason(self, result):
        code, out, _ = result
        block = json.loads(out)
        self.assertEqual((code, block["decision"]), (0, "block"))
        return block["reason"]

    def test_a_refused_end_of_a_guarded_rule_is_told_back_so_the_person_sees_it(self):
        # the person's case: Claude said the rule was dropped, the end was refused, and the rule and its guard
        # stayed with nothing said
        self.keep_guarded()
        self.prompt("I changed my mind: make deploy is fine to run from now on.", prompt_id="p2")
        reason = self.refused_end_reason(self.stop('Dropped that rule.\n<nsit end="r1"></nsit>', prompt_id="p2"))
        self.assertIn("your end tag for r1 was refused", reason)
        self.assertIn("still in force", reason)
        self.assertIn("Don't say it was dropped", reason)
        self.assertIn('"end r1"', reason)  # how the person confirms, with the id
        self.assertIn("r1", self.state()["rules"])
        self.assertIn("deny", self.bash("make deploy")[1])
        # the reply after the block goes through, even when it tries the end again
        self.assertQuiet(
            self.stop(
                'r1 is still kept; say "end r1" to end it.\n<nsit end="r1"></nsit>',
                prompt_id="p2",
                stop_hook_active=True,
            )
        )
        self.assertIn("r1", self.state()["rules"])
        # the person's word with the id ends it
        self.prompt("end r1", prompt_id="p3")
        self.assertQuiet(self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p3"))
        self.assertNotIn("r1", self.state()["rules"])
        self.assertNotIn("deny", self.bash("make deploy")[1])

    def test_a_refused_end_in_the_reply_after_another_block_is_still_told_back(self):
        # the review's case: a broken tag is asked about first, and the fixed end tag comes after that block
        self.keep_guarded()
        self.prompt("i changed my mind: make deploy is fine to run from now on", prompt_id="p2")
        first = self.refused_end_reason(self.stop('Dropped it.\n<nsit end="r1"/>', prompt_id="p2"))
        self.assertNotIn("your end tag for r1 was refused", first)
        reason = self.refused_end_reason(
            self.stop('Dropped it.\n<nsit end="r1"></nsit>', prompt_id="p2", stop_hook_active=True)
        )
        self.assertIn("your end tag for r1 was refused", reason)
        self.assertIn("r1", self.state()["rules"])
        # told once a turn: the next try in that turn goes through quietly
        self.assertQuiet(self.stop('r1 is still kept.\n<nsit end="r1"></nsit>', prompt_id="p2", stop_hook_active=True))
        # a new turn that tries again without the id is told again
        self.prompt("ok so drop it", prompt_id="p3")
        self.assertIn("r1 was refused", self.refused_end_reason(self.stop('<nsit end="r1"></nsit>', prompt_id="p3")))

    def test_a_refused_end_is_told_back_beside_a_rule_kept_in_the_same_reply(self):
        self.keep_guarded()
        self.prompt("Deploys are fine now. Also, always use retryFetch for API calls.", prompt_id="p2")
        reply = (
            'Done.\n<nsit end="r1"></nsit>\n'
            '<nsit add scope="src/**">Use retryFetch for API calls | why: the person said so</nsit>'
        )
        reason = self.refused_end_reason(self.stop(reply, prompt_id="p2"))
        self.assertIn("your end tag for r1 was refused", reason)
        self.assertIn("Use retryFetch for API calls", self.live())
        self.assertIn("r1", self.state()["rules"])

    def test_an_end_of_an_unguarded_rule_needs_no_ask(self):
        self.keep()
        self.prompt("That legacy orders rule is done with.", prompt_id="p2")
        self.assertQuiet(self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2"))
        self.assertNotIn(RULE, self.live())

    def test_a_prompt_naming_the_id_ends_the_guarded_rule(self):
        self.keep_guarded()
        self.prompt("The release freeze is over, so r1 can go.", prompt_id="p2")
        self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2")
        self.assertNotIn("r1", self.state()["rules"])
        self.assertNotIn(RULE, self.live())
        self.assertNotIn("deny", self.bash("make deploy")[1])

    def test_a_prompt_naming_another_id_ends_nothing_guarded(self):
        self.keep_guarded()
        self.prompt("The release freeze is over, r12 can go.", prompt_id="p2")
        self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2")
        self.assertIn("r1", self.state()["rules"])

    def test_a_product_name_ending_in_an_id_ends_nothing_guarded(self):
        # the person, 9 Dec: "a word like "Cloudflare R2" in my prompt counts as naming rule r2, so a guard can end by
        # accident; only count an id that stands as an id"
        self.keep_guarded()
        self.prompt("Upload the build to Cloudflare R1.", prompt_id="p2")
        self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2")
        self.assertIn("r1", self.state()["rules"])
        self.assertIn("deny", self.bash("make deploy")[1])

    def test_a_one_use_allow_neither_ends_nor_replaces_the_guarded_rule(self):
        # the person, 9 Dec: "allow is not naming". The grant lets one call through; the id it names is not the
        # person naming the rule, so a closing end or replace tag in that turn can't lift the guard
        for prompt in ("nsit allow r1", "/rules\nnsit allow r1", "Deploy the hotfix.\nnsit allow r1."):
            for tag in (
                '<nsit end="r1"></nsit>',
                '<nsit replace="r1" scope="*">Run make deploy only from CI | why: it ships to production</nsit>',
            ):
                with self.subTest(prompt=prompt, tag=tag):
                    self.tearDown()
                    self.setUp()
                    self.keep_guarded()
                    self.prompt(prompt, prompt_id="p2")
                    self.stop("Done.\n" + tag, prompt_id="p2")
                    self.assertEqual(self.state()["rules"]["r1"].get("guard"), "Bash(make deploy*)")
                    self.assertIn("Never run make deploy", self.live())

    def test_an_allow_and_a_separate_mention_of_the_id_still_names_it(self):
        self.keep_guarded()
        self.prompt("nsit allow r1\nThe freeze is over, so r1 can go.", prompt_id="p2")
        self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2")
        self.assertNotIn("r1", self.state()["rules"])


class IdStandsAsAnId(unittest.TestCase):
    """Only an id written as one names a rule: `r2` as a word of its own (the form the plugin shows), in backticks, or
    after "rule", in any case there. A name that ends in one (Cloudflare R2) or a word that holds one doesn't."""

    def names(self, prompt, rid="r2"):
        return lessons.prompt_names(lessons.prompt_marks(prompt), rid)

    def test_forms_that_name_the_rule(self):
        for prompt in (
            "end r2",
            "r2",
            "`r2` can go",
            "`R2` can go",
            "rule r2 is done",
            "Rule R2 is done",
            "rules r1 and r2 are done",
            "drop it (r2)",
            "r2, then r3",
            "The freeze is over, so r2 can go.",
            "Drop r2.",
        ):
            with self.subTest(prompt=prompt):
                self.assertTrue(self.names(prompt))

    def test_forms_that_dont(self):
        for prompt in (
            "Upload the build to Cloudflare R2.",
            "R2 is the bucket we use",
            "move the files from s3/r2 to disk",
            "the r2-bucket is full",
            "see r2.dev for the docs",
            "r2d2 is a droid",
            "r22 can go",
            "rr2",
            "nsit allow r2",
            "NSIT Allow r2.",
            "/rules\nnsit allow r2",
        ):
            with self.subTest(prompt=prompt):
                self.assertFalse(self.names(prompt))

    def test_a_command_is_still_named_as_before(self):
        self.assertTrue(lessons.prompt_names(lessons.prompt_marks("always run Make Lint first"), "make lint"))


class Reminder(Base2):
    def test_with_rules_kept_the_reminder_teaches_how_to_end_one(self):
        # without an ask line a rule could not be ended by saying so, as Claude would have no id and no form
        self.keep()
        out = self.prompt("That rule about legacy order paths doesn't apply any more, please drop it.", prompt_id="p2")
        context = out[1]
        self.assertIn('<nsit end="rN"></nsit>', context)
        self.assertIn("<!-- nsit:rN -->", context)

    def test_with_no_rule_kept_the_reminder_has_no_end_ask(self):
        out = self.prompt(CORRECTION)
        self.assertIn("nsit add", out[1])
        self.assertNotIn("nsit end", out[1])

    def test_a_state_file_with_only_stale_lines_brings_no_end_ask(self):
        # set_stale writes state.json in a project with no kept rule
        store.set_stale(self.project, [{"file": "CLAUDE.md", "line": 1, "span": "gone/x.py"}])
        out = self.prompt(CORRECTION)
        self.assertIn("nsit add", out[1])
        self.assertNotIn("nsit end", out[1])

    def test_a_state_file_that_cant_be_read_keeps_the_end_ask(self):
        # a rule may be in it; the Stop hook's next save sets it aside
        self.write(store.STATE_FILE, "{not json")
        out = self.prompt(CORRECTION)
        self.assertIn("nsit end", out[1])

    def test_words_about_how_long_it_lasts_bring_the_until_and_anchor_ask(self):
        for prompt in (
            CORRECTION,
            "Order calls go to /legacy/orders/ for now, not /orders/. That holds until the cut-over.",
            "Use /legacy/orders/ rather than /orders/ while LEGACY_ORDER_ROUTES is set in the config.",
            "Don't touch the billing module till the audit is over.",
        ):
            with self.subTest(prompt=prompt[:30]):
                self.assertIn(nominate.LASTS_ASK, nominate.reminder(prompt))

    def test_other_reminders_are_unchanged(self):
        for prompt in (
            "No, don't use fetch there. Use retryFetch instead, because plain fetch skips the auth refresh.",
            "Never run make deploy, it ships to production.",
            "Always use pnpm, not npm.",
        ):
            with self.subTest(prompt=prompt[:30]):
                self.assertNotIn(nominate.LASTS_ASK, nominate.reminder(prompt))
                self.assertTrue(nominate.reminder(prompt).startswith(nominate.REMINDER))

    def test_the_ask_teaches_the_fixed_list_and_the_anchor_form(self):
        for form in ("date:YYYY-MM-DD", "branch-merged:", "branch-gone:", "path-exists:", "path-gone:", "::"):
            self.assertIn(form, nominate.LASTS_ASK)


class KeepChecks(Base2):
    def test_an_anchor_that_is_there_is_kept(self):
        self.keep(' anchor="shop/config.py::LEGACY_ORDER_ROUTES"')
        self.assertEqual(self.state()["rules"]["r1"]["anchor"], "shop/config.py::LEGACY_ORDER_ROUTES")

    def test_an_anchor_that_isnt_there_is_dropped_and_logged(self):
        # three different rules: job 5's dedupe refuses the same rule in other words
        rules = (RULE, "Invoice calls use /legacy/invoices/", "Refund calls use /legacy/refunds/")
        for i, anchor in enumerate(("shop/config.py::NO_SUCH_FLAG", "shop/settings.py::LEGACY_ORDER_ROUTES", "x")):
            with self.subTest(anchor=anchor):
                rule = rules[i]
                self.keep(f' anchor="{anchor}"', rule=rule, prompt_id=f"p{i}")
                rid = f"r{i + 1}"
                self.assertIsNone(self.state()["rules"][rid]["anchor"])
                self.assertIn(f"anchor for {rid} left off", self.log())

    def test_an_end_already_met_is_dropped(self):
        self.keep(' until="date:2020-01-01"')
        self.assertIsNone(self.state()["rules"]["r1"]["until"])
        self.assertIn("until for r1 left off", self.log())


class SessionStart(Base2):
    def test_an_expired_rule_retires_and_claude_is_told(self):
        self.keep(' until="date:2020-01-02"')
        # kept before the date check could see it: written by hand into state.json, as an older plugin would
        st = self.state()
        st["rules"]["r1"]["until"] = "date:2020-01-02"
        store.write_file(os.path.join(self.project, store.STATE_FILE), json.dumps(st))
        _, out, _ = self.start()
        self.assertIn("rule r1 has ended (its end date 2020-01-02 has come)", out)
        self.assertIn(RULE, out)
        self.assertNotIn(RULE, self.live())
        self.assertIn("because: its end date 2020-01-02 has come", self.retired())

    def test_an_anchor_gone_retires_the_rule(self):
        self.keep(' anchor="shop/config.py::LEGACY_ORDER_ROUTES"')
        self.write("shop/config.py", "DEBUG = False\n")
        _, out, _ = self.start()
        self.assertIn("rule r1 has ended (`LEGACY_ORDER_ROUTES` no longer in code)", out)
        self.assertIn("because: `LEGACY_ORDER_ROUTES` no longer in code", self.retired())
        self.assertNotIn(RULE, self.live())

    def test_an_anchor_moved_follows_the_code(self):
        self.keep(' anchor="shop/config.py::LEGACY_ORDER_ROUTES"')
        self.write("shop/config.py", "DEBUG = False\n")
        self.write("shop/settings.py", "LEGACY_ORDER_ROUTES = True\n")
        _, out, _ = self.start()
        self.assertEqual(self.state()["rules"]["r1"]["anchor"], "shop/settings.py::LEGACY_ORDER_ROUTES")
        self.assertIn(RULE, self.live())
        self.assertIn("r1", out)
        self.assertIn("shop/settings.py", out)

    def test_an_end_it_cant_check_is_asked_about_with_the_rule_and_its_id(self):
        self.keep(' until="the cut-over, which the person will announce"')
        _, out, _ = self.start()
        self.assertIn(
            f"never-say-it-twice: rule r1 ({RULE}) lasts until the cut-over, which the person will announce; if that "
            'happened, end it with <nsit end="r1"></nsit>',
            out,
        )
        self.assertIn(RULE, self.live())

    def test_stale_claude_md_lines_are_named_and_kept_in_state(self):
        self.write("scripts/run_tests.py", "\n")
        self.write("CLAUDE.md", "# Project\n\nRun the tests with `python3 tools/run_tests.py`.\n")
        _, out, _ = self.start()
        self.assertIn(
            "never-say-it-twice: `CLAUDE.md` line 3 names `python3 tools/run_tests.py`, but `tools/run_tests.py` is "
            "gone; `scripts/run_tests.py` exists.",
            out,
        )
        stale = self.state()["stale_lines"]
        self.assertEqual([(s["file"], s["line"], s["now"]) for s in stale], [("CLAUDE.md", 3, "scripts/run_tests.py")])
        # fixed by hand: the next start clears it
        self.write("CLAUDE.md", "# Project\n\nRun the tests with `python3 scripts/run_tests.py`.\n")
        self.start("s3")
        self.assertEqual(self.state()["stale_lines"], [])

    def test_a_project_with_nothing_to_say_stays_quiet_and_unwritten(self):
        self.assertQuiet(self.start())
        self.assertIsNone(self.state())


class EndingStopsTheGuard(Base2):
    """The spec's test: each of job 2's own ways to end a rule stops its guard (the retire table, job 4)."""

    def test_expiry(self):
        self.keep_guarded()
        st = self.state()
        st["rules"]["r1"]["until"] = "date:2020-01-01"
        store.write_file(os.path.join(self.project, store.STATE_FILE), json.dumps(st))
        self.start()
        self.assertQuiet(self.bash("make deploy"))

    def test_an_anchor_gone(self):
        self.write("deploy/Makefile", "deploy:\n\tship\n")
        st_anchor = "deploy/Makefile::deploy:"
        self.keep_guarded()
        st = self.state()
        st["rules"]["r1"]["anchor"] = st_anchor
        store.write_file(os.path.join(self.project, store.STATE_FILE), json.dumps(st))
        self.write("deploy/Makefile", "build:\n\tmake\n")
        self.start()
        self.assertQuiet(self.bash("make deploy"))


class AfterAnEdit(Base2):
    def test_an_edit_that_moves_the_anchor_moves_it_at_once(self):
        self.keep(' anchor="shop/config.py::LEGACY_ORDER_ROUTES"')
        self.write("shop/config.py", "DEBUG = False\n")
        self.write("shop/settings.py", "LEGACY_ORDER_ROUTES = True\n")
        self.edited("shop/config.py")
        self.assertEqual(self.state()["rules"]["r1"]["anchor"], "shop/settings.py::LEGACY_ORDER_ROUTES")

    def test_an_edit_that_removes_the_anchor_tells_claude_and_waits_for_the_next_start(self):
        # mid-edit is where "gone" can't be trusted: the line may be on its way to another file
        self.keep(' anchor="shop/config.py::LEGACY_ORDER_ROUTES"')
        self.write("shop/config.py", "DEBUG = False\n")
        _, out, _ = self.edited("shop/config.py")
        self.assertIn("r1", self.state()["rules"])
        self.assertIn("LEGACY_ORDER_ROUTES", json.loads(out)["hookSpecificOutput"]["additionalContext"])

    def test_an_edit_to_another_file_says_nothing(self):
        self.keep(' anchor="shop/config.py::LEGACY_ORDER_ROUTES"')
        self.assertQuiet(self.edited("shop/orders.py"))
        self.assertNotIn("not a Bash call", self.log())
