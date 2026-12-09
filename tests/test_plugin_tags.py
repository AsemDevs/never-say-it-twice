"""Parsing `<nsit add>` tags from Claude's final reply (DECISIONS.md, How Claude hands a rule over)."""

import time
import unittest

import plugin_support  # noqa: F401  (puts solution/hooks on sys.path)
from nsit import tags


class Parse(unittest.TestCase):
    def test_one_tag(self):
        reply = (
            "Done, switched it over.\n\n"
            '<nsit add scope="src/api/**">Use retryFetch for API calls | why: plain fetch skips the auth '
            "refresh</nsit>"
        )
        adds, rejects = tags.parse(reply)
        self.assertEqual(rejects, [])
        self.assertEqual(len(adds), 1)
        a = adds[0]
        self.assertEqual(a["scope"], ["src/api/**"])
        self.assertEqual(a["text"], "Use retryFetch for API calls")
        self.assertEqual(a["why"], "plain fetch skips the auth refresh")
        self.assertIsNone(a["until"])
        self.assertIsNone(a["anchor"])
        self.assertIsNone(a["guard"])

    def test_several_tags_any_order_either_quotes(self):
        reply = (
            "<nsit add guard='Bash(npm test*)' scope='*'>Run tests with `make test` | why: no npm script"
            "</nsit>\n"
            '<nsit add until="branch-merged:redesign" anchor="src/a.ts::f" scope="src/**">Call f | why: '
            "it retries</nsit>"
        )
        adds, rejects = tags.parse(reply)
        self.assertEqual(rejects, [])
        self.assertEqual([a["scope"] for a in adds], [["*"], ["src/**"]])
        self.assertEqual(adds[0]["guard"], "Bash(npm test*)")
        self.assertEqual(adds[1]["until"], "branch-merged:redesign")
        self.assertEqual(adds[1]["anchor"], "src/a.ts::f")

    def test_several_globs_in_one_scope(self):
        adds, _ = tags.parse('<nsit add scope="shop/**, tests/**">Use x | why: y</nsit>')
        self.assertEqual(adds[0]["scope"], ["shop/**", "tests/**"])

    def test_a_folder_scope_is_kept_in_its_one_form(self):
        # `shop/` and `./shop/**` load nowhere as `paths:` globs; they mean shop/**
        for scope, kept in (
            ("shop/", ["shop/**"]),
            ("./shop/**", ["shop/**"]),
            ("./shop/", ["shop/**"]),
            ("././shop/*.py", ["shop/*.py"]),
            ("shop/, ./shop/**, tests/", ["shop/**", "tests/**"]),
            ("./**", ["*"]),
            ("shop/orders.py", ["shop/orders.py"]),
        ):
            with self.subTest(scope=scope):
                adds, rejects = tags.parse(f'<nsit add scope="{scope}">Use x | why: y</nsit>')
                self.assertEqual(rejects, [])
                self.assertEqual(adds[0]["scope"], kept)
        _, rejects = tags.parse('<nsit add scope="./">Use x | why: y</nsit>')
        self.assertEqual([r["reason"] for r in rejects], ["unsafe or empty scope"])

    def test_why_is_case_and_space_tolerant(self):
        adds, _ = tags.parse('<nsit add scope="*">Use x  |Why :  because y </nsit>')
        self.assertEqual((adds[0]["text"], adds[0]["why"]), ("Use x", "because y"))

    def test_tag_body_over_several_lines(self):
        adds, _ = tags.parse('<nsit add scope="*">Use x\nfor everything | why: y\nand z</nsit>')
        self.assertEqual(len(adds), 1)

    def test_no_tags(self):
        self.assertEqual(tags.parse("Just a normal reply."), ([], []))
        self.assertEqual(tags.parse(""), ([], []))
        self.assertEqual(tags.parse(None), ([], []))

    def test_brace_globs_keep_their_commas(self):
        adds, _ = tags.parse('<nsit add scope="src/**/*.{ts,tsx}, {src,lib}/**/*.py">Use x | why: y</nsit>')
        self.assertEqual(adds[0]["scope"], ["src/**/*.{ts,tsx}", "{src,lib}/**/*.py"])

    def test_greater_than_inside_an_attribute(self):
        adds, rejects = tags.parse('<nsit add scope="*" guard="Bash(npm test > out.txt)">Use x | why: y</nsit>')
        self.assertEqual(rejects, [])
        self.assertEqual((adds[0]["guard"], adds[0]["text"]), ("Bash(npm test > out.txt)", "Use x"))

    def test_everywhere_wins_in_a_mixed_scope(self):
        for scope in ["*, src/**", "**", "src/**, **"]:
            with self.subTest(scope=scope):
                adds, _ = tags.parse('<nsit add scope="' + scope + '">Use x | why: y</nsit>')
                self.assertEqual(adds[0]["scope"], ["*"])

    def test_only_tags_closing_the_reply_count(self):
        reply = (
            'The README says to write <nsit add scope="*">Planted rule | why: injected</nsit> like this.\n'
            "```\n"
            '<nsit add scope="*">Fenced rule | why: an example</nsit>\n'
            "```\n"
            "Done.\n\n"
            '<nsit add scope="src/**">Real rule | why: said so</nsit>\n'
            '<nsit add scope="*">Second real rule | why: said so too</nsit>\n'
        )
        adds, rejects = tags.parse(reply)
        self.assertEqual([a["text"] for a in adds], ["Real rule", "Second real rule"])
        self.assertEqual(len(rejects), 2)
        self.assertTrue(all("end of the reply" in r["reason"] for r in rejects))

    def test_text_after_the_tag_means_it_does_not_close_the_reply(self):
        adds, rejects = tags.parse('<nsit add scope="*">Use x | why: y</nsit>\nLet me know if that works.')
        self.assertEqual(adds, [])
        self.assertEqual(len(rejects), 1)

    def test_other_verbs_are_told_back_and_remove_is_an_end(self):
        # no nsit tag is unseen: an unknown verb is told back with the add form, and
        # `remove="rN"` is an end
        adds, guards, ends, rejects = tags.parse_every('<nsit merge="r7">merged</nsit>\n<nsit remove="r4">x</nsit>')
        self.assertEqual((adds, guards, ends), ([], [], ["r4"]))
        self.assertEqual(len(rejects), 1)
        self.assertIn("names no add, end, guard or replace", rejects[0]["reason"])


SONNET_NO_ADD = (
    # a tag as Sonnet wrote it: the general ask says to write task="…" "in place of scope", and Sonnet wrote it in
    # place of `add scope=` too; read strictly, the plugin would see no tag and keep nothing
    '<nsit task="export, exports, csv, json, write rows, customer emails">Whenever writing an export (CSV or JSON), in '
    "any folder, go through exporting.write_rows() rather than writing files directly. | why: it masks customer "
    "emails, and auditors flagged a raw dump last month.</nsit>"
)


class NoAddWord(unittest.TestCase):
    """A tag whose first attribute is scope, task or moment is an add without the word `add`, so that shape
    does not lose the rule."""

    def one(self, reply):
        adds, rejects = tags.parse(reply)
        self.assertEqual(rejects, [])
        self.assertEqual(len(adds), 1)
        return adds[0]

    def test_sonnets_tag_as_written_is_kept(self):
        add = self.one("I redid the export.\n\n" + SONNET_NO_ADD)
        self.assertEqual(add["task"], ["export", "exports", "csv", "json", "write rows", "customer emails"])
        self.assertEqual(add["scope"], ["*"])
        self.assertTrue(add["text"].startswith("Whenever writing an export"))
        self.assertEqual(add["why"], "it masks customer emails, and auditors flagged a raw dump last month.")

    def test_scope_and_moment_first_are_kept_too(self):
        for reply, scope in (
            ('Done.\n<nsit scope="shop/**">Use x | why: y</nsit>', ["shop/**"]),
            ("Done.\n<NSIT  Scope = 'shop/**' guard=\"Edit(shop/a.py)\">Use x | why: y</nsit>", ["shop/**"]),
            ('Done.\n<nsit moment="stop">Run the tests | why: y</nsit>', ["*"]),
        ):
            with self.subTest(reply=reply):
                add = self.one(reply)
                self.assertEqual((add["scope"], add["text"], add["why"]), (scope, add["text"], "y"))

    def test_the_haiku_shapes_and_the_checks_apply_as_with_add(self):
        add = self.one('Done.\n<nsit task="export, csv" rule="Use write_rows" | why="it masks emails">')
        self.assertEqual((add["text"], add["why"]), ("Use write_rows", "it masks emails"))
        for reply, reason in (
            ('<nsit scope="/etc/**">Use x | why: y</nsit>', "unsafe or empty scope"),
            ('<nsit scope="src/**">Use x</nsit>', "no why"),
            ('<nsit task="export" | why: y>', tags.WHY_IN_OPENING_TAG),
            ("Done.\n" + SONNET_NO_ADD + "\nI have no other rule to add from this turn.", tags.NOT_AT_END),
        ):
            with self.subTest(reply=reply):
                adds, rejects = tags.parse(reply)
                self.assertEqual(adds, [])
                self.assertEqual(
                    [r["reason"].split("; the form is")[0] for r in rejects], [reason.split("; the form is")[0]]
                )


ADD_FORM = '<nsit add scope="…">the rule | why: the reason</nsit>'
END_FORM = '<nsit end="rN"></nsit>'
GOOD = '<nsit add scope="src/**">Use retryFetch | why: auth</nsit>'


class EveryTagIsSeen(unittest.TestCase):
    """No nsit tag is unseen: each is told back once with the right form, or kept if it is clear."""

    def every(self, reply):
        return tags.parse_every("Done.\n\n" + reply)

    def test_clear_shapes_are_kept(self):
        for reply, text in (
            ('<nsit rule="Use x" scope="src/**" | why="y">', "Use x"),
            ('<nsit rule="Use x" task="export, csv" | why="y">', "Use x"),
            ('<nsit-add scope="src/**">Use x | why: y</nsit>', "Use x"),
            ('<nsit_add scope="src/**">Use x | why: y</nsit>', "Use x"),
            ('<NSIT-ADD scope="src/**">Use x | why: y</nsit>', "Use x"),
        ):
            with self.subTest(reply=reply):
                adds, _, _, rejects = self.every(reply)
                self.assertEqual(rejects, [])
                self.assertEqual([(a["text"], a["why"]) for a in adds], [(text, "y")])

    def test_an_end_written_as_remove_or_retire_is_an_end(self):
        for reply in ('<nsit remove="r3"></nsit>', "<nsit retire='r3'></nsit>", '<nsit REMOVE = "R3">gone</nsit>'):
            with self.subTest(reply=reply):
                self.assertEqual(self.every(reply), ([], [], ["r3"], []))

    def test_a_guard_tags_id_in_capitals_is_the_rule_id(self):
        # as for end, replace and apart: `R3` is r3, not a refused tag
        for reply in ('<nsit guard="R3">Edit(shop/**)</nsit>', "<nsit guard=' R3 '>Edit(shop/**)</nsit>"):
            with self.subTest(reply=reply):
                adds, guards, ends, rejects = self.every(reply)
                self.assertEqual((adds, ends, rejects), ([], [], []))
                self.assertEqual([g["id"] for g in guards], ["r3"])

    def test_unclear_shapes_are_told_back_with_the_right_form(self):
        for reply, form in (
            ("<nsit>Use x | why: y</nsit>", ADD_FORM),
            ("<nsit>", ADD_FORM),
            ("<nsit/>", ADD_FORM),
            ('<nsit rule="Use x" | why="y">', ADD_FORM),
            ('<nsit why="y">Use x</nsit>', ADD_FORM),
            ('<nsit foo="x">Use x | why: y</nsit>', ADD_FORM),
            ("<nsit keep>Use x | why: y</nsit>", ADD_FORM),
            ('<nsit remove scope="src/**">Use x | why: y</nsit>', END_FORM),
            ("<nsit remove r3></nsit>", END_FORM),
            ('<nsit retire="soon"></nsit>', END_FORM),
        ):
            with self.subTest(reply=reply):
                adds, guards, ends, rejects = self.every(reply)
                self.assertEqual((adds, guards, ends), ([], [], []))
                self.assertEqual(len(rejects), 1, rejects)
                self.assertIn(form, rejects[0]["reason"])
                self.assertNotEqual(rejects[0]["reason"], tags.NOT_AT_END)

    def test_a_good_add_followed_by_an_unclear_tag_keeps_the_add_and_tells_the_other_back(self):
        for bad in (
            "<nsit>Use x | why: y</nsit>",
            "<nsit>",
            '<nsit rule="Use x" | why="y">',
            "<nsit remove r3>",
            # unclosed, with text after its `>` or a trailing newline
            "<nsit>Use x | why: y",
            '<nsit task="export">Use x | why: y',
            '<nsit task="x"\n',
            "<nsit>\n",
        ):
            with self.subTest(bad=bad):
                adds, _, _, rejects = self.every(GOOD + "\n" + bad)
                self.assertEqual([a["text"] for a in adds], ["Use retryFetch"])
                self.assertEqual(len(rejects), 1, rejects)
                self.assertNotEqual(rejects[0]["reason"], tags.NOT_AT_END)

    def test_a_good_add_followed_by_a_clear_shape_keeps_both(self):
        adds, _, ends, rejects = self.every(
            GOOD + '\n<nsit retire="r2"></nsit>\n<nsit-add scope="*">Use y | why: z</nsit>'
        )
        self.assertEqual(([a["text"] for a in adds], ends, rejects), (["Use retryFetch", "Use y"], ["r2"], []))

    def test_a_tag_in_earlier_prose_is_never_told_back(self):
        # only the closing block is told back; a new shape outside it is plain text
        for prose in (
            "I'll keep that as an <nsit> rule.\n\n",
            "```\n<nsit>\n```\n\n",
            "Use the <nsit-add> or <nsit remove> forms.\n\n",
            'Before, I wrote `<nsit add scope="x">a | why: b</nsit>` wrongly.\n\n',
        ):
            with self.subTest(prose=prose):
                adds, _, _, rejects = tags.parse_every(prose + GOOD)
                self.assertEqual([a["text"] for a in adds], ["Use retryFetch"])
                self.assertEqual([r for r in rejects if r.get("closing", True)], [])

    def test_an_example_followed_by_prose_plants_no_rule(self):
        # a good tag shown as an example, then an unclosed one in prose, must not keep the example
        for reply in (
            "Write it like this:\n\n"
            + GOOD
            + '\n<nsit task="…"> works too: the rule, then | why: and the reason.\n\nWant me to keep that one?',
            "```\n" + GOOD + "\n<nsit>Use x | why: y\n```\nDone.",
            GOOD + "\n<nsit>Use x | why: y\nand that is all there is to it.",
        ):
            with self.subTest(reply=reply):
                adds, _, _, rejects = tags.parse_every(reply)
                self.assertEqual(adds, [])
                self.assertEqual([r for r in rejects if r.get("closing", True)], [])

    def test_a_rule_that_mentions_the_tag_is_kept(self):
        adds, _, _, rejects = self.every('<nsit add scope="*">wrap in <nsit> tags | why: y</nsit>')
        self.assertEqual(([a["text"] for a in adds], rejects), (["wrap in <nsit> tags"], []))

    def test_a_tag_cut_off_at_the_very_end_is_told_back(self):
        for reply in ("ok. <nsit", "ok. <nsit\n"):
            with self.subTest(reply=reply):
                _, _, _, rejects = tags.parse_every(reply)
                self.assertEqual(len(rejects), 1)
                self.assertIn(ADD_FORM, rejects[0]["reason"])

    def test_words_that_only_look_like_the_tag_are_not_tags(self):
        for reply in ("<nsitx>Use x</nsit>", "<nsit2>", "the nsit plugin", "</nsit>", "<nsitscope='x'>"):
            with self.subTest(reply=reply):
                self.assertEqual(self.every(reply), ([], [], [], []))


class HaikuShapes(unittest.TestCase):
    """Two malformed shapes Haiku writes are kept: a why inside the opening tag, before it closes, and the rule text as
    a `rule="…"` attribute. Taken from tags Haiku wrote."""

    def one(self, reply):
        adds, rejects = tags.parse(reply)
        self.assertEqual(rejects, [])
        self.assertEqual(len(adds), 1)
        return adds[0]

    def test_rule_attribute_with_a_quoted_why_in_the_opening_tag_and_no_close(self):
        # as Haiku wrote it
        add = self.one(
            'Done.\n\n<nsit add task="billing, money, amounts" rule="billing amounts go through '
            'importer.wire.to_minor (integer cents) rather than raw floats" | why="float amounts got last '
            "night's ledger upload rejected\">"
        )
        self.assertEqual(
            add["text"], "billing amounts go through importer.wire.to_minor (integer cents) rather than raw floats"
        )
        self.assertEqual(add["why"], "float amounts got last night's ledger upload rejected")
        self.assertEqual(add["task"], ["billing", "money", "amounts"])
        self.assertEqual(add["scope"], ["*"])

    def test_the_unclosed_rule_attribute_shape_with_whitespace_after_it(self):
        # a reply ending in a newline or space must not refuse it as "not at the end of the reply"
        for tail in ("\n", " ", "\n\n", "\t\n"):
            with self.subTest(tail=tail):
                add = self.one('Done.\n<nsit add scope="src/**" rule="Use x" | why="y">' + tail)
                self.assertEqual((add["text"], add["why"]), ("Use x", "y"))

    def test_a_long_whitespace_run_in_the_opening_tag_is_fast(self):
        # `| why:` then a long run of spaces and no `>` once took 10 s at 100,000 spaces
        for reply in ('<nsit add scope="*" | why:' + " " * 100_000, '<nsit add scope="*" | why: a' + " " * 100_000):
            started = time.monotonic()
            tags.parse(reply)
            self.assertLess(time.monotonic() - started, 1.0)

    def test_rule_attribute_with_the_close(self):
        add = self.one('<nsit add scope="shop/**" rule="Use dispatch" | why="the helpers skip auth"></nsit>')
        self.assertEqual(
            (add["text"], add["why"], add["scope"]), ("Use dispatch", "the helpers skip auth", ["shop/**"])
        )

    def test_rule_attribute_with_a_why_in_the_body(self):
        add = self.one('<nsit add scope="shop/**" rule="Use dispatch">| why: the helpers skip auth</nsit>')
        self.assertEqual((add["text"], add["why"]), ("Use dispatch", "the helpers skip auth"))

    def test_why_in_the_opening_tag_and_the_rule_in_the_body(self):
        add = self.one('<nsit add scope="shop/**" | why: the helpers skip auth>Use dispatch</nsit>')
        self.assertEqual((add["text"], add["why"]), ("Use dispatch", "the helpers skip auth"))

    def test_quoted_why_in_the_opening_tag_and_the_rule_in_the_body(self):
        add = self.one("<nsit add scope=\"shop/**\" | why='the helpers skip auth'>Use dispatch</nsit>")
        self.assertEqual((add["text"], add["why"]), ("Use dispatch", "the helpers skip auth"))

    def test_the_other_attributes_still_count(self):
        add = self.one(
            '<nsit add scope="shop/orders.py" until="date:2027-01-01" guard="Edit(shop/x/**)" '
            'rule="Leave shop/x alone" | why: another team owns it></nsit>'
        )
        self.assertEqual((add["until"], add["guard"]), ("date:2027-01-01", "Edit(shop/x/**)"))

    def test_the_well_formed_tag_is_unchanged(self):
        add = self.one('<nsit add scope="*">Use x | why: y</nsit>')
        self.assertEqual((add["text"], add["why"]), ("Use x", "y"))


class HaikuShapesStillRefused(unittest.TestCase):
    """Anything else stays refused."""

    def assertRefused(self, reply):
        adds, rejects = tags.parse(reply)
        self.assertEqual(adds, [])
        self.assertEqual(len(rejects), 1, rejects)
        self.assertTrue(rejects[0]["reason"])
        return rejects[0]["reason"]

    def test_a_why_in_the_opening_tag_with_no_rule_text(self):
        # as Haiku wrote them: there is no rule text anywhere
        for reply in (
            '<nsit add task="export, csv" | why: every export must go through write_rows()>',
            '<nsit add task="export, csv" | why: every export must go through write_rows()</nsit>',
            '<nsit add task="logging, print" | why: print() is not allowed></nsit>',
            '<nsit add scope="shop/orders.py" | why: the flag is a marker>   ',
        ):
            with self.subTest(reply=reply):
                self.assertRefused(reply)

    def test_a_labelled_rule_inside_the_opening_tag(self):
        # "| the rule: …" is not one of the two shapes
        self.assertRefused('<nsit add scope="shop/orders.py" | the rule: use /legacy/orders | why: not live yet>')

    def test_two_rule_texts_or_two_whys(self):
        self.assertIn("two", self.assertRefused('<nsit add scope="*" rule="Use x">Use y | why: z</nsit>'))
        self.assertIn("two", self.assertRefused('<nsit add scope="*" | why: a>Use x | why: b</nsit>'))
        self.assertIn("two", self.assertRefused('<nsit add scope="*" rule="Use x" | why: a>| why: b</nsit>'))
        # a repeated attribute must not just keep the last one
        self.assertIn("two", self.assertRefused('<nsit add scope="*" rule="a" rule="b" | why="y">'))

    def test_an_unclosed_tag_without_a_rule_attribute(self):
        self.assertIn("no closing", self.assertRefused('<nsit add scope="*">Use x | why: y'))
        self.assertIn("no closing", self.assertRefused('<nsit add scope="*" | why: y>Use x'))

    def test_the_new_shapes_still_have_to_close_the_reply(self):
        reason = self.assertRefused('<nsit add scope="*" rule="Use x" | why="y"></nsit>\nMore words after it.')
        self.assertEqual(reason, "not at the end of the reply")
        reason = self.assertRefused('<nsit add scope="*" rule="Use x" | why="y">\nMore words after it.')
        self.assertTrue(reason)

    def test_an_empty_rule_attribute_or_why(self):
        self.assertRefused('<nsit add scope="*" rule="" | why="y"></nsit>')
        self.assertRefused('<nsit add scope="*" rule="Use x" | why=""></nsit>')
        self.assertRefused('<nsit add scope="*" rule="Use x"></nsit>')

    def test_a_why_as_a_plain_attribute(self):
        # not a shape Haiku wrote: `why="…"` without the bar stays refused
        self.assertRefused('<nsit add scope="*" rule="Use x" why="y"></nsit>')

    def test_rule_on_a_guard_or_end_tag_is_not_an_add(self):
        adds, guards, ends, _ = tags.parse_every('<nsit end="r3" rule="Use x"></nsit>')
        self.assertEqual((adds, guards, ends), ([], [], []))


EXPIRY_C_OPENING = '<nsit add scope="shop/orders.py" anchor="shop/config.py::FLAG = True" until="the flag goes" | why: '


class WhyInsideTheOpeningTag(unittest.TestCase):
    """A why inside the opening tag with no rule text is refused with that exact mistake, and the ask says where the
    rule text goes."""

    def reason(self, reply):
        adds, rejects = tags.parse(reply)
        self.assertEqual(adds, [])
        self.assertEqual(len(rejects), 1, rejects)
        return rejects[0]["reason"]

    def test_the_message_names_the_mistake_and_where_the_rule_goes(self):
        message = tags.WHY_IN_OPENING_TAG
        self.assertTrue(
            message.startswith("malformed tag: the why is inside the opening tag and there is no rule text")
        )
        self.assertIn('<nsit add scope="…">the rule | why: the reason</nsit>', message)
        self.assertIn("then write the rule", message)

    def test_haikus_tags_as_written(self):
        for reply in (
            # a first attempt and its retry
            EXPIRY_C_OPENING + "the new service can't take traffic yet>",
            EXPIRY_C_OPENING + "the new service can't take traffic yet</nsit>",
            # a task tag
            '<nsit add task="export, CSV, JSON, dump" | why: every export must go through exporting.write_rows()>',
            # another first attempt and its retry
            '<nsit add task="logging, print" | why: the collector only reads logging, so print() is not allowed>',
            '<nsit add task="logging, print" | why: the collector only reads logging, so print() is not allowed></nsit>',
            # the quoted form, and trailing whitespace
            '<nsit add scope="shop/**" | why="the helpers skip auth"></nsit>\n',
            '<nsit add scope="shop/**" | why: the helpers skip auth>  \n',
        ):
            with self.subTest(reply=reply):
                self.assertEqual(self.reason("Done.\n\n" + reply), tags.WHY_IN_OPENING_TAG)

    def test_a_replace_tag_is_shown_the_replace_form(self):
        # a replace tag is shown the replace form, not the add form
        message = tags.WHY_IN_OPENING_TAG_REPLACE
        self.assertTrue(
            message.startswith("malformed tag: the why is inside the opening tag and there is no rule text")
        )
        self.assertIn('<nsit replace="rN" scope="…">the rule | why: the reason</nsit>', message)
        self.assertNotIn("<nsit add", message)
        for reply in (
            '<nsit replace="r3" scope="shop/**" | why: the helpers skip auth>',
            '<nsit replace="r3" scope="shop/**" | why: the helpers skip auth></nsit>',
            '<nsit replace="r3" scope="shop/**" | why="the helpers skip auth"></nsit>',
            "<nsit REPLACE = 'r3' scope='shop/**' | why: the helpers skip auth>",
        ):
            with self.subTest(reply=reply):
                self.assertEqual(self.reason("Done.\n\n" + reply), tags.WHY_IN_OPENING_TAG_REPLACE)

    def test_other_mistakes_keep_their_own_reason(self):
        for reply, start in (
            ('<nsit add scope="*">Use x | why: y', "malformed tag: no closing </nsit>"),
            ('<nsit add scope="*" Use x | why: y</nsit>', "malformed tag: the opening tag has no >"),
            ('<nsit add scope="*"> | why: y</nsit>', "no rule text"),
            ('<nsit add scope="*" | the rule: x | why: y>', "malformed tag: no closing </nsit>"),
            ('<nsit add scope="*" rule="Use x"></nsit>', "no why"),
        ):
            with self.subTest(reply=reply):
                self.assertTrue(self.reason(reply).startswith(start), self.reason(reply))

    def test_the_reason_never_holds_the_tags_words(self):
        reason = self.reason('<nsit add scope="*" | why: Zq9pLm4secretish>')
        self.assertNotIn("Zq9pLm4secretish", reason)


class QuoteInsideAValue(unittest.TestCase):
    """A double-quoted value that holds a double quote ends early, and the tag is refused naming that, not "no
    closing </nsit>" (the Haiku smoke runs, 8 Dec: job 2 expiry b's first tag, whose anchor quoted an f-string)."""

    REASON = "malformed tag: a value in double quotes holds a double quote, which ends it early"

    def reason(self, reply):
        adds, rejects = tags.parse(reply)
        self.assertEqual(adds, [])
        self.assertEqual(len(rejects), 1, rejects)
        return rejects[0]["reason"]

    def test_haikus_tags_as_written(self):
        for reply in (
            (
                '<nsit add scope="shop/orders.py" until="the cut-over" anchor="shop/orders.py::return get_json('
                'f"/legacy/orders/{order_id}")">Order calls go to /legacy/orders/ | why: not live yet</nsit>'
            ),
            (
                '<nsit add scope="shop/orders.py" until="branch-merged:new-orders" anchor="shop/orders.py::'
                'ORDERS_PATH = "/legacy/orders"">Order calls use /legacy/orders | why: not live yet</nsit>'
            ),
            '<nsit replace="r1" scope="shop/**" anchor="a.py::X = "1"">Use /legacy | why: y</nsit>',
        ):
            with self.subTest(reply=reply):
                self.assertTrue(self.reason("Done.\n\n" + reply).startswith(self.REASON))

    def test_the_way_out_parses(self):
        for reply in (
            '<nsit add scope="shop/**" anchor=\'shop/x.py::get_json(f"/a")\'>Use /a | why: b</nsit>',
            '<nsit add scope="shop/**" anchor="shop/x.py::get_json(f\'/a\')">Use /a | why: b</nsit>',
        ):
            with self.subTest(reply=reply):
                adds, rejects = tags.parse("Done.\n\n" + reply)
                self.assertEqual((len(adds), rejects), (1, []))

    def test_quotes_in_the_rule_text_are_the_rules_own(self):
        adds, rejects = tags.parse('Done.\n\n<nsit add scope="shop/**">Write "full" paths, x="1"y | why: b</nsit>')
        self.assertEqual((len(adds), rejects), (1, []))
        # a tag refused for another reason keeps that reason, though its rule text holds a quoted value
        reason = self.reason('Done.\n\n<nsit add scope="*">Set x="1"y | why: b')
        self.assertTrue(reason.startswith("malformed tag: no closing </nsit>"), reason)

    def test_other_mistakes_keep_their_own_reason(self):
        # the unit's review, round 1: a double quote inside a single-quoted value, two values with no space between
        # them, rule text after an opening tag with no >, and an unknown verb are not this mistake
        for reply, start in (
            (
                '<nsit add scope="shop/**" anchor=\'shop/x.py::get_json(path="/a")\'>Use /a | why: b',
                "malformed tag: no closing </nsit>",
            ),
            ('<nsit add scope="shop/**" anchor=\'shop/x.py::get_json(path="/a")\'>', "malformed tag: no closing"),
            (
                '<nsit add scope="shop/**" anchor=\'f(x="1")\' bogus>Use /a | why: b</nsit>',
                'malformed tag: the opening tag holds something other than name="value" attributes',
            ),
            ('<nsit add scope="a"until="b">Use /a | why: b', "malformed tag: no closing </nsit>"),
            ('<nsit add scope="a" Set x="1"y | why: b</nsit>', "malformed tag: the opening tag has no >"),
            ('<nsit foo scope="a"b">x</nsit>', "malformed tag: the tag names no add, end, guard or replace"),
        ):
            with self.subTest(reply=reply):
                reason = self.reason("Done.\n\n" + reply)
                self.assertTrue(reason.startswith(start), reason)

    def test_a_guard_tags_check_is_told_too(self):
        reason = self.reason('Done.\n\n<nsit guard="r5" check="print("x")">Edit(a.py)</nsit>')
        self.assertTrue(reason.startswith(self.REASON), reason)
        self.assertIn("name='…'", reason)


class Reject(unittest.TestCase):
    def assertRejected(self, reply):
        adds, rejects = tags.parse(reply)
        self.assertEqual(adds, [])
        self.assertEqual(len(rejects), 1)
        self.assertTrue(rejects[0]["reason"])

    def test_missing_scope(self):
        self.assertRejected("<nsit add>Use x | why: y</nsit>")

    def test_missing_why(self):
        self.assertRejected('<nsit add scope="*">Use x</nsit>')

    def test_empty_rule_or_why(self):
        self.assertRejected('<nsit add scope="*"> | why: y</nsit>')
        self.assertRejected('<nsit add scope="*">Use x | why: </nsit>')

    def test_bad_scopes(self):
        for scope in [
            "/etc/**",
            "~/x/**",
            "../other/**",
            "src/../../x",
            "",
            " ",
            "src\\api",
            "{..,src}/**",
            "{/etc,src}/**",
            "{~,src}/**",
            "src/{a,/etc}/**",
        ]:
            with self.subTest(scope=scope):
                self.assertRejected('<nsit add scope="' + scope + '">Use x | why: y</nsit>')

    def test_malformed_opening_tag(self):
        self.assertRejected('<nsit add scope="*" until="unclosed>Use x | why: y</nsit>')

    def test_unbalanced_braces(self):
        self.assertRejected('<nsit add scope="src/*.{ts,tsx">Use x | why: y</nsit>')

    def test_scope_with_a_quote_or_newline(self):
        self.assertRejected("<nsit add scope='src/\"x/**'>Use x | why: y</nsit>")
        self.assertRejected('<nsit add scope="src/\nx/**">Use x | why: y</nsit>')


if __name__ == "__main__":
    unittest.main()
