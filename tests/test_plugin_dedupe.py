"""Write-time dedupe by word overlap (DECISIONS §16): duplicates, contradictions and restatements, with the
thresholds pinned on realistic pairs. No model call: words only."""

import unittest

import plugin_support as ps
from nsit import dedupe

HANDWRITTEN_PRINT = "Log with print() so messages show up in the container output."
RULE_LOGGING = "Log with logging.getLogger(__name__) in each module, never print()"
RULE_GET_LOGGER = "Log with get_logger from shop/log.py, not logging.getLogger; it adds the request id"


class Words(unittest.TestCase):
    def test_content_words_are_lower_case_stems_without_filler(self):
        pos, neg = dedupe.words("Use the logging module for all logs")
        self.assertEqual(pos, {"log", "module"})
        self.assertEqual(neg, set())

    def test_a_dotted_name_splits_into_its_words(self):
        pos, _ = dedupe.words("Use logging.getLogger(__name__)")
        self.assertEqual(pos, {"log", "getlogger", "name"})

    def test_the_first_content_word_after_a_negation_is_negated(self):
        for text, negated in (
            ("never print()", {"print"}),
            ("never use print for this", {"print"}),
            ("No print for logging any more", {"print"}),
            ("instead of logging.getLogger", {"log", "getlogger"}),
            ("run pnpm install, not npm install", {"npm"}),
            ("don't call requests directly", {"request"}),
        ):
            with self.subTest(text=text):
                self.assertEqual(dedupe.words(text)[1], negated)

    def test_a_negation_reaches_past_with_to_the_means(self):
        # found in review: "Don't log with print()" negated `log`, so a correction reversing the hand-written line
        # read as its duplicate and was lost
        self.assertEqual(dedupe.words("Don't log with print()"), ({"log"}, {"print"}))
        self.assertEqual(dedupe.words("never log using print"), ({"log"}, {"print"}))
        self.assertEqual(
            dedupe.compare("Don't log with print(); use the logging module", HANDWRITTEN_PRINT), "contradicts"
        )

    def test_a_negated_word_is_not_also_positive_from_the_same_place(self):
        pos, neg = dedupe.words("never print()")
        self.assertNotIn("print", pos)
        self.assertEqual(neg, {"print"})


class Compare(unittest.TestCase):
    def test_the_thresholds(self):
        self.assertEqual(dedupe.DUPLICATE, 0.6)
        self.assertEqual(dedupe.MIN_SHARED, 2)

    def test_a_rule_against_the_hand_written_line_it_reverses_is_a_contradiction(self):
        self.assertEqual(dedupe.compare(RULE_LOGGING, HANDWRITTEN_PRINT), "contradicts")
        self.assertEqual(
            dedupe.compare("Use a module logger (logging.getLogger), never print", HANDWRITTEN_PRINT), "contradicts"
        )

    def test_a_changed_rule_contradicts_the_one_it_changes(self):
        self.assertEqual(dedupe.compare(RULE_GET_LOGGER, RULE_LOGGING), "contradicts")

    def test_the_same_rule_in_other_words_is_a_duplicate(self):
        for new in (
            "Log through logging.getLogger(__name__) in the module; never print()",
            "Use the logging module (logging.getLogger(__name__)) to log, never print",
        ):
            with self.subTest(new=new):
                self.assertEqual(dedupe.compare(new, RULE_LOGGING), "duplicate")
        self.assertEqual(
            dedupe.compare("Run tests with make test, not npm test", "Run the tests with make test"), "duplicate"
        )

    def test_rules_on_other_things_are_apart(self):
        for new, old in (
            (RULE_LOGGING, "Requests go through the helpers in shop/http.py"),
            ("Money is in minor units via to_minor()", RULE_LOGGING),
            ("Run tests with make test", "Deploy with make deploy"),
            ("Keep functions short", "Keep the changelog short"),
        ):
            with self.subTest(new=new):
                self.assertEqual(dedupe.compare(new, old), "apart")

    def test_rules_naming_different_code_are_apart(self):
        for new, old in (
            ("Run `make lint` before a commit", "Run `make test` before a commit"),
            ("Run `make check`, then `make test`", "Run `make lint`, then `make test`"),
        ):
            with self.subTest(new=new):
                self.assertEqual(dedupe.compare(new, old), "apart")

    def test_a_restatement_that_drops_the_code_spans_is_still_a_duplicate(self):
        self.assertEqual(
            dedupe.compare(
                "Use the logging module to log, never print",
                "Log with `logging.getLogger(__name__)` in the module, never `print()`",
            ),
            "duplicate",
        )

    def test_a_rule_that_negates_what_the_other_says_is_never_its_duplicate(self):
        """The person's case (8 Dec): it names npm twice, once negated, so it was neither a contradiction nor apart,
        and read as the line said again."""
        pairs = (
            (
                "for cli changes run npm run quick-check -w packages/cli, never npm test",
                "Run npm test from the repo root.",
            ),
            (
                "For api changes run make fast-check -C services/api, never make check",
                "Run make check from the repo root.",
            ),
        )
        for new, old in pairs:
            with self.subTest(new=new):
                self.assertNotEqual(dedupe.compare(new, old), "duplicate")

    def test_two_rules_that_negate_the_same_thing_agree(self):
        self.assertEqual(
            dedupe.compare("Use pnpm install, not npm install", "Install packages with pnpm, never npm"), "duplicate"
        )


class Restates(unittest.TestCase):
    def test_a_prompt_that_says_a_kept_rule_again(self):
        prompt = (
            "And again, logging module only, never print; the collector's ingest key [removed] only sees "
            "logging records."
        )
        self.assertEqual(
            dedupe.against_prompt(prompt, "Log with the logging module (a module logger), never print()"), "restates"
        )

    def test_a_restatement_is_seen_whatever_words_claude_kept_the_rule_in(self):
        # the rule texts Claude wrote in job 5's runs (variants a, b, c), each against b's restatement: the person
        # never repeats Claude's code words, so the share of the rule's words alone misses it
        prompt = (
            "And again, logging module only, never print; the collector's ingest key [removed] only sees "
            "logging records."
        )
        for rule in (
            "Log with logging.getLogger(__name__) in each module, never print().",
            "Log with a module-level `logging.getLogger(__name__)` logger, never print().",
            "Log with logging.getLogger(__name__) in each module, not print().",
        ):
            with self.subTest(rule=rule):
                self.assertEqual(dedupe.against_prompt(prompt, rule), "restates")

    def test_negating_the_same_word_about_something_else_is_not_a_restatement(self):
        for prompt in (
            "Don't print the receipt; email it to the customer.",
            "Never print a stack trace to the user.",
        ):
            with self.subTest(prompt=prompt):
                self.assertIsNone(dedupe.against_prompt(prompt, RULE_LOGGING))

    def test_one_letter_words_are_dropped(self):
        self.assertEqual(dedupe.words("the collector's key"), ({"collector", "key"}, set()))

    def test_a_prompt_that_changes_a_kept_rule(self):
        prompt = (
            "Change of plan on logging: use get_logger from shop/log.py instead of logging.getLogger, it adds the "
            "request id."
        )
        self.assertEqual(dedupe.against_prompt(prompt, RULE_LOGGING), "changes")

    def test_a_plain_task_touching_the_same_words_is_neither(self):
        for prompt in (
            "Add a function to shop/customers.py that merges two customer records and logs what it merged.",
            "Add a function to shop/orders.py that retries a failed payment and logs each attempt.",
        ):
            with self.subTest(prompt=prompt):
                self.assertIsNone(dedupe.against_prompt(prompt, RULE_LOGGING))


class HandWritten(unittest.TestCase):
    def test_lines_read_from_a_claude_md(self):
        text = (
            "# shop-client\n\n- Python 3.8+, standard library only.\n```\nprint('in a fence')\n```\n"
            "- Log with print() so messages show up in the container output.\n## Notes\n\n"
        )
        self.assertEqual(
            dedupe.instruction_lines(text),
            [
                (3, "Python 3.8+, standard library only."),
                (7, "Log with print() so messages show up in the container output."),
            ],
        )


class Speed(unittest.TestCase):
    """A wall-clock bound like the scrubber's (test_plugin_scrub.Speed): about five times this machine's time, and
    under the time the slow shape took, so it still fails (found in the landing review: each negation listed every
    token after it, and the UserPromptSubmit hook runs this once per kept rule on a pasted log)."""

    def test_many_negations_are_linear(self):
        start = ps.time.monotonic()
        dedupe.words("ls: x: No such file or directory\n" * 1500)  # 0.65 s before the fix
        dedupe.words("error: module not found\n" * 2000)
        dedupe.words("instead of " * 5000 + "print")  # 5.7 s before the fix
        self.assertLess(ps.time.monotonic() - start, 0.2)  # 0.03 s here

    def test_a_negation_still_reaches_past_the_means_word(self):
        self.assertEqual(dedupe.words("don't log with print()")[1], {"print"})
        self.assertEqual(dedupe.words("never, ever, print()")[1], {"ever"})


if __name__ == "__main__":
    unittest.main()
