"""Whether a Bash command may touch the plugin's own folders (.claude/rules/nsit/, .claude/never-say-it-twice/).

The command is split at `&&`, `||`, `;` and `|` outside quotes, and each part is judged by itself. A part that names
one of the folders, a file in one, or a folder holding one (`.claude`, `.claude/rules`) must be a look: a command
that reads (`cat`, `head`, `tail`, `ls`, `grep`, `wc`, `du`, `stat`, `test`, `[`), `mkdir`, `find`
with no action that changes or runs anything, or a git command that leaves the working files alone (`git add`,
`commit`, `diff`, `status`, `log`, `show`, `ls-files`, `blame`, `grep`) with no `--output` file and no `git grep -O`.
Its only redirects may go to /dev/null or another stream (`2>&1`). In a pipeline that names one, every stage must be
a look, since a later stage gets the files' names or text (`| xargs rm`, `| sh`). A part that names none is not
judged. A command the splitter can't follow (`$`, a backtick, a line break, parentheses, `&` alone, `|&`, `;;`, a
comment or an unclosed quote) is refused whole when any word in it names one of them.

A word names a folder wherever `.claude` appears in it as a path part, so `../.claude`, `~/x/.claude` and another
project's `.claude/rules` count too; brace lists and character ranges are expanded and globs matched as the shell
would (a quoted or escaped brace or comma stays a plain character), and a word with more than _MAX_EXPANSIONS expansions counts as naming one. A redirect `>&word` is to another
stream only when the word is a stream number or `-`; any other word is a file (`>&1/x` writes 1/x). Best-effort: a
path in a variable or split by a substitution or `$'…'` quoting (`.cl$()aude`), or a glob that doesn't spell `.claude`, still gets past.
"""

import fnmatch
import posixpath
import re

from . import store

OWN = (store.RULES_DIR, store.STATE_DIR)
# folders that hold an own folder: removing or moving one takes the rules with it
HOLDERS = (".claude", ".claude/rules")
_LOOKS = {"cat", "head", "tail", "ls", "grep", "wc", "du", "stat", "test", "[", "mkdir"}
_GIT_LOOKS = {"add", "commit", "diff", "status", "log", "show", "ls-files", "blame", "grep"}
# find's actions that change or run something; any other find only lists
_FIND_ACTIONS = ("-delete", "-exec", "-execdir", "-ok", "-okdir", "-fprint", "-fls")
_REFUSED = ("$", "`", "\n", "\r")
_BRACES = re.compile(r"\{([^{}]*)\}")
# a range of single characters, as bash and zsh expand it: {a..e}, {-..0}, {a..z..2}
_CHAR_RANGE = re.compile(r"(.)\.\.(.)(\.\.-?\d+)?\Z", re.DOTALL)
# what may follow `>&` for a redirect to another stream: a stream number, `-`, or both, then the word ends
_STREAM = re.compile(r"(\d+-?|-)(?=[\s;&|<>()]|\Z)")
_MAX_EXPANSIONS = 64
# a brace or comma that was quoted or escaped is a plain character to the shell: the scanner keeps it as one of these,
# so brace expansion passes it by, and it is turned back after
_MARK = str.maketrans({"{": "", "}": "", ",": ""})
_UNMARK = str.maketrans({"": "{", "": "}", "": ","})


def _split(command):
    """[pipeline, …], each [stage, …], each (words, targets): the command as the shell splits it at `&&`,
    `||`, `;` and `|` outside quotes. `targets` are the files a stage's redirects write to, kept apart from its
    words (a redirect to /dev/null or to another stream isn't one; a redirect with no file after it is ""). None when
    it holds what this reader doesn't follow."""
    if any(c in command for c in _REFUSED):
        return None
    pipelines, stages, words, targets = [], [], [], []
    word, quoted, target = [], False, False
    quote, i, n = None, 0, len(command)

    def end_word():
        nonlocal word, quoted, target
        if word or quoted:
            text = "".join(word)
            if not target:
                words.append(text)
            elif text != "/dev/null":
                targets.append(text)
            target = False
        word, quoted = [], False

    def end_stage():
        nonlocal words, targets, target
        end_word()
        if target:  # a redirect with no file after it
            targets.append("")
        stages.append((words, targets))
        words, targets, target = [], [], False

    def end_pipeline():
        nonlocal stages
        end_stage()
        pipelines.append(stages)
        stages = []

    while i < n:
        c = command[i]
        if quote:
            if c == quote:
                quote = None
            elif c == "\\" and quote == '"' and i + 1 < n:
                i += 1
                word.append(command[i].translate(_MARK))
            else:
                word.append(c.translate(_MARK))
        elif c in "'\"":
            quote, quoted = c, True
        elif c == "\\":
            if i + 1 >= n:
                return None
            i += 1
            word.append(command[i].translate(_MARK))
        elif c in " \t":
            end_word()
        elif c == "#" and not word and not quoted:
            return None  # a comment: the shell drops the rest, this reader wouldn't
        elif c in "()":
            return None
        elif c == "<":
            if command[i + 1 : i + 2] in ("<", ">"):
                return None  # a here-document, or a file opened to read and write
            end_word()  # what follows is read from, which changes nothing
        elif c == ">":
            if word and "".join(word).isdigit() and not quoted:
                word = []  # a stream number such as the 2 in 2>, not a word
            else:
                end_word()
            j = i + 1
            if command[j : j + 1] in (">", "|"):
                j += 1
            if command[j : j + 1] == "&":
                m = _STREAM.match(command, j + 1)
                if m:  # >&2, >&- or >&2-: to another stream, no file
                    i = m.end()
                    continue
                j += 1  # >&file, also >&1/x: a word that isn't only a stream number is a file
            target = True
            i = j
            continue
        elif c == "&":
            if command[i + 1 : i + 2] != "&":
                return None
            i += 1
            end_pipeline()
        elif c == "|":
            if command[i + 1 : i + 2] == "&":
                return None
            if command[i + 1 : i + 2] == "|":
                i += 1
                end_pipeline()
            else:
                end_stage()
        elif c == ";":
            if command[i + 1 : i + 2] == ";":
                return None
            end_pipeline()
        else:
            word.append(c)
        i += 1
    if quote:
        return None
    end_pipeline()
    return pipelines


def _expand(word):
    """The word with its braces expanded, as bash and zsh would: a list (`a{b,c}` gives ab and ac) and a range of
    single characters (`{-..0}` gives `-`, `.`, `/` and `0`; any step is ignored, which only adds words). Another
    brace, such as a `{1..10}` range of numbers, which gives no dot or slash, stands for anything (`*`). None when
    there would be more than _MAX_EXPANSIONS words, so the caller can refuse rather than guess."""
    out, todo = [], [word]
    while todo:
        w = todo.pop()
        m = _BRACES.search(w)
        if not m:
            out.append(w)
            continue
        inner, r = m.group(1), _CHAR_RANGE.match(m.group(1))
        if "," in inner:
            parts = inner.split(",")
        elif r:
            # zsh takes a quoted end too: {...\{} runs from `.` to `{`
            lo, hi = sorted(ord(r.group(g).translate(_UNMARK)) for g in (1, 2))
            parts = [chr(c) for c in range(lo, hi + 1)]
        else:
            parts = ["*"]
        if len(out) + len(todo) + len(parts) > _MAX_EXPANSIONS:
            return None
        todo += [w[: m.start()] + part + w[m.end() :] for part in parts]
    return out


def _component(pattern, name):
    """One path component against a word's, the shell's way: a leading dot is matched only by a literal one. A
    pattern Python can't compile (before 3.9, fnmatch passes `[z-a]` to `re` as it is) counts as a match."""
    if name.startswith(".") and not pattern.startswith("."):
        return False
    try:
        return fnmatch.fnmatchcase(name, pattern)
    except re.error:
        return True


def _names(word):
    """Whether one word names an own folder, a file in one, or a folder holding one, wherever `.claude` sits in it.
    Case is ignored, since the project may be on a disk that ignores it. A word with too many expansions counts."""
    for part in (word, word.split("=", 1)[-1]):
        texts = _expand(part)
        if texts is None:
            return True
        for text in (t.translate(_UNMARK).lower() for t in texts):
            if any(d in text for d in OWN):
                return True
            parts = [p for p in posixpath.normpath(text).split("/") if p not in ("", ".")]
            for k in range(len(parts)):
                tail = parts[k:]
                for target in OWN + HOLDERS:
                    names = target.split("/")
                    # a holder only as itself; an own folder as itself or anything inside it
                    if len(tail) < len(names) or (target in HOLDERS and len(tail) > len(names)):
                        continue
                    if all(_component(p, t) for p, t in zip(tail, names)):
                        return True
    return False


def _look(words, redirected):
    if redirected or not words:
        return False
    if words[0] == "find":
        return not any(w.startswith(_FIND_ACTIONS) for w in words[1:])
    if words[0] in _LOOKS:
        return True
    if words[0] != "git" or len(words) < 2 or words[1] not in _GIT_LOOKS:
        return False
    for w in words[2:]:
        name = w.split("=", 1)[0]
        # git may take a long option by a unique prefix: `--outp` for --output, `--op` for --open-files-in-pager
        if name.startswith("--output") or (len(name) > 3 and "--output".startswith(name)):
            return False
        if words[1] == "grep" and len(name) > 3 and "--open-files-in-pager".startswith(name):
            return False
        if words[1] == "grep" and w.startswith("-") and not w.startswith("--") and "O" in w:
            return False  # `git grep -O` runs a program on the files
    return True


def _crude(command):
    """For a command the splitter can't follow: whether any word, with quotes dropped, names an own folder. A brace
    or comma that was quoted or escaped is kept as a plain character, as in _split."""
    folded, quote, i = [], None, 0
    while i < len(command):
        c = command[i]
        if quote:
            if c == quote:
                quote = None
            elif c != "\\":
                folded.append(c.translate(_MARK))
        elif c in "'\"":
            quote = c
        elif c == "\\":
            if i + 1 < len(command):
                i += 1
                folded.append(command[i].translate(_MARK))
        else:
            folded.append(c)
        i += 1
    return any(_names(w) for w in re.split(r"[\s;&|()<>`$]+", "".join(folded)) if w)


def denies(command, root):
    """True when the Bash `command` may change the plugin's own files, by the rules above. `root` is the project
    folder; a word names a folder wherever `.claude` sits in it, so it isn't needed to tell."""
    folded = command.lower().replace("'", "").replace('"', "").replace("\\", "")
    if ".claude" not in folded and not any(c in command for c in "*?[{"):
        return False
    pipelines = _split(command)
    if pipelines is None:
        return _crude(command)
    return any(
        any(any(_names(w) for w in words + targets) for words, targets in stages)
        and not all(_look(words, bool(targets)) for words, targets in stages)
        for stages in pipelines
    )
