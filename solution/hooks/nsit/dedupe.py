"""Write-time dedupe by word overlap (DECISIONS §16; job 5). Words only, no model call (§18).

A text becomes two sets of content words: lower case, split at anything but letters and digits (so
`logging.getLogger(__name__)` is `log`, `getlogger`, `name`), cut to a rough stem, filler dropped. A word right after
a negation ("never", "not", "instead of", …; the first content word after it) is *negated*, the rest *positive*.

- **duplicate**: the two share at least MIN_SHARED words, and the share of the smaller set's words is at least
  DUPLICATE, with no contradiction;
- **contradicts**: they share at least MIN_SHARED words, and one negates a word the other only uses positively
  ("never print()" against "Log with print()");
- **apart**: anything else.

Thresholds are *mine*, pinned in tests/test_plugin_dedupe.py on realistic pairs. Known limits: a negation that
reaches further than its first word or the means after it ("never print or log secrets" negates only `print`), and
two rules on different things that share their words, read wrong. A false duplicate is refused with its id named; a
false contradiction of a kept rule is refused with the ways out, `replace` or `apart` (store._clean_check).
"""

import itertools
import re

DUPLICATE = 0.6
MIN_SHARED = 2

_NEGATION = re.compile(
    r"\b(?:never|no|not|nor|don['’]?t|do not|doesn['’]?t|instead of|rather than|avoid|without|stop using)\b",
    re.IGNORECASE,
)
_TOKEN = re.compile(r"\S+")
_PART = re.compile(r"[a-z0-9]+")
_FILLER_WORDS = (
    "a an the to of for in on at by with and or but as from into through via than then so up any all each every "
    "more most some it its this that these those is are be been was were do does did done here there what "
    "which who when where why how you your we our us i me my they them their he she please just also only again "
    "use using used uses call calls keep kept make sure always must should shall can could would will may might "
    "now new like way thing one get set go add adds added write instead py js ts md lot really very redacted"
)
_FILLER = frozenset(_FILLER_WORDS.split())


def _stem(word):
    """A rough stem, so that `logs`, `logging` and `log` meet, and `messages` meets `message`. Words come split at
    anything but letters and digits, so `collector's` arrives as `collector` and `s`."""
    cut = False
    if word.endswith("ing") and len(word) > 5:
        word, cut = word[:-3], True
    elif word.endswith("ed") and len(word) > 4:
        word, cut = word[:-2], True
    elif word.endswith("s") and not word.endswith("ss") and len(word) > 3:
        word = word[:-1]
    if cut and len(word) >= 4 and word[-1] == word[-2]:
        word = word[:-1]
    return word


def _content(token):
    """A token's content words (its parts, stemmed, without filler)."""
    out = []
    for part in _PART.findall(token.lower()):
        if part in _FILLER or part.isdigit() or len(part) < 2:
            continue
        stem = _stem(part)
        if stem and stem not in _FILLER:
            out.append(stem)
    return out


_MEANS = frozenset(("with", "using", "via", "through"))
_REACH = 8  # tokens a negation looks ahead for its word, and the means word and word after it


def words(text):
    """(positive, negated): the content words of `text`. A negation negates its first content word, or, when that
    word is followed by "with", "using", "via" or "through", the word after it: "don't log with print" rules out
    print, not logging."""
    text = text or ""
    negated_at = set()
    for m in _NEGATION.finditer(text):
        # a few tokens ahead only: listing every token after each negation was quadratic on a pasted log (found in
        # the landing review); a negation's word is never far from it
        toks = list(itertools.islice(_TOKEN.finditer(text, m.end()), _REACH))
        for i, tok in enumerate(toks):
            if not _content(tok.group(0)):
                continue
            means = toks[i + 1] if i + 1 < len(toks) else None
            after = toks[i + 2] if i + 2 < len(toks) else None
            if (
                means is not None
                and after is not None
                and means.group(0).lower() in _MEANS
                and _content(after.group(0))
            ):
                tok = after
            negated_at.add(tok.start())
            break
    pos, neg = set(), set()
    for tok in _TOKEN.finditer(text):
        if _NEGATION.fullmatch(tok.group(0).strip(",;:.!?")):
            continue
        (neg if tok.start() in negated_at else pos).update(_content(tok.group(0)))
    return pos, neg


def _contradicts(a, b):
    """One side negates, and only negates, a word the other side only uses positively."""
    (a_pos, a_neg), (b_pos, b_neg) = a, b
    return bool((a_neg - a_pos) & (b_pos - b_neg)) or bool((b_neg - b_pos) & (a_pos - a_neg))


_CODE = re.compile(r"`([^`\n]+)`")


def _own_code(text, other_words):
    """Whether a backticked span in `text` holds a word that `other_words` lacks."""
    return any(set(_content(span)) - other_words for span in _CODE.findall(text or ""))


def compare(new, old):
    """ "duplicate", "contradicts" or "apart" for two rule texts. Two rules that each name code the other doesn't
    (`make lint` and `make test`) are apart, however alike their other words: a restatement drops code, it doesn't
    swap it for other code."""
    a, b = words(new), words(old)
    wa, wb = a[0] | a[1], b[0] | b[1]
    shared = wa & wb
    if len(shared) < MIN_SHARED:
        return "apart"
    if _contradicts(a, b):
        return "contradicts"
    if _own_code(new, wb) and _own_code(old, wa):
        return "apart"
    # one side negates a word the other says, though it also says it itself ("run npm run quick-check, never npm
    # test" against "run npm test"): not a copy, and too mixed to call a contradiction (the person's case, 8 Dec)
    if (a[1] & (b[0] - b[1])) or (b[1] & (a[0] - a[1])):
        return "apart"
    if len(shared) / min(len(wa), len(wb)) >= DUPLICATE:
        return "duplicate"
    return "apart"


def against_prompt(prompt, rule):
    """ "restates", "changes" or None: whether a prompt says a kept rule again, or changes it. A prompt holds more
    than its rule, so the share is of the rule's words only. The rule is in Claude's words, often with code the
    person never repeats, so a prompt that only-negates a word the rule only-negates ("never print" twice) restates
    it too, given the shared words (job 5's b)."""
    p, r = words(prompt), words(rule)
    wp, wr = p[0] | p[1], r[0] | r[1]
    shared = wp & wr
    if len(shared) < MIN_SHARED or not wr:
        return None
    if _contradicts(p, r):
        return "changes"
    if len(shared) / len(wr) >= DUPLICATE or (p[1] - p[0]) & (r[1] - r[0]):
        return "restates"
    return None


_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")


def instruction_lines(text):
    """[(line number, text)] of a hand-written instruction file's lines that can be compared: not blank, not a
    heading, not inside fenced code; a list marker dropped."""
    out, fence = [], None
    for n, line in enumerate((text or "").splitlines(), 1):
        m = _FENCE.match(line)
        if m:
            fence = None if fence and m.group(1)[0] == fence else (fence or m.group(1)[0])
            continue
        if fence or not line.strip() or line.lstrip().startswith("#"):
            continue
        out.append((n, _BULLET.sub("", line).strip()))
    return out
