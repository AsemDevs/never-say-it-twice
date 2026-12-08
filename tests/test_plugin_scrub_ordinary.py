"""The scrubber's bar for every change to it (the person, 8 Dec: "your 466 line check changes no ordinary line"):
`scrub_ordinary_lines.json` holds 466 ordinary lines a developer might write after a secret-sounding word (model
names, versions, cache keys, ids, standards, code, logs), written by the reviewer of the parked clear-values unit,
each with what the scrubber made of it on main at 3cfe8ce. A change may cut none of them further: each comes out as
main had it, or whole. 67 were already changed on main then (mostly the `name: value` pass); a fix may give one back
whole, which `test_lines_given_back_whole` lists, so it shows."""

import json
import os
import unittest

import plugin_support  # noqa: F401  (puts solution/hooks on sys.path)
from nsit import scrub

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scrub_ordinary_lines.json"), encoding="utf-8") as f:
    PAIRS = json.load(f)


class OrdinaryLines(unittest.TestCase):
    def test_the_set_is_whole(self):
        self.assertEqual(len(PAIRS), 466)

    def test_no_ordinary_line_is_cut_more_than_on_main(self):
        changed = [(line, scrub.scrub(line), was) for line, was in PAIRS if scrub.scrub(line) not in (was, line)]
        self.assertEqual(changed, [])

    def test_lines_given_back_whole(self):
        # lines main cut that a later fix gives back whole: none yet
        back = [line for line, was in PAIRS if was != line and scrub.scrub(line) == line]
        self.assertEqual(back, [])
