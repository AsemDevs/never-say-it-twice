"""The hooks' entry point: `python3 -I -B nsit/main.py <Event>`, with the hook's JSON on stdin (DECISIONS §17).

- UserPromptSubmit: saves the prompt's excerpt (§6), the date and the prompt_id as this session's note in the
  plugin data folder, and prints the reminder as plain-text context when the prompt may hold a correction (§5).
- Stop: if the note belongs to this turn (same prompt_id), keeps the tags that close the reply (§4), with the
  excerpt as their source, in one store call, so each rule file is written once per turn (§8).

It never blocks: everything is caught, logged as one scrubbed line to stderr and `$CLAUDE_PLUGIN_DATA/nsit.log`,
and it exits 0. Only the reminder goes to stdout, which Claude sees; Claude never sees an exit-0 hook's stderr.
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
    from nsit import nominate, scrub, store, tags
except Exception as e:  # a broken install: one plain line, no traceback, and the launcher exits 0
    _err("never-say-it-twice: could not load its modules (%s); off for this hook" % type(e).__name__)
    sys.exit(0)

LOG_FILE = "nsit.log"
SESSIONS_DIR = "sessions"
# The session id becomes a file name, so it must have this shape.
_SESSION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}")


class Skip(Exception):
    """Nothing to do for this input; the message says why, for the log."""


def _data_dir():
    """$CLAUDE_PLUGIN_DATA when it's an absolute path, else None: a relative one would land in the project."""
    data = os.environ.get("CLAUDE_PLUGIN_DATA")
    return data if data and os.path.isabs(data) else None


def log(event, message):
    """One scrubbed line to stderr and, when the data folder is usable, to nsit.log."""
    line = " ".join(scrub.scrub("never-say-it-twice %s: %s" % (event, message)).split())
    _err(line)
    data = _data_dir()
    if not data:
        return
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        os.makedirs(data, exist_ok=True)
        with open(os.path.join(data, LOG_FILE), "a", encoding="utf-8", errors="replace") as f:
            f.write("%s %s\n" % (stamp, line))
    except OSError as e:
        _err("never-say-it-twice: could not write %s: %s" % (LOG_FILE, scrub.scrub(str(e))))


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
    }
    path = _note_path(payload.get("session_id"))
    try:
        store.write_file(path, json.dumps(note) + "\n")
    except OSError as e:
        raise Skip("could not save the prompt note: %s" % e)
    # Only with a saved note: without one, a tag Claude adds couldn't be kept.
    return nominate.REMINDER if nominate.hits(prompt) else None


def _load_note(payload):
    path = _note_path(payload.get("session_id"))
    try:
        with open(path, encoding="utf-8") as f:
            note = json.load(f)
    except FileNotFoundError:
        raise Skip("no prompt note for this session; nothing kept")
    except (OSError, ValueError) as e:
        raise Skip("the prompt note can't be read (%s); nothing kept" % type(e).__name__)
    if not isinstance(note, dict) or not all(isinstance(note.get(k), str) for k in ("prompt_id", "excerpt", "date")):
        raise Skip("the prompt note is not a note; nothing kept")
    return note


def on_stop(payload, event):
    reply = payload.get("last_assistant_message")
    if not isinstance(reply, str):
        raise Skip("the input has no last_assistant_message; nothing kept")
    adds, rejects = tags.parse(reply)
    for r in rejects:
        log(event, "tag refused: %s" % r["reason"])  # the reason only: the tag is raw reply text
    if not adds:
        return
    note = _load_note(payload)
    if note["prompt_id"] != _prompt_id(payload):
        raise Skip("the prompt note is from another turn (prompt_id differs); nothing kept")
    root = _project_root(payload)
    items = [dict(a, said=note["excerpt"]) for a in adds]
    try:
        results = store.add(root, items, note["date"])
    except OSError as e:
        raise Skip("could not keep the rules: %s" % e)
    for r in results:
        if r["note"]:
            log(event, r["note"])
        log(event, "kept %s in %s" % (r["id"], r["file"]) if r["ok"] else "rule refused: %s" % r["reason"])


def main(argv):
    event = argv[1] if len(argv) > 1 else "(none)"
    try:
        if event not in ("UserPromptSubmit", "Stop"):
            raise Skip("unknown event")
        try:
            payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
        except ValueError:
            raise Skip("the input is not JSON")
        if not isinstance(payload, dict):
            raise Skip("the input is not a JSON object")
        if event == "UserPromptSubmit":
            context = on_prompt(payload)
            if context:
                sys.stdout.buffer.write((context + "\n").encode("utf-8"))
        else:
            on_stop(payload, event)
    except Skip as e:
        log(event, e)
    except Exception as e:  # a crash never blocks (§17): logged, scrubbed, no traceback
        log(event, "crashed: %s: %s" % (type(e).__name__, e))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
