"""A state.json that can't be read is moved aside, rebuilt from the rule files as far as they show it, logged in
log.md, and told once at the next session start (the person's call, 9 Dec: "a broken state.json is moved aside and
every guard, end and anchor is lost without a word, though the readme says it is rebuilt; log it, say it at the
next start, and make the readme true").

What the rule files show, and so what is rebuilt: each rule's id, file and scope, the end its line shows
(`· until: …`), and a task rule's cue words and moment. What only state.json held, and so is lost: guards,
anchors, one-use grants, pending proposals, the stale lines found and a branch's proof commits."""

import os

import plugin_support as ps  # noqa: F401  (puts the plugin on the import path)
from nsit import store
from test_plugin_ending import Base2

GUARDED = "Don't run make deploy here, ever: it ships to production."


class StateRebuild(Base2):
    def setUp(self):
        super().setUp()
        self.keep(extra=' until="date:2099-01-01" anchor="shop/config.py::LEGACY_ORDER_ROUTES = True"')
        self.prompt(GUARDED, prompt_id="p2")
        rule = "Never run make deploy | why: it ships to production"
        self.stop(f'Done.\n<nsit add scope="*" guard="Bash(make deploy*)">{rule}</nsit>', prompt_id="p2")
        self.prompt("When you write an export, use exporting.write_rows().", prompt_id="p3")
        task = '<nsit add task="export, csv">Write exports with exporting.write_rows() | why: one format</nsit>'
        self.stop("Done.\n" + task, prompt_id="p3")
        before = self.state()["rules"]
        self.assertEqual(before["r1"]["until"], "date:2099-01-01")
        self.assertTrue(before["r1"]["anchor"])
        self.assertTrue(before["r2"]["guard"])
        self.assertEqual(before["r3"]["task"], ["export", "csv"])

    def corrupt(self):
        with open(os.path.join(self.project, store.STATE_FILE), "w", encoding="utf-8") as f:
            f.write("{not json")

    def context(self, result):
        code, out, _ = result  # SessionStart's context is plain text on stdout
        self.assertEqual(code, 0)
        return out

    def log_md(self):
        path = os.path.join(self.project, store.LOG_MD)
        if not os.path.isfile(path):
            return ""
        with open(path, encoding="utf-8") as f:
            return f.read()

    def test_the_next_start_rebuilds_what_the_rule_files_show(self):
        self.corrupt()
        self.start()
        self.assertTrue(os.path.isfile(os.path.join(self.project, store.STATE_FILE + ".broken")))
        rules = self.state()["rules"]
        self.assertEqual(sorted(rules), ["r1", "r2", "r3"])
        self.assertEqual(rules["r1"]["scope"], ["shop/**"])
        self.assertEqual(rules["r1"]["until"], "date:2099-01-01")
        self.assertEqual(rules["r3"]["task"], ["export", "csv"])
        # only state.json held these
        self.assertIsNone(rules["r1"]["anchor"])
        self.assertIsNone(rules["r2"]["guard"])

    def test_it_is_logged_and_told_once_at_the_next_start(self):
        self.corrupt()
        told = self.context(self.start())
        self.assertIn("state.json could not be read", told)
        self.assertIn("state.json.broken", told)
        self.assertIn("guard", told)
        self.assertIn("anchor", told)
        self.assertIn("still in their rule files", told)
        self.assertIn("state.json was unreadable", self.log_md())
        self.assertNotIn("state.json could not be read", self.context(self.start("s3")))

    def test_a_save_that_sets_it_aside_is_logged_and_told_at_the_next_start(self):
        self.corrupt()
        self.keep(rule="Order ids are strings", prompt_id="p4", prompt="Order ids are strings here, never ints.")
        self.assertIn("state.json was unreadable", self.log_md())
        rules = self.state()["rules"]
        self.assertIn("r1", rules)  # the earlier rules are rebuilt, not dropped
        self.assertIn("r4", rules)
        self.assertIn("state.json could not be read", self.context(self.start()))
