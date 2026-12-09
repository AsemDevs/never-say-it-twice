"""A shell write into a guarded folder (job 6). A plain write that names the folder is refused before the call
(shellwrite), and a read never is. Whatever else changed in the guarded folder is checked after the shell call and
Claude is told right then: the guarded folders are listed before the call and compared after it. Claude is told what
changed and asked to undo only what it wrote by hand: a generated file must not be deleted. A tag's `allow` is not
read: it was dropped."""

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
        # the folder is blocked, and the migration is made through the shell, inside an `sh -c` the check before the
        # call doesn't read (test_a_plain_shell_write_that_names_the_folder_is_refused_before_the_call)
        self.assertQuiet(self.keep())
        cmd = (
            "sh -c 'mkdir -p prisma/migrations/20261208_add_users && "
            "cat > prisma/migrations/20261208_add_users/migration.sql'"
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

        command = "sh -c \"echo '-- more' >> prisma/migrations/1_init/migration.sql\""
        said = self.told(self.shell(command, append))
        line = "If the person wants it anyway, they can type `nsit allow r1` to let one use through."
        self.assertTrue(denied.endswith(line))
        self.assertTrue(said.endswith(line))
        self.assertIn(WHY, said)  # the rule's why too, as in the deny
        # typed, the redone append goes through quietly, as the Edit would
        self.prompt("nsit allow r1", prompt_id="p2")
        self.assertQuiet(self.shell(command, append))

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

        self.assertIn("changed", self.told(self.shell("sh restore.sh", same_size)))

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
        self.assertIn("r1", self.told(self.shell("sh gen.sh; false", self.migration, "PostToolUseFailure")))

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
        self.assertQuiet(self.shell("sh gen.sh", self.migration))
        self.assertNotIn("grants", json.dumps(self.state().get("grants") or {}).replace("{}", ""))
        self.assertIn("r1", self.told(self.shell("sh gen.sh", lambda: self.migration("y.sql"))))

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
        # a write the check before the call can't read (a script), so the check after it is the one that tells
        said = self.told(self.shell("sh gen.sh", self.migration))
        self.assertIn("r2", said)
        self.assertIn("r1", said)  # its grant isn't spent, so its write is told too
        self.assertIn("r1", self.state().get("grants") or {})
        self.prompt("nsit allow r2", prompt_id="p4")
        self.assertQuiet(self.shell("sh gen.sh", lambda: self.migration("y.sql")))
        self.assertEqual(self.state().get("grants") or {}, {})
        # a plain write is refused before the call by the same rule: all or none, and a call that went through on
        # every grant isn't told after it
        self.prompt("nsit allow r1", prompt_id="p5")
        reason = self.refused(self.pre("cat > prisma/migrations/z.sql <<'EOF'\nx\nEOF", use_id="toolu_z1"))
        self.assertIn("rule r2", reason)
        self.assertIn("r1", self.state().get("grants") or {})
        self.prompt("nsit allow r2", prompt_id="p6")
        self.assertQuiet(self.shell("cat > prisma/migrations/z.sql <<'EOF'\nx\nEOF", lambda: self.migration("z.sql")))
        self.assertEqual(self.state().get("grants") or {}, {})

    def test_no_path_guard_means_no_listing(self):
        self.assertQuiet(self.shell("cat > prisma/migrations/x.sql", self.migration))
        sessions = os.path.join(self.data, "sessions")
        self.assertEqual([n for n in os.listdir(sessions) if ".shell-" in n] if os.path.isdir(sessions) else [], [])

    def pre(self, command, cwd=None, use_id="toolu_pre"):
        """A Bash call's PreToolUse alone: (code, out, err)."""
        payload = {
            "session_id": "s1",
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_use_id": use_id,
            "cwd": cwd or self.project,
            "hook_event_name": "PreToolUse",
            "permission_mode": "dontAsk",
        }
        return self.hook("PreToolUse", payload)

    def refused(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        self.assertTrue(out, "the call went through")
        d = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(d["permissionDecision"], "deny")
        return d["permissionDecisionReason"]

    def test_a_plain_shell_write_that_names_the_folder_is_refused_before_the_call(self):
        # the person, 8 Dec: Claude went around Edit(prisma/migrations/**) with mkdir and cat > in the shell, and was
        # told only after the file existed. A plain write that names the guarded folder is refused before the call
        self.keep()
        self.migration("1_init/migration.sql")
        for command in (
            "mkdir -p prisma/migrations/20261208_add_users",
            "mkdir -p prisma/migrations/20261208_add_users && cat > prisma/migrations/20261208_add_users/migration.sql",
            "cat > prisma/migrations/2_users/migration.sql <<'EOF'\nCREATE TABLE users (id int);\nEOF",
            "mkdir -p prisma/migrations/2_users\ncat > prisma/migrations/2_users/migration.sql << EOF\nx\nEOF",
            "echo '-- more' >> prisma/migrations/1_init/migration.sql",
            "printf x > ./prisma/migrations/a.sql",
            f"cat x > {self.project}/prisma/migrations/a.sql",
            'echo "$SQL" > prisma/migrations/a.sql',
            "cat > prisma/migrations/$NAME/migration.sql <<EOF\nx\nEOF",
            "touch prisma/migrations/1_init/migration.sql",
            "rm -rf prisma/migrations/1_init",
            "rm -rf prisma/migrations",
            "mv prisma/migrations/1_init /tmp/old",
            "cp /tmp/m.sql prisma/migrations/1_init/migration.sql",
            "cp -t prisma/migrations/1_init /tmp/m.sql",
            "ln -s /tmp/m.sql prisma/migrations/a.sql",
            "tee prisma/migrations/a.sql < /tmp/m.sql",
            "cat /tmp/m.sql | tee -a prisma/migrations/1_init/migration.sql",
            "sed -i '' 's/int/bigint/' prisma/migrations/1_init/migration.sql",
            "git checkout -- prisma/migrations/1_init/migration.sql",
            "find prisma/migrations -name '*.sql' -delete",
            "find prisma/migrations -name '*.sql' -exec rm {} +",
            "ls prisma/migrations | xargs rm",
            "rm prisma/migrations/{1_init,2_users}/migration.sql",
            "npm run build && echo x > prisma/migrations/a.sql",
            # review, round 1: the forms next to the reads that now go through
            "git clean -f prisma/migrations",
            "git clean -fd prisma/migrations",
            "git rm prisma/migrations/1_init/migration.sql",
            "git restore prisma/migrations/1_init/migration.sql",
            "git restore --staged --worktree prisma/migrations/1_init/migration.sql",
            "cp -t prisma/migrations/1_init /tmp/m.sql",
            "perl -pi -e 's/int/bigint/' prisma/migrations/1_init/migration.sql",
            "sed -Ei 's/int/bigint/' prisma/migrations/1_init/migration.sql",
            "touch -r /tmp/x prisma/migrations/1_init/migration.sql",
            "ls /tmp/new | xargs -I{} touch prisma/migrations/{}",
            "xargs " * 1200 + "rm prisma/migrations/1_init/migration.sql",
        ):
            with self.subTest(command=command):
                reason = self.refused(self.pre(command))
                for part in ("r1", RULE, "`nsit allow r1`"):
                    self.assertIn(part, reason)
        # from a subfolder, a relative path is read from there
        sub = os.path.join(self.project, "prisma")
        self.refused(self.pre("touch migrations/x.sql", cwd=sub))

    def test_a_read_of_the_guarded_folder_is_never_refused(self):
        self.keep()
        self.migration("1_init/migration.sql")
        for command in (
            "ls prisma/migrations",
            "cat prisma/migrations/1_init/migration.sql",
            "cat prisma/migrations/1_init/migration.sql > /tmp/copy.sql",
            "cp prisma/migrations/1_init/migration.sql /tmp/",
            "cp -r prisma/migrations backup/",
            "grep -rn 'a > b' prisma/migrations",
            'grep "$PAT" prisma/migrations/*/migration.sql',
            "rg CREATE prisma/migrations",
            "sed -n 1p prisma/migrations/1_init/migration.sql",
            "diff prisma/migrations/1_init/migration.sql /tmp/x.sql",
            "wc -l prisma/migrations/*/migration.sql",
            "git diff -- prisma/migrations",
            "git add prisma/migrations && git commit -m 'rm prisma/migrations/x'",
            "ls prisma/migrations 2>/dev/null | wc -l",
            "find prisma/migrations -name '*.sql'",
            "find prisma/migrations -name '*.sql' -exec cat {} +",
            "tar czf /tmp/m.tgz prisma/migrations",
            "echo prisma/migrations/x > /tmp/list.txt",
            "cat <<'EOF' > /tmp/notes.txt\nrm -rf prisma/migrations\nEOF",
            "npx prisma migrate dev --name add_users",
            "touch prisma/schema.prisma",
            "mkdir -p prisma/seed",
            "rm -rf prisma/migrations-old",
            "cd /tmp && touch prisma/migrations/x.sql",
            # review, round 1: a dry run, the index only, an option's value, a reference file, xargs' own target
            "git clean -n prisma/migrations",
            "git clean --dry-run -d prisma/migrations",
            "git clean -nd prisma/migrations",
            "git rm --cached prisma/migrations/1_init/migration.sql",
            "git restore --staged prisma/migrations/1_init/migration.sql",
            "git restore -S prisma/migrations/1_init/migration.sql",
            "cp -t /tmp/backup prisma/migrations/1_init/migration.sql",
            "perl -Mwarnings -ne 'print' prisma/migrations/1_init/migration.sql",
            "sed -ne 's/i/x/p' prisma/migrations/1_init/migration.sql",
            "touch -r prisma/migrations/1_init/migration.sql /tmp/x",
            "ls prisma/migrations | xargs -I{} touch /tmp/seen/{}",
            (
                "BODY=$(cat <<'EOF'\nSteps:\n1) add the migration\n\n> prisma/migrations/2024_x/migration.sql holds"
                ' it\nEOF\n)\ngh pr create --body "$BODY"'
            ),
        ):
            with self.subTest(command=command):
                self.assertQuiet(self.pre(command))

    def test_round_2_a_branch_an_options_value_or_a_wrapper_is_read_as_the_shell_and_git_do(self):
        # slice 3's landing review, 8 Dec: `git checkout` read every word as a path, so a branch named like the
        # folder, or `main` from inside it, was refused; `rsync -t` and `cp -rt` were misread; `if` and `sudo -u` hid
        # a write
        self.keep()
        self.migration("1_init/migration.sql")
        inside = os.path.join(self.project, "prisma", "migrations")
        for command, cwd in (
            ("git checkout -b prisma/migrations/add-users", None),
            ("git checkout -B prisma/migrations/add-users origin/main", None),
            ("git checkout --orphan prisma/migrations/fresh", None),
            ("git checkout prisma/migrations/add-users", None),
            ("git checkout main", inside),
            ("git checkout -", inside),
            ("git restore --source prisma/migrations/old README.md", None),
            ("rsync -t prisma/migrations/1_init/migration.sql /tmp/b/", None),
            ("cp -rt /tmp/backup prisma/migrations/1_init", None),
            ("if grep -q users prisma/migrations/1_init/migration.sql; then echo yes; fi", None),
            ("sudo -u deploy cat prisma/migrations/1_init/migration.sql", None),
        ):
            with self.subTest(command=command, cwd=cwd):
                self.assertQuiet(self.pre(command, cwd=cwd))
        for command in (
            "git checkout -- prisma/migrations/1_init/migration.sql",
            "git checkout HEAD~1 -- prisma/migrations/1_init/migration.sql",
            "git checkout prisma/migrations/1_init/migration.sql",
            "git checkout HEAD~1 prisma/migrations/1_init",
            "git restore --source HEAD~1 prisma/migrations/1_init/migration.sql",
            "rsync -t -r /tmp/b/ prisma/migrations/",
            "cp -rt prisma/migrations/1_init /tmp/m.sql",
            "if rm -rf prisma/migrations/1_init; then echo gone; fi",
            "while rm prisma/migrations/1_init/migration.sql; do :; done",
            "until touch prisma/migrations/x.sql; do :; done",
            "sudo -u deploy rm prisma/migrations/1_init/migration.sql",
            "nice -n 5 rm prisma/migrations/1_init/migration.sql",
        ):
            with self.subTest(command=command):
                self.refused(self.pre(command))

    def test_round_3_checkout_reads_paths_after_its_first_word_and_globs(self):
        # the round 2 fix check, 8 Dec: `git checkout` without `--` took a word as a path only when it was on disk, so
        # a glob, or a file the commit holds but the folder doesn't, went through. Every word after the first plain
        # one is a path, and a word holding a glob is one (a branch name can't hold `*`, `?`, `[` or `{`)
        self.keep()
        self.migration("1_init/migration.sql")
        inside = os.path.join(self.project, "prisma", "migrations")
        for command in (
            "git checkout prisma/migrations/*/migration.sql",
            "git checkout 'prisma/migrations/*.sql'",
            "git checkout prisma/migrations/{1_init,2_users}/migration.sql",
            "git checkout prisma/migrations/1_init/migration.sq?",
            "git checkout HEAD prisma/migrations/2_users/migration.sql",
            "git checkout HEAD~1 prisma/migrations/2_users",
            "git checkout main README.md prisma/migrations/gone.sql",
        ):
            with self.subTest(command=command):
                self.refused(self.pre(command))
        for command, cwd in (
            ("git checkout prisma/migrations/add-users", None),
            ("git checkout -b prisma/migrations/add-users origin/main", None),
            ("git checkout main", inside),
            ("git checkout main", None),
            ("git checkout HEAD~1 README.md", None),
        ):
            with self.subTest(command=command, cwd=cwd):
                self.assertQuiet(self.pre(command, cwd=cwd))

    def test_round_3_clean_skips_the_value_of_its_exclude_option(self):
        # the round 2 fix check, 8 Dec: `git clean -e <pattern>` read the pattern as a path to clean, so keeping the
        # guarded folder out of a clean was refused
        self.keep()
        self.migration("1_init/migration.sql")
        for command in (
            "git clean -fdx -e prisma/migrations",
            "git clean -fd --exclude prisma/migrations/1_init",
            "git clean -fdx -e 'prisma/migrations/*' build",
            "git clean -fdx --exclude=prisma/migrations",
        ):
            with self.subTest(command=command):
                self.assertQuiet(self.pre(command))
        for command in (
            "git clean -f -e '*.tmp' prisma/migrations",
            "git clean -fd --exclude build prisma/migrations/1_init",
        ):
            with self.subTest(command=command):
                self.refused(self.pre(command))

    def test_nsit_allow_lets_one_refused_shell_write_through_and_it_is_not_told(self):
        self.keep()
        command = "cat > prisma/migrations/x.sql <<'EOF'\nx\nEOF"
        self.refused(self.pre(command))
        self.prompt("nsit allow r1", prompt_id="p2")
        # allowed before the call, its write is not told after it, and no second grant is looked for
        self.assertQuiet(self.shell(command, self.migration))
        self.assertIn("r1", self.refused(self.pre(command, use_id="toolu_again")))

    def test_a_listing_left_by_a_call_that_never_finished_is_removed_next_turn(self):
        self.keep()
        payload = {
            "session_id": "s1",
            "tool_name": "Bash",
            "tool_input": {"command": "sh gen.sh"},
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
