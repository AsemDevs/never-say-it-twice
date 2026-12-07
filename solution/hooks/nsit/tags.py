"""Parse `<nsit add ...>rule | why: reason</nsit>` tags from Claude's final reply (DECISIONS §4).

Only the tags that close the reply count: one after another at its very end, with nothing but whitespace between
them. A tag earlier in the reply (quoted from a file, inside a code fence, followed by more text) is refused, so
text Claude merely shows can't plant a rule. It knows `add`, and `guard`, which gives a rule kept without a guard
its guard (§12); other verbs are ignored. The hook fills in the source, never Claude.
"""

import re

_START = re.compile(r"<nsit\s+(?:add\b|guard\s*=)", re.IGNORECASE)
_TAG = re.compile(
    r"""<nsit\s+add\b((?:\s+\w+\s*=\s*(?:"[^"]*"|'[^']*'))*)\s*>(.*?)</nsit>""", re.DOTALL | re.IGNORECASE
)
# `<nsit guard="r5">Edit(shop/platform/**)</nsit>`: a guard for a rule kept without one (§12, the backstop's ask)
_GUARD_TAG = re.compile(r"""<nsit\s+guard\s*=\s*(?:"([^"]*)"|'([^']*)')\s*>(.*?)</nsit>""", re.DOTALL | re.IGNORECASE)
_RULE_ID = re.compile(r"r[1-9]\d{0,8}")
_CLOSE = re.compile(r"</nsit>", re.IGNORECASE)
_ATTR = re.compile(r"""(\w+)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
_WHY = re.compile(r"\|\s*why\s*:", re.IGNORECASE)
_GLOB_OK = re.compile(r"^[^\s\"'\\`<>|]+$")
_ROOTED = re.compile(r"(?:^|[{,])/")
_EVERYWHERE = ("*", "**")


def _split_globs(scope):
    """Comma-separated globs, keeping commas inside braces (`*.{ts,tsx}`). None when braces don't balance."""
    globs, depth, current = [], 0, ""
    for c in scope:
        depth += {"{": 1, "}": -1}.get(c, 0)
        if depth < 0:
            return None
        if c == "," and depth == 0:
            globs.append(current)
            current = ""
        else:
            current += c
    if depth:
        return None
    return [g.strip() for g in globs + [current]]


def valid_scope(scope):
    """The globs in a comma-separated `scope` attribute, checked by valid_globs."""
    return valid_globs(_split_globs(scope) if scope is not None else None)


def valid_globs(globs):
    """`globs`, or ["*"] when any of them means everywhere, or None when the list is empty or any glob is unsafe:
    empty, absolute, `..` or `~` anywhere, quotes, spaces, newlines, unbalanced braces."""
    if (
        not isinstance(globs, (list, tuple))
        or not globs
        or any(not isinstance(g, str) or not g or _split_globs(g) is None for g in globs)
    ):
        return None
    for g in globs:
        # `~` and `..` anywhere, and `/` at the start of the glob or of a brace alternative (`{a,/etc}`)
        if g not in _EVERYWHERE and (not _GLOB_OK.match(g) or "~" in g or ".." in g or _ROOTED.search(g)):
            return None
    return ["*"] if any(g in _EVERYWHERE for g in globs) else globs


def _closing_tags(reply):
    """[(start, match or None)] for every `<nsit add` or `<nsit guard=`, and the set of starts that belong to the
    closing block."""
    found = [
        (s.start(), _TAG.match(reply, s.start()) or _GUARD_TAG.match(reply, s.start())) for s in _START.finditer(reply)
    ]
    closing, boundary = set(), len(reply.rstrip())
    for start, m in reversed(found):
        end = m.end() if m else None
        if end is None:
            close = _CLOSE.search(reply, start)
            end = close.end() if close else None
        if end is None or end > boundary or reply[end:boundary].strip():
            break
        closing.add(start)
        boundary = start
    return found, closing


def _malformed(reply, start):
    """Why the tag at `start` doesn't parse."""
    opening = _START.match(reply, start)
    form = (
        '<nsit guard="rN">Edit(glob)</nsit>'
        if opening and opening.group(0).endswith("=")
        else '<nsit add scope="…">the rule | why: the reason</nsit>'
    )
    close = _CLOSE.search(reply, start)
    if close is None:
        problem = "no closing </nsit>"
    elif ">" not in reply[start : close.start()]:
        problem = "the opening tag has no >"
    else:
        problem = 'the opening tag holds something other than name="value" attributes'
    return f"malformed tag: {problem}; the form is {form}"


def parse(reply):
    """(adds, rejects): parse_all without the guard tags."""
    adds, _, rejects = parse_all(reply)
    return adds, rejects


def parse_all(reply):
    """(adds, guards, rejects): each add has scope (list of globs), text, why, until, anchor, guard; each guard has
    the rule id and the guard as written; each reject has the raw tag and a reason."""
    reply = reply or ""
    found, closing = _closing_tags(reply)
    adds, guards, rejects = [], [], []
    for start, m in found:
        raw = m.group(0) if m else reply[start : start + 200]
        if m is None:  # its shape is wrong wherever it is: say what's wrong, not where it is
            rejects.append({"tag": raw, "reason": _malformed(reply, start)})
            continue
        if start not in closing:
            rejects.append({"tag": raw, "reason": "not at the end of the reply"})
            continue
        if m.re is _GUARD_TAG:
            rid = (m.group(1) or m.group(2) or "").strip()
            if not _RULE_ID.fullmatch(rid) or not m.group(3).strip():
                rejects.append({"tag": raw, "reason": "a guard tag needs a rule id and a guard"})
            else:
                guards.append({"id": rid, "guard": m.group(3).strip()})
            continue
        attrs = {k.lower(): a or b for k, a, b in _ATTR.findall(m.group(1))}  # unmatched quote style is ""
        parts = _WHY.split(m.group(2), maxsplit=1)
        text = parts[0].strip()
        why = parts[1].strip() if len(parts) > 1 else ""
        scope = valid_scope(attrs.get("scope"))
        reason = None
        if "scope" not in attrs:
            reason = "no scope"
        elif scope is None:
            reason = "unsafe or empty scope"
        elif not text:
            reason = "no rule text"
        elif not why:
            reason = "no why"
        if reason:
            rejects.append({"tag": raw, "reason": reason})
            continue
        adds.append(
            {
                "scope": scope,
                "text": text,
                "why": why,
                "until": attrs.get("until"),
                "anchor": attrs.get("anchor"),
                "guard": attrs.get("guard"),
            }
        )
    return adds, guards, rejects
