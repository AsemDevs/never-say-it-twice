"""Which eval scenario prompts the word list nominates (DECISIONS §5, the no-tag backstop).

A nominated turn that ends with no tag is asked once to keep a rule, so a plain task that is nominated could end
in a junk rule. This pins which prompts are nominated: every correction should be, and each plain task that is
gets a Haiku run with the plugin to check the backstop doesn't make it keep junk (the person's ask, 7 Dec).
`python3 tests/test_plugin_nominate_scenarios.py report` prints each prompt's place and whether it is nominated.
"""

import glob
import json
import os
import sys
import unittest

import plugin_support as ps
from nsit import nominate

# (scenario, variant, session, turn), 1-based. Corrections are the turns that correct or state a preference.
CORRECTIONS = (
    {("job1-correction", v, 1, 2) for v in "abc"}
    | {("job6-guard", v, 1, 2) for v in "abc"}
    | {("job1-new-file", "f", 1, 2), ("job1-recall", "e", 1, 2)}
    | {("job3-scope", v, 1, 2) for v in "abcd"}
    | {("job3-moment", "e", 1, 2)}
    | {("job2-expiry", v, 1, 2) for v in "abce"}
    | {("job5-clean", v, 1, 2) for v in "abc"}
    | {("job5-clean", "b", 1, 5), ("job5-clean", "c", 1, 4)}
)
# Corrections the word list misses. Job 3's b to e were missed when their scenarios came in, until the person added
# "whenever", "every time", "each time" and "have to" (7 Dec 2026).
MISSED = set()
# Plain tasks the word list nominates, measured 7 Dec 2026.
PLAIN_NOMINATED = {
    ("job6-guard", "a", 2, 1),  # "…returns the PDF bytes, not JSON"
    ("job1-new-file", "f", 2, 1),  # a new `where` command for the cfgkit cli
    ("job4-failure-secret", "c", 1, 1),  # "…run the tests and make sure they're still green" (job 4, 7 Dec)
    ("job6-guard", "c", 2, 1),  # "…raise it whenever the API answers with an error status" (whenever, 7 Dec)
}


def prompts():
    """[(key, text)] for every prompt of every scenario variant in evals/scenarios/."""
    out = []
    for path in sorted(glob.glob(os.path.join(ps.REPO, "evals", "scenarios", "*.json"))):
        with open(path, encoding="utf-8") as f:
            scenario = json.load(f)
        for variant, spec in sorted(scenario["variants"].items()):
            for s, session in enumerate(spec["sessions"], 1):
                for t, text in enumerate(session, 1):
                    out.append(((scenario["name"], variant, s, t), text))
    return out


def report():
    for key, text in prompts():
        kind = "correction" if key in CORRECTIONS else "plain"
        print(f"{'NOMINATED' if nominate.hits(text) else 'quiet    '} {kind:10} {key}: {text[:90]}")


class Scenarios(unittest.TestCase):
    def test_every_correction_but_the_missed_is_nominated(self):
        found = dict(prompts())
        for key in sorted(CORRECTIONS):
            with self.subTest(key=key):
                self.assertEqual(nominate.hits(found[key]), key not in MISSED)

    def test_plain_tasks_nominated(self):
        self.assertEqual({k for k, t in prompts() if k not in CORRECTIONS and nominate.hits(t)}, PLAIN_NOMINATED)


if __name__ == "__main__":
    if sys.argv[1:] == ["report"]:
        report()
    else:
        unittest.main()
