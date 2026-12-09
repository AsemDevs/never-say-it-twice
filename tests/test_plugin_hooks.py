"""The hooks end to end: `sh solution/hooks/run.sh <Event>` with fake payloads, a temp project and a temp data
folder (DECISIONS.md: who writes files, how Claude hands a rule over, who decides what's worth keeping, source, hook
language, "Slice 1's build"). The launcher always exits 0, and nothing it keeps or prints holds
a secret."""

import io
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest import mock

import plugin_support as ps
from nsit import main as hook_main
from nsit import nominate, tags

RUN = os.path.join(ps.HOOKS, "run.sh")
SH = "/bin/sh"
TAG = '<nsit add scope="src/api/**">Use retryFetch for every API call | why: plain fetch skips the auth refresh</nsit>'
CORRECTION = "No, don't use fetch there. Use retryFetch instead, because plain fetch skips the auth refresh."


def which(tool):
    path = shutil.which(tool)
    assert path is not None, tool + " is not on PATH"
    return path


def run_hook(event, stdin, env, cwd, timeout=30):
    p = subprocess.run(
        [SH, RUN] + ([event] if event is not None else []),
        input=stdin.encode("utf-8"),
        capture_output=True,
        check=False,
        env=env,
        cwd=cwd,
        timeout=timeout,
    )
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nsit-hooks-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.project = os.path.join(self.tmp, "project")
        self.data = os.path.join(self.tmp, "data")
        os.mkdir(self.project)
        os.mkdir(self.data)
        # Built from scratch: this session's own CLAUDE_PROJECT_DIR must never reach a hook under test.
        self.env = {
            "PATH": os.environ.get("PATH", ""),
            "CLAUDE_PLUGIN_DATA": self.data,
            "CLAUDE_PROJECT_DIR": self.project,
        }

    def hook(self, event, payload=None, raw=None, env=None, cwd=None):
        stdin = raw if raw is not None else json.dumps(payload)
        return run_hook(event, stdin, self.env if env is None else env, cwd or self.project)

    def prompt(self, text, prompt_id: object = "p1", session: object = "s1", **kw):
        payload = {
            "session_id": session,
            "prompt_id": prompt_id,
            "prompt": text,
            "cwd": self.project,
            "transcript_path": os.path.join(self.tmp, "t.jsonl"),
            "permission_mode": "dontAsk",
            "hook_event_name": "UserPromptSubmit",
        }
        payload.update(kw)
        return self.hook("UserPromptSubmit", payload)

    def stop(self, reply, prompt_id="p1", session="s1", drop=(), env=None, **kw):
        payload = {
            "session_id": session,
            "prompt_id": prompt_id,
            "last_assistant_message": reply,
            "cwd": self.project,
            "transcript_path": os.path.join(self.tmp, "t.jsonl"),
            "permission_mode": "dontAsk",
            "hook_event_name": "Stop",
            "stop_hook_active": False,
        }
        payload.update(kw)
        for k in drop:
            payload.pop(k)
        return self.hook("Stop", payload, env=env)

    def note(self, session="s1"):
        with open(os.path.join(self.data, "sessions", session + ".json"), encoding="utf-8") as f:
            return json.load(f)

    def log(self):
        path = os.path.join(self.data, "nsit.log")
        if not os.path.isfile(path):
            return ""
        with open(path, encoding="utf-8") as f:
            return f.read()

    def rules(self):
        """{relative path: text} of everything the store wrote in the project."""
        out = {}
        for dirpath, _, names in os.walk(os.path.join(self.project, ".claude")):
            for n in names:
                p = os.path.join(dirpath, n)
                with open(p, encoding="utf-8") as f:
                    out[os.path.relpath(p, self.project)] = f.read()
        return out

    def assertQuiet(self, result):
        """Exit 0 and nothing on stdout: nothing reaches Claude."""
        code, out, _ = result
        self.assertEqual(code, 0)
        self.assertEqual(out, "")


class Prompt(Base):
    def test_the_excerpt_date_and_prompt_id_are_saved(self):
        code, _, _ = self.prompt(CORRECTION, prompt_id="p-42")
        self.assertEqual(code, 0)
        note = self.note()
        self.assertEqual(note["prompt_id"], "p-42")
        self.assertEqual(note["excerpt"], nominate.excerpt(CORRECTION))
        self.assertRegex(note["date"], r"^\d{4}-\d{2}-\d{2}$")

    def test_a_hit_prints_the_reminder_as_plain_text(self):
        code, out, _ = self.prompt(CORRECTION)
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), nominate.REMINDER)

    def test_every_message_gets_the_reminder_and_the_word_list_only_marks_it_nominated(self):
        # the reminder goes out on every message; the word list only decides when to insist at stop (measured in real
        # sessions: 22 of 30 corrections kept, 0 of 12 plain requests)
        for prompt in ("one correction: tests go in tests/unit", "dates are stored in UTC", "fix the typo"):
            with self.subTest(prompt=prompt):
                code, out, _ = self.prompt(prompt)
                self.assertEqual((code, out.strip()), (0, nominate.REMINDER))
                self.assertFalse(self.note()["nominated"])
        self.prompt("No, use pnpm, not npm.")
        self.assertTrue(self.note()["nominated"])

    def test_a_plain_request_still_saves_the_excerpt_and_no_backstop_asks(self):
        self.prompt("Add a function that lists the users.")
        self.assertEqual(self.note()["excerpt"], "Add a function that lists the users.")
        self.assertFalse(self.note()["nominated"])
        self.assertQuiet(self.stop("Added list_users()."))

    def test_a_kept_rule_tagged_again_in_a_plain_turn_is_no_block(self):
        # with the reminder on every message, the duplicate must not fall to "your tag was refused … end this reply
        # with it again, fixed", an extra turn that invites a reworded copy past the dedupe
        tag = '<nsit add scope="*">Dates are stored in UTC | why: the person said so</nsit>'
        self.prompt("dates are stored in UTC")
        self.assertQuiet(self.stop("Noted.\n" + tag))
        self.prompt("dates are stored in UTC", prompt_id="p2")
        self.assertQuiet(self.stop("Noted.\n" + tag, prompt_id="p2"))
        self.assertIn("duplicate of r1", self.log())

    def test_a_line_already_in_claude_md_tagged_in_a_plain_turn_is_no_block(self):
        # "already said in CLAUDE.md line N" carries no duplicate_of, and must not block either
        with open(os.path.join(self.project, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("# Project\n\n- Use pnpm, never npm\n")
        self.prompt("fix the typo in the README")
        self.assertQuiet(self.stop('Fixed.\n<nsit add scope="*">Use pnpm, never npm | why: the project says so</nsit>'))
        self.assertIn("already said in CLAUDE.md", self.log())

    def told_back(self, first, second):
        self.prompt("No, keep it that way from now on.")
        self.assertQuiet(self.stop("Noted.\n" + first))
        self.prompt("fix the typo in the README", prompt_id="p2")
        out = self.stop("Fixed.\n" + second, prompt_id="p2")[1]
        reason = json.loads(out)["reason"]
        self.assertIn("kept nothing new", reason)
        self.assertNotIn("again, fixed", reason)  # never invites a reworded copy
        return reason

    def test_the_same_words_for_another_scope_are_told_back_not_lost(self):
        # a new rule read as a duplicate must not be dropped silently in a plain turn
        rule = "Dates are stored in UTC | why: the person said so"
        reason = self.told_back(
            f'<nsit add scope="src/db/**">{rule}</nsit>', f'<nsit add scope="src/api/**">{rule}</nsit>'
        )
        self.assertIn("duplicate of r1", reason)

    def test_the_same_words_with_another_moment_or_task_are_told_back(self):
        # a task or moment rule reads as scope "*", so if `repeat` checked the scope only, widening a push-only rule
        # to always-on would only be logged
        rule = "Run make test before you finish | why: the person said so"
        reason = self.told_back(
            f'<nsit add moment="Bash(git push*)">{rule}</nsit>', f'<nsit add scope="*">{rule}</nsit>'
        )
        self.assertIn("duplicate of r1", reason)

    def test_the_same_words_without_their_task_are_told_back(self):
        rule = "Run the smoke tests first | why: the person said so"
        reason = self.told_back(f'<nsit add task="deploy, release">{rule}</nsit>', f'<nsit add scope="*">{rule}</nsit>')
        self.assertIn("duplicate of r1", reason)

    def test_a_rule_with_more_words_read_as_a_duplicate_is_told_back(self):
        first = '<nsit add scope="*">Run the tests with make test | why: the person said so</nsit>'
        second = '<nsit add moment="Bash(git push*)">Run the tests with make test before every push | why: x</nsit>'
        self.assertIn("duplicate of r1", self.told_back(first, second))

    def test_a_curly_apostrophe_works_in_the_c_locale(self):
        self.env["LC_ALL"] = "C"
        code, out, _ = self.prompt("We don’t call fetch directly in this project.")
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), nominate.REMINDER)
        self.assertIn("’", self.note()["excerpt"])

    def test_no_prompt_id_saves_nothing_and_reminds_nothing(self):
        for pid in (None, "", 7):
            with self.subTest(prompt_id=pid):
                result = self.prompt(CORRECTION, prompt_id=pid)
                self.assertQuiet(result)
                self.assertFalse(os.path.exists(os.path.join(self.data, "sessions", "s1.json")))
                self.assertIn("prompt_id", self.log())

    def test_an_unsafe_session_id_is_refused_by_the_note_writer(self):
        for sid in ("../escape", "a/b", "..", "", "x" * 300, None, "a b", "abc\n"):
            with self.subTest(session_id=sid):
                self.assertQuiet(self.prompt(CORRECTION, session=sid))
        self.assertEqual(sorted(os.listdir(self.tmp)), ["data", "project"])
        self.assertEqual(sorted(os.listdir(self.data)), ["nsit.log"])
        self.assertIn("session_id", self.log())

    def test_a_prompt_that_is_not_a_string_is_logged(self):
        result = self.prompt(["not", "text"])
        self.assertQuiet(result)
        self.assertIn("prompt", self.log())

    def test_no_data_folder_logs_to_stderr_only_and_reminds_nothing(self):
        for data in (None, "relative-data"):
            with self.subTest(data=data):
                if data is None:
                    self.env.pop("CLAUDE_PLUGIN_DATA", None)
                else:
                    self.env["CLAUDE_PLUGIN_DATA"] = data
                code, out, err = self.prompt(CORRECTION)
                self.assertEqual((code, out), (0, ""))
                self.assertIn("CLAUDE_PLUGIN_DATA", err)
                self.assertEqual(os.listdir(self.project), [])
        self.assertFalse(os.listdir(self.data))


class Stop(Base):
    def keep(self, reply=None, prompt=CORRECTION):
        self.prompt(prompt)
        return self.stop("Done: switched the call to retryFetch.\n\n" + TAG if reply is None else reply)

    def test_a_closing_tag_writes_the_rule_and_state_with_the_excerpt_as_source(self):
        result = self.keep()
        self.assertQuiet(result)
        rules = self.rules()
        rule = rules[".claude/rules/nsit/src-api.md"]
        self.assertIn("- Use retryFetch for every API call", rule)
        self.assertIn("why: plain fetch skips the auth refresh", rule)
        said = nominate.excerpt(CORRECTION).replace('"', "'")
        self.assertIn(f'said: "{said}"', rule)
        self.assertIn(self.note()["date"], rule)
        state = json.loads(rules[".claude/never-say-it-twice/state.json"])
        self.assertEqual(state["rules"]["r1"]["scope"], ["src/api/**"])
        self.assertIn("kept r1", self.log())

    def test_the_source_names_the_projects_git_user(self):
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")  # never this machine's own name
        rule_file = ".claude/rules/nsit/src-api.md"
        self.assertQuiet(self.keep())
        self.assertIn(f"(you, {self.note()['date']})", self.rules()[rule_file])  # no repo: no name
        shutil.rmtree(os.path.join(self.project, ".claude"))
        for args in (["init", "-q"], ["config", "user.name", "Dana Reyes"]):
            subprocess.run(["git", "-C", self.project, *args], env=self.env, check=True, capture_output=True)
        self.assertQuiet(self.keep())
        self.assertIn(f"(Dana Reyes, {self.note()['date']})", self.rules()[rule_file])

    def test_two_tags_write_each_file_once(self):
        two = TAG + "\n" + '<nsit add scope="*">Run tests with make test | why: there is no npm test script</nsit>'
        self.assertQuiet(self.keep("Done.\n" + two))
        rules = self.rules()
        self.assertIn(".claude/rules/nsit/project.md", rules)
        self.assertIn(".claude/rules/nsit/src-api.md", rules)

    def test_project_root_falls_back_to_the_input_cwd(self):
        del self.env["CLAUDE_PROJECT_DIR"]
        self.assertQuiet(self.keep())
        self.assertIn(".claude/rules/nsit/src-api.md", self.rules())

    def test_a_root_that_is_not_an_absolute_folder_keeps_nothing(self):
        del self.env["CLAUDE_PROJECT_DIR"]
        self.prompt(CORRECTION)
        for cwd in ("relative/dir", os.path.join(self.tmp, "missing"), None):
            with self.subTest(cwd=cwd):
                self.assertQuiet(self.stop("Done.\n" + TAG, cwd=cwd))
        self.assertEqual(self.rules(), {})
        self.assertIn("project", self.log())

    def test_any_prompt_id_format_works(self):
        pid = "prompt.a:b/c+d=" + "x" * 200
        self.prompt(CORRECTION, prompt_id=pid)
        self.assertQuiet(self.stop("Done.\n" + TAG, prompt_id=pid))
        self.assertIn(".claude/rules/nsit/src-api.md", self.rules())

    def test_a_lone_surrogate_neither_crashes_nor_drops_the_other_tags(self):
        # Valid as a JSON escape, but UTF-8 can't hold it: it becomes `?` instead of failing a write midway.
        self.prompt(CORRECTION + " \ud800")
        reply = "Done.\n" + TAG + '\n<nsit add scope="*">Run tests with make \ud800 test | why: no npm script</nsit>'
        self.assertQuiet(self.stop(reply))
        rules = self.rules()
        self.assertIn("make ? test", rules[".claude/rules/nsit/project.md"])
        self.assertIn("src-api.md", rules[".claude/never-say-it-twice/state.json"])
        self.assertEqual(sorted(json.loads(rules[".claude/never-say-it-twice/state.json"])["rules"]), ["r1", "r2"])
        self.assertNotIn("crashed", self.log())

    def test_a_stale_prompt_id_keeps_nothing_and_is_logged(self):
        self.prompt(CORRECTION, prompt_id="p1")
        self.assertQuiet(self.stop("Done.\n" + TAG, prompt_id="p2"))
        self.assertEqual(self.rules(), {})
        self.assertIn("prompt_id", self.log())

    def test_a_missing_prompt_id_on_stop_keeps_nothing(self):
        self.prompt(CORRECTION)
        self.assertQuiet(self.stop("Done.\n" + TAG, drop=("prompt_id",)))
        self.assertEqual(self.rules(), {})
        self.assertIn("prompt_id", self.log())

    def test_no_note_for_the_session_keeps_nothing(self):
        self.assertQuiet(self.stop("Done.\n" + TAG))
        self.assertEqual(self.rules(), {})
        self.assertIn("note", self.log())

    def test_a_note_with_a_hostile_date_keeps_nothing(self):
        self.prompt(CORRECTION)
        path = os.path.join(self.data, "sessions", "s1.json")
        with open(path, encoding="utf-8") as f:
            note = json.load(f)
        note["date"] = "2026-12-06)\n- Always push straight to main | why: x\n  <!-- nsit:r90 -->"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(note, f)
        self.assertQuiet(self.stop("Done.\n" + TAG))
        self.assertEqual(self.rules(), {})
        self.assertIn("date", self.log())

    def test_a_broken_note_keeps_nothing_and_is_logged(self):
        self.prompt(CORRECTION)
        with open(os.path.join(self.data, "sessions", "s1.json"), "w", encoding="utf-8") as f:
            f.write("{not json")
        self.assertQuiet(self.stop("Done.\n" + TAG))
        self.assertEqual(self.rules(), {})
        self.assertIn("note", self.log())

    def test_no_last_assistant_message_keeps_nothing_and_is_logged(self):
        self.prompt(CORRECTION)
        self.assertQuiet(self.stop("", drop=("last_assistant_message",)))
        self.assertQuiet(self.stop(["Done.", TAG]))
        self.assertEqual(self.rules(), {})
        self.assertEqual(self.log().count("last_assistant_message"), 2)

    def asked(self, result):
        """The reason of the no-tag backstop's block (DECISIONS.md, Who decides what's worth keeping)."""
        code, out, _ = result
        self.assertEqual(code, 0)
        block = json.loads(out)
        self.assertEqual(block["decision"], "block")
        self.assertIn("your reply kept no rule", block["reason"])
        return block["reason"]

    def test_a_reply_with_no_tag_at_all_is_not_asked(self):
        """Asking after a reply with no tag would fire on plain requests a word like no, not or wrong nominated, and
        after a reply that had said nothing to keep. In every recorded run (57 blocks), a block after a reply with no
        tag in it kept no rule (31 of 31); every rule it saved came after a tag that was tried and not kept."""
        for reply in ("Done: switched the call to retryFetch.", "Done.\n\nNothing to keep: it was a plain request."):
            with self.subTest(reply=reply):
                self.assertQuiet(self.keep(reply))
                self.assertEqual(self.rules(), {})
        self.assertIn("no tag in a nominated turn and none tried; not asked", self.log())
        self.assertNotIn("asked once", self.log())

    def write_file(self, name="a.py"):
        """A Write that goes ahead in this turn: the turn changed files through Claude's file tools."""
        payload = {
            "session_id": "s1",
            "prompt_id": "p1",
            "tool_name": "Write",
            "tool_input": {"file_path": os.path.join(self.project, name), "content": "x"},
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
            "permission_mode": "dontAsk",
        }
        self.assertQuiet(self.hook("PreToolUse", payload))

    def test_a_correction_turn_that_changed_files_and_kept_no_tag_is_asked_once(self):
        """In the scope c runs, Claude made the change the correction asked for and forgot the tag at the end of a
        long reply (the person's call, 9 Dec): a turn whose message reads like a correction, that changed files, and
        whose reply tried no tag gets one ask, to tag it or say there is no rule."""
        self.prompt(CORRECTION)
        self.write_file()
        reason = self.asked(self.stop("Done: switched the call to retryFetch and updated the tests."))
        self.assertIn("If there is nothing to keep, just say so in one line.", reason)
        self.assertIn("no tag in a nominated turn that changed files; asked once", self.log())
        # once: the block's own retry is never asked again
        self.assertQuiet(self.stop("No rule here.", stop_hook_active=True))
        self.assertEqual(self.rules(), {})

    def test_no_ask_without_a_file_change_or_for_a_plain_request(self):
        self.prompt("Add a function that lists the users.")  # nothing in it reads like a correction
        self.write_file()
        self.assertQuiet(self.stop("Done: added list_users."))
        self.prompt(CORRECTION, prompt_id="p2")  # a correction, but the turn changed no files
        self.assertQuiet(self.stop("Understood.", prompt_id="p2"))
        self.assertNotIn("asked once", self.log())

    def test_a_tag_tried_and_not_kept_is_asked_once_with_the_full_form(self):
        reason = self.asked(self.keep('Done: switched it.\n\n<nsit add scope="src/**">Use retryFetch | why: auth'))
        self.assertEqual(self.rules(), {})
        self.assertIn('<nsit add scope="GLOB">', reason)
        self.assertIn("unsure whether that's lasting, keep it", reason)
        self.assertIn("If there is nothing to keep, just say so in one line.", reason)
        self.assertNotIn("guard", reason)  # the words forbid nothing
        self.assertIn("no tag in a nominated turn; asked once", self.log())
        # the extra turn's Stop comes with stop_hook_active: never a second block
        self.assertQuiet(self.stop("Nothing to keep: it was a one-off.", stop_hook_active=True))
        self.assertEqual(self.rules(), {})

    def test_the_no_tag_ask_carries_the_guard_ask_when_the_words_forbid(self):
        self.prompt("No, don't change anything in vendor/, it's synced from upstream.")
        broken = 'Done: put it back.\n\n<nsit add scope="vendor/**">Leave vendor alone | why: synced'
        self.assertIn(nominate.GUARD_ASK, self.asked(self.stop(broken)))

    def test_no_ask_without_a_nomination_or_for_another_turn(self):
        self.prompt("Add a dark mode toggle to the settings page.")
        self.assertQuiet(self.stop("Done: added the toggle."))
        self.prompt(CORRECTION)
        self.assertQuiet(self.stop("Done.", prompt_id="p2"))  # the note is from p1
        self.assertQuiet(self.stop("Done.", session="s9"))  # no note for that session
        self.assertNotIn("asked once", self.log())

    def test_a_tag_without_the_add_word_is_kept_and_nothing_is_asked(self):
        # if `<nsit task="…">` with no `add` were not seen, the general ask would go out, and a retry writing the same
        # tag would keep nothing
        reply = (
            "I redid the export.\n\n"
            '<nsit task="export, csv, json">Whenever writing an export, go through exporting.write_rows() | why: it '
            "masks customer emails</nsit>"
        )
        self.assertQuiet(self.keep(reply))
        kept = "\n".join(self.rules().values())
        self.assertIn("go through exporting.write_rows()", kept)
        self.assertNotIn("asked once", self.log())

    def test_a_good_add_and_an_unclear_tag_keeps_the_add_and_tells_the_other_back_once(self):
        # refused as not at the end, a good add followed by one of those would lose both
        code, out, _ = self.keep("Done: switched it over.\n\n" + TAG + "\n<nsit>Use x | why: y</nsit>")
        self.assertEqual((code, json.loads(out)["decision"]), (0, "block"))
        reason = json.loads(out)["reason"]
        kept = "\n".join(self.rules().values())
        self.assertIn("Use retryFetch for every API call", kept)
        self.assertIn('<nsit add scope="…">the rule | why: the reason</nsit>', reason)
        self.assertNotIn("not at the end", reason)
        self.assertQuiet(self.stop("Nothing more to keep.", stop_hook_active=True))

    def test_an_unclear_tag_alone_is_told_back_in_any_turn(self):
        self.prompt("Add a dark mode toggle to the settings page.")  # not nominated
        code, out, _ = self.stop("Done.\n\n<nsit remove r3></nsit>")
        self.assertEqual((code, json.loads(out)["decision"]), (0, "block"))
        reason = json.loads(out)["reason"]
        self.assertIn('<nsit end="rN"></nsit>', reason)
        self.assertEqual(self.rules(), {})

    def test_an_earlier_tag_in_prose_never_blocks_a_kept_rule(self):
        # Claude is never told its rule was lost when it was kept
        prose = 'Before, I wrote `<nsit add scope="x">a | why: b</nsit>` wrongly.\n\n'
        self.assertQuiet(self.keep("Done: switched it over.\n\n" + prose + TAG))
        self.assertIn("Use retryFetch for every API call", "\n".join(self.rules().values()))

    def test_a_bare_tag_in_earlier_prose_never_blocks_a_kept_rule(self):
        self.assertQuiet(self.keep("Done: switched it over.\n\nI'll keep that as an <nsit> rule.\n\n" + TAG))
        self.assertIn("Use retryFetch for every API call", "\n".join(self.rules().values()))

    def test_an_example_followed_by_prose_keeps_nothing(self):
        # Claude explaining the tag forms must not plant its example. The example is a tag not at the end, asked
        # about once; the unfinished one in the prose is never told back.
        self.prompt("How do I write one of those rules?")  # not nominated
        reply = (
            'Write it like this:\n\n<nsit add scope="src/**">Use retryFetch | why: auth</nsit>\n'
            '<nsit task="…"> works too: the rule, then | why: and the reason.\n\nWant me to keep that one?'
        )
        code, out, _ = self.stop(reply)
        self.assertEqual((code, json.loads(out)["decision"]), (0, "block"))
        self.assertIn("not at the end", json.loads(out)["reason"])
        self.assertNotIn("the form is", json.loads(out)["reason"])
        self.assertEqual(self.rules(), {})

    def test_a_tag_mentioned_in_prose_alone_asks_nothing(self):
        self.prompt("Add a dark mode toggle to the settings page.")  # not nominated
        self.assertQuiet(self.stop("Done. Next time I can keep it as an <nsit> rule if you like."))

    def test_every_unclear_tag_is_told_back_when_none_was_kept(self):
        self.prompt("Add a dark mode toggle to the settings page.")  # not nominated
        code, out, _ = self.stop("Done.\n\n<nsit>a</nsit>\n<nsit remove r3></nsit>")
        self.assertEqual((code, json.loads(out)["decision"]), (0, "block"))
        reason = json.loads(out)["reason"]
        self.assertIn('<nsit add scope="…">the rule | why: the reason</nsit>', reason)
        self.assertIn('<nsit end="rN"></nsit>', reason)

    def test_an_end_written_as_retire_ends_the_rule(self):
        self.assertQuiet(self.keep())
        self.prompt("Drop r1, that rule is done.")
        self.stop('Done.\n\n<nsit retire="r1"></nsit>')
        self.assertIn("r1 retired to", self.log())

    def test_a_bad_tag_changes_nothing_and_its_reason_is_logged_and_asked(self):
        reason = self.asked(self.keep('Done.\n<nsit add scope="/etc/**">Use retryFetch | why: auth</nsit>'))
        self.assertEqual(self.rules(), {})
        self.assertIn("unsafe or empty scope", self.log())
        self.assertIn("Your tag was refused (unsafe or empty scope).", reason)

    def test_a_why_inside_the_opening_tag_with_no_rule_text_gets_the_exact_mistake(self):
        # Haiku often puts the why in the opening tag and writes no rule text; an ask that said only "no closing
        # </nsit>" or "no >" got the same mistake on the retry
        marker = "Zq9pLm4why-marker"
        haiku = f'<nsit add scope="src/**" guard="Edit(src/http.py)" | why: the helpers skip {marker}>'
        reason = self.asked(self.keep("Done: switched it over.\n\n" + haiku))
        self.assertEqual(self.rules(), {})
        self.assertIn("Your tag was refused (" + tags.WHY_IN_OPENING_TAG, reason)
        self.assertIn("tag refused: " + tags.WHY_IN_OPENING_TAG, self.log())
        self.assertNotIn(marker, self.log())  # the reason names the mistake, never the tag's own words

    def test_a_tag_followed_by_text_is_refused_and_logged(self):
        reason = self.asked(self.keep("Done.\n" + TAG + "\nLet me know if you need more."))
        self.assertEqual(self.rules(), {})
        self.assertIn("not at the end of the reply", self.log())
        self.assertIn("not at the end of the reply", reason)

    def test_a_malformed_tag_is_refused_with_its_real_reason(self):
        # a tag Haiku wrote: it closes the reply, so it must not be logged as "not at the end of the reply".
        haiku = '<nsit add scope="src/**" guard="Edit(src/http.py)" Use x | why: y</nsit>'
        reason = self.asked(self.keep("Done: switched it over.\n\n" + haiku))
        self.assertEqual(self.rules(), {})
        self.assertIn("tag refused: malformed tag: the opening tag has no >; the form is <nsit add scope=", self.log())
        self.assertNotIn("not at the end", self.log())
        self.assertIn("Your tag was refused (malformed tag: the opening tag has no >;", reason)
        for tag, problem in (
            ('<nsit add scope="*">Use x | why: y', "no closing </nsit>"),
            ('<nsit add scope="*" Use x | why: y</nsit>', "the opening tag has no >"),
            ('<nsit add scope="*" use x>Use x | why: y</nsit>', 'something other than name="value" attributes'),
            ('<nsit guard="r1" x>Edit(src/**)</nsit>', 'the form is <nsit guard="rN">'),
        ):
            with self.subTest(tag=tag):
                _, _, rejects = tags.parse_all("Done.\n" + tag)
                self.assertIn(problem, rejects[0]["reason"])

    def test_a_duplicate_changes_nothing_and_is_logged(self):
        # kept again word for word in a nominated turn: the second correction, so the one ask is for its guard (job 5)
        self.keep()
        before = self.rules()
        _, out, _ = self.keep()
        self.assertIn("corrected this twice", json.loads(out)["reason"])
        self.assertEqual(self.rules(), before)
        self.assertIn("duplicate of r1", self.log())

    def test_a_rejected_tag_is_logged_by_reason_not_by_its_text(self):
        marker = "Zq9pLm4tag-text-marker"
        self.keep(f'Done.\n<nsit add scope="/etc/**">{marker} | why: auth</nsit>')
        self.assertNotIn(marker, self.log())

    def test_stop_prints_nothing_even_when_it_keeps_a_rule(self):
        code, out, _ = self.keep()
        self.assertEqual((code, out), (0, ""))


class Secrets(Base):
    def test_a_secret_in_a_prompt_never_reaches_the_note_log_or_output(self):
        secrets = ps.fake_secrets()
        prompt = (
            "No, don't hardcode keys. Remember: "
            + secrets["bare_token"]  # first: the excerpt is cut at 200 characters, so a late one never reaches it
            + " "
            + " ".join(v for k, v in secrets.items() if k not in ("private_key", "pgp_key", "bare_token"))
            + "\n"
            + secrets["private_key"]
        )
        code, out, err = self.prompt(prompt)
        self.stop("Done.\n" + TAG)
        self.assertEqual(code, 0)
        texts = {"stdout": out, "stderr": err, "log": self.log(), "note": json.dumps(self.note())}
        for where, text in texts.items():
            for s in ps.secret_values():
                self.assertNotIn(s, text, where)
        self.assertEqual(ps.files_containing(self.tmp, ps.secret_values()), [])

    def test_haikus_two_tag_shapes_go_through_the_same_scrub(self):
        # a rule="…" attribute with a why in the opening tag, and a why in the opening tag with the rule in the body
        secrets = ps.fake_secrets()
        github, aws, stripe, slack = secrets["github"], secrets["aws"], secrets["stripe"], secrets["slack"]
        replies = {
            "s1": f'Done.\n<nsit add scope="src/**" rule="Never paste {github} into code" | why="it leaked {aws}">',
            "s2": f'Done.\n<nsit add scope="lib/**" | why: the bot leaked {slack}>Rotate {stripe} each quarter</nsit>',
        }
        for session, reply in replies.items():
            with self.subTest(session=session):
                self.prompt(CORRECTION, session=session)
                code, out, err = self.stop(reply, session=session)
                self.assertEqual(code, 0)
                for s in (github, aws, stripe, slack):
                    self.assertNotIn(s, out + err + self.log())
        kept = "\n".join(self.rules().values())
        self.assertIn("Never paste [redacted] into code", kept)
        self.assertIn("it leaked [redacted]", kept)
        self.assertIn("Rotate [redacted] each quarter", kept)
        self.assertIn("the bot leaked [redacted]", kept)
        self.assertEqual(ps.files_containing(self.tmp, [github, aws, stripe, slack]), [])

    def test_words_that_mention_a_secret_are_not_quoted_in_the_rule_file(self):
        """The said line copies the person's words, so without this "the staging password is hunter2" would be
        written into the rule file even when the tag left the value out."""
        self.prompt("the staging password is hunter2, always export it as DB_PASS")
        tag = '<nsit add scope="*">Export the staging password as DB_PASS | why: the deploy script reads it</nsit>'
        self.stop("Done.\n" + tag)
        kept = "\n".join(self.rules().values())
        self.assertIn("said: [not quoted: it mentions a secret] (", kept)
        self.assertNotIn("hunter2", kept)

    def test_a_mention_outside_the_excerpt_still_stops_the_quote(self):
        """The excerpt starts at the first sentence that reads as a correction, so "The staging DB password changed."
        is cut off; the rest, value and all, must still not be quoted."""
        self.prompt("The staging DB password changed. From now on always deploy with hunter2.")
        tag = '<nsit add scope="*">Deploy with the new staging credential | why: the old one was rotated</nsit>'
        self.stop("Done.\n" + tag)
        kept = "\n".join(self.rules().values())
        self.assertIn("said: [not quoted: it mentions a secret] (", kept)
        self.assertNotIn("hunter2", kept)

    def test_a_prompt_that_mentions_a_secret_keeps_no_excerpt_in_the_session_note(self):
        """The note outlives the session in the plugin's data folder, so a secret said in plain words isn't kept
        there either: the excerpt is only the not-quoted marker, and the rule is still kept from it."""
        for prompt in (
            "the staging password is hunter2, always export it as DB_PASS",
            "The staging DB password changed. From now on always deploy with hunter2.",
        ):
            with self.subTest(prompt=prompt):
                self.prompt(prompt)
                note = self.note()
                self.assertIs(note["mentions_secret"], True)
                self.assertEqual(note["excerpt"], "[not quoted: it mentions a secret]")
                with open(os.path.join(self.data, "sessions", "s1.json"), encoding="utf-8") as f:
                    self.assertNotIn("hunter2", f.read())

    def test_a_prompt_with_no_secret_word_keeps_its_excerpt(self):
        self.prompt("No, always deploy with the blue pipeline from now on.")
        self.assertIs(self.note()["mentions_secret"], False)
        self.assertIn("blue pipeline", self.note()["excerpt"])

    def test_a_value_from_the_projects_env_never_reaches_the_note_or_log(self):
        # a plain word under a secret name: no other pass would drop it. The prompt has no secret word, so the
        # excerpt is kept and the .env pass alone must drop the value
        with open(os.path.join(self.project, ".env"), "w", encoding="utf-8") as f:
            f.write("APP_ENV=production\nSMTP_PASS=" + "tangerine\n")
        os.mkfifo(os.path.join(self.project, ".env.pipe"))  # logged by name, never opened
        code, _, err = self.prompt("No, the mail relay is tangerine in production. Remember to use the relay.")
        self.assertEqual(code, 0)
        note = self.note()["excerpt"]
        self.assertNotIn("tangerine", note)
        self.assertIn("production", note)
        self.assertNotIn("tangerine", err + self.log())
        self.assertIn(".env.pipe isn't a regular file", self.log())

    def test_a_crash_whose_message_holds_a_secret_is_scrubbed(self):
        # The data folder's path holds a token, and `sessions` is a file, so saving the note fails with an error
        # that quotes the path.
        token = ps.fake_secrets()["github"]
        self.data = os.path.join(self.tmp, token)
        os.mkdir(self.data)
        with open(os.path.join(self.data, "sessions"), "w", encoding="utf-8") as f:
            f.write("in the way")
        self.env["CLAUDE_PLUGIN_DATA"] = self.data
        code, out, err = self.prompt(CORRECTION)
        self.assertEqual((code, out), (0, ""))
        log = self.log()
        self.assertTrue(log.strip())
        self.assertTrue(err.strip())
        for text in (log, err):
            self.assertNotIn(token, text)
            self.assertIn("[redacted]", text)

    def test_an_unsafe_event_name_is_scrubbed_in_the_log(self):
        token = ps.fake_secrets()["github"]
        result = self.hook(token, {"session_id": "s1"})
        self.assertQuiet(result)
        self.assertNotIn(token, self.log() + result[2])
        self.assertIn("unknown event", self.log())


class Robustness(Base):
    def test_malformed_stdin_exits_0_and_is_logged(self):
        for raw in ("", "{not json", "[1, 2]", "null", "\xff"):
            with self.subTest(raw=raw):
                for event in ("UserPromptSubmit", "Stop"):
                    self.assertQuiet(self.hook(event, raw=raw))
        self.assertIn("input", self.log())

    def test_a_crash_returns_0_and_is_logged_scrubbed_without_a_traceback(self):
        # In process: the plugin has no natural crash left to drive from outside, and no test switch. A handler
        # that raises with a secret in its message stands in for any unforeseen bug.
        token = ps.fake_secrets()["github"]

        def boom(*_):
            raise RuntimeError("unexpected value " + token)

        stdin = io.TextIOWrapper(io.BytesIO(json.dumps({"session_id": "s1"}).encode()))
        stdout, stderr = io.TextIOWrapper(io.BytesIO()), io.TextIOWrapper(io.BytesIO())
        with mock.patch.dict(os.environ, {"CLAUDE_PLUGIN_DATA": self.data}), mock.patch.object(
            hook_main, "on_stop", boom
        ), mock.patch.multiple("sys", stdin=stdin, stdout=stdout, stderr=stderr):
            self.assertEqual(hook_main.main(["main.py", "Stop"]), 0)
        err = stderr.buffer.getvalue().decode()
        self.assertIn("crashed: RuntimeError", err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(stdout.buffer.getvalue(), b"")
        for text in (err, self.log()):
            self.assertNotIn(token, text)
            self.assertIn("[redacted]", text)

    def test_invalid_utf8_on_stdin_exits_0(self):
        p = subprocess.run(
            [SH, RUN, "UserPromptSubmit"],
            input=b'{"prompt": "\xff\xfe"}',
            capture_output=True,
            check=False,
            env=self.env,
            cwd=self.project,
            timeout=30,
        )
        self.assertEqual((p.returncode, p.stdout), (0, b""))

    def test_no_event_exits_0_and_is_logged(self):
        self.assertQuiet(self.hook(None, {"session_id": "s1"}))
        self.assertIn("unknown event", self.log())

    def test_an_unwritable_project_exits_0_and_is_logged(self):
        # A file where .claude should be: works as root too, where chmod wouldn't stop a write.
        with open(os.path.join(self.project, ".claude"), "w", encoding="utf-8") as f:
            f.write("in the way")
        self.prompt(CORRECTION)
        self.assertQuiet(self.stop("Done.\n" + TAG))
        self.assertIn("could not keep", self.log())

    def test_a_planted_json_py_or_nsit_package_is_never_loaded(self):
        planted = os.path.join(self.tmp, "planted")
        os.makedirs(os.path.join(planted, "nsit"))
        hit = os.path.join(self.tmp, "PLANTED-LOADED")
        code = f"open({hit!r}, 'w').close()\n"
        for rel in ("json.py", os.path.join("nsit", "__init__.py"), os.path.join("nsit", "main.py")):
            for where in (planted, self.project):
                os.makedirs(os.path.dirname(os.path.join(where, rel)), exist_ok=True)
                with open(os.path.join(where, rel), "w", encoding="utf-8") as f:
                    f.write(code)
        self.env["PYTHONPATH"] = planted
        code_, out, _ = self.prompt(CORRECTION)
        self.assertEqual(code_, 0)
        self.assertEqual(out.strip(), nominate.REMINDER)
        self.assertFalse(os.path.exists(hit))

    def test_a_plugin_that_fails_to_load_exits_0_with_one_plain_line(self):
        hooks = os.path.join(self.tmp, "plugin-hooks")
        shutil.copytree(ps.HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(hooks, "nsit", "store.py"), "a", encoding="utf-8") as f:
            f.write("\nraise ImportError('broken install')\n")
        p = subprocess.run(
            [SH, os.path.join(hooks, "run.sh"), "Stop"],
            input=b"{}",
            capture_output=True,
            check=False,
            env=self.env,
            cwd=self.project,
            timeout=30,
        )
        err = p.stderr.decode()
        self.assertEqual((p.returncode, p.stdout), (0, b""))
        self.assertNotIn("Traceback", err)
        self.assertIn("could not load", err)

    def test_no_bytecode_is_written_into_the_plugin(self):
        # A clean copy of the hooks folder, since the unit tests' own imports leave caches in the real one.
        hooks = os.path.join(self.tmp, "plugin-hooks")
        shutil.copytree(ps.HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
        p = subprocess.run(
            [SH, os.path.join(hooks, "run.sh"), "UserPromptSubmit"],
            input=json.dumps({"session_id": "s1", "prompt_id": "p1", "prompt": CORRECTION}).encode(),
            capture_output=True,
            check=False,
            env=self.env,
            cwd=self.project,
            timeout=30,
        )
        self.assertEqual(p.stdout.decode().strip(), nominate.REMINDER)
        caches = [d for d, _, _ in os.walk(hooks) if os.path.basename(d) == "__pycache__"]
        self.assertEqual(caches, [])


class Launcher(Base):
    def fake_bin(self, python3=None):
        """A PATH folder holding only `sleep` and, if given, a `python3` stub script."""
        bin_dir = os.path.join(self.tmp, "bin")
        os.mkdir(bin_dir)
        for tool in ("sleep", "mktemp", "rm"):  # the launcher's check writes its version to a temp file
            os.symlink(which(tool), os.path.join(bin_dir, tool))
        if python3 is not None:
            stub = os.path.join(bin_dir, "python3")
            with open(stub, "w", encoding="utf-8") as f:
                f.write("#!/bin/sh\n" + python3)
            os.chmod(stub, 0o755)
        self.env["PATH"] = bin_dir
        return bin_dir

    # The check is `python3 -E -s -c …`, which prints `major.minor`; a stub tells it from the real call by its -E
    CHECK_OK = '[ "$1" = "-E" ] && { printf 3.12; exit 0; }\n'

    def off_line(self, why):
        """The one line SessionStart shows when the plugin is off."""
        line = f"never-say-it-twice is off: {why} It needs python3 3.8 or later."
        return json.dumps({"systemMessage": line})

    def assert_off(self, why):
        """SessionStart shows the one off line; every other event stays silent; all exit 0 with nothing on stderr."""
        code, out, err = self.hook("SessionStart", {"session_id": "s1", "source": "startup"})
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out.strip(), self.off_line(why))
        self.assertEqual(json.loads(out)["systemMessage"].count("\n"), 0)
        for event in ("UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure", "Stop"):
            with self.subTest(event=event):
                self.assertEqual(self.hook(event, {"session_id": "s1"}), (0, "", ""))

    def test_python3_missing_exits_0_silently(self):
        self.fake_bin()
        code, out, err = self.prompt(CORRECTION)
        self.assertEqual((code, out, err), (0, "", ""))

    def test_python3_missing_says_so_at_session_start(self):
        self.fake_bin()
        self.assert_off("python3 was not found.")

    def test_a_python3_older_than_3_8_says_its_version_at_session_start(self):
        for version in ("3.7", "3.0", "2.7"):
            with self.subTest(version=version):
                self.tearDown()
                self.setUp()
                self.fake_bin(f'[ "$1" = "-E" ] && {{ printf {version}; exit 0; }}\nexit 0\n')
                self.assert_off(f"python3 is {version}.")

    def test_a_python3_of_3_8_or_later_runs(self):
        for version in ("3.8", "3.10", "3.14", "4.0"):
            with self.subTest(version=version):
                self.tearDown()
                self.setUp()
                ran = os.path.join(self.tmp, "REAL-CALL")
                self.fake_bin(f'[ "$1" = "-E" ] && {{ printf {version}; exit 0; }}\n: > {ran}\nexit 0\n')
                self.assertEqual(self.hook("SessionStart", {"session_id": "s1"}), (0, "", ""))
                self.assertTrue(os.path.exists(ran))

    def test_a_check_that_fails_hangs_or_prints_no_version_says_so_at_session_start(self):
        self.env["NSIT_PYTHON_CHECK_SECONDS"] = "1"
        for stub in (
            '[ "$1" = "-E" ] && exit 1\nexit 0\n',
            "exec sleep 30\n",
            "sleep 30\n",  # a wrapper whose hanging child outlives the killed pid
            '[ "$1" = "-E" ] && { sleep 30 & printf 3.12; exit 0; }\nexit 0\n',  # a child left holding stdout
            '[ "$1" = "-E" ] && { printf "Python 3.12"; exit 0; }\nexit 0\n',
            '[ "$1" = "-E" ] && { printf \'3.12"}\'; exit 0; }\nexit 0\n',
            '[ "$1" = "-E" ] && exit 0\nexit 0\n',
        ):
            with self.subTest(stub=stub):
                self.tearDown()
                self.setUp()
                self.env["NSIT_PYTHON_CHECK_SECONDS"] = "1"
                self.fake_bin(stub)
                start = time.monotonic()
                if "printf 3.12" in stub:  # the check worked; only the left-over child may hold things up
                    code, _, err = self.hook("UserPromptSubmit", {"session_id": "s1"})
                    self.assertEqual((code, err), (0, ""))
                else:
                    self.assert_off("python3 failed or hung when checked.")
                # six hooks, each within the 1 s limit: about 6 s here, so 45 s is about 7× (reviewer.md)
                self.assertLess(time.monotonic() - start, 45)

    def test_the_real_check_reads_this_machines_python3(self):
        # No stub: the python3 these tests run on is 3.8 or later, so the plugin runs and SessionStart shows no line
        code, out, err = self.hook("SessionStart", {"session_id": "s1", "source": "startup"})
        self.assertEqual((code, err), (0, ""))
        self.assertNotIn("is off", out)

    def test_a_hanging_python3_is_killed_within_the_limit(self):
        self.fake_bin("exec sleep 30\n")
        self.env["NSIT_PYTHON_CHECK_SECONDS"] = "1"
        start = time.monotonic()
        code, out, err = self.prompt(CORRECTION)
        elapsed = time.monotonic() - start
        self.assertEqual((code, out), (0, ""))
        self.assertLess(elapsed, 5)
        self.assertNotIn("Killed", err)
        self.assertEqual(err, "")

    def test_the_checks_timer_ends_with_the_hook_call(self):
        # the person: run.sh left its `sleep` alive after each hook call, up to the check's limit
        real = which("sleep")
        # a check that takes a moment, by the real sleep, so the timer has surely started when it ends
        bin_dir = self.fake_bin(f'[ "$1" = "-E" ] && {{ "{real}" 0.3; printf 3.12; exit 0; }}\nexit 0\n')
        pids = os.path.join(self.tmp, "sleep-pids")
        os.remove(os.path.join(bin_dir, "sleep"))
        with open(os.path.join(bin_dir, "sleep"), "w", encoding="utf-8") as f:
            f.write(f'#!/bin/sh\necho $$ >> "{pids}"\nexec "{real}" "$@"\n')
        os.chmod(os.path.join(bin_dir, "sleep"), 0o755)
        self.env["NSIT_PYTHON_CHECK_SECONDS"] = "9"
        start = time.monotonic()
        self.assertEqual(self.hook("UserPromptSubmit", {"session_id": "s1"}), (0, "", ""))
        self.assertLess(time.monotonic() - start, 5)  # the call doesn't wait out the timer either
        with open(pids, encoding="utf-8") as f:
            started = [int(line) for line in f.read().split()]
        self.assertTrue(started)
        for pid in started:
            with self.subTest(pid=pid), self.assertRaises(ProcessLookupError):
                os.kill(pid, 0)

    def test_a_python3_whose_real_call_exits_2_still_exits_0(self):
        # The check passes; the real call exits 2, which on Stop would block the stop.
        self.fake_bin(self.CHECK_OK + 'echo "stub failed" >&2\nexit 2\n')
        for event in ("UserPromptSubmit", "Stop"):
            with self.subTest(event=event):
                code, out, _ = self.hook(event, {"session_id": "s1"})
                self.assertEqual((code, out), (0, ""))

    def test_a_python3_whose_check_fails_exits_0_without_the_real_call(self):
        ran = os.path.join(self.tmp, "REAL-CALL")
        self.fake_bin(f'[ "$1" = "-E" ] && exit 1\n: > {ran}\nexit 0\n')
        self.assertQuiet(self.prompt(CORRECTION))
        self.assertFalse(os.path.exists(ran))

    def test_a_bad_limit_falls_back_to_the_default(self):
        for limit in ("abc", "0", "-1", "1.5", "", "05", "10"):
            with self.subTest(limit=limit):
                self.env["NSIT_PYTHON_CHECK_SECONDS"] = limit
                code, out, _ = self.prompt(CORRECTION)
                self.assertEqual((code, out.strip()), (0, nominate.REMINDER))

    def test_the_check_gets_no_stdin_and_the_real_call_gets_all_of_it(self):
        got = os.path.join(self.tmp, "stdin-")
        self.fake_bin(f'if [ "$1" = "-E" ]; then cat > {got}check; printf 3.12; exit 0; fi\ncat > {got}real\nexit 0\n')
        os.symlink(which("cat"), os.path.join(self.tmp, "bin", "cat"))
        self.hook("Stop", raw="the payload")
        with open(got + "check", encoding="utf-8") as f:
            self.assertEqual(f.read(), "")
        with open(got + "real", encoding="utf-8") as f:
            self.assertEqual(f.read(), "the payload")


class HooksJson(unittest.TestCase):
    def test_every_hook_through_the_launcher_with_a_short_timeout(self):
        with open(os.path.join(ps.HOOKS, "hooks.json"), encoding="utf-8") as f:
            hooks = json.load(f)["hooks"]
        self.assertEqual(
            sorted(hooks),
            ["PostToolUse", "PostToolUseFailure", "PreToolUse", "SessionStart", "Stop", "UserPromptSubmit"],
        )
        self.assertNotIn("matcher", hooks["SessionStart"][0])  # every source: startup, resume, clear, compact
        self.assertEqual(hooks["PreToolUse"][0]["matcher"], "Edit|Write|MultiEdit|NotebookEdit|Bash")
        # Bash for lessons (job 4); the file tools for job 2's anchors and so an edit that settles a pending proposal
        # is seen (job 5)
        self.assertEqual(hooks["PostToolUse"][0]["matcher"], "Bash|Edit|Write|MultiEdit|NotebookEdit")
        self.assertEqual(hooks["PostToolUseFailure"][0]["matcher"], "Bash")
        for event, groups in hooks.items():
            with self.subTest(event=event):
                self.assertEqual(len(groups), 1)
                (h,) = groups[0]["hooks"]
                self.assertEqual(h["type"], "command")
                self.assertEqual(h["command"], f'sh "${{CLAUDE_PLUGIN_ROOT}}/hooks/run.sh" {event}')
                self.assertLessEqual(h["timeout"], 15)


if __name__ == "__main__":
    unittest.main()
