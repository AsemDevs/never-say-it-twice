"""Guards (DECISIONS §12, §13): a kept rule's `guard`, in permission-rule form, and whether a tool call breaks it.

- `Bash(npm test*)`: a command guard. Each simple command in the call is matched on its own, `*` matching anything.
- `Edit(shop/platform/**)`: a path guard. Edit, Write, MultiEdit and NotebookEdit all mean "any file-changing tool",
  so `Edit(...)` also catches a Write of a new file. The glob is project-relative, matched as `paths:` globs are.
  A path guard doesn't look at Bash: a Bash call that changes a guarded file gets through (the person's call,
  DECISIONS "Slice 2's build").

The script matches guards itself: hook `if` filters are fixed in hooks.json and can't change as rules are learned.
Best-effort against a call built to dodge them (`sh -c`, a subshell, other capitals): those take intent, and blocks
are for slips.
"""

import os
import re
import shutil

from . import scrub, tags

FILE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
_GUARD = re.compile(r"\s*(Bash|Edit|Write|MultiEdit|NotebookEdit)\((.*)\)\s*", re.DOTALL)
_SPLIT = re.compile(r"\|\||&&|[;|&\n]")
_ASSIGN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=\S*")
_TICKED = re.compile(r"`([^`\n]+)`")
_EDGE = "`'\"()[]{}<>,;:.!?"
_OPEN = "`'\"([{<"


def parse(guard):
    """("bash", pattern) or ("file", glob) for a usable guard, else None. Refused: any other shape, an unsafe glob
    (absolute, `..`, `~`, quotes, spaces), and a guard on everything (`Bash(*)`, `Edit(**)`, `Edit(**/*)`), which
    would block all work."""
    if not isinstance(guard, str):
        return None
    m = _GUARD.fullmatch(guard)
    if not m:
        return None
    tool, pattern = m.group(1), m.group(2).strip()
    if tool == "Bash":
        pattern = " ".join(pattern.split())
        if pattern.endswith(":*"):  # the legacy form: `Bash(npm test:*)` is `Bash(npm test *)` (permissions doc)
            pattern = pattern[:-2].rstrip() + " *"
        return ("bash", pattern) if pattern.replace("*", "").strip() else None
    pattern = _folder_form(pattern)
    if tags.valid_globs([pattern]) in (None, ["*"]) or not pattern.replace("*", "").replace("/", ""):
        return None
    return ("file", pattern)


def _folder_form(pattern):
    """A path pattern as the glob it means in a permission rule: `./` dropped, and a folder (`shop/platform`,
    `shop/platform/`) or a plain path becomes `<it>/**`, which holds the path itself and everything under it. Without
    this such a guard would match no file and still count as kept."""
    while pattern.startswith("./"):
        pattern = pattern[2:]
    folder = pattern.endswith("/")
    pattern = pattern.rstrip("/")
    if pattern and (folder or not re.search(r"[*?\[\]{}]", pattern)):
        pattern += "/**"
    return pattern


def text(parsed):
    """A parsed guard written back in its one form: `Bash(...)` or `Edit(...)`."""
    kind, pattern = parsed
    return ("Bash(" if kind == "bash" else "Edit(") + pattern + ")"


def clean(guard):
    """The guard to keep, in its one form, or None when it isn't usable. A path guard is checked as a glob is (no bare
    pass, §15 (c)), so a path is never redacted out of it; a command guard gets the full scrub. A guard the scrubber
    would change is refused, never kept: `app/[redacted]/**` would match nothing and block nothing, unseen (a project
    `.env` value such as `DB_PASSWORD=admin` does this to `Edit(app/admin)`), and the no-guard ask then fires."""
    parsed = parse(guard)
    if parsed is None:
        return None
    kind, pattern = parsed
    if scrub.scrub(pattern, bare=(kind == "bash")) != pattern:
        return None
    return text(parsed)


# The glob matcher: a copy of evals/grade.py's glob_match (the plugin can't import eval code). A contract test
# checks that the two agree.
def _expand_braces(pattern):
    m = re.search(r"\{([^{}]*)\}", pattern)
    if not m:
        return [pattern]
    return [x for alt in m.group(1).split(",") for x in _expand_braces(pattern[: m.start()] + alt + pattern[m.end() :])]


def _glob_regex(pattern):
    out, i = "", 0
    while i < len(pattern):
        segment_start = i == 0 or pattern[i - 1] == "/"
        if pattern.startswith("**/", i) and segment_start:
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("/**", i) and i + 3 == len(pattern):
            out, i = out + "(?:/.*)?", i + 3
        elif pattern.startswith("**", i) and segment_start and i + 2 == len(pattern):
            out, i = out + ".*", i + 2
        elif pattern.startswith("**", i):  # inside a name, `**` is a plain `*`
            out, i = out + "[^/]*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return out


def glob_match(pattern, path):
    """Whether a project-relative `path` matches a glob: `*` inside one folder, `**` as a whole segment across
    folders, `?` one character, `{a,b}` alternatives; a lone `*` or `**` is everywhere."""
    if pattern in ("*", "**"):
        return True
    return any(re.fullmatch(_glob_regex(p), path) for p in _expand_braces(pattern))


def project_relative(path, root):
    """`path` (absolute, or relative to the root) as a project-relative path with `/`, after resolving links on
    both sides; None when it is empty or outside the project."""
    if not isinstance(path, str) or not path:
        return None
    real_root = os.path.realpath(root)
    full = os.path.realpath(os.path.join(root, path))
    rel = os.path.relpath(full, real_root)
    if rel == os.curdir or rel == os.pardir or rel.startswith(os.pardir + os.sep):
        return None
    return rel.replace(os.sep, "/")


def simple_commands(command):
    """The simple commands of a Bash call, each with leading `NAME=value` words dropped and its spaces collapsed.
    It splits on `&&`, `||`, `;`, `|`, `&` and newlines, and parses nothing else."""
    out = []
    for piece in _SPLIT.split(command):
        words = piece.split()
        while words and _ASSIGN.fullmatch(words[0]):
            words.pop(0)
        if words:
            out.append(" ".join(words))
    return out


def _wild(pattern, command):
    """`*` matches anything; a trailing ` *` also matches the bare command (`Bash(ls *)` matches `ls`), as in
    permission rules, and `Bash(ls*)` matches `lsof` too."""
    if pattern.endswith(" *") and command == pattern[:-2].rstrip():
        return True
    return re.fullmatch(".*".join(re.escape(p) for p in pattern.split("*")), command) is not None


def matches(parsed, tool_name, tool_input, root):
    """Whether a tool call breaks a parsed guard."""
    kind, pattern = parsed
    if not isinstance(tool_input, dict):
        return False
    if kind == "file":
        if tool_name not in FILE_TOOLS:
            return False
        rel = project_relative(tool_input.get("file_path") or tool_input.get("notebook_path"), root)
        return rel is not None and glob_match(pattern, rel)
    command = tool_input.get("command")
    return tool_name == "Bash" and isinstance(command, str) and any(_wild(pattern, c) for c in simple_commands(command))


def _project_path(name, root):
    """Whether `name` is a path in the project: it exists, or it holds a `/` and its first folder exists (a new
    file in a known folder). So `shop/platform/` and `README.md` count, and `and/or` or `1/2` don't."""
    if not name or "://" in name or os.path.isabs(name) or ".." in name.split("/"):
        return False
    name = name[2:] if name.startswith("./") else name
    first = name.split("/")[0]
    if os.path.exists(os.path.join(root, name)):
        return True
    return "/" in name and bool(first) and os.path.isdir(os.path.join(root, first))


def names_command_or_path(rule, root, path=None):
    """Whether a rule's text names a command or a path, so a guard should be asked for (§12):
    - backticked text whose first word is a program on `path` (PATH when None) or starts with `./`, or that is a
      path in the project;
    - a word with a `/` or a `.` that is a path in the project (_project_path).
    Mine, narrowing §12's "looks like a path": a dotted code name (`gateway.dispatch`) or a word like `and/or`
    isn't one, so only what is there in the project counts."""
    for span in _TICKED.findall(rule or ""):
        words = span.split()
        first = words[0] if words else ""
        on_path = first and "/" not in first and shutil.which(first, path=path)  # with a `/`, which() looks in cwd
        if first.startswith("./") or _project_path(span.strip(), root) or on_path:
            return True
    for word in (rule or "").split():
        w = word.lstrip(_OPEN).rstrip(_EDGE)  # a leading `.` stays: `./shop` is a path
        if ("/" in w or "." in w) and _project_path(w, root):
            return True
    return False
