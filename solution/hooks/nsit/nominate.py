"""Nomination (DECISIONS, Who decides what's worth keeping; Spotting a correction): the hook adds the reminder to
every prompt; a cheap word list spots a possible correction or lasting preference, which marks the turn nominated, so
the Stop hook may insist. Claude decides. Also the excerpt: the part of the prompt quoted as the rule's source.
"""

import re

from . import scrub

EXCERPT_MAX = 200

# The correction words (DECISIONS, Spotting a correction) plus general correction and preference markers, widened
# (DECISIONS, Word list) with: undoing what was just done, leaving something alone, one thing only, what "you" just
# did, apostrophe-less negations and "ugh".
_WORDS = re.compile(
    r"\b(?:no|not|never|always|instead|actually|stop|until|because|should|must|prefer|preferred"
    r"|wrong|avoid|dont|do not|we use|rather than|from now on|going forward|make sure|remember"
    r"|whenever|every time|each time|have to"  # remarks about a kind of task
    r"|(?:revert|undo|restore) (?:that|this|it|them)|bring (?:\w+ )?back|put (?:\S+ ){1,4}back"
    r"|leave (?:\S+ ){1,4}alone|off limits|only use|we only|stick (?:to|with)|ugh"
    r"|you (?:just )?(?:removed|deleted|changed|used|added|broke|renamed|moved|imported|rewrote|reformatted"
    r"|dropped|replaced|touched|edited|modified)"
    r"|didnt|doesnt|isnt|wasnt|werent|arent|cant|wont|shouldnt|wouldnt|couldnt|havent|hasnt)\b"
    r"|\b\w+n['’]t\b",  # don't, isn't, shouldn't, with a straight or curly apostrophe
    re.IGNORECASE,
)
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n+")

# The person's own words forbid changing files or running a command: only then is a guard asked for or kept. A
# negation a few words before a verb of changing or running ("don't change anything in", "we never edit", "do not
# ever run"), or a phrase that rules a place out ("leave X alone", "off limits").
# No bare `not` or `can't`: they forbid nothing in "use pnpm install, not npm install" (a tool swap, which gets no
# guard), "I can't run the tests here" or "not staged for commit".
_NEG = (
    r"(?:don['’]?t|do not|never|stop|nobody|no one|shouldn['’]?t|should not|mustn['’]?t|must not|avoid"
    r"|rather you (?:didn['’]?t|did not|not|never)|(?:we|you) (?:can['’]?t|cannot|can not|couldn['’]?t|could not))"
)
_VERB = (
    r"(?:chang(?:e|es|ed|ing)|touch(?:es|ed|ing)?|edit(?:s|ed|ing)?|modif(?:y|ies|ied|ying)|delet(?:e|es|ed|ing)"
    r"|run(?:s|ning)?|execut(?:e|es|ed|ing)|commit(?:s|ted|ting)?|push(?:es|ed|ing)?|install(?:s|ed|ing)?"
    r"|deploy(?:s|ed|ing)?|overwrit(?:e|es|ing|ten))"
)
# Writing, creating or adding files changes them too, active and passive, but only with files, a folder, a path or
# "by hand" in the next few words: alone they are how-tos ("stop adding comments", "stop writing long functions",
# "don't add new dependencies").
_MAKE = r"(?:(?:re)?writ(?:e|es|ing|ten)|(?:re)?wrote|creat(?:e|es|ed|ing)|add(?:s|ed|ing)?)"
_FILES = r"(?:files?|folders?|dir(?:s|ectory|ectories)?|by hand)\b|\S*/|\S*\w\.\w"
_FORBIDS = re.compile(
    rf"\b{_NEG}\s+(?:(?!use\b)\S+\s+){{0,2}}{_VERB}\b"  # "don't use npm install" is a swap, not a keep-out
    rf"|\b{_NEG}\s+(?:(?!use\b)\S+\s+){{0,2}}{_MAKE}\b(?:\s+\S+){{0,3}}?\s+(?:{_FILES})"
    r"|\bleave (?:\S+ ){1,4}alone\b|\boff[- ]limits\b|\bhands off\b|\b(?:stay|keep) (?:out of|away from)\b"
    r"|\bno (?:edits?|changes?) (?:to|in|under)\b",
    re.IGNORECASE,
)

_TAG_FORM = (
    'one line per rule: <nsit add scope="GLOB">the rule, in one sentence | why: the reason given</nsit> where GLOB is '
    "the project-relative path glob of the files the rule applies to (for example src/api/**), or * if it applies "
    'to every change. If the rule is for a kind of work wherever it happens ("whenever you add a migration") rather '
    'than for certain files, write task="a few cue words for that work, with commas between them" in place of '
    "scope, even when that work can happen in any folder: * is only for a rule about every change. "
    'If it is for a point in the work instead ("always do X before you push"), write moment="start" (every '
    'session start), moment="stop" (before you finish a turn that changed files) or moment="Bash(the command*)" '
    "(before that command) in place of scope. The tag only records the rule; it doesn't change the task."
)
# When unsure, keep it: otherwise a correction such as "…use gateway.dispatch for that one instead" can be read as a
# one-off and get no tag. A plain request with nothing to correct still gets none.
_LEAN = (
    "If it corrects how something is done and you're unsure whether that's lasting, keep it: a kept rule can be "
    "dropped later, a lost one has to be said again. A plain request with no correction or preference gets no tag."
)
REMINDER = (
    "never-say-it-twice: if this message corrects how work is done in this project or states a lasting "
    f"preference, end your final reply with {_TAG_FORM} {_LEAN}"
)
# Added to the reminder only when the person's words forbid changing files or running a command.
GUARD_ASK = (
    "Only if the person's own words forbid running a command or changing certain files, add guard=\"Bash(the "
    'command *)" or guard="Edit(glob of those files)" inside the opening tag, so a break can be blocked. A rule '
    "about how to write code gets no guard; when unsure, leave guard out."
)


# Words about how long something holds bring the ask for `until` and `anchor` (DECISIONS, When a rule ends). Only
# then, so the reminder for every other prompt stays as it was.
_LASTS = re.compile(
    r"\b(?:until|till|while|for now|for the time being|as long as|once|in the meantime|temporar(?:y|ily))\b",
    re.IGNORECASE,
)
LASTS_ASK = (
    'If the rule holds only until something happens, add until="…" inside the opening tag: date:YYYY-MM-DD, '
    "branch-merged:NAME, branch-gone:NAME, path-exists:PATH or path-gone:PATH when it is one of those, else the "
    "person's own words for it. If it holds only while some code is there (a flag, a config key, a function, a "
    'script), also add anchor="path/of/the/file::the exact text of that code", naming the file it is in now.'
)


def lasts(prompt):
    """True when the prompt has words about how long something holds (the ones that bring LASTS_ASK)."""
    return bool(prompt) and bool(_LASTS.search(prompt))


def lasts_words(text):
    """The words about how long something holds in `text`, as written ("for now", "until")."""
    return [m.group(0) for m in _LASTS.finditer(text or "")]


# Loose time words can be about the task as well as a rule ("for now just list which files"); the others name a
# condition, which only a rule has ("that holds while OLD_LOG is set").
_LOOSE = frozenset(["for now", "for the time being", "in the meantime"])


def lasts_firm(text):
    """True when `text` has time words that name a condition (until, while, once, …), not only loose ones."""
    return any(" ".join(w.lower().split()) not in _LOOSE for w in lasts_words(text))


def no_end_ask(rid, dropped=None, widened=None):
    """The Stop hook's one ask when a rule was kept with no until or anchor from a
    message that said how long it holds: nothing would ever end it. `dropped` is why its anchor was left off.
    `widened` is (path, folder glob) when the rule, tagged for that one file, was kept for its folder: the ask then
    names the folder scope, so its replace doesn't narrow the rule back."""
    why = f" Its anchor was left off: {dropped}." if dropped else ""
    if widened:
        path, folder = widened
        scope = (
            f'with scope="{folder}" (it was kept for `{folder}`, the folder of `{path}`, because the person\'s words '
            "don't name that file; give the one file only if they meant it)"
        )
    else:
        scope = "with the same scope, task or moment attribute as before"
    return (
        f"never-say-it-twice: this message said how long a rule holds, and rule {rid} was kept with no until or "
        f"anchor, so nothing will end it.{why} If it ends when something happens, or holds only while some code is "
        f'there, end this reply with <nsit replace="{rid}" until="…" anchor="path/of/the/file::the exact text of '
        f'that code">the rule | why: the reason</nsit>, {scope} and only the end attributes that apply. If not, say '
        "so in one line."
    )


def folder_told(rid, path, folder):
    """The Stop hook's told line when rule `rid`, tagged for the one file `path` the person's words never named, was
    kept for its folder `folder` instead, so it reaches new files there too. Nothing is asked: the way back to the
    one file is given, for when the person meant it."""
    return (
        f"never-say-it-twice: rule {rid} was kept for `{folder}`, the folder of `{path}`, because the person's words "
        "don't name that file, so it also reaches new files there. Nothing to do. Only if the person meant that one "
        f'file, end this reply with <nsit replace="{rid}" scope="{path}">the rule | why: the reason</nsit>, with the '
        "same end attributes as before."
    )


def wide_scope_ask(rid, glob, base, touched, untouched):
    """The Stop hook's one ask when folder rule `rid` was kept for `glob`, whose fixed folder `base` holds this
    session's changed files only in its subfolders `touched`, and also holds `untouched`. It offers a narrower
    folder, a task rule for words that name a kind of work, or the whole folder."""

    def names(dirs):
        shown = ", ".join(f"`{base}/{d}/`" for d in dirs[:3])
        return shown + (f" and {len(dirs) - 3} more" if len(dirs) > 3 else "")

    narrower = ", ".join(f"{base}/{d}/**" for d in touched)
    return (
        f"never-say-it-twice: rule {rid} was kept for `{glob}`, but this session changed files only in "
        f"{names(touched)}; that scope also covers {names(untouched)}. If the person's words name only the part "
        f'you worked in, end this reply with <nsit replace="{rid}" scope="{narrower}">the rule | why: the reason'
        "</nsit>. If they name a kind of work wherever it happens rather than a folder, end it with "
        f'<nsit replace="{rid}" task="a few cue words for that work, with commas between them">the rule | why: the '
        f"reason</nsit>. If the rule is meant for all of `{base}/`, say so in one line."
    )


def hits(prompt):
    """True when the prompt may hold a correction or a lasting preference."""
    return bool(prompt) and bool(_WORDS.search(prompt))


def forbids(prompt):
    """True when the prompt's own words forbid changing files or running a command."""
    return bool(prompt) and bool(_FORBIDS.search(prompt))


# How to end a kept rule when the person says it no longer applies. Rule ids are hidden when the rule files load,
# so this says where to read one. Only when a rule has been kept, so a fresh project's
# reminder stays as it was.
END_ASK = (
    "If instead it says a rule kept earlier no longer applies, read that rule's id from the <!-- nsit:rN --> line "
    'under it in .claude/rules/nsit/ or .claude/never-say-it-twice/tasks.md, and end your reply with <nsit end="rN">'
    "</nsit> in place of an add tag."
)


def reminder(prompt, has_rules=False):
    """The reminder for this prompt: with the guard ask only when its words forbid something, the ask for `until`
    and `anchor` only when they say how long something holds, and the end ask only when a rule has been kept."""
    text = REMINDER + " " + GUARD_ASK if forbids(prompt) else REMINDER
    text = text + " " + LASTS_ASK if lasts(prompt) else text
    return text + " " + END_ASK if has_rules else text


# The Stop hook's asks for a tag it couldn't read or keep; the reminder is unchanged.
RETRY = "If you still mean it, end this reply with it again, fixed; if not, say so in one line."
# Without this ask, a tag written before the turn's tool calls was never read, and nothing said so.
MISPLACED_ASK = (
    "never-say-it-twice: your reply kept no rule: a tag of yours was not at the end of the reply, and only the tags "
    f"that close your last message, after your last tool call, are read. {RETRY}"
)


def unpaired_ask(pairs, from_last=()):
    """The Stop hook's one ask when, in a turn that tried no tag, a command failed and a different one worked after
    it (the person, 9 Dec: "yes ask after unpaired failure"). `pairs` is [(failed, worked)], commands only, as the
    plugin read them: no output is ever shown. A failure in `from_last` was in the last turn, which kept no tag."""
    if any(failed in from_last for failed, _ in pairs):
        seen = "; ".join(
            f"`{failed}` failed in your last turn, then `{worked}` worked in this one"
            if failed in from_last
            else f"in this turn `{failed}` failed, then `{worked}` worked"
            for failed, worked in pairs
        )
    else:
        seen = "in this turn " + "; ".join(f"`{failed}` failed, then `{worked}` worked" for failed, worked in pairs)
    failed, worked = pairs[0]
    return (
        f"never-say-it-twice: {seen}, and your reply kept no lesson. If `{worked}` does the job "
        f'`{failed}` was meant to do in this project, end this reply with <nsit add scope="*">Use `{worked}` to …, '
        f"not `{failed}` | why: what makes `{failed}` fail here</nsit> (one per pair), so the next session doesn't run "
        "it again. If they do different jobs, or it failed for a reason that won't come back (a typo, code you then "
        "fixed), say so in one line."
    )


def no_tag_ask(with_guard, refused=None):
    """The Stop backstop's ask when a nominated turn ended with no tag kept: the reminder again, with the
    guard ask when the turn's words forbid something, and the refused tag's reason when there was one."""
    why = f"Your tag was refused ({refused}). " if refused else ""
    guard = " " + GUARD_ASK if with_guard else ""
    return (
        f"never-say-it-twice: this turn's message may hold a correction, and your reply kept no rule. {why}If it "
        f"corrects how work is done in this project or states a lasting preference, end your reply with {_TAG_FORM} "
        f"{_LEAN}{guard} If there is nothing to keep, just say so in one line."
    )


def _trim(text):
    if len(text) <= EXCERPT_MAX:
        return text
    cut = text[: EXCERPT_MAX - 1]
    if " " in cut:
        cut = cut[: cut.rindex(" ")]
    return cut.rstrip(" ,;:") + "…"


# The plugin's one command, which only the person types: the hook gets the line as typed, by either name (the bare
# one runs the skill when no other command has it). It reads none of the words after it.
_RULES_VIEW = re.compile(r"/(?:never-say-it-twice:)?nsit-rules(?=[ \t\r\n]|$)")


def typed_rules(prompt):
    """True when the prompt is the `/nsit-rules` command, typed at its very start."""
    return isinstance(prompt, str) and _RULES_VIEW.match(prompt) is not None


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
