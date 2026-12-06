"""Fingerprint of the working tree, for "was ./test run after the last edit?" and "did the reviewer see this?".

The fingerprint is the git tree id of every tracked and untracked (non-ignored) file as it is on
disk, minus .worklog/ (the log is written after tests run and is never code). It doesn't change
when the same content gets committed, so a passing ./test still counts after the commit.

  python3 .claude/hooks/fingerprint.py                    print the fingerprint
  python3 .claude/hooks/fingerprint.py --record           store it as the last tested state
  python3 .claude/hooks/fingerprint.py --check            exit 0 if unchanged since the last record, 1 if not
  python3 .claude/hooks/fingerprint.py --check-reviewed   for pre-commit: exit 0 if the reviewer's last finished
                                                          review saw this tree, or the commit only changes the
                                                          handoff and the work log (a checkpoint); 1 if not
The reviewed stamp is written by review_marker.py when a reviewer subagent stops.
"""

import os
import shutil
import subprocess
import sys
import tempfile

WORKLOG = ".worklog/"


def git(root, *args, env=None):
    return subprocess.run(
        ["git", "-C", root, *args], check=True, capture_output=True, text=True, env=env
    ).stdout.strip()


def fingerprint(root):
    git_dir = git(root, "rev-parse", "--absolute-git-dir")
    with tempfile.TemporaryDirectory() as tmp:
        index = os.path.join(tmp, "index")
        real = os.path.join(git_dir, "index")
        if os.path.exists(real):
            shutil.copyfile(real, index)
        env = dict(os.environ, GIT_INDEX_FILE=index)
        git(root, "add", "-A", "--", ".", env=env)
        git(root, "rm", "-r", "--cached", "-q", "--ignore-unmatch", "--", WORKLOG, env=env)
        return git(root, "write-tree", env=env)


STAMPS = {"tested": "nsit-tested", "reviewed": "nsit-reviewed"}
# A checkpoint commit needs no review (the person's call, 6 Dec): it only adds work-log entries and changes the
# handoff.
HANDOFF = "notes/handoff.md"


def git_file(root, name):
    """A file of ours in the git folder: never committed, never in the fingerprint."""
    return os.path.join(git(root, "rev-parse", "--absolute-git-dir"), name)


def stamp_path(root, kind):
    return git_file(root, STAMPS[kind])


def review_outcome_path(root):
    """The last reviewer stop's outcome, a line for people (review_marker.py writes it; --check-reviewed shows it)."""
    return git_file(root, "nsit-review-outcome")


def read_or_empty(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except FileNotFoundError:
        return ""


def recorded(root, kind):
    return read_or_empty(stamp_path(root, kind))


def record(root, kind, fp):
    with open(stamp_path(root, kind), "w") as f:
        f.write(fp + "\n")


def checkpoint_only(root):
    """Whether the staged commit only adds work-log entries and adds or changes the handoff. Renames are off, so
    a file moved into .worklog/ shows as a deletion of its old path, which isn't a checkpoint."""
    out = git(root, "diff", "--cached", "--no-renames", "--name-status", "HEAD")
    changes = [line.split("\t", 1) for line in out.splitlines()]
    return bool(changes) and all(
        (status == "A" and path.startswith(WORKLOG)) or (status in ("A", "M") and path == HANDOFF)
        for status, path in changes
    )


def main(argv):
    root = git(os.getcwd(), "rev-parse", "--show-toplevel")
    fp = fingerprint(root)
    if "--record" in argv:
        record(root, "tested", fp)
    elif "--check" in argv:
        return 0 if recorded(root, "tested") == fp else 1
    elif "--check-reviewed" in argv:
        if recorded(root, "reviewed") == fp or checkpoint_only(root):
            return 0
        last = read_or_empty(review_outcome_path(root))
        print(f"last review: {last}" if last else "no review has finished on this clone", file=sys.stderr)
        return 1
    else:
        print(fp)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
