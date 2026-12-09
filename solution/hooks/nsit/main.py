"""The hooks' entry point: `python3 -I -B nsit/main.py <Event>`, with the hook's JSON on stdin.

- SessionStart: the `moment="start"` rules as context (job 3).
- UserPromptSubmit: saves the prompt's excerpt, the date and the prompt_id as this session's note in the
  plugin data folder, and prints the reminder as plain-text context on every prompt; the word list marks the note
  `nominated`, which decides when Stop insists.
  A line `nsit allow rN` records a one-use grant for that guarded rule (DECISIONS, Override). A task rule whose cue
  words the prompt holds comes in as context (job 3). The `/nsit-rules` command, which only shows the kept rules,
  starts a turn that keeps nothing, and none of the words after it are read.
- PreToolUse: denies a call that breaks a guarded rule, on its first break (DECISIONS, Failures, lessons and
  blocks), or would change the plugin's own files, with JSON on stdout. The first call in a session matching a
  command moment is denied once with its rule; a file tool call marks the turn as one that changed files (job 3).
- PostToolUseFailure (Bash): notes the failed command in this turn's lessons record, unless the failure was an
  interrupt or network-like. The error text is only read, never kept.
- PostToolUse (Bash): a *different* command working after a noted failure brings one reminder, as JSON context,
  asking Claude to confirm the lesson in a tag.
- Both: a call that `nsit allow` let through is settled; a lesson's failing command that now works retires the
  rule (store.settle_run).
- Stop: if the note belongs to this turn (same prompt_id), keeps the tags that close the reply, with the
  excerpt as their source, in one store call, so each rule file is written once per turn. A guard, in an add
  tag or a `guard` tag (which fills a missing one), is kept only when this turn's prompt forbids changing files or
  running a command; then a rule kept without one that names a command or a path blocks the stop once. A tag that
  belongs to a paired failure (lessons.pair_for) takes the failure as its source instead, and its guard is built
  from the command that failed, never taken from the tag. A turn that changed files blocks once with the
  `moment="stop"` rules (job 3); every reason goes into one block.

Job 5 (DECISIONS, Hand-written `CLAUDE.md` and rules; Keeping it small):
- SessionStart: stale hand-written lines become proposals, and every pending proposal is listed.
- UserPromptSubmit: a short yes right after a reply that showed proposals applies them; `accept N` / `reject N`
  settle one. A nominated prompt that says a kept rule again (its second correction) is asked for a guard; one that
  changes it is shown the `replace` form.
- PreToolUse: an edit of a line with a pending proposal is denied after the turn that raised it; a guard with a
  `check` blocks only an edit that adds that text.
- PostToolUse (file tools): a pending proposal whose line changed is settled.
- Stop: a kept rule that contradicts a hand-written line raises a proposal, shown to Claude in the one block; a
  refused contradiction asks for `replace`; a rule said again and still unguarded asks for its guard, and a guard
  tag for it counts without forbidding words (a file guard only with a `check`). Each reply's shown proposals open
  the window for the next prompt.

It never blocks by accident: everything is caught, logged as one scrubbed line to stderr and
`$CLAUDE_PLUGIN_DATA/nsit.log`, and it exits 0. stdout carries only what Claude should see: the context lines, a
deny, or a stop block. Claude never sees an exit-0 hook's stderr.
"""

import datetime
import errno
import json
import os
import re
import stat
import sys
import time


def _err(line):
    sys.stderr.buffer.write((line + "\n").encode("utf-8", "replace"))
    sys.stderr.buffer.flush()


# Run as a script under -I, so neither this folder nor the project is on sys.path: add the plugin's hooks folder.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from nsit import (
        dedupe,
        expiry,
        guards,
        handwritten,
        lessons,
        nominate,
        ownfiles,
        proposals,
        scrub,
        shellwatch,
        shellwrite,
        store,
        tags,
    )
except Exception as e:  # noqa: BLE001  a broken install: one plain line, no traceback, and the launcher exits 0
    _err(f"never-say-it-twice: could not load its modules ({type(e).__name__}); off for this hook")
    sys.exit(0)

LOG_FILE = "nsit.log"
SESSIONS_DIR = "sessions"
# The session id becomes a file name, so it must have this shape.
_SESSION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}")
# `nsit allow r3` on a line of its own, any case, with an optional full stop.
_ALLOW = re.compile(r"^[ \t]*nsit[ \t]+allow[ \t]+(r[1-9]\d{0,8})[ \t]*\.?[ \t]*$", re.IGNORECASE | re.MULTILINE)
OWN_DIRS = (store.RULES_DIR, store.STATE_DIR)
OWN_REASON = (
    "never-say-it-twice: only its own hooks write the rule files (.claude/rules/nsit/) and its state "
    "(.claude/never-say-it-twice/). To keep a rule, end your reply with an <nsit add> tag; to look at a rule file, "
    "use Read."
)


class Skip(Exception):
    """Nothing to do for this input; the message says why, for the log."""


def _data_dir():
    """$CLAUDE_PLUGIN_DATA when it's an absolute path, else None: a relative one would land in the project."""
    data = os.environ.get("CLAUDE_PLUGIN_DATA")
    return data if data and os.path.isabs(data) else None


def log(event, message):
    """One scrubbed line to stderr and, when the data folder is usable, to nsit.log."""
    line = " ".join(scrub.scrub(f"never-say-it-twice {event}: {message}").split())
    _err(line)
    data = _data_dir()
    if not data:
        return
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        os.makedirs(data, exist_ok=True)
        with open(os.path.join(data, LOG_FILE), "a", encoding="utf-8", errors="replace") as f:
            f.write(f"{stamp} {line}\n")
    except OSError as e:
        _err(f"never-say-it-twice: could not write {LOG_FILE}: {scrub.scrub(str(e))}")


def _note_path(session_id, suffix=".json"):
    """The session's note file, or another of its files by `suffix`. The session id becomes a file name, so it's
    checked here, where it's used."""
    data = _data_dir()
    if not data:
        raise Skip("CLAUDE_PLUGIN_DATA is not set to an absolute path, so no note can be kept")
    if not isinstance(session_id, str) or not _SESSION_ID.fullmatch(session_id):
        raise Skip("unusable session_id")
    return os.path.join(data, SESSIONS_DIR, session_id + suffix)


# Moment rules (job 3): this turn changed files (a stop rule's moment), and the command moments already shown
# this session (each denies once per session).
CHANGED = ".changed"
SHOWN = ".moments.json"
# The project files this session's file tool calls went ahead on, outside .claude/ (for the wide-scope ask).
TOUCHED = ".touched.json"
MAX_TOUCHED = 500
UNKNOWN = "?"  # a changed path not kept: the scrubber would change it, or the list is full
_FOLDER_NAME = re.compile(r"[\w.-]+")


def _prompt_id(payload):
    """Any non-empty string: it's only compared for equality, and its format is Claude Code's to choose."""
    pid = payload.get("prompt_id")
    if not isinstance(pid, str) or not pid:
        raise Skip("no prompt_id in the input")
    return pid


_WALKS = {}  # root -> expiry.Files: one walk of the project per hook run, shared by its checks


def _files(root):
    """The hook run's one walk of `root`: every check in a run shares it and its one time budget, so SessionStart
    doesn't walk twice. main() logs it when the budget ran out."""
    if root not in _WALKS:
        _WALKS[root] = expiry.Files(root)
    return _WALKS[root]


def _log_skipped(event):
    """One log line when the run's walk ran out of its time budget: the checks that needed every file were skipped."""
    if any(files.out_of_time for files in _WALKS.values()):
        log(
            event,
            f"the project walk ran out of its time budget ({expiry.BUDGET:g} s); checks that need every file "
            "(stale CLAUDE.md lines, gone anchors, whether a scope covers the project) were skipped",
        )


def _project_root(payload):
    """CLAUDE_PROJECT_DIR, else the input's cwd; an absolute folder that exists."""
    root = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd")
    if not isinstance(root, str) or not os.path.isabs(root) or not os.path.isdir(root):
        raise Skip("no usable project folder (CLAUDE_PROJECT_DIR or cwd)")
    return root


def guard_form(rid):
    """How to give rule `rid` a guard after a second correction (job 5): a command, or a check on edits."""
    return (
        f'end your reply with <nsit guard="{rid}">Bash(the command *)</nsit> if it forbids a command, or '
        f'<nsit guard="{rid}" check="the text the code must not gain">Edit(glob of the files it applies to)</nsit> '
        'for how code is written (for example check="print("): then only an edit that adds that text is blocked. '
        "If no guard fits, say so in one line."
    )


def _against_rules(root, prompt):
    """(restated ids, context lines): what a nominated prompt says about the kept rules (job 5). Saying a rule
    again is its second correction, which earns a guard; changing one is a `replace`."""
    state = store.read_state(root)
    restated, lines = [], []
    for r in store.live_rules(root):
        verdict = dedupe.against_prompt(prompt, r["text"])
        entry = state.get("rules", {}).get(r["id"])
        if verdict == "restates":
            restated.append(r["id"])
            if not (isinstance(entry, dict) and entry.get("guard")):
                lines.append(
                    f"never-say-it-twice: this may say rule {r['id']} again ({r['text']}). If it does, the rule is "
                    "kept already: add no new rule for it, and since the person has now said it twice, give it a "
                    f"guard: {guard_form(r['id'])} If it is a different rule, keep that rule as usual."
                )
        elif verdict == "changes":
            lines.append(
                f"never-say-it-twice: this may change rule {r['id']} ({r['text']}). If it does, keep the new rule with "
                f'<nsit replace="{r["id"]}" scope="…">the new rule | why: the reason</nsit>, which ends {r["id"]}.'
            )
    return restated, lines


# A prompt's sentences, for where its time words are: the end ask needs them in the sentence its rule came from (the
# person, 9 Dec: "for now just list which files set off the ask … only ask when the time words are about the rule").
# A sentence ends at `.`, `!` or `?` before a space or the end, or at `;` or a line break: a dot inside a name
# (`logger.debug`, `config.py`) doesn't end one, nor do "e.g." and "i.e.".
_SENTENCE_END = re.compile(r"[.!?]+(?=\s|$)|[;\n]")
_ABBREVIATIONS = re.compile(r"\b(?:e\.g|i\.e|vs|etc)\.", re.IGNORECASE)
_MAX_SENTENCES = 60  # more, and the prompt asks as before (_lasts_sentences): a long prompt's middle can't be judged
_MAX_SENTENCE = 1000  # characters read of one sentence, so the note stays small


def _stems(text):
    positive, negated = dedupe.words(text)
    return positive | negated


def _lasts_sentences(prompt):
    """[{"lasts", "marks"}] for the prompt's sentences: whether it holds time words, and digests of its content words
    without them (never the words: lessons._mark). None when the sentences can't tell which one the time words are
    about, so the stop asks as before: time words alone in their piece ("For now; …"), or in a lead-in ending in `:`
    ("Two rules for now:" before a list), more sentences than are kept, or time words past a sentence's read."""
    out = []
    text = _ABBREVIATIONS.sub(lambda m: m.group(0).replace(".", " "), prompt or "")
    sentences = [s for s in _SENTENCE_END.split(text) if s.strip()]
    if len(sentences) > _MAX_SENTENCES:
        return None
    for whole in sentences:
        sentence = whole[:_MAX_SENTENCE]
        time_words = nominate.lasts_words(whole)
        if len(nominate.lasts_words(sentence)) != len(time_words):
            return None
        stems = _stems(sentence) - _stems(" ".join(time_words))
        if time_words and (not stems or whole.rstrip().endswith(":")):
            return None  # alone in its piece, or a lead-in to what follows ("Two rules for now:" before a list)
        if stems:
            out.append({"lasts": bool(time_words), "marks": sorted(lessons._mark([s]) for s in stems)})
    return out


def _lasts_about(note, text):
    """Whether the prompt's time words are about the rule `text`. Only a prompt whose time words are all loose ones
    ("for now") keeps its sentences; then the sentence sharing the most of the rule's content words must hold them (a
    tie with one that does counts), and a rule sharing no word with any sentence isn't from this prompt. A prompt with
    a condition word (until, while, …), or a note from before this, has no sentences and asks as before."""
    sentences = note.get("lasts_sentences")
    if not isinstance(sentences, list):
        return True
    rule = {lessons._mark([s]) for s in _stems(text)}
    best, about = 0, False
    for s in sentences:
        if not isinstance(s, dict):
            continue
        n = len(rule & set(s.get("marks") or []))
        if n > best:
            best, about = n, s.get("lasts") is True
        elif n == best and n and s.get("lasts") is True:
            about = True
    return about


def on_prompt(payload):
    """Returns the context to print, or None."""
    prompt = payload.get("prompt")
    if not isinstance(prompt, str):
        raise Skip("the input has no prompt text")
    # judged on the whole prompt, not the excerpt, which may start after the sentence naming the secret or stop
    # before it. The note stays on disk between sessions, so then no excerpt is kept, only the marker a source line
    # shows (store.quoted): a secret said in plain words is never written here
    mentions = scrub.mentions_secret(prompt)
    note = {
        "prompt_id": _prompt_id(payload),
        "excerpt": store.NOT_QUOTED if mentions else nominate.excerpt(prompt),
        "mentions_secret": mentions,
        "date": datetime.date.today().isoformat(),
        "forbids": nominate.forbids(prompt),
        "nominated": nominate.hits(prompt),
        "lasts": nominate.lasts(prompt),  # said how long a rule holds: a rule kept with no end gets one ask
    }
    # digests of the prompt's word runs, never its text: Stop checks which commands or rule ids the user named (job 4).
    # For a prompt that mentions a secret, or one the scrubber changes (a URL's credential, with no secret word), they
    # are taken from the scrubbed prompt, so no digest is of a secret the scrubber cuts (a short secret's digest could
    # be guessed back), and naming commands or ids still works; any other prompt's are as before
    scrubbed = scrub.scrub(prompt)
    note["prompt_marks"] = lessons.prompt_marks(scrubbed if mentions or scrubbed != prompt else prompt)
    # which sentence loose time words are in (_lasts_about). Never for a prompt that mentions a secret, nor for one the
    # scrubber would change: a digest of each part of a word (`correct-horse-battery-staple`), or of a password split
    # out of a URL, would be readable with a word list; that prompt asks as before
    sentences = (
        _lasts_sentences(prompt)
        if note["lasts"] and not mentions and not nominate.lasts_firm(prompt) and scrubbed == prompt
        else None
    )
    if sentences is not None:
        note["lasts_sentences"] = sentences
    about = []
    if note["nominated"]:
        try:
            note["restated"], about = _against_rules(_project_root(payload), prompt)
        except (Skip, OSError, ValueError) as e:
            log("UserPromptSubmit", f"kept rules not compared ({e})")
    path = _note_path(payload.get("session_id"))
    try:
        store.write_file(path, json.dumps(note) + "\n")
    except OSError as e:
        raise Skip(f"could not save the prompt note: {e}")
    # Only with a saved note: without one, a tag Claude adds couldn't be kept. On every message, the word list only
    # sets `nominated`, which decides when the Stop hook insists. In real sessions the reminder on every message
    # kept 22 of 30 corrections and 0 of 12 plain requests, where widening the word list kept 10 of 30.
    root = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd")
    return "\n".join([nominate.reminder(prompt, has_rules=_has_rules(root))] + about)


def _has_rules(root):
    """True when state.json holds a kept rule: the end ask comes only then (job 2). state.json alone isn't enough,
    since stale hand-written lines are kept there too. An unusable folder leaves the ask out; a state.json that
    can't be read keeps it in, as a rule may be there, and the Stop hook's next save sets the file aside."""
    if not (isinstance(root, str) and os.path.isabs(root) and os.path.isfile(os.path.join(root, store.STATE_FILE))):
        return False
    try:
        return bool(store.read_state(root).get("rules"))
    except (OSError, ValueError):
        return True


def on_proposals(payload):
    """A short yes right after shown proposals applies them; `accept N` / `reject N` settle one. Returns the
    context lines."""
    prompt = payload.get("prompt")
    if not isinstance(prompt, str):
        return []
    root, today = _project_root(payload), datetime.date.today().isoformat()
    lines = []
    for message in proposals.take_window(root, prompt, today) + proposals.by_number(root, prompt, today):
        log("UserPromptSubmit", message)
        lines.append(f"never-say-it-twice: {message}.")
    return lines


def _load_note(payload):
    path = _note_path(payload.get("session_id"))
    try:
        with open(path, encoding="utf-8") as f:
            note = json.load(f)
    except FileNotFoundError:
        raise Skip("no prompt note for this session; nothing kept")
    except (OSError, ValueError) as e:
        raise Skip(f"the prompt note can't be read ({type(e).__name__}); nothing kept")
    if not isinstance(note, dict) or not all(isinstance(note.get(k), str) for k in ("prompt_id", "excerpt", "date")):
        raise Skip("the prompt note is not a note; nothing kept")
    return note


def on_allow(payload):
    """`nsit allow rN` on a line of its own: a one-use grant for this session. Returns the context lines."""
    prompt = payload.get("prompt")
    ids = list(dict.fromkeys(m.lower() for m in _ALLOW.findall(prompt))) if isinstance(prompt, str) else []
    if not ids:
        return []
    session = payload.get("session_id")
    if not isinstance(session, str) or not _SESSION_ID.fullmatch(session):
        raise Skip("unusable session_id; no grant recorded")
    root = _project_root(payload)
    lines = []
    for rid in ids:
        _, message = store.grant(root, rid, session, datetime.date.today().isoformat())
        log("UserPromptSubmit", message)
        lines.append("never-say-it-twice: " + message + ".")
    return lines


def on_task(payload):
    """Task rules (job 3) whose cue words the prompt holds, as context lines. Read from tasks.md (the `.md` wins)."""
    prompt = payload.get("prompt")
    if not isinstance(prompt, str) or not prompt:
        return []
    lines = []
    for r in (r for r in store.task_rules(_project_root(payload)) if r["cues"]):  # a moment rule may have none
        # at the start of a word, so a cue's other forms count too ("export" in "exports", "refunding" in "refund")
        hit = next((c for c in r["cues"] if tags.cue_in(c, prompt)), None)
        if hit:
            why = f" (why: {r['why']})" if r["why"] else ""
            lines.append(f"never-say-it-twice: rule {r['id']} applies to this work ({hit}): {r['text']}{why}")
    return lines


def _close_window(payload):
    """`/nsit-rules`: the proposal window closes, as at any prompt, and nothing in it is applied: the words after the
    command are never read as a yes (job 5)."""
    proposals.take_window(_project_root(payload), "", datetime.date.today().isoformat())


def _drop_note(payload):
    """`/nsit-rules`: this turn has no prompt note, so it keeps no tag, learns no lesson and asks for none."""
    try:
        os.remove(_note_path(payload.get("session_id")))
    except FileNotFoundError:
        pass


def on_lessons_turn(payload):
    """A new prompt rolls the lessons record over to it at once (lessons.load), so the last turn's failures go to this
    turn only: a turn that ends with no Stop (interrupted, or `/nsit-rules`, which keeps no note) still counts as
    the next turn, and the one after it starts fresh (fix round 1, the unit's review)."""
    path = lessons.record_path(_note_path(payload.get("session_id")))
    if not os.path.isfile(path):
        return []
    with lessons.locked(path):
        lessons.save(path, lessons.load(path, _prompt_id(payload)))
    return []


def on_new_turn(payload):
    """A new prompt starts a new turn: no files changed in it yet (the stop moment's mark is cleared)."""
    path = _note_path(payload.get("session_id"), CHANGED)
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
    # a listing whose call never finished (denied, interrupted) is no use to anything after it
    folder, mine = os.path.dirname(path), payload["session_id"] + SHELL
    for name in os.listdir(folder) if os.path.isdir(folder) else []:
        if name.startswith(mine):
            os.remove(os.path.join(folder, name))
    return []


def on_endings(payload):
    """SessionStart (job 2): rules whose end has come or whose anchor is gone everywhere retire through the
    retire path; anchors found elsewhere move; ends the plugin can't check are asked about; stale lines in a
    hand-written CLAUDE.md are named and kept in state.json. Returns the context lines. Every check shares one
    deadline and one walk of the project, and a check that can't tell changes nothing."""
    root = _project_root(payload)
    today = datetime.date.today().isoformat()
    files = _files(root)
    lines = []
    try:  # first: a broken state.json is rebuilt here, so its rules' ends are checked below
        rebuilt = store.take_rebuilt(root)
    except OSError as e:
        log("SessionStart", f"state.json couldn't be checked for a rebuild ({type(e).__name__})")
        rebuilt = None
    if rebuilt:
        log("SessionStart", "state.json was rebuilt; told once")
        lines.append(rebuilt)
    try:
        rules = store.read_state(root).get("rules", {})
    except (OSError, ValueError) as e:
        log("SessionStart", f"state.json can't be read ({type(e).__name__}); no rule's end checked")
        rules = {}
    for d in expiry.review(root, rules, today, files=files, deadline=files.deadline):
        rid, rule = d["id"], store.rule_for(root, d["id"])
        if d["action"] == "retire":
            ok, message = store.retire(root, rid, d["reason"], today)
            log("SessionStart", message)
            if ok and rule:
                lines.append(
                    f"never-say-it-twice: rule {rid} has ended ({d['reason']}) and no longer applies: {rule['text']}"
                )
        elif d["action"] == "move":
            ok, message, scope = store.move_anchor(root, rid, rules[rid].get("anchor"), d["anchor"], files.files())
            log("SessionStart", message)
            if ok and rule:
                now = f", so it now applies to files matching {', '.join(f'`{g}`' for g in scope)}" if scope else ""
                lines.append(
                    f"never-say-it-twice: rule {rid} still applies; the code it depends on is now in {d['path']}"
                    f"{now}: {rule['text']}"
                )
        elif d["action"] == "record":
            log("SessionStart", store.set_branch(root, rid, d["record"]))
        elif d["action"] == "ask" and rule:
            lines.append("never-say-it-twice: " + expiry.ask_line(rid, d["until"], rule["text"]))
        elif d["action"] == "unchecked":
            log("SessionStart", f"{rid}: its end wasn't checked: {d['reason']}")
    stale = handwritten.stale_lines(root, files)
    store.set_stale(root, stale)
    lines += ["never-say-it-twice: " + handwritten.context_line(s) for s in stale]
    return lines


def on_start(payload):
    """SessionStart: the `moment="start"` rules (job 3), as context lines, read from tasks.md."""
    lines = []
    for r in store.task_rules(_project_root(payload)):
        if r["moment"] == "start":
            why = f" (why: {r['why']})" if r["why"] else ""
            lines.append(f"never-say-it-twice: rule {r['id']} applies to every session: {r['text']}{why}")
    return lines


NOTE_DAYS = 7  # a session's notes untouched this long are removed at the next session start


def _old_notes(fd, own):
    """How many notes on_old_notes removed from the open notes folder `fd`, keeping session `own`'s."""
    newest, files = {}, {}
    for name in os.listdir(fd):
        session = name.split(".", 1)[0]
        if session == own or name.endswith(".lock"):
            continue
        try:
            st = os.stat(name, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:  # another session removed it first
            continue
        if stat.S_ISREG(st.st_mode):
            newest[session] = max(newest.get(session, 0), st.st_mtime)
            files.setdefault(session, []).append(name)
    cut = time.time() - NOTE_DAYS * 24 * 60 * 60
    removed = 0
    for session, names in files.items():
        if newest[session] >= cut:
            continue
        for name in names:
            try:
                os.unlink(name, dir_fd=fd)
            except FileNotFoundError:
                continue
            removed += 1
    return removed


def on_old_notes(payload):
    """SessionStart: the notes of a session none of whose notes a write has touched for NOTE_DAYS days are removed,
    so they don't pile up. A session is judged by its newest note, so a long-running one keeps every note, the ones
    written once included. Only plain files directly in the notes folder, never a link, a folder or a lock file,
    never the starting session's own (a resumed session keeps its notes), and nothing when the notes folder is itself
    a link or not a folder (logged). Logs how many."""
    data = _data_dir()
    if not data:
        return
    sid = payload.get("session_id")
    own = sid if isinstance(sid, str) and _SESSION_ID.fullmatch(sid) else None
    folder = os.path.join(data, SESSIONS_DIR)
    # opened once without following a link, and everything below goes through that handle, so a link put in its
    # place later can't send a remove elsewhere; what a link points at isn't ours
    try:
        fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except FileNotFoundError:
        return
    except OSError as e:
        if e.errno in (errno.ENOTDIR, errno.ELOOP):
            log("SessionStart", "old session notes not cleaned: the notes folder is a link or not a folder")
            return
        raise
    try:
        removed = _old_notes(fd, own)
    finally:
        os.close(fd)
    if removed:
        log("SessionStart", f"{removed} session notes older than {NOTE_DAYS} days removed")


def on_start_proposals(payload):
    """SessionStart: stale hand-written lines become proposals, and every pending one is listed (job 5)."""
    root = _project_root(payload)
    return proposals.start_lines(root, datetime.date.today().isoformat(), _files(root))


def on_edited(payload):
    """PostToolUse on a file tool: a pending proposal whose line that edit changed is settled."""
    for message in proposals.settle_gone(_project_root(payload), datetime.date.today().isoformat()):
        log("PostToolUse", message)


def _read_shown(path):
    try:
        with open(path, encoding="utf-8") as f:
            shown = json.load(f)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as e:
        raise Skip(f"the shown moments can't be read ({type(e).__name__}); no moment checked")
    return shown if isinstance(shown, list) else []


def _said(rules):
    """Moment rules as one line each: `Rule rN: the rule (why: the reason).`"""
    return " ".join(f"Rule {r['id']}: {r['text']}" + (f" (why: {r['why']})." if r["why"] else ".") for r in rules)


def _moment_command(payload, tool, tool_input, root):
    """The deny reason for the first call in this session that matches a command moment (job 3), else None. The
    deny is the moment: a PreToolUse context would come too late. It denies once per rule per session, and
    only once it has recorded that: a mark that can't be written would deny every call."""
    rules = [r for r in store.task_rules(root) if r["moment"] not in (None, "start", "stop")]
    hits = [r for r in rules if guards.matches(guards.parse(r["moment"]), tool, tool_input, root)]
    if not hits:
        return None
    path = _note_path(payload.get("session_id"), SHOWN)
    shown = _read_shown(path)
    new = [r for r in hits if r["id"] not in shown]
    if not new:
        return None
    try:
        store.write_file(path, json.dumps(shown + [r["id"] for r in new]) + "\n")
    except OSError as e:
        raise Skip(f"could not record the shown moment ({e}); not denied")
    log("PreToolUse", "moment " + ", ".join(r["id"] for r in new) + " shown")
    said = _said(new)
    return (
        f"never-say-it-twice: a rule applies before this command. {said} Do that first if it isn't done, then run "
        "the command again; it won't be stopped a second time this session."
    )


def _mark_changed(payload, tool, root):
    """A file tool call that goes ahead marks this turn as one that changed files: for the stop moment, and for the
    ask after a correction that kept no tag (_no_tag). A Bash call that changes files doesn't count (a known limit:
    a command can't be read for that)."""
    if tool not in guards.FILE_TOOLS:
        return
    path = _note_path(payload.get("session_id"), CHANGED)
    if not os.path.isfile(path):
        store.write_file(path, "")


def _mark_touched(payload, tool, tool_input, root):
    """A file tool call that goes ahead adds its project-relative path to this session's list, outside .claude/.
    Bash calls don't count (as for _mark_changed). A path the scrubber would change is never kept: UNKNOWN stands
    in for it, as it does for every path after MAX_TOUCHED, and a list holding UNKNOWN never brings the ask."""
    if tool not in guards.FILE_TOOLS:
        return
    rel = guards.project_relative(tool_input.get("file_path") or tool_input.get("notebook_path"), root)
    if not rel or rel == ".claude" or rel.startswith(".claude/"):
        return
    path = _note_path(payload.get("session_id"), TOUCHED)
    touched = _touched(path)
    entry = rel if scrub.scrub(rel) == rel and len(touched) < MAX_TOUCHED else UNKNOWN
    if entry not in touched:
        store.write_file(path, json.dumps(touched + [entry]) + "\n")


def _touched(path):
    """The session's list of changed paths; an unreadable or malformed list reads as empty (no ask, never a guess)."""
    try:
        with open(path, encoding="utf-8") as f:
            touched = json.load(f)
    except (OSError, ValueError):
        return []
    return [p for p in touched if isinstance(p, str)] if isinstance(touched, list) else []


def _one_file_folder(root, globs, marks):
    """(path, folder glob) when the rule's one glob is a single file on disk inside a folder, with no wildcard, that
    the prompt never names (lessons.marked: only digests of its words are kept); else None. A file at the top is
    left as it is: its folder is the whole project. Never when the scrubber would change the path, so nothing is
    told that the rule files wouldn't keep."""
    if len(globs) != 1 or not isinstance(marks, dict):
        return None
    path = globs[0]
    bad = any(c in path for c in "*?[]{}\"'` \\") or path.startswith(("/", "./")) or path.endswith("/")
    if not path or bad or "/" not in path or scrub.scrub(path) != path:
        return None
    if not os.path.isfile(os.path.join(root, *path.split("/"))) or lessons.marked(marks, path):
        return None
    return path, path.rsplit("/", 1)[0] + "/**"


def _wider(root, globs, touched):
    """(glob, base, touched subfolders, untouched subfolders) when the rule's one glob is a whole folder, `base/**`,
    that holds every path in `touched` only inside its subfolders and has other subfolders on disk; else None. Only
    that shape, so the narrower `base/sub/**` says the same thing for less: a glob with more after
    its wildcard, several globs, an incomplete list (UNKNOWN) or a folder name that isn't plain letters, digits,
    `_`, `.` and `-`, or that the scrubber would change, never brings the ask."""
    if len(globs) != 1 or not touched or UNKNOWN in touched or not globs[0].endswith("/**"):
        return None
    glob = globs[0]
    base = glob[: -len("/**")]
    if not base or not all(_FOLDER_NAME.fullmatch(n) and scrub.scrub(n) == n for n in base.split("/")):
        return None
    rest = [p[len(base) + 1 :] for p in touched if p.startswith(base + "/")]
    if len(rest) != len(touched) or any("/" not in r for r in rest):
        return None
    inside = sorted({r.split("/", 1)[0] for r in rest})
    folder = os.path.join(root, *base.split("/"))
    try:
        kids = {d for d in os.listdir(folder) if not d.startswith(".") and os.path.isdir(os.path.join(folder, d))}
    except OSError:
        return None
    untouched = sorted(kids - set(inside))
    if untouched and all(_FOLDER_NAME.fullmatch(n) and scrub.scrub(n) == n for n in inside + untouched):
        return glob, base, inside, untouched
    return None


def _what(tool, tool_input, root):
    """A tool call in a few words, for log.md. Scrubbed before it is cut: a cut can leave too little of a secret
    for the scrubber to recognise."""
    if tool == "Bash":
        return "Bash: " + " ".join(scrub.scrub(str(tool_input.get("command") or "")).split())[:120]
    path = tool_input.get("file_path") or tool_input.get("notebook_path")
    return f"{tool} {guards.project_relative(path, root) or path}"


def _own_files(tool, tool_input, root):
    """The deny reason when a call would change the plugin's own files, else None. A file tool on them is
    denied; so is a Bash call with a part that names them, or a folder holding them, and isn't a plain look
    (ownfiles.denies, which judges each part of a joined command by itself). Best-effort: a command can hide a
    path. `nsit allow` never lifts it."""
    if tool in guards.FILE_TOOLS:
        rel = guards.project_relative(tool_input.get("file_path") or tool_input.get("notebook_path"), root)
        # other capitals name the same folder where the disk ignores case (`.Claude/rules/nsit/project.md`)
        rel = rel.casefold() if rel and guards.ignores_case(root) else rel
        if rel and any(rel == d or rel.startswith(d + "/") for d in OWN_DIRS):
            return OWN_REASON
    command = tool_input.get("command")
    if tool != "Bash" or not isinstance(command, str):
        return None
    return OWN_REASON if ownfiles.denies(command, root) else None


def _blocked(root, blocking, spared):
    """The deny reason for a call that breaks guarded rules: each rule that still blocks, with its file, text, why,
    check and lesson, then how the person lets one use through. `spared`: rules this call also breaks whose grant
    is waiting; it is kept, not spent. One rule and nothing spared reads as it always has."""
    parts = []
    for rid, rule, check in blocking:
        why = f" (why: {rule['why']})" if rule["why"] else ""
        learned = store.lesson(root, rid)
        if learned:
            # the folder each ran in, when a cd before it was skipped (lessons.folder)
            failed_in = f" in `{learned['failed_in']}`" if learned.get("failed_in") else " here"
            worked_in = f" in `{learned['worked_in']}`" if learned.get("worked_in") else ""
            learned = (
                f" Learned from a failure: `{learned['failed']}` failed{failed_in} and `{learned['worked']}` "
                f"worked{worked_in}; run `{learned['worked']}`{worked_in or ' instead'}."
            )
        else:
            learned = ""
        adds = f" This edit adds `{check}`, which the rule rules out." if check else ""
        lead = "it breaks" if not parts else "It also breaks"
        parts.append(f"{lead} rule {rid}, kept in {rule['file']}: {rule['text']}{why}.{adds}{learned}")
    kept = (
        f" The allowed use of {guards.joined(spared)} is kept: a call goes through only when every rule it breaks "
        "is allowed."
        if spared
        else ""
    )
    return f"never-say-it-twice blocked this: {' '.join(parts)} {guards.override(*[b[0] for b in blocking])}{kept}"


def _writes_into(parsed, tool, tool_input, root, payload):
    """Whether a Bash call plainly writes into the files a path guard covers (shellwrite), read before the call. What
    it can't read goes through to the check after the call (shellwatch)."""
    command = tool_input.get("command")
    if parsed[0] != "file" or tool != "Bash" or not isinstance(command, str):
        return False
    return shellwrite.writes_into(command, parsed[1], root, payload.get("cwd"))


def _turn_id(payload):
    """This turn's prompt_id: the input's, else the prompt note's; None when neither is there."""
    pid = payload.get("prompt_id")
    if isinstance(pid, str) and pid:
        return pid
    try:
        return _load_note(payload)["prompt_id"]
    except Skip:
        return None


def on_pretool(payload):
    """The deny reason when the call breaks a guarded rule or would change the plugin's own files,
    else None. A guarded break with this session's grant goes through once and uses it up."""
    tool, tool_input = payload.get("tool_name"), payload.get("tool_input")
    if not isinstance(tool, str) or not isinstance(tool_input, dict):
        raise Skip("the input has no tool call")
    root = _project_root(payload)
    reason = _own_files(tool, tool_input, root)
    if reason:
        return reason
    reason = proposals.deny_reason(root, tool, tool_input, _turn_id(payload))
    if reason:
        log("PreToolUse", f"denied {tool} of a line with a pending proposal")
        return reason
    try:
        kept = store.guarded(root)
    except (OSError, ValueError) as e:
        raise Skip(f"state.json can't be read ({type(e).__name__}); no guard checked")
    # a command moment first: its deny asks for a rerun, and a grant taken before it would be spent on a denied call.
    # A moment that can't be checked is logged and the guards still run: it never lets a guarded call through
    try:
        reason = _moment_command(payload, tool, tool_input, root)
    except (Skip, OSError, ValueError) as e:  # tasks.md or the shown mark can't be read or written
        log("PreToolUse", f"moment not checked ({e}); the guards are still checked")
        reason = None
    if reason:
        return reason
    session = payload.get("session_id")
    broken = []  # (rid, rule, check) for every guard this call breaks
    allowed = set()  # rules whose grant this call used: the check after it doesn't tell their writes
    for rid, parsed in kept:
        breaks = guards.matches(parsed, tool, tool_input, root) or _writes_into(parsed, tool, tool_input, root, payload)
        if not breaks:
            continue
        check = store.guard_check(root, rid)
        if check and not guards.adds_text(tool, tool_input, root, check):  # a check guard: only edits adding it
            continue
        rule = store.rule_for(root, rid)
        if rule is None:  # its rule file no longer holds it: the .md wins
            continue
        broken.append((rid, rule, check))
    if broken:
        rids = [rid for rid, _, _ in broken]
        today = datetime.date.today().isoformat()
        use_id = payload.get("tool_use_id") if tool == "Bash" else None
        # all or none: a grant is spent only when every guard the call breaks has one
        missing = (
            store.take_grants(root, rids, session, _what(tool, tool_input, root), today, use_id)
            if isinstance(session, str) and session
            else rids
        )
        if missing:
            log("PreToolUse", f"denied {tool} by {', '.join(missing)}")
            return _blocked(root, [b for b in broken if b[0] in missing], [r for r in rids if r not in missing])
        for rid in rids:
            log("PreToolUse", f"{rid}: its one allowed use went through")
        allowed.update(rids)
    try:
        _mark_changed(payload, tool, root)
    except (Skip, OSError) as e:
        log("PreToolUse", f"could not mark the turn as changing files ({e})")
    try:
        _mark_touched(payload, tool, tool_input, root)
    except (Skip, OSError) as e:
        log("PreToolUse", f"could not note the file this session changed ({e})")
    if tool == "Bash":
        try:
            _list_guarded(payload, root, [(rid, p) for rid, p in kept if rid not in allowed])
        except (Skip, OSError) as e:
            log("PreToolUse", f"could not list the guarded folders before a shell call ({e})")
    return None


# A shell write into a guarded folder (shellwatch): the listing before a Bash call, one file per call.
SHELL = ".shell-"
_USE_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")


def _shell_path(payload):
    use_id = payload.get("tool_use_id")
    if not isinstance(use_id, str) or not _USE_ID.fullmatch(use_id):
        raise Skip("unusable tool_use_id")
    return _note_path(payload.get("session_id"), f"{SHELL}{use_id}.json")


def _list_guarded(payload, root, kept):
    """Before a Bash call: list the files under each path guard, for its PostToolUse to compare (shellwatch). A check
    guard isn't watched: only an edit adding its text breaks it. Names go to disk as digests."""
    rules = {rid: p[1] for rid, p in kept if p[0] == "file" and not store.guard_check(root, rid)}
    if not rules:
        return
    files, complete = shellwatch.listing(root, list(rules.values()), shellwatch.BUDGET)
    stamps = {rid: shellwatch.digests(files, glob) for rid, glob in rules.items()}
    path = _shell_path(payload)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"rules": rules, "files": stamps, "complete": complete}, f)


def on_shell_write(payload):
    """After a Bash call, worked or failed: the line telling Claude which guarded files it changed, else None."""
    path = _shell_path(payload)
    try:
        with open(path, encoding="utf-8") as f:
            before = json.load(f)
    except FileNotFoundError:
        return None
    os.remove(path)
    if not isinstance(before, dict) or not isinstance(before.get("rules"), dict):
        raise Skip("the listing before the call can't be read")
    root = _project_root(payload)
    rules = {rid: g for rid, g in before["rules"].items() if isinstance(g, str)}
    complete = before.get("complete") is True  # an incomplete listing before isn't listed again
    after, complete = shellwatch.listing(root, list(rules.values()), shellwatch.BUDGET) if complete else ({}, False)
    if not complete:
        log(
            "PostToolUse", "shell write check skipped: the guarded folders' listing ran out of time or couldn't be read"
        )
        return None
    session, today = payload.get("session_id"), datetime.date.today().isoformat()
    stamps = before.get("files") if isinstance(before.get("files"), dict) else {}
    touched = []  # (rid, rule, added, changed, removed) for every guard the write broke
    for rid, glob in rules.items():
        mine = stamps.get(rid) if isinstance(stamps.get(rid), dict) else {}
        added, changed, removed = shellwatch.changes(mine, after, glob)
        rule = store.rule_for(root, rid)
        if (added or changed or removed) and rule is not None:
            touched.append((rid, rule, added, changed, removed))
    if not touched:
        return None
    # all or none, as before a call: the grants go only when every guard the write broke has one; otherwise none is
    # spent and each break is told
    # a file under two guards' globs counts once
    count = len({f for _, _, a, c, _ in touched for f in list(a) + list(c)}) + max(r for _, _, _, _, r in touched)
    what = f"a shell write of {count} file(s)"
    rids = [t[0] for t in touched]
    if isinstance(session, str) and session and not store.take_grants(root, rids, session, what, today):
        for rid in rids:
            log("PostToolUse", f"{rid}: its one allowed use went to a shell write")
        return None
    lines = []
    for rid, rule, added, changed, removed in touched:
        log("PostToolUse", f"shell write under {rid}: told Claude")
        lines.append(shellwatch.told(rid, rule, added, changed, removed))
    return "\n".join(lines)


_UNPAIRED_MAX = 3  # pairs named in one ask


def _unpaired_ask(payload, event, rejects):
    """The ask to block the stop once with when this turn tried no tag and the lessons record holds a failure with a
    different command that worked after it (the person's call, 9 Dec: "yes ask after unpaired failure"), else None.
    Never after a block, once a turn (the note keeps `unpaired_asked`), never for a settled failure, never when the
    prompt names both commands (then the rule is the person's, not a lesson), and never for a command the scrubber
    cut or would change, or that makes no usable guard, so nothing secret is shown."""
    if payload.get("stop_hook_active") is True or rejects:
        return None
    reply = payload.get("last_assistant_message") or ""
    if "<nsit" in reply.lower() or _earlier_tag(payload):
        return None
    try:
        note = _load_note(payload)
    except Skip:
        return None
    # a prompt that forbids makes any rule kept this turn the person's, never a lesson (on_stop), so the ask's answer
    # would be credited to words they didn't say, with no guard (the unit's review, 9 Dec)
    if note["prompt_id"] != payload.get("prompt_id") or note.get("unpaired_asked") is True or note.get("forbids"):
        return None
    marks = note.get("prompt_marks")
    pairs, record = [], _turn_lessons(payload, note)
    for f in record["failures"]:
        # only a command that didn't run at all (a missing script, not found): a test that failed on the code, then
        # another command that passed, is ordinary debugging, and a lesson there would block a good command
        if f.get("settled") or not f["worked"] or not f.get("didnt_run"):
            continue
        failed, worked = f["command"], f["worked"][-1]
        # the record keeps commands scrubbed already: one with a cut in it would make a lesson that matches nothing
        if any(scrub.REDACTED in c or scrub.scrub(c) != c for c in (failed, worked)) or not lessons.guard_for(failed):
            continue
        if lessons.prompt_names(marks, failed) and lessons.prompt_names(marks, worked):
            continue
        pairs.append((failed, worked))
    if not pairs:
        return None
    note["unpaired_asked"] = True
    store.write_file(_note_path(payload.get("session_id")), json.dumps(note) + "\n")
    # an asked failure isn't taken to the next turn: its answer came in this one (lessons.load)
    path = lessons.record_path(_note_path(payload.get("session_id")))
    with lessons.locked(path):
        record = lessons.load(path, note["prompt_id"])
        lessons.mark_asked(record, {failed for failed, _ in pairs[:_UNPAIRED_MAX]})
        lessons.save(path, record)
    log(event, f"a failure and a command that worked, no tag tried; asked once ({len(pairs)} pair(s))")
    return nominate.unpaired_ask(pairs[:_UNPAIRED_MAX], lessons.carried(record))


def _no_tag(payload, event, rejects):
    """The no-tag backstop: the ask to block the stop once with, when this turn's prompt was nominated and
    the reply kept no tag, else None. Only for this turn's own note, and never after a block (`stop_hook_active`),
    so it costs at most one short extra turn. A missing or older note is no reason to block: nothing is logged."""
    if payload.get("stop_hook_active") is True:
        return None
    try:
        note = _load_note(payload)
    except Skip:
        note = None
    if note is None or note["prompt_id"] != payload.get("prompt_id") or note.get("nominated") is not True:
        # a tag that isn't at the end is never read: one ask, so it isn't lost silently
        if any(r["reason"] == tags.NOT_AT_END for r in rejects):
            log(event, "a tag before the end of the reply; asked once")
            return nominate.MISPLACED_ASK
        if rejects:  # a closing tag refused when parsed: its own reason, not "misplaced"
            log(event, f"a closing tag refused ({rejects[0]['reason']}); asked once")
            # each refused tag is told back, once
            reasons = list(dict.fromkeys(r["reason"] for r in rejects))
            return "\n\n".join(f"never-say-it-twice: your tag was refused: {r}. {nominate.RETRY}" for r in reasons)
        if _earlier_tag(payload):
            log(event, "a tag before the end of the reply; asked once")
            return nominate.MISPLACED_ASK
        return None
    try:
        unguarded = _unguarded(_project_root(payload), note.get("restated"))
    except (Skip, OSError, ValueError):
        unguarded = []
    if unguarded:  # a second correction (job 5): the ask is for its guard, not for a new rule
        log(event, f"no guard tag for restated {unguarded[0]}; asked once")
        return _twice_ask(_project_root(payload), unguarded[0])
    # With no tag tried, ask only when the turn also changed files through Claude's file tools: asking on every
    # nominated turn fired on plain requests and after "nothing to keep" (a block after a reply with no tag kept no
    # rule in 31 of 31 recorded runs). A correction that changed code and ended a long reply with no tag is the
    # forgotten tag of the scope c runs (the person's call, 9 Dec). The reminder goes out on every prompt.
    reply = payload.get("last_assistant_message") or ""
    if not rejects and "<nsit" not in reply.lower() and not _earlier_tag(payload):
        if not os.path.isfile(_note_path(payload.get("session_id"), CHANGED)):
            log(event, "no tag in a nominated turn and none tried; not asked")
            return None
        log(event, "no tag in a nominated turn that changed files; asked once")
        return nominate.no_tag_ask(note.get("forbids") is True)
    log(event, "no tag in a nominated turn; asked once")
    return nominate.no_tag_ask(note.get("forbids") is True, rejects[0]["reason"] if rejects else None)


# store.add refusals that come from the plugin's own note or record, not from the tag: Claude can't fix them
_NOT_THE_TAGS = ("unusable date", "no source", "a lesson needs")
_TRANSCRIPT_TAIL = 4 * 1024 * 1024  # bytes read from the end of the transcript: one turn's messages, not the session


def _earlier_tag(payload):
    """True when one of Claude's messages in this turn holds a tag: only the tags closing the last one are read.
    Any `<nsit` counts, broken shapes too (an unquoted attribute, a self-closing or unclosed tag), so a tag tried
    anywhere in the turn is never dropped silently. The turn starts at the user's prompt,
    the last user entry with text; a transcript that can't be read is no reason to ask."""
    path = payload.get("transcript_path")
    if not isinstance(path, str) or not path:
        return False
    try:
        with open(path, "rb") as f:
            f.seek(max(0, f.seek(0, os.SEEK_END) - _TRANSCRIPT_TAIL))
            # split on newlines only: str.splitlines() also cuts at U+2028, which JSONL keeps raw inside a line
            lines = [raw.decode("utf-8", "replace") for raw in f.read().split(b"\n")]
    except OSError:
        return False
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue  # a line cut by the tail, or not JSON
        if not isinstance(entry, dict) or entry.get("isSidechain") is True or entry.get("isMeta") is True:
            continue
        message = entry.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        listed = content if isinstance(content, list) else []
        blocks = [b for b in listed if isinstance(b, dict) and b.get("type") == "text"]
        if entry.get("type") == "user" and (isinstance(content, str) or blocks):
            return False  # the user's prompt: anything before it is another turn
        if entry.get("type") == "assistant" and any("<nsit" in str(b.get("text") or "").lower() for b in blocks):
            return True
    return False


def _unguarded(root, ids):
    """The ids among `ids` whose rule is kept and has no guard yet."""
    rules = store.read_state(root).get("rules", {})
    return [
        rid
        for rid in (ids if isinstance(ids, list) else [])
        if not (isinstance(rules.get(rid), dict) and rules[rid].get("guard")) and store.rule_for(root, rid)
    ]


def _twice_ask(root, rid):
    rule = store.rule_for(root, rid)
    said = f" ({rule['text']})" if rule else ""
    return (
        f"never-say-it-twice: if this turn says rule {rid}{said} again, the person has now corrected this twice. "
        f"Give it a guard so the next break is blocked: {guard_form(rid)} If this turn was about a different rule, "
        "say so in one line."
    )


def _proposal_ask(root, pid, rid):
    found = dict(proposals.pending(root)).get(pid)
    if found is None:
        return None
    return (
        f"never-say-it-twice: rule {rid} contradicts a line of the hand-written {found['file']}, so the plugin raised "
        f"{proposals.describe(pid, found)} In this turn you may make that change yourself with your Edit tool, so the "
        "person sees the diff. If the edit is denied or you leave it, end your reply by showing it as written, "
        f'"Proposal {pid}: …", and ask the person to reply yes to apply it (or `reject {pid}`).'
    )


def on_stop_moment(payload, kept):
    """The reason to block the stop once with the `moment="stop"` rules (job 3), when this turn changed files, else
    None. Never after a block (`stop_hook_active`), and never with a rule kept in this same stop (`kept`)."""
    if payload.get("stop_hook_active") is True:
        return None
    if not os.path.isfile(_note_path(payload.get("session_id"), CHANGED)):
        return None
    rules = [r for r in store.task_rules(_project_root(payload)) if r["moment"] == "stop" and r["id"] not in kept]
    if not rules:
        return None
    log("Stop", "moment " + ", ".join(r["id"] for r in rules) + " shown before the stop")
    said = _said(rules)
    return (
        f"never-say-it-twice: this turn changed files, and a rule applies before you finish. {said} Do it now if it "
        "isn't done yet, then finish; you won't be stopped for it again this turn."
    )


def _bash(payload):
    """(session_id, command) of a Bash call's PostToolUse or PostToolUseFailure input."""
    tool_input = payload.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if payload.get("tool_name") != "Bash" or not isinstance(command, str):
        raise Skip("not a Bash call")
    return payload.get("session_id"), command


def _settle(payload, ok):
    """A call `nsit allow` let through has ended: the store retires a lesson whose failing command worked. A
    call sent to the background hasn't ended (its PostToolUse comes when it starts), and an interrupted one hasn't
    worked: neither proves anything."""
    session, command = _bash(payload)
    given, response = payload.get("tool_input"), payload.get("tool_response")
    if isinstance(given, dict) and given.get("run_in_background") is True:
        ok = False
    if isinstance(response, dict) and response.get("interrupted") is True:
        ok = False
    message = store.settle_run(
        _project_root(payload), payload.get("tool_use_id"), session, ok, command, datetime.date.today().isoformat()
    )
    if message:
        log(payload.get("hook_event_name") or "PostToolUse", message)


def _lessons_record(payload):
    """(path, note) of this turn's lessons record: beside the prompt note, keyed by the note's prompt_id."""
    note = _load_note(payload)
    return lessons.record_path(_note_path(payload.get("session_id"))), note


def _lesson_folder(payload, command):
    """lessons.folder for a call: relative to the project root, followed from the call's cwd; None with no root."""
    try:
        root = _project_root(payload)
    except Skip:
        return None
    return lessons.folder(command, payload.get("cwd"), root)


def on_failure(payload):
    """PostToolUseFailure: note the failed command for this turn, unless it was an interrupt or network-like."""
    _, command = _bash(payload)
    if payload.get("is_interrupt") is True:
        raise Skip("an interrupted command; nothing learned")
    _note_failure(payload, command, payload.get("error"))


def _note_failure(payload, command, error):
    """Note a failed command in this turn's record, unless its error text reads as the network's fault."""
    if lessons.network_like(error):
        raise Skip("a network-like failure; nothing learned")
    # after setup parts (`cd svc && make test`) the error text, which holds the call's output, says whether the
    # failure is the command's own; otherwise it isn't read, as before (an echo pair's lines there are not trusted)
    shown = error if lessons.starts_with_setup(command) and isinstance(error, str) else ""
    failed = [ran for ran, code in lessons.read_call(command, shown, ok=False) if code]
    if not failed:
        raise Skip("a call in no shape the lessons read; nothing learned")
    path, note = _lessons_record(payload)
    with lessons.locked(path):
        record = lessons.load(path, note["prompt_id"])
        where = _lesson_folder(payload, command)
        changed = [lessons.note_failure(record, ran, error or "", where) for ran in failed]  # every one, no short cut
        if any(changed):
            lessons.save(path, record)


def on_success(payload):
    """PostToolUse: the reminder when a different command works after a noted failure this turn, else None."""
    _, command = _bash(payload)
    response = payload.get("tool_response")
    if isinstance(response, dict) and response.get("interrupted") is True:
        raise Skip("an interrupted command")
    given = payload.get("tool_input")
    if isinstance(given, dict) and given.get("run_in_background") is True:
        raise Skip("a command sent to the background: its PostToolUse comes when it starts")
    output = "\n".join(
        response[k] for k in ("stdout", "stderr") if isinstance(response, dict) and isinstance(response.get(k), str)
    )
    # `X; echo "exit=$?"; Y` and `X 2>&1 | tail -40` exit 0 whatever X did: lessons.read_call reads what failed.
    shown = lessons.read_call(command, output)
    if any(code for _, code in shown) and lessons.network_like(output):
        log("PostToolUse", "a network-like failure; nothing learned")
        shown = [(c, code) for c, code in shown if not code]
    path, note = _lessons_record(payload)
    if not any(code for _, code in shown) and not os.path.isfile(path):
        return None
    with lessons.locked(path):
        record = lessons.load(path, note["prompt_id"])
        before, pairs = json.dumps(record), []
        where = _lesson_folder(payload, command)  # the folder a skipped cd names: the call's last command ran there
        for ran, code in shown:
            if code is None:  # an earlier part of a `;` chain: its result can't be read
                lessons.settle(record, ran)
            elif code:
                lessons.note_failure(record, ran, output, where)
            else:
                pairs += lessons.note_success(record, ran, where)
        if json.dumps(record) != before:
            lessons.save(path, record)
    return lessons.reminder(pairs, lessons.carried(record)) if pairs else None


def on_file_edit(payload):
    """PostToolUse after a file tool: rules anchored on the edited file are checked again. An anchor found
    elsewhere moves at once. One gone everywhere only brings a context line: mid-edit is where "gone" is least
    sure (the line may be on its way to another file), so the rule ends at the next session start (job 2)."""
    tool_input = payload.get("tool_input")
    path = (tool_input.get("file_path") or tool_input.get("notebook_path")) if isinstance(tool_input, dict) else None
    root = _project_root(payload)
    rel = guards.project_relative(path, root) if isinstance(path, str) else None
    if not rel:
        return None
    try:
        rules = store.read_state(root).get("rules", {})
    except (OSError, ValueError) as e:
        raise Skip(f"state.json can't be read ({type(e).__name__}); no anchor checked")
    files, lines = _files(root), []
    for rid in expiry.anchored_at(rules, rel):
        anchor = rules[rid]["anchor"]
        status, detail = expiry.check_anchor(root, anchor, files)
        rule = store.rule_for(root, rid)
        if status == "moved":
            moved = store.move_anchor(root, rid, anchor, expiry.moved_anchor(anchor, detail), files.files())
            log("PostToolUse", moved[1])
        elif status == "gone" and rule:
            lines.append(
                f"never-say-it-twice: rule {rid} depends on `{expiry._flat(detail)}`, which is no longer in the code. "
                f"If that is final, the rule ends at the next session start; if the code is only moving, finish the "
                f"move. The rule: {rule['text']}"
            )
    return "\n".join(lines) or None


def _turn_lessons(payload, note):
    """This turn's lessons record for Stop, or an empty one when there is none."""
    path = lessons.record_path(_note_path(payload.get("session_id")))
    return lessons.load(path, note["prompt_id"])


def _end_lessons_turn(payload, untagged):
    """Stop: the lessons record notes whether this turn ended with no tag, so a failure nothing worked after can pair
    in the next turn (lessons.load). Every stop sets it, so a tag in the answer to a block clears it. Nothing to do
    with no record, or with a note from another turn."""
    try:
        path, note = _lessons_record(payload)
    except Skip:
        return
    if note["prompt_id"] != payload.get("prompt_id") or not os.path.isfile(path):
        return
    with lessons.locked(path):
        record = lessons.load(path, note["prompt_id"])
        lessons.end_turn(record, untagged)
        lessons.save(path, record)


def _end(root, rid, note):
    """An `end` tag (job 2): the rule retires through the retire path, with this turn's excerpt as why. A
    guarded rule ends by tag only when this turn's prompt names its id, so Claude's word
    alone never disarms a guard. Returns (the line for the log, the ask for Claude when the end of a guarded rule
    was refused, else None)."""
    try:
        entry = store.read_state(root).get("rules", {}).get(rid)
    except (OSError, ValueError) as e:
        return f"end tag for {rid} refused: state.json can't be read ({type(e).__name__})", None
    if store.rule_for(root, rid) is None:
        return f"end tag for {rid} refused: no kept rule {rid}", None
    guarded = isinstance(entry, dict) and guards.parse(entry.get("guard")) is not None
    if guarded and not lessons.prompt_names(note.get("prompt_marks"), rid):
        return f"end tag for {rid} refused: it is guarded, and only a prompt that names its id ends it", _held_ask(rid)
    why = f"the person said it ended: {store.quoted(note['excerpt'], note.get('mentions_secret') is not False)}"
    return store.retire(root, rid, why, datetime.date.today().isoformat())[1], None


def _held_ask(rid):
    """The ask after a refused end of a guarded rule: the person must learn the rule and its guard are still there,
    and how to end it with their own word."""
    return (
        f"never-say-it-twice: your end tag for {rid} was refused: {rid} has a guard, so it ends only when the "
        f"person's own message names {rid}. The rule and its guard are still in force. Don't say it was dropped. "
        f"Tell the person in one line that {rid} is still kept and still blocks, and ask them to confirm with its "
        f'id, for example "end {rid}".'
    )


def _checked_end(root, add, files):
    """(changes to the item, [(what, why) left off]) for a tag's `anchor` and `until`, checked as the rule is kept:
    an anchor is kept only when it is there now, or the next session start would retire a fresh rule; an
    end that has come already is left off, or the rule would retire at once."""
    changes, dropped = {}, []
    if add.get("anchor") is not None:
        anchor = scrub.scrub_anchor(add["anchor"])
        status, detail = expiry.check_anchor(root, anchor, files)
        if status != "found":
            changes["anchor"] = None
            dropped.append(("anchor", f"`{anchor}` isn't there now ({status}: {detail})"))
    if add.get("until"):
        status, detail = expiry.check_until(root, add["until"], datetime.date.today().isoformat(), files.deadline)
        if status == "met":
            changes["until"] = None
            dropped.append(("until", f"its end has come already ({detail})"))
    return changes, dropped


def on_branches(payload, kept):
    """Stop: each rule lasting until a branch is merged has its branch looked at, so work committed and merged
    between two session starts is still seen while it was outside main (expiry.observe_branch). A rule kept this
    turn (`kept`) starts its record even with the branch in main. Local, read-only git, within one BUDGET; nothing
    to do in a project with no such rule."""
    root = _project_root(payload)
    try:
        rules = store.read_state(root).get("rules", {})
    except (OSError, ValueError) as e:
        raise Skip(f"state.json can't be read ({type(e).__name__}); no branch looked at")
    deadline = time.monotonic() + expiry.BUDGET
    for rid, entry in sorted(rules.items()):
        name = expiry.merged_branch(entry.get("until")) if isinstance(entry, dict) else None
        if name:
            record = expiry.observe_branch(root, name, entry.get("branch"), deadline, new=rid in kept)
            if record is not None and record != entry.get("branch"):
                log("Stop", store.set_branch(root, rid, record))


def _guard_retry(rid):
    """The right form for a guard told back as refused."""
    return (
        f'If the person\'s own words forbid it, end your reply with <nsit guard="{rid}">Edit(glob of the files)'
        f'</nsit> or <nsit guard="{rid}">Bash(the command *)</nsit>, fixed; if no guard fits, say so in one line.'
    )


def on_stop(payload, event, kept=None):
    """Keeps the closing tags' rules and guards, adding the ids kept to `kept`. Returns the reason to block the stop
    once when a rule kept this turn names a command or a path and has no guard, else None."""
    kept = [] if kept is None else kept
    reply = payload.get("last_assistant_message")
    if not isinstance(reply, str):
        raise Skip("the input has no last_assistant_message; nothing kept")
    adds, guard_tags, ends, rejects = tags.parse_every(reply)
    _end_lessons_turn(payload, "<nsit" not in reply.lower() and not _earlier_tag(payload))
    for r in rejects:
        log(event, f"tag refused: {r['reason']}")  # the reason only: the tag is raw reply text
    if not adds and not guard_tags and not ends:
        # one block holds every reason: the said-twice guard ask (_no_tag) goes with the unpaired ask, never instead
        asks = [a for a in (_unpaired_ask(payload, event, rejects), _no_tag(payload, event, rejects)) if a]
        return "\n\n".join(asks) or None
    # a tag of the closing block refused when parsed is told back once even when another was kept, so none is lost
    # silently. One earlier in the reply is only logged: it is often prose or a quote, and the rule was kept
    told_back = [
        f"never-say-it-twice: your tag was refused: {r['reason']}. {nominate.RETRY}"
        for r in rejects
        if r.get("closing", True)
    ]
    told_back = list(dict.fromkeys(told_back))
    note = _load_note(payload)
    if note["prompt_id"] != _prompt_id(payload):
        raise Skip("the prompt note is from another turn (prompt_id differs); nothing kept")
    root = _project_root(payload)
    # a refused end of a guarded rule: told back once a turn, after a block too (the end tag often comes in the reply
    # to another ask), so the person learns it is still there. The note keeps the ids told, so it never loops
    told_held, held = list(note.get("held") or []), []
    for rid in ends:
        line, ask = _end(root, rid, note)
        log(event, line)
        if ask and rid not in told_held:
            held.append(ask)
            told_held.append(rid)
    if held:
        note["held"] = told_held
        store.write_file(_note_path(payload.get("session_id")), json.dumps(note) + "\n")
    # A guard only when this turn's words forbid changing files or running a command:
    # when unsure, the rule is kept with no guard.
    forbids = note.get("forbids") is True
    # a rule said again this turn has earned a guard, words that forbid or not (job 5)
    restated = list(note.get("restated") or [])
    # why a guard for a rule said twice, or a guard that can't be used, was refused: told to Claude once, before a
    # block, not only logged (job 5)
    refused, retry = [], []
    for g in guard_tags:
        # a guard being kept: read with the brace cap, so one over it is told that reason by set_guard
        plain_file = (guards._parse(g["guard"], new=True)[0] or ("", ""))[0] == "file" and not g.get("check")
        if not forbids and g["id"] in restated and plain_file:
            # a how-to said twice: Edit(scope) alone would block correct work too
            why = f"guard for {g['id']} refused: a rule said twice gets a file guard only with check="
            log(event, why)
            refused.append(why)
        elif forbids or g["id"] in restated:
            ok, message = store.set_guard(root, g["id"], g["guard"], check=g.get("check"))
            log(event, message)
            if not ok and g["id"] in restated:
                refused.append(message)
            elif not ok and guards.clean(g["guard"]) is None:
                refused.append(message)
                retry.append(g["id"])
        else:
            log(event, f"guard tag for {g['id']} refused: this turn's words forbid no file change or command")
    told_guards = [f"never-say-it-twice: your {why.replace(' refused:', ' was refused:', 1)}." for why in refused]
    told_guards += [_guard_retry(rid) for rid in retry]
    if not adds:
        if payload.get("stop_hook_active") is True:
            return "\n\n".join(held) or None  # after a block, only a refused end not yet told this turn
        if not (refused or told_back or held):
            return None
        twice = [_twice_ask(root, rid) for rid in _unguarded(root, restated)] if refused else []
        return "\n\n".join(held + told_guards + told_back + twice)
    record, items = _turn_lessons(payload, note), []
    files, dropped = _files(root), []
    this_turn = list(note.get("kept") or [])  # rules kept earlier in this turn, before a block
    carry = {}  # a guard a replace of this turn's own rule keeps
    marks, widened, one_file_rules = note.get("prompt_marks"), [], None
    for a in adds:
        item = dict(a, said=note["excerpt"], guard=a.get("guard") if forbids else None)
        item["said_mentions_secret"] = note.get("mentions_secret") is not False  # an older note: hide, to be safe
        if a.get("replace"):  # a guarded rule is replaced only when the prompt names its id, as for `end`
            # or when it was kept this very turn: the end ask's answer re-tags it
            own = a["replace"] in this_turn
            item["named"] = own or lessons.prompt_names(note.get("prompt_marks"), a["replace"])
            entry = store.read_state(root).get("rules", {}).get(a["replace"]) if own else None
            if isinstance(entry, dict) and entry.get("guard"):
                carry[a["replace"]] = (entry["guard"], entry.get("check"))
        changes, why = _checked_end(root, a, files)
        item.update(changes)
        dropped.append(why)
        # words that forbid make it the user's rule, with their source and guard, never a lesson that one
        # allowed run would retire
        pair = None if forbids else lessons.pair_for(record, a["text"])
        # a tag is never a lesson when the user's prompt this turn names both commands: then it's their rule
        # ("always run make lint and then make test"), whatever failed on the way
        if pair and all(lessons.prompt_names(note.get("prompt_marks"), c) for c in pair):
            log(event, "not a lesson: this turn's prompt names both commands")
            pair = None
        if pair:
            # a lesson keeps a guard, built from the command seen failing, never the tag's;
            # it can't block the command that worked, which paired only because lessons.same didn't match it
            item["lesson"] = {"failed": pair[0], "worked": pair[1], **lessons.folders(record, *pair)}
            item["guard"] = lessons.guard_for(pair[0])
        # a plain rule kept for one file the words never named is kept for that file's folder, so it reaches new
        # files there too; Claude is told, with the way back to the one file
        # never for a file a live rule is already kept for alone: that file was chosen (a replace back to it), and
        # a re-tag of that rule must stay a plain repeat
        kind = any(a.get(k) for k in ("task", "moment", "guard", "replace")) or item.get("guard")
        folder = None if kind or "lesson" in item else _one_file_folder(root, a.get("scope") or [], marks)
        if folder and one_file_rules is None:
            one_file_rules = {r["scope"][0] for r in store.live_rules(root) if len(r.get("scope") or []) == 1}
        if folder and folder[0] in one_file_rules:
            folder = None
        if folder:
            item["scope"] = [folder[1]]
        widened.append(folder)
        items.append(item)
    try:
        results = store.add(root, items, note["date"], who=expiry.user_name(root), files=files)
    except OSError as e:
        raise Skip(f"could not keep the rules: {e}")
    unguarded, asks, raised = [], list(told_back), []
    after_block = payload.get("stop_hook_active") is True
    # only before a block: its answer, in the stop after it, is never asked about again
    touched = [] if after_block else _touched(_note_path(payload.get("session_id"), TOUCHED))
    kept.extend(r["id"] for r in results if r["ok"])
    folder_told = list(note.get("folder_told") or [])
    for a, item, r, why, folder in zip(adds, items, results, dropped, widened):
        if r["note"]:
            log(event, r["note"])
        log(event, f"kept {r['id']} in {r['file']}" if r["ok"] else f"rule refused: {r['reason']}")
        if r["ok"] and r.get("replaced") in carry and not r["guard"]:
            guard, check = carry[r["replaced"]]
            ok, message = store.set_guard(root, r["id"], guard, check=check)
            log(event, message)
            r["guard"] = guard if ok else None
        for what, detail in why if r["ok"] else []:
            log(event, f"{what} for {r['id']} left off: {detail}")
        if r.get("retired"):
            log(event, r["retired"])
        if r["ok"] and a.get("guard") and not forbids and "lesson" not in item:
            log(event, f"guard for {r['id']} left off: this turn's words forbid no file change or command")
        elif r["ok"] and item.get("guard") and not r["guard"]:
            why_not = guards.why_not(item["guard"])
            log(event, f"guard for {r['id']} dropped: not a usable guard, {why_not}")
            # told back with why and the form, whatever the rule's words name
            told_guards.append(
                f"never-say-it-twice: the guard on the rule you just kept ({r['id']}) was refused: {why_not}."
            )
            told_guards.append(_guard_retry(r["id"]))
        elif forbids and r["ok"] and not r["guard"] and guards.names_command_or_path(a["text"], root):
            unguarded.append(r["id"])
        # judged on what was kept, so an anchor left off as the rule is kept still gets the ask
        no_end = not item.get("until") and item.get("anchor") is None and "lesson" not in item
        end_ask = (
            r["ok"]
            and no_end
            and note.get("lasts") is True
            and _lasts_about(note, a["text"])
            and payload.get("stop_hook_active") is not True
        )
        # a rule kept for its file's folder is told once per rule and, after a block, only while this reply chain has
        # had no such line, so its answer is never told about again. With the end ask it goes inside that ask, which
        # then names the folder scope, so the one replace it asks for keeps the folder (one block never asks for two
        # replaces of one rule)
        tell = r["ok"] and folder and r["id"] not in folder_told and not (after_block and folder_told)
        if tell:
            log(event, f"one file the words never named; kept for its folder ({r['id']})")
            folder_told.append(r["id"])
        if end_ask:
            log(event, f"rule kept with no end; asked once ({r['id']})")
            dropped_anchor = next((d for w, d in why if w == "anchor"), None)
            asks.append(nominate.no_end_ask(r["id"], dropped_anchor, folder if r["ok"] and folder else None))
        elif tell:
            (raised if after_block else asks).append(nominate.folder_told(r["id"], *folder))
        # only a plain folder rule: its answer, a replace, takes every other attribute from the new tag alone and
        # keeps the old guard as it was, and one block never asks for two replaces of one rule (a rule just kept for
        # its file's folder has had its line). An end or anchor left off as the rule was kept counts as not there, as
        # for the end ask
        extras = [item.get(k) for k in ("until", "anchor")] + [a.get(k) for k in ("task", "moment", "guard", "replace")]
        plain = not any(extras) and not item.get("guard") and not r.get("guard") and "lesson" not in item
        ask_wider = r["ok"] and plain and not end_ask and not folder
        wider = _wider(root, item.get("scope") or [], touched) if ask_wider else None
        if wider:
            log(event, f"scope wider than this session's work; asked once ({r['id']})")
            asks.append(nominate.wide_scope_ask(r["id"], *wider))
        if r["ok"] and r.get("overrides"):  # a hand-written line it contradicts becomes a proposal
            was_open = {p for p, _ in proposals.pending(root)}
            pid = proposals.raise_remove(root, r["overrides"], r["id"], note["prompt_id"], note["date"])
            ask = _proposal_ask(root, pid, r["id"]) if pid else None
            if ask:
                log(event, f"proposal {pid} raised for {r['id']}")
                asks.append(ask)
                if pid not in was_open:  # only a new proposal blocks after a block
                    raised.append(ask)
        if r.get("conflicts"):
            asks.append(f"never-say-it-twice: your tag was refused: it {r['reason']}.")
        if r.get("guarded"):
            asks.append(
                f"never-say-it-twice: your replace tag was refused: {r['reason']}. Tell the person the old rule "
                f"{r['guarded']} stays and still blocks; if they want it changed, they can say so naming {r['guarded']}."
            )
        if r.get("duplicate_of") and note.get("nominated") is True and r["duplicate_of"] not in restated:
            restated.append(r["duplicate_of"])  # said again: its second correction (job 5)
        # an exact repeat of a kept rule or a hand-written line is only logged: the reminder goes on every message,
        # so Claude re-tags rules it has in context. Any other duplicate is told back, never asked to be
        # written again, which invited a reworded copy past the dedupe
        told = r.get("conflicts") or r.get("guarded") or r.get("repeat") or r.get("duplicate_of") in restated
        if not r["ok"] and not told and not (r["reason"] or "").startswith(_NOT_THE_TAGS):
            # every other refusal is told back once, so a tag is never dropped silently
            if "repeat" in r:
                asks.append(
                    f"never-say-it-twice: your tag kept nothing new: {r['reason']}. If it is the same rule, there is "
                    "nothing to do; if it says something that rule doesn't, say how in one line."
                )
            else:
                asks.append(f"never-say-it-twice: your tag was refused: {r['reason']}. {nominate.RETRY}")
    asks.extend(_twice_ask(root, rid) for rid in _unguarded(root, restated))
    turn_kept = this_turn + [r["id"] for r in results if r["ok"] and r["id"] not in this_turn]
    told_before = list(note.get("folder_told") or [])
    if restated != list(note.get("restated") or []) or turn_kept != this_turn or folder_told != told_before:
        note["restated"] = restated  # so the guard tag that answers the ask, in the stop after the block, counts
        note["kept"] = turn_kept  # so the end ask's replace, in the stop after the block, may re-tag its own rule
        note["folder_told"] = folder_told  # so a rule kept for its file's folder is told once per reply chain
        store.write_file(_note_path(payload.get("session_id")), json.dumps(note) + "\n")
    if payload.get("stop_hook_active") is True:
        # after a block, only a proposal raised in this very stop, or the told line for a rule kept for its file's
        # folder on the retry, still goes out: each goes out once only, so this blocks one more time at most. A
        # refused end of a guarded rule not yet told this turn is told too, once (held)
        return "\n\n".join(held + raised) or None
    asks = held + told_guards + asks
    if unguarded:
        ids = ", ".join(unguarded)
        example = unguarded[0]
        asks.insert(
            0,
            f"never-say-it-twice: the rule you just kept ({ids}) has no guard. Only if the person's own words forbid "
            "running a command or changing certain files, end your reply with "
            f'<nsit guard="{example}">Bash(the command *)</nsit> or <nsit guard="{example}">Edit(glob of the files)'
            "</nsit> (one per rule), so a break can be blocked. A rule about how to write code needs none; when "
            "unsure, add no guard and just say in one line that it needs none.",
        )
    return "\n\n".join(asks) or None


def on_shown(payload):
    """Stop: the pending proposals this reply shows open the window for a short yes in the very next prompt."""
    reply = payload.get("last_assistant_message")
    if isinstance(reply, str):
        shown = proposals.mark_shown(_project_root(payload), reply)
        if shown:
            log("Stop", "proposals shown: " + ", ".join(shown))


def _safely(event, handler, payload):
    """handler(payload), or None when it skips or crashes: logged, scrubbed, no traceback. A crash never blocks
    (DECISIONS, Hook language): nothing is printed, so a PreToolUse call is allowed and a stop goes through."""
    try:
        return handler(payload)
    except Skip as e:
        log(event, e)
    except Exception as e:  # noqa: BLE001  a crash never blocks
        log(event, f"crashed: {type(e).__name__}: {e}")
    return None


def _use_project(payload):
    """Tell the scrubber the project's folder, so the project's own `.env` values are dropped from all it keeps
    (DECISIONS, Secrets). Without a usable folder, nothing more is dropped; an unreadable file is logged by name."""
    try:
        root = _project_root(payload)
    except Skip:
        root = None
    for problem in scrub.use_project(root):
        log("env", problem)


def _write(text):
    sys.stdout.buffer.write((text + "\n").encode("utf-8", "replace"))


def main(argv):
    event = argv[1] if len(argv) > 1 else "(none)"
    _WALKS.clear()
    try:
        if event not in ("SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure", "Stop"):
            raise Skip("unknown event")
        try:
            payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
        except ValueError:
            raise Skip("the input is not JSON")
        if not isinstance(payload, dict):
            raise Skip("the input is not a JSON object")
    except Skip as e:
        log(event, e)
        return 0
    _safely(event, _use_project, payload)
    if event == "SessionStart":
        # endings first, so a moment rule that just ended isn't shown; then what is pending (job 5)
        lines = (
            (_safely(event, on_endings, payload) or [])
            + (_safely(event, on_start, payload) or [])
            + (_safely(event, on_start_proposals, payload) or [])
        )
        _safely(event, on_old_notes, payload)
        context = "\n".join(lines)
        if context:
            _write(context)
    elif event == "UserPromptSubmit" and nominate.typed_rules(payload.get("prompt")):
        # the person reads the kept rules: a new turn that keeps nothing, prints nothing, and reads no word after
        # the command
        for step in (on_new_turn, on_lessons_turn, _close_window, _drop_note):
            _safely(event, step, payload)
    elif event == "UserPromptSubmit":
        lines = (
            (_safely(event, on_new_turn, payload) or [])
            + (_safely(event, on_lessons_turn, payload) or [])
            + (_safely(event, on_allow, payload) or [])
            + (_safely(event, on_proposals, payload) or [])
            + (_safely(event, on_task, payload) or [])
            + [_safely(event, on_prompt, payload)]
        )
        context = "\n".join(line for line in lines if line)
        if context:
            _write(context)
    elif event == "PreToolUse":
        reason = _safely(event, on_pretool, payload)
        if reason:
            decision = {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}
            _write(json.dumps({"hookSpecificOutput": decision}))
    elif event == "PostToolUse" and payload.get("tool_name") in guards.FILE_TOOLS:
        _safely(event, on_edited, payload)  # a proposal applied by Claude's own Edit (job 5), before anchors move
        context = _safely(event, on_file_edit, payload)
        if context:
            _write(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}))
    elif event in ("PostToolUse", "PostToolUseFailure"):
        ok = event == "PostToolUse"
        _safely(event, lambda p: _settle(p, ok), payload)
        context = _safely(event, on_success if ok else on_failure, payload)
        shell = _safely(event, on_shell_write, payload)  # a failed command can have written too
        context = "\n".join(c for c in (context, shell) if c)
        if context:  # plain stdout doesn't reach Claude from these events: the documented JSON does
            _write(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}))
    else:
        kept = []
        # one block at most per turn: every reason goes into it, or a moment would be lost to the other block
        reasons = [
            _safely(event, lambda p: on_stop(p, event, kept), payload),
            _safely(event, lambda p: on_stop_moment(p, kept), payload),
        ]
        _safely(event, on_shown, payload)  # cheap, so before the git walk below: a slow walk can't lose the window
        _safely(event, lambda p: on_branches(p, kept), payload)  # after keeping: a rule kept now is seen at once
        reason = "\n\n".join(r for r in reasons if r)
        if reason:
            _write(json.dumps({"decision": "block", "reason": reason}))
    _log_skipped(event)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
