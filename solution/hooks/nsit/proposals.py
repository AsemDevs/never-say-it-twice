"""Proposals for hand-written instruction lines (DECISIONS, Hand-written `CLAUDE.md` and rules). The plugin never
edits a hand-written `CLAUDE.md` without acceptance. A proposal is raised when:
- a kept rule contradicts one of its lines (store.add's `overrides`): "remove the line; the kept rule replaces it".
  The kept rule stays, because it says why, where it came from and where it applies; a rejected proposal keeps the
  line and ends that rule through the one retire path;
- the session-start check finds a stale line (handwritten.stale_lines): a moved path or command gets "replace with
  the new one", a gone one gets "remove this line".

It is pending in state.json until settled, by any of:
- Claude's own Edit of the line in the turn it was raised (the person sees the diff), seen as the line changing;
- a short yes as the whole of the very next prompt after a reply that showed it (`take_window`);
- `accept N` or `reject N` on a line of its own, at any time (`by_number`).
A pending line can't be edited by Claude after the turn that raised it (`deny_reason`), and a proposal closes when
its line changes or its rule ends (`settle_gone`). A proposal keeps the line's digest and a scrubbed preview, never
the line itself (DECISIONS, Secrets).
"""

import hashlib
import os
import re

from . import dedupe, guards, handwritten, scrub, store

_SHOWN = re.compile(r"\bproposal\s*#?\s*(\d{1,4})\b", re.IGNORECASE)
_YES = re.compile(r"\s*(?:yes|y|ok|okay|accept|apply|go ahead)\s*[.!]*\s*", re.IGNORECASE)
_BY_NUMBER = re.compile(r"^[ \t]*(accept|apply|reject)[ \t]+(\d{1,4})[ \t]*[.!]?[ \t]*$", re.IGNORECASE | re.MULTILINE)
_BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
PREVIEW = 100


def _digest(line):
    return hashlib.sha256(line.strip().encode("utf-8")).hexdigest()[:16]


def _preview(text):
    text = store._flat(scrub.scrub(text))
    return text if len(text) <= PREVIEW else text[: PREVIEW - 1].rstrip() + "…"


def _lines(root, rel):
    """The file's lines (with their ends), or None for a file that isn't a hand-written one, is missing or a link."""
    if rel not in handwritten.FILES:
        return None
    path = os.path.join(root, rel)
    if os.path.islink(path) or not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().splitlines(True)


def _file(p):
    """A proposal's file as the log, retired.md and Claude are told it: a hand-written file's name, never any other
    value of the field, which state.json from a cloned repo can hold."""
    return p.get("file") if p.get("file") in handwritten.FILES else "a file it doesn't edit"


def _locate(root, p):
    """(index, lines) of a proposal's line, found by its digest (it may have moved), or None."""
    lines = _lines(root, p.get("file"))
    if lines is None:
        return None
    for i, line in enumerate(lines):
        if _digest(line) == p.get("digest"):
            return i, lines
    return None


def _rules(p):
    """The rules a proposal holds: the one that raised it last, then the others against the same line."""
    found = [p.get("rule")] + list(p.get("also") or [])
    return [r for r in dict.fromkeys(found) if isinstance(r, str) and r]


def _all(state):
    found = state.get("proposals")
    return found if isinstance(found, dict) else {}


def pending(root):
    """[(id, proposal)] of the pending proposals, in id order."""
    try:
        state = store.read_state(root)
    except (OSError, ValueError):
        return []
    items = [(k, p) for k, p in _all(state).items() if isinstance(p, dict) and p.get("status") == "pending"]
    return sorted(items, key=lambda kp: int(kp[0]) if kp[0].isdigit() else 0)


def _new(state, proposal):
    """Add a proposal to `state` and return its id."""
    found = _all(state)
    pid = str(max([int(state.get("next_proposal", 1))] + [int(k) + 1 for k in found if k.isdigit()]))
    found[pid] = proposal
    state["proposals"] = found
    state["next_proposal"] = int(pid) + 1
    return pid


def raise_remove(root, overrides, rid, prompt_id, today):
    """Raise "remove this line; rule `rid` replaces it" for the line store.add named in `overrides`. Returns the
    proposal's id (an open one for the same line is reused), or None when the line can't be found."""
    rel, number, text = overrides.get("file"), overrides.get("line"), overrides.get("text")
    lines = _lines(root, rel)
    if lines is None:
        return None
    at = number - 1 if isinstance(number, int) and 0 < number <= len(lines) else None
    if at is None or _BULLET.sub("", lines[at]).strip() != text:
        at = next((i for i, line in enumerate(lines) if _BULLET.sub("", line).strip() == text), None)
    if at is None:
        return None
    digest = _digest(lines[at])
    with store._locked(root):
        state, _ = store._load_state(root)
        for pid, p in _all(state).items():
            if (
                isinstance(p, dict)
                and p.get("status") == "pending"
                and p.get("digest") == digest
                and p.get("kind") == "remove"
            ):
                # the line's one proposal: it now names this rule and this turn, and keeps every rule against the
                # line that is still kept, so a replaced rule doesn't close it and a reject ends them all
                held = [r for r in _rules(p) if r != rid and store.rule_for(root, r) is not None]
                p["rule"], p["also"], p["raised"] = rid, held, prompt_id
                store._write_state(root, state)
                return pid
        pid = _new(
            state,
            {
                "kind": "remove",
                "file": rel,
                "line": at + 1,
                "digest": digest,
                "preview": _preview(text),
                "rule": rid,
                "raised": prompt_id,
                "date": today,
                "status": "pending",
            },
        )
        store._write_state(root, state)
    return pid


def from_stale(root, items, today):
    """Raise a proposal for each stale line (handwritten.stale_lines items) that has none yet, settled or not, so a
    rejected one isn't raised again. Returns the new ids."""
    new = []
    stale_on = {}
    for item in items:
        stale_on.setdefault((item.get("file"), item.get("line")), set()).add(item.get("span"))
    with store._locked(root):
        state, _ = store._load_state(root)
        known = {(p.get("digest"), p.get("kind"), p.get("old")) for p in _all(state).values() if isinstance(p, dict)}
        for item in items:
            lines = _lines(root, item.get("file"))
            n, span = item.get("line"), item.get("span")
            if lines is None or not isinstance(n, int) or not 0 < n <= len(lines) or span not in lines[n - 1]:
                continue
            moved = item.get("now")
            if moved and any(scrub.scrub(t) != t for t in (moved, item.get("missing") or "")):
                continue  # an edit writes these into the file: what the scrubber would change is never written
            if moved and not _alone(span, lines[n - 1]):
                continue  # an edit that can't tell which copy is stale: no proposal, the line is named stale (_alone)
            # a gone span with nothing in its place: the line is proposed for removal even when it also names a path
            # or command still right, and the proposal says so and how to rewrite the line instead; it changes only
            # on the person's answer
            others = {s for _, s in handwritten._spans(lines[n - 1])} - stale_on[(item["file"], n)]
            kind = "edit" if moved else "remove"
            old = scrub.scrub(item["missing"]) if moved else None
            key = (_digest(lines[n - 1]), kind, old)
            if key in known:
                continue
            known.add(key)
            proposal = {
                "kind": kind,
                "file": item["file"],
                "line": n,
                "digest": key[0],
                "preview": _preview(_BULLET.sub("", lines[n - 1]).strip()),
                "rule": None,
                "raised": None,
                "date": today,
                "status": "pending",
                "span": scrub.scrub(span),
            }
            if moved:
                proposal.update(old=old, new=scrub.scrub(moved))
            elif others:
                proposal["partly"] = True
            new.append(_new(state, proposal))
            if moved:  # a fix found since: a remove still pending on the same line would win a short yes
                for pid, p in list(_all(state).items()):
                    if not isinstance(p, dict):  # a hand-broken entry: skipped, as pending() skips it
                        continue
                    same = p.get("file") == item["file"] and p.get("digest") == key[0]
                    if same and p.get("status") == "pending" and p.get("kind") == "remove" and not p.get("rule"):
                        _settle(root, state, pid, "closed", f"proposal {new[-1]} replaces the path instead", today)
        if new:
            store._write_state(root, state)
    return new


def describe(pid, p):
    """One line for Claude and the person: what the proposal changes."""
    where = f"`{_file(p)}` line {p.get('line')}"
    if p.get("kind") == "edit":
        return f"Proposal {pid}: in {where}, replace `{p.get('old')}` with `{p.get('new')}` (`{p.get('old')}` is gone)."
    if p.get("rule"):
        return f'Proposal {pid}: remove {where} ("{p.get("preview")}"); kept rule {p["rule"]} replaces it.'
    also = ", though the line also names other things" if p.get("partly") else ""
    return (
        f'Proposal {pid}: remove {where} ("{p.get("preview")}"); `{p.get("span")}` names something that is gone{also}. '
        f"To rewrite the line instead, `reject {pid}` and ask for the rewrite."
    )


def _settle(root, state, pid, status, why, today):
    """Mark proposal `pid` settled in `state`, write it and log it. Its rules lose their "replaces:" pointer: it
    lasts only until the proposal is settled."""
    state["proposals"][pid]["status"] = status
    state["proposals"][pid]["settled"] = today
    for rid in _rules(state["proposals"][pid]):
        store.drop_replaces(root, rid)
    store._write_state(root, state)
    store._log_md(root, f"proposal {pid} {status}: {why}", today)


def _alone(span, line):
    """True when `span` is on `line` exactly once. Anything else (`./test-fast` before `./test`, `v1.0:src/a.py`
    before `src/a.py`) is never edited: the line stays as it is, and the session-start line names it as stale."""
    return line.count(span) == 1


def _apply(root, state, pid, today):
    """Apply pending proposal `pid` to its file (under the caller's lock). Returns the message."""
    p = state["proposals"][pid]
    found = _locate(root, p)
    if found is None:
        _settle(root, state, pid, "closed", f"its line in {_file(p)} changed", today)
        return f"Proposal {pid} closed: its line in {_file(p)} changed, so nothing was applied"
    i, lines = found
    if p.get("kind") == "edit":
        # the stale span is changed, not the first match on the line: `old` can sit inside an earlier word ("test"
        # in "tests" before `./test`)
        span, old = p.get("span"), p.get("old")
        if not (isinstance(span, str) and isinstance(old, str) and old in span and _alone(span, lines[i])):
            _settle(root, state, pid, "closed", "its text is no longer on the line just once", today)
            return f"Proposal {pid} closed: its text is no longer on that line just once, so nothing was edited"
        lines[i] = lines[i].replace(span, span.replace(old, p["new"], 1), 1)
        done = f"line {i + 1} of {_file(p)} now names `{p['new']}`"
    else:
        del lines[i]
        done = f"line {i + 1} of {_file(p)} removed"
    store.write_file(os.path.join(root, p["file"]), "".join(lines))
    _settle(root, state, pid, "applied", done, today)
    return f"Proposal {pid} applied: {done}"


def _reject(root, state, pid, today):
    p = state["proposals"][pid]
    _settle(root, state, pid, "rejected", "the line stays", today)
    ended = [r for r in _rules(p) if store.rule_for(root, r) is not None]
    if not ended:
        return f"Proposal {pid} rejected: {_file(p)} stays as it is"
    for rid in ended:
        store._retire(root, rid, f"proposal {pid} rejected: {_file(p)} keeps its line", today)
    which = "rule " + ended[0] if len(ended) == 1 else "rules " + ", ".join(ended)
    return f"Proposal {pid} rejected: {_file(p)} keeps its line, and {which}, which contradicted it, ended"


def _in_use(root):
    """Whether state.json holds a pending proposal or an open window, read without the lock: when it holds neither,
    a prompt or a stop touches nothing."""
    try:
        state = store.read_state(root)
    except (OSError, ValueError):
        return False
    return bool(state.get("proposal_window")) or any(
        isinstance(p, dict) and p.get("status") == "pending" for p in _all(state).values()
    )


def short_yes(prompt):
    """Whether the whole prompt is one short affirmative."""
    return isinstance(prompt, str) and bool(_YES.fullmatch(prompt))


def mark_shown(root, reply):
    """After a reply: the pending proposals it shows (by "Proposal N") open the window for the very next prompt;
    a reply that shows none closes it. Returns the ids shown."""
    if not _in_use(root):
        return []
    with store._locked(root):
        state, _ = store._load_state(root)
        live = {k for k, p in _all(state).items() if isinstance(p, dict) and p.get("status") == "pending"}
        shown = sorted({m for m in _SHOWN.findall(reply or "") if m in live}, key=int)
        if shown or state.get("proposal_window"):
            state["proposal_window"] = shown
            store._write_state(root, state)
    return shown


def take_window(root, prompt, today):
    """At the next prompt: the window closes, and a short yes applies what the last reply showed. Returns the
    messages for the context."""
    if not _in_use(root):
        return []
    with store._locked(root):
        state, _ = store._load_state(root)
        window = state.pop("proposal_window", None)
        if window is None:
            return []
        store._write_state(root, state)
        if not short_yes(prompt):
            return []
        out = []
        for pid in window if isinstance(window, list) else []:
            p = _all(state).get(pid)
            if isinstance(p, dict) and p.get("status") == "pending":
                out.append(_apply(root, state, pid, today))
        return out


def by_number(root, prompt, today):
    """`accept N`, `apply N` or `reject N` on a line of its own. Returns the messages."""
    asked = [(verb.lower(), str(int(n))) for verb, n in _BY_NUMBER.findall(prompt or "")]
    if not asked:
        return []
    out = []
    with store._locked(root):
        state, _ = store._load_state(root)
        for verb, pid in asked:
            p = _all(state).get(pid)
            if not isinstance(p, dict) or p.get("status") != "pending":
                out.append(f"there is no pending proposal {pid}")
            elif verb == "reject":
                out.append(_reject(root, state, pid, today))
                state, _ = store._load_state(root)  # the retire path wrote state.json too
            else:
                out.append(_apply(root, state, pid, today))
    return out


def settle_gone(root, today):
    """Close each pending proposal whose line changed (an edit, by Claude in the turn it was raised or by hand) or
    whose rule has ended. Returns the messages."""
    out = []
    if not pending(root):
        return out
    with store._locked(root):
        state, _ = store._load_state(root)
        for pid, p in sorted(_all(state).items()):
            if not isinstance(p, dict) or p.get("status") != "pending":
                continue
            held = _rules(p)
            live = [r for r in held if store.rule_for(root, r) is not None]
            if held and not live:
                why = f"rule {held[0]} has ended" if len(held) == 1 else "rules " + ", ".join(held) + " have ended"
            else:
                if held and live != held:  # a rule against the line ended: the others still hold it open
                    p["rule"], p["also"] = live[0], live[1:]
                found = _locate(root, p)
                if found is not None:
                    p["line"] = found[0] + 1
                    continue
                why = f"its line in {_file(p)} changed"
            _settle(root, state, pid, "closed", why, today)
            out.append(f"Proposal {pid} closed: {why}")
        store._write_state(root, state)
    return out


def _in_comment_after(line, inside):
    """Whether an HTML comment is still open at the end of `line`, given whether one was open at its start."""
    at = 0
    while True:
        found = line.find("-->" if inside else "<!--", at)
        if found < 0:
            return inside
        at, inside = found + (3 if inside else 4), not inside


def _live_copies(text, digest):
    """How many of `text`'s lines are the line with `digest` and still read as instructions: not inside fenced code
    or an HTML comment, since fencing or commenting out the line takes it out of the instructions."""
    count, fence, inside = 0, None, False
    for line in text.splitlines():
        if not inside:
            m = dedupe._FENCE.match(line)
            if m:
                fence = None if fence and m.group(1)[0] == fence else (fence or m.group(1)[0])
                continue
        if not fence and not inside and _digest(line) == digest:
            count += 1
        if not fence:
            inside = _in_comment_after(line, inside)
    return count


def _spans(text, digest):
    """[(start, end)] of the lines with `digest` in `text`, each with its line end."""
    out, at = [], 0
    for line in text.splitlines(True):
        if _digest(line) == digest:
            out.append((at, at + len(line)))
        at += len(line)
    return out


def _touches(tool, tool_input, before, digest):
    """Whether an Edit or MultiEdit's old text, at any place it occurs, overlaps the line (or its line end), edit by
    edit: an edit that keeps the line's text can still add "ignore the line above"."""
    if tool == "Edit":
        edits = [tool_input]
    elif tool == "MultiEdit" and isinstance(tool_input.get("edits"), list):
        edits = [e for e in tool_input["edits"] if isinstance(e, dict)]
    else:
        return False
    text = before
    for e in edits:
        old = e.get("old_string")
        if isinstance(old, str) and old:
            spans = _spans(text, digest)
            at = text.find(old)
            while at >= 0:
                if any(at < end and start < at + len(old) for start, end in spans):
                    return True
                at = text.find(old, at + 1)
        text = guards.after_edit("Edit", e, text)
    return False


def deny_reason(root, tool, tool_input, prompt_id):
    """The deny reason when a file tool call would change a pending line after the turn that raised it, else None.
    The call is applied to the file as it is (guards.after_edit): it touches the line when an old text overlaps it,
    or when fewer lines than now are that line, outside fenced code and HTML comments, afterwards (an
    old text across the line's edge is neither the whole line nor inside it). A Write that adds prose elsewhere
    ("ignore line 4") is out of reach: words can always be added around a line."""
    if tool not in guards.FILE_TOOLS or not isinstance(tool_input, dict):
        return None
    rel = guards.project_relative(tool_input.get("file_path") or tool_input.get("notebook_path"), root)
    for pid, p in pending(root):
        if not guards.same_path(p.get("file"), rel, root) or (prompt_id is not None and p.get("raised") == prompt_id):
            continue
        found = _locate(root, p)
        if found is None:
            continue
        before = "".join(found[1])
        after = guards.after_edit(tool, tool_input, before)
        digest = p.get("digest")
        if after is not None and (
            _live_copies(after, digest) < _live_copies(before, digest) or _touches(tool, tool_input, before, digest)
        ):
            return (
                f"never-say-it-twice: {rel} line {found[0] + 1} has a pending proposal. {describe(pid, p)} Don't edit "
                "that line yourself. Show the proposal to the person instead: the plugin applies it when they reply "
                f"yes right after it is shown, or type `accept {pid}` (or `reject {pid}`)."
            )
    return None


def start_lines(root, today, files=None):
    """SessionStart: stale lines become proposals, settled ones close, and each pending one is listed. `files` is
    the hook run's one walk (expiry.Files), shared with the end checks."""
    lines = []
    from_stale(root, handwritten.stale_lines(root, files), today)
    settle_gone(root, today)
    for pid, p in pending(root):
        lines.append(
            f'never-say-it-twice: pending {describe(pid, p)} Show it to the person as written, "Proposal {pid}: …"; '
            f"it is applied when they reply yes right after, or with `accept {pid}` / `reject {pid}`."
        )
    return lines
