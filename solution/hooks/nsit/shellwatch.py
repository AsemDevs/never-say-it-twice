"""A shell write into a guarded folder (job 6; the person's call, 8 Dec: "check what changed in the blocked folder
after the shell call and tell claude right then"). Reading a command for the files it writes failed five reviews,
so the command is never read for its targets: before a Bash call the files under each path guard are listed (size,
modification and status-change times, with digests standing for their names on disk), and after it they are listed
again and compared. A check guard (job 5, `check="print("`) is broken only by an edit that adds its text, which a
listing can't see, so it isn't watched.

Every write there is told, a tool's too (`prisma migrate dev`): Claude is told what changed and asked to undo only
what it wrote by hand, and to leave generated files, since a generated file must not be deleted (the person, 8 Dec:
"don't tell claude to undo blindly"). A tool the rule names (`allow`) was dropped after its last fix check (the
person's call, 8 Dec: "if its check finds anything, send the shell check without allow")."""

from __future__ import annotations

import hashlib
import os
import re
import time

from . import expiry, guards, scrub

# Seconds for one listing. PreToolUse and PostToolUse each list once, inside the hook's 10 s. Over it, the check is
# skipped and the log says so (the person's call, 8 Dec, for the project walk: "if the time budget is ever hit, the
# log should say the check was skipped").
BUDGET = 2.0
MAX_NAMED = 10  # files named per kind of change; the rest are counted
_WILD = re.compile(r"[*?\[\]{}]")


def _base(glob):
    """The folder a glob can only match inside: its leading parts with no wildcard ("" for `**/*.sql`)."""
    parts = []
    for part in glob.split("/"):
        if _WILD.search(part):
            break
        parts.append(part)
    return "/".join(parts)


def _stamp(st):
    # size, modification and status-change times: a write that keeps the size and resets the modification time
    # (`cp -p`, `touch -r`) still moves the status-change time (review, 8 Dec)
    return [st.st_size, st.st_mtime_ns, st.st_ctime_ns]


def listing(root, globs, budget):
    """({project-relative path: stamp} for the files and symlinks matching any of `globs`, complete). Each glob's
    own folder is walked; a glob with none walks the project, skipping the folders the project walk skips, while
    another glob's own folder is still walked (review, 8 Dec). Symlinks are listed, never followed. `complete` is
    False when the time ran out or a folder couldn't be read."""
    deadline = time.monotonic() + budget
    found, complete = {}, True
    # braces are expanded first, so `{.github/workflows,.claude}/**` walks both folders, and a folder the project walk
    # skips is walked when a glob names it (`**/node_modules/**`; slice 3's landing review, 8 Dec)
    alternatives = [a for g in globs for a in guards._expand_braces(g)]
    named = {part for a in alternatives for part in a.split("/")}
    for base in sorted({_base(a) for a in alternatives}):
        full = os.path.join(root, base) if base else root
        # a guard's own folder or file may be a link (`prisma/migrations -> ../shared/migrations`): the guard means
        # what it points at, so a folder is walked through it and a file's target is stamped (fix check, 8 Dec)
        if base and not os.path.isdir(full) and os.path.lexists(full):
            if any(guards.glob_match(g, base) for g in globs):
                found[base] = _stamp(os.stat(full) if os.path.exists(full) else os.lstat(full))
            continue
        stack = [base]
        while stack:
            if time.monotonic() > deadline:
                return found, False
            rel = stack.pop()
            try:
                entries = list(os.scandir(os.path.join(root, rel) if rel else root))
            except FileNotFoundError:
                continue  # the folder isn't there (yet): nothing in it
            except OSError:
                complete = False
                continue
            for e in entries:
                path = rel + "/" + e.name if rel else e.name
                if e.is_dir(follow_symlinks=False):
                    if not base and e.name in expiry._SKIP_DIRS and e.name not in named:
                        continue
                    stack.append(path)
                elif any(guards.glob_match(g, path) for g in globs):
                    try:
                        found[path] = _stamp(e.stat(follow_symlinks=False))
                    except OSError:
                        complete = False
    return found, complete


def digest(path):
    """A path as it is written to disk before the call: a digest, never the name, which may hold a secret (review,
    8 Dec: DECISIONS says what the scrubber would change is never written)."""
    return hashlib.sha256(path.encode("utf-8", "surrogateescape")).hexdigest()[:32]


def digests(found, glob):
    """{digest: stamp} for the listed paths under `glob`."""
    return {digest(p): v for p, v in found.items() if guards.glob_match(glob, p)}


def changes(before, after, glob):
    """(added, changed, removed) under `glob`: `before` is digests(…) from before the call, `after` a listing.
    Added and changed are paths in path order; removed is a count, since only digests of its names were kept."""
    a = {p: v for p, v in after.items() if guards.glob_match(glob, p)}
    seen = {digest(p): p for p in a}
    added = sorted(p for d, p in seen.items() if d not in before)
    changed = sorted(p for d, p in seen.items() if d in before and list(a[p]) != list(before[d]))
    removed = sum(1 for d in before if d not in seen)
    return added, changed, removed


def _named(paths):
    shown = ", ".join("`" + scrub.scrub(p, bare=False) + "`" for p in paths[:MAX_NAMED])
    more = len(paths) - MAX_NAMED
    return shown + (f" and {more} more" if more > 0 else "")


def told(rid, rule, added, changed, removed):
    """The line Claude reads right after the call."""
    what = [f"{kind} {_named(paths)}" for kind, paths in (("added", added), ("changed", changed)) if paths]
    if removed:
        what.append(f"removed {removed} file" + ("s" if removed > 1 else ""))
    what = "; ".join(what)
    why = f" (why: {rule['why']})" if rule.get("why") else ""
    # the same override line as the file tools' deny (the person, 8 Dec: "the message after a shell write should hold
    # the same line"): undone now, the write goes through once the person types it
    return (
        f"never-say-it-twice: that command changed files rule {rid} guards (kept in {rule['file']}: {rule['text']}"
        f"{why}): {what}. If you wrote them yourself through the shell (cat, echo, cp, a script you wrote), that "
        f"breaks the rule: undo exactly those changes. If a tool generated them (a migration or code generator), leave "
        f"them and tell the person which tool did. {guards.override(rid)}"
    )
