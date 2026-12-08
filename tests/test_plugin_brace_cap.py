"""Brace alternatives in a glob are capped (the person's call, 9 Dec: "brace expansion in a guard has no cap and can
time out a hook; cap it"). `{a,b}` twenty times over is a million alternatives, each turned into a regex on every
file call a guard checks; the hook ran past its time limit. Over the cap a glob is refused when it is tagged, and a
stored one (kept before the cap) matches every path, so a guard over it blocks more, never less."""

import json
import os
import time
import unittest

import plugin_support  # noqa: F401  (import path)
from nsit import guards, shellwatch, tags
from test_plugin_hooks import Base

HUGE = "src/" + "{a,b}" * 20  # 2**20 alternatives
NESTED = "src/" + "{a,{b,{c,{d,e}}}}" * 6  # 5**6 alternatives
AT_CAP = "src/{a,b}{a,b}{a,b}{a,b}{a,b}{a,b}/**"  # 64
DEEP = "src/" + "{" * 20000 + "a" + "}" * 20000  # one alternative, 20000 levels deep


class StoredGuard(Base):
    """The unit's review, round 1: a guard over the cap kept before it was dropped when guards were read back, so it
    blocked nothing. Read back, it still parses and matches every path."""

    def test_a_stored_guard_over_the_cap_still_blocks(self):
        target = os.path.join(self.project, "shop", "platform", "http.py")
        os.makedirs(os.path.dirname(target))
        with open(target, "w", encoding="utf-8") as f:
            f.write("x\n")
        self.prompt("No, don't change anything in shop/platform/. Another team overwrites it every night.")
        tag = '<nsit add scope="shop/platform/**" guard="Edit(shop/platform/**)">Leave it | why: overwritten</nsit>'
        self.stop("Done.\n\n" + tag)
        path = os.path.join(self.project, ".claude", "never-say-it-twice", "state.json")
        with open(path, encoding="utf-8") as f:
            state = json.load(f)
        state["rules"]["r1"]["guard"] = f"Edit({HUGE})"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(state, f)
        payload = {
            "session_id": "s1",
            "tool_name": "Write",
            "tool_input": {"file_path": target, "content": "x"},
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
            "permission_mode": "dontAsk",
        }
        start = time.monotonic()
        code, out, _ = self.hook("PreToolUse", payload)
        self.assertLess(time.monotonic() - start, 5.0)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["hookSpecificOutput"]["permissionDecision"], "deny")


class Cap(unittest.TestCase):
    def quick(self, call, *args):
        start = time.monotonic()
        result = call(*args)
        self.assertLess(time.monotonic() - start, 1.0, call.__name__)
        return result

    def test_a_guard_over_the_cap_is_refused_with_its_reason(self):
        for glob in (HUGE, NESTED, DEEP):
            with self.subTest(glob=glob[:40]):
                self.assertIsNone(self.quick(guards.clean, f"Edit({glob})"))
                self.assertIn("brace", self.quick(guards.why_not, f"Edit({glob})"))

    def test_deep_nesting_is_over_the_cap_at_once(self):
        # the unit's review, round 1: each level was one more pass over the glob, so one alternative took seconds
        self.assertIsNone(self.quick(tags.expand_braces, DEEP))
        self.assertIsNone(self.quick(tags.valid_globs, [DEEP]))

    def test_a_scope_over_the_cap_is_refused(self):
        for glob in (HUGE, NESTED):
            with self.subTest(glob=glob):
                self.assertIsNone(self.quick(tags.valid_globs, [glob]))
                adds, rejects = tags.parse(f'Done.\n\n<nsit add scope="{glob}">Use x | why: y</nsit>')
                self.assertEqual((adds, len(rejects)), ([], 1))

    def test_a_stored_glob_over_the_cap_matches_every_path_quickly(self):
        # fail closed: a guard kept before the cap blocks more, never less
        self.assertTrue(self.quick(guards.glob_match, HUGE, "anything/else.py"))
        self.assertTrue(self.quick(guards.glob_match, NESTED, "src/x.py"))

    def test_the_shell_listing_over_the_cap_walks_the_project_in_time(self):
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "src"))
            with open(os.path.join(root, "src", "x.py"), "w", encoding="utf-8") as f:
                f.write("x\n")
            found, _ = self.quick(shellwatch.listing, root, [HUGE], 5.0)
            self.assertIn("src/x.py", found)

    def test_at_the_cap_it_works_as_before(self):
        self.assertEqual(guards.parse(f"Edit({AT_CAP})"), ("file", AT_CAP))
        self.assertEqual(tags.valid_globs([AT_CAP]), [AT_CAP])
        self.assertTrue(guards.glob_match(AT_CAP, "src/abab ab/x.py".replace(" ", "")))
        self.assertFalse(guards.glob_match(AT_CAP, "src/abc/x.py"))


if __name__ == "__main__":
    unittest.main()
