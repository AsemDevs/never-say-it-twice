"""Parse `<nsit add ...>rule | why: reason</nsit>` tags from Claude's final reply (DECISIONS, How Claude hands a rule
over).

Only the tags that close the reply count: one after another at its very end, with nothing but whitespace between
them. A tag earlier in the reply (quoted from a file, inside a code fence, followed by more text) is refused, so
text Claude merely shows can't plant a rule. It knows `add`; `replace="rN"`, an add that ends rule rN, and
`apart="rN"`, an add that is a different rule from rN though the two read as contradicting; and `guard`, which gives a
rule kept without a guard its guard, optionally with `check="…"`; `end="rN"`, also written `remove` or `retire`. An
add may also come in two shapes some models write: a why inside the opening tag, and the rule text as a `rule="…"`
attribute. An add may leave out the word `add` when its first attribute is scope,
task, moment or rule, and may be written `<nsit-add`. Any other `<nsit` opening in the closing block is refused with
its form, so it is told back, never unseen (DECISIONS, "No nsit tag is unseen").
The hook fills in the source, never Claude.
"""

import re

from . import scrub

# An add may leave out the word `add` when its first attribute is scope, task, moment or rule (a model may write
# `<nsit task="…">`, and without this no tag would be seen and nothing kept); and `add` may be joined on
# (`<nsit-add`, `<nsit_add`). No nsit tag may go unseen, and one is kept when its meaning is clear.
_ADD = r"(?:add\b|(?=(?:scope|task|moment|rule)\s*=))"
_OPEN = r"<nsit(?:\s+|[-_:](?=add\b))"
# every opening of an nsit tag, known or not: what isn't a well-formed tag is told back with its form, never unseen
_START = re.compile(r"<nsit(?=[\s>/:_-]|$)", re.IGNORECASE)
# the long-standing openings: a broken one of these is told about wherever it is; any other opening only in the
# closing block, so `<nsit>` in prose or a code block earlier in the reply stays plain text
_OLD_START = re.compile(r"<nsit\s+(?:add\b|(?=(?:scope|task|moment)\s*=)|guard\s*=|end\s*=|replace\s*=)", re.IGNORECASE)
_VERB = re.compile(r"<nsit[\s:_-]*(\w*)", re.IGNORECASE)
_ENDS = ("end", "remove", "retire")
ADD_FORM = '<nsit add scope="…">the rule | why: the reason</nsit>'
_HAS_ADD = re.compile(r"<nsit[\s:_-]+add\b", re.IGNORECASE)
END_FORM = '<nsit end="rN"></nsit>'
# `<nsit add …>` or `<nsit replace="r4" …>` (an add that retires the rule it replaces). Two shapes some models
# write are kept too: a why inside the opening tag, before it closes (`| why: …` or
# `| why="…"`, group 2 or 3/4), and the rule text as a `rule="…"` attribute. Group 5, the body, is None when the tag
# ends the reply unclosed; parse_every keeps that only when the rule text is in `rule="…"`.
_TAG = re.compile(
    _OPEN + r"""(?:""" + _ADD + r"""|(?=replace\s*=))((?:\s*\w+\s*=\s*(?:"[^"]*"|'[^']*'))*)"""
    # the colon form runs straight to the `>`, and the unclosed form ends at the `>` with only whitespace after it, so
    # the match never takes the reply's trailing whitespace and never backtracks a whitespace run twice
    r"""(?:\s*\|\s*why\s*(?::([^<>"]*)|=\s*(?:"([^"]*)"|'([^']*)')\s*)|\s*)"""
    r""">(?:(.*?)</nsit>|(?=\s*\Z))""",
    re.DOTALL | re.IGNORECASE,
)
# `<nsit guard="r5">Edit(shop/platform/**)</nsit>`: a guard for a rule kept without one (the backstop's ask).
# A file guard may carry `check="print("`: then only an edit that adds that text breaks it.
_GUARD_TAG = re.compile(
    r"""<nsit\s+guard\s*=\s*(?:"([^"]*)"|'([^']*)')(?:\s+check\s*=\s*(?:"([^"]*)"|'([^']*)'))?\s*>(.*?)</nsit>""",
    re.DOTALL | re.IGNORECASE,
)
# `<nsit end="r5"></nsit>`: the rule ended (DECISIONS, When a rule ends); any words inside are ignored. `remove="r5"`
# and `retire="r5"` mean the same
_END_TAG = re.compile(
    r"""<nsit\s+(?:end|remove|retire)\s*=\s*(?:"([^"]*)"|'([^']*)')\s*>(.*?)</nsit>""", re.DOTALL | re.IGNORECASE
)
# A common mistake from smaller models: the why inside the opening tag and no rule text anywhere. A retry repeats it
# when told only "no closing </nsit>", so the reason names the mistake and where the rule text goes. It never quotes
# the tag's own words.
WHY_IN_OPENING_TAG = (
    "malformed tag: the why is inside the opening tag and there is no rule text; close the opening tag with > right "
    "after its attributes, then write the rule, then | why: and the reason, then </nsit>. The form is "
    '<nsit add scope="…">the rule | why: the reason</nsit>'
)
# the same mistake in a replace tag is shown the replace form
WHY_IN_OPENING_TAG_REPLACE = WHY_IN_OPENING_TAG.replace('<nsit add scope="…">', '<nsit replace="rN" scope="…">')
# the opening of an add whose attributes are followed straight by `| why:` or `| why=`
_WHY_OPENING = re.compile(
    _OPEN + r"""(?:""" + _ADD + r"""|(?=replace\s*=))((?:\s*\w+\s*=\s*(?:"[^"]*"|'[^']*'))*)\s*\|\s*why\s*[:=]""",
    re.IGNORECASE,
)
_RULE_ID = re.compile(r"r[1-9]\d{0,8}")
_CLOSE = re.compile(r"</nsit>", re.IGNORECASE)
_ATTR = re.compile(r"""(\w+)\s*=\s*(?:"([^"]*)"|'([^']*)')""")
_WHY = re.compile(r"\|\s*why\s*:", re.IGNORECASE)
# the opening tag read one attribute at a time: a first bare word (the verb), then name= and a quoted value each
_OPEN_WORD = re.compile(r"\s*\w+(?=[\s>]|$)")
_OPEN_NAME = re.compile(r"\s*\w+\s*=\s*")
_NEXT_NAME = re.compile(r"\w+\s*=")


def _quote_in_value(reply, start):
    """True when the opening tag at `start`, read attribute by attribute as the parser reads it, has a double-quoted
    value cut short by a double quote inside it: right after the closing quote comes more text, not a space, a `>`
    or the next name=. A single-quoted value is skipped whole, and the reading stops at the first `>` outside a
    value or at anything that isn't an attribute, so rule text after the opening tag is never read."""
    i = start + len("<nsit")
    word = _OPEN_WORD.match(reply, i)  # the verb, when it is a bare word; no other bare word is read
    if word:
        i = word.end()
    while i < len(reply):
        name = _OPEN_NAME.match(reply, i)
        if not name:
            return False
        i = name.end()
        quote = reply[i : i + 1]
        if quote not in ("'", '"'):
            return False
        end = reply.find(quote, i + 1)
        if end < 0:
            return False
        i = end + 1
        rest = reply[i:]
        if quote == '"' and rest and not (rest[0].isspace() or rest.startswith((">", "/>")) or _NEXT_NAME.match(rest)):
            return True
        if rest.startswith((">", "/>")):
            return False
    return False


# one space inside a folder or file name is fine (`Assets/My Scripts/**`); never at a name's
# start or end, never two, never a tab or a newline
_GLOB_OK = re.compile(r"^[^\s\"'\\`<>|]+(?: [^\s\"'\\`<>|]+)*$")
_EDGE_SPACE = re.compile(r"(?:^|[/{,]) | (?:$|[/},])")
_ROOTED = re.compile(r"(?:^|[{,])/")
_EVERYWHERE = ("*", "**")
# A task rule's cue words: a few short words or phrases naming the kind of work, matched in the prompt.
_CUE = re.compile(r"^[a-z0-9][a-z0-9 _-]{0,39}$")
MAX_CUES = 8
MAX_CUE_WORD = 20


def cues(task):
    """The cue words of a `task` attribute (comma-separated), lower case, or None when it holds none or any is
    unusable: longer than 40 characters, any word in it longer than 20, holding anything but letters, digits, spaces,
    `_` and `-`, or anything the scrubber would drop (DECISIONS, Secrets). The scrub runs on the cue as written, in
    upper case and in the lower case form that is stored: some key shapes match only one case (`AKIA…`, `dapi…`)."""
    if not isinstance(task, str):
        return None
    raw = [" ".join(w.split()) for w in task.split(",") if w.strip()]
    if any(scrub.scrub(f) != f for w in raw for f in (w, w.upper(), w.lower())):
        return None
    words = list(dict.fromkeys(w.lower() for w in raw))
    if (
        not words
        or len(words) > MAX_CUES
        or not all(_CUE.match(w) and all(len(p) <= MAX_CUE_WORD for p in w.split()) for w in words)
    ):
        return None
    return words


# A cue word's ending that comes off for matching, when four letters or more are left: "refunding" also reaches
# "refund". Longest first, so "processes" loses "es". Not doubled consonants ("shipping" stays "shipp") nor -ies/-y.
_ENDINGS = ("ing", "ed", "es", "s")
_MIN_STEM = 4


def _stem(word):
    for ending in _ENDINGS:
        if word.endswith(ending) and not word.endswith("ss") and len(word) - len(ending) >= _MIN_STEM:
            return word[: -len(ending)]
    return word


def cue_in(cue, text):
    """Whether `text` holds the cue: each of its words, or that word's stem, at the start of a word in `text`, in
    order, in any case. A stem match takes in everything the cue as written matched, since the stem is its start."""
    words = [re.escape(_stem(w)) for w in cue.split()]
    return re.search(r"(?<!\w)" + r"\w*\s+".join(words), text, re.IGNORECASE) is not None


def moment(value):
    """A `moment` attribute in its one form: "start", "stop", or a command pattern `Bash(git commit*)`; None when
    it's none of those, or when the scrubber would change it as written, in upper or in lower case (DECISIONS,
    Secrets)."""
    from . import guards  # guards imports this module

    if not isinstance(value, str) or len(value) > 200:
        return None
    value = value.strip()
    if value.lower() in ("start", "stop"):
        return value.lower()
    if any(scrub.scrub(f) != f for f in (value, value.upper(), value.lower())):
        return None
    parsed = guards.parse(value)
    # `Bash(` exactly: a guard may name its tool in any case, a moment keeps its one form
    if parsed is None or not value.startswith("Bash(") or guards.clean(value) != guards.text(parsed):
        return None
    return guards.text(parsed)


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


# At most this many brace alternatives in one glob (the person's call, 9 Dec: "cap it"): `{a,b}` twenty times is a
# million, each a regex on every file call a guard checks, and the hook ran past its time limit
BRACE_CAP = 64
# deeper nesting, or a longer glob with braces, counts as over the cap before any expanding: each level is one more
# pass over the whole glob, so depth alone made a glob of one alternative slow
_BRACE_DEPTH = 8
_BRACE_LENGTH = 1000
_BRACE = re.compile(r"\{([^{}]*)\}")


def _brace_depth(pattern):
    depth = deepest = 0
    for c in pattern:
        if c == "{":
            depth += 1
            deepest = max(deepest, depth)
        elif c == "}":
            depth -= 1
    return deepest


def expand_braces(pattern, cap=BRACE_CAP):
    """`pattern` with its `{a,b}` alternatives expanded, innermost first, or None when there would be more than `cap`,
    or when its braces nest deeper than _BRACE_DEPTH or it is longer than _BRACE_LENGTH with braces in it. Every
    pattern still to expand gives at least one result, so the count never passes `cap` unseen."""
    if "{" in pattern and (len(pattern) > _BRACE_LENGTH or _brace_depth(pattern) > _BRACE_DEPTH):
        return None
    done, work = [], [pattern]
    while work:
        p = work.pop()
        m = _BRACE.search(p)
        if not m:
            done.append(p)
            continue
        alternatives = m.group(1).split(",")
        if len(done) + len(work) + len(alternatives) > cap:
            return None
        work.extend(p[: m.start()] + alt + p[m.end() :] for alt in reversed(alternatives))
    return done


def valid_scope(scope):
    """The globs in a comma-separated `scope` attribute, in their one form (scope_form), checked by valid_globs."""
    return valid_globs(scope_form(_split_globs(scope) if scope is not None else None))


def scope_form(globs):
    """A scope's globs as `paths:` reads them: a leading `./` dropped, and a folder written with a trailing `/`
    (`shop/`) as everything under it (`shop/**`), so `shop/`, `./shop/` and `./shop/**` are all `shop/**`. Without
    this they would load nowhere. A repeat is dropped. Anything that isn't a list of strings is left for
    valid_globs to refuse."""
    if not isinstance(globs, (list, tuple)) or not all(isinstance(g, str) for g in globs):
        return globs
    out = []
    for g in globs:
        while g.startswith("./"):
            g = g[2:]
        if g.endswith("/"):
            g = g.rstrip("/") + "/**" if g.rstrip("/") else ""
        if g not in out:
            out.append(g)
    return out


def valid_globs(globs, cap=True):
    """`globs`, or ["*"] when any of them means everywhere, or None when the list is empty or any glob is unsafe:
    empty, absolute, `..` or `~` anywhere, quotes, a space at the start or end of a name or two in a row, tabs,
    newlines, unbalanced braces, and with `cap`, braces over the cap (expand_braces). One space inside a name is
    fine. A stored guard is read back with `cap` off, so one kept before the cap still blocks."""
    if (
        not isinstance(globs, (list, tuple))
        or not globs
        or any(
            not isinstance(g, str) or not g or _split_globs(g) is None or (cap and expand_braces(g) is None)
            for g in globs
        )
    ):
        return None
    for g in globs:
        # `~` and `..` anywhere, and `/` at the start of the glob or of a brace alternative (`{a,/etc}`)
        bad = not _GLOB_OK.match(g) or _EDGE_SPACE.search(g)
        if g not in _EVERYWHERE and (bad or "~" in g or ".." in g or _ROOTED.search(g)):
            return None
    return ["*"] if any(g in _EVERYWHERE for g in globs) else globs


NOT_AT_END = "not at the end of the reply"
_WHY_MARK = re.compile(r"\|\s*why\b", re.IGNORECASE)


def _closing_tags(reply):
    """[(start, match or None)] for every `<nsit add` or `<nsit guard=`, and the set of starts that belong to the
    closing block."""
    found, covered = [], 0
    for s in _START.finditer(reply):
        m = _TAG.match(reply, s.start()) or _GUARD_TAG.match(reply, s.start()) or _END_TAG.match(reply, s.start())
        if m is None and s.start() < covered:  # a broken one inside a tag's own text (a rule about `<nsit>` tags)
            continue
        covered = max(covered, m.end()) if m else covered
        found.append((s.start(), m))
    closing, boundary = set(), len(reply.rstrip())
    for start, m in reversed(found):
        end = m.end() if m else None
        if end is None:
            close = _CLOSE.search(reply, start)
            # an unclosed one that looks like a tag (nothing after it but attributes, or a `| why` after its `>`) runs
            # to the end of the reply: it closes the reply too, so a good tag before it isn't refused as not at the end.
            # Any other ends at its `>`, so `an <nsit> rule if you like` stays prose.
            # It must also sit on the reply's last line: an example followed by more lines of prose, or a code block
            # that closes after it, is never the reply's closing tag
            gt = reply.find(">", start)
            last_line = "\n" not in reply[start:boundary]
            looks = last_line and (gt < 0 or _WHY_MARK.search(reply, gt, boundary))
            end = close.end() if close else (boundary if looks else gt + 1)
        if end > boundary or reply[end:boundary].strip():
            break
        closing.add(start)
        boundary = start
    return found, closing


def _malformed(reply, start):
    """Why the tag at `start` doesn't parse."""
    verb = _VERB.match(reply, start).group(1).lower()
    if verb in _ENDS:
        form = END_FORM
    elif verb == "replace":
        form = '<nsit replace="rN" scope="…">the rule | why: the reason</nsit>'
    elif verb == "guard":
        form = '<nsit guard="rN">Edit(glob)</nsit>'
    else:
        form = ADD_FORM
    close = _CLOSE.search(reply, start)
    if _why_without_rule(reply, start, close):
        return WHY_IN_OPENING_TAG_REPLACE if verb == "replace" else WHY_IN_OPENING_TAG
    if verb in ("remove", "retire"):
        problem = "an end is written with the id of a kept rule"
    elif verb not in ("add", "end", "replace", "guard", "scope", "task", "moment", "rule"):
        problem = "the tag names no add, end, guard or replace"
    elif _quote_in_value(reply, start):
        problem = (
            "a value in double quotes holds a double quote, which ends it early; put that value in single quotes "
            "(name='…') or use single quotes inside it"
        )
    elif close is None:
        problem = "no closing </nsit>"
    elif ">" not in reply[start : close.start()]:
        problem = "the opening tag has no >"
    else:
        problem = 'the opening tag holds something other than name="value" attributes'
    return f"malformed tag: {problem}; the form is {form}"


def _why_without_rule(reply, start, close):
    """True when the tag at `start` is an add whose attributes are followed straight by its why, with no `rule="…"`
    and nothing but whitespace between the end of the opening tag (or the why, when there is no `>`) and its close."""
    m = _WHY_OPENING.match(reply, start)
    if m is None or any(k.lower() == "rule" for k, _, _ in _ATTR.findall(m.group(1))):
        return False
    rest = reply[m.end() : close.start() if close else len(reply)]
    return ">" not in rest or not rest[rest.index(">") + 1 :].strip()


def parse(reply):
    """(adds, rejects): parse_all without the guard tags."""
    adds, _, rejects = parse_all(reply)
    return adds, rejects


def parse_all(reply):
    """(adds, guards, rejects): parse_every without the end tags."""
    adds, guards, _, rejects = parse_every(reply)
    return adds, guards, rejects


def parse_every(reply):
    """(adds, guards, ends, rejects): each add has scope (list of globs), text, why, until, anchor, guard, task (cue
    words or None), moment (its one form or None; a tag with `task` or `moment` and no or an empty `scope` applies
    everywhere, and a moment with a folder scope is refused); each guard has the rule id and the guard as written;
    each end is a rule id; each reject has the raw tag and a reason."""
    reply = reply or ""
    found, closing = _closing_tags(reply)
    adds, guards, ends, rejects = [], [], [], []
    for start, m in found:
        raw = m.group(0) if m else reply[start : start + 200]
        at_end = start in closing
        if m is None:  # its shape is wrong: say what's wrong, not where it is
            if at_end or _OLD_START.match(reply, start):
                rejects.append({"tag": raw, "reason": _malformed(reply, start), "closing": at_end})
            continue
        if not at_end:
            rejects.append({"tag": raw, "reason": NOT_AT_END, "closing": False})
            continue
        if m.re is _END_TAG:
            rid = (m.group(1) or m.group(2) or "").strip().lower()
            if not _RULE_ID.fullmatch(rid):
                rejects.append({"tag": raw, "reason": f"an end tag needs a rule id; the form is {END_FORM}"})
            elif rid not in ends:
                ends.append(rid)
            continue
        if m.re is _GUARD_TAG:
            rid = (m.group(1) or m.group(2) or "").strip().lower()  # `R3` is r3, as in an end tag
            if not _RULE_ID.fullmatch(rid) or not m.group(5).strip():
                rejects.append({"tag": raw, "reason": "a guard tag needs a rule id and a guard"})
            else:
                check = m.group(3) if m.group(3) is not None else m.group(4)
                guards.append({"id": rid, "guard": m.group(5).strip(), "check": check})
            continue
        pairs = _ATTR.findall(m.group(1))
        attrs = {k.lower(): a or b for k, a, b in pairs}  # unmatched quote style is ""
        if [k.lower() for k, _, _ in pairs].count("rule") > 1:  # a repeated rule="…" is refused
            rejects.append({"tag": raw, "reason": "two rule texts or two whys: give each once"})
            continue
        body = m.group(5)
        if body is None and "rule" not in attrs:  # an unclosed tag counts only in the rule="…" shape
            rejects.append({"tag": raw, "reason": _malformed(reply, start)})
            continue
        parts = _WHY.split(body or "", maxsplit=1)
        text = parts[0].strip()
        why = parts[1].strip() if len(parts) > 1 else ""
        opening_why = next((g for g in m.group(2, 3, 4) if g is not None), None)
        if ("rule" in attrs and text) or (opening_why is not None and len(parts) > 1):
            rejects.append({"tag": raw, "reason": "two rule texts or two whys: give each once"})
            continue
        if "rule" in attrs:
            text = attrs["rule"].strip()
        if opening_why is not None:
            why = opening_why.strip()
        task = cues(attrs.get("task")) if "task" in attrs else None
        when = moment(attrs.get("moment")) if "moment" in attrs else None
        # a task or moment rule applies to its kind of work wherever it lands. An empty scope="" next to it means the
        # same: a good task rule may come as task="…" scope="", and would otherwise be lost
        if (task or when) and not (attrs.get("scope") or "").strip():
            attrs["scope"] = "*"
        scope = valid_scope(attrs.get("scope"))
        reason = None
        replace = attrs.get("replace", "").strip().lower() if "replace" in attrs else None
        apart = attrs.get("apart", "").strip().lower() if "apart" in attrs else None
        if replace is not None and not _RULE_ID.fullmatch(replace):
            reason = 'replace needs the id of a kept rule, like replace="r4"'
        elif apart is not None and not _RULE_ID.fullmatch(apart):
            reason = 'apart needs the id of a kept rule, like apart="r4"'
        elif "task" in attrs and task is None:
            reason = "unusable task cue words"
        elif "moment" in attrs and when is None:
            reason = 'unusable moment: use "start", "stop" or a command like Bash(git commit*)'
        elif when and scope != ["*"]:
            reason = "a moment rule applies everywhere: leave scope out"
        elif "scope" not in attrs:
            reason = "no scope"
        elif scope is None:
            reason = "unsafe or empty scope"
        elif not text:
            reason = "no rule text"
            if opening_why is not None:
                reason = WHY_IN_OPENING_TAG_REPLACE if replace is not None else WHY_IN_OPENING_TAG
        elif not why:
            reason = "no why"
        # a tag without the word add is shown its form
        if reason and replace is None and ADD_FORM not in reason and not _HAS_ADD.match(raw):
            reason += f"; the form is {ADD_FORM}"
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
                "task": task,
                "moment": when,
                "replace": replace,
                "apart": apart,
            }
        )
    return adds, guards, ends, rejects
