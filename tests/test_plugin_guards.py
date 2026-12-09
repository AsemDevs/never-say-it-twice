"""Guards (DECISIONS.md, failures, lessons and blocks; override): the guard's shape and matching, the store's guards
and grants, and the hooks end to end: the PreToolUse deny, `nsit allow`, the plugin's own files, and the Stop
backstop for a missing guard. Nothing here depends on the PATH of whoever runs the tests: "is it a program" is
asked of a folder the test makes."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import unittest
import uuid
from typing import Any
from unittest import mock

import plugin_support as ps
from nsit import guards, ownfiles, store
from nsit import main as hook_main
from test_plugin_hooks import SH, Base

_loader = importlib.machinery.SourceFileLoader("evals_grade", os.path.join(ps.REPO, "evals", "grade.py"))
_spec = importlib.util.spec_from_loader(_loader.name, _loader)
assert _spec is not None
grade: Any = importlib.util.module_from_spec(_spec)
_loader.exec_module(grade)

RULE = "Leave shop/platform/ alone: change nothing in it"
WHY = "another team overwrites it from their repo every night"
FOLDER_TAG = f'<nsit add scope="shop/platform/**" guard="Edit(shop/platform/**)">{RULE} | why: {WHY}</nsit>'
UNGUARDED_TAG = f'<nsit add scope="shop/platform/**">{RULE} | why: {WHY}</nsit>'
CORRECTION = "No, don't change anything in shop/platform/. Another team overwrites it from their repo every night."


class Project(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-guards-")
        self.addCleanup(shutil.rmtree, self.root)

    def path(self, rel):
        return os.path.join(self.root, rel)

    def touch(self, rel):
        os.makedirs(os.path.dirname(self.path(rel)) or self.root, exist_ok=True)
        with open(self.path(rel), "w", encoding="utf-8") as f:
            f.write("x\n")


class Parse(unittest.TestCase):
    def test_usable_guards(self):
        cases = {
            "Edit(shop/platform/**)": ("file", "shop/platform/**"),
            "Write(shop/platform/**)": ("file", "shop/platform/**"),
            "MultiEdit(src/*.py)": ("file", "src/*.py"),
            "NotebookEdit(nb/**)": ("file", "nb/**"),
            " Edit( src/legacy/** ) ": ("file", "src/legacy/**"),
            "Bash(npm test *)": ("bash", "npm test *"),
            "Bash(npm  test*)": ("bash", "npm test*"),
            "Bash(npm test:*)": ("bash", "npm test *"),
            # a folder or a plain path, as a permission rule may name it, means it and everything under it
            "Edit(shop/platform)": ("file", "shop/platform/**"),
            "Edit(shop/platform/)": ("file", "shop/platform/**"),
            "Edit(./shop/platform/**)": ("file", "shop/platform/**"),
            "Edit(./shop/platform/)": ("file", "shop/platform/**"),
            "Edit(README.md)": ("file", "README.md/**"),
            "Edit(src/*/)": ("file", "src/*/**"),
            # folder names with spaces are normal in some projects
            "Edit(Assets/My Scripts/**)": ("file", "Assets/My Scripts/**"),
            "Edit(src/my api)": ("file", "src/my api/**"),
            # each way of writing "no edits in vendor/" is kept, never dropped
            "edit(vendor/**)": ("file", "vendor/**"),
            "WRITE(vendor/)": ("file", "vendor/**"),
            "bash(npm test *)": ("bash", "npm test *"),
            # a single leading `/` is the project root in a project's permission rule (permissions doc); `//` is
            # the filesystem root and stays refused
            "Edit(/vendor/**)": ("file", "vendor/**"),
            "Write(/vendor)": ("file", "vendor/**"),
            # file tools listed on one glob are one guard: Edit already means every file tool
            "Edit(vendor/**), Write(vendor/**)": ("file", "vendor/**"),
            "Edit(vendor/**),Write(vendor/**)": ("file", "vendor/**"),
            "Edit(vendor/**) Write(/vendor/**)": ("file", "vendor/**"),
            "edit(vendor/**), Write(vendor), MultiEdit(./vendor/)": ("file", "vendor/**"),
            # a parenthesis in a folder name (a Next.js route group) is no list
            "Edit(app/(shop)/**)": ("file", "app/(shop)/**"),
        }
        for guard, expected in cases.items():
            with self.subTest(guard=guard):
                self.assertEqual(guards.parse(guard), expected)

    def test_refused_guards(self):
        for guard in (
            None,
            3,
            "",
            "Edit",
            "Read(src/**)",
            "Edit()",
            "Edit(*)",
            "Edit(**)",
            "Edit(**/*)",
            "Bash()",
            "Bash(*)",
            "Bash( * )",
            "Edit(//etc/**)",
            "Edit(/etc/**)",  # /etc is there at the filesystem root: a path from it, told back
            "Edit(/)",
            "Edit(/**)",
            "Edit(//)",
            "Edit(vendor/**), Write(lib/**)",
            "Edit(vendor/**), Bash(rm *)",
            "Edit(vendor/**), Read(vendor/**)",
            "Edit(vendor/**), Write(vendor/**) and more",
            # a list starting with Bash, kept as one command pattern, would match nothing
            "Bash(npm publish *), Bash(yarn publish *)",
            "Bash(rm *), Edit(vendor/**)",
            "bash(rm *), edit(vendor/**)",
            # the whole project, which as `./**` matched no file
            "Edit(.)",
            "Edit(/.)",
            "Edit(./.)",
            # a list with any other joiner, or naming another tool, kept as one glob or command, would match
            # nothing
            "Edit(vendor/**); Write(vendor/**)",
            "Edit(vendor/**) and Write(vendor/**)",
            "Edit(vendor/**) or Write(vendor/**)",
            "Edit(vendor/**) | Write(vendor/**)",
            "Edit(vendor/**),Glob(vendor/**)",
            "Edit(vendor/**) Grep(vendor/**)",
            "Edit(vendor/**), WebFetch(domain:x.com)",
            "Bash(npm publish *); Bash(yarn publish *)",
            "Bash(npm publish *) | Bash(yarn publish *)",
            "Bash(npm publish *) or Bash(yarn publish *)",
            "Bash(npm publish *) and Glob(*)",
            "Edit(../x/**)",
            "Edit(~/x)",
            "Edit(a\tb/**)",
            "Edit(a\nb/**)",
            "Edit(a /**)",
            "Edit(a/ b/**)",
            "Edit(src/**) and more",
            "Edit({a,/etc}/**)",
            "Edit(./)",
            "Edit(*/)",
            "Edit(./**)",
        ):
            with self.subTest(guard=guard):
                self.assertIsNone(guards.parse(guard))

    def test_clean_writes_one_form_and_scrubs(self):
        self.assertEqual(guards.clean("Write(shop/platform/**)"), "Edit(shop/platform/**)")
        self.assertEqual(guards.clean("Bash(npm test:*)"), "Bash(npm test *)")
        self.assertIsNone(guards.clean("Edit(**)"))
        # a guard holding a secret is refused, never kept: `… Bearer [redacted] …` would match no real command
        token = ps.fake_secrets()["github"]
        self.assertIsNone(guards.clean(f"Bash(curl -H 'Authorization: Bearer {token}' *)"))

    def test_why_not_says_why_in_a_few_words(self):
        self.assertIsNone(guards.why_not("edit(/vendor/**)"))
        cases = {
            "Read(vendor/**)": "Edit(glob of the files) or Bash(the command *)",
            "vendor/**": "Edit(glob of the files) or Bash(the command *)",
            None: "Edit(glob of the files) or Bash(the command *)",
            "Edit(vendor/**), Write(lib/**)": "one guard per rule",
            "Edit(vendor/**), Bash(rm *)": "one guard per rule",
            "Bash(npm publish *), Bash(yarn publish *)": "one guard per rule",
            "Edit(/.)": "not every file",
            "Edit(//vendor/**)": "relative to the project",
            "Edit(../vendor/**)": "relative to the project",
            "Edit(**)": "relative to the project",
            "Bash(*)": "every command",
        }
        for guard, words in cases.items():
            with self.subTest(guard=guard):
                self.assertIn(words, guards.why_not(guard) or "")
        token = ps.fake_secrets()["github"]
        why = guards.why_not(f"Bash(curl -H 'Authorization: Bearer {token}' *)")
        self.assertIn("scrubber", why or "")
        self.assertNotIn(token, why or "")

    def test_square_brackets_in_a_path_guard_are_refused_with_a_reason(self):
        # `[id]` is a character class to some tools and a folder name to others (Next.js `app/[id]/`): kept, the
        # guard could block a different set of files than the person meant
        for guard in ("Edit(app/[id]/**)", "Write(src/[a-z]*.py)", "Edit(app/]x/**)"):
            with self.subTest(guard=guard):
                self.assertIsNone(guards.clean(guard))
                why = guards.why_not(guard) or ""
                self.assertIn("[ and ]", why)
                self.assertNotIn("app/", why)  # never the guard's own text
        # a stored one, kept before, still blocks what it matched; a command guard may hold brackets
        self.assertEqual(guards.parse("Edit(app/[id]/**)"), ("file", "app/[id]/**"))
        self.assertEqual(guards.clean("Bash(rm -f [ab]*)"), "Bash(rm -f [ab]*)")
        self.assertTrue(self.check_bash("Bash(rm -f [ab]*)", "rm -f [ab].log"))

    def check_bash(self, guard, command):
        return guards.matches(guards.parse(guard), "Bash", {"command": command}, tempfile.gettempdir())

    def test_an_absolute_path_is_told_back_never_kept_as_a_glob_that_matches_nothing(self):
        # `/home/u/proj/vendor/**` must not lose its `/` and be kept as `home/u/proj/vendor/**`
        absolute = os.path.realpath(tempfile.gettempdir())  # a folder that exists from the filesystem root
        for guard in (f"Edit({absolute}/proj/vendor/**)", f"Write({absolute})", f"edit({absolute}/x/)"):
            with self.subTest(guard=guard):
                self.assertIsNone(guards.parse(guard))
                self.assertIn("absolute path", guards.why_not(guard) or "")
        self.assertEqual(guards.parse("Edit(/vendor/**)"), ("file", "vendor/**"))

    def test_a_moment_keeps_its_one_exact_form(self):
        from nsit import tags

        self.assertEqual(tags.moment("Bash(git commit*)"), "Bash(git commit*)")
        self.assertIsNone(tags.moment("bash(git commit*)"))

    def test_a_path_guard_keeps_a_bare_looking_folder_name(self):
        folder = str(uuid.uuid4())  # the bare pass would drop a UUID in prose; a glob is a path (DECISIONS.md, Secrets)
        self.assertEqual(guards.clean(f"Edit(data/{folder}/**)"), f"Edit(data/{folder}/**)")


def _disk_ignores_case():
    with tempfile.TemporaryDirectory(prefix="nsit-case-") as d:
        open(os.path.join(d, "a"), "w").close()
        return os.path.exists(os.path.join(d, "A"))


DISK_IGNORES_CASE = _disk_ignores_case()


class LetterCase(Project):
    """On a disk that ignores letter case (a Mac's, as a rule), `Shop/Platform/x.py` is the file `shop/platform/x.py`:
    a path guard, the plugin's own files and a pending CLAUDE.md line are matched without case there (validator
    major 3, security review #7). On a disk that keeps case, they stay exact."""

    def disk(self, ignores):
        patcher = mock.patch.object(guards, "ignores_case", return_value=ignores)
        patcher.start()
        self.addCleanup(patcher.stop)

    def check(self, guard, rel):
        return guards.matches(guards.parse(guard), "Edit", {"file_path": self.path(rel)}, self.root)

    def test_a_path_guard_matches_other_capitals_where_the_disk_ignores_case(self):
        self.disk(True)
        for guard, rel in (
            ("Edit(shop/platform/**)", "Shop/Platform/http.py"),
            ("Edit(Shop/**)", "shop/x.py"),
            ("Edit(**/*.env)", "config/PROD.ENV"),
        ):
            with self.subTest(guard=guard, rel=rel):
                self.assertTrue(self.check(guard, rel))
        self.assertFalse(self.check("Edit(shop/platform/**)", "shop/orders.py"))

    def test_a_path_guard_keeps_case_where_the_disk_keeps_it(self):
        self.disk(False)
        self.assertFalse(self.check("Edit(shop/platform/**)", "Shop/Platform/http.py"))
        self.assertTrue(self.check("Edit(shop/platform/**)", "shop/platform/http.py"))

    def test_the_plugins_own_files_in_other_capitals_are_refused_where_the_disk_ignores_case(self):
        self.disk(True)
        for rel in (".Claude/rules/nsit/project.md", ".claude/Never-Say-It-Twice/state.json"):
            with self.subTest(rel=rel):
                self.assertEqual(
                    hook_main._own_files("Edit", {"file_path": self.path(rel)}, self.root), hook_main.OWN_REASON
                )

    def test_ignores_case_reads_the_disk(self):
        guards.ignores_case.cache_clear()
        self.assertEqual(guards.ignores_case(self.root), DISK_IGNORES_CASE)

    @unittest.skipUnless(DISK_IGNORES_CASE, "needs a disk that ignores letter case, as a Mac's does")
    def test_on_this_disk_an_edit_in_other_capitals_is_caught(self):
        self.touch("shop/platform/http.py")
        guards.ignores_case.cache_clear()
        self.assertTrue(self.check("Edit(shop/platform/**)", "SHOP/platform/http.py"))


class Match(Project):
    def check(self, guard, tool, tool_input):
        return guards.matches(guards.parse(guard), tool, tool_input, self.root)

    def test_every_file_tool_is_caught_by_an_edit_guard(self):
        target = self.path("shop/platform/http.py")
        for tool in guards.FILE_TOOLS:
            with self.subTest(tool=tool):
                self.assertTrue(self.check("Edit(shop/platform/**)", tool, {"file_path": target}))
        self.assertTrue(self.check("Write(shop/platform/**)", "Edit", {"file_path": target}))
        self.assertTrue(self.check("Edit(shop/platform/**)", "NotebookEdit", {"notebook_path": target}))

    def test_a_new_file_deep_in_the_folder_is_caught(self):
        self.assertTrue(self.check("Edit(shop/platform/**)", "Write", {"file_path": self.path("shop/platform/a/b.py")}))

    def test_other_files_tools_and_places_are_not(self):
        g = "Edit(shop/platform/**)"
        self.assertFalse(self.check(g, "Write", {"file_path": self.path("shop/orders.py")}))
        self.assertFalse(self.check(g, "Write", {"file_path": self.path("shop/platformer.py")}))
        self.assertFalse(self.check(g, "Read", {"file_path": self.path("shop/platform/http.py")}))
        self.assertFalse(self.check(g, "Bash", {"command": "cat shop/platform/http.py"}))
        self.assertFalse(self.check(g, "Write", {"file_path": "/elsewhere/shop/platform/http.py"}))
        self.assertFalse(self.check(g, "Write", {}))
        self.assertFalse(self.check(g, "Write", "not a dict"))

    def test_dots_links_and_relative_paths_resolve_to_the_project_path(self):
        g = "Edit(shop/platform/**)"
        self.assertTrue(self.check(g, "Write", {"file_path": self.path("shop/../shop/platform/x.py")}))
        self.assertTrue(self.check(g, "Write", {"file_path": "shop/platform/x.py"}))
        link = self.root + "-link"
        os.symlink(self.root, link)
        self.addCleanup(os.unlink, link)
        self.assertTrue(self.check(g, "Write", {"file_path": os.path.join(link, "shop/platform/x.py")}))

    def test_bash_guards_match_each_simple_command(self):
        g = "Bash(npm test *)"
        for command in ("npm test", "npm test --watch", "cd pkg && npm test", "CI=1 npm test", "ls | npm  test"):
            with self.subTest(command=command):
                self.assertTrue(self.check(g, "Bash", {"command": command}))
        for command in ("npm testing", "npm run build", "echo npm test", "npm"):
            with self.subTest(command=command):
                self.assertFalse(self.check(g, "Bash", {"command": command}))
        self.assertTrue(self.check("Bash(ls*)", "Bash", {"command": "lsof"}))  # as in permission rules
        self.assertFalse(self.check(g, "Edit", {"file_path": self.path("x"), "command": "npm test"}))

    def test_simple_commands(self):
        self.assertEqual(
            guards.simple_commands("A=1 B=2 make  x && y || z; w | v & u\nt"), ["make x", "y", "z", "w", "v", "u", "t"]
        )

    def test_env_and_a_stream_copy_dont_hide_a_command(self):
        # `env …` runs the command after it; `2>&1` copies one stream onto another and names no file, and its `&`
        # isn't a command break
        cases = {
            "Bash(npm test)": ("npm test 2>&1", "npm test >&2", "npm test 2>&1 | tail -30", "npm test 1>&2 2>&-"),
            "Bash(git push *)": (
                "env GIT_TRACE=1 git push origin",
                "env -i git push",
                "env -u FOO git push",
                "FOO=1 env BAR=2 git push",
                "env -- git push",
                "env --chdir=sub git push",
                "sleep 1 & git push",
            ),
            # a lesson's guard built from a failing command that carried one
            "Bash(make test 2>&1 *)": ("make test", "make test 2>&1 | tail"),
        }
        for g, commands in cases.items():
            for command in commands:
                with self.subTest(guard=g, command=command):
                    self.assertTrue(self.check(g, "Bash", {"command": command}))
        for command in ("env", "env FOO=1", "printenv npm test"):
            with self.subTest(command=command):
                self.assertFalse(self.check("Bash(npm test)", "Bash", {"command": command}))
        # `&>` sends both streams to a file: a redirect, read like `>`, not a break; the ` *` form covers it
        self.assertTrue(self.check("Bash(npm test *)", "Bash", {"command": "npm test &> log.txt"}))

    def test_a_guard_that_names_env_still_matches_it(self):
        # patch two's review, finding 1: commands lost their `env`, so a guard on env itself matched nothing
        for g, command in (
            ("Bash(env *)", "env"),
            ("Bash(env *)", "env | grep TOKEN"),
            ("Bash(env)", "env"),
            ("Bash(env FOO=1 make deploy)", "env FOO=1 make deploy"),
            ("Bash(env FOO=1 make deploy)", "CI=1 env FOO=1 make deploy 2>&1"),
        ):
            with self.subTest(guard=g, command=command):
                self.assertTrue(self.check(g, "Bash", {"command": command}))
        self.assertFalse(self.check("Bash(env *)", "Bash", {"command": "printenv"}))
        self.assertEqual(
            guards.simple_commands("env A=1 npm test 2>&1 |& tee x &>/dev/null"), ["npm test", "tee x &>/dev/null"]
        )

    def test_a_guard_written_as_a_folder_catches_its_files(self):
        target = {"file_path": self.path("shop/platform/http.py")}
        for g in ("Edit(shop/platform)", "Edit(shop/platform/)", "Edit(./shop/platform/**)"):
            with self.subTest(guard=g):
                self.assertTrue(self.check(g, "Edit", target))
                self.assertFalse(self.check(g, "Edit", {"file_path": self.path("shop/platformer.py")}))
        self.assertTrue(self.check("Edit(README.md)", "Edit", {"file_path": self.path("README.md")}))

    def test_a_path_guard_does_not_look_at_bash(self):
        # guards.matches reads no Bash for a path guard: a plain shell write that names the folder is refused by
        # shellwrite, and the rest is told after the call (test_plugin_shell_watch).
        g = "Edit(shop/platform/**)"
        for command in ("rm shop/platform/http.py", "echo x > shop/platform/x.py", "cat shop/platform/http.py"):
            with self.subTest(command=command):
                self.assertFalse(self.check(g, "Bash", {"command": command}))


class NamesCommandOrPath(Project):
    def setUp(self):
        super().setUp()
        self.bin = self.path("bin-for-test")
        os.mkdir(self.bin)
        prog = os.path.join(self.bin, "maketool")
        with open(prog, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\n")
        os.chmod(prog, 0o755)
        self.empty = tempfile.mkdtemp(prefix="nsit-empty-bin-")
        self.addCleanup(shutil.rmtree, self.empty)
        self.touch("README.md")
        self.touch("Makefile")
        self.touch("shop/platform/http.py")
        os.makedirs(self.path("tests"))

    def names(self, text, path=None):
        return guards.names_command_or_path(text, self.root, path=self.empty if path is None else path)

    def test_commands_and_paths(self):
        self.assertTrue(self.names("Run `maketool check`, not the root one", path=self.bin))
        self.assertTrue(self.names("Use `./scripts/check` before a commit"))
        self.assertTrue(self.names("Leave shop/platform/ alone"))
        self.assertTrue(self.names("New helpers go in shop/helpers.py"))  # a new file in a known folder
        self.assertTrue(self.names("Leave ./shop/platform alone"))
        self.assertTrue(self.names("Never edit README.md by hand"))
        self.assertTrue(self.names("Don't touch the `Makefile`"))

    def test_not_commands_or_paths(self):
        self.assertFalse(self.names("Run `maketool check`, not the root one"))  # not on this path
        self.assertFalse(self.names("Use gateway.dispatch for API calls"))
        self.assertFalse(self.names("Use `retryFetch` instead of fetch"))
        self.assertFalse(self.names("See https://example.com for why"))
        self.assertFalse(self.names("Keep tests fast"))
        self.assertFalse(self.names("Notes go in notes.md"))  # no such file
        self.assertFalse(self.names("Log the request and/or the response, at most 1/2 of them"))
        self.assertFalse(self.names("Keep src/legacy as it is"))  # no src folder here
        self.assertFalse(self.names("Never touch /etc/hosts or ../shop/x.py"))


class GlobContract(unittest.TestCase):
    def test_the_plugin_matches_globs_as_the_grader_does(self):
        patterns = ["shop/platform/**", "src/*.py", "**/x.py", "a/**/b.py", "*.md", "a/{b,c}/*.py", "a/?.py", "a/b**"]
        paths = ["shop/platform/http.py", "shop/platform/a/b.py", "src/x.py", "src/a/x.py", "x.py", "a/b.py",
                 "a/z/b.py", "README.md", "a/c/d.py", "a/q.py", "a/bcd", "shop/platformer.py"]  # fmt: skip
        for p in patterns:
            for path in paths:
                with self.subTest(pattern=p, path=path):
                    self.assertEqual(guards.glob_match(p, path), grade.glob_match(p, path))


def _keep(root, guard: str | None = "Edit(shop/platform/**)", text=RULE):
    (r,) = store.add(root, [{"scope": ["shop/platform/**"], "text": text, "why": WHY, "said": "x", "guard": guard}],
                     "2026-12-07")  # fmt: skip
    return r


class Store(Project):
    def state(self):
        with open(self.path(store.STATE_FILE), encoding="utf-8") as f:
            return json.load(f)

    def log_md(self):
        with open(self.path(store.LOG_MD), encoding="utf-8") as f:
            return f.read()

    def test_add_keeps_a_usable_guard_in_one_form(self):
        r = _keep(self.root, guard="Write(shop/platform/**)")
        self.assertEqual(r["guard"], "Edit(shop/platform/**)")
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Edit(shop/platform/**)")
        self.assertEqual(store.guarded(self.root), [("r1", ("file", "shop/platform/**"))])

    def test_an_unusable_guard_is_dropped_and_the_rule_kept(self):
        r = _keep(self.root, guard="Edit(**)")
        self.assertTrue(r["ok"])
        self.assertIsNone(r["guard"])
        self.assertIsNone(self.state()["rules"]["r1"]["guard"])
        self.assertEqual(store.guarded(self.root), [])

    def test_rule_for_reads_the_rule_file(self):
        _keep(self.root)
        found = store.rule_for(self.root, "r1")
        self.assertEqual(
            found, {"id": "r1", "file": ".claude/rules/nsit/shop-platform.md", "text": RULE, "why": WHY, "said": "x"}
        )
        self.assertIsNone(store.rule_for(self.root, "r2"))
        self.assertIsNone(store.rule_for(self.path("nowhere"), "r1"))

    def test_set_guard_fills_a_missing_guard_only(self):
        _keep(self.root, guard=None)
        self.assertEqual(store.set_guard(self.root, "r1", "Write(shop/platform/**)")[0], True)
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Edit(shop/platform/**)")
        ok, message = store.set_guard(self.root, "r1", "Edit(shop/other/**)")
        self.assertFalse(ok)
        self.assertIn("has one already", message)
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Edit(shop/platform/**)")
        self.assertFalse(store.set_guard(self.root, "r9", "Edit(shop/**)")[0])
        self.assertFalse(store.set_guard(self.root, "r1", "Edit(**)")[0])

    def test_set_guard_rebuilds_a_lost_state_entry_from_the_rule_file(self):
        _keep(self.root, guard=None)
        state = self.state()
        del state["rules"]["r1"]
        store.write_file(self.path(store.STATE_FILE), json.dumps(state))
        self.assertTrue(store.set_guard(self.root, "r1", "Edit(shop/platform/**)")[0])
        self.assertEqual(self.state()["rules"]["r1"]["file"], ".claude/rules/nsit/shop-platform.md")

    def test_a_grant_is_used_once_in_its_own_session_and_logged(self):
        _keep(self.root)
        self.assertTrue(store.grant(self.root, "r1", "s1", "2026-12-07")[0])
        self.assertFalse(store.take_grant(self.root, "r1", "s2", "Write shop/platform/x.py", "2026-12-07"))
        self.assertTrue(store.take_grant(self.root, "r1", "s1", "Write shop/platform/x.py", "2026-12-07"))
        self.assertFalse(store.take_grant(self.root, "r1", "s1", "Write shop/platform/x.py", "2026-12-07"))
        log = self.log_md()
        self.assertIn("2026-12-07: r1: one use allowed by the person (`nsit allow r1`)", log)
        self.assertIn("r1: the allowed use went to Write shop/platform/x.py", log)

    def test_no_grant_for_an_unguarded_or_unknown_rule(self):
        _keep(self.root, guard=None)
        for rid in ("r1", "r7"):
            ok, message = store.grant(self.root, rid, "s1", "2026-12-07")
            self.assertFalse(ok)
            self.assertIn("nothing to allow", message)
        self.assertFalse(os.path.exists(self.path(store.LOG_MD)))

    def test_parallel_takes_use_one_grant_once(self):
        _keep(self.root)
        store.grant(self.root, "r1", "s1", "2026-12-07")
        results = []
        threads = [
            threading.Thread(target=lambda: results.append(store.take_grant(self.root, "r1", "s1", "x", "2026-12-07")))
            for _ in range(8)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sorted(results), [False] * 7 + [True])

    def test_a_secret_cut_by_the_length_limit_is_scrubbed_first(self):
        token = ps.fake_secrets()["github"]
        command = "deploy --target production " + "x" * 70 + " --token " + token  # the token crosses character 120
        self.assertLess(len("Bash: ") + command.index(token), 120)
        self.assertGreater(len("Bash: ") + command.index(token) + len(token), 120)
        what = hook_main._what("Bash", {"command": command}, self.root)
        self.assertNotIn(token[:12], what)
        self.assertIn("[redacted]", what)

    def test_a_secret_in_a_logged_action_is_scrubbed(self):
        _keep(self.root, guard="Bash(deploy *)")
        store.grant(self.root, "r1", "s1", "2026-12-07")
        token = ps.fake_secrets()["github"]
        store.take_grant(self.root, "r1", "s1", f"Bash: deploy --token {token}", "2026-12-07")
        self.assertNotIn(token, self.log_md())

    def test_a_broken_state_file_is_an_error_for_readers_and_stays_where_it_is(self):
        _keep(self.root)
        store.write_file(self.path(store.STATE_FILE), "{not json")
        with self.assertRaises(ValueError):
            store.guarded(self.root)
        self.assertTrue(os.path.exists(self.path(store.STATE_FILE)))


class Hooks(Base):
    def setUp(self):
        super().setUp()
        self.target = os.path.join(self.project, "shop", "platform", "http.py")
        os.makedirs(os.path.dirname(self.target))  # the rule's folder exists, as in a real project
        with open(self.target, "w", encoding="utf-8") as f:
            f.write("x\n")

    def keep(self, tag=FOLDER_TAG, prompt=CORRECTION, **kw):
        self.prompt(prompt)
        return self.stop("Done, I put it back.\n" + tag, **kw)

    def pretool(self, tool="Write", session="s1", **tool_input):
        tool_input = tool_input or {"file_path": self.target, "content": "x"}
        payload = {
            "session_id": session,
            "tool_name": tool,
            "tool_input": tool_input,
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
            "permission_mode": "dontAsk",
        }
        return self.hook("PreToolUse", payload)

    def decision(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        d = json.loads(out)["hookSpecificOutput"]
        self.assertEqual((d["hookEventName"], d["permissionDecision"]), ("PreToolUse", "deny"))
        return d["permissionDecisionReason"]

    def state(self):
        with open(os.path.join(self.project, store.STATE_FILE), encoding="utf-8") as f:
            return json.load(f)

    def test_the_first_break_is_denied_with_the_rule_its_why_and_the_override(self):
        self.assertQuiet(self.keep())
        reason = self.decision(self.pretool())
        for part in ("r1", ".claude/rules/nsit/shop-platform.md", RULE, WHY, "`nsit allow r1`"):
            self.assertIn(part, reason)
        self.assertIn("denied Write by r1", self.log())

    def test_calls_the_guard_does_not_cover_go_through(self):
        self.keep()
        self.assertQuiet(self.pretool(file_path=os.path.join(self.project, "shop", "orders.py"), content="x"))
        self.assertQuiet(self.pretool("Bash", command="ls shop/platform"))
        self.assertQuiet(self.pretool("Edit", file_path="/elsewhere/shop/platform/http.py"))

    def test_no_rules_means_no_deny(self):
        self.assertQuiet(self.pretool())

    def test_a_folder_name_with_a_space_keeps_its_rule_and_its_block(self):
        """`Assets/My Scripts/**` is a safe scope: refusing it would leave nothing to keep."""
        inside = os.path.join(self.project, "Assets", "My Scripts", "Player.cs")
        os.makedirs(os.path.dirname(inside))
        tag = (
            '<nsit add scope="Assets/My Scripts/**" guard="Edit(Assets/My Scripts/**)">Leave Assets/My Scripts/ '
            f"alone: change nothing in it | why: {WHY}</nsit>"
        )
        self.assertQuiet(self.keep(tag, prompt="No, don't change anything in Assets/My Scripts/. " + WHY + "."))
        [rel] = [f for f in os.listdir(os.path.join(self.project, ".claude", "rules", "nsit")) if f != "project.md"]
        with open(os.path.join(self.project, ".claude", "rules", "nsit", rel), encoding="utf-8") as f:
            self.assertIn('  - "Assets/My Scripts/**"\n', f.read())
        self.assertIn("r1", self.decision(self.pretool(file_path=inside, content="x")))
        elsewhere = os.path.join(self.project, "Assets", "My Other", "Enemy.cs")
        self.assertQuiet(self.pretool(file_path=elsewhere, content="x"))

    def test_a_guard_whose_rule_is_gone_from_the_rule_file_blocks_nothing(self):
        self.keep()
        os.remove(os.path.join(self.project, ".claude", "rules", "nsit", "shop-platform.md"))
        self.assertQuiet(self.pretool())

    def test_a_broken_state_file_blocks_nothing_and_is_left_alone(self):
        self.keep()
        path = os.path.join(self.project, store.STATE_FILE)
        with open(path, "w", encoding="utf-8") as f:
            f.write("{not json")
        self.assertQuiet(self.pretool())
        self.assertIn("no guard checked", self.log())
        self.assertTrue(os.path.exists(path))
        self.assertFalse(os.path.exists(path + ".broken"))

    def test_a_malformed_call_is_logged_and_allowed(self):
        self.assertQuiet(self.hook("PreToolUse", {"session_id": "s1", "cwd": self.project}))
        self.assertIn("no tool call", self.log())

    def test_nsit_allow_lets_exactly_one_use_through_in_its_session(self):
        self.keep()
        code, out, _ = self.prompt("nsit allow r1", prompt_id="p2")
        self.assertEqual(code, 0)
        self.assertIn("one use of r1 is allowed", out)
        self.decision(self.pretool(session="s2"))  # another session's grant doesn't count
        self.assertQuiet(self.pretool())
        self.decision(self.pretool())
        with open(os.path.join(self.project, store.LOG_MD), encoding="utf-8") as f:
            log_md = f.read()
        self.assertIn("one use allowed by the person", log_md)
        self.assertIn("the allowed use went to Write shop/platform/http.py", log_md)

    def keep_two(self):
        """r1 guards shop/platform/, r2 all of shop/: a Write of shop/platform/http.py breaks both."""
        self.keep()
        tag = (
            '<nsit add scope="shop/**" guard="Edit(shop/**)">Never hand-edit files under shop/: run `make gen` '
            "| why: shop/ is generated from the schema</nsit>"
        )
        self.prompt("No, don't change anything under shop/ by hand. It is generated from the schema.", prompt_id="p2")
        self.stop("Done.\n" + tag, prompt_id="p2")
        self.assertEqual(
            {r: e["guard"] for r, e in self.state()["rules"].items()},
            {"r1": "Edit(shop/platform/**)", "r2": "Edit(shop/**)"},
        )

    def test_a_grant_is_spent_only_when_every_guard_the_call_breaks_has_one(self):
        self.keep_two()
        self.prompt("nsit allow r1", prompt_id="p3")
        reason = self.decision(self.pretool())
        # r2 still blocks; r1's grant is not spent on a call that is denied anyway
        self.assertIn("rule r2", reason)
        self.assertIn("`nsit allow r2`", reason)
        self.assertNotIn("`nsit allow r1`", reason)
        self.assertIn("r1", self.state().get("grants", {}))
        self.prompt("nsit allow r2", prompt_id="p4")
        self.assertQuiet(self.pretool())  # both grants: the call goes through once, and both are spent
        self.assertEqual(self.state().get("grants", {}), {})
        both = self.decision(self.pretool())
        for part in ("rule r1", "rule r2", "`nsit allow r1`", "`nsit allow r2`"):
            self.assertIn(part, both)

    def test_a_refusal_names_every_guard_that_blocks(self):
        self.keep_two()
        reason = self.decision(self.pretool())
        for part in ("rule r1", RULE, WHY, "rule r2", "Never hand-edit files under shop/", "`nsit allow r1`"):
            self.assertIn(part, reason)
        self.assertIn("`nsit allow r2`", reason)
        self.assertIn("denied Write by r1, r2", self.log())

    def test_one_guard_s_refusal_reads_as_before(self):
        self.keep()
        reason = self.decision(self.pretool())
        self.assertEqual(
            reason,
            f"never-say-it-twice blocked this: it breaks rule r1, kept in .claude/rules/nsit/shop-platform.md: {RULE} "
            f"(why: {WHY}). {guards.override('r1')}",
        )

    def test_only_a_line_of_its_own_grants(self):
        self.keep()
        for text in ("please nsit allow r1 now", "nsit allow r1 and also fix the tests", "nsit allow 1"):
            with self.subTest(text=text):
                _, out, _ = self.prompt(text, prompt_id="p2")
                self.assertNotIn("is allowed", out)
                self.decision(self.pretool())
        _, out, _ = self.prompt("Fine.\n  NSIT ALLOW R1. \nThanks", prompt_id="p3")
        self.assertIn("one use of r1 is allowed", out)

    def test_allowing_a_rule_without_a_guard_says_so(self):
        _, out, _ = self.prompt("nsit allow r4")
        self.assertIn("no guarded rule r4", out)

    def test_the_plugins_own_files_are_never_written_by_a_tool(self):
        self.keep()
        rule_file = os.path.join(self.project, ".claude", "rules", "nsit", "shop-platform.md")
        state = os.path.join(self.project, store.STATE_FILE)
        for tool, tool_input in (
            ("Write", {"file_path": rule_file}),
            ("Edit", {"file_path": state}),
            ("Bash", {"command": "rm .claude/rules/nsit/shop-platform.md"}),
            ("Bash", {"command": "cat x > .claude/never-say-it-twice/state.json"}),
            ("Bash", {"command": "cat .claude/rules/nsit/project.md; rm -r .claude"}),
        ):
            with self.subTest(tool=tool, tool_input=tool_input):
                self.assertIn("only its own hooks write", self.decision(self.pretool(tool, **tool_input)))
        self.prompt("nsit allow r1", prompt_id="p2")
        self.assertIn("only its own hooks write", self.decision(self.pretool("Write", file_path=rule_file)))

    def test_a_plain_look_or_a_git_add_or_diff_of_the_plugins_files_goes_through(self):
        for command in (
            "cat .claude/rules/nsit/project.md",
            "ls .claude/never-say-it-twice",
            "grep -r r1 .claude/rules/nsit",
            "git add .claude/rules/nsit",
            "git diff -- .claude/rules/nsit/project.md",
            "git status .claude/never-say-it-twice",
            "git log -p .claude/rules/nsit",
        ):
            with self.subTest(command=command):
                self.assertQuiet(self.pretool("Bash", command=command))

    def test_git_commands_that_change_the_plugins_files_are_denied(self):
        for command in (
            "git checkout -- .claude/rules/nsit/project.md",
            "git restore .claude/rules/nsit",
            "git rm .claude/rules/nsit/project.md",
            "git add .claude/rules/nsit && rm -r .claude/rules/nsit",
        ):
            with self.subTest(command=command):
                self.assertIn("only its own hooks write", self.decision(self.pretool("Bash", command=command)))

    def test_each_part_of_a_joined_command_is_judged_by_itself(self):
        # docs/how-it-works.md says a plain look and a git add or commit of the rules work; joined, each part is one
        for command in (
            "git add .claude/rules/nsit && git commit -m 'keep the rules'",
            "cat .claude/rules/nsit/project.md | head -5",
            'git add .claude/rules/nsit && git commit -m "a && b; c | d"',
            "git add .claude/rules/nsit && git commit -m x 2>&1 | tail -5",
            "ls .claude",
            "cat .claude/settings.json && rm .claude/rules/other.md",
            "rm -rf build/* && ls .claude/rules/nsit",
        ):
            with self.subTest(command=command):
                self.assertQuiet(self.pretool("Bash", command=command))

    def test_a_folder_holding_the_plugins_files_is_protected_too(self):
        for command in (
            "rm -rf .claude/rules",
            "rm -rf .claude",
            "rm -rf ./.claude/rules/",
            'rm -rf ".claude/rules"',
            "rm -rf .cl''aude/rules",
            f"rm -rf {self.project}/.claude/rules",
            "rm -rf .claude/rules/*",
            "rm -rf .claude/*",
            "rm -rf .*",
            "rm -rf .Claude/rules",
            "mv .claude/rules /tmp/old-rules",
            "cd .claude && rm -rf rules",
        ):
            with self.subTest(command=command):
                self.assertIn("only its own hooks write", self.decision(self.pretool("Bash", command=command)))

    def test_a_git_look_that_writes_a_file_or_a_part_fed_the_files_is_denied(self):
        for command in (
            "git diff --output=.claude/rules/nsit/project.md",
            "git diff --output .claude/rules/nsit/project.md",
            "git log -1 --output=.claude/never-say-it-twice/state.json",
            "git show --output=.claude/rules/nsit/project.md",
            "git grep -O vi r1 .claude/rules/nsit",
            "cat .claude/rules/nsit/project.md | xargs rm",
            "ls .claude/rules/nsit | sh",
            "rm -rf x ';' cat .claude/rules/nsit",
            "rm -rf x \\; cat .claude/rules/nsit",
            "echo a#b; rm -rf .claude/rules",
            "cat .claude/rules/nsit/project.md & rm -rf .claude/rules",
            "(cat .claude/rules/nsit/project.md)",
            'git add .claude/rules/nsit && git commit -m "$(cat <<EOF\nkeep\nEOF\n)"',
            "cat 'unclosed .claude/rules/nsit",
        ):
            with self.subTest(command=command):
                self.assertIn("only its own hooks write", self.decision(self.pretool("Bash", command=command)))

    def test_other_spellings_of_the_plugins_folders_are_denied(self):
        # review, round 1: a path from a subfolder, under ~, in braces, or through a reader fallback
        for command in (
            "rm -rf ../.claude/rules",
            "rm -rf ../../.claude",
            "rm -rf ~/proj/.claude",
            "rm -rf .claude/{rules,x}",
            "rm -rf .claude/rules{,}",
            "rm -rf .{claude,x}",
            "rm -rf .claude/./rules; echo $HOME",
            "rm -rf $HOME/proj/.claude/rules",
            "git grep --op=rm -l . .claude/rules/nsit",
            "git grep --ope=rm -l . .claude/rules/nsit",
            "git diff --outpu=.claude/rules/nsit/project.md",
        ):
            with self.subTest(command=command):
                self.assertIn("only its own hooks write", self.decision(self.pretool("Bash", command=command)))

    def test_brace_ranges_and_a_file_after_a_stream_redirect_are_denied(self):
        # review, round 2: zsh and bash expand a character range ({....} gives `.`, {-..0} gives `-./0`), and
        # `>&1/x` writes the file 1/x; past the expansion cap a word counts as naming the folders
        for command in (
            "rm -rf {....}claude/rules/nsit",
            "rm -rf x{-..0}.claude",
            "rm -rf {-..0}claude",
            "rm -rf .claude/rule{r..t}",
            "rm -rf {" + "," * 70 + "}{x,.claude}",
            "cat src >&1/../.claude/rules/nsit/a.md",
            "cat src >&-.claude/rules/nsit/a.md",
            "cat src 2>&1x .claude/rules/nsit/a.md",
            'cat src >&"1"/.claude/rules/nsit/a.md',
        ):
            with self.subTest(command=command):
                self.assertIn("only its own hooks write", self.decision(self.pretool("Bash", command=command)))
        for command in (
            "rm -rf build{1..3} && ls .claude/rules/nsit",
            "ls .claude/rules/nsit >&2",
            "cat .claude/rules/nsit/project.md 2>&1- | head -5",
            "ls .claude/rules/nsit 2>&1;ls",
            "ls .claude/rules/nsit 1>&-",
        ):
            with self.subTest(command=command):
                self.assertQuiet(self.pretool("Bash", command=command))

    def test_a_quoted_or_escaped_brace_is_read_as_the_shell_reads_it(self):
        # review, round 3: a quoted `{` is a plain character to bash and zsh, so `{\{,.}claude` gives `{claude` and
        # `.claude`; zsh reads `{...\{}` as the range from `.` to `{`. Also where the scanner gives up (`$`)
        for command in (
            "rm -rf {\\{,.}claude",
            "rm -rf {'{',.}claude",
            "rm -rf {\\{,.}claude/rules",
            "rm -rf {\\{..\\{,.}claude",
            "rm -rf {...\\{}claude/rules/nsit",
            "rm -rf {...'{'}claude/rules/nsit",
            "rm -rf {\\{,.}claude; echo $HOME",
            "rm -rf {'{',.}claude/rules; echo `date`",
        ):
            with self.subTest(command=command):
                self.assertIn("only its own hooks write", self.decision(self.pretool("Bash", command=command)))
        for command in (
            "git commit -m '{a,b}' && ls .claude/rules/nsit",
            "rm -rf 'build{1,2}' && cat .claude/rules/nsit/project.md",
            "rm -rf {a\\,.claude}",
        ):
            with self.subTest(command=command):
                self.assertQuiet(self.pretool("Bash", command=command))

    def test_a_pattern_python_cant_compile_is_denied_not_a_crash(self):
        # before Python 3.9.x, fnmatch hands a reversed range to `re`, which raises; a crash lets the call through
        with mock.patch.object(ownfiles.fnmatch, "fnmatchcase", side_effect=re.error("bad character range")):
            self.assertTrue(ownfiles.denies("rm -rf .[z-a] .claude/rules", self.project))
            self.assertTrue(ownfiles.denies("rm -rf .[z-a]", self.project))

    def test_looks_at_the_claude_folder_that_change_nothing_go_through(self):
        # review, round 1: shapes that touch no rule, refused once the folders holding them counted
        for command in (
            "find . -name '*.py' -not -path './.claude/*'",
            "test -d .claude && echo yes",
            "[ -d .claude/rules/nsit ] && ls .claude/rules/nsit",
            "mkdir -p .claude",
            "du -sh .claude",
            "ls .claude/rules/nsit 2>/dev/null",
            "cat .claude/rules/nsit/project.md 2>&1 | head -5",
        ):
            with self.subTest(command=command):
                self.assertQuiet(self.pretool("Bash", command=command))
        for command in (
            "find .claude -delete",
            "find . -path './.claude/*' -exec rm {} +",
            "cat .claude/rules/nsit/project.md > /tmp/copy",
            "ls .claude/rules/nsit >> .claude/rules/nsit/project.md",
            "cat <> .claude/rules/nsit/project.md",
        ):
            with self.subTest(command=command):
                self.assertIn("only its own hooks write", self.decision(self.pretool("Bash", command=command)))

    def test_the_plugin_runs_without_fcntl(self):
        # A copy of the hooks with an `fcntl` that can't be imported, found first on sys.path, as on a platform
        # without one: the plugin must still keep rules, deny breaks and take grants, only without the lock.
        hooks = os.path.join(self.tmp, "plugin-hooks")
        shutil.copytree(ps.HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
        tried = os.path.join(self.tmp, "FCNTL-TRIED")  # proves this stand-in, not the real module, was imported
        with open(os.path.join(hooks, "fcntl.py"), "w", encoding="utf-8") as f:
            f.write(f"open({tried!r}, 'w').close()\nraise ImportError('no fcntl on this platform')\n")
        run = os.path.join(hooks, "run.sh")

        def hook(event, payload):
            p = subprocess.run(
                [SH, run, event], input=json.dumps(payload).encode(), capture_output=True, check=False,
                env=self.env, cwd=self.project, timeout=30,
            )  # fmt: skip
            return p.returncode, p.stdout.decode(), p.stderr.decode()

        base = {"session_id": "s1", "cwd": self.project}
        hook("UserPromptSubmit", dict(base, prompt_id="p1", prompt=CORRECTION))
        hook("Stop", dict(base, prompt_id="p1", last_assistant_message="Done.\n" + FOLDER_TAG, stop_hook_active=False))
        call = dict(base, tool_name="Write", tool_input={"file_path": self.target, "content": "x"})
        self.decision(hook("PreToolUse", call))
        hook("UserPromptSubmit", dict(base, prompt_id="p2", prompt="nsit allow r1"))
        self.assertQuiet(hook("PreToolUse", call))
        self.decision(hook("PreToolUse", call))
        self.assertNotIn("could not load", self.log())
        self.assertTrue(os.path.exists(tried))

    def test_a_kept_path_rule_without_a_guard_blocks_the_stop_once(self):
        code, out, _ = self.keep(UNGUARDED_TAG)
        self.assertEqual(code, 0)
        block = json.loads(out)
        self.assertEqual(block["decision"], "block")
        self.assertIn('<nsit guard="r1">', block["reason"])
        self.assertIn("when unsure, add no guard", block["reason"])
        self.assertEqual(self.state()["rules"]["r1"]["guard"], None)
        # the extra turn: its Stop comes with stop_hook_active, carrying the guard
        reply = 'It forbids changes there.\n<nsit guard="r1">Edit(shop/platform/**)</nsit>'
        self.assertQuiet(self.stop(reply, stop_hook_active=True))
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Edit(shop/platform/**)")
        self.decision(self.pretool())

    def test_the_backstop_never_blocks_twice(self):
        self.prompt(CORRECTION)
        self.assertQuiet(self.stop("Done.\n" + UNGUARDED_TAG, stop_hook_active=True))

    def test_a_guarded_rule_or_a_rule_naming_no_path_does_not_block(self):
        self.assertQuiet(self.keep())
        tag = '<nsit add scope="src/**">Use retryFetch for API calls | why: plain fetch skips the auth refresh</nsit>'
        self.assertQuiet(self.keep(tag, prompt="No, use retryFetch instead.", prompt_id="p2"))

    def test_an_unusable_guard_is_dropped_logged_and_asked_for_again(self):
        tag = FOLDER_TAG.replace("Edit(shop/platform/**)", "Edit(**)")
        _, out, _ = self.keep(tag)
        self.assertEqual(json.loads(out)["decision"], "block")
        self.assertIn("guard for r1 dropped", self.log())

    def test_a_path_rule_whose_words_forbid_nothing_is_kept_with_no_guard_and_no_block(self):
        # a how-to rule naming a path could draw the backstop's ask, Claude could answer with Edit(shop/**), and the
        # guard would block correct work in the next session. A tag can also carry a guard itself.
        prompt = "That should use dispatch from shop/gateway.py rather than get_json. Can you change it?"
        how_to = "Route API calls through shop/gateway.py dispatch, not get_json | why: get_json skips the gateway"
        self.assertQuiet(self.keep(f'<nsit add scope="shop/**">{how_to}</nsit>', prompt=prompt))
        other = "Build request URLs with shop/urls.py join | why: it escapes the ids"
        # a different correction: the same words again would be the rule's second correction (job 5)
        prompt = "Build those URLs with join from shop/urls.py instead, it escapes the ids."
        self.assertQuiet(self.keep(f'<nsit add scope="shop/**" guard="Edit(shop/**)">{other}</nsit>', prompt=prompt))
        self.assertEqual([r["guard"] for r in self.state()["rules"].values()], [None, None])
        self.assertIn("guard for r2 left off: this turn's words forbid no file change or command", self.log())
        self.assertQuiet(self.stop('Fine.\n<nsit guard="r1">Edit(shop/**)</nsit>'))
        self.assertEqual(self.state()["rules"]["r1"]["guard"], None)
        self.assertIn("guard tag for r1 refused", self.log())
        self.assertQuiet(self.pretool("Write", file_path=os.path.join(self.project, "shop", "invoices.py")))

    def test_a_guard_tag_never_replaces_a_guard(self):
        self.keep()
        self.prompt(CORRECTION, prompt_id="p9")
        self.assertQuiet(self.stop('Fine.\n<nsit guard="r1">Edit(shop/other/**)</nsit>', prompt_id="p9"))
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Edit(shop/platform/**)")
        self.assertIn("has one already", self.log())

    def test_a_guard_holding_a_secret_is_kept_scrubbed(self):
        token = ps.fake_secrets()["github"]
        tag = f'<nsit add scope="*" guard="Bash(deploy --token {token} *)">Never run `./deploy` by hand | why: CI does</nsit>'
        self.keep(tag, prompt="Don't run ./deploy by hand, CI does it.")
        self.assertEqual(ps.files_containing(self.tmp, [token]), [])

    def test_grants_of_the_wrong_shape_are_read_as_none(self):
        self.keep()
        with open(os.path.join(self.project, store.STATE_FILE), "w", encoding="utf-8") as f:
            f.write('{"rules": {"r1": {"guard": "Edit(shop/platform/**)"}}, "grants": ["r1"]}')
        self.decision(self.pretool())

    def test_a_crash_in_the_guard_allows_the_call(self):
        self.keep()
        with open(os.path.join(self.project, store.STATE_FILE), "w", encoding="utf-8") as f:
            f.write('{"rules": {"r1": {"guard": "Edit(shop/platform/**)"}}, "grants": {"r1": {"session": "s1"}}}')
        os.remove(os.path.join(self.project, store.LOCK_FILE))  # keeping the rule took the lock
        os.mkdir(os.path.join(self.project, store.LOCK_FILE))  # the lock can't be opened, so the grant check fails
        self.assertQuiet(self.pretool())
        self.assertIn("crashed: IsADirectoryError", self.log())


VENDOR_SAID = "No, don't change anything in vendor/. It's generated from the upstream SDK and gets overwritten."
VENDOR_RULE = "Leave vendor/ alone: change nothing in it | why: it is generated from the upstream SDK"


class VendorGuard(Hooks):
    """In a turn that forbids, a guard written another way is kept or told back
    once with why and the right form; it is never dropped with the edit going through and nothing said."""

    def setUp(self):
        super().setUp()
        self.vendored = os.path.join(self.project, "vendor", "sdk", "client.py")
        os.makedirs(os.path.dirname(self.vendored))
        with open(self.vendored, "w", encoding="utf-8") as f:
            f.write("x\n")

    def keep_vendor(self, guard, **kw):
        return self.keep(f'<nsit add scope="vendor/**" guard="{guard}">{VENDOR_RULE}</nsit>', prompt=VENDOR_SAID, **kw)

    def kept_and_blocks(self, guard):
        self.assertQuiet(self.keep_vendor(guard))
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Edit(vendor/**)")
        self.decision(self.pretool(file_path=self.vendored, content="x"))
        self.decision(self.pretool("Edit", file_path=self.vendored, old_string="x", new_string="y"))

    def test_edit(self):
        self.kept_and_blocks("Edit(vendor/**)")

    def test_write(self):
        self.kept_and_blocks("Write(vendor/**)")

    def test_lower_case(self):
        self.kept_and_blocks("edit(vendor/**)")

    def test_a_leading_slash(self):
        self.kept_and_blocks("Edit(/vendor/**)")

    def test_a_pair(self):
        self.kept_and_blocks("Edit(vendor/**), Write(vendor/**)")

    def test_a_pair_without_a_space(self):
        self.kept_and_blocks("Edit(vendor/**),Write(vendor/**)")

    def test_a_guard_that_cannot_be_kept_is_told_back_once_with_why_and_the_form(self):
        _, out, _ = self.keep_vendor("Edit(//vendor/**)")
        reason = json.loads(out)["reason"]
        self.assertIn("r1", reason)
        self.assertIn("relative to the project", reason)
        self.assertIn('<nsit guard="r1">Edit(glob of the files)</nsit>', reason)
        self.assertNotIn("has no guard", reason)  # one tell-back, not the generic ask on top
        self.assertEqual(self.state()["rules"]["r1"]["guard"], None)
        # the answer comes in the stop after the block and is kept
        self.assertQuiet(
            self.stop('It forbids changes there.\n<nsit guard="r1">Edit(vendor/**)</nsit>', stop_hook_active=True)
        )
        self.decision(self.pretool(file_path=self.vendored, content="x"))

    def test_a_refused_guard_on_a_rule_naming_no_path_is_still_told_back(self):
        rule = "Leave the generated SDK alone | why: it is overwritten from upstream"
        _, out, _ = self.keep(
            f'<nsit add scope="*" guard="Edit(vendor/**), Write(lib/**)">{rule}</nsit>', prompt=VENDOR_SAID
        )
        self.assertIn("one guard per rule", json.loads(out)["reason"])

    def test_the_projects_absolute_path_is_told_back_and_the_answer_blocks(self):
        # Claude can take the path from a file tool's file_path
        absolute = os.path.join(os.path.realpath(self.project), "vendor")
        _, out, _ = self.keep_vendor(f"Edit({absolute}/**)")
        reason = json.loads(out)["reason"]
        self.assertIn("absolute path", reason)
        self.assertIn('<nsit guard="r1">Edit(glob of the files)</nsit>', reason)
        self.assertEqual(self.state()["rules"]["r1"]["guard"], None)
        self.assertQuiet(self.stop('Fine.\n<nsit guard="r1">Edit(vendor/**)</nsit>', stop_hook_active=True))
        self.decision(self.pretool(file_path=self.vendored, content="x"))

    def told_back_as_a_list(self, guard):
        _, out, _ = self.keep_vendor(guard)
        self.assertIn("one guard per rule", json.loads(out)["reason"])
        self.assertIsNone(self.state()["rules"]["r1"]["guard"])

    def test_a_list_joined_by_a_semicolon_is_told_back(self):
        self.told_back_as_a_list("Edit(vendor/**); Write(vendor/**)")

    def test_a_list_naming_another_tool_is_told_back(self):
        self.told_back_as_a_list("Edit(vendor/**),Glob(vendor/**)")

    def test_two_command_guards_in_one_are_told_back_not_kept_as_one_that_blocks_nothing(self):
        # kept as `Bash(npm publish *), Bash(yarn publish *)`, it would let both commands through
        rule = "Never publish from here | why: CI publishes"
        said = "No, don't ever run npm publish or yarn publish here, CI publishes."
        tag = f'<nsit add scope="*" guard="Bash(npm publish *), Bash(yarn publish *)">{rule}</nsit>'
        _, out, _ = self.keep(tag, prompt=said)
        self.assertIn("one guard per rule", json.loads(out)["reason"])
        self.assertEqual(self.state()["rules"]["r1"]["guard"], None)

    def test_a_refused_guard_holding_a_secret_is_told_back_without_it(self):
        token = ps.fake_secrets()["github"]
        _, out, _ = self.keep_vendor(f"Bash(curl -H 'Authorization: Bearer {token}' *)")
        reason = json.loads(out)["reason"]
        self.assertIn("scrubber", reason)
        self.assertNotIn(token, reason)

    def test_a_refused_guard_tag_is_told_back_once(self):
        self.keep(f'<nsit add scope="vendor/**">{VENDOR_RULE}</nsit>', prompt=VENDOR_SAID, stop_hook_active=True)
        self.prompt(VENDOR_SAID, prompt_id="p2")
        _, out, _ = self.stop('Fine.\n<nsit guard="r1">Edit(//vendor/**)</nsit>', prompt_id="p2")
        reason = json.loads(out)["reason"]
        self.assertIn("relative to the project", reason)
        self.assertIn('<nsit guard="r1">', reason)
        # after a block it is logged, never asked again
        self.assertQuiet(
            self.stop('Fine.\n<nsit guard="r1">Edit(//vendor/**)</nsit>', prompt_id="p2", stop_hook_active=True)
        )
        self.assertEqual(self.state()["rules"]["r1"]["guard"], None)
        self.assertIn("relative to the project", self.log())


if __name__ == "__main__":
    unittest.main()
