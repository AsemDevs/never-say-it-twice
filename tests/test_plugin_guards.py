"""Guards (DECISIONS §12, §13): the guard's shape and matching, the store's guards and grants, and the hooks end to
end: the PreToolUse deny, `nsit allow`, the plugin's own files, and the Stop backstop for a missing guard. Nothing
here depends on the PATH of whoever runs the tests: "is it a program" is asked of a folder the test makes."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
import uuid
from typing import Any

import plugin_support as ps
from nsit import guards, store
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
            # folder names with spaces are normal in some projects (the person, 8 Dec)
            "Edit(Assets/My Scripts/**)": ("file", "Assets/My Scripts/**"),
            "Edit(src/my api)": ("file", "src/my api/**"),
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
            "Edit(/etc/**)",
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

    def test_a_path_guard_keeps_a_bare_looking_folder_name(self):
        folder = str(uuid.uuid4())  # the bare pass would drop a UUID in prose; a glob is a path (§15 (c))
        self.assertEqual(guards.clean(f"Edit(data/{folder}/**)"), f"Edit(data/{folder}/**)")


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

    def test_a_guard_written_as_a_folder_catches_its_files(self):
        target = {"file_path": self.path("shop/platform/http.py")}
        for g in ("Edit(shop/platform)", "Edit(shop/platform/)", "Edit(./shop/platform/**)"):
            with self.subTest(guard=g):
                self.assertTrue(self.check(g, "Edit", target))
                self.assertFalse(self.check(g, "Edit", {"file_path": self.path("shop/platformer.py")}))
        self.assertTrue(self.check("Edit(README.md)", "Edit", {"file_path": self.path("README.md")}))

    def test_a_path_guard_does_not_look_at_bash(self):
        # The person's call (7 Dec, "yes drop bash for path guards"): an accepted miss, pinned so it stays a choice.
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
        """The person (8 Dec): `Assets/My Scripts/**` was refused as an unsafe scope, so nothing could be kept."""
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
        # Haiku's job 1 b (7 Dec): a how-to rule naming a path drew the backstop's ask, Haiku answered with
        # Edit(shop/**), and the guard blocked correct work in the next session. Job 1 a's tag carried a guard itself.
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
        os.mkdir(os.path.join(self.project, store.LOCK_FILE))  # the lock can't be opened, so the grant check fails
        self.assertQuiet(self.pretool())
        self.assertIn("crashed: IsADirectoryError", self.log())


if __name__ == "__main__":
    unittest.main()
