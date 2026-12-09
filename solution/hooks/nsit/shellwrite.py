"""Whether a Bash command plainly writes into the files a path guard covers, read before the call.

The person's bar (8 Dec): a plain write that names the guarded folder is refused before the call, and a read is never
refused. What this can't read goes through, and the check after the call (shellwatch) still tells Claude what changed.

The command is split as the shell splits it (ownfiles' scanner, read leniently: here-documents, line breaks and `$…`
are followed; a `$…` or backtick expansion is unknown text). A part writes into the guard when:
- a redirect (`>`, `>>`, `>|`, `&>`, `<>`, `>&file`) writes to a path the guard covers;
- it is a command that changes the files it is given (`rm`, `mv`, `mkdir`, `touch`, `tee`, `chmod` and the like,
  `sed -i`, `perl -i`, `git rm`, `mv`, `checkout`, `restore`, `clean`, but not a dry run or the index alone:
  `git clean -n`, `git rm --cached`, `git restore --staged`), and one of its words is such a path (not an option's
  value, as `touch -r`'s reference, `checkout -b`'s branch or `clean -e`'s pattern; `checkout` without `--` takes
  its first plain word as a path only when it is on disk or holds a glob, since it may be a branch);
- it copies or links (`cp`, `install`, `rsync`, `scp`, `ln`) to such a path: the last path, or `-t`'s for `cp`,
  `install` and `ln` (also in a cluster, `-rt`);
- it is `dd of=` such a path, a `find` over such a path that deletes (`-delete`, or `-exec` of one of the commands
  above), or a `find` that prints into one (`-fprint`);
- it is `xargs` running one of the commands above, after an earlier part of its pipeline named such a path, with the
  paths it reads going at the end or, with `-I`, where the replace string stands alone.
Wrappers (`sudo`, `env`, `nice`, `if`, `while`, `until`, …) and their options' values are dropped first, though not
after `xargs` (`xargs sudo rm` goes through: a known limit in DECISIONS).
Everything else is a read and goes through: a path named only as a source (`cp <guarded> /tmp/`), in a commit
message or a here-document's text, or by a command not listed (`npx prisma migrate dev`).

A path is read from the call's folder (the input's `cwd`) and matched against the guard's glob as the file tools'
paths are; a glob in a word is matched as its text (`prisma/migrations/*` is inside `prisma/migrations/**`). After a
`cd`, `pushd` or `popd`, only absolute paths are read. A word that starts with unknown text (`$DIR/x`) names nothing.
"""

import os
import posixpath
import re

from . import guards, ownfiles

# commands that change every file they are given
_CHANGERS = {
    "rm",
    "rmdir",
    "unlink",
    "shred",
    "mv",
    "mkdir",
    "touch",
    "tee",
    "truncate",
    "chmod",
    "chown",
    "chgrp",
}
# commands that change the files they are given only with -i (in place)
_IN_PLACE = {"sed", "perl"}
# commands that write to their last path, or to -t's folder
_COPIERS = {"cp", "install", "rsync", "scp", "ln"}
_GIT_CHANGERS = {"rm", "mv", "checkout", "restore", "clean"}
# words that run the command after them, with their options whose value is the next word (`sudo -u <user>`)
_WRAPPERS = {
    "sudo": {"-u", "-g", "-p", "-C", "-D", "-h", "-r", "-t", "-U"},
    "env": {"-u", "-C", "-S"},
    "nice": {"-n"},
}
for _word in ("command", "builtin", "nohup", "time", "exec", "{", "!", "if", "elif", "then", "else", "while", "until"):
    _WRAPPERS[_word] = frozenset()
_WRAPPERS["do"] = frozenset()
_CD = {"cd", "pushd", "popd"}
_FIND_PRINTS = {"-fprint", "-fprint0", "-fprintf", "-fls"}
_FIND_RUNS = {"-exec", "-execdir", "-ok", "-okdir"}


def _command(words):
    """The words from the command's name on: `NAME=value` words and wrappers (`sudo`, `env`, …) with their options
    dropped."""
    k = 0
    while k < len(words):
        w = words[k]
        if "=" in w and not w.startswith(("-", "=")) and w.split("=", 1)[0].replace("_", "a").isalnum():
            k += 1
        elif w in _WRAPPERS:
            valued = _WRAPPERS[w]
            k += 1
            while k < len(words) and words[k].startswith("-"):
                k += 2 if words[k] in valued else 1
        else:
            break
    return words[k:]


# options whose value is the next word, which isn't a file the command changes (`touch -r <reference>`)
_VALUED = {"touch": {"-r", "-d", "-t"}}
# a short-option cluster that edits in place: the switches before `i` take no value (`sed -Ei`, `perl -pi`, not
# `perl -Mwarnings`)
_IN_PLACE_FLAG = {"sed": re.compile(r"-[nrEsuz]*i"), "perl": re.compile(r"-[acfhlnpsStTuUwWX0-9]*i")}


def _args(words, valued=()):
    """The words that aren't options: all of them after `--`. The value of an option in `valued` is skipped."""
    out, ended, skip = [], False, False
    for w in words:
        if skip:
            skip = False
        elif ended or not w.startswith("-") or w == "-":
            out.append(w)
        elif w == "--":
            ended = True
        elif w in valued:
            skip = True
    return out


def _in_place(name, words):
    """`sed -i`, `sed -Ei`, `sed --in-place`, `perl -pi -e`: an option word that writes the files it is given."""
    flag = _IN_PLACE_FLAG.get(name)
    return flag is not None and any(w.startswith("--in-place") or flag.match(w) for w in words)


def _short(words, letter, long):
    """Whether an option is given, as `long` or as `letter` in a short-option cluster (`-nd`)."""
    return any(w == long or (w.startswith("-") and not w.startswith("--") and letter in w) for w in words)


def _git_changes(sub, words):
    """Whether a git subcommand that may change files does, by its options: a dry run (`clean -n`), or only the
    index (`rm --cached`, `restore --staged` without `--worktree`) changes none."""
    if sub == "clean":
        return not _short(words, "n", "--dry-run")
    if sub == "rm":
        return "--cached" not in words
    if sub == "restore":
        return not _short(words, "S", "--staged") or _short(words, "W", "--worktree")
    return True


# a git subcommand's options whose value is the next word: a branch, a commit or a pattern to keep, never a file it
# changes
_GIT_VALUED = {
    "checkout": {"-b", "-B", "--orphan"},
    "restore": {"-s", "--source"},
    "clean": {"-e", "--exclude"},
}


def _git_paths(guard, sub, words):
    """The words a git subcommand that may change files takes as paths. `checkout` without `--` takes a branch or
    commit first, then paths: every word after the first plain one is a path, and the first is one only when it is
    on disk or holds a glob, which a branch name can't (`git checkout docs/fix-typo` is a branch; `git checkout main`
    from inside the folder is one too)."""
    if sub != "checkout":
        return _args(words, _GIT_VALUED.get(sub, ()))
    if "--" in words:
        return words[words.index("--") + 1 :]
    plain = _args(words, _GIT_VALUED["checkout"])
    if plain and not (guard.on_disk(plain[0]) or _globbed(plain[0])):
        plain = plain[1:]
    return plain


def _globbed(word):
    """Whether a word holds a glob or brace character, quoted or not: git reads a pathspec's glob itself."""
    return any(c in word.translate(ownfiles._UNMARK) for c in "*?[{")


class _Guard:
    def __init__(self, glob, root, cwd):
        self.glob = glob
        self.roots = {os.path.normpath(root), os.path.realpath(root)}
        self.cwd = cwd

    def covers(self, word):
        """Whether one word, as a path, names a file or folder the guard covers."""
        texts = ownfiles._expand(word)
        for text in texts or ():  # too many expansions: not read
            text = text.translate(ownfiles._UNMARK)
            if not text or text.startswith(ownfiles.UNKNOWN):
                continue
            if text.startswith("~"):
                text = os.path.expanduser(text)
                if text.startswith("~"):
                    continue
            if not text.startswith("/"):
                if self.cwd is None:
                    continue
                text = posixpath.join(self.cwd, text)
            path = posixpath.normpath(text)
            for r in self.roots:
                rel = posixpath.relpath(path, r)
                if rel != "." and not rel.startswith("../") and rel != ".." and guards.glob_match(self.glob, rel):
                    return True
        return False

    def on_disk(self, word):
        """Whether one word, as a path read from the call's folder, is a file or folder there now."""
        text = word.translate(ownfiles._UNMARK)
        if not text or ownfiles.UNKNOWN in text or any(c in text for c in "*?[{"):
            return False
        text = os.path.expanduser(text)
        if not text.startswith("/"):
            if self.cwd is None:
                return False
            text = os.path.join(self.cwd, text)
        return os.path.lexists(text)


def _xargs(rest):
    """`xargs`' own options read: (the command it runs, as words; its replace string, None without -I)."""
    k, replace = 0, None
    while k < len(rest) and rest[k].startswith("-"):
        w = rest[k]
        if w == "-I" or w in _XARGS_VALUED:
            if w == "-I" and k + 1 < len(rest):
                replace = rest[k + 1]
            k += 2
            continue
        if w.startswith("-I"):
            replace = w[2:]
        elif w == "-i" or w.startswith("--replace"):
            replace = w.split("=", 1)[1] if "=" in w else "{}"
        k += 1
    return rest[k:], replace


_XARGS_VALUED = {"-n", "-L", "-P", "-s", "-d", "-E", "-a", "--max-args", "--max-procs", "--delimiter", "--arg-file"}


# copiers whose -t names the target folder (GNU); rsync's -t keeps times, and scp's is a remote-side flag
_TARGET_DIR = {"cp", "install", "ln"}
# cp's and install's short options that take a value, so a `t` after them is part of the value
_SHORT_VALUED = set("SgmoZ")


def _target_dir(name, rest):
    """The folder `-t` names for a copier that has it: `-t dir`, `-tdir`, `-rt dir`, `--target-directory[=]dir`;
    "" when it is given with no value; None when there is none."""
    if name not in _TARGET_DIR:
        return None
    for k, w in enumerate(rest):
        if w == "--":
            break
        nxt = rest[k + 1] if k + 1 < len(rest) else ""
        if w == "--target-directory":
            return nxt
        if w.startswith("--target-directory="):
            return w.split("=", 1)[1]
        if w.startswith("-") and not w.startswith("--"):
            for j, c in enumerate(w[1:], 1):
                if c in _SHORT_VALUED:
                    break
                if c == "t":
                    return w[j + 1 :] or nxt
    return None


def _changes(guard, words, named_before):
    """Whether one part (its words, redirects apart) writes into the guard. `named_before`: an earlier stage of its
    pipeline named a covered path, so `xargs` may hand it on."""
    cmd = _command(words)
    while cmd and cmd[0] == "xargs":  # a loop, not a call per xargs: no depth to run out of
        inner, replace = _xargs(cmd[1:])
        changer = inner and inner[0] != "xargs" and (inner[0] in _CHANGERS or _in_place(inner[0], inner[1:]))
        # the paths read from the earlier stage go at the end, or where the replace string stands alone
        if changer and named_before and (replace is None or replace in inner[1:]):
            return True
        cmd = _command(inner)
    if not cmd:
        return False
    name, rest = cmd[0], cmd[1:]
    if name in _CHANGERS or _in_place(name, rest):
        return any(guard.covers(w) for w in _args(rest, _VALUED.get(name, ())))
    if name in _COPIERS:
        target = _target_dir(name, rest)
        if target is not None:  # with -t the folder given is the target, and every path a source
            return guard.covers(target)
        paths = _args(rest)
        return len(paths) >= 2 and guard.covers(paths[-1])
    if name == "dd":
        return any(w.startswith("of=") and guard.covers(w[3:]) for w in rest)
    if name == "git":
        k = 0
        while k < len(rest) and rest[k].startswith("-"):
            k += 2 if rest[k] in ("-C", "-c") else 1
        if k < len(rest) and rest[k] in _GIT_CHANGERS:
            if any(w == "-C" for w in rest[:k]) or not _git_changes(rest[k], rest[k + 1 :]):
                return False  # its paths are read from another folder, or it changes no file
            return any(guard.covers(w) for w in _git_paths(guard, rest[k], rest[k + 1 :]))
        return False
    if name == "find":
        return _find_changes(guard, rest)
    return False


def _find_changes(guard, rest):
    paths = []
    for w in rest:
        if w.startswith(("-", "(", "!")):
            break
        paths.append(w)
    deletes = "-delete" in rest
    for k, w in enumerate(rest):
        if w in _FIND_PRINTS and k + 1 < len(rest) and guard.covers(rest[k + 1]):
            return True
        if w in _FIND_RUNS and k + 1 < len(rest):
            run = rest[k + 1 :]
            end = next((j for j, x in enumerate(run) if x in (";", "+")), len(run))
            run = run[:end]
            if run and (run[0] in _CHANGERS or _in_place(run[0], run[1:])):
                deletes = True
    return deletes and any(guard.covers(p) for p in paths)


def writes_into(command, glob, root, cwd):
    """True when the Bash `command` plainly writes into the files `glob` (a path guard's, project-relative) covers.
    `root` is the project folder and `cwd` the folder the call runs in (None: the project folder)."""
    pipelines = ownfiles._split(command, lenient=True)
    if pipelines is None:
        return False
    guard = _Guard(glob, root, cwd if isinstance(cwd, str) and os.path.isabs(cwd) else root)
    for stages in pipelines:
        named = False
        for words, targets in stages:
            if any(guard.covers(t) for t in targets) or _changes(guard, words, named):
                return True
            cmd = _command(words)
            if cmd and cmd[0] in _CD:
                guard.cwd = None
            named = named or any(guard.covers(w) for w in words)
    return False
