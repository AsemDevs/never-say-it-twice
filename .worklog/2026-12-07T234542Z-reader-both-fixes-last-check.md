# Reader widening: both fixes built test-first; last check running

**Their words:**
> yes both. one last check of those two lines only, and whatever it finds after that goes in as a known limit, no more rounds. then the three haiku runs and the hand over. in the full set run job3 scope c and d 6 times each on sonnet instead of 3

**What I did:**
- **Built both fixes test-first in the scratch clone:** after read-only looks joined by `&&`, no `| tail -N` form reads any more, whether plain, with a `$?` echo or with `${PIPESTATUS[0]}`. This closes the final check's bug (a failed piped look leaves `${PIPESTATUS[0]}` at 0 though the command never ran) and its note 1 (an old log's `OK` in tail's window).
- **Tests:** I pinned six new inputs as nothing and moved two shape-table rows to nothing. Eight cases failed first, then passed.
- `./test` in the clone: all seven checks pass.
- **Haiku's job 4 b commands:** every run still reads at least one `make test` failure and one success of the other test command.
- **Started the last check** of only these lines, with a fresh general-purpose agent. Whatever it finds goes in as a known limit, per the person.
- **Slice 3 sent the same job 3 call from its person** (scope c and d run 6 times each in the full set). I confirmed it back.

**Files changed:** this entry. In the scratch clone: `lessons.py` and `test_plugin_lessons.py`.

**Where it stands:** waiting on the last check. Then the three Haiku runs and the hand-over.
