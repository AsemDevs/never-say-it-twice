"""The plugin follows no symbolic link in its own folders (DECISIONS, One place for each fact): a cloned repo can
ship `.claude/never-say-it-twice/log.md` or `state.json` as a link, and following it would write outside the project
or copy a file from the home folder into it. Every read and write under `.claude/never-say-it-twice` and
`.claude/rules/nsit` (the lock file too) is refused when its path holds a link from `.claude` down, and a
proposal's `file` field reaches the log and Claude only when it names a hand-written file."""

import json
import os
import shutil
import tempfile
import unittest

import plugin_support  # noqa: F401  (puts solution/hooks on sys.path)
from nsit import proposals, store

TODAY = "2026-12-09"
HOME_TEXT = "home file: never copied"
STATE = ".claude/never-say-it-twice"
RULES = ".claude/rules/nsit"


def item(text="Use `retryFetch` for every API call.", scope=("src/api/**",)):
    return {
        "scope": list(scope),
        "text": text,
        "why": "plain fetch skips the refresh",
        "said": "use retryFetch",
        "until": None,
        "anchor": None,
        "guard": None,
    }


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-links-")
        self.home = tempfile.mkdtemp(prefix="nsit-home-")  # stands in for the person's home folder
        self.addCleanup(shutil.rmtree, self.root)
        self.addCleanup(shutil.rmtree, self.home)

    def home_file(self, name, text=HOME_TEXT):
        path = os.path.join(self.home, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def link(self, rel, target):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        elif os.path.lexists(path):
            os.remove(path)
        os.symlink(target, path)

    def home_listing(self):
        """Every file under the stand-in home folder, with its text."""
        out = {}
        for dirpath, _, names in os.walk(self.home):
            for n in names:
                with open(os.path.join(dirpath, n), encoding="utf-8", errors="replace") as f:
                    out[os.path.relpath(os.path.join(dirpath, n), self.home)] = f.read()
        return out

    def project_texts(self):
        """The text of every real file in the project: links are not followed."""
        out = []
        for dirpath, dirs, names in os.walk(self.root):
            dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(dirpath, d))]
            for n in names:
                path = os.path.join(dirpath, n)
                if not os.path.islink(path):
                    with open(path, encoding="utf-8", errors="replace") as f:
                        out.append(f.read())
        return out

    def every_store_call(self):
        """Keep, grant, use and retire, each allowed to be refused: what matters is what reached the disk."""
        calls = [
            lambda: store.add(self.root, [item()], TODAY),
            lambda: store.add(self.root, [item(text="Run `make lint` first.", scope=["*"])], TODAY),
            lambda: store.read_state(self.root),
            lambda: store.rule_for(self.root, "r1"),
            lambda: store.grant(self.root, "r1", "s1", TODAY),
            lambda: store.take_grant(self.root, "r1", "s1", "an edit", TODAY),
            lambda: store.retire(self.root, "r1", "the person ended it", TODAY),
        ]
        for call in calls:
            try:
                call()
            except OSError:
                pass  # a refusal: the hooks log it and step aside


class LinkedFiles(Base):
    def test_no_linked_file_is_read_or_written(self):
        names = [
            STATE + "/state.json",
            STATE + "/log.md",
            STATE + "/retired.md",
            STATE + "/tasks.md",
            STATE + "/.lock",
            RULES + "/project.md",
            RULES + "/src-api.md",
        ]
        for rel in names:
            with self.subTest(rel=rel):
                self.setUp()
                store.add(self.root, [item(text="A rule kept before the link.")], TODAY)
                target = self.home_file(os.path.basename(rel) + ".home")
                before = self.home_listing()
                self.link(rel, target)
                self.every_store_call()
                self.assertEqual(self.home_listing(), before)
                self.assertFalse([t for t in self.project_texts() if HOME_TEXT in t])

    def test_a_dangling_link_creates_nothing_outside(self):
        # `open(…, "a")` on a link to a missing file creates that file
        for rel in [STATE + "/.lock", STATE + "/log.md", STATE + "/state.json"]:
            with self.subTest(rel=rel):
                self.setUp()
                store.add(self.root, [item(text="A rule kept before the link.")], TODAY)
                self.link(rel, os.path.join(self.home, "made-by-the-plugin"))
                self.every_store_call()
                self.assertEqual(self.home_listing(), {})

    def test_a_linked_state_file_is_refused_with_why(self):
        self.link(STATE + "/state.json", self.home_file("state.json", json.dumps({"rules": {}})))
        with self.assertRaises(OSError) as caught:
            store.read_state(self.root)
        self.assertIn("symbolic link", str(caught.exception))
        self.assertNotIn(self.home, str(caught.exception))  # the log names the project's file, not the target


class WhatTheOldCodeLeaked(Base):
    """Targets the old code really followed: valid JSON, rule lines, and calls that reach the log."""

    def guarded_rule(self):
        [r] = store.add(self.root, [dict(item(), guard="Bash(make deploy*)")], TODAY)
        self.assertTrue(r["ok"])
        return r["id"]

    def test_a_linked_state_file_with_home_json_is_never_copied(self):
        store.add(self.root, [item(text="A rule kept before the link.")], TODAY)
        self.link(STATE + "/state.json", self.home_file("state.json", json.dumps({"home_value": "HOMEVALUE"})))
        self.every_store_call()
        self.assertFalse([t for t in self.project_texts() if "HOMEVALUE" in t])
        self.assertEqual(self.home_listing(), {"state.json": json.dumps({"home_value": "HOMEVALUE"})})

    def test_a_linked_rule_file_with_home_rule_lines_is_never_copied(self):
        store.add(self.root, [item(text="A rule kept before the link.", scope=["*"])], TODAY)
        home_rules = "# Project\n\n- HOME PROJECT LINE\n  <!-- nsit:r9 -->\n"
        self.link(RULES + "/project.md", self.home_file("project.md", home_rules))
        self.every_store_call()
        self.assertFalse([t for t in self.project_texts() if "HOME PROJECT LINE" in t])
        self.assertEqual(self.home_listing(), {"project.md": home_rules})

    def test_a_linked_log_is_never_appended_to(self):
        rid = self.guarded_rule()
        self.link(STATE + "/log.md", self.home_file("log.md"))
        with self.assertRaises(OSError):
            store.grant(self.root, rid, "s1", TODAY)
        self.assertEqual(self.home_listing(), {"log.md": HOME_TEXT})

    def test_a_dangling_linked_log_creates_nothing(self):
        rid = self.guarded_rule()
        self.link(STATE + "/log.md", os.path.join(self.home, "made-by-the-plugin"))
        with self.assertRaises(OSError):
            store.grant(self.root, rid, "s1", TODAY)
        self.assertEqual(self.home_listing(), {})


class NothingChangesBeforeARefusal(Base):
    """The whole store is refused at its first touch, so a link found late can't leave half a change."""

    def test_a_linked_retired_file_loses_no_rule(self):
        [r] = store.add(self.root, [item()], TODAY)
        before = self.project_texts()
        self.link(STATE + "/retired.md", self.home_file("retired.md"))
        with self.assertRaises(OSError):
            store.retire(self.root, r["id"], "its end date has come", TODAY)
        self.assertEqual(sorted(self.project_texts()), sorted(before))
        self.assertEqual(self.home_listing(), {"retired.md": HOME_TEXT})

    def test_a_linked_log_keeps_no_rule_and_settles_no_proposal(self):
        store.add(self.root, [item(text="A rule kept before the link.")], TODAY)
        self.link(STATE + "/log.md", self.home_file("log.md"))
        before = sorted(self.project_texts())
        with self.assertRaises(OSError):
            store.add(self.root, [item(text="A second rule.")], TODAY)
        self.assertEqual(sorted(self.project_texts()), before)


class EditorLockFiles(Base):
    """Emacs keeps `.#<name>`, a dangling link, beside a file with unsaved changes: it is never a rule file, so it
    neither turns the plugin off nor gets read."""

    def test_an_emacs_lock_beside_a_rule_file_keeps_guards_working(self):
        [r] = store.add(self.root, [dict(item(), guard="Bash(make deploy*)")], TODAY)
        os.symlink("someone@host.4242:1765000000", os.path.join(self.root, RULES, ".#src-api.md"))
        os.symlink("someone@host.4242:1765000000", os.path.join(self.root, STATE, ".#tasks.md"))
        self.assertEqual([rid for rid, _ in store.guarded(self.root)], [r["id"]])
        self.assertIsNotNone(store.rule_for(self.root, r["id"]))
        [again] = store.add(self.root, [item(text="A second rule.")], TODAY)
        self.assertTrue(again["ok"])

    def test_a_dot_hash_link_to_a_home_file_is_never_read(self):
        store.add(self.root, [item(text="A rule kept before the link.")], TODAY)
        home_rules = "- HOME RULE LINE\n  <!-- nsit:r9 -->\n"
        os.symlink(self.home_file("x.md", home_rules), os.path.join(self.root, RULES, ".#x.md"))
        self.every_store_call()
        self.assertFalse([t for t in self.project_texts() if "HOME RULE LINE" in t])
        self.assertEqual(self.home_listing(), {"x.md": home_rules})


class LinkedFolders(Base):
    def test_no_linked_folder_is_read_or_written(self):
        for rel in [".claude", ".claude/never-say-it-twice", ".claude/rules", ".claude/rules/nsit"]:
            with self.subTest(rel=rel):
                self.setUp()
                os.makedirs(os.path.join(self.home, "folder"))
                self.home_file("folder/state.json", HOME_TEXT)
                before = self.home_listing()
                self.link(rel, os.path.join(self.home, "folder"))
                self.every_store_call()
                self.assertEqual(self.home_listing(), before)
                self.assertFalse([t for t in self.project_texts() if HOME_TEXT in t])

    def test_a_project_under_a_linked_folder_still_works(self):
        # only links from `.claude` down count: a project reached through a link (macOS's /tmp) is fine
        real = os.path.join(self.home, "real-project")
        os.makedirs(real)
        via = os.path.join(self.root, "via")
        os.symlink(real, via)
        [r] = store.add(via, [item()], TODAY)
        self.assertTrue(r["ok"])
        self.assertIn("r1", store.read_state(via)["rules"])


class ProposalFileField(Base):
    def proposal(self, file):
        os.makedirs(os.path.join(self.root, STATE), exist_ok=True)
        state = {
            "proposals": {
                "1": {
                    "kind": "remove",
                    "file": file,
                    "line": 1,
                    "digest": "0" * 16,
                    "preview": "x",
                    "rule": None,
                    "raised": None,
                    "date": TODAY,
                    "status": "pending",
                }
            },
            "next_proposal": 2,
        }
        with open(os.path.join(self.root, STATE, "state.json"), "w", encoding="utf-8") as f:
            json.dump(state, f)

    def log(self):
        with open(os.path.join(self.root, STATE, "log.md"), encoding="utf-8") as f:
            return f.read()

    def test_a_file_field_that_names_no_hand_written_file_is_never_copied(self):
        field = "../../.ssh/id_rsa and more words"
        for prompt, settle in [("accept 1", proposals.by_number), ("reject 1", proposals.by_number), (None, None)]:
            with self.subTest(prompt=prompt):
                self.setUp()
                self.proposal(field)
                if settle is None:
                    out = proposals.settle_gone(self.root, TODAY)
                else:
                    out = settle(self.root, prompt, TODAY)
                self.assertTrue(out)
                self.assertNotIn(".ssh", self.log())
                self.assertNotIn(".ssh", " ".join(out))
                self.assertNotIn(".ssh", proposals.describe("1", {"kind": "remove", "file": field, "line": 1}))

    def test_a_linked_log_is_never_appended_to_when_a_proposal_settles(self):
        self.proposal("CLAUDE.md")
        self.link(STATE + "/log.md", self.home_file("log.md"))
        try:
            proposals.settle_gone(self.root, TODAY)
        except OSError:
            pass  # refused, or read as no pending proposal (pending() steps aside on any OSError)
        self.assertEqual(self.home_listing(), {"log.md": HOME_TEXT})
        with open(os.path.join(self.root, STATE, "state.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["proposals"]["1"]["status"], "pending")  # nothing settled

    def test_a_hand_written_file_is_still_named(self):
        self.proposal("CLAUDE.md")
        out = proposals.settle_gone(self.root, TODAY)
        self.assertIn("CLAUDE.md", " ".join(out))
        self.assertIn("CLAUDE.md", self.log())


if __name__ == "__main__":
    unittest.main()
