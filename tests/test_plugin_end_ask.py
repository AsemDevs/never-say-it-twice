"""A rule kept with no end, from a message that said how long it holds, gets one ask.

In job 2 a, the user says the rule holds while a flag is in a config file, and Claude can write that condition into
the rule's text with no until= or anchor=, so nothing could ever end the rule."""

import json
import os

import plugin_support  # noqa: F401  (import path)
from nsit import lessons, main, scrub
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

    def test_time_words_about_the_task_bring_no_ask(self):
        # the person's case (9 Dec): "for now just list which files" was about the task, not about a rule
        self.prompt("For now just list which files call the API. Also, always use retryFetch for every API call.")
        self.assertQuiet(self.stop("Here they are.\n\n" + NO_END))
        self.assertNotIn("asked once", self.log())
        self.assertIn("Use retryFetch for every API call", "".join(self.rules().values()))

    def test_a_condition_word_in_another_sentence_still_asks(self):
        # "that holds while …" points back at the rule without its words: a condition is always about a rule
        self.prompt(
            "Always use retryFetch for every API call. For now just list which files call it. That holds while "
            "OLD_AUTH is set in src/config.py."
        )
        self.assertNotIn("lasts_sentences", self.note())
        self.assertIsNotNone(self.block(self.stop("Done.\n\n" + NO_END)))

    def test_the_note_keeps_digests_never_the_words(self):
        self.prompt("For now just list which files call the API. Also, always use retryFetch for every API call.")
        stored = json.dumps(self.note()["lasts_sentences"])
        for word in ["retryfetch", "retryFetch", "list", "files", "API"]:
            self.assertNotIn(word, stored)

    def test_a_dotted_name_doesnt_split_the_rule_s_sentence(self):
        # the review's first bug: `logger.debug`, `lib.retryFetch` and "e.g." are no sentence ends
        for prompt, tag in [
            (
                "For now, log with logger.debug instead of print in the payment service.",
                '<nsit add scope="src/**">Log with logger.debug, not print, in the payment service | why: asked</nsit>',
            ),
            (
                "For now, use e.g. the staging database for integration tests against orders.",
                (
                    '<nsit add scope="src/**">Use the staging database for integration tests against orders | why: '
                    "asked</nsit>"
                ),
            ),
        ]:
            with self.subTest(prompt=prompt):
                self.setUp()
                self.prompt(prompt)
                self.assertIsNotNone(self.block(self.stop("Done.\n\n" + tag)))

    def test_a_pasted_log_before_the_rule_keeps_its_sentence(self):
        # the review's second bug: the last sentences are kept too, as prompt_marks keeps both ends
        log = "".join(f"ERROR upstream call {i} timed out after 10s\n" for i in range(80))
        self.prompt(log + "For now, use retryFetch for every API call.")
        self.assertIsNotNone(self.block(self.stop("Done.\n\n" + NO_END)))

    def test_a_prompt_that_mentions_a_secret_keeps_no_sentences(self):
        # the review's third bug: digests of a passphrase's parts would be readable with a word list
        self.prompt(
            "For now, the staging db password is correct-horse-battery-staple, use it in the integration tests."
        )
        self.assertNotIn("lasts_sentences", self.note())

    def test_a_prompt_the_scrubber_would_change_keeps_no_sentences(self):
        # the landing review (9 Dec): a credential in a URL, with no secret word in the prompt, was split into its
        # parts and the password's digest kept. Each URL is built in two parts so ./check doesn't read it as a secret
        for prompt, secret in [
            ("For now, point the cache at redis://admin:" + "hunter22@cache.internal/0.", "hunter22"),
            ("For now, clone from https://k7Hq2Zp9Xw4" + "@github.com/org/repo.git and build it.", "k7Hq2Zp9Xw4"),
        ]:
            with self.subTest(secret=secret[:4]):
                self.setUp()
                self.prompt(prompt)
                note = self.note()
                self.assertNotIn("lasts_sentences", note)
                stored = json.dumps(note)
                for word in {secret, secret.lower()} | main._stems(secret):
                    self.assertNotIn(lessons._mark([word]), stored)
                    self.assertNotIn(word, stored)

    def test_the_prompt_marks_hold_no_digest_of_what_the_scrubber_cuts(self):
        # the fix check (9 Dec), on main before it: with no secret word in the prompt, the marks were taken from the
        # raw prompt, so a URL's credential was digested with little around it (`:<password>@localhost` as a path)
        for prompt in [
            "for now point the cache at redis://:hunter2" + "@localhost:6379 and run the tests",
            "use redis://admin:hunter2" + "@db.example.com:6379/0 for the cache",
            "clone https://k7Hq2Zp9Xw4" + "@github.com/org/repo.git and build it",
        ]:
            with self.subTest(prompt=prompt[:20]):
                self.setUp()
                self.prompt(prompt)
                stored = json.dumps(self.note())

                def flat(marks):
                    return {m for v in marks.values() if isinstance(v, list) for m in v}

                cut = flat(lessons.prompt_marks(prompt)) - flat(lessons.prompt_marks(scrub.scrub(prompt)))
                self.assertTrue(cut)
                for mark in cut:
                    self.assertNotIn(mark, stored)

    def test_a_prompt_the_scrubber_leaves_alone_keeps_its_marks_as_before(self):
        # the person's call (9 Dec): marks from the scrubbed prompt only when the scrubber changes it
        for prompt in [
            "No, run `npm test -- --watch` before you push, and fix src/api/client.ts first.",
            "nsit allow r2, then git push origin main",
        ]:
            with self.subTest(prompt=prompt[:20]):
                self.setUp()
                self.assertEqual(scrub.scrub(prompt), prompt)
                self.prompt(prompt)
                self.assertEqual(self.note()["prompt_marks"], lessons.prompt_marks(prompt))

    def test_when_the_sentences_cant_tell_it_asks_as_before(self):
        # round 1's check: time words alone in their piece, a rule in a long prompt's unread middle, time words past
        # a sentence's read, and "vs." splitting the rule's sentence
        log = "".join(f"ERROR upstream call {i} timed out after 10s\n" for i in range(50))
        for prompt in [
            "For now:\n- use retryFetch for every API call\n- list which files call it",
            "Two rules for now:\n- use retryFetch for every API call\n- never log the body",
            "For now... use retryFetch for every API call.",
            "For now! Use retryFetch for every API call.",
            "For now; use retryFetch for every API call.",
            log + "For now, use retryFetch for every API call.\n" + log,
            " ".join(f"word{i}" for i in range(300)) + " and for now use retryFetch for every API call",
            "For now use retryFetch vs. plain fetch for every API call.",
        ]:
            with self.subTest(prompt=prompt[:40]):
                self.setUp()
                self.prompt(prompt)
                self.assertIsNotNone(self.block(self.stop("Done.\n\n" + NO_END)))

    def test_one_long_sentence_keeps_a_bounded_note(self):
        self.prompt("For now " + " ".join(f"word{i}" for i in range(20000)))
        self.assertLess(len(json.dumps(self.note()["lasts_sentences"])), 20000)

    def test_time_words_in_the_rule_s_own_sentence_still_ask(self):
        self.prompt("List which files call the API. For now, always use retryFetch for every API call.")
        self.assertIsNotNone(self.block(self.stop("Done.\n\n" + NO_END)))

    def test_a_note_from_before_this_change_still_asks(self):
        # a note with `lasts` and no sentences: asked, as before, even for loose time words about the task
        self.prompt("For now just list which files call the API. Also, always use retryFetch for every API call.")
        path = os.path.join(self.data, "sessions", "s1.json")
        note = self.note()
        self.assertIn("lasts_sentences", note)
        note.pop("lasts_sentences")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(note, f)
        self.assertIsNotNone(self.block(self.stop("Done.\n\n" + NO_END)))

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
        # words that forbid keep the rule guarded, and its replace must not be refused as "guarded"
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
        # the replace answer re-raises the same line's proposal, which must not block again after a block
        with open(os.path.join(self.project, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write(CLAUDE_MD)
        # all the code in shop/, so a shop rule covers the project-wide line (store.covers_the_project)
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
        # a check that read the tag would miss an anchor left off at keep time, leaving the rule with no end
        self.prompt(LASTING)
        gone = NO_END.replace('scope="src/api/**"', 'scope="src/api/**" anchor="src/config.py::NOT_THERE = 1"')
        reason = self.block(self.stop("Done.\n\n" + gone))
        self.assertIn("rule r1 was kept with no until or anchor", reason)
        self.assertIn("Its anchor was left off: `src/config.py::NOT_THERE = 1` isn't there now", reason)

    def test_an_until_dropped_as_the_rule_is_kept_gets_the_ask(self):
        # an end that has come already is left off at keep time: the rule is then kept with no end, whatever the tag
        self.prompt(LASTING)
        past = NO_END.replace('scope="src/api/**"', 'scope="src/api/**" until="date:2020-01-01"')
        reason = self.block(self.stop("Done.\n\n" + past))
        self.assertIn("until for r1 left off: its end has come already", self.log())
        self.assertIsNotNone(reason)
        self.assertIn("rule r1 was kept with no until or anchor", reason)
        self.assertIsNone(self.live()["r1"].get("until"))

    def test_the_ask_keeps_the_rules_own_form(self):
        # an example that always showed scope= would make a task or moment rule come back scoped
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
