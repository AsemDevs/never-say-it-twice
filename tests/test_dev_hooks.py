import json
import os
import subprocess
import sys
import tempfile
import unittest

HOOKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".claude", "hooks")
sys.path.insert(0, HOOKS)

import file_tools_guard  # noqa: E402
import fingerprint  # noqa: E402
import reviewer_bash_guard  # noqa: E402
import untested_stop  # noqa: E402
import worklog_guard  # noqa: E402

CLAUDE_MD = "# Repo\n\nRules here.\n\n<work-log>\nKeep a log.\n</work-log>\n"


CLEAN_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def sh(root, *args):
    subprocess.run(args, cwd=root, check=True, capture_output=True, env=CLEAN_ENV)


class Repo:
    def __enter__(self):
        self.tmp = tempfile.TemporaryDirectory()
        r = self.root = self.tmp.name
        sh(r, "git", "init", "-q")
        sh(r, "git", "symbolic-ref", "HEAD", "refs/heads/main")  # git < 2.28 has no init -b
        sh(r, "git", "config", "user.email", "t@example.invalid")
        sh(r, "git", "config", "user.name", "t")
        os.makedirs(os.path.join(r, ".worklog"))
        self.write("CLAUDE.md", CLAUDE_MD)
        self.write(".worklog/2026-01-01T000000Z-old.md", "old entry\n")
        self.write("a.txt", "a\n")
        sh(r, "git", "add", "-A")
        sh(r, "git", "commit", "-q", "-m", "init")
        return self

    def write(self, rel, text):
        with open(os.path.join(self.root, rel), "w") as f:
            f.write(text)

    def __exit__(self, *a):
        self.tmp.cleanup()


class WorklogGuard(unittest.TestCase):
    def decide(self, repo, tool, **ti):
        return worklog_guard.decide({"tool_name": tool, "tool_input": ti, "cwd": repo.root}, repo.root)

    def test_edit_outside_block_allowed(self):
        with Repo() as r:
            self.assertIsNone(
                self.decide(
                    r,
                    "Edit",
                    file_path="CLAUDE.md",
                    old_string="Rules here.",
                    new_string="Rules here.\n- smallest diff",
                )
            )

    def test_edit_inside_block_denied(self):
        with Repo() as r:
            self.assertIsNotNone(
                self.decide(r, "Edit", file_path="CLAUDE.md", old_string="Keep a log.", new_string="Keep no log.")
            )

    def test_write_dropping_block_denied(self):
        with Repo() as r:
            self.assertIsNotNone(self.decide(r, "Write", file_path="CLAUDE.md", content="# Repo\n"))

    def test_write_keeping_block_allowed(self):
        with Repo() as r:
            self.assertIsNone(
                self.decide(r, "Write", file_path="CLAUDE.md", content=CLAUDE_MD.replace("Rules here.", "New rules."))
            )

    def test_existing_entry_denied_new_entry_allowed(self):
        with Repo() as r:
            self.assertIsNotNone(
                self.decide(
                    r, "Edit", file_path=".worklog/2026-01-01T000000Z-old.md", old_string="old", new_string="new"
                )
            )
            self.assertIsNone(self.decide(r, "Write", file_path=".worklog/2026-02-01T000000Z-new.md", content="x"))

    def test_case_variants_denied(self):
        with Repo() as r:
            if not os.path.exists(os.path.join(r.root, "claude.md")):
                self.skipTest("case-sensitive file system")
            self.assertIsNotNone(
                self.decide(r, "Edit", file_path="claude.md", old_string="Keep a log.", new_string="x")
            )
            self.assertIsNotNone(
                self.decide(
                    r, "Edit", file_path=".WORKLOG/2026-01-01T000000Z-old.md", old_string="old", new_string="new"
                )
            )

    def test_unmatched_edit_denied(self):
        with Repo() as r:
            self.assertIsNotNone(
                self.decide(r, "Edit", file_path="CLAUDE.md", old_string="Keep a \u201clog\u201d.", new_string="x")
            )

    def test_other_files_allowed(self):
        with Repo() as r:
            self.assertIsNone(self.decide(r, "Write", file_path="a.txt", content="b"))


class Fingerprint(unittest.TestCase):
    def test_stable_across_commit_and_ignores_worklog(self):
        with Repo() as r:
            r.write("a.txt", "changed\n")
            before = fingerprint.fingerprint(r.root)
            r.write(".worklog/2026-03-01T000000Z-new.md", "log\n")
            self.assertEqual(before, fingerprint.fingerprint(r.root))
            sh(r.root, "git", "add", "-A")
            sh(r.root, "git", "commit", "-q", "-m", "c")
            self.assertEqual(before, fingerprint.fingerprint(r.root))

    def test_changes_with_content_and_untracked_files(self):
        with Repo() as r:
            fp = fingerprint.fingerprint(r.root)
            r.write("new.txt", "n\n")
            self.assertNotEqual(fp, fingerprint.fingerprint(r.root))


class UntestedStop(unittest.TestCase):
    def record(self, r):
        with open(fingerprint.stamp_path(r.root), "w") as f:
            f.write(fingerprint.fingerprint(r.root))

    def test_clean_tree_never_blocks(self):
        with Repo() as r:
            self.assertIsNone(untested_stop.decide({}, r.root))

    def test_edit_after_test_blocks_once(self):
        with Repo() as r:
            self.record(r)
            r.write("a.txt", "edited\n")
            self.assertIsNotNone(untested_stop.decide({}, r.root))
            self.assertIsNone(untested_stop.decide({"stop_hook_active": True}, r.root))

    def test_tested_changes_and_new_log_entry_pass(self):
        with Repo() as r:
            r.write("a.txt", "edited\n")
            self.record(r)
            r.write(".worklog/2026-03-01T000000Z-new.md", "log\n")
            self.assertIsNone(untested_stop.decide({}, r.root))


class ReviewerBashGuard(unittest.TestCase):
    def test_allowed(self):
        for c in [
            "./test",
            "./check",
            "git diff HEAD~1",
            "git log --oneline -5",
            "cat README.md",
            "claude plugin validate solution",
            "grep -rn foo solution",
            "python3 -m unittest discover -s tests -q",
        ]:
            self.assertIsNone(reviewer_bash_guard.decide(c), c)

    def test_denied(self):
        for c in [
            "touch x",
            "rm -rf solution",
            "git commit -m x",
            "git checkout -- a",
            "cat a > b",
            "ls; rm x",
            "ls && touch x",
            "cat a | tee b",
            "echo $(rm x)",
            "sed -i s/a/b/ f",
            'python3 -c \'open("x","w")\'',
            "find . -delete",
            "find . -exec rm {} +",
            "git diff --output=x",
            'git diff --out""put=x',
            'find f -name v "-delete"',
            "find . -maxdepth 0 -fls CLAUDE.md",
            'bash -n +n -c "touch x"',
            "python3 -m unittest evil",
            'git log --ext""-diff',
            "git diff --textconv",
            "git -C /repo diff --output=x",
            "git -C /repo commit -m x",
        ]:
            self.assertIsNotNone(reviewer_bash_guard.decide(c), c)


class FileToolsGuard(unittest.TestCase):
    QUOTED_HEREDOC_COMMIT = "git commit -F - <<'EOF'\nfeat: costs $5, don't (sed) it\nEOF"

    def test_denied(self):
        for c in [
            # sed and awk, wherever they sit in command position
            "sed -n 1p README.md",
            "gsed -i s/a/b/ f",
            "awk '{print $1}' f",
            "/usr/bin/awk 1 f",
            "grep -n x f | sed 1q",
            "ls && sed -n 1p f",
            "ls; awk 1 f",
            "(sed 1q f)",
            "echo $(sed 1q f)",
            "echo `awk 1 f`",
            "xargs sed -i s/a/b/ < list",
            "xargs -n 1 sed 1q",
            "env LC_ALL=C sed 1q f",
            "FOO=1 sed 1q f",
            "find . -name '*.py' -exec sed -i s/a/b/ {} +",
            "bash -c 'sed 1q f'",
            '"sed" 1q f',
            "nohup awk 1 f",
            # after shell keywords, and shells running a string or a heredoc
            "if grep -q x f; then sed -i s/a/b/ f; fi",
            "for f in a b; do sed -i s/x/y/ f; done",
            "! awk 1 f",
            "{ sed 1q f; }",
            "while true; do awk 1 f; done",
            "bash -lc 'sed -i s/a/b/ f'",
            "sh -ec 'awk 1 f'",
            "bash -o pipefail -c 'sed 1q f'",
            "bash <<'EOF'\nsed -i s/a/b/ f\nEOF",
            "bash --norc -c 'sed 1q f'",
            "bash --login -c 'awk 1 f'",
            # inline python and python fed on stdin
            "python3 -c 'print(1)'",
            "python -c pass",
            "python3.8 -Ic pass",
            "python3 -I -c pass",
            "/usr/bin/python3 -B -c pass",
            "python3 -W ignore -c pass",
            "python3 - <<'EOF'\nprint(1)\nEOF",
            "python3 <<EOF\nprint(1)\nEOF",
            "python3 - arg < prog.py",
            "python3 < prog.py",
            "cat prog.py | python3",
            "cat prog.py | python3 -",
            # perl one-liners and in-place edits
            "perl -e 'print 1'",
            "perl -E 'say 1'",
            "perl -pi -e s/a/b/ f",
            "perl -i.bak -pe s/a/b/ f",
            "perl -ne print -i f",
            "perl -le 'print 1'",
            "perl -lne 'print if /x/' f",
            "perl -wle 'print 1'",
            "perl -0pe s/a/b/ f",
            # shell variables
            "echo $HOME",
            'wc -l "$f"',
            "echo ${HOME}",
            "echo $?",
            "echo $1",
            "echo $#",
            "echo $@",
            'git commit -m "costs $5"',
            "cat <<EOF\n$HOME\nEOF",
        ]:
            self.assertIsNotNone(file_tools_guard.decide(c), c)

    def test_allowed(self):
        for c in [
            "./test",
            "./setup",
            "git status",
            "git diff HEAD~1",
            "git log --oneline -5",
            "date -u +%Y-%m-%dT%H%M%SZ",
            "grep -n sed file",
            "grep -rn 'python3 -c' .",
            "ls sed awk",
            "python3 -m unittest discover -s tests -q",
            "python3 .claude/hooks/fingerprint.py --record",
            "python3 -I -B solution/hooks/nsit/main.py Stop < event.json",
            "python3 -I script.py old new",
            "perl script.pl",
            "perl -I lib -w script.pl",
            "perl -Ilib script.pl",
            "command -v sed",
            "command -V gawk",
            "bash -n setup",
            "sh ./setup",
            "bash <<'EOF'\n./test\nEOF",
            "git commit -m 'feat(dev): guard denies sed, awk and python3 -c'",
            'git commit -m "feat(dev): guard denies sed, awk, perl -pi and python3 -c"',
            "git commit -m 'costs $5'",
            "echo '$HOME'",
            "echo $'a\\tb'",
            "echo \\$HOME",
            "echo $(date)",
            "echo $((1 + 2))",
            "echo a$",
            "CLAUDE_CONFIG_DIR=/abs evals/run --scenario s.json --variant a",
            self.QUOTED_HEREDOC_COMMIT,
            "git commit -m \"$(cat <<'EOF'\nfeat: x\n\ncosts $5, use sed (not awk)\nEOF\n)\"",
            "evals/run --scenario evals/scenarios/job1-correction.json --variant a",
            "evals/run --scenario evals/scenarios/job1-correction.json --variant a --no-plugin --dry-run",
            "evals/grade.py evals/results/20261206T131158Z-job1-correction-a-plugin",
            'evals/run --prompt "first turn" --prompt "next turn" --new-session --prompt "again" '
            "--project evals/projects/api-client --allowed-tools Read,Edit --max-turns 10 --max-budget-usd 0.5 "
            "--permission-mode dontAsk --smoke --timeout 300",
            "gh run list --commit 0123abc --json status,conclusion --jq '.[] | .conclusion'",
            "ls # sed in a comment",
            "echo done > /dev/null 2>&1",
        ]:
            self.assertIsNone(file_tools_guard.decide(c), c)

    def test_reason_points_to_the_file_tools(self):
        reason = file_tools_guard.decide("sed -n 1p f")
        self.assertIn("sed", reason or "")
        self.assertIn("Read", reason or "")
        self.assertIn("Grep", reason or "")

    def test_nested_reason_is_said_once(self):
        reason = file_tools_guard.decide("bash -c 'sed 1q f'") or ""
        self.assertEqual(reason.count("File-tools rule"), 1, reason)
        self.assertIn("uses sed.", reason)

    def run_hook(self, stdin):
        return subprocess.run(
            [sys.executable, os.path.join(HOOKS, "file_tools_guard.py")],
            input=stdin,
            capture_output=True,
            text=True,
            check=False,
            env=CLEAN_ENV,
        )

    def test_hook_denies_through_stdin(self):
        p = self.run_hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": "awk 1 f"}}))
        self.assertEqual(p.returncode, 0)
        out = json.loads(p.stdout)["hookSpecificOutput"]
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertEqual(out["hookEventName"], "PreToolUse")

    def test_hook_allows_with_no_output(self):
        p = self.run_hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": "./test"}}))
        self.assertEqual((p.returncode, p.stdout), (0, ""))

    def test_hook_fails_open(self):
        p = self.run_hook("not json")
        self.assertEqual((p.returncode, p.stdout), (0, ""))
        self.assertIn("file_tools_guard crashed", p.stderr)


if __name__ == "__main__":
    unittest.main()
