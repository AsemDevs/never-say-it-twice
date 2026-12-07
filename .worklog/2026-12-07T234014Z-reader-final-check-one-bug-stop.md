# Reader widening: the final check found one bug; stopped and reported

**Their words:** none since the last entry.

**What I did:**
- **The final-check agent reported one bug:** in the `${PIPESTATUS[0]}` form, a piped look before `&&` (`ls | grep -q Makefile && make test 2>&1 | tail -20; echo "exit=${PIPESTATUS[0]}"`) can stop the chain, so the command never runs. The echoed 0 is then the look's first stage, yet it was read as `make test` working. The `$?`, plain and tail forms read nothing for the same inputs. All 649 plugin tests pass. The four checks it was given came out clean.
- **Its two notes:**
  - a `cat` of an old log before `&& make test | tail` can put the log's `OK` into the window. This is older for `;`, and the unit extends it to `&&`.
  - `-V` is verbose for some tools (`ctest -V`), so such a call is taken for a look and never kept.
- **This is the third round on the unit's reader,** so by the repo's two-rounds rule I stopped and reported, with a proposed fix, instead of fixing on my own.
- No Haiku runs and no hand-over yet.

**Files changed:** this entry.

**Where it stands:** blocked on the person's call.
