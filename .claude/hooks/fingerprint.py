"""Fingerprint of the working tree, for "was ./test run after the last edit?".

The fingerprint is the git tree id of every tracked and untracked (non-ignored) file as it is on
disk, minus .worklog/ (the log is written after tests run and is never code). It doesn't change
when the same content gets committed, so a passing ./test still counts after the commit.

  python3 .claude/hooks/fingerprint.py           print the fingerprint
  python3 .claude/hooks/fingerprint.py --record  store it as the last tested state
  python3 .claude/hooks/fingerprint.py --check   exit 0 if unchanged since the last record, 1 if not
"""

import os
import shutil
import subprocess
import sys
import tempfile

EXCLUDE = ".worklog/"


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
        git(root, "rm", "-r", "--cached", "-q", "--ignore-unmatch", "--", EXCLUDE, env=env)
        return git(root, "write-tree", env=env)


def stamp_path(root):
    return os.path.join(git(root, "rev-parse", "--absolute-git-dir"), "nsit-tested")


def main(argv):
    root = git(os.getcwd(), "rev-parse", "--show-toplevel")
    fp = fingerprint(root)
    if "--record" in argv:
        with open(stamp_path(root), "w") as f:
            f.write(fp + "\n")
    elif "--check" in argv:
        try:
            with open(stamp_path(root)) as f:
                recorded = f.read().strip()
        except FileNotFoundError:
            recorded = ""
        return 0 if recorded == fp else 1
    else:
        print(fp)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
