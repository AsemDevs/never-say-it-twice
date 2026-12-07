"""When a rule ends (DECISIONS §9) and proof from the code (§10). Job 2's checks, for the SessionStart hook and for
PostToolUse after an Edit or Write of an anchored file. Nothing here writes: each check returns a decision, and the
caller retires a rule through job 4's retire path, moves an anchor, or shows an ask line.

A wrong retire is worse than a late one, so every check has a third answer, "can't tell", which never ends a rule:
git missing or slow, not a repository, a path outside the project, a redacted value, a walk cut short.

`until` conditions come from a fixed list: `date:YYYY-MM-DD`, `branch-merged:<name>`, `branch-gone:<name>`,
`path-exists:<p>`, `path-gone:<p>`. Anything else is asked about, and so is a branch that looks merged: a
`branch-merged:` rule never ends on its own. Git runs locally and read-only, never fetching (§18), so a merge that
exists only on the remote goes unnoticed until it's pulled.

An anchor is `path::literal` or a bare path (§10), stored scrubbed (scrub.scrub_anchor). The literal is searched by
exact string in the project's code: never in `.claude/` (the kept rule and state.json name the literal), docs,
secret files (§15), symlinks, or folders of installed or generated packages.
"""

import datetime
import os
import re
import subprocess
import time

from . import scrub

GIT_TIMEOUT = 2.0  # seconds per git call; the hook has 10 in all
BUDGET = 5.0  # seconds for one review's git calls, walk and reads; the hook has 10 in all
MAX_FILES = 20000
MAX_READ = 8 * 1024 * 1024  # a bigger file can't be searched, so "gone" can't be told
MIN_LITERAL = 3

_UNTIL = re.compile(r"(?i)^\s*(date|branch-merged|branch-gone|path-exists|path-gone)\s*:\s*(\S+)\s*$")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
# A local branch name git would accept, kept narrow: never an option, never a range or a reflog form.
_BRANCH = re.compile(r"[A-Za-z0-9._/-]{1,200}")
_SKIP_DIRS = {".git", ".hg", ".svn", ".claude", "node_modules", "__pycache__", ".venv", "venv", ".tox", ".mypy_cache"}
_SKIP_DIRS |= {".pytest_cache", ".ruff_cache"}
_DOCS = (".md", ".mdx", ".markdown", ".rst", ".adoc")
_RID = re.compile(r"r([1-9]\d{0,8})")


def parse_until(until):
    """(kind, value) for a condition on the fixed list, or None for anything else (asked about)."""
    m = _UNTIL.match(until or "")
    return (m.group(1).lower(), m.group(2)) if m else None


def _flat(text):
    """One line, unable to open or close an HTML comment, scrubbed (§15): for text that reaches Claude."""
    text = " ".join(scrub.scrub(text or "").split())
    while "<!--" in text or "-->" in text:
        text = text.replace("<!--", "<!-").replace("-->", "->")
    return text


def ask_line(rid, what, text=None):
    """The SessionStart line for a rule whose end the plugin can't check (§9), with the rule's text when given: rule
    ids are hidden when rule files load (§8), so this line is how Claude learns which id to end."""
    rule = f"rule {rid} ({_flat(text)})" if text else rid
    return f'{rule} lasts until {_flat(what)}; if that happened, end it with <nsit end="{rid}"></nsit>'


def safe_path(root, rel):
    """`rel` normalised (no `./`, no trailing `/`), or None when it isn't a plain path inside the project: empty,
    absolute, `~`, `..`, a redacted value, or reaching outside through a symlink."""
    if not isinstance(rel, str) or not rel.strip() or scrub.REDACTED in rel or "\x00" in rel or "\n" in rel:
        return None
    rel = rel.strip()
    if rel.startswith(("/", "~", "\\")) or ".." in rel.replace("\\", "/").split("/"):
        return None
    while rel.startswith("./"):
        rel = rel[2:]
    rel = rel.rstrip("/")
    if not rel or _flat(rel) != rel:  # a path is written into rule files and context as it is
        return None
    top = os.path.realpath(root)
    full = os.path.realpath(os.path.join(root, rel))
    if full != top and not full.startswith(top + os.sep):
        return None
    return rel


def _git_env():
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
    for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX"):
        env.pop(k, None)
    return env


def _git(root, *args, deadline=None):
    """(exit code, stdout) of a local, read-only git command, or None when git can't run (not installed, slower than
    GIT_TIMEOUT, or past `deadline`, a time.monotonic() value shared by one review): the caller answers "can't
    tell"."""
    timeout = GIT_TIMEOUT if deadline is None else min(GIT_TIMEOUT, deadline - time.monotonic())
    if timeout <= 0:
        return None
    try:
        p = subprocess.run(
            ["git", "-C", root, "-c", "core.fsmonitor=false", *args],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            errors="replace",  # a Latin-1 config or ref name raised in the decode, and the hook kept nothing
            timeout=timeout,
            env=_git_env(),
            check=False,  # the exit code is the answer (`merge-base --is-ancestor` exits 1 for "no")
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.returncode, p.stdout.strip()


def user_name(root):
    """The project's git user name (`git config user.name`, as a commit there would take it), for a rule's source
    line; None when there is none or git can't run."""
    out = _git(root, "config", "--get", "user.name")
    return out[1] if out and out[0] == 0 and out[1] else None


def _commit(root, ref, deadline):
    """The commit `ref` names, or None."""
    out = _git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}", deadline=deadline)
    return out[1] if out and out[0] == 0 and out[1] else None


def _branch_refs(root, name, deadline):
    """The refs of branch `name`, sorted: local first, then a remote-tracking ref named in full (`origin/x` as
    `refs/remotes/origin/x`), then each remote's copy (`refs/remotes/<remote>/<name>`). None when git can't run."""
    out = _git(root, "for-each-ref", "--format=%(refname)", "refs/heads/", "refs/remotes/", deadline=deadline)
    if out is None or out[0] != 0:
        return None
    refs = out[1].splitlines()
    local = [r for r in refs if r == "refs/heads/" + name]
    full = [r for r in refs if r == "refs/remotes/" + name]
    remote = sorted(
        r for r in refs if r.startswith("refs/remotes/") and r.count("/") >= 3 and r.split("/", 3)[3] == name
    )
    return local + full + remote


def _is_repo(root, deadline):
    out = _git(root, "rev-parse", "--is-inside-work-tree", deadline=deadline)
    if out is None:
        return False, "git can't run in time"
    return out == (0, "true"), "not a git repository"


def _merged(root, tip, targets, deadline):
    """True when `tip` came into one of `targets` through a merge commit: an ancestor of it, and on no target's
    first-parent line. A branch with no commits of its own (its tip is a commit of main's own line, even when
    another branch merged main in), a branch stacked under HEAD, and a fast-forward or rebase merge all sit on such
    a line, and read as not merged (a late retire beats a wrong one). None when git can't tell."""
    line = set()
    for target in targets:
        out = _git(root, "rev-list", "--first-parent", target, deadline=deadline)
        if out is None or out[0] != 0:
            return None
        line.update(out[1].splitlines())
    if tip in line:
        return False
    for target in targets:
        out = _git(root, "merge-base", "--is-ancestor", tip, target, deadline=deadline)
        if out is None or out[0] not in (0, 1):
            return None
        if out[0] == 0:
            return True
    return False


def _branch(root, kind, name, until, deadline):
    usable, why = _is_repo(root, deadline)
    if not usable:
        return "unknown", f"{why}, so {until} can't be checked"
    refs = _branch_refs(root, name, deadline)
    if refs is None:
        return "unknown", f"git can't list branches in time, so {until} can't be checked"
    if kind == "branch-gone":
        return ("not met", None) if refs else ("met", f"branch `{name}` is gone")
    tip = _commit(root, refs[0], deadline) if refs else None
    if tip is None:
        return "ask", f"branch `{name}` is merged (it is no longer here, so the plugin can't tell)"
    # merged into what's checked out, or into a local main or master
    targets = [_commit(root, t, deadline) for t in ("HEAD", "refs/heads/main", "refs/heads/master")]
    merged = _merged(root, tip, list(dict.fromkeys(t for t in targets if t)), deadline)
    if merged is None:
        return "unknown", f"git can't compare commits in time, so {until} can't be checked"
    # Never "met": history can't tell a branch merged into main from one merged into a branch that isn't in main
    # yet, so a merge that shows is asked about, and only the person ends the rule (the person's call, "yes A").
    return ("ask", f"branch `{name}` is merged (it looks merged now)") if merged else ("not met", None)


def check_until(root, until, today, deadline=None):
    """("met", reason) | ("not met", None) | ("ask", what it lasts until) | ("unknown", why it can't be told).
    `today` is YYYY-MM-DD; `deadline` a time.monotonic() value that git calls share. A condition off the fixed list,
    or on it but unusable (no such date, an unsafe path or branch name, a redacted value), is asked about."""
    parsed = parse_until(until)
    if parsed is None or scrub.REDACTED in (until or ""):
        return "ask", until
    kind, value = parsed
    if kind == "date":
        try:
            end = datetime.date.fromisoformat(value) if _DATE.fullmatch(value) else None
        except ValueError:
            end = None
        if end is None:
            return "ask", until
        return ("met", f"its end date {value} has come") if today >= end.isoformat() else ("not met", None)
    if kind.startswith("path-"):
        rel = safe_path(root, value)
        if rel is None:
            return "ask", until
        there = os.path.lexists(os.path.join(root, rel))
        if kind == "path-exists":
            return ("met", f"`{rel}` exists now") if there else ("not met", None)
        return ("met", f"`{rel}` is gone") if not there else ("not met", None)
    if not _BRANCH.fullmatch(value) or value.startswith(("-", "/")) or ".." in value or "//" in value:
        return "ask", until
    return _branch(root, kind, value.rstrip("/"), f"{kind}:{value}", deadline)


class Files:
    """The project's files and folders, walked once per review in path order, lazily. `complete` is False when the
    walk stopped early (out of time, or more than `max_files`): then nothing can be called gone."""

    def __init__(self, root, deadline=None, max_files=MAX_FILES):
        self.root = root
        self.deadline = time.monotonic() + BUDGET if deadline is None else deadline
        self.max_files = max_files
        self._paths = None
        self.complete = True

    def late(self):
        return time.monotonic() > self.deadline

    def paths(self):
        """[(rel path, is a folder)] in path order. Symlinks are skipped, never followed."""
        if self._paths is None:
            self._paths = []
            self._walk("")
            self._paths.sort()
        return self._paths

    def _walk(self, rel):
        if self.late() or len(self._paths) > self.max_files:
            self.complete = False
            return
        try:
            entries = sorted(os.scandir(os.path.join(self.root, rel) if rel else self.root), key=lambda e: e.name)
        except OSError:
            self.complete = False
            return
        for e in entries:
            if e.is_symlink():
                continue
            path = rel + "/" + e.name if rel else e.name
            if e.is_dir():
                if e.name in _SKIP_DIRS and not (e.name == ".claude" and not rel):  # `.claude/`: walked, kept apart
                    continue
                self._paths.append((path, True))
                self._walk(path)
            elif e.is_file():
                self._paths.append((path, False))
            if not self.complete:
                return

    def files(self):
        """Every file outside `.claude/`, in path order, or None when the walk stopped early."""
        paths = self.paths()
        return [p for p, folder in paths if not folder and not _in_claude_dir(p)] if self.complete else None

    def named(self, name, claude_dir=False):
        """Paths whose last part is `name`, in path order. Paths under `.claude/` only with `claude_dir`: a file
        a hand-written line names can live there (an agent, a command), an anchor's code can't."""
        return [p for p, _ in self.paths() if p.rsplit("/", 1)[-1] == name and (claude_dir or not _in_claude_dir(p))]

    def holding(self, literal, skip):
        """Code files other than `skip` that hold `literal`, in path order, never under `.claude/` (the kept rule
        and state.json name the literal). Sets `complete` to False when a file can't be read in full or time runs
        out."""
        needle = literal.encode("utf-8")
        found = []
        for path, folder in self.paths():
            if folder or path == skip or _in_claude_dir(path) or path.lower().endswith(_DOCS):
                continue
            if scrub.is_secret_file(path):
                continue
            if self.late():
                self.complete = False
                break
            full = os.path.join(self.root, path)
            try:
                if os.path.getsize(full) > MAX_READ:
                    self.complete = False
                    continue
                with open(full, "rb") as f:
                    if needle in f.read():
                        found.append(path)
            except OSError:
                self.complete = False
        return found


def _in_claude_dir(path):
    return path == ".claude" or path.startswith(".claude/")


def _holds(root, rel, literal):
    """True when the file at `rel` (inside the project, checked) holds `literal`; None when it can't be read."""
    full = os.path.join(root, rel)
    if not os.path.isfile(full) or os.path.islink(full):
        return False
    try:
        if os.path.getsize(full) > MAX_READ:
            return None
        with open(full, "rb") as f:
            return literal.encode("utf-8") in f.read()
    except OSError:
        return None


def check_anchor(root, anchor, files=None):
    """("found", path) | ("moved", new path) | ("gone", what is gone) | ("unknown", why). `files` is a Files index
    to share between anchors (one walk per review). With a literal: found in its own file, else moved to the first
    other code file holding it (path order; the literal proves the rule still applies wherever it is), else gone. A
    bare path: there, else moved to the one file or folder of the same name (several: can't tell), else gone. A path
    or literal that can't be written into a rule file and context as it is (§15, an HTML comment) can't tell."""
    if not isinstance(anchor, str) or not anchor.strip():
        return "unknown", "no anchor"
    path, sep, literal = anchor.partition("::")
    rel = safe_path(root, path)
    if rel is None:
        return "unknown", "the anchor's path isn't a path inside the project"
    if sep and (len(literal.strip()) < MIN_LITERAL or scrub.REDACTED in literal or _flat(literal) != literal):
        return "unknown", "the anchor's text can't be searched for"
    if sep and scrub.is_secret_file(rel):  # §15: a secret file is never read, so its text can't be looked for
        return "unknown", "the anchor's file holds secrets, so its text isn't searched for"
    files = files or Files(root)
    if not sep:
        if os.path.lexists(os.path.join(root, rel)):
            return "found", rel
        elsewhere = files.named(rel.rsplit("/", 1)[-1])
        if len(elsewhere) == 1 and _flat(elsewhere[0]) == elsewhere[0]:
            return "moved", elsewhere[0]
        if elsewhere:  # several namesakes (`__init__.py`): which one it became can't be told
            return "unknown", f"several files are named like `{_flat(rel)}`"
        return ("gone", rel) if files.complete else ("unknown", "the project couldn't be searched in full")
    own = _holds(root, rel, literal)
    if own:
        return "found", rel
    elsewhere = files.holding(literal, rel)
    if elsewhere:
        if _flat(elsewhere[0]) != elsewhere[0]:
            return "unknown", "the anchor's text is in a file whose name can't be written into a rule"
        return "moved", elsewhere[0]
    if own is None or not files.complete:
        return "unknown", "the project couldn't be searched in full"
    return "gone", literal


def moved_anchor(anchor, new_path):
    """The anchor with its path swapped for `new_path`."""
    _, sep, literal = anchor.partition("::")
    return new_path + sep + literal


def anchored_at(rules, rel):
    """Ids of state.json's rules whose anchor is on the file `rel`, for the PostToolUse re-check after an Edit or
    Write of it (§10)."""
    out = []
    for rid, entry in sorted(rules.items(), key=lambda kv: _order(kv[0])):
        anchor = entry.get("anchor") if isinstance(entry, dict) else None
        if isinstance(anchor, str):
            path = anchor.partition("::")[0].strip()
            while path.startswith("./"):
                path = path[2:]
            if path.rstrip("/") == rel:
                out.append(rid)
    return out


def _order(rid):
    m = _RID.fullmatch(rid) if isinstance(rid, str) else None
    return int(m.group(1)) if m else 0


def review(root, rules, today, files=None, deadline=None):
    """One decision per rule in state.json's `rules` that needs one, in id order:
    {"id", "action": "retire", "reason"} | {"id", "action": "move", "path", "anchor"} | {"id", "action": "ask",
    "line"} | {"id", "action": "unchecked", "reason"}. A rule whose `until` is met retires and its anchor isn't
    checked. Entries that aren't rules (a bad id, not an object) are skipped. Git calls, the walk and the reads
    share one `deadline` (a time.monotonic() value, BUDGET from now by default): past it, a check can't tell."""
    deadline = time.monotonic() + BUDGET if deadline is None else deadline
    files = files or Files(root, deadline)
    out = []
    for rid in sorted((r for r in rules if _RID.fullmatch(str(r))), key=_order):
        entry = rules[rid]
        if not isinstance(entry, dict):
            continue
        until, anchor = entry.get("until"), entry.get("anchor")
        if isinstance(until, str) and until.strip():
            status, detail = check_until(root, until, today, deadline)
            if status == "met":
                out.append({"id": rid, "action": "retire", "reason": detail})
                continue
            if status == "ask":
                out.append({"id": rid, "action": "ask", "until": detail, "line": ask_line(rid, detail)})
            elif status == "unknown":
                out.append({"id": rid, "action": "unchecked", "reason": detail})
        if isinstance(anchor, str) and anchor.strip():
            status, detail = check_anchor(root, anchor, files)
            if status == "gone":
                out.append({"id": rid, "action": "retire", "reason": f"`{_flat(detail)}` no longer in code"})
            elif status == "moved":
                out.append({"id": rid, "action": "move", "path": detail, "anchor": moved_anchor(anchor, detail)})
            elif status == "unknown":
                out.append({"id": rid, "action": "unchecked", "reason": detail})
    return out
