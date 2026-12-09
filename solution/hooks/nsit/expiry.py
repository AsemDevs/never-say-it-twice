"""When a rule ends, and proof from the code (DECISIONS, both sections): checks for the SessionStart hook and for
PostToolUse after an Edit or Write of an anchored file. Nothing here writes: each check returns a decision, and the
caller retires a rule through the retire path, moves an anchor, or shows an ask line.

A wrong retire is worse than a late one, so every check has a third answer, "can't tell", which never ends a rule:
git missing or slow, not a repository, a path outside the project, a redacted value, a walk cut short.

`until` conditions come from a fixed list: `date:YYYY-MM-DD`, `branch-merged:<name>`, `branch-gone:<name>`,
`path-exists:<p>`, `path-gone:<p>`. Anything else is asked about. A `branch-merged:` rule ends when main holds a
commit only the branch reached (observe_branch records it), and is asked about when that can't be told. Git runs
locally and read-only, never fetching (DECISIONS, Model calls and network), so a merge that exists only on the
remote goes unnoticed until it's pulled.

An anchor is `path::literal` or a bare path, stored scrubbed (scrub.scrub_anchor). The literal is searched by
exact string in the project's code: never in `.claude/` (the kept rule and state.json name the literal), docs,
secret files, symlinks, or folders of installed or generated packages.
"""

import datetime
import os
import re
import subprocess
import time

from . import scrub

GIT_TIMEOUT = 2.0  # seconds per git call; the hook has 10 in all
BUDGET = 5.0  # seconds for one review's git calls, walk and reads; the hook has 10 in all. The walk's only limit.
MAX_READ = 8 * 1024 * 1024  # a bigger file can't be searched, so "gone" can't be told
MIN_LITERAL = 3

_UNTIL = re.compile(r"(?i)^\s*(date|branch-merged|branch-gone|path-exists|path-gone)\s*:\s*(\S+)\s*$")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
# A local branch name git would accept, kept narrow: never an option, never a range or a reflog form.
_BRANCH = re.compile(r"[A-Za-z0-9._/-]{1,200}")
_SHA = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")  # a SHA-1 or SHA-256 commit id
_SKIP_DIRS = {".git", ".hg", ".svn", ".claude", "node_modules", "__pycache__", ".venv", "venv", ".tox", ".mypy_cache"}
_SKIP_DIRS |= {".pytest_cache", ".ruff_cache"}
# Build output and vendored code, as the project's top-level folders: a stale bundle or a copied library still holds
# a name the code no longer has, so the search for where an anchor moved never looks inside them. Not below the top,
# where a folder of that name can be a source package: there, a folder git ignores is skipped instead (Files.skipped)
BUILD_DIRS = frozenset({"dist", "build", "target", ".next", "vendor", "coverage"})
_DOCS = (".md", ".mdx", ".markdown", ".rst", ".adoc")
_RID = re.compile(r"r([1-9]\d{0,8})")


def parse_until(until):
    """(kind, value) for a condition on the fixed list, or None for anything else (asked about)."""
    m = _UNTIL.match(until or "")
    return (m.group(1).lower(), m.group(2)) if m else None


def _flat(text):
    """One line, unable to open or close an HTML comment, scrubbed: for text that reaches Claude."""
    text = " ".join(scrub.scrub(text or "").split())
    while "<!--" in text or "-->" in text:
        text = text.replace("<!--", "<!-").replace("-->", "->")
    return text


def ask_line(rid, what, text=None):
    """The SessionStart line for a rule whose end the plugin can't check, with the rule's text when given: rule
    ids are hidden when rule files load, so this line is how Claude learns which id to end."""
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
    """The environment of every plugin git call: no optional locks, no prompt, and no fetch. In a partial clone git
    fetches a missing object from the remote on demand; GIT_NO_LAZY_FETCH (git 2.44 and later) makes it fail
    instead, and the caller reads "can't tell". Older git ignores it, so the calls that read old trees and blobs
    are also skipped in a partial clone (handwritten._renames)."""
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1")
    for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX"):
        env.pop(k, None)
    return env


def partial_clone(root, deadline=None):
    """True when the repository is a partial clone (a promisor remote, or `extensions.partialClone`), or when git
    can't tell in time. Such a clone may hold old commits, trees and blobs only on the remote, and a git older than
    2.44 fetches a missing one whatever GIT_NO_LAZY_FETCH says: the plugin never fetches (DECISIONS §18), so a
    caller that would read one doesn't there."""
    out = _git(root, "config", "--get-regexp", r"^(extensions\.partialclone|remote\..*\.promisor)$", deadline=deadline)
    return out is None or out[0] != 1  # 1: no such key; 0: found; anything else: can't tell


def _git(root, *args, deadline=None, given=None):
    """(exit code, stdout) of a local, read-only git command, or None when git can't run (not installed, slower than
    GIT_TIMEOUT, or past `deadline`, a time.monotonic() value shared by one review): the caller answers "can't
    tell". `given` is text for its stdin (`rev-list --stdin`), else it reads nothing."""
    timeout = GIT_TIMEOUT if deadline is None else min(GIT_TIMEOUT, deadline - time.monotonic())
    if timeout <= 0:
        return None
    feed = {"stdin": subprocess.DEVNULL} if given is None else {"input": given}
    try:
        p = subprocess.run(
            ["git", "-C", root, "-c", "core.fsmonitor=false", *args],
            **feed,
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


def _main_targets(root, name, deadline):
    """The commits of main (_main_refs), without their branch names."""
    found = _main_refs(root, name, deadline)
    return None if found is None else [sha for sha, _ in found]


def _main_refs(root, name, deadline):
    """[(commit, branch name)] of main: local and remote-tracking `main` and `master`, and each remote's default
    branch (its `HEAD`), never the branch `name` itself and never what's checked out (a branch stacked on another
    isn't in main). The name is the branch's own, without its remote (`master` for `origin/master`), so the reason
    says the real branch. [] when there is none; None when git can't tell."""
    out = _git(root, "for-each-ref", "--format=%(refname)%00%(symref)%00%(objectname)", "refs/heads/",
               "refs/remotes/", deadline=deadline)  # fmt: skip
    if out is None or out[0] != 0:
        return None
    rows = [line.split("\0") for line in out[1].splitlines()]
    names = {"main", "master"}
    for ref, sym, _ in (r for r in rows if len(r) == 3):
        remote = ref[len("refs/remotes/") : -len("/HEAD")] if ref.startswith("refs/remotes/") else ""
        if remote and ref.endswith("/HEAD") and sym.startswith(f"refs/remotes/{remote}/"):
            names.add(sym[len(f"refs/remotes/{remote}/") :])
    names.discard(name)
    targets = []
    for ref, _, sha in (r for r in rows if len(r) == 3):
        branch = ref[len("refs/heads/") :] if ref.startswith("refs/heads/") else None
        if branch is None and ref.startswith("refs/remotes/") and ref.count("/") >= 3:
            branch = ref.split("/", 3)[3]
        seen = any(sha == s for s, _ in targets)
        if branch in names and not ref.endswith("/HEAD") and _SHA.fullmatch(sha) and not seen:
            # the name reaches Claude in the reason: only a plain branch name, else a neutral one
            plain = _BRANCH.fullmatch(branch) and _flat(branch) == branch
            targets.append((sha, branch if plain else "the main branch"))
    return targets


def _merged_into(root, commit, targets, deadline):
    """The name of the first of `targets` ((commit, name), _main_refs) whose history holds `commit`; False when
    none does; None when git can't tell."""
    for sha, branch in targets:
        found = _in_any(root, commit, [sha], deadline)
        if found is None:
            return None
        if found:
            return branch
    return False


def _in_any(root, commit, targets, deadline):
    """True when `commit` is in one of `targets`' history; None when git can't tell."""
    for target in targets:
        out = _git(root, "merge-base", "--is-ancestor", commit, target, deadline=deadline)
        if out is None or out[0] not in (0, 1):
            return None
        if out[0] == 0:
            return True
    return False


def _own_commit(root, name, tip, deadline):
    """A commit, not a merge, that only branch `name` reaches from `tip`: proof it has work of its own. Its own refs
    are exactly `_branch_refs`' (a glob such as `*/name` would also take a teammate's `origin/alice/name`);
    every other branch and remote-tracking ref is left out by name. A catch-up merge of main isn't work of its own.
    None when there is none, or git can't tell. The lower branch of a stack has none (the branch above
    reaches its commits too), nor has one cut from another branch with no commits."""
    own = _branch_refs(root, name, deadline)
    out = _git(root, "for-each-ref", "--format=%(refname)", "refs/heads/", "refs/remotes/", deadline=deadline)
    if own is None or out is None or out[0] != 0:
        return None
    others = [r for r in out[1].splitlines() if r not in own and not r.endswith("/HEAD")]
    given = tip + "\n" + "".join(f"^{r}\n" for r in others)
    out = _git(root, "rev-list", "-n", "1", "--no-merges", "--stdin", deadline=deadline, given=given)
    return out[1] if out and out[0] == 0 and _SHA.fullmatch(out[1]) else None


def branch_record(record):
    """A rule's branch record as kept in state.json, or None when it isn't one: {"seen": the tip first seen,
    "proof": a commit only the branch reached (_own_commit) or None, "outside": whether its tip was ever seen
    outside main}."""
    if not isinstance(record, dict) or set(record) != {"seen", "proof", "outside"}:
        return None
    seen, proof, outside = record["seen"], record["proof"], record["outside"]
    if not (isinstance(seen, str) and _SHA.fullmatch(seen)) or not isinstance(outside, bool):
        return None
    if proof is not None and not (isinstance(proof, str) and _SHA.fullmatch(proof)):
        return None
    return dict(record)


def merged_branch(until):
    """The branch name of a usable `branch-merged:` condition, else None."""
    parsed = parse_until(until)
    if parsed is None or parsed[0] != "branch-merged" or scrub.REDACTED in until:
        return None
    value = parsed[1]
    if not _BRANCH.fullmatch(value) or value.startswith(("-", "/")) or ".." in value or "//" in value:
        return None
    return value.rstrip("/")


def observe_branch(root, name, record, deadline=None, new=False):
    """Branch `name`'s record (branch_record) brought up to date: while its tip is outside main, marked so, with its
    latest own commit as proof: a branch with no commits of its own never counts. A
    record is started when there is none: always while the tip is outside main, and with the tip already in main
    only when `new` (the rule was kept this turn, so a branch already in main has no work of its own yet). Started
    later, such a tip could be a fresh branch or one merged unseen, and no record keeps that an ask. The record as
    it was when there is no main, the branch isn't here, or git can't tell."""
    record = branch_record(record)
    if not _is_repo(root, deadline)[0]:
        return record
    refs = _branch_refs(root, name, deadline)
    tip = _commit(root, refs[0], deadline) if refs else None
    targets = _main_targets(root, name, deadline) if tip else None
    inside = _in_any(root, tip, targets, deadline) if targets else None
    if inside is None:
        return record
    if inside:
        return record or ({"seen": tip, "proof": None, "outside": False} if new else None)
    own = _own_commit(root, name, tip, deadline)
    start = record or {"seen": tip, "proof": None, "outside": False}
    return dict(start, outside=True, proof=own or start["proof"])


def _branch(root, kind, name, until, deadline, record=None):
    usable, why = _is_repo(root, deadline)
    if not usable:
        return "unknown", f"{why}, so {until} can't be checked"
    refs = _branch_refs(root, name, deadline)
    if refs is None:
        return "unknown", f"git can't list branches in time, so {until} can't be checked"
    if kind == "branch-gone":
        return ("not met", None) if refs else ("met", f"branch `{name}` is gone")
    # Ends by itself when main holds the branch's own work, by a fast-forward or a merge commit; asked about only
    # when the plugin can't tell.
    late = f"git can't compare commits in time, so {until} can't be checked"
    main_refs = _main_refs(root, name, deadline)
    if main_refs is None:
        return "unknown", late
    targets = [sha for sha, _ in main_refs]
    mains = " or ".join(dict.fromkeys(branch for _, branch in main_refs))
    if not targets:
        return "ask", f"branch `{name}` is merged (there is no main or master here to check)"
    tip = _commit(root, refs[0], deadline) if refs else None
    inside = _in_any(root, tip, targets, deadline) if tip else True
    if inside is None:
        return "unknown", late
    if not inside:
        return "not met", None
    record = branch_record(record)
    proof = record["proof"] if record else None
    if proof and partial_clone(root, deadline):
        # looking for it could fetch it from the remote on a git older than 2.44: read as missing, so the rule asks
        # (for a proof the clone lacks, git 2.44 and later answer the same once the fetch is refused)
        proof = None
    if proof:  # a proof commit this clone lacks (a shared state.json, or pruned after `branch -D`) isn't in main
        have = _git(root, "cat-file", "-e", proof + "^{commit}", deadline=deadline)
        if have is None:
            return "unknown", late
        proof = proof if have[0] == 0 else None
    landed = _merged_into(root, proof, main_refs, deadline) if proof else False
    if landed is None:
        return "unknown", late
    if landed:
        return "met", f"branch `{name}` is merged into {landed}"
    if record and proof is None and not record["outside"] and tip == record["seen"]:
        return "not met", None  # never had work of its own: a fresh branch main has moved past
    return "ask", f"branch `{name}` is merged into {mains} (the plugin can't tell)"


def check_until(root, until, today, deadline=None, record=None):
    """("met", reason) | ("not met", None) | ("ask", what it lasts until) | ("unknown", why it can't be told).
    `today` is YYYY-MM-DD; `deadline` a time.monotonic() value that git calls share; `record` the rule's branch
    record (observe_branch). A condition off the fixed list, or on it but unusable (no such date, an unsafe path or
    branch name, a redacted value), is asked about."""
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
    return _branch(root, kind, value.rstrip("/"), f"{kind}:{value}", deadline, record)


class Files:
    """The project's files and folders, walked once per review in path order, lazily. `complete` is False when the
    walk stopped early or a file couldn't be read in full: then nothing can be called gone. The time budget is the
    only limit, with no file count (24,000 files walk in about 0.02 s); `out_of_time` says it was
    hit, so the hook can log the checks as skipped."""

    def __init__(self, root, deadline=None):
        self.root = root
        self.deadline = time.monotonic() + BUDGET if deadline is None else deadline
        self._paths = None
        self._ignored = None
        self.complete = True
        self.out_of_time = False
        self.cache = {}  # what other checks read once per walk (handwritten's git renames)

    def ignored(self):
        """The folders git ignores, at any depth, project-relative, from one `git ls-files`; empty when it can't
        tell (not a repo, git missing or out of time), and then only the top-level build folders are skipped. Not
        asked in a partial clone (partial_clone): `--exclude-standard` reads a skipped folder's .gitignore from its
        index blob, which a git before 2.44 would fetch from the remote whatever GIT_NO_LAZY_FETCH says."""
        if self._ignored is None:
            self._ignored = frozenset()
            if partial_clone(self.root, self.deadline):
                return self._ignored
            out = _git(
                self.root,
                *("ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory"),
                deadline=self.deadline,
            )
            listed = out[1].split("\0") if out is not None and out[0] == 0 else []
            self._ignored = frozenset(p.rstrip("/") for p in listed if p.endswith("/"))
        return self._ignored

    def skipped(self, path, home=None):
        """True when `path` is inside build output: a top-level build folder (in_build_dir) or a folder git ignores,
        at any depth, other than the one holding `home` (the anchor's own file: its code lives there)."""
        if in_build_dir(path, home):
            return True
        ignored = self.ignored()
        parts = path.split("/")
        for k in range(1, len(parts)):
            folder = "/".join(parts[:k])
            if folder in ignored and not (home is not None and (home + "/").startswith(folder + "/")):
                return True
        return False

    def late(self):
        if time.monotonic() > self.deadline:
            self.out_of_time = True
        return self.out_of_time

    def paths(self):
        """[(rel path, is a folder)] in path order. Symlinks are skipped, never followed."""
        if self._paths is None:
            self._paths = []
            self._walk("")
            self._paths.sort()
        return self._paths

    def _walk(self, rel):
        if self.late():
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

    def named(self, name, claude_dir=False, build=True, home=None):
        """Paths whose last part is `name`, in path order. Paths under `.claude/` only with `claude_dir`: a file
        a hand-written line names can live there (an agent, a command), an anchor's code can't. Paths inside build
        output (skipped) only with `build`, apart from the one holding `home`."""
        return [
            p
            for p, _ in self.paths()
            if p.rsplit("/", 1)[-1] == name
            and (claude_dir or not _in_claude_dir(p))
            and (build or not self.skipped(p, home))
        ]

    def holding(self, literal, skip):
        """Code files other than `skip` that hold `literal`, in path order, never under `.claude/` (the kept rule
        and state.json name the literal) or inside build output (skipped) other than the one holding `skip`.
        Sets `complete` to False when a file can't be read in full or time runs out."""
        needle = literal.encode("utf-8")
        found = []
        for path, folder in self.paths():
            if folder or path == skip or _in_claude_dir(path) or path.lower().endswith(_DOCS):
                continue
            if self.skipped(path, skip):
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


def in_build_dir(path, home=None):
    """True when `path` is inside one of the project's top-level build folders (BUILD_DIRS), other than the one
    holding `home`: the code of a file that lives there is there. The folder itself is still found by its name."""
    top, sep, _ = path.partition("/")
    return bool(sep) and top in BUILD_DIRS and (home is None or home.partition("/")[0] != top)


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
    or literal that can't be written into a rule file and context as it is (a secret, an HTML comment) can't tell."""
    if not isinstance(anchor, str) or not anchor.strip():
        return "unknown", "no anchor"
    path, sep, literal = anchor.partition("::")
    rel = safe_path(root, path)
    if rel is None:
        return "unknown", "the anchor's path isn't a path inside the project"
    if sep and (len(literal.strip()) < MIN_LITERAL or scrub.REDACTED in literal or _flat(literal) != literal):
        return "unknown", "the anchor's text can't be searched for"
    if sep and scrub.is_secret_file(rel):  # a secret file is never read, so its text can't be looked for
        return "unknown", "the anchor's file holds secrets, so its text isn't searched for"
    files = files or Files(root)
    if not sep:
        if os.path.lexists(os.path.join(root, rel)):
            return "found", rel
        elsewhere = files.named(rel.rsplit("/", 1)[-1], build=False, home=rel)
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
    Write of it."""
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
            record, name = entry.get("branch"), merged_branch(until)
            if name:
                seen = observe_branch(root, name, record, deadline)
                if seen is not None and seen != record:
                    out.append({"id": rid, "action": "record", "record": seen})
                    record = seen
            status, detail = check_until(root, until, today, deadline, record=record)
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
