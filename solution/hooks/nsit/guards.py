"""Guards (DECISIONS, Failures, lessons and blocks; Override): a kept rule's `guard`, in permission-rule form, and
whether a tool call breaks it.

- `Bash(npm test*)`: a command guard. Each simple command in the call is matched on its own, `*` matching anything.
- `Edit(shop/platform/**)`: a path guard. Edit, Write, MultiEdit and NotebookEdit all mean "any file-changing tool",
  so `Edit(...)` also catches a Write of a new file. The glob is project-relative, matched as `paths:` globs are.
  Here a path guard doesn't look at Bash: a plain shell write that names the guarded files is refused by shellwrite,
  and what that can't read is told after the call (shellwatch).

The script matches guards itself: hook `if` filters are fixed in hooks.json and can't change as rules are learned.
Best-effort against a call built to dodge them (`sh -c`, a subshell): those take intent, and blocks are for slips.
A path guard ignores letter case where the project's disk does (ignores_case), so other capitals name the same files.
"""

import functools
import os
import re
import shutil

from . import scrub, tags

FILE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
_TOOLS = {t.lower(): t for t in ("Bash",) + FILE_TOOLS}
# the tool name in any case: `edit(vendor/**)` is plainly meant
_GUARD = re.compile(r"\s*(Bash|Edit|Write|MultiEdit|NotebookEdit)\((.*)\)\s*", re.DOTALL | re.IGNORECASE)
# where one form ends and the next begins, in a guard that lists them: `Edit(vendor/**), Write(vendor/**)`
_NEXT = re.compile(r"\)\s*,?\s*(?=(?:Bash|Edit|Write|MultiEdit|NotebookEdit|Read)\()", re.IGNORECASE)
# any other list, whatever joins it (`;`, `and`, `|`) or whatever tool it names: kept as one glob or command, it
# would match nothing
_JOINED = re.compile(
    r"\)[^()]*?\b(?:Bash|Edit|Write|MultiEdit|NotebookEdit|Read|Glob|Grep|LS|WebFetch|WebSearch|Task|Agent|Skill)\(",
    re.IGNORECASE,
)
# why a guard is refused, told back once
FORM = "a guard is one Edit(glob of the files) or Bash(the command *)"
ONE = "one guard per rule: list file tools only on one glob, and cover two folders with one glob, Edit({a,b}/**)"
PLACE = "the glob must be relative to the project, with no //, ~ or .., and not every file"
ABSOLUTE = "an absolute path: write the glob relative to the project, like Edit(vendor/**)"
EVERY = "Bash(*) would block every command"
BRACES = f"its braces make over {tags.BRACE_CAP} alternatives: cover the files with fewer, like Edit({{a,b}}/**)"
SECRET = "it holds something the scrubber removes"
BRACKETS = (
    "[ and ] in a path read as a set of characters to some tools and as a plain name to others: cover the files "
    "with * or a wider folder, like Edit(pages/*/index.tsx)"
)
# an `&` in a redirect (`2>&1`, `>&2`, `<&3`, `&>log`) isn't a command break
_SPLIT = re.compile(r"\|\||&&|(?<![<>])&(?!>)|[;|\n]")
_ASSIGN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=\S*")
# a stream copied onto another (`2>&1`, `>&2`, `1>&-`): it names no file, so it is no part of the command
_COPY = re.compile(r"\d*[<>]&(?:\d+|-)")
# env's options that take no value, and the ones that take the next word
_ENV_FLAGS = ("-", "--", "-i", "--ignore-environment", "-0", "--null", "-v", "--debug")
_ENV_VALUE = ("-u", "--unset", "-C", "--chdir")
_TICKED = re.compile(r"`([^`\n]+)`")
_EDGE = "`'\"()[]{}<>,;:.!?"
_OPEN = "`'\"([{<"


def parse(guard):
    """("bash", pattern) or ("file", glob) for a usable guard, else None. Refused: any other shape, an unsafe glob
    (absolute, `..`, `~`, quotes, a space at a name's edge; one inside a name is fine), and a guard on everything (`Bash(*)`, `Edit(**)`, `Edit(**/*)`), which
    would block all work. File tools listed on one glob (`Edit(vendor/**), Write(vendor/**)`) are that one guard."""
    return _parse(guard)[0]


def why_not(guard):
    """Why `guard` can't be kept, in a few words for the tell-back, else None. Never holds the guard's own text,
    which may hold a secret."""
    if clean(guard) is not None:
        return None
    return _parse(guard, new=True)[1] or SECRET


def _parse(guard, new=False):
    """(parsed, None) or (None, why). The brace cap applies only to a `new` guard, one being kept: a stored guard
    over it, kept before the cap, still parses, and glob_match has it match every path, so it blocks more, never
    less."""
    if not isinstance(guard, str):
        return None, FORM
    m = _GUARD.fullmatch(guard)
    if not m:
        return None, FORM
    tool, pattern = _TOOLS[m.group(1).lower()], m.group(2).strip()
    # a list, whatever its first tool: kept as one command pattern it would match nothing
    if _NEXT.search(pattern):
        forms = _NEXT.split(guard.strip())
        each = [_parse(f + ")" if i < len(forms) - 1 else f, new) for i, f in enumerate(forms)]
        if any(p is None for p, _ in each):
            return None, next((why for p, why in each if p is None and why != FORM), ONE)
        return (each[0][0], None) if len({p for p, _ in each}) == 1 and each[0][0][0] == "file" else (None, ONE)
    if _JOINED.search(pattern):
        return None, ONE
    if tool == "Bash":
        # as a command is read (simple_commands): a stream copy is no part of it, so `Bash(make test 2>&1 *)`, a
        # lesson's guard from a failing command that carried one, still matches `make test`
        pattern = " ".join(w for w in pattern.split() if not _COPY.fullmatch(w))
        if pattern.endswith(":*"):  # the legacy form: `Bash(npm test:*)` is `Bash(npm test *)` (permissions doc)
            pattern = pattern[:-2].rstrip() + " *"
        return (("bash", pattern), None) if pattern.replace("*", "").strip() else (None, EVERY)
    # `/home/u/proj/vendor/**`, a path from the filesystem root, would lose its `/` below and match nothing:
    # a first folder that is there at the filesystem root means a path from it
    first = pattern[1:].split("/")[0] if pattern.startswith("/") and not pattern.startswith("//") else ""
    if first not in ("", ".", "..") and not re.search(r"[*?\[\]{}]", first) and os.path.isdir("/" + first):
        return None, ABSOLUTE
    # a new one only: a stored guard with them, kept before, still matches them as plain characters and blocks
    if new and re.search(r"[\[\]]", pattern):
        return None, BRACKETS
    pattern = _folder_form(pattern)
    if new and tags.expand_braces(pattern) is None:
        return None, BRACES
    if tags.valid_globs([pattern], cap=new) in (None, ["*"]) or not pattern.replace("*", "").replace("/", ""):
        return None, PLACE
    return ("file", pattern), None


def _folder_form(pattern):
    """A path pattern as the glob it means in a permission rule: one leading `/` (the project root in a project's
    permission rule; `//` is the filesystem root, refused) and `./` dropped, and a folder (`shop/platform`,
    `shop/platform/`) or a plain path becomes `<it>/**`, which holds the path itself and everything under it. Without
    this such a guard would match no file and still count as kept."""
    if pattern.startswith("/") and not pattern.startswith("//"):
        pattern = pattern[1:]
    while pattern.startswith("./"):
        pattern = pattern[2:]
    if pattern.rstrip("/") == ".":  # the whole project, which as `./**` would match no file
        return ""
    folder = pattern.endswith("/")
    pattern = pattern.rstrip("/")
    if pattern and (folder or not re.search(r"[*?\[\]{}]", pattern)):
        pattern += "/**"
    return pattern


def joined(items):
    """`a`, `a and b`, `a, b and c`."""
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def override(*rids):
    """The line every block and every told break ends with: how the person lets one use through. For a call that
    breaks several rules, each must be allowed."""
    if len(rids) == 1:
        return f"If the person wants it anyway, they can type `nsit allow {rids[0]}` to let one use through."
    allows = joined(f"`nsit allow {rid}`" for rid in rids)
    return f"If the person wants it anyway, they can type {allows}, each on a line of its own, to let one use through."


def text(parsed):
    """A parsed guard written back in its one form: `Bash(...)` or `Edit(...)`."""
    kind, pattern = parsed
    return ("Bash(" if kind == "bash" else "Edit(") + pattern + ")"


def clean(guard):
    """The guard to keep, in its one form, or None when it isn't usable. A path guard is checked as a glob is (no bare
    pass), so a path is never redacted out of it; a command guard gets the full scrub. A guard the scrubber
    would change is refused, never kept: `app/[redacted]/**` would match nothing and block nothing, unseen (a project
    `.env` value such as `DB_PASSWORD=admin` does this to `Edit(app/admin)`), and the no-guard ask then fires."""
    parsed = _parse(guard, new=True)[0]
    if parsed is None:
        return None
    kind, pattern = parsed
    if scrub.scrub(pattern, bare=(kind == "bash")) != pattern:
        return None
    return text(parsed)


# The glob matcher: a copy of evals/grade.py's glob_match (the plugin can't import eval code). A contract test
# checks that the two agree on globs under the brace cap (tags.BRACE_CAP). Over it, this one matches every path;
# grade.py's stays uncapped, as eval code that never runs in a hook.
def _expand_braces(pattern):
    return tags.expand_braces(pattern)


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


def glob_match(pattern, path, fold=False):
    """Whether a project-relative `path` matches a glob: `*` inside one folder, `**` as a whole segment across
    folders, `?` one character, `{a,b}` alternatives; a lone `*` or `**` is everywhere. `fold`: letter case is
    ignored, for a disk that ignores it (ignores_case)."""
    if pattern in ("*", "**"):
        return True
    alternatives = _expand_braces(pattern)
    if alternatives is None:  # over the cap, kept before it: matches every path, so a guard blocks more, never less
        return True
    flags = re.IGNORECASE if fold else 0
    return any(re.fullmatch(_glob_regex(p), path, flags) for p in alternatives)


@functools.lru_cache(maxsize=8)
def ignores_case(root):
    """Whether the disk the project is on ignores letter case (a Mac's, as a rule), so `Shop/x.py` is the file
    `shop/x.py`: the project's real path in other capitals is the same folder. os.path.realpath keeps the case
    it was given there, so a path compared as text needs this. False when that can't be told."""
    real = os.path.realpath(root)
    other = real.swapcase()
    if other == real:  # no letters to swap
        return False
    try:
        return os.path.samefile(real, other)
    except OSError:  # no such path: the disk keeps case
        return False


def same_path(a, b, root):
    """Whether two project-relative paths name the same file, letter case aside where the disk ignores it."""
    if isinstance(a, str) and isinstance(b, str) and ignores_case(root):
        return a.casefold() == b.casefold()
    return a == b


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


def _plain(words, env=True):
    """A simple command's words as the command it runs: leading `NAME=value` words and, with `env`, an `env` before
    it (with its options and assignments) dropped, and stream copies (`2>&1`) dropped wherever they are."""
    words = [w for w in words if not _COPY.fullmatch(w)]
    while words:
        if _ASSIGN.fullmatch(words[0]):
            words.pop(0)
        elif env and words[0] == "env":
            del words[0]
            while words:
                w = words[0]
                if w in _ENV_VALUE:  # `-u NAME`
                    del words[:2]
                elif w in _ENV_FLAGS or w.startswith(("--unset=", "--chdir=")) or (w.startswith("-u") and len(w) > 2):
                    del words[0]
                else:
                    break
        else:
            break
    return words


def simple_commands(command, env=True):
    """The simple commands of a Bash call, each as the command it runs (_plain) with its spaces collapsed. It
    splits on `&&`, `||`, `;`, `|`, `&` (not one in a redirect such as `2>&1` or `&>`) and newlines, and parses
    nothing else. `env=False` keeps a leading `env`, for a guard on env itself."""
    out = []
    for piece in _SPLIT.split(command):
        words = _plain(piece.split(), env)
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
        return rel is not None and glob_match(pattern, rel, fold=ignores_case(root))
    command = tool_input.get("command")
    if tool_name != "Bash" or not isinstance(command, str):
        return False
    # each command as it runs (`env X=1 git push` is `git push`) and as written, so a guard on env itself
    # (`Bash(env *)`) still matches
    forms = simple_commands(command) + simple_commands(command, env=False)
    return any(_wild(pattern, c) for c in forms)


_CHECK_READ_MAX = 2 * 1024 * 1024


def _edited(text, old, new, every):
    """`text` after one Edit; an `old` that isn't there (the Edit will fail) counts as adding `new`."""
    if not isinstance(old, str) or not isinstance(new, str):
        return text
    if old and old in text:
        return text.replace(old, new) if every is True else text.replace(old, new, 1)
    return text + "\n" + new


def after_edit(tool_name, tool_input, before):
    """The file's text after an Edit, MultiEdit or Write, judged on `before`, its text now; None for another tool."""
    if tool_name == "Write":
        return tool_input.get("content") if isinstance(tool_input.get("content"), str) else ""
    if tool_name == "Edit":
        return _edited(
            before, tool_input.get("old_string"), tool_input.get("new_string"), tool_input.get("replace_all")
        )
    if tool_name == "MultiEdit":
        after = before
        for e in tool_input.get("edits") if isinstance(tool_input.get("edits"), list) else []:
            if isinstance(e, dict):
                after = _edited(after, e.get("old_string"), e.get("new_string"), e.get("replace_all"))
        return after
    return None


def adds_text(tool_name, tool_input, root, literal):
    """Whether a file tool call leaves its file holding more of `literal` than before: a check guard's break. Edit
    and MultiEdit are applied to the file as it is, Write compares the new content; a NotebookEdit counts when its
    new source holds the text. A file that can't be read, or one over 2 MB, counts as empty, so the call is judged
    on what it writes."""
    if not isinstance(tool_input, dict) or not isinstance(literal, str) or not literal:
        return False
    path = tool_input.get("file_path") or tool_input.get("notebook_path")
    before = ""
    if isinstance(path, str) and path:
        full = os.path.join(root, path)
        try:
            if os.path.isfile(full) and os.path.getsize(full) <= _CHECK_READ_MAX:
                with open(full, encoding="utf-8", errors="replace") as f:
                    before = f.read()
        except OSError:
            before = ""
    if tool_name == "NotebookEdit":
        source = tool_input.get("new_source")
        return isinstance(source, str) and literal in source
    after = after_edit(tool_name, tool_input, before)
    return after is not None and after.count(literal) > before.count(literal)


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
    """Whether a rule's text names a command or a path, so a guard should be asked for:
    - backticked text whose first word is a program on `path` (PATH when None) or starts with `./`, or that is a
      path in the project;
    - a word with a `/` or a `.` that is a path in the project (_project_path).
    This narrows "looks like a path" (DECISIONS, Failures, lessons and blocks): a dotted code name
    (`gateway.dispatch`) or a word like `and/or` isn't one, so only what is there in the project counts."""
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
