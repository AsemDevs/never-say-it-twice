"""Old session notes are removed, and a prompt that mentions a secret keeps no digests of its words (the person's
call, 9 Dec: "old session notes are never deleted, and prompt marks are written even for a prompt that mentions a
secret; clean old notes and write no marks then")."""

import os
import time

import plugin_support  # noqa: F401  (import path)
from test_plugin_ending import Base2
from test_plugin_hooks import Base

DAY = 24 * 60 * 60


class OldNotes(Base):
    def sessions(self):
        return os.path.join(self.data, "sessions")

    def file(self, name, days_old, folder=None):
        path = os.path.join(folder or self.sessions(), name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("{}\n")
        stamp = time.time() - days_old * DAY
        os.utime(path, (stamp, stamp))
        return path

    def start(self, session="s1"):
        return self.hook("SessionStart", {"session_id": session, "source": "startup", "cwd": self.project})

    def test_notes_older_than_a_week_are_removed_at_session_start(self):
        old = [self.file(n, 8) for n in ("old.json", "old.lessons.json", "old.touched.json", "old.changed")]
        lock = self.file("old.lessons.json.lock", 8)  # a lock file is never removed: a live hook may hold it
        recent = self.file("recent.json", 6)
        self.start()
        self.assertEqual([p for p in old if os.path.exists(p)], [])
        self.assertTrue(os.path.exists(recent))
        self.assertTrue(os.path.exists(lock))
        self.assertIn("4 session notes older than 7 days removed", self.log())

    def test_a_session_is_judged_by_its_newest_note(self):
        # the unit's review, round 1: a long-running session's notes written once were removed file by file
        kept = [self.file("long.json", 1), self.file("long.moments.json", 30)]
        self.start()
        self.assertEqual([p for p in kept if not os.path.exists(p)], [])

    def test_a_notes_folder_that_is_a_link_is_never_followed(self):
        # the unit's review, round 1: old files in the link's target were removed
        target = os.path.join(self.tmp, "elsewhere")
        important = self.file("important.txt", 30, folder=target)
        os.makedirs(self.data, exist_ok=True)
        os.symlink(target, self.sessions())
        self.start()
        self.assertTrue(os.path.exists(important))
        self.assertIn("the notes folder is a link or not a folder", self.log())

    def test_the_starting_sessions_own_notes_stay(self):
        own = [self.file(n, 30) for n in ("s1.json", "s1.lessons.json", "s1.moments.json")]
        self.start("s1")
        self.assertEqual([p for p in own if not os.path.exists(p)], [])

    def test_nothing_outside_the_notes_folder_or_below_it_is_touched(self):
        outside = self.file("nsit.log.old", 30, folder=self.data)
        below = self.file("keep.json", 30, folder=os.path.join(self.sessions(), "sub"))
        elsewhere = self.file("x.json", 30, folder=os.path.join(self.tmp, "other"))
        link = os.path.join(self.sessions(), "link.json")
        os.symlink(elsewhere, link)
        stamp = time.time() - 30 * DAY
        os.utime(link, (stamp, stamp), follow_symlinks=False)
        self.start()
        for path in (outside, below, elsewhere):
            self.assertTrue(os.path.exists(path), path)
        self.assertTrue(os.path.lexists(link))

    def test_no_notes_folder_is_fine(self):
        self.assertEqual(self.start()[0], 0)
        self.assertNotIn("removed", self.log())


class ScrubbedMarksForASecret(Base2):
    """The person's call, 9 Dec: "marks from scrubbed prompt". A prompt that mentions a secret keeps digests of its
    scrubbed text only: none is of a secret the scrubber cuts, and naming a command or a rule id still works."""

    TOKEN = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"

    def test_no_digest_is_of_the_secret(self):
        from nsit import lessons

        self.prompt(f"The staging token is {self.TOKEN}; use /legacy/orders/ for order calls.")
        note = self.note()
        self.assertTrue(note["mentions_secret"])
        self.assertFalse(lessons.prompt_names(note["prompt_marks"], self.TOKEN))
        self.assertNotIn(lessons._mark([self.TOKEN.lower()]), note["prompt_marks"]["runs"])

    def test_a_plain_prompt_still_keeps_its_marks(self):
        self.prompt("Use /legacy/orders/ for order calls.")
        self.assertIn("prompt_marks", self.note())

    def test_an_id_named_beside_a_secret_still_ends_the_guarded_rule(self):
        self.keep_guarded()
        self.prompt(f"The release freeze is over, so r1 can go. The deploy token is {self.TOKEN}.", prompt_id="p2")
        self.stop('Done.\n<nsit end="r1"></nsit>', prompt_id="p2")
        self.assertNotIn("deny", self.bash("make deploy")[1])
