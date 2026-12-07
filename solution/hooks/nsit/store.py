"""The rule store (DECISIONS §1, §7, §8): rule files in `.claude/rules/nsit/`, machine fields in
`.claude/never-say-it-twice/state.json`. Only hook scripts write here (§3).

`add` refuses exact duplicates on normalised text. `until` and `anchor` are stored raw (scrubbed) and unused until
a later slice needs them. `guard` is checked (guards.clean) and read by the PreToolUse hook (§12); `set_guard`
fills a missing one, and one-use grants (`nsit allow rN`, §13) are kept in state.json and logged in log.md.
"""

import contextlib
import json
import os
import re
import tempfile

from . import guards, scrub, tags

try:
    import fcntl
except ImportError:  # not on every platform: the plugin still runs, and grants go without a lock (_locked)
    fcntl = None

RULES_DIR = ".claude/rules/nsit"
STATE_DIR = ".claude/never-say-it-twice"
STATE_FILE = STATE_DIR + "/state.json"
LOG_MD = STATE_DIR + "/log.md"
LOCK_FILE = STATE_DIR + "/.lock"
PROJECT_FILE = "project.md"
# Task rules (job 3): for a kind of work wherever it lands. Outside .claude/rules/, so nothing loads them at launch;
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
# Moment rules (job 3) share tasks.md: `start` (session start), `stop` (before a turn that changed files ends) or a
# command pattern (before the first matching call of a session).
_AT = "  applies at: "

_ID = re.compile(r"<!-- nsit:(r(\d+)) -->")
_GLOB_CHARS = re.compile(r"[*?\[\]{}]")
_SAID = re.compile(r"\bsaid\s*:", re.IGNORECASE)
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
    """Text Claude wrote (rule, why): one line, and unable to pose as the source, which only the hook writes (§6)."""
    return _SAID.sub("said -", _one_line(text))


def _empty(text):
    return not re.search(r"\w", text.replace(scrub.REDACTED, ""))


def _read(path, errors="replace"):
    """A file's text, or None if it doesn't exist. Rule files are read leniently: a stray invalid byte in a
    hand-edited file must not stop every save (it becomes U+FFFD if that file is rewritten)."""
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
    surrogate, from a JSON escape) becomes `?` rather than failing the write."""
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
    """[(project-relative path, absolute path)] of every rule file: the area files and project.md, then tasks.md."""
    rules_dir = os.path.join(root, RULES_DIR)
    out = [
        (RULES_DIR + "/" + n, os.path.join(rules_dir, n))
        for n in (sorted(os.listdir(rules_dir)) if os.path.isdir(rules_dir) else [])
        if n.endswith(".md")
    ]
    tasks = os.path.join(root, TASKS_FILE)
    if os.path.isfile(tasks):
        out.append((TASKS_FILE, tasks))
    return out


def task_rules(root):
    """[{"id", "text", "why", "cues", "moment"}] for every rule in tasks.md, read from the file (the `.md` wins, §7),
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
            rule["why"] = line.strip()[4:].split(" · said:")[0].strip()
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
    to read it first (the recall fix, DECISIONS "Build slices"). A scoped file loads only on a Read, Edit or Write
    of a match; project.md loads at launch, so this is what's there before Claude touches anything in scope. The
    lines are `* ` bullets: a `- ` line is a rule, to the store and the graders. The file is named as it is on
    disk, never scrubbed: the store made the name from a glob it had scrubbed already, and a scrub of the name
    could match the slug (`sk_learn/…` -> `sk-learn-…`) and point to a file that isn't there."""
    lines = []
    for n in sorted(os.listdir(rules_dir)) if os.path.isdir(rules_dir) else []:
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


def _load_state(root):
    """(state, note). A state.json that can't be read is set aside (`_set_aside`) and rebuilt empty: the rule
    files win (§7), and ids carry on from them. The note says so, for the caller to log."""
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
        state, note = {}, f"state.json was unreadable ({type(e).__name__}); moved to {kept} and rebuilt"
    state.setdefault("version", 1)
    state.setdefault("next_id", 1)
    state.setdefault("rules", {})
    return state, note


def add(root, items, today):
    """Keep each item (scope list, text, why, said, until, anchor, guard). Returns one result per item, in order:
    {"ok", "id", "file", "reason", "note"}. Each rule file and state.json is written at most once per call (§8).
    `note` is set on the first result when state.json had to be rebuilt. No items: nothing is read or written.
    `today` must be a YYYY-MM-DD date, or every item is refused: it is written into the rule line as it is."""
    if not items:
        return []
    if not isinstance(today, str) or not _DATE.fullmatch(today):
        return [{"ok": False, "id": None, "file": None, "reason": "unusable date", "note": None} for _ in items]
    rules_dir = os.path.join(root, RULES_DIR)
    seen, top = _existing(root)
    state, note = _load_state(root)
    next_id = max(int(state["next_id"]), top + 1)
    globs_by_file, appended, results = {}, {}, []
    for it in items:
        text, why, said = _claude_text(it.get("text")), _claude_text(it.get("why")), _one_line(it.get("said"))
        globs = tags.valid_globs(it.get("scope"))  # checked here too: the store never trusts its caller
        when = tags.moment(it.get("moment")) if it.get("moment") is not None else None
        reason = None
        if globs is None:
            reason = "unsafe or empty scope"
        elif it.get("moment") is not None and (when is None or globs != ["*"]):
            reason = "unusable moment"
        elif _empty(said):
            reason = "no source: the excerpt of what was said is missing"
        elif _empty(text) or _empty(why):
            reason = "nothing left after scrubbing"
        elif normalise(text) in seen:
            reason = f"duplicate of {seen[normalise(text)] or 'an existing rule'}"
        if reason:
            results.append({"ok": False, "id": None, "file": None, "reason": reason, "note": None})
            continue
        assert globs is not None
        globs = [scrub.scrub(g, bare=False) for g in globs]  # a glob is a path: never redacted out of its scope
        rid = f"r{next_id}"
        next_id += 1
        seen[normalise(text)] = rid
        # checked here too; a task in one folder stays in that folder's file (it already applies only there)
        cues = tags.cues(", ".join(it["task"])) if isinstance(it.get("task"), list) else None
        task_rule = bool(cues or when) and globs == ["*"]
        name = TASKS_FILE if task_rule else _file_for(rules_dir, globs, globs_by_file)
        quoted = said.replace('"', "'")
        line = f'  why: {why} · said: "{quoted}" (you, {today})'
        if it.get("until"):
            line += " · until: " + _one_line(it["until"])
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
        results.append({"ok": True, "id": rid, "file": rel, "reason": None, "note": None, "guard": guard})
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
    return results


def _write_state(root, state):
    write_file(os.path.join(root, STATE_FILE), json.dumps(state, indent=2, sort_keys=True) + "\n")


@contextlib.contextmanager
def _locked(root):
    """One writer at a time for the read-change-write of a grant: tool calls made together can run their
    PreToolUse hooks at the same time, and one grant must let only one of them through. Where Python has no
    `fcntl`, there is no lock: two calls made together could then share one grant (accepted)."""
    path = os.path.join(root, LOCK_FILE)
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
    """{"id", "file", "text", "why"} for kept rule `rid`, read from its rule file under `<!-- nsit:rid -->` (the `.md`
    wins, §7), or None when no rule file holds it."""
    marker = f"<!-- nsit:{rid} -->"
    for rel, path in rule_files(root):  # task rules too, or a task rule's guard would never block
        bullet = why = None
        for line in (_read(path) or "").splitlines():
            if line.startswith("- "):
                bullet, why = line[2:].strip(), None
            elif line.strip().startswith("why:") and bullet is not None:
                why = line.strip()[4:].split(" · said:")[0].strip()
            elif line.strip() == marker and bullet is not None:
                return {"id": rid, "file": rel, "text": bullet, "why": why or ""}
    return None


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


def set_guard(root, rid, guard):
    """Give kept rule `rid` a guard. Only a rule without one: a tag never changes or removes a guard, so Claude
    can't disarm one. Returns (ok, message)."""
    clean = guards.clean(guard)
    if clean is None:
        return False, f"guard for {rid} refused: not a usable guard"
    found = rule_for(root, rid)
    if found is None:
        return False, f"guard for {rid} refused: no kept rule {rid}"
    with _locked(root):
        state, note = _load_state(root)
        entry = state["rules"].get(rid)
        if not isinstance(entry, dict):  # a lost entry (DECISIONS, "Known and accepted"): rebuilt from the file
            entry = state["rules"][rid] = {"file": found["file"]}
        if entry.get("guard"):
            return False, f"guard for {rid} refused: it has one already"
        entry["guard"] = clean
        _write_state(root, state)
    return True, (note + "; " if note else "") + f"guard {clean} kept for {rid}"


def _log_md(root, line, today):
    """Append one scrubbed line to log.md, the person-readable record of grants (§13)."""
    path = os.path.join(root, LOG_MD)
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
    """Record a one-use grant for guarded rule `rid` in this session (`nsit allow rN`, §13). Returns (ok, message)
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


def take_grant(root, rid, session_id, what, today):
    """Use up this session's grant for `rid`, if there is one. True when the action may go through."""
    with _locked(root):
        state, _ = _load_state(root)
        grants = _grants(state)
        g = grants.get(rid)
        if not isinstance(g, dict) or g.get("session") != session_id:
            return False
        del grants[rid]
        state["grants"] = grants
        _write_state(root, state)
        _log_md(root, f"{rid}: the allowed use went to {what}", today)
    return True
