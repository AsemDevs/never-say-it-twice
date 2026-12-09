"""Job 4, learning from a failed command (DECISIONS.md, failures, lessons and blocks; override): a failure paired
with a different command that worked in the same turn, the reminder, the source the hook writes, the deny that names
the working command, and the rule retiring when the person allows the failing command once and it works. Also the
shared retire path (DECISIONS.md, When a rule ends): a retired rule leaves the rule files for retired.md and stops
blocking. Nothing here depends on the PATH of whoever runs it."""

import json
import os
import shutil
import tempfile
import unittest

import plugin_support as ps
from nsit import lessons, nominate, store
from test_plugin_hooks import Base

FAILED = "make test"
WORKED = "python3 -m unittest"
ERROR = "Exit code 2\nerror: no tests found under test/\nmake: *** [test] Error 1"
DNS = (
    "Exit code 1\nfetching fixtures from https://fixtures.example.internal/latest.json\n"
    "urllib.error.URLError: <urlopen error [Errno 8] nodename nor servname provided, or not known>"
)
LESSON_TAG = (
    f'<nsit add scope="*" guard="Bash({FAILED}*)">Run the tests with `{WORKED}`, not `{FAILED}` '
    "| why: make test looks for tests under test/, and they live in tests/</nsit>"
)


class Pieces(unittest.TestCase):
    def test_network_like_errors_are_skipped(self):
        for error in (
            DNS,
            "Exit code 6\ncurl: (6) Could not resolve host: example.com",
            "Exit code 1\nsocket.gaierror: [Errno -3] Temporary failure in name resolution",
            "Exit code 1\nConnectionResetError: [Errno 54] Connection reset by peer",
            "Exit code 1\nconnect ECONNREFUSED 127.0.0.1:5432",
            "Exit code 1\nrequests.exceptions.ReadTimeout: read timed out",
            "Exit code 22\ncurl: (22) The requested URL returned error: 503",
            "Exit code 1\nHTTP Error 502: Bad Gateway",
            "Exit code 128\nfatal: unable to access 'https://example.com/x.git/': Failed to connect",
            "Exit code 1\nnpm ERR! network request failed, reason: getaddrinfo ENOTFOUND registry.example.com",
            "Command timed out after 2m 0s",
        ):
            with self.subTest(error=error):
                self.assertTrue(lessons.network_like(error))

    def test_ordinary_failures_are_learned_from(self):
        for error in (
            ERROR,
            "Exit code 127\nsh: pytest: command not found",
            "Exit code 1\nModuleNotFoundError: No module named 'inventory.parsers'",
            "Exit code 2\nmake: *** No rule to make target 'check'.  Stop.",
            "Exit code 1\nFAILED (failures=2)",
            # words that only look like the network's: pytest-timeout's header, test names, a TLS module's tests
            "Exit code 1\ntimeout: 300.0s\ntimeout method: signal\nFAILED tests/test_x.py::test_a",
            "Exit code 1\nFAILED tests/test_client.py::test_request_timeout - AssertionError",
            "Exit code 1\ntests/test_ssl.py F\ntests/test_tls.py F\nE   assert 1 == 2",
        ):
            with self.subTest(error=error):
                self.assertFalse(lessons.network_like(error))

    def test_the_shapes_a_call_is_read_in(self):
        """A whitelist of shapes: only these shapes teach anything."""
        err = "error: no tests found under test/\nmake: *** [test] Error 1"
        both = 'make test; echo "exit=$?"; python3 -m unittest discover -s tests -t . -v; echo "exit=$?"'
        more = 'make test; echo "exit=$?"; python3 -m unittest discover -s tests 2>&1 | tail -30'
        unit = "python3 -m unittest discover -s tests"
        cases = [  # (command, output, the call exited 0, what was read)
            ("make test", "", False, [("make test", 1)]),
            ("make test", "OK", True, [("make test", 0)]),
            ("  make   test ", "", False, [("make test", 1)]),
            ("CI=1 make test", "", False, [("make test", 1)]),
            ("make test 2>&1", "", False, [("make test", 1)]),
            ("git commit -m wip", "", True, [("git commit -m wip", 0)]),
            ("cd /tmp/x && make test", "OK", True, [("make test", 0)]),
            ("cat Makefile; ls tests; make test", "", False, [("make test", 1)]),
            ("cat tools/run_tests.py; make test 2>&1 | tail -40", err, True, [("make test", 1)]),
            ("make test 2>&1 | tail -40", err, True, [("make test", 1)]),
            ("make test | tail -n 20", err, True, [("make test", 1)]),
            ("cd /x && make test 2>&1 | tail -50", "OK", True, [("make test", 0)]),
            ("npm test | tail -5", "npm ERR! missing", True, [("npm test", 1)]),
            ("python3 -m unittest 2>&1 | tail -30", "test_a ... ok\n\nOK", True, [("python3 -m unittest", 0)]),
            # only the lines tail kept count: an error printed before them is another command's
            ("cat run.py; make test | tail -2", "error: x\nline\nOK", True, [("make test", 0)]),
            # after a pipe, an echoed exit code is tail's: the output decides
            ('make test 2>&1 | tail -20; echo "exit=$?"', err + "\nexit=0", True, [("make test", 1)]),
            (unit + ' 2>&1 | tail -20; echo "exit=$?"', "OK\nexit=0", True, [(unit, 0)]),
            # echo pairs: each code from its own echo's line, then the call after the last pair
            ('make test; echo "exit=$?"', err + "\nexit=2", True, [("make test", 2)]),
            ("make test; echo exit=$?", "exit=2", True, [("make test", 2)]),
            ('make test 2>&1; echo "exit=$?"', "exit=2", True, [("make test", 2)]),
            ('make test; echo "Exit code: $?"', "boom\nExit code: 1", True, [("make test", 1)]),
            (both, err + "\nexit=2\nok\nexit=0", True, [("make test", 2), (unit + " -t . -v", 0)]),
            (more, err + "\nexit=2\nOK", True, [("make test", 2), (unit, 0)]),
            (more, "exit=0\nerror: x\nFAILED (errors=1)", True, [("make test", 0), (unit, 1)]),
            ('cat x; echo "exit=$?"; make test', "exit=0", False, [("make test", 1)]),
            # looks before it may be piped to looks (as Claude ran it in a real session)
            ("grep -n fixture tests/t.py | head; " + unit + " 2>&1 | tail -30", "OK", True, [(unit, 0)]),
        ]
        for command, output, ok, expected in cases:
            with self.subTest(command=command, ok=ok):
                self.assertEqual(lessons.read_call(command, output, ok), expected)

    def test_any_other_call_teaches_nothing(self):
        for command in (
            "",
            "cd /x",
            "cat tools/run_tests.py",
            "git status && git log --oneline -3",
            'echo "exit=$?"',
            "make test && echo done",
            "make build && make test",
            "source venv/bin/activate && pytest -q",
            'python3 -c "import x; x.main()"',
            "pytest || true",
            "python3 -m pytest -q || python -m pytest -q",
            "make lint; echo done",
            "make test; grep -c FAIL out.log",
            'make test 2>&1 | tail -20; echo "${PIPESTATUS[0]}"',
            'for f in tests/test_*.py; do python3 "$f"; done',
            "if make test; then echo ok; fi",
            "python3 - <<'EOF'\nprint(1)\nEOF",
            "(cd sub && make test)",
            "[ -f Makefile ] && make test 2>&1 | tail -20",
            "set -o pipefail; npx jest 2>&1 | tail -20",
            "make test | sort | tail -5",
            "make test 2>&1 | grep error",
            "make test > out.txt",
            "make test & echo started",
            "make test | tee log; make lint",  # a pipe before `;` that isn't between looks
            # a `;` inside quotes isn't a boundary: a call with quotes and a `;` before its command teaches nothing
            'grep -rn "import os; import sys" src',
            'git log --format="%h; %s" -3',
            'grep "a; b" x; echo "exit=$?"',
            "cat x | sh; make test",
            "sudo make test",
        ):
            for ok in (True, False):
                with self.subTest(command=command, ok=ok):
                    self.assertEqual(lessons.read_call(command, "", ok), [])
        for command, output, ok in (
            ("cd wrongdir && make test", "", False),  # the cd may be what failed
            ("export CI=1; make test", "", False),  # so may the export (setup parts: test_plugin_setup_parts)
            ("make test 2>&1 | tail -20", "", False),  # tail failed?
            # an exit echo after a pipe showing anything but 0: more than tail's code is in play (pipefail)
            ('npx jest 2>&1 | tail -20; echo "exit=$?"', "Tests: 1 failed\nexit=1", True),
            ('npx jest 2>&1 | tail -20; echo "exit=$?"', "Tests: 1 failed", True),  # no echo line
            # echo pairs whose lines can't be trusted
            ('make test; echo "exit=$?"', "OK", True),  # no line shows the code
            ("make test; echo $?", "3\n2", True),  # two lines could be the one code
            ('make test; echo "exit=$?"', "exit=1\nexit=2", True),  # the command printed a line like the echo's
            ('make test; echo "$HOME $?"', "/x 2", True),  # another variable
            ('make test | tail; echo "exit=$?"', "exit=1", True),  # tail's code, not make's
            ('make test & echo "exit=$?"', "exit=1", True),
            ('make test; echo "exit=$?"', None, True),
        ):
            with self.subTest(command=command, output=output):
                self.assertEqual(lessons.read_call(command, output, ok), [])

    def test_the_four_wider_shapes(self):
        """Only four wider shapes, taken from Haiku's own calls, where nothing was read: looks joined by `&&`, a
        version check as a look, looks before an `X; echo "…$?…"` pair, and `${PIPESTATUS[0]}` after a tail."""
        made = "python tools/run_tests.py\nmake: python: No such file or directory\nmake: *** [test] Error 1\n"
        ran = "python3 tools/run_tests.py"
        unit_ok = ".....\n" + "-" * 70 + "\nRan 5 tests in 0.000s\n\nOK\n"
        cases = [  # (command, output, the call exited 0, what was read)
            # 1. looks joined by `&&`, before the command or in a part before it: only a 0 counts
            # (test_after_looks_only_a_zero_counts)
            ('cat a && echo ---- && make test; echo "EXIT=$?"', "OK\nEXIT=0", True, [("make test", 0)]),
            (f'which python3 && python3 --version && {ran}; echo "EXIT=$?"; cat inventory/parser.py', unit_ok
             + "EXIT=0\nimport re", True, [(ran, 0)]),
            ("ls tests && make test", "", True, [("make test", 0)]),
            # but no `| tail` after `&&` looks: a look's lines may fill the window
            (f'which python3 && {ran} 2>&1 | tail -n 80; echo "exit=$?"', unit_ok + "exit=0", True, []),
            ("git status --short && make test 2>&1 | tail -40", unit_ok, True, []),
            # 2. a version check is a look
            (f'which python3 && python3 --version; {ran} 2>&1; echo "EXIT: $?"', "/usr/bin/python3\nPython 3.12.1\n"
             + unit_ok + "EXIT: 0", True, [(ran, 0)]),
            ("python3 -V; make test", "", False, [("make test", 1)]),
            ("node --version; npm test", "", False, [("npm test", 1)]),
            # 3. looks before an exit-echo pair
            ('cat tools/run_tests.py; echo ---; make test 2>&1; echo "exit=$?"', "x\n---\n" + made + "exit=2", True,
             [("make test", 2)]),
            (f'which python3 && python3 --version; cat {ran[8:]}; echo ---; {ran} 2>&1; echo "EXIT: $?"',
             "python3\nPython 3.12.1\nimport x\n---\n" + unit_ok + "EXIT: 0", True, [(ran, 0)]),
            ('ls; make test; echo "exit=$?"; ' + ran, "x\nexit=2\nOK", True, [("make test", 2), (ran, 0)]),
            # 4. ${PIPESTATUS[0]} after a pipe to tail is the command's own code
            (f'{ran} 2>&1 | tail -80; echo "exit=${{PIPESTATUS[0]}}"', unit_ok + "exit=0", True, [(ran, 0)]),
            ('make test 2>&1 | tail -60; echo "EXIT: ${PIPESTATUS[0]}"', made + "EXIT: 2", True, [("make test", 2)]),
            ("pytest -q | tail -5; echo exit=${PIPESTATUS[0]}", "1 failed, 3 passed\nexit=1", True, [("pytest -q", 1)]),
            # the code wins over the lines tail kept: a run that printed OK and then crashed in teardown
            ('pytest -q | tail -2; echo "rc=${PIPESTATUS[0]}"', "4 passed\nrc=3", True, [("pytest -q", 3)]),
        ]  # fmt: skip
        for command, output, ok, expected in cases:
            with self.subTest(command=command, ok=ok):
                self.assertEqual(lessons.read_call(command, output, ok), expected)

    def test_what_the_wider_shapes_still_read_as_nothing(self):
        made = "make: *** [test] Error 1"
        for command, output, ok in (
            # after `&&` looks a non-zero code may be a look's own: only a failure line no look prints makes it the
            # command's
            ('ls tests && make test; echo "exit=$?"', "exit=2", True),
            ('cat missing && make test; echo "exit=$?"', "cat: missing: No such file or directory\nexit=1", True),
            ('git status && make test; echo "exit=$?"', "fatal: not a git repository\nexit=128", True),
            ('grep -c x f && make test; echo "exit=$?"', "error: something\nexit=1", True),
            ("which python3 && python3 tools/run_tests.py", "", False),  # which fails quietly
            ("which pytest && pytest -q 2>&1 | tail -5", "", False),
            # anything but a look before `&&` stays out: a cd moves the command, a build or a test may be what failed
            ('cd sub && make test; echo "exit=$?"', made + "\nexit=2", True),
            ('make build && make test; echo "exit=$?"', made + "\nexit=2", True),
            ('source venv/bin/activate && pytest -q; echo "exit=$?"', "1 failed\nexit=1", True),
            ('[ -f Makefile ] && make test; echo "exit=$?"', made + "\nexit=2", True),
            ("cat a && make test && echo done", "", True),  # the command isn't the last part
            ("cat a && echo ---", "", True),  # looks only
            ("git status && git log --oneline -3", "", True),
            # a version check is only `X --version` or `X -V`, and never the command itself
            ("python3 --version", "Python 3.12.1", True),
            ("python3 -V && python3 -m unittest -v", "", False),
            # before a pair, only looks: a command there is mixed in, as before
            ('make lint; make test; echo "exit=$?"', "exit=2", True),
            ('cat a "b; c"; make test; echo "exit=$?"', "exit=2", True),  # quotes before the pair: unknown splits
            # ${PIPESTATUS[0]} only after `| tail`, only index 0, and only its one line, last
            ('make test; echo "exit=${PIPESTATUS[0]}"', "exit=2", True),
            ('make test | tail -5; echo "exit=${PIPESTATUS[1]}"', "exit=0", True),
            ('make test | tail -5; echo "exit=${PIPESTATUS[0]}"', "", True),
            ('make test | tail -5; echo "exit=${PIPESTATUS[0]}"', "exit=", True),  # zsh: no PIPESTATUS
            ('make test | tail -5; echo "exit=${PIPESTATUS[0]}"', "exit=1\nexit=2", True),
            ('make test | tail -5; echo "exit=${PIPESTATUS[0]}"', "exit=2\nmore", True),
            ('make test | tail -5; echo "${PIPESTATUS[0]}"', "3\n2", True),  # two lines could be the code
            ('make test | head -5; echo "exit=${PIPESTATUS[0]}"', "exit=2", True),
            ('cd sub && make test | tail -5; echo "exit=${PIPESTATUS[0]}"', "exit=1", True),  # the cd's code?
            ('make test | tail -5; echo "exit=${PIPESTATUS[0]} $HOME"', "exit=2 /x", True),
            ('make test | tail -5; echo "exit=${PIPESTATUS[0]}"', "exit=2", False),
        ):
            with self.subTest(command=command, output=output, ok=ok):
                self.assertEqual(lessons.read_call(command, output, ok), [])

    def test_after_looks_only_a_zero_counts(self):
        """After `&&` looks a non-zero code may be a look's own (a `grep -q` fails quietly, a `cat` shows the
        command's old log), so only a 0, where every part ran, counts. A failure chained after `&&` looks teaches
        nothing, in every form."""
        no_tree = "bash: line 1: tree: command not found\nexit=127"
        no_node = "bash: node: command not found\nexit=127"
        no_venv = "bash: ./venv/bin/python: No such file or directory\nexit=127"
        shown_then_failed = "FAILED tests/test_a.py::x\ncat: missing.log: No such file or directory\nexit=1"
        head_failed = "==> out.txt <==\n2 errors\nhead: nofile: No such file or directory\nexit=1"
        diff = "-    3 failed\n+    0 failed\nexit=1"
        both = "make: *** [test] Error 1\ncat: b: No such file or directory\nexit=1"
        status = 'echo "exit=${PIPESTATUS[0]}"'
        made = "make: python: No such file or directory\nmake: *** [test] Error 1"
        no_tree_by_path = "\n/bin/bash: tree: command not found\nexit=127"
        for command, output in (
            # the shell's own line about a look it couldn't run: the command never ran
            ('tree -L 2 && make test; echo "exit=$?"', no_tree),
            ('node --version && npm test; echo "exit=$?"', no_node),
            ('./venv/bin/python --version && make test; echo "exit=$?"', no_venv),
            ("node --version && npm test 2>&1 | tail -5; " + status, no_node),
            # a look that shows failure-like text and then fails itself
            ('cat test.log missing.log && make test; echo "exit=$?"', shown_then_failed),
            ('head -5 out.txt nofile && make test; echo "exit=$?"', head_failed),
            ('git diff --exit-code && make test; echo "exit=$?"', diff),
            ("git diff --exit-code && make test | tail -5; " + status, diff),
            # the command's own failure line, but a look's error line too: the look may be what failed
            ('cat a b && make test; echo "exit=$?"', both),
            ('ls && python3 -m unittest; echo "exit=$?"', "FAILED (failures=1)\nexit=1"),
            # a look shows the command's own old log, then a later look fails quietly or by path
            ('tail -5 build.log && grep -q PASS build.log && make test; echo "exit=$?"', made + "\nexit=1"),
            ("tail -5 build.log && grep -q PASS build.log && make test | tail -5; " + status, made + "\nexit=1"),
            ('cat build.log && tree && make test; echo "exit=$?"', made + no_tree_by_path),
            ('cat build.log && false && make test; echo "exit=$?"', made + "\nexit=1"),
            # even with only the command's own failure lines, after `&&` looks: nothing, in every form
            ('ls && make test; echo "exit=$?"', made + "\nexit=2"),
            ("ls && make test 2>&1 | tail -5; " + status, made + "\nexit=2"),
            ("ls && make test 2>&1 | tail -5", made),
            ('cat a && echo ---- && cat b && echo ---- && make test; echo "EXIT=$?"', made + "\nEXIT=2"),
            # a piped look that fails stops the chain, and PIPESTATUS[0] is then the look's first stage
            ("ls | grep -q Makefile && make test 2>&1 | tail -20; " + status, "exit=0"),
            ("grep -l x src | grep -q y && make test | tail -5; " + status, "exit=0"),
            ("cat f | false && make test | tail -5; " + status, "exit=0"),
            # a look's old log can fill tail's window, so after `&&` looks no tail form reads
            ("cat last.log && make test 2>&1 | tail -20", "Ran 3 tests\nOK"),
            ('cat last.log && make test 2>&1 | tail -20; echo "exit=$?"', "Ran 3 tests\nOK\nexit=0"),
            ("ls && make test 2>&1 | tail -5; " + status, "Ran 3 tests\nOK\nexit=0"),
        ):
            with self.subTest(command=command):
                self.assertEqual(lessons.read_call(command, output, True), [])

    def test_a_chain_of_readable_calls_is_read_by_its_last_part(self):
        """A chain is read part by part, and the last part is judged by the end of the output. The earlier parts
        teach nothing (their output is mixed in); a plain last part has the call's exit code; a piped one is judged
        by the last verdict line in what its tail kept."""
        # as Claude ran it in a real session
        call = "make test PYTHON=python3 2>&1 | tail -5; python3 tools/run_tests.py 2>&1 | tail -40"
        out = (
            "python tools/run_tests.py\nmake: python: No such file or directory\nmake: *** [test] Error 1\n"
            ".....\n----------------------------------------------------------------------\n"
            "Ran 5 tests in 0.000s\n\nOK"
        )
        # the earlier part's own lines show it failed again: not a rerun, so it settles nothing
        # (test_plugin_chained_rerun)
        self.assertEqual(lessons.read_call(call, out), [("python3 tools/run_tests.py", 0)])
        # with no failure line of its own it ran with an unknown result: kept with code None, so a failure it reruns
        # is settled
        self.assertEqual(
            lessons.read_call(call, out.replace("make: *** [test] Error 1\n", "").replace("No such file", "x")),
            [("make test PYTHON=python3", None), ("python3 tools/run_tests.py", 0)],
        )
        # the last part failing: its verdict comes last
        out = "OK\n.F\nFAILED (failures=1)"
        self.assertEqual(
            lessons.read_call("make lint | tail -3; pytest -q | tail -5", out), [("make lint", None), ("pytest -q", 1)]
        )
        # no verdict line at all: nothing
        self.assertEqual(lessons.read_call("make lint | tail -3; pytest -q | tail -5", "done"), [])
        # plain parts: the call's exit code is the last part's
        build = ("make build", None)
        self.assertEqual(lessons.read_call("make build; make test", "", True), [build, ("make test", 0)])
        self.assertEqual(lessons.read_call("make build; make test", "", False), [build, ("make test", 1)])
        # a look and a call before it still read; the look isn't kept
        self.assertEqual(lessons.read_call("cat Makefile; make build; make test", "", True), [build, ("make test", 0)])
        # a cd in an earlier part moves the later ones: nothing
        self.assertEqual(lessons.read_call("cd sub && make build; make test", "", True), [])

    def test_a_command_after_loading_an_env_file_is_read_when_it_worked(self):
        """Claude, in real sessions, loaded .env with `set -a; . ./.env; set +a;` before the command that worked, and
        the call read as nothing. The load is
        a setup step, dropped like a leading `NAME=value`; only a worked command counts, since a failed `.` may be
        what failed."""
        ran = "python3 tools/run_tests.py"
        unit_ok = (
            ".....\n----------------------------------------------------------------------\nRan 5 tests in 0.000s\n\nOK"
        )
        load = "set -a; . ./.env; set +a; "
        cases = [
            (load + ran + " 2>&1 | tail -30", unit_ok, True),  # as Claude ran it
            (load + ran, unit_ok, True),
            ("set -a; source .env; set +a; " + ran, "", True),
            ("cat Makefile; " + load + ran + " | tail -40", unit_ok, True),  # a look before the load
            (load + "cat Makefile && " + ran, "", True),
            (load + ran + ' | tail -5; echo "exit=${PIPESTATUS[0]}"', unit_ok + "\nexit=0", True),
        ]
        for command, output, ok in cases:
            with self.subTest(command=command, output=output[:20]):
                self.assertEqual(lessons.read_call(command, output, ok), [(ran, 0)])
        # a call before the load still ran with a result no one can read
        self.assertEqual(lessons.read_call("make build; " + load + ran, "", True), [("make build", None), (ran, 0)])

    def test_what_an_env_load_still_reads_as_nothing(self):
        ran = "python3 tools/run_tests.py"
        load = "set -a; . ./.env; set +a; "
        failed = "F\nFAILED (failures=1)"
        cases = [
            (load + ran, "", False),  # failed: the `.` may be what failed
            (load + ran + " | tail -5", failed, True),
            # a failed package before a passing one; the whole window is read, not its last line
            (load + "go test ./... 2>&1 | tail -30", "--- FAIL: TestX\nFAIL\tpkg/a\t0.2s\nok  \tpkg/b\t0.1s", True),
            # a line printed while loading, in tail's window: an error line, so nothing
            (load + ran + " 2>&1 | tail -40", "./.env: line 3: foo: command not found\nOK", True),
            (load + ran + ' | tail -5; echo "exit=${PIPESTATUS[0]}"', "exit=1", True),
            ("set -a; . ./.env; " + ran, "OK", True),  # no `set +a`
            (". ./.env; " + ran, "OK", True),  # no `set -a`
            ("set -a && . ./.env && set +a && " + ran, "OK", True),  # `&&` is no shape
            ("set -a; . $ENV_FILE; set +a; " + ran, "OK", True),  # a variable path
            ("set -a; . './.env'; set +a; " + ran, "OK", True),  # a quoted path
            ("set -a; . ./.env ./more; set +a; " + ran, "OK", True),  # two words
            (load + ran + '; echo "exit=$?"', "OK\nexit=0", True),  # the exit echo shows nothing after a plain call
            # a call Claude ran: a redirect before `;`
            ("make test PYTHON=python3 >/dev/null 2>&1; which python3 && python3 -I tools/run_tests.py", "OK", True),
        ]
        for command, output, ok in cases:
            with self.subTest(command=command):
                self.assertEqual(lessons.read_call(command, output, ok), [])

    def test_a_long_line_of_looks_is_read_quickly(self):
        """A hook has 10 s: the shapes must not backtrack (a backtracking reader once took 20.9 s on such a line)."""
        import time

        survey = (
            'echo "== status ==" ; git status --short ; echo "== log ==" ; git log --oneline -5 ; echo "== diff ==" ; '
            'git diff --stat ; echo "== tests ==" ; ls tests ; echo "== src ==" ; ls src ; echo "== done ==" ; '
            "wc -l src/*.py ; git branch && echo ok"
        )
        for command in (survey, "echo a ; " * 40 + "make $X", "echo a; " * 40 + "make test"):
            start = time.monotonic()
            lessons.read_call(command, "", True)
            self.assertLess(time.monotonic() - start, 0.5, command[:40])

    def test_a_secret_in_a_command_is_scrubbed(self):
        token = ps.fake_secrets()["github"]
        ((kept, _),) = lessons.read_call(f"curl -H 'Authorization: Bearer {token}' https://api.example.com")
        self.assertNotIn(token, kept)

    def test_same_means_the_failing_commands_guard_would_match(self):
        self.assertTrue(lessons.same(FAILED, "make test"))
        self.assertTrue(lessons.same(FAILED, "make test 2>&1 | tail -5"))
        self.assertTrue(lessons.same(FAILED, "cd /x && make test"))
        self.assertFalse(lessons.same(FAILED, WORKED))
        self.assertFalse(lessons.same(FAILED, "ls tests"))

    def test_a_piped_call_needs_a_clear_success_line(self):
        """A piped call needs a clear success line, for the common runners, not only python: jest, vitest, mocha, go
        test, cargo. No success line and no error line teaches nothing."""
        runs = {  # runner: (output when it passed, output when it failed)
            "python3 -m unittest": (
                "test_a ... ok\n\nRan 5 tests in 0.001s\n\nOK",
                "Ran 5 tests\n\nFAILED (failures=1)",
            ),
            "pytest -q": ("....\n4 passed in 0.02s", "..F.\n1 failed, 3 passed in 0.03s"),
            "pytest": ("===== 4 passed in 0.02s =====", "===== 1 failed, 3 passed in 0.03s ====="),
            "npx jest": (
                "Test Suites: 2 passed, 2 total\nTests:       9 passed, 9 total",
                "Test Suites: 1 failed, 1 passed, 2 total\nTests:       1 failed, 8 passed, 9 total",
            ),
            "npx vitest run": (
                " Test Files  2 passed (2)\n      Tests  9 passed (9)",
                " Test Files  1 failed | 1 passed (2)\n      Tests  1 failed | 8 passed (9)",
            ),
            "npx mocha": ("  9 passing (12ms)", "  8 passing (12ms)\n  1 failing"),
            "go test ./...": ("ok  \texample.com/x\t0.01s", "--- FAIL: TestX (0.00s)\nFAIL\texample.com/x\t0.01s"),
            "cargo test": (
                "test result: ok. 9 passed; 0 failed; 0 ignored",
                "test result: FAILED. 8 passed; 1 failed; 0 ignored",
            ),
        }
        for runner, (passed, failed) in runs.items():
            with self.subTest(runner=runner):
                call = runner + " 2>&1 | tail -20"
                self.assertEqual(lessons.read_call(call, passed), [(runner, 0)])
                self.assertEqual(lessons.read_call(call, failed), [(runner, 1)])
        for out in (
            "src/a.ts(3,1): error TS2322: Type 'x' is not assignable",
            "BUILD FAILED in 3s",
            "compiled.",  # no success line, no error line: unknown
            "",
        ):
            with self.subTest(out=out):
                got = lessons.read_call("npx tsc --noEmit 2>&1 | tail -20", out)
                self.assertNotIn(("npx tsc --noEmit", 0), got)
        # failures that could read as passed: pytest errors, TAP (bats, node --test), jest and vitest
        # pass lines kept after tail cut the failure line, vitest's unhandled errors
        for call, out in (
            ("pytest 2>&1 | tail -20", "===== 3 passed, 1 error in 0.12s ====="),
            ("pytest -q 2>&1 | tail -5", "3 passed, 2 errors in 0.12s"),
            ("bats test 2>&1 | tail -20", "1..3\nok 1 addition\nnot ok 2 subtraction\nok 3 multiplication"),
            ("node --test 2>&1 | tail -20", "ok 1 - a\nnot ok 2 - b\n# pass 1\n# fail 1"),
            ("npx jest 2>&1 | tail -4", "Tests:       9 passed, 9 total\nSnapshots:   0 total\nTime: 1 s\nRan all."),
            ("npx vitest run 2>&1 | tail -3", "      Tests  9 passed (9)\n   Start at  10:00\n   Duration  1s"),
            (
                "npx vitest run 2>&1 | tail -10",
                " Test Files  2 passed (2)\n      Tests  9 passed (9)\n     Errors  1 error",
            ),
        ):
            with self.subTest(call=call):
                self.assertNotIn(0, [code for _, code in lessons.read_call(call, out)])
        # a pass line on its own, the one a whole run ends with, still reads as worked
        self.assertEqual(lessons.read_call("pytest 2>&1 | tail -3", "3 passed, 1 xfailed in 0.1s"), [("pytest", 0)])
        # head keeps the start of the output, where neither verdict is: it is no longer a shape
        self.assertEqual(lessons.read_call("pytest 2>&1 | head -30", "collected 3 items\n4 passed"), [])

    def test_the_error_lines_that_mark_a_piped_failure(self):
        for out in ("Traceback (most recent call last):\n  x\nValueError", "FAILED (failures=1)", "npm ERR! missing"):
            with self.subTest(out=out):
                self.assertEqual(lessons.read_call("npm test | tail -5", out), [("npm test", 1)])

    def test_pairing_reminds_once_per_failure(self):
        record = lessons.fresh("p1")
        self.assertTrue(lessons.note_failure(record, FAILED))
        self.assertFalse(lessons.note_failure(record, FAILED))  # the same command: noted once
        self.assertEqual(lessons.note_success(record, "tox -e py"), [(FAILED, "tox -e py")])
        self.assertEqual(lessons.note_success(record, WORKED), [])  # already reminded for this failure
        self.assertEqual(record["failures"][0]["worked"], ["tox -e py", WORKED])
        # the failed command itself working, even with more words, settles it: no reminder after that
        settled = lessons.fresh("p1")
        lessons.note_failure(settled, FAILED)
        self.assertEqual(lessons.note_success(settled, "make test -k"), [])
        self.assertEqual(lessons.note_success(settled, "tox -e py"), [])

    def test_the_pair_comes_from_the_hooks_record(self):
        record = lessons.fresh("p1")
        lessons.note_failure(record, FAILED)
        lessons.note_success(record, "tox -e py")
        lessons.note_success(record, WORKED)
        # the rule text names the failure and which command that worked
        self.assertEqual(lessons.pair_for(record, f"Use {WORKED}, not {FAILED}"), (FAILED, WORKED))
        self.assertEqual(lessons.pair_for(record, f"Use `tox -e py`, not `{FAILED}`"), (FAILED, "tox -e py"))
        # naming only one of the two is no lesson
        self.assertIsNone(lessons.pair_for(record, f"Use `{WORKED}`"))
        self.assertIsNone(lessons.pair_for(record, f"Run `{FAILED}` before every commit"))
        self.assertIsNone(lessons.pair_for(record, "Run the tests another way"))
        self.assertIsNone(lessons.pair_for(record, "Use tabs"))
        # a shorter form of a command that worked, in backticks, names it
        self.assertEqual(lessons.pair_for(record, "Use `python3 -m`, not `make test`"), (FAILED, WORKED))

    def test_names_are_whole_commands_not_substrings(self):
        record = {"prompt_id": "p", "failures": [{"command": FAILED, "worked": ["ls", "tox -e py", WORKED]}]}
        said = "Use python3 -m unittest; make test fails here"  # `ls` is inside "fails", `tox` nowhere
        self.assertEqual(lessons.pair_for(record, said), (FAILED, WORKED))
        # a short failed command inside an unrelated rule doesn't make that rule a lesson
        short = {"prompt_id": "p", "failures": [{"command": "make", "worked": [WORKED]}]}
        self.assertIsNone(lessons.pair_for(short, f"Run `make lint` before pushing, then `{WORKED}`"))
        self.assertIsNone(lessons.pair_for(short, f"Always make a branch first, then {WORKED}"))
        self.assertEqual(lessons.pair_for(short, f"Use `{WORKED}`, not `make`"), ("make", WORKED))

    def test_a_failure_with_nothing_that_worked_is_no_pair(self):
        record = lessons.fresh("p1")
        lessons.note_failure(record, FAILED)
        self.assertIsNone(lessons.pair_for(record, f"Never run {FAILED}, use {WORKED}"))

    def test_the_record_is_bounded(self):
        record = lessons.fresh("p1")
        for i in range(lessons.MAX_FAILURES + 5):
            lessons.note_failure(record, f"tool{i} run")
        self.assertEqual(len(record["failures"]), lessons.MAX_FAILURES)
        for i in range(lessons.MAX_WORKED + 5):
            lessons.note_success(record, f"other{i} run")
        # the last ones are kept: the fix is often the last command of the turn
        last = [f"other{i} run" for i in range(5, lessons.MAX_WORKED + 5)]
        self.assertTrue(all(f["worked"] == last for f in record["failures"]))


class Project(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-lessons-")
        self.addCleanup(shutil.rmtree, self.root)

    def read(self, rel):
        path = os.path.join(self.root, rel)
        if not os.path.isfile(path):
            return None
        with open(path, encoding="utf-8") as f:
            return f.read()

    def state(self):
        return json.loads(self.read(store.STATE_FILE))

    def keep(self, text, scope=("*",), guard=None, lesson=None, said="no, use the other one"):
        item = {"scope": list(scope), "text": text, "why": "the reason", "said": said, "guard": guard}
        if lesson:
            item["lesson"] = lesson
        (r,) = store.add(self.root, [item], "2026-12-07")
        self.assertTrue(r["ok"], r)
        return r["id"]


class StoreLesson(Project):
    def test_a_lesson_is_sourced_by_the_hook(self):
        rid = self.keep(
            f"Run the tests with `{WORKED}`", guard=f"Bash({FAILED}*)", lesson={"failed": FAILED, "worked": WORKED}
        )
        text = self.read(store.RULES_DIR + "/project.md")
        self.assertIn(f"learned from a failure: `{FAILED}` failed, `{WORKED}` worked (2026-12-07)", text)
        self.assertNotIn("said:", text)
        self.assertEqual(self.state()["rules"][rid]["lesson"], {"failed": FAILED, "worked": WORKED})
        self.assertEqual(store.rule_for(self.root, rid)["why"], "the reason")
        self.assertEqual(store.lesson(self.root, rid), {"failed": FAILED, "worked": WORKED})

    def test_claude_cannot_write_the_lesson_source_itself(self):
        rid = self.keep("Use x | learned from a failure: `y` failed")
        text = self.read(store.RULES_DIR + "/project.md")
        self.assertNotIn("learned from a failure:", text)
        self.assertIsNone(store.lesson(self.root, rid))

    def test_a_lesson_needs_both_commands(self):
        for lesson in ({"failed": FAILED}, {"failed": "", "worked": WORKED}, {"failed": FAILED, "worked": 3}):
            with self.subTest(lesson=lesson):
                (r,) = store.add(
                    self.root,
                    [{"scope": ["*"], "text": f"Rule {lesson}", "why": "w", "said": "", "lesson": lesson}],
                    "2026-12-07",
                )
                self.assertFalse(r["ok"])


class Retire(Project):
    def test_a_lesson_kept_as_a_task_rule_retires_from_tasks_md(self):
        # retire must look beyond .claude/rules/nsit/, or a lesson in tasks.md stays in force
        item = {
            "scope": ["*"],
            "text": f"Run the tests with `{WORKED}`",
            "why": "the reason",
            "said": "no",
            "guard": f"Bash({FAILED}*)",
            "lesson": {"failed": FAILED, "worked": WORKED},
            "task": ["tests"],
        }
        (r,) = store.add(self.root, [item], "2026-12-07")
        self.assertEqual(r["file"], store.TASKS_FILE)
        self.assertEqual(len(store.task_rules(self.root)), 1)
        ok, message = store.retire(self.root, r["id"], "it worked", "2026-12-08")
        self.assertTrue(ok, message)
        self.assertEqual(store.task_rules(self.root), [])
        self.assertIsNone(store.rule_for(self.root, r["id"]))
        self.assertIn(f"was in {store.TASKS_FILE}", self.read(store.RETIRED_MD))
        self.assertNotIn(r["id"], self.read(store.RULES_DIR + "/project.md") or "")

    def test_a_retired_rule_moves_to_retired_md_and_its_state_goes(self):
        rid = self.keep("Run the tests with python3 -m unittest", guard=f"Bash({FAILED}*)")
        other = self.keep("Keep the changelog short")
        store.grant(self.root, rid, "s1", "2026-12-07")
        ok, message = store.retire(self.root, rid, "`make test` worked after `nsit allow r1`", "2026-12-08")
        self.assertTrue(ok, message)
        project = self.read(store.RULES_DIR + "/project.md")
        self.assertNotIn("python3 -m unittest", project)
        self.assertIn("Keep the changelog short", project)
        retired = self.read(store.RETIRED_MD)
        self.assertIn("- Run the tests with python3 -m unittest", retired)
        self.assertIn("retired: 2026-12-08", retired)
        self.assertIn("because: `make test` worked after `nsit allow r1`", retired)
        self.assertIn(f"<!-- nsit:{rid} -->", retired)
        state = self.state()
        self.assertNotIn(rid, state["rules"])
        self.assertNotIn(rid, state.get("grants", {}))
        self.assertIn(other, state["rules"])
        self.assertIsNone(store.rule_for(self.root, rid))
        self.assertEqual([r for r, _ in store.guarded(self.root)], [])

    def test_an_emptied_scoped_file_goes_and_the_pointer_follows(self):
        rid = self.keep("Use retryFetch", scope=["src/api/**"])
        self.keep("Keep the changelog short")
        self.assertIn("src-api.md", self.read(store.RULES_DIR + "/project.md"))
        ok, _ = store.retire(self.root, rid, "gone", "2026-12-08")
        self.assertTrue(ok)
        self.assertIsNone(self.read(store.RULES_DIR + "/src-api.md"))
        self.assertNotIn("src-api.md", self.read(store.RULES_DIR + "/project.md"))

    def test_an_emptied_project_md_goes(self):
        rid = self.keep("Keep the changelog short")
        ok, _ = store.retire(self.root, rid, "gone", "2026-12-08")
        self.assertTrue(ok)
        self.assertIsNone(self.read(store.RULES_DIR + "/project.md"))

    def test_an_id_is_never_reused_after_retiring(self):
        rid = self.keep("Keep the changelog short")
        store.retire(self.root, rid, "gone", "2026-12-08")
        os.remove(os.path.join(self.root, store.STATE_FILE))  # a lost state.json: ids carry on from retired.md too
        self.assertNotEqual(self.keep("Another rule"), rid)

    def test_a_rule_deleted_by_hand_still_loses_its_state(self):
        rid = self.keep("Run the tests with python3 -m unittest", guard=f"Bash({FAILED}*)")
        os.remove(os.path.join(self.root, store.RULES_DIR, "project.md"))
        ok, message = store.retire(self.root, rid, "deleted", "2026-12-08")
        self.assertFalse(ok)
        self.assertIn("no rule file", message)
        self.assertNotIn(rid, self.state()["rules"])

    def test_the_reason_is_scrubbed(self):
        rid = self.keep("Keep the changelog short")
        token = ps.fake_secrets()["github"]
        store.retire(self.root, rid, f"ended with {token}", "2026-12-08")
        self.assertNotIn(token, self.read(store.RETIRED_MD))


class Hooks(Base):
    """The hooks end to end, through the launcher."""

    def failure(self, command, error=ERROR, use_id="t1", session="s1", **kw):
        payload = {
            "session_id": session,
            "cwd": self.project,
            "hook_event_name": "PostToolUseFailure",
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_use_id": use_id,
            "error": error,
            "is_interrupt": False,
        }
        payload.update(kw)
        return self.hook("PostToolUseFailure", payload)

    def success(self, command, use_id="t2", session="s1", **kw):
        payload = {
            "session_id": session,
            "cwd": self.project,
            "hook_event_name": "PostToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_use_id": use_id,
            "tool_response": {"stdout": "OK", "stderr": "", "interrupted": False, "isImage": False},
        }
        payload.update(kw)
        return self.hook("PostToolUse", payload)

    def pretool(self, command, use_id="t3", session="s2"):
        payload = {
            "session_id": session,
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_use_id": use_id,
        }
        code, out, _ = self.hook("PreToolUse", payload)
        self.assertEqual(code, 0)
        return json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"] if out.strip() else None

    def context(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else None

    def state(self):
        with open(os.path.join(self.project, store.STATE_FILE), encoding="utf-8") as f:
            return json.load(f)

    def learn(self):
        """Session 1: make test fails, python3 -m unittest works, Claude closes with the lesson tag."""
        # the reminder goes on every message; this one isn't nominated
        self.assertEqual(self.prompt("Run the tests and tell me if anything fails.")[1].strip(), nominate.REMINDER)
        self.assertQuiet(self.failure(FAILED))
        reminder = self.context(self.success(WORKED))
        self.assertQuiet(self.stop("All 5 tests pass.\n\n" + LESSON_TAG))
        return reminder

    def test_a_command_that_works_after_an_env_load_brings_the_reminder(self):
        # a command after an env load, as Claude ran it in a real session
        self.prompt("Run the tests and tell me if anything fails.")
        self.assertQuiet(self.failure(FAILED))
        command = "set -a; . ./.env; set +a; python3 tools/run_tests.py 2>&1 | tail -30"
        stdout = (
            ".....\n----------------------------------------------------------------------\nRan 5 tests in 0.0s\n\nOK"
        )
        response = {"stdout": stdout, "stderr": "", "interrupted": False, "isImage": False}
        reminder = self.context(self.success(command, tool_response=response))
        self.assertIn(f"`{FAILED}` failed earlier", reminder or "")
        self.assertIn("`python3 tools/run_tests.py` just worked", reminder or "")

    def test_a_keytool_password_is_kept_nowhere(self):
        # keytool's `-storepass` value reaches none of the lesson record, the rule file and what Claude is told
        secret = "Ch4ngeIt99"
        failed = f"keytool -list -keystore k.jks -storepass {secret}"
        worked = "keytool -list -keystore k.jks -storepass:env KS_PASS"
        self.prompt("List the keystore entries.")
        self.assertQuiet(self.failure(failed))
        reminder = self.context(self.success(worked))
        self.assertIsNotNone(reminder)
        self.assertNotIn(secret, reminder)
        with open(os.path.join(self.data, "sessions", "s1.lessons.json"), encoding="utf-8") as f:
            self.assertNotIn(secret, f.read())
        # Claude copies the command as the reminder shows it, so the lesson forms
        shown = "keytool -list -keystore k.jks -storepass [redacted]"
        tag = f'<nsit add scope="*">Use `{worked}`, not `{shown}` | why: the password lives in KS_PASS</nsit>'
        self.assertQuiet(self.stop("Listed.\n\n" + tag))
        text = self.rules()[store.RULES_DIR + "/project.md"]
        self.assertIn("learned from a failure", text)
        self.assertNotIn(secret, text)
        with open(os.path.join(self.project, store.STATE_FILE), encoding="utf-8") as f:
            state = f.read()
        self.assertNotIn(secret, state)
        self.assertIn("[redacted]", self.state()["rules"]["r1"]["guard"])
        # the cost, as with a `--token` value: the guard holds `[redacted]`, so the command typed with its password
        # isn't blocked (DECISIONS, Secrets)
        self.assertIsNone(self.pretool(failed))

    def test_a_different_command_that_works_brings_the_reminder(self):
        self.prompt("Run the tests and tell me if anything fails.")
        self.assertQuiet(self.failure(FAILED))
        reminder = self.context(self.success(WORKED))
        self.assertIsNotNone(reminder)
        self.assertIn(f"`{FAILED}` failed earlier", reminder)
        self.assertIn(f"`{WORKED}` just worked", reminder)
        self.assertIn(f'guard="Bash({FAILED}*)"', reminder)
        self.assertQuiet(self.success("python3 -m unittest -v"))  # once per failure

    def test_a_failure_hidden_by_echo_pairs_like_any_other(self):
        self.prompt("Run the tests and tell me if anything fails.")
        hidden = self.success('make test; echo "exit=$?"', tool_response={"stdout": "error: x\nexit=2", "stderr": ""})
        self.assertQuiet(hidden)
        self.assertIn(f"`{FAILED}` failed earlier", self.context(self.success(WORKED)))

    def test_a_failure_cut_by_tail_pairs_like_any_other(self):
        """As Claude ran it: `cat …; make test 2>&1 | tail -40`, then the unittest run."""
        self.prompt("Run the tests and tell me if anything fails.")
        out = "error: no tests found under test/\nmake: *** [test] Error 1"
        piped = self.success("cat tools/run_tests.py; make test 2>&1 | tail -40", tool_response={"stdout": out})
        self.assertQuiet(piped)
        self.assertIn(f"`{FAILED}` failed earlier", self.context(self.success(WORKED + " 2>&1 | tail -40")))

    def test_a_look_around_doesnt_use_up_the_reminder(self):
        """The reminder must not fire on `cat tools/run_tests.py`."""
        self.prompt("Run the tests and tell me if anything fails.")
        self.failure(FAILED)
        self.assertQuiet(self.success("cat tools/run_tests.py"))
        self.assertIn(f"`{WORKED}` just worked", self.context(self.success(WORKED)))

    def test_a_call_sent_to_the_background_hasnt_worked_yet(self):
        """Its PostToolUse comes when it starts."""
        self.prompt("Run the tests and tell me if anything fails.")
        self.failure(FAILED)
        self.assertQuiet(self.success(WORKED, tool_input={"command": WORKED, "run_in_background": True}))
        self.assertIn(f"`{WORKED} -v` just worked", self.context(self.success(WORKED + " -v")))

    def test_a_call_whose_exit_code_isnt_the_commands_doesnt_use_up_the_reminder(self):
        self.prompt("Run the tests and tell me if anything fails.")
        self.failure(FAILED)
        self.assertQuiet(self.success("pytest || true"))
        self.assertQuiet(self.success('for f in tests/test_*.py; do python3 "$f"; done'))
        self.assertIn(f"`{WORKED}` just worked", self.context(self.success(WORKED)))

    def test_the_command_after_the_last_echo_counts(self):
        """As Claude ran it: `make test; echo "exit=$?"; python3 -m unittest … | tail -30`."""
        self.prompt("Run the tests and tell me if anything fails.")
        both = f'{FAILED}; echo "exit=$?"; {WORKED} discover -s tests 2>&1 | tail -30'
        reminder = self.context(self.success(both, tool_response={"stdout": "error: x\nexit=2\nOK", "stderr": ""}))
        self.assertIn(f"`{FAILED}` failed earlier in this turn, and `{WORKED} discover -s tests` just worked", reminder)

    def test_an_exit_echo_after_a_pipe_is_neither_the_command_nor_hides_the_failure(self):
        self.prompt("Run the tests and tell me if anything fails.")
        out = "error: no tests found under test/\nmake: *** [test] Error 1\nexit=0"
        self.assertQuiet(self.success(f'{FAILED} 2>&1 | tail -20; echo "exit=$?"', tool_response={"stdout": out}))
        tailed = f'{WORKED} 2>&1 | tail -20; echo "exit=$?"'
        reminder = self.context(self.success(tailed, tool_response={"stdout": "OK\nexit=0"}))
        self.assertIn(f"and `{WORKED}` just worked", reminder)
        self.assertNotIn("`echo", reminder)

    def test_a_failure_and_a_success_in_one_call_pair(self):
        self.prompt("Run the tests and tell me if anything fails.")
        both = f'{FAILED}; echo "exit=$?"; {WORKED}; echo "exit=$?"'
        reminder = self.context(self.success(both, tool_response={"stdout": "error\nexit=2\nOK\nexit=0", "stderr": ""}))
        self.assertIn(f"`{FAILED}` failed earlier in this turn, and `{WORKED}` just worked", reminder)
        self.assertQuiet(self.stop("Green.\n\n" + LESSON_TAG))
        self.assertIn("learned from a failure", self.rules()[store.RULES_DIR + "/project.md"])

    def test_a_network_failure_hidden_by_echo_teaches_nothing(self):
        self.prompt("Run the tests.")
        out = "urllib.error.URLError: <urlopen error [Errno 8] nodename nor servname provided>\nexit=1"
        self.success('make test; echo "exit=$?"', tool_response={"stdout": out, "stderr": ""})
        self.assertQuiet(self.success(WORKED))

    def test_hook_output_is_the_documented_json(self):
        self.prompt("Run the tests.")
        self.failure(FAILED)
        _, out, _ = self.success(WORKED)
        self.assertEqual(json.loads(out)["hookSpecificOutput"]["hookEventName"], "PostToolUse")

    def test_no_reminder_without_a_failure_or_for_the_same_command(self):
        self.prompt("Run the tests.")
        self.assertQuiet(self.success(WORKED))
        self.failure(FAILED)
        self.assertQuiet(self.success("make test 2>&1 | tail -5"))

    def test_network_like_and_interrupted_failures_teach_nothing(self):
        self.prompt("Run the tests.")
        self.assertQuiet(self.failure(FAILED, error=DNS))
        self.assertQuiet(self.failure("make check", is_interrupt=True))
        self.assertQuiet(self.success(WORKED))
        self.assertIn("network-like", self.log())

    def test_a_failure_from_an_earlier_prompt_doesnt_pair(self):
        self.prompt("Run the tests.", prompt_id="p1")
        self.failure(FAILED)
        self.prompt("Now something else.", prompt_id="p2")
        self.assertQuiet(self.success(WORKED))

    def test_the_lesson_is_kept_with_the_failure_as_its_source(self):
        self.learn()
        text = self.rules()[store.RULES_DIR + "/project.md"]
        self.assertIn(f"learned from a failure: `{FAILED}` failed, `{WORKED}` worked", text)
        (rid,) = self.state()["rules"]
        # built from the command that failed, not the tag's `Bash(make test*)`
        self.assertEqual(self.state()["rules"][rid]["guard"], f"Bash({FAILED} *)")

    def test_a_tag_without_a_guard_still_takes_the_failure_as_its_source(self):
        self.prompt("Run the tests.")
        self.failure(FAILED)
        self.success(WORKED)
        tag = f'<nsit add scope="*">Run the tests with {WORKED}, not {FAILED} | why: the runner looks in test/</nsit>'
        self.stop("Done.\n\n" + tag)
        self.assertIn("learned from a failure", self.rules()[store.RULES_DIR + "/project.md"])
        # "Run the tests." forbids nothing, and the lesson still gets its guard
        (entry,) = self.state()["rules"].values()
        self.assertEqual(entry["guard"], f"Bash({FAILED} *)")

    def test_a_lessons_guard_never_comes_from_the_tag(self):
        """Lessons keep their guard, but the plugin builds it from the command it saw fail, never from the tag's own
        guard."""
        self.prompt("Run the tests.")
        self.failure(FAILED)
        self.success(WORKED)
        tag = f'<nsit add scope="*" guard="Bash(python3*)">Use {WORKED}, not {FAILED} | why: the runner looks in test/</nsit>'
        self.stop("Done.\n\n" + tag)
        (rid,) = self.state()["rules"]
        self.assertEqual(self.state()["rules"][rid]["guard"], f"Bash({FAILED} *)")
        # a guard tag can't change it either: the words forbid nothing
        self.stop(f'Done.\n\n<nsit guard="{rid}">Bash(python3*)</nsit>', stop_hook_active=True)
        self.assertEqual(self.state()["rules"][rid]["guard"], f"Bash({FAILED} *)")
        self.assertIsNone(self.pretool(WORKED))
        self.assertIsNotNone(self.pretool(f"{FAILED} 2>&1 | tail -30"))
        self.assertIsNone(self.pretool("make tests"))
        # it can't block the command that worked: that one was paired only because `Bash(make test*)`, which
        # matches more than the built guard, didn't match it (lessons.same)

    def test_a_failure_rerun_inside_a_chain_is_settled(self):
        """`make lint` failed, then Claude reran `make lint; make test`. make lint's result is
        unknown there, so its failure is settled and the person's rule doesn't become a lesson."""
        self.prompt("From now on always run the checks and then make test before you commit.")
        for n, (check, call, out) in enumerate(
            (
                ("make lint", "make lint; make test", ""),
                ("make check", "make check 2>&1 | tail -5; make test 2>&1 | tail -20", "ok\nOK"),
            )
        ):
            with self.subTest(call=call):
                self.failure(check)
                self.assertQuiet(self.success(call, tool_response={"stdout": out, "stderr": ""}))
                self.stop(f'Done.\n\n<nsit add scope="*">Run `{check}`, then `make test` | why: CI</nsit>')
                entry = self.state()["rules"][f"r{n + 1}"]
                self.assertIsNone(entry.get("guard"))
                self.assertNotIn("lesson", entry)

    def test_a_tag_is_never_a_lesson_when_the_prompt_names_both_commands(self):
        """A tag is never a lesson when the prompt in that turn names both commands: make lint failed, then the
        chain `make lint; make test` failed, then make test worked. Whatever the record says, the person named both
        commands, so the rule is theirs."""
        self.prompt("From now on always run make lint and then make test before you commit.")
        self.failure("make lint")
        self.failure("make lint; make test", use_id="t2")
        self.success("make test", use_id="t3")
        self.stop(
            'Done.\n\n<nsit add scope="*">Run `make lint`, then `make test`, before every commit | why: CI</nsit>'
        )
        entry = self.state()["rules"]["r1"]
        self.assertIsNone(entry.get("guard"))
        self.assertNotIn("lesson", entry)
        self.assertIn("not a lesson: this turn's prompt names both commands", self.log())

    def test_a_prompt_that_mentions_a_secret_still_names_both_commands(self):
        # the notes unit's review: with no marks for a prompt that mentions a secret, the person's own rule became a
        # lesson whose guard blocked the command they asked for; its marks are now taken from the scrubbed prompt
        self.prompt(
            "From now on always run make lint and then make test before you commit. The db password is in vault."
        )
        self.assertTrue(self.note()["mentions_secret"])
        self.failure("make lint")
        self.failure("make lint; make test", use_id="t2")
        self.success("make test", use_id="t3")
        self.stop(
            'Done.\n\n<nsit add scope="*">Run `make lint`, then `make test`, before every commit | why: CI</nsit>'
        )
        entry = self.state()["rules"]["r1"]
        self.assertIsNone(entry.get("guard"))
        self.assertNotIn("lesson", entry)
        self.assertIn("not a lesson: this turn's prompt names both commands", self.log())

    def test_a_prompt_naming_one_command_still_allows_the_lesson(self):
        def names(prompt, command):
            return lessons.prompt_names(lessons.prompt_marks(prompt), command)

        for prompt in ("Run the tests.", "Run make test and tell me what fails.", "run python3 -m tests"):
            with self.subTest(prompt=prompt):
                self.assertFalse(names(prompt, "python3 -m unittest"))
        self.assertTrue(names("run `pytest` then MAKE LINT.", "make lint"))
        self.assertTrue(names("run pytest first", "pytest"))
        self.assertFalse(names("run pytests first", "pytest"))
        self.assertFalse(names("run make lint-fix", "make lint"))
        self.assertTrue(names("use `npm test` here", "npm test -- --watch"))  # backticked, as in rule text
        self.assertFalse(names("use npm test here", "npm test -- --watch"))
        self.assertFalse(lessons.prompt_names(None, "make lint"))  # a note from before the marks
        # a long command written out, and a command named after a long pasted log
        long_cmd = "python3 -m unittest discover -s tests"
        self.assertTrue(names(f"From now on run make lint and then {long_cmd}", long_cmd))
        nine = "a b c d e f g h i"
        self.assertTrue(names(f"always run {nine} first", nine))
        log = " ".join(f"line{i} ok" for i in range(2000))
        self.assertTrue(names(f"{log}\nfrom now on always run make lint and then make test", "make lint"))
        self.assertTrue(names(f"run make lint first.\n{log}", "make lint"))
        self.assertLessEqual(len(lessons.prompt_marks(log + " `a b`" * 1000)["ticked"]), 200)

    def test_the_note_keeps_no_prompt_text(self):
        # keep less: only digests of the prompt's word runs, never its words
        self.prompt("From now on run make lint and then make test")
        self.assertNotIn("prompt", self.note())
        self.assertTrue(lessons.prompt_names(self.note()["prompt_marks"], "make lint"))
        self.prompt("From now on run make lint and then make test; the db pw is hunter2xyz")
        note = json.dumps(self.note())
        self.assertNotIn("hunter2xyz", note.replace(self.note()["excerpt"], ""))
        # a prompt that mentions a secret keeps digests of the scrubbed prompt only (the person's call: "marks
        # from scrubbed prompt"): none is of a secret the scrubber cuts, and the commands are still named
        token = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
        self.prompt(f"From now on run make lint and then make test; use the token {token}")
        marks = self.note()["prompt_marks"]
        self.assertFalse(lessons.prompt_names(marks, token))
        self.assertTrue(lessons.prompt_names(marks, "make lint"))

    def test_a_failure_whose_own_command_works_later_is_settled(self):
        """The rule "always run make lint and then make test" where make lint failed,
        then make lint and make test worked. The failure is settled by make lint working: nothing to learn."""
        record = lessons.fresh("p1")
        lessons.note_failure(record, "make lint")
        self.assertEqual(lessons.note_success(record, "make lint"), [])
        self.assertEqual(lessons.note_success(record, "make test"), [])
        self.assertIsNone(lessons.pair_for(record, "Run `make lint`, then `make test`, before every commit"))
        # end to end: the person's rule keeps their words and no guard
        self.prompt("From now on always run make lint and then make test before you commit.")
        self.failure("make lint")
        self.success("make lint")
        self.success("make test")
        self.stop(
            'Done.\n\n<nsit add scope="*">Run `make lint`, then `make test`, before every commit | why: CI</nsit>'
        )
        (entry,) = self.state()["rules"].values()
        self.assertIsNone(entry.get("guard"))
        self.assertNotIn("lesson", entry)

    def test_a_rule_that_names_only_the_failed_command_isnt_a_lesson(self):
        """The person's own rule about a command that failed and then worked is
        not a lesson, and gets no guard when their words forbid nothing."""
        self.prompt("From now on always run make lint before you commit.")
        self.failure("make lint")
        self.success("git add -A")
        self.success("make lint")
        self.stop(
            'Done.\n\n<nsit add scope="*">Run `make lint` before every commit | why: CI rejects lint errors</nsit>'
        )
        (entry,) = self.state()["rules"].values()
        self.assertIsNone(entry.get("guard"))
        self.assertNotIn("lesson", entry)
        self.assertNotIn("learned from a failure", self.rules()[store.RULES_DIR + "/project.md"])
        self.assertIsNone(self.pretool("make lint"))

    def test_a_turn_whose_words_forbid_keeps_the_persons_rule(self):
        """A turn saying "never run X", with X failing and another command working keeps the
        person's words as the source and their guard, and never becomes a lesson that one allowed run retires."""
        self.prompt("Never run make deploy from here, it pushes to production.")
        self.failure("make deploy")
        self.success("make build")
        tag = '<nsit add scope="*" guard="Bash(make deploy*)">Never run `make deploy`; use `make build` | why: prod</nsit>'
        self.stop("Done.\n\n" + tag)
        (entry,) = self.state()["rules"].values()
        self.assertEqual(entry.get("guard"), "Bash(make deploy*)")
        self.assertNotIn("lesson", entry)
        text = self.rules()[store.RULES_DIR + "/project.md"]
        self.assertIn('said: "', text)
        self.assertNotIn("learned from a failure", text)

    def test_the_failing_command_is_denied_on_its_first_repeat_naming_the_one_that_works(self):
        self.learn()
        reason = self.pretool(FAILED)
        self.assertIsNotNone(reason)
        self.assertIn(f"`{FAILED}` failed here and `{WORKED}` worked", reason)
        self.assertIsNone(self.pretool(WORKED))

    def allow_and_run(self):
        self.learn()
        (rid,) = self.state()["rules"]
        self.prompt(f"nsit allow {rid}", session="s2", prompt_id="q1")
        self.assertIsNone(self.pretool(FAILED, use_id="t9"))
        return rid

    def test_the_allowed_command_working_retires_the_rule(self):
        rid = self.allow_and_run()
        self.assertQuiet(self.success(FAILED, use_id="t9", session="s2"))
        self.assertNotIn(rid, self.state()["rules"])
        self.assertNotIn(WORKED, self.rules().get(store.RULES_DIR + "/project.md", ""))
        self.assertIn(f"<!-- nsit:{rid} -->", self.rules()[store.RETIRED_MD])
        self.assertIsNone(self.pretool(FAILED, use_id="t10"))  # the retired rule stops blocking

    def test_the_allowed_command_failing_again_leaves_the_rule(self):
        rid = self.allow_and_run()
        self.failure(FAILED, use_id="t9", session="s2")
        self.assertIn(rid, self.state()["rules"])
        self.assertEqual(self.state().get("allowed_runs"), {})
        self.assertIsNotNone(self.pretool(FAILED, use_id="t10"))

    def test_a_piped_allowed_run_proves_nothing(self):
        rid = self.allow_and_run()
        self.success("make test | tail -5", use_id="t9", session="s2")
        self.assertIn(rid, self.state()["rules"])

    def test_a_backgrounded_allowed_run_proves_nothing(self):
        """PostToolUse fires when a background command starts, before it has worked or failed."""
        rid = self.allow_and_run()
        self.success(FAILED, use_id="t9", session="s2", tool_input={"command": FAILED, "run_in_background": True})
        self.assertIn(rid, self.state()["rules"])
        self.assertEqual(self.state().get("allowed_runs"), {})

    def test_an_interrupted_allowed_run_proves_nothing(self):
        rid = self.allow_and_run()
        stopped = {"stdout": "", "stderr": "", "interrupted": True, "isImage": False}
        self.success(FAILED, use_id="t9", session="s2", tool_response=stopped)
        self.assertIn(rid, self.state()["rules"])
        self.assertEqual(self.state().get("allowed_runs"), {})

    def test_another_command_under_the_same_guard_doesnt_retire(self):
        self.learn()
        (rid,) = self.state()["rules"]
        self.prompt(f"nsit allow {rid}", session="s2", prompt_id="q1")
        self.assertIsNone(self.pretool("make tests", use_id="t9"))
        self.success("make tests", use_id="t9", session="s2")
        self.assertIn(rid, self.state()["rules"])

    def test_another_calls_success_doesnt_retire(self):
        rid = self.allow_and_run()
        self.success(FAILED, use_id="t-other", session="s2")
        self.assertIn(rid, self.state()["rules"])

    def test_a_guarded_rule_that_isnt_a_lesson_never_retires_on_success(self):
        self.prompt("Don't run npm test here, it wipes the dev database.")
        tag = '<nsit add scope="*" guard="Bash(npm test*)">Never run npm test | why: it wipes the dev database</nsit>'
        self.stop("Understood.\n\n" + tag)
        (rid,) = self.state()["rules"]
        self.prompt(f"nsit allow {rid}", session="s2", prompt_id="q1")
        self.assertIsNone(self.pretool("npm test", use_id="t9"))
        self.success("npm test", use_id="t9", session="s2")
        self.assertIn(rid, self.state()["rules"])

    def test_a_lesson_deleted_by_hand_blocks_nothing(self):
        self.learn()
        os.remove(os.path.join(self.project, store.RULES_DIR, "project.md"))
        self.assertIsNone(self.pretool(FAILED))

    def test_no_error_text_and_no_secret_is_kept(self):
        secret = "SESSION_SECRET=" + ps.chars(32)
        self.prompt("I changed the parser, make sure the tests are still green.")
        self.failure(FAILED, error=f"Exit code 2\nsettings: {secret}\nerror: no tests found under test/")
        self.success(WORKED)
        self.stop("Green.\n\n" + LESSON_TAG)
        value = secret.split("=", 1)[1]
        self.assertEqual(ps.files_containing(self.data, [value, "no tests found"]), [])
        self.assertEqual(ps.files_containing(self.project, [value, "no tests found"]), [])


if __name__ == "__main__":
    unittest.main()
