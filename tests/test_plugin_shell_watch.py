"""A shell write into a guarded folder (job 6): what changed in the guarded folder is checked after the shell call and
Claude is told right then. The command text is never read for its targets: the guarded folders are listed before the
call and compared after it. Claude is told what changed and asked to undo only what it wrote by hand: a generated
file must not be deleted. A tag's `allow` is not read: it was dropped."""

from __future__ import annotations

import json
import os

import test_plugin_guards as tg
from nsit import shellwatch, store
from test_plugin_guards import WHY
from test_plugin_hooks import Base

RULE = "Never write files under prisma/migrations by hand: generate them with prisma migrate dev"
CORRECTION = "No, never write files under prisma/migrations by hand. " + WHY + "."
TAG = f'<nsit add scope="prisma/migrations/**" guard="Edit(prisma/migrations/**)">{RULE} | why: {WHY}</nsit>'
# the person names the tool that writes there ("prisma migrate dev also writes there"); a tag that still carries
# `allow` keeps none of it
ALLOW_PROMPT = CORRECTION + " prisma migrate dev also writes there and that one is fine."
ALLOW_TAG = (
    '<nsit add scope="prisma/migrations/**" guard="Edit(prisma/migrations/**)" allow="Bash(npx prisma migrate dev*)">'
    f"{RULE} | why: {WHY}</nsit>"
)


class ShellWatch(Base):
    def setUp(self):
        super().setUp()
        self.calls = 0

    def keep(self, tag=TAG, prompt=CORRECTION, **kw):
        self.prompt(prompt)
        return self.stop("Done.\n" + tag, **kw)

    def state(self):
        with open(os.path.join(self.project, store.STATE_FILE), encoding="utf-8") as f:
            return json.load(f)

    def migration(self, name="20261208_add_users/migration.sql", text="CREATE TABLE users (id int);\n"):
        path = os.path.join(self.project, "prisma", "migrations", *name.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def shell(self, command, change=None, event="PostToolUse", session="s1"):
        """A Bash call: its PreToolUse, then `change()` standing in for what the command did, then its PostToolUse
        (or PostToolUseFailure). Returns the post hook's (code, out, err)."""
        self.calls += 1
        use_id = f"toolu_{self.calls:04d}"
        payload = {
            "session_id": session,
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_use_id": use_id,
            "cwd": self.project,
            "permission_mode": "dontAsk",
        }
        code, out, _ = self.hook("PreToolUse", dict(payload, hook_event_name="PreToolUse"))
        self.assertEqual((code, out), (0, ""))
        if change:
            change()
        post = dict(payload, hook_event_name=event)
        if event == "PostToolUse":
            post["tool_response"] = {"stdout": "", "stderr": "", "interrupted": False}
        else:
            post["error"] = "Exit code 1"
        return self.hook(event, post)

    def told(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        self.assertTrue(out, "nothing was told")
        return json.loads(out)["hookSpecificOutput"]["additionalContext"]

    def test_a_file_made_with_mkdir_and_cat_is_told_right_then(self):
        # the folder is blocked, and the migration is made through the shell
        self.assertQuiet(self.keep())
        cmd = (
            "mkdir -p prisma/migrations/20261208_add_users && cat > prisma/migrations/20261208_add_users/migration.sql"
        )
        said = self.told(self.shell(cmd, self.migration))
        for part in ("r1", RULE, "prisma/migrations/20261208_add_users/migration.sql", "added"):
            self.assertIn(part, said)
        # no blind undo: only what Claude wrote by hand, and a generated file stays
        self.assertIn("If you wrote them yourself", said)
        self.assertIn("leave them", said)
        self.assertIn("shell write under r1", self.log())

    def test_a_shell_write_is_told_with_the_same_override_line_as_a_blocked_edit(self):
        # an append with echo, asked for and confirmed: the Edit tool refuses the same words until `nsit allow r1`,
        # so the message after a shell write holds the same line
        self.keep()
        path = self.migration("1_init/migration.sql")
        edit = {
            "session_id": "s1",
            "tool_name": "Edit",
            "tool_input": {"file_path": path, "old_string": "", "new_string": "-- more\n"},
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
        }
        _, out, _ = self.hook("PreToolUse", edit)
        denied = json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]

        def append():
            with open(path, "a", encoding="utf-8") as f:
                f.write("-- more\n")

        said = self.told(self.shell("echo '-- more' >> prisma/migrations/1_init/migration.sql", append))
        line = "If the person wants it anyway, they can type `nsit allow r1` to let one use through."
        self.assertTrue(denied.endswith(line))
        self.assertTrue(said.endswith(line))
        self.assertIn(WHY, said)  # the rule's why too, as in the deny
        # typed, the redone append goes through quietly, as the Edit would
        self.prompt("nsit allow r1", prompt_id="p2")
        self.assertQuiet(self.shell("echo '-- more' >> prisma/migrations/1_init/migration.sql", append))

    def test_changed_and_removed_files_are_told(self):
        self.keep()
        old = self.migration("1_init/migration.sql")
        gone = self.migration("2_users/migration.sql")

        def change():
            with open(old, "a", encoding="utf-8") as f:
                f.write("-- edited\n")
            os.remove(gone)

        said = self.told(self.shell("sh fix.sh", change))
        self.assertIn("changed `prisma/migrations/1_init/migration.sql`", said)
        # names are never written to disk before the call, so a removed file is counted, not named
        self.assertIn("removed 1 file", said)

    def test_the_listing_on_disk_holds_no_file_names(self):
        # a name the scrubber would change must not be written raw into the session's data folder
        self.keep()
        self.migration("1_init/migration.sql")
        payload = {
            "session_id": "s1",
            "tool_name": "Bash",
            "tool_input": {"command": "ls"},
            "tool_use_id": "toolu_look",
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
        }
        self.hook("PreToolUse", payload)
        sessions = os.path.join(self.data, "sessions")
        [name] = [n for n in os.listdir(sessions) if ".shell-" in n]
        with open(os.path.join(sessions, name), encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("migration.sql", text)  # the guard's own glob, kept in state.json already, is there
        self.assertNotIn("1_init", text)

    def test_a_write_that_keeps_size_and_resets_the_time_is_told(self):
        self.keep()
        path = self.migration("1_init/migration.sql", "aaaa\n")
        st = os.stat(path)

        def same_size():
            with open(path, "w", encoding="utf-8") as f:
                f.write("bbbb\n")
            os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))

        self.assertIn("changed", self.told(self.shell("cp -p x prisma/migrations/1_init/migration.sql", same_size)))

    def test_a_link_made_under_the_guard_is_told(self):
        self.keep()
        target = os.path.join(self.project, "elsewhere.sql")
        with open(target, "w", encoding="utf-8") as f:
            f.write("x\n")

        def link():
            os.makedirs(os.path.join(self.project, "prisma", "migrations"), exist_ok=True)
            os.symlink(target, os.path.join(self.project, "prisma", "migrations", "x.sql"))

        self.assertIn("added `prisma/migrations/x.sql`", self.told(self.shell("ln -s ../elsewhere.sql x", link)))

    def test_a_check_guard_is_not_watched(self):
        # a check guard (job 5) is broken only by an edit adding its text, which a listing can't see
        self.keep()
        state_path = os.path.join(self.project, store.STATE_FILE)
        state = self.state()
        state["rules"]["r1"]["check"] = "print("
        with open(state_path, "w", encoding="utf-8") as f:
            json.dump(state, f)
        self.assertQuiet(self.shell("black prisma", self.migration))

    def test_a_failed_command_that_still_wrote_is_told(self):
        self.keep()
        self.assertIn(
            "r1", self.told(self.shell("cat > prisma/migrations/x.sql; false", self.migration, "PostToolUseFailure"))
        )

    def test_a_call_that_changes_nothing_there_is_quiet(self):
        self.keep()
        self.migration("1_init/migration.sql")
        self.assertQuiet(self.shell("ls prisma/migrations"))
        outside = os.path.join(self.project, "prisma", "schema.prisma")

        def elsewhere():
            with open(outside, "w", encoding="utf-8") as f:
                f.write("model User {}\n")

        self.assertQuiet(self.shell("cat > prisma/schema.prisma", elsewhere))

    def test_a_tools_write_is_told_and_its_files_are_left(self):
        # `allow` was dropped, so prisma migrate dev's write is told too, and Claude is asked to leave generated files
        self.keep(ALLOW_TAG, ALLOW_PROMPT)
        self.assertNotIn("allow", self.state()["rules"]["r1"])
        said = self.told(self.shell("npx prisma migrate dev --name add_users", self.migration))
        self.assertIn("If a tool generated them (a migration or code generator), leave them", said)
        self.assertNotIn("allowed by", self.log())

    def test_nsit_allow_lets_one_shell_write_through_quietly(self):
        self.keep()
        self.prompt("nsit allow r1", prompt_id="p2")
        self.assertQuiet(self.shell("cat > prisma/migrations/x.sql", self.migration))
        self.assertNotIn("grants", json.dumps(self.state().get("grants") or {}).replace("{}", ""))
        self.assertIn("r1", self.told(self.shell("cat > prisma/migrations/y.sql", lambda: self.migration("y.sql"))))

    def test_a_shell_write_spends_grants_only_when_every_guard_it_breaks_has_one(self):
        self.keep()
        tag = (
            '<nsit add scope="prisma/**" guard="Edit(prisma/**)">Leave prisma/ alone: the data team owns it '
            "| why: they review every schema change</nsit>"
        )
        self.prompt("No, don't change anything under prisma/. The data team reviews every schema change.", "p2")
        self.stop("Done.\n" + tag, prompt_id="p2")
        self.assertEqual(self.state()["rules"]["r2"]["guard"], "Edit(prisma/**)")
        self.prompt("nsit allow r1", prompt_id="p3")
        said = self.told(self.shell("cat > prisma/migrations/x.sql", self.migration))
        self.assertIn("r2", said)
        self.assertIn("r1", said)  # its grant isn't spent, so its write is told too
        self.assertIn("r1", self.state().get("grants") or {})
        self.prompt("nsit allow r2", prompt_id="p4")
        self.assertQuiet(self.shell("cat > prisma/migrations/y.sql", lambda: self.migration("y.sql")))
        self.assertEqual(self.state().get("grants") or {}, {})

    def test_no_path_guard_means_no_listing(self):
        self.assertQuiet(self.shell("cat > prisma/migrations/x.sql", self.migration))
        sessions = os.path.join(self.data, "sessions")
        self.assertEqual([n for n in os.listdir(sessions) if ".shell-" in n] if os.path.isdir(sessions) else [], [])

    def test_a_listing_left_by_a_call_that_never_finished_is_removed_next_turn(self):
        self.keep()
        payload = {
            "session_id": "s1",
            "tool_name": "Bash",
            "tool_input": {"command": "cat > prisma/migrations/x.sql"},
            "tool_use_id": "toolu_denied",
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
        }
        self.hook("PreToolUse", payload)
        sessions = os.path.join(self.data, "sessions")
        self.assertEqual(len([n for n in os.listdir(sessions) if ".shell-" in n]), 1)
        self.prompt("next", prompt_id="p3")
        self.assertEqual([n for n in os.listdir(sessions) if ".shell-" in n], [])


class Listing(tg.Project):
    def test_the_listing_reads_only_the_guarded_files(self):
        self.touch("prisma/migrations/1/migration.sql")
        self.touch("prisma/schema.prisma")
        listing, complete = shellwatch.listing(self.root, ["prisma/migrations/**"], 5.0)
        self.assertTrue(complete)
        self.assertEqual(sorted(listing), ["prisma/migrations/1/migration.sql"])

    def test_a_glob_with_no_folder_walks_the_project(self):
        self.touch("db/a.sql")
        self.touch("b.sql")
        self.touch("c.py")
        listing, complete = shellwatch.listing(self.root, ["**/*.sql"], 5.0)
        self.assertTrue(complete)
        self.assertEqual(sorted(listing), ["b.sql", "db/a.sql"])

    def test_a_glob_with_no_folder_hides_no_other_guards_folder(self):
        # `**/*.sql` must not drop every other base: the project walk skips `.claude/`
        self.touch("db/a.sql")
        self.touch(".claude/settings.json")
        listing, complete = shellwatch.listing(self.root, ["**/*.sql", ".claude/settings.json/**"], 5.0)
        self.assertTrue(complete)
        self.assertEqual(len(listing), 2)

    def test_a_guarded_folder_or_file_that_is_a_link_is_read_through_it(self):
        # listing the link alone would hide every write through it
        self.touch("shared/migrations/1/m.sql")
        os.makedirs(self.path("prisma"))
        os.symlink(self.path("shared/migrations"), self.path("prisma/migrations"))
        before, _ = shellwatch.listing(self.root, ["prisma/migrations/**"], 5.0)
        self.touch("shared/migrations/2/m.sql")
        after, complete = shellwatch.listing(self.root, ["prisma/migrations/**"], 5.0)
        self.assertTrue(complete)
        g = "prisma/migrations/**"
        self.assertEqual(shellwatch.changes(shellwatch.digests(before, g), after, g)[0], ["prisma/migrations/2/m.sql"])
        self.touch("dotfiles/settings.json")
        os.makedirs(self.path(".claude"))
        os.symlink(self.path("dotfiles/settings.json"), self.path(".claude/settings.json"))
        g = ".claude/settings.json/**"
        before, _ = shellwatch.listing(self.root, [g], 5.0)
        with open(self.path("dotfiles/settings.json"), "a", encoding="utf-8") as f:
            f.write("more\n")
        after, _ = shellwatch.listing(self.root, [g], 5.0)
        self.assertEqual(shellwatch.changes(shellwatch.digests(before, g), after, g)[1], [".claude/settings.json"])

    def test_a_brace_guard_walks_each_of_its_folders(self):
        # `{.github/workflows,.claude}/**` has no single folder; read as none, `.claude` would be skipped
        self.touch(".claude/settings.json")
        self.touch(".github/workflows/ci.yml")
        self.touch("src/app.py")
        listing, complete = shellwatch.listing(self.root, ["{.github/workflows,.claude}/**"], 5.0)
        self.assertTrue(complete)
        self.assertEqual(sorted(listing), [".claude/settings.json", ".github/workflows/ci.yml"])

    def test_a_skipped_folder_the_guard_names_is_walked(self):
        # a plain walk of the project for `**/node_modules/**` would skip node_modules
        self.touch("node_modules/x/a.js")
        self.touch("web/node_modules/y/b.js")
        self.touch("src/app.js")
        listing, complete = shellwatch.listing(self.root, ["**/node_modules/**"], 5.0)
        self.assertTrue(complete)
        self.assertEqual(sorted(listing), ["node_modules/x/a.js", "web/node_modules/y/b.js"])

    def test_a_walk_out_of_time_is_incomplete(self):
        self.touch("prisma/migrations/1/migration.sql")
        _, complete = shellwatch.listing(self.root, ["prisma/migrations/**"], 0.0)
        self.assertFalse(complete)
