"""Stale lines in a hand-written `CLAUDE.md` (DECISIONS, Proof from the code; Hand-written `CLAUDE.md` and rules).
At session start the plugin checks the paths and commands written in backticks there, and names each stale one in
context; proposals.py turns each into a proposal. Nothing here writes: `stale_lines` returns the items for
state.json and `context_line` the text for Claude.

Only backticked text is read, never prose, and never fenced code blocks. A false "stale" tells Claude to distrust a
correct line, so a shape counts only when the check is certain; anything else stays silent:
- a path: holds a `/` and ends in a known file extension (lower case), or holds a `/` under a top folder that is
  there; or is a bare doc or config file name (`notes.md`, `setup.cfg`), stale only when no file in the project has
  that name. Code names that look like files (`response.json`, `threading.Lock`, `next.js`) are never bare paths;
- a command that runs a project file: `./x …`, or an interpreter and a path (`python3 tools/x.py …`);
- `npm run X` against `package.json`'s scripts, and `make X` against the Makefile's targets. No `package.json` or
  Makefile (it may be generated), one that can't be read, a Makefile with includes, pattern or variable targets, or
  an option anywhere (`-w web`, `-C sub`: another file is meant): silent.
A path inside an installed or built folder (`node_modules`, `dist`, …) or ignored by git can't be stale: a fresh
clone lacks it. A missing file found elsewhere under one same name counts as moved, as for an anchor, unless
the same line names the folder it is in ("In `backend/`, run `python manage.py test`").
Placeholders, globs, URLs, home and absolute paths, slash commands, quotes, pipes and anything the scrubber would
change are skipped.
"""

import json
import os
import re

from . import expiry, scrub

FILES = ("CLAUDE.md", ".claude/CLAUDE.md")  # the hand-written files Claude Code loads at a project's root
MAX_ITEMS = 10  # context lines per session start
MAX_SIZE = 256 * 1024

_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
_UNSURE_CHARS = re.compile(r"""[<>{}$*?\[\]'"`|;&()=@!#%^,:\\…]""")
_EXTENSIONS = {
    *("py", "pyi", "js", "mjs", "cjs", "ts", "tsx", "jsx", "json", "md", "mdx", "rst", "txt", "toml", "yaml"),
    *("yml", "ini", "cfg", "conf", "sh", "bash", "zsh", "fish", "ps1", "bat", "go", "rs", "rb", "java", "kt"),
    *("kts", "scala", "swift", "c", "h", "cc", "cpp", "hpp", "cs", "php", "pl", "lua", "sql", "html", "htm"),
    *("css", "scss", "sass", "less", "vue", "svelte", "xml", "csv", "lock", "gradle", "mk", "proto", "graphql"),
    *("tf", "ipynb"),
}
# A bare name (no `/`) counts only with one of these: `response.json`, `threading.Lock`, `next.js` are code, not files.
_NAME_EXTENSIONS = {"md", "mdx", "rst", "txt", "toml", "yaml", "yml", "ini", "cfg"}
# Folders a fresh clone doesn't have yet: installed or built. A path into one can't be stale.
_GENERATED = {"node_modules", ".venv", "venv", "env", "dist", "build", "out", "target", ".next", "vendor", "coverage"}
_GENERATED |= {"__pycache__", ".tox", ".cache"}
GENERATED = frozenset(_GENERATED)  # read by store.covers_the_project too
_INTERPRETERS = {"python", "python3", "node", "bash", "sh", "zsh", "ruby", "perl", "php", "bun", "tsx", "ts-node"}
_MAKEFILES = ("GNUmakefile", "makefile", "Makefile")  # the order make reads them in
_TARGETS = re.compile(r"^([^:=#\t][^:=#]*?)\s*(?:::|:)(?![:=])")
_INCLUDE = re.compile(r"^\s*-?s?include\s")


def _has_extension(name, known=_EXTENSIONS):
    """True when `name` ends in a known extension, in lower case as written (`Lock` in `threading.Lock` is not
    `.lock`)."""
    base, dot, ext = name.rpartition(".")
    return bool(dot and base.strip(".") and ext in known)


def _exact(root, name):
    """True when the project's top folder holds `name` with that exact case, as a plain file (no symlink)."""
    try:
        names = os.listdir(root)
    except OSError:
        return False
    full = os.path.join(root, name)
    return name in names and os.path.isfile(full) and not os.path.islink(full)


def _read(root, rel):
    """A hand-written file's text, or None: missing, a symlink anywhere on its path, too big, or unreadable."""
    full = os.path.join(root, rel)
    parent = os.path.dirname(rel)
    if not _exact(os.path.join(root, parent) if parent else root, os.path.basename(rel)):
        return None
    if parent and os.path.islink(os.path.join(root, parent)):
        return None
    return _text(full)


def _text(full):
    """A project file's text, or None when it's too big or can't be read: then the check stays silent."""
    try:
        if os.path.getsize(full) > MAX_SIZE:
            return None
        with open(full, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def _spans(text):
    """[(line number, span)] for every inline code span outside fenced blocks."""
    out, fence = [], None
    for n, line in enumerate(text.splitlines(), 1):
        m = _FENCE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not line[m.end() :].strip():
                fence = None
            continue
        if m:
            fence = m.group(1)
            continue
        out.extend((n, s.group(2).strip()) for s in _SPAN.finditer(line))
    return out


def _names_folder(line, folder):
    """True when `line` names `folder` written as a path, only a path-like name counts: in
    backticks (`` `backend` ``, `` `backend/` ``), with a slash (`backend/`, `./backend`), or a folder that holds one
    (`packages/web`). A plain word ("the backend tests") doesn't count, nor does a longer path or name that starts or
    ends with it (`backend/notes.txt`, `frontend/backend`, `backend.py`)."""
    if not folder:
        return False
    name, start, end = re.escape(folder), r"(?<![\w./-])", r"(?![\w/-]|\.\w)"
    forms = [r"`(?:\./)?" + name + r"/?`", start + r"(?:\./)?" + name + r"/" + end, start + r"\./" + name + end]
    if "/" in folder:
        forms.append(start + name + end)
    return any(re.search(f, line) for f in forms)


def _folder_has_own(line, files, names):
    """True when `line` names a folder (below the top) that holds a file called one of `names`: `npm run X` or
    `make X` there is meant for that folder's own package.json or Makefile."""
    for name in names:
        for p in files.named(name):
            folder = p[: -len(name) - 1] if p.endswith("/" + name) else ""
            if _names_folder(line, folder):
                return True
    return False


def _moved_with_its_folder(clean, elsewhere):
    """The one same-named file whose path ends with the most of `clean`'s folders, at least one: `docs/README.md`
    is now `site/docs/README.md` though other README.md files exist (the folder had moved).
    None when no such path, or when two share the longest end. A path that is the whole end (moved up to the root)
    counts too."""
    parts = clean.split("/")
    for k in range(len(parts), 1, -1):
        end = "/".join(parts[-k:])
        hits = [p for p in elsewhere if p == end or p.endswith("/" + end)]
        if hits:
            return hits[0] if len(hits) == 1 else None
    return None


RENAME_COMMITS = 500  # the newest commits with a rename that git's log is read for


def _renames(root, files):
    """[(commit, [(old, new), …]) per commit, oldest first] of the renames git recorded inside the project, from a
    local, read-only `git log`, read once per walk (`files.cache`: session start checks the lines twice); [] when
    there is no repository or git can't tell in time. Paths are made project-relative when the project is a folder
    below the repository's top. A quoted path (a tab, a quote) never matches a path a line names."""
    if "renames" not in files.cache:
        commits = []
        top = expiry._git(root, "rev-parse", "--show-prefix", deadline=files.deadline)
        log = None
        # rename detection reads old trees and blobs: none in a partial clone (expiry.partial_clone)
        if top is not None and top[0] == 0 and not expiry.partial_clone(root, files.deadline):
            log = expiry._git(
                root,
                *("-c", "core.quotePath=false", "log", "-M", "--diff-filter=R", "--name-status"),
                *("--format=tformat:@%H", "-n", str(RENAME_COMMITS)),
                deadline=files.deadline,
            )
        below = top[1] if top is not None else ""
        for row in log[1].splitlines() if log is not None and log[0] == 0 else []:
            parts = row.split("\t")
            if row.startswith("@"):
                commits.append((row[1:], []))
            elif commits and len(parts) == 3 and parts[0].startswith("R") and _inside(parts[1:], below):
                commits[-1][1].append((parts[1][len(below) :], parts[2][len(below) :]))
        files.cache["renames"] = commits[::-1]
    return files.cache["renames"]


def _inside(paths, below):
    """True when every repository path is inside the project folder `below` ("" at the repository's top)."""
    return all(p.startswith(below) for p in paths)


def _moved_whole(root, commit, old, new, count, files):
    """True when, just before `commit`, the folder `old` held exactly the `count` files the commit renamed out of it
    and `new` held nothing: the folder moved whole to a new place, not one file out of it or into a folder there."""
    # unquoted, as the rename log is: a quoted `"lib/caf\303\251/core.py"` would match neither folder
    args = ("-c", "core.quotePath=false", "--literal-pathspecs", "ls-tree", "-r", "--name-only", commit + "^")
    args += ("--", old, new)
    out = expiry._git(root, *args, deadline=files.deadline)
    if out is None or out[0] != 0:
        return False
    paths = out[1].splitlines()
    return sum(p.startswith(old + "/") for p in paths) == count and not any(
        p == new or p.startswith(new + "/") for p in paths
    )


def _used_again(root, commit, path, files):
    """True when a commit after `commit` touched `path` (it was made again), or when git can't tell in time."""
    out = expiry._git(
        root,
        *("--literal-pathspecs", "log", "--format=%H", "-n", "1", commit + "..HEAD", "--", path),
        deadline=files.deadline,
    )
    return out is None or out[0] != 0 or bool(out[1])


def _renamed(root, clean, files):
    """Where git saw the file or folder `clean` renamed to, following later renames of the new place, when that
    place is one path and is there now; else None. Only what is certain counts: a file renamed and its path never
    used again, or a folder that moved whole, its files keeping their paths below it (`Docs/feat-blog/post.md` →
    `Docs/blog/post.md`), into a place that held nothing. One file moving out, a folder flattened into one that
    existed, or files going to two places names nothing. Answered once per path per walk."""
    found = files.cache.setdefault("renamed", {})
    if clean not in found:
        found[clean] = _follow(root, clean, files)
    return found[clean]


def _follow(root, clean, files):
    current = clean
    for commit, pairs in _renames(root, files):
        went, count = set(), 0
        for old, new in pairs:
            if old == current:
                went.add(new)
            elif old.startswith(current + "/"):
                if new.startswith(current + "/"):
                    continue  # renamed inside the folder (a post renamed): the folder stays where it is
                count += 1
                went.add(new[: len(new) - len(old) + len(current)] if new.endswith(old[len(current) :]) else None)
        if not went:
            continue
        place = went.pop() if len(went) == 1 else None
        if not place or (count and not _moved_whole(root, commit, current, place, count, files)):
            return None
        if _used_again(root, commit, current, files):
            return None
        current = place
    rel = expiry.safe_path(root, current) if current != clean else None
    return rel if rel is not None and os.path.lexists(os.path.join(root, rel)) else None


def _file_state(root, rel, files, line):
    """(missing, now) for a project file a line names: None when it's there or when it can't be told (inside an
    installed or built folder, or ignored by git: a fresh clone lacks it; or the line names a folder that holds it,
    as in "In `backend/`, run `python manage.py test`"); else (rel, the one same-named file elsewhere, else where
    git saw it renamed to, else None)."""
    clean = expiry.safe_path(root, rel)
    if clean is None or os.path.lexists(os.path.join(root, clean)) or _GENERATED & set(clean.split("/")):
        return None
    ignored = expiry._git(root, "check-ignore", "-q", "--no-index", "--", clean, deadline=files.deadline)
    if ignored is not None and ignored[0] == 0:  # not a repo, or git missing: there is nothing to ignore it
        return None
    if ignored is None and files.late():  # out of time: whether git ignores it can't be told
        return None
    elsewhere = files.named(clean.rsplit("/", 1)[-1], claude_dir=True)
    # a path meant inside a folder the same line names is not stale
    if any(_names_folder(line, p[: -len(clean) - 1]) for p in elsewhere if p.endswith("/" + clean)):
        return None
    if elsewhere or files.complete:
        # a copy left in build output is never where the file went (expiry.in_build_dir), so the line isn't
        # pointed at it; the copy still marks the file as stale, not unknown
        moved = [p for p in elsewhere if not expiry.in_build_dir(p, clean)]
        now = moved[0] if len(moved) == 1 else _moved_with_its_folder(clean, moved)
        if now is None:  # nothing named like it: a rename git recorded (`Docs/feat-blog` → `Docs/blog`)
            now = _renamed(root, clean, files)
            if now is not None and expiry.in_build_dir(now, clean):  # renamed into build output: never the place
                now = None
        # `now` is written to state.json and context as it is, so it must already be flat: one line, scrubbed, no
        # HTML comment marker
        return clean, (now if now is not None and expiry._flat(now) == now else None)
    return None


def _scripts(root):
    """package.json's script names, or None when it isn't there or can't be read as an object of scripts."""
    text = _text(os.path.join(root, "package.json")) if _exact(root, "package.json") else None
    try:
        data = json.loads(text) if text is not None else None
    except ValueError:
        return None
    scripts = data.get("scripts") if isinstance(data, dict) else None
    return set(scripts) if isinstance(scripts, dict) else None


def _make_targets(root):
    """(Makefile name, its targets, whether that list can be trusted), or None without a readable Makefile."""
    name = next((n for n in _MAKEFILES if _exact(root, n)), None)
    text = _text(os.path.join(root, name)) if name else None
    if text is None:
        return None
    targets, sure = set(), True
    for line in text.splitlines():
        if _INCLUDE.match(line):
            sure = False
        m = _TARGETS.match(line)
        if m:
            for t in m.group(1).split():
                if "%" in t or "$" in t:
                    sure = False
                else:
                    targets.add(t)
    return name, targets, sure


def _check(root, span, files, cache, line=""):
    """The stale item for one span (without file and line), or None. `line` is the whole line the span is on."""
    if not span or _UNSURE_CHARS.search(span) or scrub.scrub(span) != span or scrub.REDACTED in span:
        return None
    words = span.split()
    first = words[0]
    if first.startswith("./"):
        state = _file_state(root, first[2:], files, line)
        return state and {"kind": "command", "missing": state[0], "now": state[1]}
    if len(words) == 1:
        if first.startswith(("/", "~", "-")):
            return None
        parts = first.rstrip("/").split("/")
        if len(parts) > 1:
            if ".." in parts or not (_has_extension(parts[-1]) or os.path.isdir(os.path.join(root, parts[0]))):
                return None
            if os.path.islink(os.path.join(root, parts[0])):
                return None
            state = _file_state(root, first, files, line)
            return state and {"kind": "path", "missing": state[0], "now": state[1]}
        if not _has_extension(first, _NAME_EXTENSIONS) or os.path.lexists(os.path.join(root, first)):
            return None
        if files.named(first, claude_dir=True) or not files.complete:
            return None
        return {"kind": "path", "missing": first, "now": None}
    if first in _INTERPRETERS:
        target = words[1]
        if target.startswith(("-", "/", "~")) or not ("/" in target or _has_extension(target)):
            return None
        state = _file_state(root, target, files, line)
        return state and {"kind": "command", "missing": state[0], "now": state[1]}
    if any(w.startswith("-") for w in words[1:]) and first in ("npm", "make"):
        return None  # `-w web`, `--prefix`, `-C sub`, `-f other.mk`: another package.json or Makefile
    if first == "npm" and words[1] == "run" and len(words) > 2:
        if "scripts" not in cache:
            cache["scripts"] = _scripts(root)
        scripts = cache["scripts"]
        if scripts is None or words[2] in scripts or _folder_has_own(line, files, ("package.json",)):
            return None
        return {"kind": "script", "missing": words[2], "now": None, "source": "package.json"}
    if first == "make":
        if "make" not in cache:
            cache["make"] = _make_targets(root)
        found = cache["make"]
        if found is None or words[1] in found[1] or not found[2] or _folder_has_own(line, files, _MAKEFILES):
            return None
        return {"kind": "target", "missing": words[1], "now": None, "source": found[0]}
    return None


def stale_lines(root, files=None):
    """[{"file", "line", "span", "kind", "missing", "now"}] for each stale span in the hand-written files, in file
    and line order, at most MAX_ITEMS. `kind` is path, command (a project file it runs is gone), script (`npm run`)
    or target (`make`); the last two also carry "source", the file that lacks it. `now` is a same-named file
    elsewhere, or None. `files` is an expiry.Files index to share with the anchor checks."""
    files = files or expiry.Files(root)
    out, cache = [], {}
    for rel in FILES:
        text = _read(root, rel) or ""
        lines = text.splitlines()
        for n, span in _spans(text):
            item = _check(root, span, files, cache, lines[n - 1])
            if item:
                out.append(dict({"file": rel, "line": n, "span": span}, **item))
            if len(out) >= MAX_ITEMS:
                return out
    return out


def context_line(item):
    """The SessionStart line for one stale item: what it names, what's wrong, what to do."""
    where = f"`{item['file']}` line {item['line']} names `{expiry._flat(item['span'])}`"
    missing = expiry._flat(item["missing"])
    if item["kind"] == "script":
        what = f", but `{item['source']}` has no script `{missing}`"
    elif item["kind"] == "target":
        what = f", but `{item['source']}` has no target `{missing}`"
    elif item["kind"] == "command":
        what = f", but `{missing}` is gone"
    else:
        what = ", which is gone"
    if item.get("now"):
        what += f"; `{expiry._flat(item['now'])}` exists"
    # that part only: the rest of the line can still be right, and the line is kept. It is a note for the person:
    # Claude once kept a rule from it in a turn that only ran the tests (the person, 9 Dec)
    return (
        where
        + what
        + ". Don't rely on that part of the line, and tell the person. This is for the person, not a rule to keep: add"
        " no tag for it."
    )
