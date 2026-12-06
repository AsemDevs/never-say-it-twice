"""The reviewer's side of the commit gate (DECISIONS, Repo setup): no commit before a passed review, no edits during one.

  review_marker.py start    SubagentStart for `reviewer`: mark a review running, with the tree it starts on
  review_marker.py verdict  run by the reviewer itself, as its last Bash call, only when nothing is open: records
                            "nothing open" for the tree as it is now (reviewer.md; its Bash guard allows exactly this)
  review_marker.py stop     SubagentStop for `reviewer`: drop its mark; if a verdict was written during this review,
                            the tree is the one it started on and no other review overlapped it, record the tree as
                            reviewed (pre-commit checks that stamp); otherwise remove any stamp, so the stamp is
                            always the last review's. Every outcome is written down; pre-commit prints it on refusal.
  review_marker.py clear    SessionStart (startup): drop every mark, so a reviewer that crashed can't block edits
  review_marker.py guard    PreToolUse on Edit/Write/MultiEdit/NotebookEdit: while a review runs, deny edits to
                            files in the fingerprinted tree (in the repo, not ignored, not .worklog/)

Why a verdict command: a reviewer ends its run on its hand-back tool call, and SubagentStop's
last_assistant_message then arrives empty, even with the report written as text before the call (seen 6 Dec).

The verdict file is shared and doesn't say which reviewer wrote it, so a review that starts while any other mark
exists, whatever its age, flags both marks as overlapped, and neither stamps; a review that overlapped none can.
Starts and stops take a lock in the git folder (flock), so two reviewers started in the same message still see
each other. A mark left by an interrupted reviewer refuses stamps until session start clears it: that fails safe.

A mark stops holding edits EXPIRY_S after its file was written, so a reviewer that died mid-session, or a mark that
can't be read, stops blocking work; expiry never lets a review stamp. Bash writes aren't gated: stop's tree compare
still refuses to stamp a tree that changed.
Every mode fails open with one line on stderr: a nudge that crashes must never block work, and a stamp that isn't
written makes pre-commit refuse, loudly. The main agent could run `verdict` by hand; it must not (DECISIONS, Repo setup).
"""

import collections
import contextlib
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time

import fingerprint

EXPIRY_S = 30 * 60
AGENT_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")
VERDICT = "nsit-review-verdict"
LOCK = "nsit-review-lock"


@contextlib.contextmanager
def locked(root):
    """One start, stop or clear at a time. The lock goes when the file closes, also when the process dies."""
    with open(fingerprint.git_file(root, LOCK), "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def marks_dir(root):
    return fingerprint.git_file(root, "nsit-review-running")


def mark_path(root, data):
    """The review's mark, by agent id. Without a usable id the name is unique, so it never overwrites another mark
    (and so never drops its overlap flag); its stop can't find it, so it can't stamp, and it waits for a clear."""
    agent = str(data.get("agent_id") or "")
    if not AGENT_ID.fullmatch(agent):
        agent = f"unknown-{os.getpid()}-{time.time()!r}"
    return os.path.join(marks_dir(root), agent)


def start(root, data):
    """Mark this review running, outside the lock's wait for the slow part. A git failure still leaves a mark, which
    names the failure: a parallel review is flagged, and this one can't stamp."""
    tree, failed = None, None
    try:
        tree = fingerprint.fingerprint(root)
    except subprocess.CalledProcessError as e:
        failed = e
    mine, d = mark_path(root, data), marks_dir(root)
    with locked(root):
        os.makedirs(d, exist_ok=True)
        others = [os.path.join(d, name) for name in sorted(os.listdir(d))]
        others = [path for path in others if path != mine]  # every other mark, expired or not
        for path in others:
            flag_overlap(path)
        with open(mine, "w") as f:
            if failed:
                json.dump({"start_failed": f"{type(failed).__name__}: {failed}"}, f)
            else:
                json.dump({"tree": tree, "overlap": bool(others)}, f)
    if failed:
        raise failed


def flag_overlap(path):
    """Flag another review's mark as overlapped, keeping its write time: that is its start and its edit hold."""
    mark, _ = read_record(path)
    if mark is None:  # an unusable mark can't stamp anyway
        return
    with open(path, "w") as f:
        json.dump({"tree": mark.tree, "overlap": True}, f)
    os.utime(path, (mark.written, mark.written))


def verdict(root):
    """The reviewer's "nothing open", for the tree as it is now."""
    tree = fingerprint.fingerprint(root)  # first, so a git failure leaves no empty verdict
    with open(fingerprint.git_file(root, VERDICT), "w") as f:
        json.dump({"tree": tree}, f)


# A mark or verdict file: the tree it names, when it was written, and (marks only) whether another review overlapped.
Record = collections.namedtuple("Record", "tree written overlap")


def read_record(path):
    """(Record, None) from a mark or verdict file, or (None, why it can't be used)."""
    try:
        with open(path) as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        return None, type(e).__name__
    if isinstance(data, dict) and isinstance(data.get("start_failed"), str):
        return None, f"git failed at its start: {data['start_failed']}"
    if not isinstance(data, dict) or not isinstance(data.get("tree"), str):
        return None, "not a mark"
    return Record(data["tree"], os.path.getmtime(path), data.get("overlap") is True), None


def judge(mark, verdict_file, tree_now):
    """Why this review can't stamp the tree id `tree_now`, or None."""
    begun, bad = read_record(mark)
    if begun is None:
        return f"its start mark can't be used ({bad})"
    if begun.overlap:
        return (
            "another review's mark existed while it ran (a parallel review, or a stuck mark from one that was "
            "interrupted, which a new session clears); run one on its own"
        )
    if not os.path.lexists(verdict_file):
        return "it didn't record a verdict: findings are open, or it ended without running the verdict command"
    said, bad = read_record(verdict_file)
    if said is None:
        return f"its verdict couldn't be read ({bad})"
    if said.written < begun.written:
        return "the only verdict is from an earlier review"
    if said.tree != begun.tree:
        return "its verdict was for a different tree"
    if begun.tree != tree_now:
        return "the tree changed while it ran"
    return None


def remove(*paths):
    for path in paths:
        if os.path.lexists(path):
            os.remove(path)


def stop(root, data):
    """None when the tree was recorded as reviewed, else why not. Either way the outcome is written down, and a
    review that doesn't stamp removes the stamp, so the stamp is always the last review's. A stop that fails
    removes its files without the lock, since taking the lock may be what failed; removing only ever refuses."""
    mark, verdict_file = mark_path(root, data), fingerprint.git_file(root, VERDICT)
    stamp = fingerprint.stamp_path(root, "reviewed")
    tree_now = "unknown"
    try:
        tree_now = fingerprint.fingerprint(root)
        with locked(root):
            why = judge(mark, verdict_file, tree_now)
            if why is None:
                fingerprint.record(root, "reviewed", tree_now)
            remove(mark, verdict_file, *([] if why is None else [stamp]))
    except (OSError, subprocess.CalledProcessError) as e:  # not swallowed: it becomes the outcome, and stderr
        why = f"stop failed ({type(e).__name__}: {e})"
        remove(mark, verdict_file, stamp)
    outcome = "tree recorded as reviewed" if why is None else f"not recorded: {why}"
    with open(fingerprint.review_outcome_path(root), "w") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M')} tree {tree_now[:12]}: {outcome}\n")
    return why


def clear(root):
    d = marks_dir(root)
    with locked(root):
        if os.path.isdir(d):
            shutil.rmtree(d)


def running(root, now):
    """{path: write time} of the marks still in force. A mark from the future (the clock moved back) has expired."""
    d = marks_dir(root)
    out = {}
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        path = os.path.join(d, name)
        written = os.path.getmtime(path)
        if 0 <= now - written < EXPIRY_S:
            out[path] = written
    return out


def in_tree(root, full):
    """Whether a path is part of the fingerprinted tree: inside the repo, not .worklog/, not ignored by git. Case
    matters, as it does for git's own paths."""
    rel = os.path.relpath(full, os.path.realpath(root))
    if rel == os.curdir or rel == os.pardir or rel.startswith(os.pardir + os.sep):
        return False
    if rel.replace(os.sep, "/").startswith(fingerprint.WORKLOG):
        return False
    ignored = subprocess.run(["git", "-C", root, "check-ignore", "-q", "--", rel], capture_output=True, check=False)
    if ignored.returncode not in (0, 1):
        raise RuntimeError(f"git check-ignore failed: {ignored.stderr.decode('utf-8', 'replace').strip()}")
    return ignored.returncode == 1


def guard(root, data, now):
    """A deny reason, or None."""
    ti = data.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path") or ""
    if not path:
        return None
    starts = running(root, now)
    if not starts or not in_tree(root, os.path.realpath(os.path.join(data.get("cwd") or root, path))):
        return None
    since = time.strftime("%H:%M", time.localtime(min(starts.values())))
    return (
        f"A reviewer is reading this tree (since {since}). Wait for its report before editing, so the review "
        f"and ./test see one fixed tree. Work-log entries and files outside the repo are fine. A stuck mark "
        f"clears at session start or after {EXPIRY_S // 60} minutes."
    )


def main(argv):
    mode = argv[0] if argv else ""
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    if mode == "verdict":  # run by the reviewer, not a hook: an error must show, so it isn't caught
        verdict(root)
        print("verdict recorded: nothing open")
        return 0
    try:
        data = json.load(sys.stdin) if mode in ("start", "stop", "guard") else {}
        if mode == "start":
            start(root, data)
        elif mode == "stop":
            why = stop(root, data)
            if why:
                print(f"review_marker: the tree wasn't recorded as reviewed: {why}", file=sys.stderr)
        elif mode == "clear":
            clear(root)
        elif mode == "guard":
            reason = guard(root, data, time.time())
            if reason:
                out = {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}
                json.dump({"hookSpecificOutput": out}, sys.stdout)
        else:
            print(f"review_marker: unknown mode {mode!r}", file=sys.stderr)
    except Exception as e:  # noqa: BLE001  fails open by design (docstring); the commit gate is the check
        print(f"review_marker {mode}: {type(e).__name__}: {e}; allowed", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
