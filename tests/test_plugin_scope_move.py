"""The scope moves with the anchor (DECISIONS §10): when a rule's anchor is found in another file, the new place
joins the rule's `paths:` scope. An old glob leaves it only when it matches no file on disk any more, so a wrong
move (the first file holding the literal may be a caller, a test or a comment) only widens where the rule loads,
never drops it from where it still applies."""

import os
import unittest

import plugin_support as ps  # noqa: F401  (puts the plugin on the import path)
from nsit import store
from test_plugin_ending import FORBID, Base2

PROMPT = "Don't call fetch directly in the api code, use retryFetch instead: plain fetch skips the auth refresh."
RULE = "Use retryFetch for API calls, not fetch"
SIBLING = "Every API call logs its route"


def moved(globs, old, new, on_disk=()):
    return store.moved_scope(globs, old, new, list(on_disk))


class MovedScope(unittest.TestCase):
    def test_a_rule_that_applies_everywhere_stays_so(self):
        self.assertIsNone(moved(["*"], "src/api/client.ts", "lib/client.ts"))

    def test_a_new_place_already_in_scope_changes_nothing(self):
        self.assertIsNone(moved(["shop/**"], "shop/config.py", "shop/settings.py"))

    def test_a_scope_that_never_covered_the_anchor_is_left_alone(self):
        self.assertIsNone(moved(["src/api/**"], "config/flags.py", "config/settings.py"))

    def test_a_renamed_folder_takes_the_scope_with_it(self):
        self.assertEqual(moved(["src/api/**"], "src/api/v1/client.ts", "src/net/v1/client.ts"), ["src/net/**"])

    def test_the_glob_keeps_its_tail(self):
        self.assertEqual(moved(["src/api/**/*.ts"], "src/api/client.ts", "src/net/client.ts"), ["src/net/**/*.ts"])

    def test_an_old_glob_that_still_matches_a_file_stays(self):
        self.assertEqual(
            moved(["src/api/**"], "src/api/client.ts", "src/net/client.ts", ["src/api/other.ts"]),
            ["src/api/**", "src/net/client.ts"],
        )

    def test_a_move_that_isnt_a_rename_adds_the_new_file_only(self):
        self.assertEqual(
            moved(["src/api/**"], "src/api/client.ts", "lib/helpers.ts", ["src/api/client.ts"]),
            ["src/api/**", "lib/helpers.ts"],
        )

    def test_an_exact_path_adds_the_new_path(self):
        self.assertEqual(
            moved(["shop/orders.py"], "shop/orders.py", "shop/settings.py", ["shop/orders.py"]),
            ["shop/orders.py", "shop/settings.py"],
        )

    def test_without_a_full_walk_nothing_is_dropped_and_only_the_file_is_added(self):
        # a rename can't be told from a namesake without knowing the old folder is empty
        self.assertEqual(
            store.moved_scope(["src/api/**"], "src/api/v1/client.ts", "src/net/v1/client.ts", None),
            ["src/api/**", "src/net/v1/client.ts"],
        )

    def test_a_namesake_in_another_folder_adds_the_file_only(self):
        # review: a file name that repeats (index.ts, config.py) isn't a renamed folder
        on_disk = ["src/api/other.ts"]
        self.assertEqual(
            moved(["src/api/**"], "src/api/index.ts", "src/index.ts", on_disk), ["src/api/**", "src/index.ts"]
        )
        self.assertEqual(
            moved(["src/api/**"], "src/api/index.ts", "tests/index.ts", on_disk), ["src/api/**", "tests/index.ts"]
        )
        self.assertEqual(
            moved(["src/api/**"], "src/api/client.ts", "lib/x/y/client.ts", on_disk),
            ["src/api/**", "lib/x/y/client.ts"],
        )
        self.assertEqual(moved(["*.py"], "config.py", "shop/config.py", ["app.py"]), ["*.py", "shop/config.py"])

    def test_a_same_depth_namesake_while_the_old_folder_has_files_adds_the_file_only(self):
        self.assertEqual(
            moved(["src/api/**"], "src/api/index.ts", "src/web/index.ts", ["src/api/other.ts"]),
            ["src/api/**", "src/web/index.ts"],
        )

    def test_a_folder_that_only_moved_up_adds_the_file_only(self):
        self.assertEqual(moved(["src/api/**"], "src/api/index.ts", "src/index.ts"), ["src/index.ts"])

    def test_a_new_path_with_glob_characters_keeps_the_scope(self):
        # `app/[id]/` (a dynamic route) would be read as a character class by a glob matcher
        self.assertIsNone(moved(["src/api/**"], "src/api/client.ts", "app/[id]/client.ts"))

    def test_globs_that_never_covered_the_anchor_stay(self):
        self.assertEqual(
            moved(["docs/**", "src/api/**"], "src/api/v1/client.ts", "src/net/v1/client.ts"),
            ["docs/**", "src/net/**"],
        )

    def test_a_move_to_the_project_root_adds_the_file_never_everything(self):
        self.assertEqual(moved(["src/api/**"], "src/api/client.ts", "client.ts"), ["client.ts"])

    def test_a_folder_rename_one_level_down_keeps_the_rest_of_the_glob(self):
        self.assertEqual(moved(["src/*/client.ts"], "src/api/client.ts", "lib/api/client.ts"), ["lib/*/client.ts"])

    def test_a_new_path_that_isnt_a_safe_glob_keeps_the_scope(self):
        self.assertIsNone(moved(["src/api/**"], "src/api/client.ts", "../outside/client.ts"))

    # The landing review's two bugs: each left a rule loading nowhere near its code.
    def test_a_folder_anchor_keeps_the_scope(self):
        # `src/api/**` matched the folder `src/api` itself, and the scope became the bare path `lib/api`
        self.assertIsNone(moved(["src/api/**"], "src/api", "lib/api"))
        self.assertIsNone(moved(["src/api/**"], "src/api", "packages/core/api", ["packages/core/api/x.ts"]))

    def test_a_glob_under_claude_never_leaves(self):
        # the walk leaves `.claude/` out, so "nothing on disk matches" can't be told there
        self.assertEqual(
            moved([".claude/hooks/**"], ".claude/hooks/guard.py", "tests/test_guard.py", ["tests/test_guard.py"]),
            [".claude/hooks/**", "tests/test_guard.py"],
        )


class ScopeMoves(Base2):
    def keep_api(self, extra="", prompt=PROMPT):
        self.write("src/api/v1/client.ts", "export function retryFetch() {}\n")
        self.prompt(prompt)
        self.stop(
            f'Done.\n<nsit add scope="src/api/**" anchor="src/api/v1/client.ts::retryFetch"{extra}>{RULE} | why: '
            "plain fetch skips the auth refresh</nsit>"
        )
        self.assertEqual(self.state()["rules"]["r1"]["file"], store.RULES_DIR + "/src-api.md")

    def rename_folder(self):
        os.rename(os.path.join(self.project, "src/api"), os.path.join(self.project, "src/net"))

    def file_of(self, rid):
        for rel, text in self.rules().items():
            if f"<!-- nsit:{rid} -->" in text:
                return rel, text
        return None, ""

    def test_at_session_start_a_renamed_folder_moves_the_rule_and_keeps_its_id(self):
        self.keep_api()
        self.rename_folder()
        _, out, _ = self.start()
        rel, text = self.file_of("r1")
        self.assertEqual(rel, store.RULES_DIR + "/src-net.md")
        self.assertIn('paths:\n  - "src/net/**"\n---', text)
        self.assertIn(RULE, text)
        self.assertNotIn(store.RULES_DIR + "/src-api.md", self.rules())
        entry = self.state()["rules"]["r1"]
        self.assertEqual(entry["scope"], ["src/net/**"])
        self.assertEqual(entry["file"], store.RULES_DIR + "/src-net.md")
        self.assertEqual(entry["anchor"], "src/net/v1/client.ts::retryFetch")
        self.assertIn("`src/net/**`", self.rules()[store.RULES_DIR + "/project.md"])
        self.assertNotIn("src-api.md", self.rules()[store.RULES_DIR + "/project.md"])
        self.assertIn("r1", out)
        self.assertIn("src/net/**", out)

    def test_after_an_edit_the_rule_moves_at_once(self):
        self.keep_api()
        self.rename_folder()
        self.edited("src/api/v1/client.ts")
        self.assertEqual(self.file_of("r1")[0], store.RULES_DIR + "/src-net.md")
        self.assertEqual(self.state()["rules"]["r1"]["scope"], ["src/net/**"])

    def test_a_rule_sharing_its_file_is_left_where_it_is(self):
        self.keep_api()
        self.write("src/api/v1/routes.ts", "export const routes = []\n")
        self.prompt("Always log the route of every API call, we lost a day to an unlogged one.", prompt_id="p2")
        self.stop(
            f'Done.\n<nsit add scope="src/api/**">{SIBLING} | why: we lost a day to an unlogged one</nsit>',
            prompt_id="p2",
        )
        self.write("src/api/v1/client.ts", "export function plainFetch() {}\n")
        self.write("lib/helpers.ts", "export function retryFetch() {}\n")
        self.start()
        sibling_file = self.rules()[store.RULES_DIR + "/src-api.md"]
        self.assertIn(SIBLING, sibling_file)
        self.assertNotIn(RULE, sibling_file)
        self.assertIn('paths:\n  - "src/api/**"\n---', sibling_file)
        rel, text = self.file_of("r1")
        self.assertIn('paths:\n  - "src/api/**"\n  - "lib/helpers.ts"\n---', text)
        self.assertEqual(self.state()["rules"]["r2"]["scope"], ["src/api/**"])
        self.assertEqual(self.state()["rules"]["r1"]["file"], rel)

    def test_a_moved_folder_anchor_leaves_the_rule_where_it_was(self):
        # the landing review: an anchor with no `::` can be a folder
        self.write("src/api/v1/client.ts", "export function retryFetch() {}\n")
        self.prompt(PROMPT)
        self.stop(
            f'Done.\n<nsit add scope="src/api/**" anchor="src/api">{RULE} | why: plain fetch skips the auth refresh'
            "</nsit>"
        )
        os.makedirs(os.path.join(self.project, "lib"))
        os.rename(os.path.join(self.project, "src/api"), os.path.join(self.project, "lib/api"))
        self.start()
        self.assertEqual(self.file_of("r1")[0], store.RULES_DIR + "/src-api.md")
        self.assertEqual(self.state()["rules"]["r1"]["scope"], ["src/api/**"])

    def test_a_comment_somewhere_else_only_widens_the_scope(self):
        # the known limit (a comment counts as the code) can point the anchor at a test; the rule still loads in its
        # own folder
        self.keep_api()
        self.write("src/api/v1/client.ts", "export function plainFetch() {}\n")
        self.write("tests/client.test.ts", "// retryFetch was here\n")
        self.start()
        self.assertEqual(self.state()["rules"]["r1"]["scope"], ["src/api/**", "tests/client.test.ts"])

    def test_a_moved_rule_still_ends_and_its_guard_still_blocks_until_then(self):
        self.keep_api(' guard="Bash(make deploy*)"', prompt=FORBID + " " + PROMPT)
        self.assertEqual(self.state()["rules"]["r1"]["guard"], "Bash(make deploy*)")
        self.assertIn("deny", self.bash("make deploy")[1])
        self.rename_folder()
        self.start()
        self.assertEqual(self.file_of("r1")[0], store.RULES_DIR + "/src-net.md")
        self.assertIn("deny", self.bash("make deploy")[1])
        self.write("src/net/v1/client.ts", "export function plainFetch() {}\n")
        self.start("s3")
        self.assertNotIn(RULE, self.live())
        self.assertIn(RULE, self.retired())
        self.assertQuiet(self.bash("make deploy", session="s3"))

    def test_a_rule_whose_scope_already_holds_the_new_place_stays_in_its_file(self):
        self.keep_api()
        self.write("src/api/v1/client.ts", "export function plainFetch() {}\n")
        self.write("src/api/v2/client.ts", "export function retryFetch() {}\n")
        self.start()
        self.assertEqual(self.file_of("r1")[0], store.RULES_DIR + "/src-api.md")
        self.assertEqual(self.state()["rules"]["r1"]["anchor"], "src/api/v2/client.ts::retryFetch")


if __name__ == "__main__":
    unittest.main()
