"""A folder rule kept wider than the session's work gets one ask.

In job 3, the user's remark can name one part of a folder, the session change files only in that subfolder, and
Claude keep the rule for the whole parent folder, which also covers sibling folders the remark never named. The
sign the Stop hook can read: the scope's fixed folder holds every file the session changed only inside its
subfolders, and has other subfolders the session didn't touch."""

import json
import os

import plugin_support  # noqa: F401  (import path)
from test_plugin_hooks import Base

CORRECTION = "No, in payments always round amounts with money.round_cents(), because the bank rejects fractions."
RULE = "Round amounts with money.round_cents() | why: the bank rejects fractions"


def tag(scope, extra=""):
    return f'<nsit add scope="{scope}"{extra}>{RULE}</nsit>'


class WideScope(Base):
    def setUp(self):
        super().setUp()
        for rel in ("app/payments/charge.py", "app/reports/summary.py", "app/admin/users.py", "app/util.py"):
            path = os.path.join(self.project, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write("x = 1\n")

    def edit(self, rel, session="s1", tool="Edit"):
        payload = {
            "session_id": session,
            "prompt_id": "p1",
            "tool_name": tool,
            "tool_input": {"file_path": os.path.join(self.project, rel), "old_string": "x", "new_string": "y"},
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
            "permission_mode": "dontAsk",
        }
        self.assertQuiet(self.hook("PreToolUse", payload))

    def block(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        return json.loads(out)["reason"] if out.strip() else None

    def keep(self, scope, *edited, extra=""):
        for rel in edited:
            self.edit(rel)
        self.prompt(CORRECTION)
        return self.block(self.stop("Done.\n\n" + tag(scope, extra)))

    def live(self):
        state = json.loads(self.rules()[".claude/never-say-it-twice/state.json"])
        return {rid: r for rid, r in state["rules"].items() if not r.get("retired")}

    def test_a_parent_folder_scope_over_work_in_one_subfolder_gets_one_ask(self):
        reason = self.keep("app/**", "app/payments/charge.py")
        self.assertIsNotNone(reason)
        self.assertIn("rule r1 was kept for `app/**`", reason)
        self.assertIn("`app/payments/`", reason)
        self.assertIn("`app/admin/`, `app/reports/`", reason)
        self.assertIn('<nsit replace="r1" scope="app/payments/**">', reason)
        self.assertIn("scope wider than this session's work; asked once (r1)", self.log())
        # the stop after the block is never blocked again for it
        self.assertIsNone(self.block(self.stop("Done.\n\n" + tag("app/**"), stop_hook_active=True)))

    def test_the_answer_narrows_the_rule_kept_this_turn(self):
        self.keep("app/**", "app/payments/charge.py")
        answer = f'<nsit replace="r1" scope="app/payments/**">{RULE}</nsit>'
        self.block(self.stop("Done.\n\n" + answer, stop_hook_active=True))
        (entry,) = self.live().values()
        self.assertEqual(entry["scope"], ["app/payments/**"])

    def test_the_ask_offers_the_task_form_for_a_kind_of_work(self):
        # Job 3 scope b: Claude can answer "a kind of work, not a folder" and still keep the folder rule when the ask
        # offers only a narrower folder or the whole one, so the ask offers the task form too
        reason = self.keep("app/**", "app/payments/charge.py")
        self.assertIn('<nsit replace="r1" task="', reason)
        self.assertIn("kind of work", reason)
        task_at, all_at = reason.index('task="'), reason.index("meant for all of `app/`")
        self.assertLess(task_at, all_at)  # offered before keeping the whole folder

    def test_a_task_answer_turns_the_rule_kept_this_turn_into_a_task_rule(self):
        self.keep("app/**", "app/payments/charge.py")
        answer = f'<nsit replace="r1" task="charges, refunds, invoices">{RULE}</nsit>'
        self.assertIsNone(self.block(self.stop("Done.\n\n" + answer, stop_hook_active=True)))
        (entry,) = self.live().values()
        self.assertEqual(entry["task"], ["charges", "refunds", "invoices"])
        self.assertIn(entry["file"], self.rules())

    def test_two_touched_subfolders_are_both_named(self):
        reason = self.keep("app/**", "app/payments/charge.py", "app/reports/summary.py")
        self.assertIn('scope="app/payments/**, app/reports/**"', reason)
        self.assertIn("`app/admin/`", reason)

    def test_no_ask_when_the_scope_is_the_folder_that_changed(self):
        self.assertIsNone(self.keep("app/payments/**", "app/payments/charge.py"))

    def test_no_ask_when_a_changed_file_sits_in_the_scope_folder_itself(self):
        self.assertIsNone(self.keep("app/**", "app/payments/charge.py", "app/util.py"))

    def test_no_ask_when_every_subfolder_was_touched(self):
        edited = ("app/payments/charge.py", "app/reports/summary.py", "app/admin/users.py")
        self.assertIsNone(self.keep("app/**", *edited))

    def test_no_ask_when_a_changed_file_is_outside_the_scope(self):
        os.makedirs(os.path.join(self.project, "lib"))
        self.assertIsNone(self.keep("app/**", "app/payments/charge.py", "lib/x.py"))

    def test_no_ask_for_a_rule_that_applies_everywhere_or_to_one_path(self):
        for scope in ("*", "**", "app/payments/charge.py"):
            with self.subTest(scope=scope):
                self.setUp()
                reason = self.keep(scope, "app/payments/charge.py")
                if scope.endswith(".py"):  # one path the words never named is kept for its folder and told instead
                    self.assertTrue(reason is None or "also covers" not in reason)
                else:
                    self.assertIsNone(reason)

    def test_no_ask_for_a_task_rule(self):
        self.assertIsNone(self.keep("*", "app/payments/charge.py", extra=' task="payment"'))

    def test_no_ask_when_the_session_changed_nothing(self):
        self.assertIsNone(self.keep("app/**"))

    def test_only_this_sessions_changes_count(self):
        self.edit("app/payments/charge.py", session="other")
        self.assertIsNone(self.keep("app/**"))

    def test_files_under_dot_claude_are_not_the_work(self):
        reason = self.keep("app/**", "app/payments/charge.py", ".claude/notes.md")
        self.assertIn("`app/payments/`", reason)

    def test_a_folder_name_the_scrubber_would_change_is_never_shown(self):
        odd = "ghp_" + "a" * 36
        os.makedirs(os.path.join(self.project, "app", odd))
        reason = self.keep("app/**", "app/payments/charge.py")
        self.assertNotIn(odd, reason or "")
        self.assertNotIn(odd, self.log())

    def test_the_end_ask_alone_goes_out_for_a_rule_that_gets_both(self):
        """Two replace asks for one rule in one block: answering both would lose one of them silently."""
        lasting = CORRECTION + " That holds until the bank migration ships."
        self.edit("app/payments/charge.py")
        self.prompt(lasting)
        reason = self.block(self.stop("Done.\n\n" + tag("app/**")))
        self.assertIn("rule r1 was kept with no until or anchor", reason)
        self.assertNotIn("rule r1 was kept for `app/**`", reason)

    def test_a_fixed_folder_two_levels_deep_is_asked_about(self):
        """Checking the whole base as one folder name would mean `src/books/**` never fires."""
        for rel in ("src/books/sales/x.py", "src/books/reports/y.py"):
            os.makedirs(os.path.dirname(os.path.join(self.project, rel)), exist_ok=True)
            with open(os.path.join(self.project, rel), "w", encoding="utf-8") as f:
                f.write("x = 1\n")
        reason = self.keep("src/books/**", "src/books/sales/x.py")
        self.assertIn('<nsit replace="r1" scope="src/books/sales/**">', reason)
        self.assertIn("`src/books/reports/`", reason)

    def test_only_a_whole_folder_glob_is_asked_about(self):
        """A glob with more after the wildcard, offered as folder/**, would lose that part."""
        for scope in ("app/**/*.py", "app/*/handlers/**", "app/*"):
            with self.subTest(scope=scope):
                self.setUp()
                self.assertIsNone(self.keep(scope, "app/payments/charge.py"))

    def test_no_ask_for_a_rule_with_an_end_or_an_anchor(self):
        """A replace takes its end only from the new tag, so the answer would drop it."""
        for extra in (' until="the bank migration ships"', ' anchor="app/util.py::x = 1"'):
            with self.subTest(extra=extra):
                self.setUp()
                self.assertIsNone(self.keep("app/**", "app/payments/charge.py", extra=extra))

    def test_an_end_or_anchor_left_off_as_the_rule_is_kept_still_gets_the_ask(self):
        # judged on what was kept: with its past end or missing anchor left off, the rule is a plain folder rule
        for extra in (' until="date:2020-01-01"', ' anchor="app/util.py::NOT_THERE = 1"'):
            with self.subTest(extra=extra):
                self.setUp()
                reason = self.keep("app/**", "app/payments/charge.py", extra=extra)
                self.assertIsNotNone(reason)
                self.assertIn("rule r1 was kept for `app/**`", reason)
                (entry,) = self.live().values()
                self.assertIsNone(entry.get("until"))
                self.assertIsNone(entry.get("anchor"))

    def test_no_ask_for_a_guarded_rule(self):
        """A replace keeps the old guard as it was, so a narrowed rule would still block wide."""
        self.edit("app/payments/charge.py")
        self.prompt("Don't edit the generated files in app, because they're rebuilt on deploy.")
        guarded = tag("app/**", ' guard="Edit(app/**/generated/**)"')
        reason = self.block(self.stop("Done.\n\n" + guarded))
        self.assertNotIn("was kept for `app/**`", reason or "")

    def test_no_ask_for_a_rule_with_several_globs(self):
        """A narrowed scope would drop the other globs."""
        os.makedirs(os.path.join(self.project, "lib"))
        self.assertIsNone(self.keep("app/**, lib/**", "app/payments/charge.py"))

    def test_a_path_the_scrubber_would_change_is_never_kept_and_stops_the_ask(self):
        odd = "app/payments/ghp_" + "b" * 36 + ".py"
        self.assertIsNone(self.keep("app/**", "app/payments/charge.py", odd))
        with open(os.path.join(self.data, "sessions", "s1" + ".touched.json"), encoding="utf-8") as f:
            self.assertNotIn("ghp_", f.read())

    def test_a_full_list_is_never_taken_as_the_whole_work(self):
        """After the cap, a later file outside the subfolder must still stop the ask."""
        os.makedirs(os.path.join(self.data, "sessions"), exist_ok=True)
        full = [f"app/payments/f{i}.py" for i in range(500)]
        with open(os.path.join(self.data, "sessions", "s1.touched.json"), "w", encoding="utf-8") as f:
            json.dump(full, f)
        os.makedirs(os.path.join(self.project, "lib"))
        self.assertIsNone(self.keep("app/**", "lib/x.py"))
