"""Nomination (DECISIONS §5, §11): a cheap word list spots a possible correction or lasting preference, and the
hook adds one reminder line. A false hit costs only that line; Claude decides. Also the excerpt (§6): the part
of the prompt quoted as the rule's source.
"""

import re

from . import scrub

EXCERPT_MAX = 200

# §11's words plus general correction and preference markers (DECISIONS "Slice 1's build"), widened on 7 Dec from a
# fresh blind set's dev half (DECISIONS, Word list, "Widened"): undoing what was just done, leaving something alone,
# one thing only, what "you" just did, apostrophe-less negations and "ugh".
_WORDS = re.compile(
    r"\b(?:no|not|never|always|instead|actually|stop|until|because|should|must|prefer|preferred"
    r"|wrong|avoid|dont|do not|we use|rather than|from now on|going forward|make sure|remember"
    r"|(?:revert|undo|restore) (?:that|this|it|them)|bring (?:\w+ )?back|put (?:\S+ ){1,4}back"
    r"|leave (?:\S+ ){1,4}alone|off limits|only use|we only|stick (?:to|with)|ugh"
    r"|you (?:just )?(?:removed|deleted|changed|used|added|broke|renamed|moved|imported|rewrote|reformatted"
    r"|dropped|replaced|touched|edited|modified)"
    r"|didnt|doesnt|isnt|wasnt|werent|arent|cant|wont|shouldnt|wouldnt|couldnt|havent|hasnt)\b"
    r"|\b\w+n['’]t\b",  # don't, isn't, shouldn't, with a straight or curly apostrophe
    re.IGNORECASE,
)
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n+")

REMINDER = (
    "never-say-it-twice: if this message corrects how work is done in this project or states a lasting "
    "preference (not a one-off for this task only), end your final reply with one line per rule: "
    '<nsit add scope="GLOB">the rule, in one sentence | why: the reason given</nsit> where GLOB is the '
    "project-relative path glob of the files the rule applies to (for example src/api/**), or * if it applies "
    'everywhere. If the rule forbids running a command or changing certain files, add guard="Bash(the command *)" '
    'or guard="Edit(glob of those files)" to the tag, so a break can be blocked. The tag only records the rule; it '
    "doesn't change the task. If nothing here is worth keeping, add no tag."
)


def hits(prompt):
    """True when the prompt may hold a correction or a lasting preference."""
    return bool(prompt) and bool(_WORDS.search(prompt))


def _trim(text):
    if len(text) <= EXCERPT_MAX:
        return text
    cut = text[: EXCERPT_MAX - 1]
    if " " in cut:
        cut = cut[: cut.rindex(" ")]
    return cut.rstrip(" ,;:") + "…"


def excerpt(prompt):
    """The prompt from its first hit sentence on (the start of the prompt when nothing hits), scrubbed, with
    whitespace collapsed and trimmed at a word boundary to EXCERPT_MAX characters."""
    if not prompt:
        return ""
    text = scrub.scrub(prompt)
    start = 0
    pos = 0
    for piece in _SENTENCE_END.split(text):
        at = text.find(piece, pos)
        if _WORDS.search(piece):
            start = at
            break
        pos = at + len(piece)
    return _trim(" ".join(text[start:].split()))
