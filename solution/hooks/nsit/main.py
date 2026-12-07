"""The hooks' entry point: `python3 -I -B nsit/main.py <Event>`, with the hook's JSON on stdin (DECISIONS §17).

- UserPromptSubmit: saves the prompt's excerpt (§6), the date and the prompt_id as this session's note in the
  plugin data folder, and prints the reminder as plain-text context when the prompt may hold a correction (§5).
  A line `nsit allow rN` records a one-use grant for that guarded rule (§13). A task rule whose cue words the
  prompt holds comes in as context (job 3).
- PreToolUse: denies a call that breaks a guarded rule, on its first break (§12), or would change the plugin's
  own files (§13), with JSON on stdout.
- Stop: if the note belongs to this turn (same prompt_id), keeps the tags that close the reply (§4), with the
  excerpt as their source, in one store call, so each rule file is written once per turn (§8). A guard, in an add
  tag or a `guard` tag (which fills a missing one), is kept only when this turn's prompt forbids changing files or
  running a command; then a rule kept without one that names a command or a path blocks the stop once.

It never blocks by accident: everything is caught, logged as one scrubbed line to stderr and
`$CLAUDE_PLUGIN_DATA/nsit.log`, and it exits 0. stdout carries only what Claude should see: the context lines, a
deny, or a stop block. Claude never sees an exit-0 hook's stderr.
"""

import datetime
import json
import os
import re
import sys


def _err(line):
    sys.stderr.buffer.write((line + "\n").encode("utf-8", "replace"))
    sys.stderr.buffer.flush()


# Run as a script under -I, so neither this folder nor the project is on sys.path: add the plugin's hooks folder.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from nsit import guards, nominate, scrub, store, tags
except Exception as e:  # noqa: BLE001  a broken install: one plain line, no traceback, and the launcher exits 0
    _err(f"never-say-it-twice: could not load its modules ({type(e).__name__}); off for this hook")
    sys.exit(0)

LOG_FILE = "nsit.log"
SESSIONS_DIR = "sessions"
# The session id becomes a file name, so it must have this shape.
_SESSION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}")
# `nsit allow r3` on a line of its own, any case, with an optional full stop (§13).
_ALLOW = re.compile(r"^[ \t]*nsit[ \t]+allow[ \t]+(r[1-9]\d{0,8})[ \t]*\.?[ \t]*$", re.IGNORECASE | re.MULTILINE)
OWN_DIRS = (store.RULES_DIR, store.STATE_DIR)
# A plain look at the plugin's files, or a git command that leaves the working files as they are (`git add` and
# `git commit` change only the index and history, so the rules can be committed).
_LOOK = re.compile(r"(?:cat|head|tail|ls|grep|wc|git (?:add|commit|diff|status|log|show|ls-files|blame|grep))(?: .*)?")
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


def _note_path(session_id):
    """The session's note file. The session id becomes a file name, so it's checked here, where it's used."""
    data = _data_dir()
    if not data:
        raise Skip("CLAUDE_PLUGIN_DATA is not set to an absolute path, so no note can be kept")
    if not isinstance(session_id, str) or not _SESSION_ID.fullmatch(session_id):
        raise Skip("unusable session_id")
    return os.path.join(data, SESSIONS_DIR, session_id + ".json")


def _prompt_id(payload):
    """Any non-empty string: it's only compared for equality, and its format is Claude Code's to choose."""
    pid = payload.get("prompt_id")
    if not isinstance(pid, str) or not pid:
        raise Skip("no prompt_id in the input")
    return pid


def _project_root(payload):
    """CLAUDE_PROJECT_DIR, else the input's cwd; an absolute folder that exists."""
    root = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd")
    if not isinstance(root, str) or not os.path.isabs(root) or not os.path.isdir(root):
        raise Skip("no usable project folder (CLAUDE_PROJECT_DIR or cwd)")
    return root


def on_prompt(payload):
    """Returns the context to print, or None."""
    prompt = payload.get("prompt")
    if not isinstance(prompt, str):
        raise Skip("the input has no prompt text")
    note = {
        "prompt_id": _prompt_id(payload),
        "excerpt": nominate.excerpt(prompt),
        "date": datetime.date.today().isoformat(),
        "forbids": nominate.forbids(prompt),
        "nominated": nominate.hits(prompt),
    }
    path = _note_path(payload.get("session_id"))
    try:
        store.write_file(path, json.dumps(note) + "\n")
    except OSError as e:
        raise Skip(f"could not save the prompt note: {e}")
    # Only with a saved note: without one, a tag Claude adds couldn't be kept.
    return nominate.reminder(prompt) if nominate.hits(prompt) else None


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
    """`nsit allow rN` on a line of its own (§13): a one-use grant for this session. Returns the context lines."""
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
    for r in store.task_rules(_project_root(payload)):
        # at the start of a word, so a cue's other forms count too ("export" in "exports", "exporting")
        hit = next((c for c in r["cues"] if re.search(r"(?<!\w)" + re.escape(c), prompt, re.IGNORECASE)), None)
        if hit:
            why = f" (why: {r['why']})" if r["why"] else ""
            lines.append(f"never-say-it-twice: rule {r['id']} applies to this work ({hit}): {r['text']}{why}")
    return lines


def _what(tool, tool_input, root):
    """A tool call in a few words, for log.md. Scrubbed before it is cut: a cut can leave too little of a secret
    for the scrubber to recognise."""
    if tool == "Bash":
        return "Bash: " + " ".join(scrub.scrub(str(tool_input.get("command") or "")).split())[:120]
    path = tool_input.get("file_path") or tool_input.get("notebook_path")
    return f"{tool} {guards.project_relative(path, root) or path}"


def _own_files(tool, tool_input, root):
    """The deny reason when a call would change the plugin's own files (§13), else None. A file tool on them is
    denied; so is a Bash call naming them, unless it is one plain look (`cat`, `head`, `tail`, `ls`, `grep`, `wc`)
    or a git command that leaves the working files alone (`git add`, `commit`, `diff`, `status`, `log`, `show`,
    `ls-files`, `blame`, `grep`), with no redirect, pipe, list or substitution. Best-effort: a command can hide a
    path. `nsit allow` never lifts it."""
    if tool in guards.FILE_TOOLS:
        rel = guards.project_relative(tool_input.get("file_path") or tool_input.get("notebook_path"), root)
        if rel and any(rel == d or rel.startswith(d + "/") for d in OWN_DIRS):
            return OWN_REASON
    command = tool_input.get("command")
    if tool != "Bash" or not isinstance(command, str) or not any(d in command for d in OWN_DIRS):
        return None
    plain_look = not any(c in command for c in "<>|;&`$\n") and _LOOK.fullmatch(" ".join(command.split()))
    return None if plain_look else OWN_REASON


def on_pretool(payload):
    """The deny reason when the call breaks a guarded rule (§12) or would change the plugin's own files (§13),
    else None. A guarded break with this session's grant goes through once and uses it up."""
    tool, tool_input = payload.get("tool_name"), payload.get("tool_input")
    if not isinstance(tool, str) or not isinstance(tool_input, dict):
        raise Skip("the input has no tool call")
    root = _project_root(payload)
    reason = _own_files(tool, tool_input, root)
    if reason:
        return reason
    try:
        kept = store.guarded(root)
    except (OSError, ValueError) as e:
        raise Skip(f"state.json can't be read ({type(e).__name__}); no guard checked")
    session = payload.get("session_id")
    for rid, parsed in kept:
        if not guards.matches(parsed, tool, tool_input, root):
            continue
        rule = store.rule_for(root, rid)
        if rule is None:  # its rule file no longer holds it: the .md wins (§7)
            continue
        today = datetime.date.today().isoformat()
        if (
            isinstance(session, str)
            and session
            and store.take_grant(root, rid, session, _what(tool, tool_input, root), today)
        ):
            log("PreToolUse", f"{rid}: its one allowed use went through")
            continue
        log("PreToolUse", f"denied {tool} by {rid}")
        why = f" (why: {rule['why']})" if rule["why"] else ""
        return (
            f"never-say-it-twice blocked this: it breaks rule {rid}, kept in {rule['file']}: {rule['text']}{why}. "
            f"If the person wants it anyway, they can type `nsit allow {rid}` to let one use through."
        )
    return None


def _no_tag(payload, event, rejects):
    """The no-tag backstop (§5): the ask to block the stop once with, when this turn's prompt was nominated and
    the reply kept no tag, else None. Only for this turn's own note, and never after a block (`stop_hook_active`),
    so it costs at most one short extra turn. A missing or older note is no reason to block: nothing is logged."""
    if payload.get("stop_hook_active") is True:
        return None
    try:
        note = _load_note(payload)
    except Skip:
        return None
    if note["prompt_id"] != payload.get("prompt_id") or note.get("nominated") is not True:
        return None
    log(event, "no tag in a nominated turn; asked once")
    return nominate.no_tag_ask(note.get("forbids") is True, rejects[0]["reason"] if rejects else None)


def on_stop(payload, event):
    """Keeps the closing tags' rules and guards. Returns the reason to block the stop once (§5, §12) when a rule
    kept this turn names a command or a path and has no guard, else None."""
    reply = payload.get("last_assistant_message")
    if not isinstance(reply, str):
        raise Skip("the input has no last_assistant_message; nothing kept")
    adds, guard_tags, rejects = tags.parse_all(reply)
    for r in rejects:
        log(event, f"tag refused: {r['reason']}")  # the reason only: the tag is raw reply text
    if not adds and not guard_tags:
        return _no_tag(payload, event, rejects)
    note = _load_note(payload)
    if note["prompt_id"] != _prompt_id(payload):
        raise Skip("the prompt note is from another turn (prompt_id differs); nothing kept")
    root = _project_root(payload)
    # A guard only when this turn's words forbid changing files or running a command (the person's call, 7 Dec):
    # when unsure, the rule is kept with no guard.
    forbids = note.get("forbids") is True
    for g in guard_tags:
        if forbids:
            log(event, store.set_guard(root, g["id"], g["guard"])[1])
        else:
            log(event, f"guard tag for {g['id']} refused: this turn's words forbid no file change or command")
    if not adds:
        return None
    items = [dict(a, said=note["excerpt"], guard=a.get("guard") if forbids else None) for a in adds]
    try:
        results = store.add(root, items, note["date"])
    except OSError as e:
        raise Skip(f"could not keep the rules: {e}")
    unguarded = []
    for a, r in zip(adds, results):
        if r["note"]:
            log(event, r["note"])
        log(event, f"kept {r['id']} in {r['file']}" if r["ok"] else f"rule refused: {r['reason']}")
        if r["ok"] and a.get("guard") and not forbids:
            log(event, f"guard for {r['id']} left off: this turn's words forbid no file change or command")
        elif r["ok"] and a.get("guard") and not r["guard"]:
            log(event, f"guard for {r['id']} dropped: not a usable guard")
        if forbids and r["ok"] and not r["guard"] and guards.names_command_or_path(a["text"], root):
            unguarded.append(r["id"])
    if not unguarded or payload.get("stop_hook_active") is True:
        return None
    ids = ", ".join(unguarded)
    example = unguarded[0]
    return (
        f"never-say-it-twice: the rule you just kept ({ids}) has no guard. Only if the person's own words forbid "
        "running a command or changing certain files, end your reply with "
        f'<nsit guard="{example}">Bash(the command *)</nsit> or <nsit guard="{example}">Edit(glob of the files)'
        "</nsit> (one per rule), so a break can be blocked. A rule about how to write code needs none; when unsure, "
        "add no guard and just say in one line that it needs none."
    )


def _safely(event, handler, payload):
    """handler(payload), or None when it skips or crashes: logged, scrubbed, no traceback. A crash never blocks
    (§17): nothing is printed, so a PreToolUse call is allowed and a stop goes through."""
    try:
        return handler(payload)
    except Skip as e:
        log(event, e)
    except Exception as e:  # noqa: BLE001  a crash never blocks (§17)
        log(event, f"crashed: {type(e).__name__}: {e}")
    return None


def _write(text):
    sys.stdout.buffer.write((text + "\n").encode("utf-8", "replace"))


def main(argv):
    event = argv[1] if len(argv) > 1 else "(none)"
    try:
        if event not in ("UserPromptSubmit", "PreToolUse", "Stop"):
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
    if event == "UserPromptSubmit":
        lines = (
            (_safely(event, on_allow, payload) or [])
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
    else:
        reason = _safely(event, lambda p: on_stop(p, event), payload)
        if reason:
            _write(json.dumps({"decision": "block", "reason": reason}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
