"""Parsing `<nsit add>` tags from Claude's final reply (DECISIONS §4). Only `add` exists in slice 1."""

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

    def test_other_verbs_are_ignored(self):
        # `end` (job 2) and `replace` (job 5, test_plugin_clean.Tags) are verbs
        reply = '<nsit merge="r7">merged</nsit>\n<nsit remove="r4">x</nsit>'
        self.assertEqual(tags.parse(reply), ([], []))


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
