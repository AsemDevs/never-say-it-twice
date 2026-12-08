# Reader unit stopped: the fix check found more (hand-over)

**Their words:** none since the last entry.

**What I did:**
- **The fresh general agent I started** checked fix round 1 in my scratch clone. It reported that bugs 2 and 3 are fixed, and bug 1 is fixed only for the listed shapes. It found 1 bug and 3 bypasses still open, each reproduced against main's reader:
  - text glued after `$(…)` is kept as the command, so a value can be kept: `TOKEN=$(cat .tok)abc123 npm test` keeps `abc123 npm test`, and `PYTHONPATH=$(pwd)/src pytest -q` keeps `/src pytest -q`;
  - a nested `$(…)` hides a command: `X=$(ls $(make lint)) make test`;
  - `find -exec` without a backslash still counts as a look, so its command is hidden;
  - the widening still reaches the "keep chained" limit through a dropped quoted look, a mix of silenced and plain earlier parts, `env NAME=` without `$`, and a trailing comment. In each, a failed run reads as worked.
- **It also left three notes:**
  - calls with a `#` inside glued quotes are now lost;
  - `which &&` drops codes from echo pairs that come before it;
  - a pre-existing quoted-value leak in main's reader: `DBURL="a b" make test` keeps `b" make test`.
- **Following the person's words** ("the reader gets this one fix round. if the review finds anything again, stop and tell me what is left"), I stopped. I sent no patch to slice 3 and made no further change.
- **Hand-over:**
  - the scratch clone has main + the job 4 evals patch (now landed as a6ab55b) + the reader change with fix round 1, and its `./test` passes;
  - the reviewer.md line the person approved is not yet in the repo;
  - the review agent's case lists are in my scratch folder.

**Files changed:** this entry.

**Where it stands:** stopped, waiting for the person. The reader is not landed; next is the Python check unit after the person clears this session.
