**Their words:**

new unit before the freeze: a correction in words the word list misses keeps nothing, and claude adds no tag. examples: one correction: tests go in tests/unit. dates are stored in UTC. heads up, this repo is on pnpm. bar: these are kept, and a plain request like fix the typo keeps nothing

**What I did:**

- I cloned main `0e41a34` and read nominate.py and the word list's history in DECISIONS.md. It was widened before by choosing words from a blind set's dev half and measuring its test half once.
- I asked a general-purpose agent with no tools for a new set: 40 conventions stated plainly, with the listed words banned, and 40 plain tasks, half worded close to them. My brief gave it example shapes close to the person's three, so the set is not blind to those shapes. It is still writing.
- Tests first: the person's three examples hit, and "fix the typo" doesn't. On main the three fail.

**Files changed:** this entry. In the scratch clone: tests/test_plugin_nominate.py.

**Where it stands:** not finished. Waiting for the blind set; then the words, the measure, a review stand-in, and the hand-off before the freeze.
