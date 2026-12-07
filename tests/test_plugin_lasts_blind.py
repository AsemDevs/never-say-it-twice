"""The duration word list's reach (`nominate._LASTS`, DECISIONS §9: the ask for `until` and `anchor`) on the blind
sets the other word lists were measured on: the held-out set (30 prompts), the fresh set (80) and the forbids set
(40). None of them was written with a rule that ends, so every hit there is a false one: the reminder then also
asks for an end the prompt never gave. The ask is short and says "if", so a false hit costs a longer reminder, not
a wrong rule. The list was written before it was run on these sets (the person's call, 7 Dec: "yes measure lasts
words, on the existing blind set"). These tests pin the measured result.
`python3 tests/test_plugin_lasts_blind.py report` prints every hit.
"""

import sys
import unittest

import plugin_support  # noqa: F401  (puts solution/hooks on sys.path)
import test_plugin_forbids_blind as forbids
import test_plugin_nominate_fresh as fresh
import test_plugin_nominate_heldout as heldout
from nsit import nominate

SETS = {
    "heldout corrections": heldout.CORRECTIONS,
    "heldout tasks": heldout.TASKS,
    "fresh corrections": fresh.CORRECTIONS,
    "fresh tasks": fresh.TASKS,
    "forbids keep-outs": forbids.BLIND_KEEP_OUT,
    "forbids how-tos": forbids.BLIND_HOW_TO,
}


def asked(prompts):
    """The prompts whose reminder carries the ask for `until` and `anchor`."""
    return [p for p in prompts if nominate.LASTS_ASK in nominate.reminder(p)]


# Measured once on 7 Dec 2026: 3 of 150. One is a rule that does end ("… stays exactly as is until the rewrite
# ships"), so it was right to ask; the other two are tasks, one with "for now" about the task's scope and one with
# "temporary" as a plain adjective. The sets hold no other rule that ends, so this measures false hits only, never
# how many real ends the list catches.
HITS = {
    "fresh tasks": [
        "just the API layer for now: add pagination to the /users and /teams endpoints",
        "add a pytest fixture that gives each test a temporary sqlite database",
    ],
    "forbids keep-outs": [forbids.BLIND_KEEP_OUT[13]],
}


class Blind(unittest.TestCase):
    def test_the_labelled_hit_is_the_rule_that_ends(self):
        self.assertTrue(forbids.BLIND_KEEP_OUT[13].startswith("I know it looks messy but the legacy/ directory"))

    def test_hits(self):
        for name, prompts in SETS.items():
            with self.subTest(set=name):
                self.assertEqual(asked(prompts), HITS.get(name, []))


def report():
    total = hit = 0
    for name, prompts in SETS.items():
        found = asked(prompts)
        total, hit = total + len(prompts), hit + len(found)
        print(f"{name}: {len(found)} of {len(prompts)}")
        for p in found:
            print(f"  hit: {p}")
    print(f"all: {hit} of {total}")


if __name__ == "__main__":
    if sys.argv[1:] == ["report"]:
        report()
    else:
        unittest.main()
