"""Job 2's checks of when a rule ends (DECISIONS, "When a rule ends" and "Proof from the code"): `until` conditions
from the fixed list, checked with local git and the file system, and anchors found, moved or gone. Nothing here
writes: expiry.py only decides."""

import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import plugin_support as ps  # noqa: F401  (puts the plugin on the import path)
from nsit import expiry, scrub

TODAY = "2026-12-07"


def git(root, *args):
    """Run git in `root` with a fixed identity, failing the test on an error. Returns stdout."""
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX"):
        env.pop(k, None)
    out = subprocess.run(
        ["git", "-C", root, "-c", "user.name=Trial", "-c", "user.email=trial@example.invalid", *args],
        capture_output=True,
        text=True,
        env=env,
        check=True,
    )
    return out.stdout.strip()


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-expiry-")
        self.addCleanup(shutil.rmtree, self.root)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def repo(self):
        """A repo with one commit on a branch named `trunk` (never relying on git's default branch name)."""
        git(self.root, "init", "-q")
        git(self.root, "symbolic-ref", "HEAD", "refs/heads/trunk")
        self.write("a.txt", "one\n")
        git(self.root, "add", "a.txt")
        git(self.root, "commit", "-q", "-m", "one")

    def commit(self, rel, text):
        self.write(rel, text)
        git(self.root, "add", rel)
        git(self.root, "commit", "-q", "-m", rel)


class UserName(Base):
    """The name for a rule's source line: the project's git user name, or None."""

    def setUp(self):
        super().setUp()
        # this machine's own git identity must never reach a test; HOME too, for git before 2.32, which ignores
        # GIT_CONFIG_GLOBAL
        home = tempfile.mkdtemp(prefix="nsit-home-")
        self.addCleanup(shutil.rmtree, home)
        isolated = mock.patch.dict(
            os.environ,
            {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "HOME": home, "XDG_CONFIG_HOME": home},
        )
        isolated.start()
        self.addCleanup(isolated.stop)

    def test_the_projects_git_user_name(self):
        self.repo()
        git(self.root, "config", "user.name", "  Dana Reyes  ")
        self.assertEqual(expiry.user_name(self.root), "Dana Reyes")

    def test_a_name_that_is_not_utf8_is_read_without_a_crash(self):
        # older and Windows-made configs can hold Latin-1; a decode error crashed the Stop hook, so nothing was kept
        self.repo()
        with open(os.path.join(self.root, ".git", "config"), "ab") as f:
            f.write(b"[user]\n\tname = Jos\xe9 Garc\xeda\n")
        self.assertEqual(expiry.user_name(self.root), "Jos� Garc�a")

    def test_none_without_a_name_a_repo_or_git(self):
        self.assertIsNone(expiry.user_name(self.root))  # not a repo, and no global name
        self.repo()
        self.assertIsNone(expiry.user_name(self.root))  # a repo with no name set
        git(self.root, "config", "user.name", "Dana Reyes")
        with mock.patch.dict(os.environ, {"PATH": ""}):
            self.assertIsNone(expiry.user_name(self.root))  # git can't run


class Parse(unittest.TestCase):
    def test_the_fixed_list_in_its_forms(self):
        for given, kept in (
            ("date:2026-12-20", ("date", "2026-12-20")),
            (" Date: 2026-12-20 ", ("date", "2026-12-20")),
            ("branch-merged:redesign", ("branch-merged", "redesign")),
            ("branch-gone:feat/new-api", ("branch-gone", "feat/new-api")),
            ("path-exists:src/new_api.py", ("path-exists", "src/new_api.py")),
            ("path-gone:src/legacy/", ("path-gone", "src/legacy/")),
        ):
            with self.subTest(given=given):
                self.assertEqual(expiry.parse_until(given), kept)

    def test_anything_else_is_free_text(self):
        for given in ("the redesign ships", "date: next week", "branch-merged:", "path-gone", "until the cut-over"):
            with self.subTest(given=given):
                self.assertIsNone(expiry.parse_until(given))


class Until(Base):
    def test_a_date_is_met_on_the_day_and_after(self):
        self.assertEqual(expiry.check_until(self.root, "date:2026-12-08", TODAY)[0], "not met")
        status, reason = expiry.check_until(self.root, "date:2026-12-07", TODAY)
        self.assertEqual(status, "met")
        self.assertIn("2026-12-07", reason)
        self.assertEqual(expiry.check_until(self.root, "date:2026-01-01", TODAY)[0], "met")

    def test_a_date_that_is_no_date_is_asked_about(self):
        self.assertEqual(expiry.check_until(self.root, "date:2026-02-30", TODAY)[0], "ask")

    def test_free_text_is_asked_about_and_the_line_says_how_to_end_it(self):
        status, line = expiry.check_until(self.root, "the redesign ships", TODAY)
        self.assertEqual(status, "ask")
        self.assertEqual(
            expiry.ask_line("r7", line),
            'r7 lasts until the redesign ships; if that happened, end it with <nsit end="r7"></nsit>',
        )
        self.assertEqual(
            expiry.ask_line("r7", line, "Use the old checkout"),
            "rule r7 (Use the old checkout) lasts until the redesign ships; if that happened, end it with "
            '<nsit end="r7"></nsit>',
        )

    def test_paths(self):
        self.write("src/new_api.py", "x = 1\n")
        self.assertEqual(expiry.check_until(self.root, "path-exists:src/new_api.py", TODAY)[0], "met")
        self.assertEqual(expiry.check_until(self.root, "path-exists:src/other.py", TODAY)[0], "not met")
        self.assertEqual(expiry.check_until(self.root, "path-gone:src/legacy", TODAY)[0], "met")
        self.assertEqual(expiry.check_until(self.root, "path-gone:src", TODAY)[0], "not met")

    def test_a_path_outside_the_project_is_never_checked(self):
        outside = tempfile.mkdtemp(prefix="nsit-outside-")
        self.addCleanup(shutil.rmtree, outside)
        os.symlink(outside, os.path.join(self.root, "link"))
        for given in (
            "path-gone:/etc/hosts",
            "path-gone:../x",
            "path-gone:~/x",
            "path-exists:link/x",
            "path-gone:a/../../x",
        ):
            with self.subTest(given=given):
                self.assertEqual(expiry.check_until(self.root, given, TODAY)[0], "ask")

    def test_a_redacted_condition_is_asked_about_never_checked(self):
        self.assertEqual(expiry.check_until(self.root, "path-gone:" + scrub.REDACTED, TODAY)[0], "ask")

    def test_a_branch_that_starts_with_a_dash_is_never_passed_to_git(self):
        self.repo()
        for given in ("branch-gone:--output=x", "branch-merged:-x", "branch-gone:a..b", "branch-gone:a b"):
            with self.subTest(given=given):
                self.assertEqual(expiry.check_until(self.root, given, TODAY)[0], "ask")


class Branches(Base):
    def test_outside_a_repo_a_branch_condition_cant_be_told(self):
        status, reason = expiry.check_until(self.root, "branch-gone:redesign", TODAY)
        self.assertEqual(status, "unknown")
        self.assertIn("git", reason)

    def test_without_git_on_path_it_cant_be_told(self):
        self.repo()
        old = os.environ["PATH"]
        os.environ["PATH"] = self.root  # a folder with no git in it
        try:
            status, _ = expiry.check_until(self.root, "branch-gone:redesign", TODAY)
        finally:
            os.environ["PATH"] = old
        self.assertEqual(status, "unknown")

    def test_branch_gone(self):
        self.repo()
        git(self.root, "branch", "redesign")
        self.assertEqual(expiry.check_until(self.root, "branch-gone:redesign", TODAY)[0], "not met")
        git(self.root, "branch", "-D", "redesign")
        status, reason = expiry.check_until(self.root, "branch-gone:redesign", TODAY)
        self.assertEqual(status, "met")
        self.assertIn("redesign", reason)

    def test_a_branch_known_only_as_a_remote_one_is_not_gone(self):
        self.repo()
        head = git(self.root, "rev-parse", "HEAD")
        git(self.root, "update-ref", "refs/remotes/origin/feat/new-api", head)
        self.assertEqual(expiry.check_until(self.root, "branch-gone:feat/new-api", TODAY)[0], "not met")
        self.assertEqual(expiry.check_until(self.root, "branch-gone:new-api", TODAY)[0], "met")

    def test_branch_merged_into_head_or_a_local_main(self):
        self.repo()
        git(self.root, "checkout", "-q", "-b", "redesign")
        self.commit("b.txt", "two\n")
        # HEAD is never a target, and this repo has no main: never met, asked about at most
        self.assertNotEqual(expiry.check_until(self.root, "branch-merged:redesign", TODAY)[0], "met")
        git(self.root, "checkout", "-q", "trunk")
        self.assertNotEqual(expiry.check_until(self.root, "branch-merged:redesign", TODAY)[0], "met")
        git(self.root, "merge", "-q", "--no-ff", "-m", "merge", "redesign")
        # merged into a branch that isn't main: the plugin can't tell, so it asks
        status, what = expiry.check_until(self.root, "branch-merged:redesign", TODAY)
        self.assertEqual(status, "ask")
        self.assertIn("redesign", what)

    def test_merged_into_main_while_head_is_elsewhere(self):
        self.repo()
        git(self.root, "branch", "main")
        git(self.root, "checkout", "-q", "-b", "redesign")
        self.commit("b.txt", "two\n")
        git(self.root, "checkout", "-q", "main")
        git(self.root, "merge", "-q", "--no-ff", "-m", "merge", "redesign")
        git(self.root, "checkout", "-q", "trunk")
        self.assertEqual(expiry.check_until(self.root, "branch-merged:redesign", TODAY)[0], "ask")

    def test_a_fresh_branch_with_no_commits_is_not_merged(self):
        self.repo()
        git(self.root, "branch", "redesign")
        self.assertNotEqual(expiry.check_until(self.root, "branch-merged:redesign", TODAY)[0], "met")

    def test_a_merged_branch_that_was_deleted_is_asked_about(self):
        self.repo()
        status, line = expiry.check_until(self.root, "branch-merged:redesign", TODAY)
        self.assertEqual(status, "ask")
        self.assertIn("redesign", line)

    def test_a_remote_branch_counts_when_the_local_one_is_gone(self):
        self.repo()
        git(self.root, "checkout", "-q", "-b", "redesign")
        self.commit("b.txt", "two\n")
        tip = git(self.root, "rev-parse", "HEAD")
        git(self.root, "checkout", "-q", "trunk")
        git(self.root, "merge", "-q", "--no-ff", "-m", "merge", "redesign")
        git(self.root, "update-ref", "refs/remotes/origin/redesign", tip)
        git(self.root, "branch", "-D", "redesign")
        self.assertEqual(expiry.check_until(self.root, "branch-merged:redesign", TODAY)[0], "ask")

    def test_an_unborn_head_is_not_merged_into(self):
        git(self.root, "init", "-q")
        status, _ = expiry.check_until(self.root, "branch-merged:redesign", TODAY)
        self.assertNotEqual(status, "met")


class Anchors(Base):
    def setUp(self):
        super().setUp()
        # the folders git ignores come from git: keep the machine's own config and excludes file out of it, so a
        # global ignore listing build/ or dist/ can't change these results (slice 3's landing review, 8 Dec)
        home = tempfile.mkdtemp(prefix="nsit-home-")
        self.addCleanup(shutil.rmtree, home)
        isolated = {"HOME": home, "XDG_CONFIG_HOME": home, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        patcher = mock.patch.dict(os.environ, isolated)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_a_literal_in_its_own_file_is_found(self):
        self.write("shop/config.py", "LEGACY_ORDER_ROUTES = True\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"), ("found", "shop/config.py")
        )

    def test_a_literal_in_another_file_moves_the_anchor(self):
        self.write("shop/config.py", "DEBUG = False\n")
        self.write("shop/settings.py", "LEGACY_ORDER_ROUTES = True\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"), ("moved", "shop/settings.py")
        )
        self.assertEqual(
            expiry.moved_anchor("shop/config.py::LEGACY_ORDER_ROUTES", "shop/settings.py"),
            "shop/settings.py::LEGACY_ORDER_ROUTES",
        )

    def test_several_other_files_pick_the_first_in_path_order(self):
        self.write("shop/z.py", "LEGACY_ORDER_ROUTES = 1\n")
        self.write("shop/b/a.py", "LEGACY_ORDER_ROUTES = 1\n")
        self.write("shop/a.py", "LEGACY_ORDER_ROUTES = 1\n")
        self.assertEqual(expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"), ("moved", "shop/a.py"))

    def test_a_comment_naming_the_literal_counts_as_the_code(self):
        # a known limit: telling comments from code without
        # parsing each language retired rules whose code was still there, so a comment keeps the rule alive instead
        self.write("shop/config.py", "DEBUG = False\n")
        self.write("shop/notes.py", "# legacy route while LEGACY_ORDER_ROUTES is set\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"), ("moved", "shop/notes.py")
        )

    def test_gone_everywhere_retires_with_the_literal_named(self):
        self.write("shop/config.py", "DEBUG = False\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"), ("gone", "LEGACY_ORDER_ROUTES")
        )

    def test_build_output_never_keeps_an_anchor_alive(self):
        # a stale build still holds a deleted name: it is gone, not moved into the build
        self.write("shop/config.py", "DEBUG = False\n")
        for folder in ("dist", "build", "target", ".next", "vendor", "coverage", "dist/assets"):
            self.write(folder + "/bundle.js", "var LEGACY_ORDER_ROUTES = 1;\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"), ("gone", "LEGACY_ORDER_ROUTES")
        )
        # a bare path: a namesake in build output isn't where the file went
        self.write("dist/legacy_routes.py", "x = 1\n")
        self.assertEqual(expiry.check_anchor(self.root, "shop/legacy_routes.py"), ("gone", "shop/legacy_routes.py"))

    def test_a_build_bundle_too_big_to_read_doesnt_make_the_search_incomplete(self):
        self.write("shop/config.py", "DEBUG = False\n")
        self.write("dist/bundle.js", "x" * (expiry.MAX_READ + 1))
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"), ("gone", "LEGACY_ORDER_ROUTES")
        )

    def test_only_top_level_build_folders_are_skipped(self):
        # a source package named like build output, below the top, is code: the anchor moved there
        self.write("shop/config.py", "DEBUG = False\n")
        self.write("src/pkg/build/config.py", "LEGACY_ORDER_ROUTES = True\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"), ("moved", "src/pkg/build/config.py")
        )
        self.write("web/vendor/legacy_routes.py", "x = 1\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/legacy_routes.py"), ("moved", "web/vendor/legacy_routes.py")
        )

    def test_a_folder_git_ignores_at_any_depth_never_keeps_an_anchor_alive(self):
        # the person, 8 Dec: a build folder below the top, like packages/web/dist, still counted as where an anchor
        # moved. Any folder git ignores is skipped, at any depth, through any .gitignore
        self.repo()
        self.write(".gitignore", "dist/\n")
        self.write("packages/api/.gitignore", "out/\n")
        self.write("shop/config.py", "DEBUG = False\n")
        self.write("packages/web/dist/bundle.js", "var LEGACY_ORDER_ROUTES = 1;\n")
        self.write("packages/api/out/main.js", "var LEGACY_ORDER_ROUTES = 1;\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"), ("gone", "LEGACY_ORDER_ROUTES")
        )
        # a bare path: a namesake in an ignored folder isn't where the file went
        self.write("packages/web/dist/legacy_routes.py", "x = 1\n")
        self.assertEqual(expiry.check_anchor(self.root, "shop/legacy_routes.py"), ("gone", "shop/legacy_routes.py"))
        # a folder git doesn't ignore, named like build output, is still code
        self.write("packages/lib/build/config.py", "LEGACY_ORDER_ROUTES = True\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES"),
            ("moved", "packages/lib/build/config.py"),
        )

    def test_the_ignored_folder_list_never_fetches_in_a_partial_clone(self):
        # slice 3's landing review, 8 Dec (an escape): in a sparse partial clone, `ls-files --exclude-standard` reads
        # a skipped folder's .gitignore from its index blob, and a blob that isn't local is fetched from the remote.
        # The plugin never reaches the network (§18)
        source = os.path.join(self.root, "source")
        os.makedirs(source)
        git(source, "init", "-q")
        git(source, "config", "uploadpack.allowFilter", "true")
        for rel, text in (("shop/config.py", "DEBUG = False\n"), ("pkg/.gitignore", "dist/\n"), ("pkg/a.py", "x\n")):
            path = os.path.join(source, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        git(source, "add", "-A")
        git(source, "commit", "-q", "-m", "one")
        clone = os.path.join(self.root, "clone")
        git(self.root, "clone", "-q", "--filter=blob:none", "--sparse", "file://" + source, clone)
        git(clone, "sparse-checkout", "set", "shop")
        os.makedirs(os.path.join(clone, "pkg", "dist"))
        with open(os.path.join(clone, "pkg", "dist", "bundle.js"), "w", encoding="utf-8") as f:
            f.write("var LEGACY_ORDER_ROUTES = 1;\n")
        packs = os.path.join(clone, ".git", "objects", "pack")
        before = sorted(os.listdir(packs))
        expiry.Files(clone).ignored()
        expiry.check_anchor(clone, "shop/config.py::LEGACY_ORDER_ROUTES")
        self.assertEqual(sorted(os.listdir(packs)), before)  # nothing was fetched
        # a git older than 2.44 ignores GIT_NO_LAZY_FETCH (simulated: removed), so the partial-clone skip alone
        # must keep the list from being asked for
        real = expiry._git_env

        def older():
            env = real()
            env.pop("GIT_NO_LAZY_FETCH", None)
            return env

        with mock.patch.object(expiry, "_git_env", older):
            self.assertEqual(expiry.Files(clone).ignored(), frozenset())
            expiry.check_anchor(clone, "shop/config.py::LEGACY_ORDER_ROUTES")
        self.assertEqual(sorted(os.listdir(packs)), before)

    def test_the_ignored_folder_that_holds_the_anchors_own_file_is_still_searched(self):
        self.repo()
        self.write(".gitignore", "dist/\n")
        self.write("packages/web/dist/rules.js", "var DEBUG = false;\n")
        self.write("packages/web/dist/other.js", "var LEGACY_ORDER_ROUTES = 1;\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "packages/web/dist/rules.js::LEGACY_ORDER_ROUTES"),
            ("moved", "packages/web/dist/other.js"),
        )
        self.write("packages/web/dist/sub/legacy_routes.py", "x = 1\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "packages/web/dist/legacy_routes.py"),
            ("moved", "packages/web/dist/sub/legacy_routes.py"),
        )

    def test_an_anchor_in_a_build_folder_still_moves_within_it(self):
        # the folder that holds the anchor's own file is never skipped: the code lives there
        self.write("build/rules.py", "DEBUG = False\n")
        self.write("build/other.py", "LEGACY_ORDER_ROUTES = True\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "build/rules.py::LEGACY_ORDER_ROUTES"), ("moved", "build/other.py")
        )
        self.write("build/sub/legacy_routes.py", "x = 1\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "build/legacy_routes.py"), ("moved", "build/sub/legacy_routes.py")
        )

    def test_a_folder_named_like_build_output_still_counts_by_its_own_path(self):
        # only the search elsewhere skips them: an anchor in such a folder is still found where it is
        self.write("build/rules.py", "LEGACY_ORDER_ROUTES = True\n")
        self.assertEqual(
            expiry.check_anchor(self.root, "build/rules.py::LEGACY_ORDER_ROUTES"), ("found", "build/rules.py")
        )
        self.write("shop/builders.py", "x = 1\n")
        self.assertEqual(expiry.check_anchor(self.root, "shop/builders.py"), ("found", "shop/builders.py"))

    def test_the_plugins_own_files_and_docs_never_keep_an_anchor_alive(self):
        # the kept rule's text and state.json name the literal; a README mentioning it isn't code
        self.write("shop/config.py", "DEBUG = False\n")
        self.write(".claude/rules/nsit/project.md", "- Use /legacy/orders/ while LEGACY_ORDER_ROUTES is set\n")
        self.write(".claude/never-say-it-twice/state.json", '{"anchor": "shop/config.py::LEGACY_ORDER_ROUTES"}\n')
        self.write("README.md", "LEGACY_ORDER_ROUTES switches the routes.\n")
        self.write("CLAUDE.md", "LEGACY_ORDER_ROUTES\n")
        self.write(".git/config", "LEGACY_ORDER_ROUTES\n")
        self.write("node_modules/x/index.js", "LEGACY_ORDER_ROUTES\n")
        self.assertEqual(expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES")[0], "gone")

    def test_a_doc_that_is_the_anchors_own_file_still_counts(self):
        self.write("docs/flags.md", "LEGACY_ORDER_ROUTES\n")
        self.assertEqual(expiry.check_anchor(self.root, "docs/flags.md::LEGACY_ORDER_ROUTES")[0], "found")

    def test_secret_files_are_never_read(self):
        self.write("shop/config.py", "DEBUG = False\n")
        self.write(".env", "LEGACY_ORDER_ROUTES=1\n")
        self.assertEqual(expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES")[0], "gone")

    def test_a_symlink_is_never_followed(self):
        outside = tempfile.mkdtemp(prefix="nsit-outside-")
        self.addCleanup(shutil.rmtree, outside)
        with open(os.path.join(outside, "x.py"), "w", encoding="utf-8") as f:
            f.write("LEGACY_ORDER_ROUTES\n")
        os.symlink(outside, os.path.join(self.root, "linked"))
        os.symlink(os.path.join(outside, "x.py"), os.path.join(self.root, "y.py"))
        self.assertEqual(expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES")[0], "gone")
        self.assertEqual(expiry.check_anchor(self.root, "linked/x.py::LEGACY_ORDER_ROUTES")[0], "unknown")

    def test_a_bare_path(self):
        self.write("tools/run_tests.py", "\n")
        self.assertEqual(expiry.check_anchor(self.root, "tools/run_tests.py"), ("found", "tools/run_tests.py"))
        self.assertEqual(expiry.check_anchor(self.root, "scripts/run_tests.py"), ("moved", "tools/run_tests.py"))
        self.assertEqual(expiry.check_anchor(self.root, "scripts/other.py"), ("gone", "scripts/other.py"))

    def test_an_unusable_anchor_never_retires(self):
        self.write("shop/config.py", "DEBUG = False\n")
        for anchor in (
            "shop/config.py::" + scrub.REDACTED,
            "shop/config.py::ab",
            "/etc/hosts::root",
            "../x.py::LEGACY",
            "",
            "shop/config.py::two\nlines",
        ):
            with self.subTest(anchor=anchor):
                self.assertEqual(expiry.check_anchor(self.root, anchor)[0], "unknown")

    def test_a_walk_that_runs_out_of_time_never_retires(self):
        self.write("shop/config.py", "DEBUG = False\n")
        index = expiry.Files(self.root, deadline=0)
        self.assertEqual(expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES", index)[0], "unknown")
        self.assertEqual(expiry.check_anchor(self.root, "shop/gone.py", index)[0], "unknown")

    def test_anchored_at_finds_the_rules_on_a_file(self):
        rules = {
            "r1": {"anchor": "shop/config.py::LEGACY_ORDER_ROUTES"},
            "r2": {"anchor": "./shop/config.py"},
            "r3": {"anchor": "shop/other.py::X_Y"},
            "r4": {"anchor": None},
            "r5": "not an entry",
        }
        self.assertEqual(expiry.anchored_at(rules, "shop/config.py"), ["r1", "r2"])


class Review(Base):
    def test_one_decision_per_rule_that_needs_one(self):
        self.write("shop/settings.py", "LEGACY_ORDER_ROUTES = True\n")
        rules = {
            "r1": {"until": "date:2026-12-01"},
            "r2": {"until": "the redesign ships"},
            "r3": {"anchor": "shop/config.py::LEGACY_ORDER_ROUTES"},
            "r4": {"anchor": "shop/config.py::NEW_CHECKOUT_FLAG"},
            "r10": {"until": "date:2027-01-01", "anchor": "shop/settings.py::LEGACY_ORDER_ROUTES"},
            "r11": {"until": "branch-gone:redesign"},
            "junk": {"until": "date:2026-12-01"},
            "r12": None,
        }
        self.assertEqual(
            expiry.review(self.root, rules, TODAY),
            [
                {"id": "r1", "action": "retire", "reason": "its end date 2026-12-01 has come"},
                {
                    "id": "r2",
                    "action": "ask",
                    "until": "the redesign ships",
                    "line": 'r2 lasts until the redesign ships; if that happened, end it with <nsit end="r2"></nsit>',
                },
                {
                    "id": "r3",
                    "action": "move",
                    "path": "shop/settings.py",
                    "anchor": "shop/settings.py::LEGACY_ORDER_ROUTES",
                },
                {"id": "r4", "action": "retire", "reason": "`NEW_CHECKOUT_FLAG` no longer in code"},
                {
                    "id": "r11",
                    "action": "unchecked",
                    "reason": "not a git repository, so branch-gone:redesign can't be checked",
                },
            ],
        )

    def test_an_expired_rule_is_not_also_checked_for_its_anchor(self):
        rules = {"r1": {"until": "date:2026-12-01", "anchor": "shop/config.py::GONE_FLAG"}}
        self.assertEqual([d["action"] for d in expiry.review(self.root, rules, TODAY)], ["retire"])


class ReviewFindings(Base):
    """Edge cases of `branch-merged`, each pinned. A merge into main ends the rule by itself
    (`test_plugin_branch_merged.py`); a repo with no main, or a rule with no branch record, is asked about:
    each case here must still never read as met."""

    def test_a_stacked_branch_under_head_is_not_merged(self):
        self.repo()
        git(self.root, "checkout", "-q", "-b", "feature-a")
        self.commit("b.txt", "a\n")
        git(self.root, "checkout", "-q", "-b", "feature-b")
        self.commit("c.txt", "b\n")
        self.assertNotEqual(expiry.check_until(self.root, "branch-merged:feature-a", TODAY)[0], "met")

    def test_a_branch_with_no_commits_of_its_own_is_not_merged_after_trunk_moves_on(self):
        self.repo()
        git(self.root, "branch", "feature-x")
        self.commit("b.txt", "two\n")
        self.assertNotEqual(expiry.check_until(self.root, "branch-merged:feature-x", TODAY)[0], "met")

    def test_a_branch_with_no_commits_of_its_own_is_not_merged_when_another_branch_merges_main_in(self):
        # feature-a sits on main's own line, and feature-b reaches it through a merge
        self.repo()
        git(self.root, "branch", "main")
        git(self.root, "checkout", "-q", "-b", "feature-b")
        self.commit("b.txt", "b1\n")
        git(self.root, "checkout", "-q", "main")
        self.commit("m.txt", "m1\n")
        git(self.root, "branch", "feature-a")
        git(self.root, "checkout", "-q", "feature-b")
        git(self.root, "merge", "-q", "--no-ff", "-m", "catch up", "main")
        self.assertNotEqual(expiry.check_until(self.root, "branch-merged:feature-a", TODAY)[0], "met")

    def test_a_fast_forward_merge_with_nothing_recorded_is_asked_about(self):
        # with no branch record the plugin can't tell a merged branch from one with no work of its own
        self.repo()
        git(self.root, "checkout", "-q", "-b", "redesign")
        self.commit("b.txt", "two\n")
        git(self.root, "checkout", "-q", "trunk")
        git(self.root, "merge", "-q", "--ff-only", "redesign")
        self.assertEqual(expiry.check_until(self.root, "branch-merged:redesign", TODAY)[0], "ask")

    def test_a_branch_named_with_its_remote(self):
        self.repo()
        git(self.root, "checkout", "-q", "-b", "feature-y")
        self.commit("b.txt", "two\n")
        tip = git(self.root, "rev-parse", "HEAD")
        git(self.root, "checkout", "-q", "trunk")
        git(self.root, "update-ref", "refs/remotes/origin/feature-y", tip)
        git(self.root, "branch", "-D", "feature-y")
        self.assertEqual(expiry.check_until(self.root, "branch-gone:origin/feature-y", TODAY)[0], "not met")
        self.assertNotEqual(expiry.check_until(self.root, "branch-merged:origin/feature-y", TODAY)[0], "met")
        git(self.root, "merge", "-q", "--no-ff", "-m", "merge", "origin/feature-y")
        self.assertEqual(expiry.check_until(self.root, "branch-merged:origin/feature-y", TODAY)[0], "ask")

    # A tip reached only through a merge's second parent, before the branch is in main. Each case must never
    # retire the rule; at most the user is asked.
    def assert_never_retired(self, name):
        self.assertNotEqual(expiry.check_until(self.root, f"branch-merged:{name}", TODAY)[0], "met")
        rules = {"r1": {"until": f"branch-merged:{name}"}}
        self.assertNotIn("retire", [d["action"] for d in expiry.review(self.root, rules, TODAY)])

    def test_a_stacked_branch_updated_by_merging_its_base_in_is_never_retired(self):
        self.repo()
        git(self.root, "checkout", "-q", "-b", "feature-a")
        self.commit("a.txt", "a1\n")
        git(self.root, "checkout", "-q", "-b", "feature-b")
        self.commit("b.txt", "b1\n")
        git(self.root, "checkout", "-q", "feature-a")
        self.commit("a.txt", "a2\n")
        git(self.root, "checkout", "-q", "feature-b")
        git(self.root, "merge", "-q", "--no-ff", "-m", "update branch", "feature-a")
        self.assert_never_retired("feature-a")

    def test_a_branch_started_from_a_base_outside_the_targets_is_never_retired(self):
        self.repo()
        git(self.root, "checkout", "-q", "-b", "develop")
        self.commit("d.txt", "d1\n")
        git(self.root, "branch", "feature-a")
        git(self.root, "checkout", "-q", "trunk")
        git(self.root, "checkout", "-q", "-b", "feature-b")
        self.commit("b.txt", "b1\n")
        git(self.root, "merge", "-q", "--no-ff", "-m", "catch up", "develop")
        self.assert_never_retired("feature-a")

    def test_main_fast_forwarded_through_a_catch_up_merge_is_never_retired(self):
        self.repo()
        git(self.root, "branch", "main")
        git(self.root, "checkout", "-q", "-b", "feature-b")
        self.commit("b.txt", "b1\n")
        git(self.root, "checkout", "-q", "main")
        self.commit("m.txt", "m1\n")
        git(self.root, "branch", "feature-a")
        git(self.root, "checkout", "-q", "feature-b")
        git(self.root, "merge", "-q", "--no-ff", "-m", "catch up", "main")
        git(self.root, "checkout", "-q", "main")
        git(self.root, "merge", "-q", "--ff-only", "feature-b")
        self.assert_never_retired("feature-a")

    def test_an_anchor_on_a_secret_file_never_reads_it(self):
        self.write(".env", "TOKEN=abcdef\n")
        self.assertEqual(expiry.check_anchor(self.root, ".env::abcdef")[0], "unknown")
        self.assertEqual(expiry.check_anchor(self.root, ".env"), ("found", ".env"))
        # a case-insensitive file system opens `.env` for `.ENV`
        self.write("server.pem", "abcdef\n")
        for anchor in (".ENV::abcdef", "Server.PEM::abcdef", "ID_RSA::abcdef"):
            with self.subTest(anchor=anchor):
                self.assertEqual(expiry.check_anchor(self.root, anchor)[0], "unknown")

    def test_a_path_that_could_open_or_close_a_comment_is_asked_about(self):
        self.assertEqual(expiry.check_until(self.root, "path-gone:x-->y", TODAY)[0], "ask")
        self.assertNotIn("-->", expiry.ask_line("r1", "path-gone:x-->y"))

    def test_a_move_to_a_path_that_could_close_a_comment_is_not_made(self):
        self.write("shop/a-->b.py", "LEGACY_ORDER_ROUTES = 1\n")
        self.assertEqual(expiry.check_anchor(self.root, "shop/config.py::LEGACY_ORDER_ROUTES")[0], "unknown")

    def test_a_bare_path_with_several_namesakes_is_not_moved(self):
        self.write("pkg/core/__init__.py", "\n")
        self.write("pkg/api/__init__.py", "\n")
        self.assertEqual(expiry.check_anchor(self.root, "pkg/legacy/__init__.py")[0], "unknown")

    def test_git_shares_the_reviews_deadline(self):
        self.repo()
        rules = {"r1": {"until": "branch-gone:redesign"}, "r2": {"until": "date:2026-12-01"}}
        self.assertEqual(
            [(d["id"], d["action"]) for d in expiry.review(self.root, rules, TODAY, deadline=0)],
            [("r1", "unchecked"), ("r2", "retire")],
        )


if __name__ == "__main__":
    unittest.main()
