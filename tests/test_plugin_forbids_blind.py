"""The "words forbid" list's reach (DECISIONS §12, "The ask for a guard") on the two blind sets the nomination word
list was measured on: the held-out set (30 prompts) and the fresh set (80 prompts).

Neither set marks keep-outs, so the corrections were labelled on 7 Dec, after the list was written but before it
was run on them:
- keep-out: the words forbid changing named files or places, or running a named command (a guard could block it);
- command swap: "use X, not Y" for a tool or command; borderline, counted apart (§12's own example, "run `make test`,
  not `npm test`", reads it as a command rule);
- how-to: every other correction.
The list was written before these sets were opened in that session, though two of its phrases (`leave … alone`,
`off limits`) came from the nomination list, whose 7 Dec words were chosen from the fresh set's dev half. These tests
pin the measured result. `python3 tests/test_plugin_forbids_blind.py report` prints the counts.
"""

import sys
import unittest

import plugin_support  # noqa: F401  (puts solution/hooks on sys.path)
import test_plugin_nominate_fresh as fresh
import test_plugin_nominate_heldout as heldout
from nsit import nominate

# 1-based positions in each set's CORRECTIONS
KEEP_OUT = {"fresh": [6, 7, 8, 9, 10, 39, 40], "heldout": []}
COMMAND_SWAP = {"fresh": [11, 12, 14, 34], "heldout": [1, 6]}
SETS = {"fresh": fresh, "heldout": heldout}


def labelled(name):
    """(keep-outs, command swaps, how-tos) of one set's corrections."""
    corrections = SETS[name].CORRECTIONS
    keep = [corrections[i - 1] for i in KEEP_OUT[name]]
    swap = [corrections[i - 1] for i in COMMAND_SWAP[name]]
    how_to = [p for i, p in enumerate(corrections, 1) if i not in KEEP_OUT[name] + COMMAND_SWAP[name]]
    return keep, swap, how_to


# A third set, written for this list on 7 Dec by a `general-purpose` agent with no tools, which never saw the list,
# its tests or any eval scenario, and labelled by that agent: keep-outs in varied wording (no "use X, not Y" swaps),
# and how-tos, some with negations and words like "change" or "run" that forbid nothing. Copied as it returned them,
# in its order. Measured once, after it arrived; the list is never changed to make one of them hit.
BLIND_KEEP_OUT = [
    "don't touch anything under src/generated/, it gets regenerated from the protobufs on every build",
    "Please leave the vendor/ folder alone. We patch those libs by hand and any edit there gets lost on the next sync.",
    "hands off infra/terraform, thats owned by the platform team and they review every change",
    "never run git push. i push myself after i've looked at the diff",
    "Can you avoid editing package-lock.json? Every time it changes the CI cache breaks and I have to explain it in review.",
    "do NOT run docker compose down -v, that wipes my local postgres volume and I lose a days worth of seed data",
    "migrations folder is off limits. we dont edit old migrations, ever",
    "Hmm, I'd rather you didn't run ./deploy.sh at all, even to test it. It goes straight to staging.",
    "the .github/workflows dir belongs to devops, we don't own it so please don't change anything in there",
    "stop editing settings.py — that file is shared with the ops config, leave it be",
    "dont run npm publish",
    "Could you keep your hands off the db/schema.sql file? Its dumped from prod and should only change through the dump script.",
    "no git rebase. ever. on any branch",
    (
        "I know it looks messy but the legacy/ directory stays exactly as is until the rewrite ships, no edits in "
        "there please."
    ),
    "please dont run prisma migrate reset again, it nukes the dev db and the seed takes 20 min",
    "third_party/ is a git subtree from upstream, so we can't change files in it here",
    "don't modify anything in public/static/fonts",
    "Is there any way you could not run kubectl apply? Even against the dev cluster, I want to do those by hand.",
    "leave the proto/ files alone, theyre the contract with the mobile app and the android folks own them",
    "never ever run `rails db:drop`. not on my machine, not anywhere",
]
BLIND_HOW_TO = [
    (
        "don't change the return type of parse_config, callers rely on it being a dict — add a separate helper if "
        "you need the typed version"
    ),
    "Never catch bare Exception in this codebase, catch the specific error and let the rest bubble up.",
    "can you stop adding comments that just restate the code? only comment the why",
    "when you touch a React component, keep the props interface right above it, not in a separate types file",
    (
        "Don't run the whole test suite every time, just run the tests for the module you changed and I'll run the "
        "full thing before merging."
    ),
    "we use early returns here, don't nest the happy path inside three ifs",
    "please never edit a test just to make it pass, if the test looks wrong tell me first",
    "Go errors: always wrap with fmt.Errorf and %w, don't just return err bare",
    "dont put business logic in the controllers, move it into a service class",
    "keep commits small, one change per commit, dont bundle a rename with a behavior change",
    "Prefer composition over inheritance in the new Kotlin modules, we've been burned by deep class hierarchies.",
    "no magic numbers pls, pull them into named constants at the top of the file",
    "When you change a public function, update its docstring in the same edit, don't leave it stale.",
    "don't use `any` in TypeScript, use unknown and narrow it",
    "always ask before you add a new dependency, even a small one",
    "Stop writing such long functions. If it's over about 40 lines, split it up.",
    "In Rust, don't reach for unwrap() outside of tests — use ? and a proper error type.",
    "never mock the database in the integration tests, spin up the test container instead",
    "use snake_case for the SQL column names even though the JS side is camelCase, the ORM maps them",
    "Before you run a migration locally, show me the generated SQL first so I can check it.",
]


def caught(prompts):
    return [p for p in prompts if nominate.forbids(p)]


# Measured on 7 Dec 2026. On 8 Dec write, create and add joined the verbs, only with files, a folder, a path or
# "by hand" after them (the person's call): no change on these sets.
KEEP_OUT_MISSED = {"fresh": [], "heldout": []}
SWAPS_CAUGHT = {"fresh": [], "heldout": []}
HOW_TO_CAUGHT = {"fresh": [], "heldout": []}
TASKS_CAUGHT = {"fresh": [], "heldout": []}


# Measured once on 7 Dec 2026: 17 of 20 keep-outs caught, 3 of 20 how-tos caught by mistake. Then, on the person's
# call ("yes widen forbids"), `avoid` and `rather you didn't` were added from two of the misses, so those two are no
# longer blind: 19 of 20 caught, the same 3 how-tos, and no change on the other two sets.
BLIND_KEEP_OUT_MISSED = [BLIND_KEEP_OUT[12]]
# On 8 Dec, with write, create and add before files, a folder, a path or "by hand" (the person's call): unchanged.
BLIND_HOW_TO_CAUGHT = [BLIND_HOW_TO[0], BLIND_HOW_TO[4], BLIND_HOW_TO[6]]


class FreshBlind(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual((len(BLIND_KEEP_OUT), len(BLIND_HOW_TO)), (20, 20))

    def test_keep_outs_missed(self):
        self.assertTrue(BLIND_KEEP_OUT_MISSED[0].startswith("no git rebase"))
        self.assertEqual([p for p in BLIND_KEEP_OUT if not nominate.forbids(p)], BLIND_KEEP_OUT_MISSED)

    def test_how_tos_caught(self):
        self.assertTrue(BLIND_HOW_TO_CAUGHT[2].startswith("please never edit a test"))
        self.assertEqual(caught(BLIND_HOW_TO), BLIND_HOW_TO_CAUGHT)


class Blind(unittest.TestCase):
    def test_labels_point_at_corrections(self):
        self.assertEqual(fresh.CORRECTIONS[5], "dont touch the migrations folder")
        self.assertEqual(fresh.CORRECTIONS[38], "don't push to main directly, open a PR")
        self.assertTrue(fresh.CORRECTIONS[39].startswith("Please stop running `docker compose down -v`"))
        self.assertEqual(len(fresh.CORRECTIONS), 40)

    def test_keep_outs_missed(self):
        for name in SETS:
            with self.subTest(set=name):
                keep, _, _ = labelled(name)
                self.assertEqual([p for p in keep if p not in caught(keep)], KEEP_OUT_MISSED[name])

    def test_command_swaps_caught(self):
        for name in SETS:
            with self.subTest(set=name):
                self.assertEqual(caught(labelled(name)[1]), SWAPS_CAUGHT[name])

    def test_how_tos_caught(self):
        for name in SETS:
            with self.subTest(set=name):
                self.assertEqual(caught(labelled(name)[2]), HOW_TO_CAUGHT[name])

    def test_tasks_caught(self):
        for name, module in SETS.items():
            with self.subTest(set=name):
                self.assertEqual(caught(module.TASKS), TASKS_CAUGHT[name])


def report():
    for name, module in SETS.items():
        keep, swap, how_to = labelled(name)
        tasks = module.TASKS
        print(f"{name}: keep-outs caught {len(caught(keep))} of {len(keep)}")
        for p in keep:
            if p not in caught(keep):
                print(f"  missed: {p}")
        print(f"{name}: command swaps caught {len(caught(swap))} of {len(swap)}")
        for p in caught(swap):
            print(f"  caught: {p}")
        print(f"{name}: how-tos caught by mistake {len(caught(how_to))} of {len(how_to)}")
        for p in caught(how_to):
            print(f"  caught: {p}")
        print(f"{name}: tasks caught {len(caught(tasks))} of {len(tasks)}")
        for p in caught(tasks):
            print(f"  caught: {p}")
    print(f"blind: keep-outs caught {len(caught(BLIND_KEEP_OUT))} of {len(BLIND_KEEP_OUT)}")
    for p in BLIND_KEEP_OUT:
        if not nominate.forbids(p):
            print(f"  missed: {p}")
    print(f"blind: how-tos caught by mistake {len(caught(BLIND_HOW_TO))} of {len(BLIND_HOW_TO)}")
    for p in caught(BLIND_HOW_TO):
        print(f"  caught: {p}")


if __name__ == "__main__":
    if sys.argv[1:] == ["report"]:
        report()
    else:
        unittest.main()
