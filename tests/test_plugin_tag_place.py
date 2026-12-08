"""A tag that isn't at the end of the reply gets one ask instead of being dropped (the person's call, 8 Dec).

Only the tags that close Claude's last message are read. Job 2 b's final set (7 Dec): in a turn with no correction
words, Claude wrote its end tag in a message before its tool calls, so the rule never ended and nothing said so."""

import json
import os

import plugin_support  # noqa: F401  (import path)
from test_plugin_hooks import Base

PLAIN = "The redesign shipped last week. Add a dark mode toggle to the settings page."  # no correction words
FLAGGED = "No, use retryFetch here, because plain fetch skips the auth refresh."
END = '<nsit end="r1"></nsit>'
ADD = '<nsit add scope="src/api/**">Use retryFetch for every API call | why: plain fetch skips the auth refresh</nsit>'


class TagPlace(Base):
    def transcript(self, *lines):
        with open(os.path.join(self.tmp, "t.jsonl"), "w", encoding="utf-8") as f:
            f.writelines(json.dumps(line, ensure_ascii=False) + "\n" for line in lines)

    @staticmethod
    def user(text):
        return {"type": "user", "message": {"role": "user", "content": text}}

    @staticmethod
    def said(*blocks):
        return {"type": "assistant", "message": {"role": "assistant", "content": list(blocks)}}

    @staticmethod
    def text(t):
        return {"type": "text", "text": t}

    @staticmethod
    def tool_turn():
        use = {"type": "tool_use", "id": "t1", "name": "Read", "input": {"file_path": "src/app.py"}}
        came_back = [{"type": "tool_result", "tool_use_id": "t1"}]
        result = {"type": "user", "message": {"role": "user", "content": came_back}}
        return use, result

    def asked_once(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        block = json.loads(out)
        self.assertEqual(block["decision"], "block")
        self.assertIn("not at the end of the reply", block["reason"])
        self.assertIn("after your last tool call", block["reason"])
        return block["reason"]

    def test_a_tag_written_before_the_tool_calls_gets_one_ask(self):
        self.prompt(PLAIN)
        use, result = self.tool_turn()
        self.transcript(
            self.user(PLAIN),
            self.said(self.text("That rule no longer applies.\n\n" + END), use),
            result,
            self.said(self.text("Done: added the toggle.")),
        )
        self.asked_once(self.stop("Done: added the toggle."))
        self.assertIn("a tag before the end of the reply; asked once", self.log())
        # the stop after the block is never blocked again
        self.assertQuiet(self.stop("Done: added the toggle.", stop_hook_active=True))

    def test_an_add_tag_before_the_tool_calls_gets_one_ask_too(self):
        self.prompt(PLAIN)
        use, result = self.tool_turn()
        self.transcript(self.user(PLAIN), self.said(self.text(ADD), use), result, self.said(self.text("Done.")))
        self.asked_once(self.stop("Done."))

    def test_a_tag_followed_by_text_gets_one_ask_in_a_turn_with_no_correction_words(self):
        self.prompt(PLAIN)
        self.transcript(self.user(PLAIN))
        self.asked_once(self.stop("Done.\n" + END + "\nThe toggle is in."))
        self.assertEqual(self.rules(), {})

    def test_a_tag_from_an_earlier_turn_asks_nothing(self):
        self.prompt(PLAIN)
        self.transcript(self.user("Earlier task."), self.said(self.text("Done.\n\n" + END)), self.user(PLAIN))
        self.assertQuiet(self.stop("Done: added the toggle."))
        self.assertNotIn("asked once", self.log())

    def test_a_refused_tag_is_told_back_once_even_in_a_turn_with_no_correction_words(self):
        # job 2 a, rerun (8 Dec): a rule over 200 characters was refused and only logged, so nothing was kept
        long_rule = '<nsit add scope="src/**">' + "Use retryFetch " * 20 + "| why: auth</nsit>"
        self.prompt(PLAIN)
        code, out, _ = self.stop("Done.\n\n" + long_rule)
        self.assertEqual(code, 0)
        reason = json.loads(out)["reason"]
        self.assertIn("never-say-it-twice: your tag was refused: too long", reason)
        self.assertIn("end this reply with it again", reason)
        self.assertEqual(self.rules(), {})
        self.assertQuiet(self.stop("Done.\n\n" + long_rule, stop_hook_active=True))

    def test_a_tag_at_the_end_refused_when_parsed_is_told_its_reason_not_that_it_was_misplaced(self):
        # landing review: a closing tag with no "| why:" was answered with "not at the end of the reply"
        no_why = '<nsit add scope="src/**">Use retryFetch for every API call</nsit>'
        self.prompt(PLAIN)
        self.transcript(self.user(PLAIN), self.said(self.text("Done.\n\n" + no_why)))
        code, out, _ = self.stop("Done.\n\n" + no_why)
        self.assertEqual(code, 0)
        reason = json.loads(out)["reason"]
        self.assertNotIn("not at the end of the reply", reason)
        self.assertIn("no why", reason)
        self.assertIn("end this reply with it again", reason)
        self.assertEqual(self.rules(), {})

    def test_a_line_separator_in_the_prompt_doesnt_hide_the_turn_boundary(self):
        # landing review: str.splitlines() cut the prompt's JSON line at U+2028, so the walk back found the
        # previous turn's tag
        pasted = "Copied from the PDF: " + PLAIN
        self.prompt(pasted)
        self.transcript(self.user("Earlier task."), self.said(self.text("Done.\n\n" + END)), self.user(pasted))
        with open(os.path.join(self.tmp, "t.jsonl"), encoding="utf-8") as f:
            self.assertIn(" ", f.read())  # written raw, as JSON.stringify does
        self.assertQuiet(self.stop("Done: added the toggle."))

    def earlier(self, prompt, tag):
        self.prompt(prompt)
        use, result = self.tool_turn()
        self.transcript(self.user(prompt), self.said(self.text(tag), use), result, self.said(self.text("Done.")))
        code, out, _ = self.stop("Done.")
        self.assertEqual(code, 0)
        return json.loads(out)["reason"] if out.strip() else None

    def test_a_broken_tag_before_the_tool_calls_in_a_flagged_turn_gets_the_ask(self):
        """Landing review, 8 Dec: with the ask only for a tried tag, a broken earlier tag the strict check couldn't see was
        dropped silently in a flagged turn."""
        broken = "<nsit add scope=src/api/**>Use retryFetch for API calls | why: auth refresh</nsit>"
        reason = self.earlier(FLAGGED, broken)
        self.assertIn("your reply kept no rule", reason or "")
        self.assertIn("no tag in a nominated turn; asked once", self.log())

    def test_a_well_formed_tag_before_the_tool_calls_in_a_flagged_turn_gets_the_plain_ask(self):
        self.assertIn("your reply kept no rule", self.earlier(FLAGGED, ADD) or "")

    def test_a_broken_tag_before_the_tool_calls_in_an_unflagged_turn_is_named_as_misplaced(self):
        for tag in (
            "<nsit add scope=src/api/**>Use retryFetch | why: auth</nsit>",
            '<nsit end="r5"/>',
            '<nsit guard="r1">Edit(src/**)',
            '<nsit add scope="src/**">Use retryFetch | why: auth\nThen I read the file.',
            "<nsit>",
        ):
            with self.subTest(tag=tag):
                self.assertIn("not at the end of the reply", self.earlier(PLAIN, tag) or "")

    def test_no_tag_anywhere_asks_nothing_and_a_missing_transcript_is_no_reason_to_block(self):
        self.prompt(PLAIN)
        self.transcript(self.user(PLAIN), self.said(self.text("Looking at the page.")))
        self.assertQuiet(self.stop("Done: added the toggle."))
        os.remove(os.path.join(self.tmp, "t.jsonl"))
        self.assertQuiet(self.stop("Done: added the toggle."))
        self.assertQuiet(self.stop("Done: added the toggle.", transcript_path=None))
