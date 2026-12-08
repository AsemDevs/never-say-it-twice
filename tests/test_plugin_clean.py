"""Keeping the store clean (DECISIONS §14, §16; job 5): caps, dedupe by word overlap against kept rules and the
hand-written CLAUDE.md, and `replace`, which retires the rule it replaces through the one retire path."""

import json
import os
import shutil
import tempfile
import unittest

import plugin_support  # noqa: F401  (import path)
from nsit import expiry, guards, store, tags

TODAY = "2026-12-07"
RULE_LOGGING = "Log with logging.getLogger(__name__) in each module, never print()"


def item(text, scope=("*",), why="the log collector only reads the logging module", **kw):
    return dict({"scope": list(scope), "text": text, "why": why, "said": "the person's words"}, **kw)


class Project(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-clean-")
        self.addCleanup(shutil.rmtree, self.root)

    def add(self, *items):
        return store.add(self.root, list(items), TODAY)

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()

    def state(self):
        return json.loads(self.read(store.STATE_FILE))

    def claude_md(self, text):
        with open(os.path.join(self.root, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write(text)


class Caps(Project):
    def test_the_caps(self):
        self.assertEqual((store.MAX_TEXT, store.MAX_PROJECT, store.MAX_AREA, store.MAX_ALL), (200, 10, 12, 60))

    def test_a_rule_or_why_over_two_lines_is_refused(self):
        r = self.add(item("Use x " + "word " * 50))[0]
        self.assertFalse(r["ok"])
        self.assertIn("at most 200 characters", r["reason"])
        r = self.add(item("Use the gateway for API calls", why="because " + "reason " * 40))[0]
        self.assertFalse(r["ok"])

    def test_project_md_holds_ten_then_asks_for_a_replace(self):
        results = self.add(*[item(f"Rule {n}: topic{n} thing{n} item{n}") for n in range(11)])
        self.assertTrue(all(r["ok"] for r in results[:10]))
        self.assertFalse(results[10]["ok"])
        self.assertIn("project.md is full (10 rules)", results[10]["reason"])
        self.assertIn('replace="r1"', results[10]["reason"])

    def test_an_area_file_holds_twelve(self):
        results = self.add(*[item(f"Rule {n} on topic{n} thing{n}", scope=("shop/**",)) for n in range(13)])
        self.assertEqual([r["ok"] for r in results], [True] * 12 + [False])
        self.assertIn("full (12 rules)", results[12]["reason"])

    def test_the_whole_store_holds_sixty(self):
        for area in range(5):
            self.add(*[item(f"Rule {area}-{n} on topic{area}x{n}", scope=(f"a{area}/**",)) for n in range(12)])
        r = self.add(item("One more rule on something else entirely"))[0]
        self.assertFalse(r["ok"])
        self.assertIn("the store is full (60 rules)", r["reason"])

    def test_a_replace_frees_its_own_place(self):
        self.add(*[item(f"Rule {n}: topic{n} thing{n} item{n}") for n in range(10)])
        r = self.add(item("Rule 3: topic3 thing3 item3, done another way", replace="r4"))[0]
        self.assertTrue(r["ok"], r["reason"])


class Dedupe(Project):
    def test_the_same_rule_in_other_words_is_refused_naming_it(self):
        self.add(item(RULE_LOGGING, scope=("shop/**",)))
        r = self.add(
            item("Use the logging module (logging.getLogger(__name__)) to log, never print", scope=("shop/**",))
        )[0]
        self.assertFalse(r["ok"])
        self.assertEqual(r["reason"], "duplicate of r1")
        self.assertEqual(r["duplicate_of"], "r1")

    def test_a_rule_for_other_files_is_not_a_duplicate(self):
        self.add(item(RULE_LOGGING, scope=("shop/**",)))
        r = self.add(
            item("Use the logging module (logging.getLogger(__name__)) to log, never print", scope=("cli/**",))
        )[0]
        self.assertTrue(r["ok"], r["reason"])

    def test_a_rule_that_contradicts_a_kept_one_is_refused_with_the_replace_form(self):
        self.add(item(RULE_LOGGING, scope=("shop/**",)))
        r = self.add(item("Log with get_logger from shop/log.py, not logging.getLogger", scope=("shop/**",)))[0]
        self.assertFalse(r["ok"])
        self.assertEqual(r["conflicts"], "r1")
        self.assertIn('<nsit replace="r1"', r["reason"])
        self.assertIn("contradicts r1", r["reason"])

    def test_a_word_for_word_copy_names_the_rule_too(self):
        # found in review: the exact copy had no duplicate_of, so it never counted as said twice
        self.add(item(RULE_LOGGING, scope=("shop/**",)))
        r = self.add(item(RULE_LOGGING, scope=("shop/**",)))[0]
        self.assertFalse(r["ok"])
        self.assertEqual((r["reason"], r["duplicate_of"]), ("duplicate of r1", "r1"))

    def test_a_different_rule_read_as_a_contradiction_can_be_kept_apart(self):
        # found in review: the only ways out were replacing an unrelated rule or keeping nothing
        self.add(item(RULE_LOGGING, scope=("shop/**",)))
        bodies = "Don't log request bodies in any module; they hold card numbers"
        r = self.add(item(bodies, scope=("shop/**",)))[0]
        self.assertFalse(r["ok"])
        self.assertIn('apart="r1"', r["reason"])
        r = self.add(item(bodies, scope=("shop/**",), apart="r1"))[0]
        self.assertTrue(r["ok"], r["reason"])
        self.assertIsNotNone(store.rule_for(self.root, "r1"))
        other = self.add(item("Don't log with getLogger; use get_logger instead", scope=("shop/**",), apart="r9"))[0]
        self.assertFalse(other["ok"])  # apart names another rule: the contradiction with r1 still holds

    def test_a_duplicate_of_a_hand_written_line_is_refused(self):
        self.claude_md("# x\n\n- Run the tests with make test.\n")
        r = self.add(item("Run tests with make test, not npm test"))[0]
        self.assertFalse(r["ok"])
        self.assertEqual(r["reason"], "already said in CLAUDE.md line 3")

    def test_a_rule_that_contradicts_a_hand_written_line_is_kept_and_names_it(self):
        self.claude_md("# shop\n\n- Python 3.8+.\n- Log with print() so messages show up in the container output.\n")
        r = self.add(item(RULE_LOGGING, scope=("shop/**",)))[0]
        self.assertTrue(r["ok"], r["reason"])
        self.assertEqual(
            r["overrides"],
            {"file": "CLAUDE.md", "line": 4, "text": "Log with print() so messages show up in the container output."},
        )
        self.assertIn("· replaces: CLAUDE.md line 4", self.read(".claude/rules/nsit/shop.md"))

    def test_known_limit_some_wordings_of_a_reversal_are_kept_beside_the_line(self):
        # a known limit, by the person's call: a check on negations sent proposals to unrelated lines, so it was
        # undone (README, Known limits). Until 8 Dec these reversals were refused as copies of the line; since a rule
        # that negates a word the line says is never its copy (the person's case: "…, never npm test" against "Run
        # npm test"), they are kept, still with no proposal to remove the line
        self.claude_md("# shop\n\n- Python 3.8+.\n- Log with print() so messages show up in the container output.\n")
        r = self.add(item("Don't log using a print() call; use the logging module", scope=("shop/**",)))[0]
        self.assertTrue(r["ok"], r["reason"])
        self.assertNotIn("overrides", r)


class HandWrittenScope(Project):
    """A rule replaces a hand-written line only when its scope covers the line's (the person's call, 8 Dec). The
    hand-written files sit at the root, so their lines hold for the whole project: a folder rule covers one only when
    every file in the project's folders is in its scope."""

    LINE = "- Log with print() so messages show up in the container output.\n"

    def touch(self, *rels):
        for rel in rels:
            os.makedirs(os.path.dirname(os.path.join(self.root, rel)), exist_ok=True)
            with open(os.path.join(self.root, rel), "w", encoding="utf-8") as f:
                f.write("x\n")

    def test_a_folder_rule_leaves_a_project_wide_line_when_other_folders_have_code(self):
        self.claude_md("# x\n\n" + self.LINE)
        self.touch("app/main.py", "lib/util.py")
        r = self.add(item(RULE_LOGGING, scope=("app/**",)))[0]
        self.assertTrue(r["ok"], r["reason"])
        self.assertNotIn("overrides", r)
        self.assertNotIn("replaces:", self.read(".claude/rules/nsit/app.md"))

    def test_a_folder_rule_replaces_the_line_when_all_the_code_is_in_that_folder(self):
        self.claude_md("# x\n\n" + self.LINE)
        self.touch("app/main.py", "app/sub/util.py", "README.md", "setup.cfg")  # root files don't count
        r = self.add(item(RULE_LOGGING, scope=("app/**",)))[0]
        self.assertEqual(r["overrides"]["line"], 3)

    def test_hidden_and_generated_folders_do_not_count(self):
        self.claude_md("# x\n\n" + self.LINE)
        self.touch("app/main.py", ".github/workflows/ci.yml", "node_modules/pkg/index.js")
        r = self.add(item(RULE_LOGGING, scope=("app/**",)))[0]
        self.assertEqual(r["overrides"]["line"], 3)

    def test_code_at_the_root_counts(self):
        """Landing review (8 Dec): root files were skipped, so a flat project counted as covered by any scope."""
        self.claude_md("# x\n\n" + self.LINE)
        self.touch("app.py", "worker.py", "tests/test_app.py")
        r = self.add(item("In tests never print(), log with logging.getLogger(__name__)", scope=("tests/**",)))[0]
        self.assertTrue(r["ok"], r["reason"])
        self.assertNotIn("overrides", r)
        r = self.add(item(RULE_LOGGING, scope=("app.py",)))[0]
        self.assertTrue(r["ok"], r["reason"])
        self.assertNotIn("overrides", r)

    def test_a_walk_that_stops_early_never_proposes(self):
        self.claude_md("# x\n\n" + self.LINE)
        self.touch("app/main.py", "app/sub/util.py")
        r = store.add(
            self.root, [item(RULE_LOGGING, scope=("app/**",))], TODAY, files=expiry.Files(self.root, max_files=0)
        )[0]
        self.assertTrue(r["ok"], r["reason"])
        self.assertNotIn("overrides", r)

    def test_a_rule_for_every_file_replaces_the_line(self):
        self.claude_md("# x\n\n" + self.LINE)
        self.touch("app/main.py", "lib/util.py")
        r = self.add(item(RULE_LOGGING))[0]
        self.assertEqual(r["overrides"]["line"], 3)

    def test_a_folder_rule_that_reverses_the_line_for_its_folder_is_kept(self):
        """A rule for one package that swaps the root's command there was refused as said already in that line."""
        self.claude_md("# x\n\n- Run make check from the repo root.\n")
        self.touch("services/api/main.go", "services/web/app.ts")
        r = self.add(
            item("For api changes run make fast-check -C services/api, never make check", scope=("services/api/**",))
        )[0]
        self.assertTrue(r["ok"], r["reason"])
        self.assertNotIn("overrides", r)


class Replace(Project):
    def test_replace_keeps_the_new_rule_and_retires_the_old_with_what_it_blocked(self):
        self.add(item(RULE_LOGGING, scope=("shop/**",), guard="Edit(shop/legacy/**)"))
        self.assertTrue(self.state()["rules"]["r1"]["guard"])
        new = item("Log with get_logger from shop/log.py, not logging.getLogger", scope=("shop/**",), replace="r1")
        # a guarded rule: only when the prompt names its id (main sets `named`), found in the landing review
        refused = self.add(new)[0]
        self.assertEqual((refused["ok"], refused["guarded"]), (False, "r1"))
        self.assertTrue(self.state()["rules"]["r1"]["guard"])
        r = self.add(dict(new, named=True))[0]
        self.assertTrue(r["ok"], r["reason"])
        self.assertEqual((r["id"], r["replaced"]), ("r2", "r1"))
        self.assertNotIn("nsit:r1 ", self.read(".claude/rules/nsit/shop.md").replace("-->", " "))
        self.assertIn("because: replaced by r2", self.read(store.RETIRED_MD))
        self.assertNotIn("r1", self.state()["rules"])
        self.assertIsNone(store.rule_for(self.root, "r1"))

    def test_replace_of_a_rule_that_is_not_kept_is_refused(self):
        r = self.add(item(RULE_LOGGING, replace="r9"))[0]
        self.assertFalse(r["ok"])
        self.assertEqual(r["reason"], "no kept rule r9 to replace")

    def test_replace_skips_the_rule_it_replaces_in_the_duplicate_check(self):
        self.add(item(RULE_LOGGING))
        r = self.add(item("Log through logging.getLogger(__name__) in the module; never print()", replace="r1"))[0]
        self.assertTrue(r["ok"], r["reason"])


class Tags(unittest.TestCase):
    def test_a_replace_tag_is_an_add_that_names_the_rule_it_replaces(self):
        for reply in (
            'Done.\n<nsit replace="r4" scope="shop/**">Use get_logger | why: request ids</nsit>',
            'Done.\n<nsit add replace="r4" scope="shop/**">Use get_logger | why: request ids</nsit>',
        ):
            with self.subTest(reply=reply):
                adds, _, rejects = tags.parse_all(reply)
                self.assertEqual(rejects, [])
                self.assertEqual(
                    (adds[0]["replace"], adds[0]["text"], adds[0]["scope"]), ("r4", "Use get_logger", ["shop/**"])
                )

    def test_an_add_replaces_nothing(self):
        adds, _, _ = tags.parse_all('<nsit add scope="*">Rule | why: x</nsit>')
        self.assertIsNone(adds[0]["replace"])

    def test_apart_names_a_rule(self):
        adds, _, _ = tags.parse_all('<nsit add scope="*" apart="r2">Rule | why: x</nsit>')
        self.assertEqual(adds[0]["apart"], "r2")
        _, _, rejects = tags.parse_all('<nsit add scope="*" apart="the other">Rule | why: x</nsit>')
        self.assertEqual(rejects[0]["reason"], 'apart needs the id of a kept rule, like apart="r4"')

    def test_a_replace_needs_a_rule_id(self):
        _, _, rejects = tags.parse_all('<nsit replace="the old one" scope="*">Rule | why: x</nsit>')
        self.assertEqual(rejects[0]["reason"], 'replace needs the id of a kept rule, like replace="r4"')

    def test_a_guard_tag_may_carry_a_check(self):
        _, guards_, rejects = tags.parse_all('Done.\n<nsit guard="r1" check="print(">Edit(shop/**)</nsit>')
        self.assertEqual(rejects, [])
        self.assertEqual(guards_, [{"id": "r1", "guard": "Edit(shop/**)", "check": "print("}])
        _, guards_, _ = tags.parse_all('<nsit guard="r1">Edit(shop/**)</nsit>')
        self.assertEqual(guards_, [{"id": "r1", "guard": "Edit(shop/**)", "check": None}])


class AddsText(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-check-")
        self.addCleanup(shutil.rmtree, self.root)
        os.mkdir(os.path.join(self.root, "shop"))
        self.file = os.path.join(self.root, "shop", "orders.py")
        with open(self.file, "w", encoding="utf-8") as f:
            f.write("def a():\n    print('one')\n    print('two')\n")

    def adds(self, tool, tool_input):
        return guards.adds_text(tool, dict(tool_input, file_path=self.file), self.root, "print(")

    def test_an_edit_that_adds_the_text(self):
        self.assertTrue(self.adds("Edit", {"old_string": "def a():", "new_string": "def a():\n    print('x')"}))

    def test_an_edit_that_keeps_or_removes_it(self):
        self.assertFalse(self.adds("Edit", {"old_string": "print('one')", "new_string": "log.info('one')"}))
        self.assertFalse(self.adds("Edit", {"old_string": "print('one')", "new_string": "print('uno')"}))
        self.assertFalse(self.adds("Edit", {"old_string": "def a():", "new_string": "def b():"}))

    def test_an_edit_on_every_match(self):
        edit = {"old_string": "pass", "new_string": "print(1)", "replace_all": True}
        with open(self.file, "a", encoding="utf-8") as f:
            f.write("    pass\n")
        self.assertTrue(self.adds("Edit", edit))

    def test_a_write(self):
        self.assertTrue(self.adds("Write", {"content": "print(1)\nprint(2)\nprint(3)\n"}))
        self.assertFalse(self.adds("Write", {"content": "print(1)\nprint(2)\n"}))
        self.assertTrue(
            guards.adds_text(
                "Write",
                {"file_path": os.path.join(self.root, "shop", "new.py"), "content": "print(1)"},
                self.root,
                "print(",
            )
        )

    def test_a_multi_edit(self):
        edits = [
            {"old_string": "def a():", "new_string": "def a():\n    x = 1"},
            {"old_string": "x = 1", "new_string": "print(x)"},
        ]
        self.assertTrue(self.adds("MultiEdit", {"edits": edits}))


class CheckGuard(Project):
    def test_a_check_is_kept_with_a_file_guard(self):
        self.add(item(RULE_LOGGING, scope=("shop/**",)))
        ok, message = store.set_guard(self.root, "r1", "Edit(shop/**)", check="print(")
        self.assertTrue(ok, message)
        self.assertEqual(store.guard_check(self.root, "r1"), "print(")

    def test_an_unusable_check_is_refused(self):
        self.add(item(RULE_LOGGING, scope=("shop/**",)))
        for guard, check in (
            ("Bash(npm *)", "print("),
            ("Edit(shop/**)", ""),
            ("Edit(shop/**)", "x" * 61),
            ("Edit(shop/**)", "a\nb"),
            ("Edit(shop/**)", "API_TOKEN=" + "Qx7" * 10),
        ):
            with self.subTest(guard=guard, check=check):
                ok, message = store.set_guard(self.root, "r1", guard, check=check)
                self.assertFalse(ok)
                self.assertIn("check", message)
        self.assertNotIn("guard", {k for k, v in self.state()["rules"]["r1"].items() if v})

    def test_a_check_must_name_what_the_rule_rules_out(self):
        # found in review: check="e" passed, and blocked nearly every edit in scope, which is the plain file guard
        # a rule said twice is refused
        self.add(item(RULE_LOGGING, scope=("shop/**",)))
        for check in ("e", "(", "log", "logging.getLogger("):
            with self.subTest(check=check):
                ok, message = store.set_guard(self.root, "r1", "Edit(shop/**)", check=check)
                self.assertFalse(ok)
                self.assertIn("text the rule rules out", message)
        self.assertTrue(store.set_guard(self.root, "r1", "Edit(shop/**)", check="print(")[0])

    def test_a_check_may_name_what_the_person_s_words_rule_out(self):
        # found in the fix check: a rule in positive words couldn't take check="print(" though the person said "no
        # print"
        rule = "Use logging.getLogger(__name__) in each module"
        self.add(dict(item(rule, scope=("shop/**",)), said="no print for logging, use getLogger"))
        self.assertFalse(store.set_guard(self.root, "r1", "Edit(shop/**)", check="getLogger(")[0])
        ok, message = store.set_guard(self.root, "r1", "Edit(shop/**)", check="print(")
        self.assertTrue(ok, message)

    def test_the_person_s_words_are_read_whoever_said_them(self):
        # the rebase onto the source-name unit: the source names the person ("Sam Lee, 2026-12-07"), not "you"
        rule = "Use logging.getLogger(__name__) in each module"
        said = "no print for logging, use getLogger"
        store.add(self.root, [dict(item(rule, scope=("shop/**",)), said=said)], TODAY, who="Lee, Sam")
        self.assertEqual(store.rule_for(self.root, "r1")["said"], said)
        self.assertTrue(store.set_guard(self.root, "r1", "Edit(shop/**)", check="print(")[0])


if __name__ == "__main__":
    unittest.main()
