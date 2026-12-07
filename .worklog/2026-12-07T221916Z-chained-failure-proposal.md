# How the plugin could see a failed command chained with one that succeeds: proposal

**Their words:**
> no D then. propose how the plugin could see a failed command when it is chained with something that succeeds after it, like make test then echo. propose only, build nothing

**What I did:**
- **Read the plugin's command reader** (`lessons.read_call` and the PostToolUse path in `main.py`). It already reads `X; echo "…$?…"`: the echoed line gives X's own exit code.
- **Wrote a read-only probe in scratch** that feeds every make or test-runner call from the four Haiku job 4 b runs, with its real output, to `read_call`.
- **What the probe shows:**
  - The plain shape `make test 2>&1; echo "EXIT: $?"` is read correctly, as failed with code 2, in two runs.
  - What goes unread is everything around it. So in no run did both the failure and the command that worked get read in the same turn, which is when the ask is sent.
  - The unread shapes:
    - read-only looks joined with `&&` instead of `;` (`cat a && echo ---- && make test; echo "EXIT=$?"`);
    - a version check before the real command (`which python3 && python3 --version; python3 tools/run_tests.py; echo "EXIT: $?"`);
    - looks before an `X; echo $?` pair (`cat f; echo ---; make test 2>&1; echo "exit=$?"`);
    - `${PIPESTATUS[0]}` after a pipe to tail.
- **Wrote a proposal** for widening the reader to those shapes, keeping its rule of trusting nothing ambiguous. Built nothing.

**Files changed:** this entry. In scratch, the probe script.

**Where it stands:** waiting for the person's call on the proposal.
