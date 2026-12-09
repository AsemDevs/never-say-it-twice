"""The rule store (DECISIONS, Where rules live; One place for each fact; Rule format): rule files in
`.claude/rules/nsit/`, machine fields in `.claude/never-say-it-twice/state.json`. Only hook scripts write here.

`add` keeps the store small (DECISIONS, Keeping it small): it refuses a rule over the size caps, a duplicate by word
overlap (dedupe.py) of a kept rule whose scope meets it or of a hand-written CLAUDE.md line, and a contradiction of a
kept rule unless the item `replace`s it; a contradiction of a hand-written line is kept and named, for a proposal
(proposals.py). A `replace` retires the rule it replaces. `until` and `anchor` are stored raw (scrubbed); expiry.py
checks them at session start. `guard` is checked (guards.clean) and read by the PreToolUse hook; `set_guard`
fills a missing one, and one-use grants (`nsit allow rN`) are kept in state.json and logged in log.md.
A rule learned from a failure carries its `lesson` (the failed and the working command), and its source line is
written from it. `retire` is the one way a rule ends: the rule moves to retired.md with why and
when, and its state goes in the same write, so nothing it blocked stays blocked.
"""

import contextlib
import datetime
import json
import os
import re
import tempfile

from . import dedupe, expiry, guards, handwritten, scrub, tags

try:
    import fcntl
except ImportError:  # not on every platform: the plugin still runs, and grants go without a lock (_locked)
    fcntl = None

RULES_DIR = ".claude/rules/nsit"
STATE_DIR = ".claude/never-say-it-twice"
STATE_FILE = STATE_DIR + "/state.json"
LOG_MD = STATE_DIR + "/log.md"
RETIRED_MD = STATE_DIR + "/retired.md"
LOCK_FILE = STATE_DIR + "/.lock"
PROJECT_FILE = "project.md"
# Task rules: for a kind of work wherever it lands. Outside .claude/rules/, so nothing loads them at launch;
# UserPromptSubmit brings one in when the prompt holds a cue word, and project.md's pointer names the task and file.
TASKS_FILE = STATE_DIR + "/tasks.md"
KEPT_BY = "Kept by never-say-it-twice."
PROJECT_HEADER = "# Project\nApplies everywhere in this project. " + KEPT_BY + "\n\n"
TASKS_HEADER = (
    "# Task rules\nEach applies to the kind of work its cue words name, or at the moment it names, in any folder. "
    + KEPT_BY
    + "\n\n"
)
_APPLIES = "  applies when: "
# Moment rules share tasks.md: `start` (session start), `stop` (before a turn that changed files ends) or a
# command pattern (before the first matching call of a session).
_AT = "  applies at: "
RETIRED_HEADER = (
    "# Retired rules\nRules that ended, with why and when. Nothing here is loaded or enforced. " + KEPT_BY + "\n\n"
)
LESSON_SOURCE = "learned from a failure:"
# Size caps: a rule is at most two lines, its text and its why each at most MAX_TEXT characters; an area file
# holds MAX_AREA rules, project.md MAX_PROJECT, and the store MAX_ALL (task rules count toward that one only).
MAX_TEXT = 200
MAX_PROJECT = 10
MAX_AREA = 12
MAX_ALL = 60

_ID = re.compile(r"<!-- nsit:(r(\d+)) -->")
_GLOB_CHARS = re.compile(r"[*?\[\]{}]")
# the sources only the hook writes: `said:` and the lesson's
_SOURCE = re.compile(r"\b(said|learned from a failure)\s*:", re.IGNORECASE)
_WHY_END = re.compile(r" · (?:said|learned from a failure):")
# Words that mention a password, token, key or secret are not quoted at all; who and when stay.
NOT_QUOTED = "[not quoted: it mentions a secret]"
_SAID = re.compile(r' · said: (?:"(.*)"|' + re.escape(NOT_QUOTED) + r") \([^()]*, \d{4}-\d{2}-\d{2}\)")  # (who, date)


def quoted(words, whole_mentions=False):
    """The person's words in quotes for a source line, or NOT_QUOTED when they mention a secret. `whole_mentions`:
    the whole prompt the words were cut from mentions one (main.on_prompt), as the excerpt may leave it out."""
    if whole_mentions or scrub.mentions_secret(words):
        return NOT_QUOTED
    return '"' + words.replace('"', "'") + '"'


_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def normalise(text):
    """Lower case, punctuation dropped, whitespace collapsed: two rules equal under this are duplicates."""
    return " ".join(re.sub(r"[^\w\s]", " ", text.lower()).split())


def area_name(globs):
    """A file name for a glob set, from the first glob's literal folders (`src/api/**/*.ts` -> `src-api`), else
    its extension (`*.py` -> `py-files`), else `area`."""
    parts = globs[0].split("/")
    words = [p for p in parts if p and not _GLOB_CHARS.search(p)]
    name = "-".join(words)
    if not name:
        ext = _GLOB_CHARS.sub("", parts[-1]).strip(".")
        name = ext + "-files" if ext else ""
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:60].strip("-")
    return slug or "area"


def _flat(text):
    """On one line, unable to open or close an HTML comment."""
    text = " ".join((text or "").split())
    while "<!--" in text or "-->" in text:
        text = text.replace("<!--", "<!-").replace("-->", "->")
    return text


def _one_line(text):
    """Scrubbed, on one line, unable to open or close an HTML comment."""
    return _flat(scrub.scrub(text or ""))


def _claude_text(text):
    """Text Claude wrote (rule, why): one line, and unable to pose as the source, which only the hook writes."""
    return _SOURCE.sub(lambda m: m.group(1) + " -", _one_line(text))


_WHO_MAX = 60


def _who(name):
    """Who said it, for the source line: the git user name as one plain line that can't end the source's
    parentheses, start another field or pose as a source, at most 60 characters; "you" when nothing is left."""
    if not isinstance(name, str):
        return "you"
    name = _claude_text(name)  # scrubbed first, while a `password: …` still reads as one
    for a, b in (('"', "'"), ("·", "-"), ("(", ""), (")", ""), (":", "")):
        name = name.replace(a, b)
    name = name[:_WHO_MAX].strip()
    return name if not _empty(name) else "you"


# a lesson's optional folders: where the failed and the working command ran, when a cd before them was skipped
_LESSON_FOLDERS = ("failed_in", "worked_in")


def _command(text):
    """A command in a lesson: scrubbed, on one line, without backticks (it is shown in them), at most 200
    characters; "" when nothing is left."""
    if not isinstance(text, str):
        return ""
    return _one_line(text.replace("`", ""))[:200].strip()


def _empty(text):
    return not re.search(r"\w", text.replace(scrub.REDACTED, ""))


OWN_DIRS = (RULES_DIR, STATE_DIR)


class LinkRefused(OSError):
    """A path in the plugin's own folders goes through a symbolic link, so it is neither read nor written."""


def _refuse(name):
    # the project's own name for it: never where the link points
    raise LinkRefused(f"{name} is a symbolic link: never-say-it-twice reads and writes no link there")


def _editor_lock(name):
    """Emacs's `.#<name>`, a dangling link it keeps beside a file with unsaved changes: never a store file, so it is
    neither checked nor read (else editing a rule file by hand would turn the plugin off until the save)."""
    return name.startswith(".#")


def _refuse_store_links(root):
    """LinkRefused when `.claude`, `.claude/rules`, either own folder, or any entry in either own folder is a link
    (an editor's lock aside): the whole store is checked at its first touch, so a link found late never leaves half
    a change (a rule taken out of its file before retired.md refuses, a proposal settled before log.md refuses)."""
    for rel in (".claude", ".claude/rules") + OWN_DIRS:
        if os.path.islink(os.path.join(root, rel)):
            _refuse(rel)
    for rel in OWN_DIRS:
        folder = os.path.join(root, rel)
        if os.path.isdir(folder):
            with os.scandir(folder) as entries:
                for entry in entries:
                    if entry.is_symlink() and not _editor_lock(entry.name):
                        _refuse(rel + "/" + entry.name)


def refuse_links(path):
    """Raise LinkRefused when `path` is in `.claude/rules/nsit` or `.claude/never-say-it-twice` and the store holds a
    symbolic link (_refuse_store_links) or any part of `path` from `.claude` down is one, a dangling link too. A
    cloned repo can ship one, and following it would write outside the project or copy a file from elsewhere into
    it. A link above `.claude` (a project reached through one, as macOS's /tmp) is not looked at. Paths elsewhere
    pass."""
    parts = os.path.abspath(path).split(os.sep)
    for i, part in enumerate(parts):
        rest = "/".join(parts[i:])
        if part != ".claude" or not any(rest == d or rest.startswith(d + "/") for d in OWN_DIRS):
            continue
        _refuse_store_links(os.sep.join(parts[:i]) or os.sep)
        for j in range(i, len(parts)):
            if os.path.islink(os.sep.join(parts[: j + 1])):
                _refuse("/".join(parts[i : j + 1]))
        return


def _read(path, errors="replace"):
    """A file's text, or None if it doesn't exist. Rule files are read leniently: a stray invalid byte in a
    hand-edited file must not stop every save (it becomes U+FFFD if that file is rewritten). A path through a link
    in the plugin's own folders raises LinkRefused (refuse_links)."""
    refuse_links(path)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8", errors=errors) as f:
        return f.read()


def _set_aside(path):
    """Move a broken file to `<name>.broken` (or `.broken-2`, …): earlier copies are never overwritten."""
    n, target = 1, path + ".broken"
    while os.path.exists(target):
        n += 1
        target = f"{path}.broken-{n}"
    os.replace(path, target)
    return os.path.basename(target)


def _new_file_mode():
    mask = os.umask(0)
    os.umask(mask)
    return 0o666 & ~mask


def write_file(path, text):
    """Write atomically, so a crash never leaves half a file. Keeps an existing file's mode; a new file gets the
    normal mode for the umask (mkstemp alone would make it owner-only). A character UTF-8 can't hold (a lone
    surrogate, from a JSON escape) becomes `?` rather than failing the write. A path through a link in the plugin's
    own folders raises LinkRefused, before any folder is made (refuse_links)."""
    refuse_links(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = os.stat(path).st_mode & 0o777 if os.path.exists(path) else _new_file_mode()
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".nsit-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as f:
            f.write(text)
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def _paths_of(text):
    """The `paths:` globs of a rule file, ["*"] without frontmatter."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ["*"]
    paths, in_paths = [], False
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("paths:"):
            in_paths = True
        elif in_paths and line.strip().startswith("- "):
            paths.append(line.strip()[2:].strip().strip("'\""))
        elif line.strip():
            in_paths = False
    return paths or ["*"]


def _body(text):
    """The rules part of a rule file: from the first bullet on."""
    lines = text.splitlines(True)
    for i, line in enumerate(lines):
        if line.startswith("- "):
            return "".join(lines[i:])
    return ""


def _root_of(rules_dir):
    """The project folder of a rules folder (RULES_DIR is three folders deep)."""
    return os.path.dirname(os.path.dirname(os.path.dirname(rules_dir)))


def rule_files(root):
    """[(project-relative path, absolute path)] of every rule file: the area files and project.md, then tasks.md.
    A linked rules folder raises LinkRefused before it is listed; a linked file, when it is read."""
    rules_dir = os.path.join(root, RULES_DIR)
    refuse_links(rules_dir)
    out = [
        (RULES_DIR + "/" + n, os.path.join(rules_dir, n))
        for n in (sorted(os.listdir(rules_dir)) if os.path.isdir(rules_dir) else [])
        if n.endswith(".md") and not _editor_lock(n)
    ]
    tasks = os.path.join(root, TASKS_FILE)
    if os.path.isfile(tasks):
        out.append((TASKS_FILE, tasks))
    return out


def task_rules(root):
    """[{"id", "text", "why", "cues", "moment"}] for every rule in tasks.md, read from the file (the `.md` wins),
    so a rule deleted by hand brings nothing in and blocks nothing. Cue words and the moment are checked again as
    they are read: the file can be edited by hand. A rule with neither usable cue words nor a usable moment is
    skipped."""
    out, rule = [], None
    for line in (_read(os.path.join(root, TASKS_FILE)) or "").splitlines():
        if line.startswith("- "):
            rule = {"text": line[2:].strip(), "why": "", "cues": None, "moment": None}
        elif rule is None:
            continue
        elif line.strip().startswith("why:"):
            rule["why"] = _WHY_END.split(line.strip()[4:])[0].strip()
        elif line.startswith(_APPLIES):
            rule["cues"] = tags.cues(line[len(_APPLIES) :])
        elif line.startswith(_AT):
            rule["moment"] = tags.moment(line[len(_AT) :])
        else:
            m = _ID.search(line)
            if m and (rule["cues"] or rule["moment"]):
                out.append(dict(rule, id=m.group(1)))
            if m:
                rule = None
    return out


def _task_pointer(root):
    """project.md's lines for task rules: the kind of work in the rule's own cue words, and the file, never the rule.
    A moment rule without cue words gets none: its moment brings it in."""
    lines = []
    for r in (r for r in task_rules(root) if r["cues"]):
        work = ", ".join(_flat(scrub.scrub(c)) for c in r["cues"])
        lines.append(f"* `{TASKS_FILE}`, rule {r['id']}: before work on {work}\n")
    if not lines:
        return ""
    return (
        "Some rules apply to a kind of work wherever it happens. Before doing that kind of work, read the rule in "
        "the file named:\n" + "".join(lines) + "\n"
    )


def _pointer(rules_dir):
    """project.md's generated block: one line per scoped rule file on disk, naming the files it covers and saying
    to read it first. A scoped file loads only on a Read, Edit or Write
    of a match; project.md loads at launch, so this is what's there before Claude touches anything in scope. The
    lines are `* ` bullets: a `- ` line is a rule, to the store and the graders. The file is named as it is on
    disk, never scrubbed: the store made the name from a glob it had scrubbed already, and a scrub of the name
    could match the slug (`sk_learn/…` -> `sk-learn-…`) and point to a file that isn't there."""
    lines = []
    for n in sorted(os.listdir(rules_dir)) if os.path.isdir(rules_dir) else []:
        if _editor_lock(n):
            continue
        text = _read(os.path.join(rules_dir, n)) if n.endswith(".md") and n != PROJECT_FILE else None
        globs = _paths_of(text) if text is not None else ["*"]
        if globs != ["*"]:
            # a glob is a path: scrubbed without the bare pass, as at the save, so the pointer names what the file does
            where = ", ".join(f"`{_flat(scrub.scrub(g.replace('`', ''), bare=False))}`" for g in globs)
            lines.append(f"* `{_flat((RULES_DIR + '/' + n).replace('`', ''))}`: files matching {where}\n")
    if not lines:
        return ""
    return (
        "Some rules apply to some files only. Before changing, creating, searching or running anything for those "
        "files, read the rule file that covers them:\n" + "".join(lines) + "\n"
    )


def _header(name, globs, rules_dir):
    if globs == ["*"]:
        return PROJECT_HEADER + _pointer(rules_dir) + _task_pointer(_root_of(rules_dir))
    front = "---\npaths:\n" + "".join(f'  - "{g}"\n' for g in globs) + "---\n"
    where = ", ".join(f"`{g}`" for g in globs)
    return front + f"# {name}\nApplies when working on files matching {where}. {KEPT_BY}\n\n"


def _file_text(rules_dir, name, globs, blocks):
    """A rule file's new text: its generated header, the rules already in it, then `blocks`."""
    body = _body(_read(os.path.join(rules_dir, name)) or "")
    if body and not body.endswith("\n"):
        body += "\n"
    return _header(name[:-3], globs, rules_dir) + body + "".join(blocks)


def _existing(root):
    """{normalised rule text: id} for every kept rule, task rules included, and the highest id number seen."""
    seen, top = {}, 0
    for _, path in rule_files(root):
        current = None
        for line in (_read(path) or "").splitlines():
            if line.startswith("- "):
                current = normalise(line[2:])
                seen.setdefault(current, None)
            m = _ID.search(line)
            if m:
                top = max(top, int(m.group(2)))
                if current is not None and seen.get(current) is None:
                    seen[current] = m.group(1)
    return seen, top


def live_rules(root):
    """[{"id", "text", "file", "scope"}] of every kept rule, read from the rule files (the `.md` wins). A task
    or moment rule, and a project.md rule, apply everywhere: scope ["*"]."""
    out = []
    for rel, path in rule_files(root):
        text = _read(path) or ""
        scope = ["*"] if rel == TASKS_FILE else _paths_of(text)
        bullet = None
        for line in text.splitlines():
            if line.startswith("- "):
                bullet = line[2:].strip()
            m = _ID.search(line)
            if m and bullet is not None:
                out.append({"id": m.group(1), "text": bullet, "file": rel, "scope": scope})
                bullet = None
    return out


def handwritten_lines(root):
    """[(file, line number, text)] of the hand-written instruction files' lines (dedupe.instruction_lines)."""
    out = []
    for rel in handwritten.FILES:
        path = os.path.join(root, rel)
        if os.path.islink(path):  # never followed: it could point anywhere
            continue
        out.extend((rel, n, line) for n, line in dedupe.instruction_lines(_read(path) or ""))
    return out


def _prefix(glob):
    return re.split(r"[*?\[\]{}]", glob, maxsplit=1)[0]


def scopes_overlap(a, b):
    """Whether two glob lists can both apply to one file: everywhere meets anything, and otherwise a glob's literal
    start (`shop/` of `shop/**`) is a start of the other's. Rough, and errs to overlapping."""
    if a == ["*"] or b == ["*"]:
        return True
    return any(_prefix(x).startswith(_prefix(y)) or _prefix(y).startswith(_prefix(x)) for x in a for y in b)


# Files at the root that aren't code: docs and config, dotfiles, names with no extension (README, LICENSE).
_ROOT_NOT_CODE = frozenset(("md", "mdx", "rst", "txt", "toml", "yaml", "yml", "ini", "cfg", "conf", "json", "lock"))


def _counts(path):
    """Whether a project file counts for what a root hand-written line holds for: not in a hidden or generated
    folder, and at the root only when it is code."""
    parts = path.split("/")
    if any(p.startswith(".") or p in handwritten.GENERATED for p in parts[:-1]):
        return False
    if len(parts) > 1:
        return True
    name = parts[0]
    return not name.startswith(".") and "." in name and name.rpartition(".")[2].lower() not in _ROOT_NOT_CODE


def covers_the_project(root, globs, files=None):
    """Whether a rule's scope covers what a hand-written line at the root holds for:
    everywhere, or every code file in the project (_counts). `shop/**` covers it when all the code is in shop/;
    `packages/cli/**` doesn't when packages/core is there too, nor `tests/**` when app.py sits at the root.
    `files` is the turn's expiry.Files (one walk, with its deadline and cap); a walk that stopped early or hit an
    unreadable folder covers nothing."""
    if globs == ["*"]:
        return True
    paths = (files or expiry.Files(root)).files()
    if paths is None:
        return False
    return all(any(guards.glob_match(g, p) for g in globs) for p in paths if _counts(p))


def _clean_check(text, globs, live, replace, lines, apart=None, root=None, files=None):
    """(reason, fields) from comparing a new rule with the kept rules whose scope meets it (but the one it
    replaces) and the hand-written lines. A duplicate or a contradiction of a kept rule refuses it, but a
    contradiction of the rule named `apart` (Claude says it is a different rule that only shares words); a
    duplicate of a hand-written line refuses it; a contradiction of one keeps it and names the line, but only when its scope covers the line's (covers_the_project): otherwise the
    rule is kept beside the line."""
    for r in live:
        if r["id"] == replace or not scopes_overlap(r["scope"], globs):
            continue
        verdict = dedupe.compare(text, r["text"])
        if verdict == "duplicate":
            # `repeat`: the same words and scope; any other duplicate is told back
            repeat = normalise(text) == normalise(r["text"]) and sorted(r["scope"]) == sorted(globs)
            return f"duplicate of {r['id']}", {"duplicate_of": r["id"], "repeat": repeat}
        if verdict == "contradicts" and r["id"] != apart:
            said = _flat(r["text"])[:120]
            reason = (
                f"contradicts {r['id']} ({said}). If it changes {r['id']}, keep it with "
                f'<nsit replace="{r["id"]}" scope="…">the rule | why: the reason</nsit>; if it is a different rule '
                f'that only shares words with {r["id"]}, keep it with apart="{r["id"]}" added to its tag; if it is '
                "the same rule, keep nothing"
            )
            return reason, {"conflicts": r["id"]}
    overrides = None
    covers = None
    for rel, n, line in lines:
        verdict = dedupe.compare(text, line)
        if verdict == "duplicate":
            return f"already said in {rel} line {n}", {"repeat": normalise(text) == normalise(line.lstrip("-* "))}
        if verdict == "contradicts" and overrides is None:
            covers = covers_the_project(root, globs, files) if covers is None else covers
            if covers:
                overrides = {"file": rel, "line": n, "text": line}
    return None, {"overrides": overrides} if overrides else {}


def _full(rel, live, replace):
    """Why a rule can't go into `rel` (a cap is reached), else None. The rule being replaced frees its place."""
    others = [r for r in live if r["id"] != replace]
    here = [r["id"] for r in others if r["file"] == rel]

    def form(rid):
        return f' Fold it into one of them with <nsit replace="{rid}" scope="…">the merged rule | why: …</nsit>, or leave it out.'

    if len(others) >= MAX_ALL:
        listed = ", ".join(r["id"] for r in others[:12])
        return f"the store is full ({MAX_ALL} rules): its rules include {listed}." + form(others[0]["id"])
    name = rel.rsplit("/", 1)[-1]
    cap = MAX_PROJECT if name == PROJECT_FILE else None if rel == TASKS_FILE else MAX_AREA
    if cap is not None and len(here) >= cap:
        return f"{name} is full ({cap} rules): its rules are " + ", ".join(here) + "." + form(here[0])
    return None


def _file_for(rules_dir, globs, globs_by_file):
    """The rule file for a glob set: project.md for everywhere, else an area file. A name already used by a
    different glob set gets a numeric suffix, so an earlier rule's scope never changes. `globs_by_file` holds the
    files chosen so far in this call, which may not exist on disk yet."""
    if globs == ["*"]:
        globs_by_file[PROJECT_FILE] = globs
        return PROJECT_FILE
    base, n = area_name(globs), 1
    while True:
        name = base + (".md" if n == 1 else f"-{n}.md")
        if name != PROJECT_FILE:
            text = _read(os.path.join(rules_dir, name))
            file_globs = globs_by_file.get(name) or (_paths_of(text) if text is not None else None)
            if file_globs is None or file_globs == globs:
                globs_by_file[name] = globs
                return name
        n += 1


# the end a rule line shows: last on its why line, or before a "· replaces:" pointer
_UNTIL = re.compile(r" · until: (.*?)(?: · replaces: [^·]*)?$")


def _rebuilt(root):
    """{rid: entry} rebuilt from the rule files, as far as they show it: the file, the scope (`paths:`, ["*"] for
    project.md and tasks.md), the end the why line shows (`· until: …`), and a task rule's cue words and moment.
    An anchor or a guard is in state.json only, so it is None."""
    tasks = {r["id"]: r for r in task_rules(root)}
    rules = {}
    for rel, path in rule_files(root):
        text = _read(path) or ""
        scope = ["*"] if rel == TASKS_FILE else _paths_of(text)
        until = None
        for line in text.splitlines():
            if line.startswith("- "):
                until = None
            elif line.strip().startswith("why:"):
                m = _UNTIL.search(line.rstrip())
                until = m.group(1).strip() or None if m else None
            m = _ID.search(line)
            if m:
                task = tasks.get(m.group(1)) or {}
                rules[m.group(1)] = {
                    "file": rel,
                    "scope": scope,
                    "until": until,
                    "anchor": None,
                    "guard": None,
                    "task": task.get("cues"),
                    "moment": task.get("moment"),
                }
                until = None
    return rules


REBUILT_LOST = (
    "every guard (a block on a file or a command) and its check, anchor, lesson's commands, date, one-use grant, "
    "allowed run, pending CLAUDE.md proposal, stale line and branch record it held"
)


def _load_state(root):
    """(state, note). A state.json that can't be read is set aside (`_set_aside`) and rebuilt from the rule files
    (`_rebuilt`): the rule files win, and ids carry on from them. The rebuild is written at once, logged in log.md,
    and marked `rebuilt` for the next session start to tell (`take_rebuilt`). The note says so too, for the caller
    to log."""
    path = os.path.join(root, STATE_FILE)
    note = None
    try:
        text = _read(path, errors="strict")
        state = json.loads(text) if text else {}
        if not isinstance(state, dict) or not isinstance(state.get("rules", {}), dict):
            raise ValueError("not a state object")  # noqa: TRY004  logged by name
        int(state.get("next_id", 1))
    # bad JSON and bad UTF-8 are ValueErrors; a null next_id is a TypeError, an infinite one an OverflowError
    except (ValueError, TypeError, OverflowError) as e:
        kept = _set_aside(path)
        rules = _rebuilt(root)
        ids = [int(rid[1:]) for rid in rules]
        state = {"rules": rules, "next_id": max(ids, default=0) + 1, "rebuilt": {"from": kept}}
        note = (
            f"state.json was unreadable ({type(e).__name__}); moved to {kept} and rebuilt from the rule files "
            f"({len(rules)} rules: scope, until, cue words and moment); lost: {REBUILT_LOST}"
        )
        today = datetime.date.today().isoformat()
        _log_md(root, note, today)
        state.setdefault("version", 1)
        _write_state(root, state)
    state.setdefault("version", 1)
    state.setdefault("next_id", 1)
    state.setdefault("rules", {})
    return state, note


def take_rebuilt(root):
    """The session start's one notice that state.json was rebuilt, or None. A broken one is set aside and rebuilt
    here first, so its rules' ends are checked in this same start. The mark is taken off, so it is told once."""
    with _locked(root):
        state, _ = _load_state(root)
        info = state.pop("rebuilt", None)
        if not isinstance(info, dict):
            return None
        _write_state(root, state)
    kept = _one_line(str(info.get("from") or "state.json.broken"))
    return (
        f"never-say-it-twice: the plugin's state.json could not be read and was moved to {kept}. The kept rules "
        "are still in their rule files, and their scope, the ends their lines show, cue words and moments were "
        f"rebuilt from them; {REBUILT_LOST} is lost. Tell the person once, so they can say again any rule that "
        "should block or end with some code."
    )


def add(root, items, today, who=None, files=None):
    """Keep each item (scope list, text, why, said, until, anchor, guard). `who` is the name the source line gives
    for the person who said it (the project's git user name), "you" when it is None. Returns one result per item, in order:
    {"ok", "id", "file", "reason", "note"}. Each rule file and state.json is written at most once per call.
    `note` is set on the first result when state.json had to be rebuilt. No items: nothing is read or written.
    `today` must be a YYYY-MM-DD date, or every item is refused: it is written into the rule line as it is."""
    if not items:
        return []
    if not isinstance(today, str) or not _DATE.fullmatch(today):
        return [{"ok": False, "id": None, "file": None, "reason": "unusable date", "note": None} for _ in items]
    # one lock for the whole read-change-write: a grant used, a guard set or a rule retired by another hook meanwhile
    # would otherwise be written back over. Taken once: a second flock in this process would wait on itself
    with _locked(root):
        return _add(root, items, today, who, files)


def _add(root, items, today, who, files):
    """add, under the caller's lock."""
    rules_dir = os.path.join(root, RULES_DIR)
    seen, top = _existing(root)
    top = max([top] + [int(m.group(2)) for m in _ID.finditer(_read(os.path.join(root, RETIRED_MD)) or "")])
    state, note = _load_state(root)
    next_id = max(int(state["next_id"]), top + 1)
    globs_by_file, appended, results = {}, {}, []
    live, lines = live_rules(root), handwritten_lines(root)
    for it in items:
        text, why, said = _claude_text(it.get("text")), _claude_text(it.get("why")), _one_line(it.get("said"))
        # checked here too, in its one form: the store never trusts its caller
        globs = tags.valid_globs(tags.scope_form(it.get("scope")))
        when = tags.moment(it.get("moment")) if it.get("moment") is not None else None
        lesson = it.get("lesson")
        if lesson is not None:
            lesson = lesson if isinstance(lesson, dict) else {}
            lesson = {
                "failed": _command(lesson.get("failed")),
                "worked": _command(lesson.get("worked")),
                # the folder each ran in, only when a cd before it was skipped (lessons.folder)
                **{k: _command(lesson[k]) for k in _LESSON_FOLDERS if not _empty(_command(lesson.get(k)))},
            }
        replace = it.get("replace") if isinstance(it.get("replace"), str) else None
        reason = None
        if globs is None:
            reason = "unsafe or empty scope"
        elif any(scrub.scrub(g, bare=False) != g for g in globs):
            # kept as `db/[redacted]/**`, a scope would load nowhere, unseen (a project `.env` value does this)
            reason = "the scope holds a value the scrubber drops, so it can't be kept as written"
        elif it.get("moment") is not None and (when is None or globs != ["*"]):
            reason = "unusable moment"
        elif lesson is not None and (_empty(lesson["failed"]) or _empty(lesson["worked"])):
            reason = "a lesson needs the command that failed and the one that worked"
        elif lesson is None and _empty(said):
            reason = "no source: the excerpt of what was said is missing"
        elif _empty(text) or _empty(why):
            reason = "nothing left after scrubbing"
        elif len(text) > MAX_TEXT or len(why) > MAX_TEXT:
            reason = f"too long: a rule is at most two lines, the rule and its why at most {MAX_TEXT} characters each"
        elif replace is not None and replace not in {r["id"] for r in live}:
            reason = f"no kept rule {replace} to replace"
        fields = {}
        entry = state["rules"].get(replace) if replace is not None else None
        guarded = isinstance(entry, dict) and guards.parse(entry.get("guard")) is not None
        if reason is None and guarded and it.get("named") is not True:
            # as for an `end` tag (main._end): Claude's word alone never disarms a guard
            reason = f"{replace} is guarded, and only a prompt that names its id replaces it"
            fields = {"guarded": replace}
        if reason is None and normalise(text) in seen and seen[normalise(text)] != replace:
            copy_of = seen[normalise(text)]
            reason = f"duplicate of {copy_of or 'an existing rule'}"
            fields = {"duplicate_of": copy_of} if copy_of else {}
            # an exact repeat: the same words, and for a kept rule the same scope
            same = [r for r in live if r["id"] == copy_of]
            fields["repeat"] = not copy_of or bool(same and sorted(same[0]["scope"]) == sorted(globs))
        if not reason:
            apart = it.get("apart") if isinstance(it.get("apart"), str) else None
            reason, fields = _clean_check(text, globs, live, replace, lines, apart, root, files)
        # checked here too; a task in one folder stays in that folder's file (it already applies only there)
        cues = tags.cues(", ".join(it["task"])) if isinstance(it.get("task"), list) else None
        if fields.get("repeat") and fields.get("duplicate_of"):
            # a task or moment rule reads as scope "*": a repeat also has the kept rule's task and moment, or widening
            # a push-only rule to always-on was only logged
            kept_as = state["rules"].get(fields["duplicate_of"])
            kept_as = kept_as if isinstance(kept_as, dict) else {}
            fields["repeat"] = (kept_as.get("task") or None) == (cues or None) and (kept_as.get("moment") or None) == (
                when or None
            )
        if not reason:
            globs = [scrub.scrub(g, bare=False) for g in globs]  # a glob is a path: never redacted out of its scope
            task_rule = bool(cues or when) and globs == ["*"]
            name = TASKS_FILE if task_rule else _file_for(rules_dir, globs, dict(globs_by_file))
            reason = _full(TASKS_FILE if task_rule else RULES_DIR + "/" + name, live, replace)
        if reason:
            results.append(dict({"ok": False, "id": None, "file": None, "reason": reason, "note": None}, **fields))
            continue
        assert globs is not None
        rid = f"r{next_id}"
        next_id += 1
        seen[normalise(text)] = rid
        name = TASKS_FILE if task_rule else _file_for(rules_dir, globs, globs_by_file)
        if lesson is not None:
            failed_in = f" in `{lesson['failed_in']}`" if "failed_in" in lesson else ""
            worked_in = f" in `{lesson['worked_in']}`" if "worked_in" in lesson else ""
            source = (
                f"{LESSON_SOURCE} `{lesson['failed']}` failed{failed_in}, `{lesson['worked']}` worked{worked_in} "
                f"({today})"
            )
        else:
            source = f"said: {quoted(said, it.get('said_mentions_secret') is True)} ({_who(who)}, {today})"
        line = f"  why: {why} · {source}"
        if it.get("until"):
            line += " · until: " + _one_line(it["until"])
        if fields.get("overrides"):  # until the proposal is settled, the rule says which line it replaces
            line += f" · replaces: {fields['overrides']['file']} line {fields['overrides']['line']}"
        applies = f"{_APPLIES}{', '.join(cues)}\n" if task_rule and cues else ""
        applies += f"{_AT}{when}\n" if when else ""
        appended.setdefault(name, []).append(f"- {text}\n{line}\n{applies}  <!-- nsit:{rid} -->\n")
        rel = TASKS_FILE if task_rule else RULES_DIR + "/" + name
        guard = guards.clean(it.get("guard"))  # an unusable guard is dropped; the rule is still kept
        state["rules"][rid] = {
            "file": rel,
            "scope": globs,
            "added": today,
            "until": scrub.scrub(it.get("until")),
            "anchor": scrub.scrub_anchor(it.get("anchor")),
            "guard": guard,
            "task": cues,
            "moment": when,
        }
        if lesson is not None:
            state["rules"][rid]["lesson"] = lesson
        result = {"ok": True, "id": rid, "file": rel, "reason": None, "note": None, "guard": guard}
        if replace is not None:
            result["replaced"] = replace
        results.append(dict(result, **fields))
        live = [r for r in live if r["id"] != replace] + [{"id": rid, "text": text, "file": rel, "scope": globs}]
    if note and results:
        results[0]["note"] = note
    if not appended and not note:
        return results
    for name, blocks in appended.items():
        if name == TASKS_FILE:
            path = os.path.join(root, TASKS_FILE)
            body = _body(_read(path) or "")
            write_file(path, TASKS_HEADER + body + ("\n" if body and not body.endswith("\n") else "") + "".join(blocks))
        elif name != PROJECT_FILE:
            write_file(os.path.join(rules_dir, name), _file_text(rules_dir, name, globs_by_file[name], blocks))
    if appended:  # project.md last, so its pointer block lists the scoped files just written
        path = os.path.join(rules_dir, PROJECT_FILE)
        text = _file_text(rules_dir, PROJECT_FILE, ["*"], appended.get(PROJECT_FILE, []))
        if text != _read(path) and (os.path.isfile(path) or text != PROJECT_HEADER):  # header only: nothing to say
            write_file(path, text)
    state["next_id"] = next_id
    write_file(os.path.join(root, STATE_FILE), json.dumps(state, indent=2, sort_keys=True) + "\n")
    for r in results:  # a replaced rule ends through the one retire path, so its guard and moment end with it
        if r.get("replaced"):
            r["retired"] = _retire(root, r["replaced"], f"replaced by {r['id']}", today)[1]
    return results


def _write_state(root, state):
    write_file(os.path.join(root, STATE_FILE), json.dumps(state, indent=2, sort_keys=True) + "\n")


def _locked(root):
    """One writer at a time for a read-change-write of state.json (a grant, an allowed run, a retirement): tool
    calls made together can run their hooks at the same time, and one grant must let only one of them through."""
    return lock(os.path.join(root, LOCK_FILE))


@contextlib.contextmanager
def lock(path):
    """An exclusive `flock` on `path` for the block. Where Python has no `fcntl`, there is no lock: two calls made
    together could then share one grant (accepted). The plugin's own lock file through a link raises LinkRefused
    (refuse_links): opening a dangling link to append would create its target."""
    refuse_links(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if fcntl is None:
        yield
        return
    with open(path, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def rule_for(root, rid):
    """{"id", "file", "text", "why", "said"} for kept rule `rid`, read from its rule file under `<!-- nsit:rid -->`
    (the `.md` wins), or None when no rule file holds it. `said` is the person's quoted words, "" for a lesson."""
    marker = f"<!-- nsit:{rid} -->"
    for rel, path in rule_files(root):  # task rules too, or a task rule's guard would never block
        bullet = why = said = None
        for line in (_read(path) or "").splitlines():
            if line.startswith("- "):
                bullet, why, said = line[2:].strip(), None, None
            elif line.strip().startswith("why:") and bullet is not None:
                why = _WHY_END.split(line.strip()[4:])[0].strip()
                m = _SAID.search(line)
                said = m.group(1) if m else None
            elif line.strip() == marker and bullet is not None:
                return {"id": rid, "file": rel, "text": bullet, "why": why or "", "said": said or ""}
    return None


# the pointer as add() writes it: last on the why line, so a why or a quote holding the same words is never touched
_REPLACES = re.compile(r" · replaces: [^·\n]*? line \d+(?=\r?\n?$)")


def drop_replaces(root, rid):
    """Take the "· replaces: FILE line N" pointer off kept rule `rid`'s source line, once its proposal is settled:
    after that it would name whatever line now has that number. Returns whether a
    file changed."""
    marker = f"<!-- nsit:{rid} -->"
    for _, path in rule_files(root):
        lines = (_read(path) or "").splitlines(True)
        why_at = None
        for i, line in enumerate(lines):
            if line.startswith("- "):
                why_at = None
            elif line.strip().startswith("why:"):
                why_at = i
            elif line.strip() == marker:
                if why_at is None or not _REPLACES.search(lines[why_at]):
                    return False
                lines[why_at] = _REPLACES.sub("", lines[why_at], count=1)
                write_file(path, "".join(lines))
                return True
    return False


def read_state(root):
    """state.json as it is, for a reader that must not change anything (the PreToolUse hook): {} when there is
    none. Raises ValueError when it can't be read; the Stop hook's next save sets it aside."""
    try:
        text = _read(os.path.join(root, STATE_FILE), errors="strict")
        state = json.loads(text) if text else {}
    except UnicodeDecodeError as e:
        raise ValueError(str(e))
    if not isinstance(state, dict) or not isinstance(state.get("rules", {}), dict):
        raise ValueError("state.json is not a state object")  # noqa: TRY004  logged by name, as in _load_state
    return state


def guarded(root):
    """[(rid, parsed guard)] for every rule in state.json with a usable guard. An entry whose rule file no longer
    holds it is left for the caller to check with rule_for, only when its guard matches: reading every rule file on
    every tool call would cost more than the check."""
    out = []
    for rid, entry in sorted(read_state(root).get("rules", {}).items()):
        parsed = guards.parse(entry.get("guard")) if isinstance(entry, dict) else None
        if parsed is not None:
            out.append((rid, parsed))
    return out


MAX_CHECK = 60


def _usable_check(check, parsed):
    """Why a guard's `check` text can't be kept, else None: it needs a file guard, one line of 1 to MAX_CHECK
    characters, and nothing the scrubber would change in any case."""
    if parsed[0] != "file":
        return "a check goes only with a file guard, Edit(glob)"
    if not isinstance(check, str) or not check.strip() or len(check) > MAX_CHECK or "\n" in check or "\r" in check:
        return f"a check is one line of at most {MAX_CHECK} characters"
    if any(scrub.scrub(f) != f for f in (check, check.upper(), check.lower())):
        return "the check holds something the scrubber removes"
    return None


def guard_check(root, rid):
    """The `check` text of rule `rid`'s guard, or None. Raises ValueError as read_state does."""
    entry = read_state(root).get("rules", {}).get(rid)
    check = entry.get("check") if isinstance(entry, dict) else None
    return check if isinstance(check, str) and check else None


def set_guard(root, rid, guard, check=None):
    """Give kept rule `rid` a guard, and with a file guard optionally a `check` text: then only an edit that adds
    that text breaks it (for a second correction of a rule on how code is written). Only a rule without a guard:
    a tag never changes or removes a guard, so Claude can't disarm one. Returns (ok, message)."""
    clean = guards.clean(guard)
    if clean is None:
        return False, f"guard for {rid} refused: not a usable guard, {guards.why_not(guard)}"
    if check is not None:
        problem = _usable_check(check, guards.parse(clean))
        if problem:
            return False, f"guard for {rid} refused: {problem}"
    found = rule_for(root, rid)
    if found is None:
        return False, f"guard for {rid} refused: no kept rule {rid}"
    if check is not None:
        # the check's words must be ones the rule, or the person's words it was kept from, only rule out ("never
        # print()" allows check="print("), so a check can't be so common it blocks every edit, the plain file guard
        # a rule said twice is refused
        named = dedupe.words(check)
        ruled_out = set()
        for source in (found["text"], found.get("said")):
            pos, neg = dedupe.words(source)
            ruled_out |= neg - pos
        if not (named[0] | named[1]) or not (named[0] | named[1]) <= ruled_out:
            return False, f'guard for {rid} refused: the check must be text the rule rules out, like check="print("'
    with _locked(root):
        state, note = _load_state(root)
        entry = state["rules"].get(rid)
        if not isinstance(entry, dict):  # a lost entry (DECISIONS, "Known and accepted"): rebuilt from the file
            entry = state["rules"][rid] = {"file": found["file"]}
        if entry.get("guard"):
            return False, f"guard for {rid} refused: it has one already"
        taught = entry.get("lesson")
        worked = taught.get("worked") if isinstance(taught, dict) else None
        if isinstance(worked, str) and guards.matches(guards.parse(clean), "Bash", {"command": worked}, root):
            return False, f"guard for {rid} refused: it would block the command that worked, `{worked}`"
        entry["guard"] = clean
        if check is not None:
            entry["check"] = check
        _write_state(root, state)
    kept = f"guard {clean} kept for {rid}" + (f", for edits that add `{_flat(check)}`" if check is not None else "")
    return True, (note + "; " if note else "") + kept


def _log_md(root, line, today):
    """Append one scrubbed line to log.md, the person-readable record of grants. Never through a link
    (refuse_links)."""
    path = os.path.join(root, LOG_MD)
    refuse_links(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8", errors="replace") as f:
        if new:
            f.write("# never-say-it-twice log\n\n")
        f.write(f"- {today}: {_one_line(line)}\n")


def _grants(state):
    """state.json's grants, {} when it has none or they aren't an object."""
    grants = state.get("grants")
    return grants if isinstance(grants, dict) else {}


def grant(root, rid, session_id, today):
    """Record a one-use grant for guarded rule `rid` in this session (`nsit allow rN`). Returns (ok, message)
    for the context line."""
    found = rule_for(root, rid)
    with _locked(root):
        state, _ = _load_state(root)
        entry = state["rules"].get(rid)
        if found is None or not isinstance(entry, dict) or guards.parse(entry.get("guard")) is None:
            return False, f"there is no guarded rule {rid}, so there is nothing to allow"
        grants = _grants(state)
        grants[rid] = {"session": session_id, "date": today}
        state["grants"] = grants
        _write_state(root, state)
        _log_md(root, f"{rid}: one use allowed by the person (`nsit allow {rid}`)", today)
    return True, f"one use of {rid} is allowed: the next action its guard would block goes through once"


def take_grant(root, rid, session_id, what, today, use_id=None):
    """take_grants for one rule: True when the action may go through."""
    return not take_grants(root, [rid], session_id, what, today, use_id)


def take_grants(root, rids, session_id, what, today, use_id=None):
    """Use up this session's grants for every rule in `rids`, only when each has one: a call that breaks two guards
    goes through only with both allowed, and a grant is never spent on a call another guard still denies. Returns
    the rules without one, in order: empty when the action may go through (and the grants are spent). With the
    call's `use_id` (tool_use_id), each allowed run is remembered under `allowed_runs`, so its PostToolUse can tell
    whether it worked (settle_run)."""
    with _locked(root):
        state, _ = _load_state(root)
        grants = _grants(state)
        missing = [
            rid for rid in rids if not isinstance(grants.get(rid), dict) or grants[rid].get("session") != session_id
        ]
        if missing:
            return missing
        for rid in rids:
            del grants[rid]
        state["grants"] = grants
        if isinstance(use_id, str) and use_id:
            runs = _runs(state)
            for rid in rids:
                runs[rid] = {"session": session_id, "tool_use_id": use_id, "date": today}
            state["allowed_runs"] = runs
        _write_state(root, state)
        for rid in rids:
            _log_md(root, f"{rid}: the allowed use went to {what}", today)
    return []


def _runs(state):
    """state.json's allowed runs, {} when it has none or they aren't an object."""
    runs = state.get("allowed_runs")
    return runs if isinstance(runs, dict) else {}


def lesson(root, rid):
    """{"failed", "worked"} for a rule learned from a failure, with `failed_in` and `worked_in` when it has them, else
    None. Raises ValueError when state.json can't be read, as read_state does."""
    entry = read_state(root).get("rules", {}).get(rid)
    found = entry.get("lesson") if isinstance(entry, dict) else None
    if isinstance(found, dict) and all(isinstance(found.get(k), str) and found[k] for k in ("failed", "worked")):
        return {
            k: found[k] for k in ("failed", "worked", *_LESSON_FOLDERS) if isinstance(found.get(k), str) and found[k]
        }
    return None


def settle_run(root, use_id, session_id, ok, command, today):
    """The end of a call that `nsit allow` let through. It retires the rule when all of these hold: the call
    worked (`ok`); the rule was learned from a failure (a rule that only forbids something isn't proven wrong by the
    thing working); and the call was the guarded command alone, with no pipe, list, redirect or substitution (`make
    test | tail` exits 0 whatever `make test` does). Otherwise the rule stands. A call that broke several guards
    settles each. Returns a message for the log, or None when the call wasn't an allowed run."""
    if not isinstance(use_id, str) or not use_id or not os.path.isfile(os.path.join(root, STATE_FILE)):
        return None
    with _locked(root):
        state, _ = _load_state(root)
        runs = _runs(state)
        rids = [
            r
            for r, run in sorted(runs.items())
            if isinstance(run, dict) and run.get("tool_use_id") == use_id and run.get("session") == session_id
        ]
        if not rids:
            return None
        for rid in rids:
            del runs[rid]
        state["allowed_runs"] = runs
        _write_state(root, state)
        return "; ".join(_settled(root, state, rid, ok, command, today) for rid in rids)


def _settled(root, state, rid, ok, command, today):
    """settle_run for one rule, under the caller's lock: its message."""
    entry = state["rules"].get(rid)
    parsed = guards.parse(entry.get("guard")) if isinstance(entry, dict) else None
    taught = entry.get("lesson") if isinstance(entry, dict) else None
    failed = taught.get("failed") if isinstance(taught, dict) else None
    # the failing command itself, plus arguments: `make tests` under `Bash(make test*)` proves nothing about it
    plain = (
        isinstance(command, str)
        and isinstance(failed, str)
        and not any(c in command for c in "|;&<>`$()\n")
        and parsed is not None
        and guards.matches(parsed, "Bash", {"command": command}, root)
        and command.split()[: len(failed.split())] == failed.split()
    )
    if not (ok and plain):
        return f"{rid} stands: its allowed run {'worked' if ok else 'failed'}, which doesn't end it"
    why = f"`{_command(command)}` worked after `nsit allow {rid}`"
    return _retire(root, rid, why, today)[1]


def _anchor_path(anchor):
    path = anchor.partition("::")[0].strip()
    while path.startswith("./"):
        path = path[2:]
    return path.rstrip("/")


def _renamed(glob, old, new, on_disk):
    """`glob`, which matched `old`, made to match `new`. Only for a renamed folder are the glob's leading literal
    folders swapped and the rest of the glob kept: `new` ends the way `old` does below them, at the same depth, and
    no file is left under the old folders (so a namesake such as `index.ts` elsewhere never counts; `on_disk` None
    can't tell). Otherwise it is `new` itself, never a glob reaching past it."""
    parts = glob.split("/")
    k = 0
    while k < len(parts) and not _GLOB_CHARS.search(parts[k]):
        k += 1
    tail, new_parts = old.split("/")[k:], new.split("/")
    head = new_parts[: len(new_parts) - len(tail)]
    prefix = "/".join(parts[:k]) + "/"
    emptied = on_disk is not None and not any(p.startswith(prefix) for p in on_disk)
    if k < len(parts) and tail and len(head) == k > 0 and new_parts[k:] == tail and emptied:
        candidate = "/".join(head + parts[k:])
        if guards.glob_match(candidate, new):
            return candidate
    return new


def _folder_of(glob):
    """The literal folders a glob starts with (`src/api` for `src/api/**`), or None when it has no glob part."""
    parts = glob.split("/")
    k = 0
    while k < len(parts) and not _GLOB_CHARS.search(parts[k]):
        k += 1
    return "/".join(parts[:k]) if k < len(parts) else None


def moved_scope(globs, old, new, on_disk):
    """A rule's `paths:` after its anchor moved from the file `old` to `new`, or None to leave it as it is.
    It stays when the rule applies everywhere, when `new` is in it already, and when no glob covered `old` (the scope
    was never about the anchor's file). Otherwise each glob that covered `old` is joined by one that covers `new`
    (`_renamed`), and leaves only when it matches nothing in `on_disk`, the project's files (None: the walk stopped
    early, so nothing leaves). The first file holding the literal may be a caller, a test or a comment, so a wrong
    move only widens where the rule loads. A result that isn't a safe glob set, or that the scrubber would
    change, keeps the scope."""
    if not isinstance(globs, list) or tags.valid_globs(globs) in (None, ["*"]):
        return None
    if _GLOB_CHARS.search(new) or any(guards.glob_match(g, new) for g in globs):  # `app/[id]/x.ts`: not a literal
        return None
    covered = [g for g in globs if guards.glob_match(g, old)]
    if not covered or any(_folder_of(g) == old for g in covered):  # a folder anchor: `src/api/**` and `src/api`
        return None
    # The walk leaves `.claude/` out, so whether a glob there still matches a file can't be told: it stays.
    out = [
        g
        for g in globs
        if g not in covered
        or on_disk is None
        or g.startswith(".claude/")
        or any(guards.glob_match(g, p) for p in on_disk)
    ]
    for g in covered:
        r = _renamed(g, old, new, on_disk)
        if r not in out:
            out.append(r)
    if tags.valid_globs(out) != out or any(scrub.scrub(g, bare=False) != g for g in out):
        return None
    return out


def _move_scope(root, rid, entry, old, new, on_disk):
    """Under the lock: rule `rid`'s block moves to the rule file for its new scope (moved_scope), with its id, and
    `entry` takes the new scope and file. The scope is read from the file the rule is in (the `.md` wins); a rule
    in project.md or tasks.md, or in no file, stays. The new file is written before the old one loses the block, so a
    failure between the two leaves the rule twice, never nowhere. Returns the new scope, or None."""
    found = _find_block(root, rid)
    if not found or not found[0].startswith(RULES_DIR + "/") or found[0] == RULES_DIR + "/" + PROJECT_FILE:
        return None
    _, _, lines, start, end = found
    if os.path.isdir(os.path.join(root, _anchor_path(new))):  # a folder anchor: a scope is for files
        return None
    scope = moved_scope(_paths_of("".join(lines)), _anchor_path(old), _anchor_path(new), on_disk)
    if scope is None:
        return None
    rules_dir = os.path.join(root, RULES_DIR)
    name = _file_for(rules_dir, scope, {})
    write_file(os.path.join(rules_dir, name), _file_text(rules_dir, name, scope, ["".join(lines[start : end + 1])]))
    _remove_block(root, found)
    entry["scope"], entry["file"] = scope, RULES_DIR + "/" + name
    return scope


def move_anchor(root, rid, old, new, on_disk=None):
    """Point rule `rid`'s anchor at where its code is now, only while it still reads `old` (another hook may
    have changed it), and move its `paths:` scope with it (_move_scope). `on_disk` is the project's files, or None
    when they couldn't all be listed. Returns (ok, message, scope): scope is the new `paths:` when it changed."""
    with _locked(root):
        state, _ = _load_state(root)
        entry = state["rules"].get(rid)
        if not isinstance(entry, dict) or entry.get("anchor") != old:
            return False, f"{rid}: its anchor changed meanwhile; not moved", None
        entry["anchor"] = new
        scope = _move_scope(root, rid, entry, old, new, on_disk)
        _write_state(root, state)
    message = f"{rid}: its anchor moved to {_one_line(_anchor_path(new))}"
    if scope:
        message += f"; its rule file is now {entry['file']}, for files matching {', '.join(scope)}"
    return True, message, scope


def set_branch(root, rid, record):
    """Keep rule `rid`'s branch record (expiry.observe_branch: commit ids and a flag, from local git, never text
    from Claude), checked here too: the store never trusts its caller. Returns the line for the log."""
    if expiry.branch_record(record) is None:
        return f"{rid}: not a branch record; not kept"
    with _locked(root):
        state, _ = _load_state(root)
        entry = state["rules"].get(rid)
        if not isinstance(entry, dict):
            return f"{rid}: gone meanwhile; its branch record not kept"
        entry["branch"] = record
        _write_state(root, state)
    return f"{rid}: its branch record now {'has' if record.get('proof') else 'has no'} proof of the branch's own work"


def set_stale(root, items):
    """Keep this session start's stale hand-written lines in state.json, replacing the last list, to be
    turned into proposals. A project with neither a list nor a state.json gets none written."""
    path = os.path.join(root, STATE_FILE)
    if not items and not os.path.isfile(path):
        return
    with _locked(root):
        state, _ = _load_state(root)
        if state.get("stale_lines") == items or (not items and "stale_lines" not in state):
            return
        state["stale_lines"] = items
        _write_state(root, state)


def retire(root, rid, why, today):
    """End rule `rid`: its bullet leaves its rule file for retired.md, with why and when, and its state goes
    (_retire). Returns (ok, message): ok is False when no rule file held it, and its state goes all the same."""
    with _locked(root):
        return _retire(root, rid, why, today)


def _find_block(root, rid):
    """(project-relative path, path, lines, start, end) of rule `rid`'s block in the first rule file holding it:
    `lines[start]` is its bullet and `lines[end]` its id line. None when no rule file holds it."""
    marker = f"<!-- nsit:{rid} -->"
    for rel, path in rule_files(root):  # tasks.md too: a lesson tagged with cue words or a moment is kept there
        lines = (_read(path) or "").splitlines(True)
        start = None
        for i, line in enumerate(lines):
            if line.startswith("- "):
                start = i
            elif line.strip() == marker and start is not None:
                return rel, path, lines, start, i
    return None


def _remove_block(root, found):
    """Take a block `_find_block` found out of its file. A scoped file left without rules is removed, and
    project.md's pointer block follows; a project.md left with nothing to say goes too."""
    rel, path, lines, start, end = found
    rules_dir = os.path.join(root, RULES_DIR)
    rest = lines[:start] + lines[end + 1 :]
    if rel != RULES_DIR + "/" + PROJECT_FILE and not any(x.startswith("- ") for x in rest):
        os.remove(path)
    else:
        write_file(path, "".join(rest))
    project = os.path.join(rules_dir, PROJECT_FILE)
    text = _file_text(rules_dir, PROJECT_FILE, ["*"], [])
    if text == PROJECT_HEADER:
        if os.path.isfile(project):
            os.remove(project)
    elif text != _read(project):
        write_file(project, text)


def _retire(root, rid, why, today):
    """retire, under the caller's lock. The state goes in one write: the rule's entry (its guard, lesson and any
    other machine field) and its id under every other per-rule map in state.json (its grant, its allowed run). A
    scoped file left without rules is removed, and project.md's pointer block follows; a project.md left with
    nothing to say goes too. Every line written to retired.md is scrubbed."""
    marker = f"<!-- nsit:{rid} -->"
    found = _find_block(root, rid)
    if found:
        rel, _, lines, start, end = found
        _remove_block(root, found)
        block = [_one_line(x) for x in lines[start:end]]
        entry = [block[0]] + ["  " + x for x in block[1:]]
        entry.append(f"  retired: {today} · was in {rel} · because: {_one_line(why)}")
        retired = os.path.join(root, RETIRED_MD)
        write_file(retired, (_read(retired) or RETIRED_HEADER) + "\n".join(entry) + f"\n  {marker}\n")
    state, _ = _load_state(root)
    state["rules"].pop(rid, None)
    for value in state.values():
        if isinstance(value, dict):
            value.pop(rid, None)
    _write_state(root, state)
    if not found:
        return False, f"{rid}: no rule file holds it; its state was dropped"
    return True, f"{rid} retired to {RETIRED_MD}: {_one_line(why)}"
