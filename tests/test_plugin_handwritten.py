"""Job 2's check of stale lines in a hand-written `CLAUDE.md` (DECISIONS.md, staleness and hand-written CLAUDE.md;
spec, job 2): backticked paths and commands that no longer match the project. A false "stale" tells Claude to
distrust a correct line, so every shape that isn't certain stays silent. Nothing here writes."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest

import plugin_support as ps
from nsit import expiry, handwritten, scrub


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-handwritten-")
        self.addCleanup(shutil.rmtree, self.root)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def stale(self, claude_md):
        self.write("CLAUDE.md", claude_md)
        return handwritten.stale_lines(self.root)

    def spans(self, claude_md):
        return [(s["line"], s["span"]) for s in self.stale(claude_md)]


class Paths(Base):
    def test_the_spec_example_a_moved_script(self):
        self.write("scripts/run_tests.py", "\n")
        found = self.stale("# Project\n\nRun the tests with `python3 tools/run_tests.py`.\n")
        self.assertEqual(
            found,
            [
                {
                    "file": "CLAUDE.md",
                    "line": 3,
                    "span": "python3 tools/run_tests.py",
                    "kind": "command",
                    "missing": "tools/run_tests.py",
                    "now": "scripts/run_tests.py",
                }
            ],
        )
        self.assertEqual(
            handwritten.context_line(found[0]),
            "`CLAUDE.md` line 3 names `python3 tools/run_tests.py`, but `tools/run_tests.py` is gone; "
            "`scripts/run_tests.py` exists. Don't rely on that part of the line, and tell the person.",
        )

    def test_a_copy_left_in_build_output_is_not_where_the_file_moved(self):
        # a stale build still holds a copy: the line's file is gone, and job 5 must not point the line at the build
        self.write("dist/scripts/deploy.sh", "\n")
        found = self.stale("# P\n\n- Deploy with `scripts/deploy.sh`.\n")
        self.assertEqual([(s["span"], s["missing"], s["now"]) for s in found], [("scripts/deploy.sh",) * 2 + (None,)])
        # a real move is still named next to the build copy
        self.write("tools/scripts/deploy.sh", "\n")
        found = self.stale("# P\n\n- Deploy with `scripts/deploy.sh`.\n")
        self.assertEqual([s["now"] for s in found], ["tools/scripts/deploy.sh"])

    def test_a_moved_folder_is_found_by_its_path_not_only_its_file_name(self):
        """A real project: the docs folder had moved, and its file's name was common, so the line was
        proposed for removal instead of the new place."""
        self.write("config/app.toml", "\n")
        self.write("site/docs/README.md", "\n")
        self.write("README.md", "\n")
        self.write("packages/core/README.md", "\n")
        found = self.stale("# P\n\n- Config is in `config/app.toml`; the guides start at `docs/README.md`.\n")
        self.assertEqual([(s["span"], s["now"]) for s in found], [("docs/README.md", "site/docs/README.md")])

    def test_a_path_whose_folder_is_found_in_two_places_names_neither(self):
        self.write("site/docs/README.md", "\n")
        self.write("old/docs/README.md", "\n")
        found = self.stale("# P\n\n- The guides start at `docs/README.md`.\n")
        self.assertEqual([(s["span"], s["now"]) for s in found], [("docs/README.md", None)])

    def test_a_folder_moved_up_to_the_root_counts_as_one_of_the_places(self):
        # a root-level copy must match "/docs/setup.md" too, or the other place alone is named
        self.write("docs/setup.md", "\n")
        self.write("packages/ui/docs/setup.md", "\n")
        found = self.stale("# P\n\n- Setup is in `apps/web/docs/setup.md`.\n")
        self.assertEqual([(s["span"], s["now"]) for s in found], [("apps/web/docs/setup.md", None)])

    def test_a_path_meant_inside_a_folder_the_line_names_is_not_stale(self):
        # a path is not flagged when the same line names the folder the file is in
        self.write("backend/manage.py", "\n")
        self.write("packages/web/src/App.tsx", "\n")
        text = (
            "In `backend/`, run `python manage.py test`.\n"
            "In packages/web, edit `src/App.tsx`.\n"
            "From ./backend run `./manage.py migrate`.\n"
        )
        self.assertEqual(self.spans(text), [])

    def test_a_moved_file_is_still_flagged_when_the_line_names_another_folder(self):
        self.write("backend/manage.py", "\n")
        self.write("other/backend/tools/x.py", "\n")
        text = (
            "In `frontend/`, run `python manage.py test`.\n"
            "In backend.py's folder, run `python manage.py test`.\n"
            "In other/backend, run `python3 tools/x.py`.\n"
        )
        self.assertEqual(self.spans(text), [(1, "python manage.py test"), (2, "python manage.py test")])

    def test_the_folder_counts_only_when_written_as_a_path(self):
        # a plain word ("the backend tests") is not the folder, only a path-like name is; nor is a longer path that
        # starts with it
        self.write("backend/manage.py", "\n")
        text = (
            "Run the backend tests with `python manage.py test`.\n"
            "See backend/notes.txt, then run `python manage.py test`.\n"
            "In `backend`, run `python manage.py test`.\n"
            "In backend/, run `python manage.py test`.\n"
        )
        self.assertEqual(self.spans(text), [(1, "python manage.py test"), (2, "python manage.py test")])

    def test_one_of_several_namesakes_in_the_named_folder_is_enough(self):
        self.write("backend/manage.py", "\n")
        self.write("other/manage.py", "\n")
        self.assertEqual(self.spans("In `backend`, run `python manage.py test`.\n"), [])
        self.assertEqual(self.spans("Run `python manage.py test`.\n"), [(1, "python manage.py test")])

    def test_a_file_elsewhere_whose_path_the_scrubber_would_change_is_not_named(self):
        # `now` reaches state.json, so it gets the same check as an anchor
        found = None
        for name in ("ghp_" + "a" * 36, "sk-" + "b" * 40):
            self.write(f"{name}/run_tests.py", "\n")
            found = self.stale("Run `python3 tools/run_tests.py`.\n")
            shutil.rmtree(os.path.join(self.root, name))
            with self.subTest(name=name[:4]):
                self.assertEqual([(f["missing"], f["now"]) for f in found], [("tools/run_tests.py", None)])

    def test_a_path_gone_everywhere(self):
        found = self.stale("Settings live in `config/settings.toml`.\n")
        self.assertEqual(
            (found[0]["kind"], found[0]["missing"], found[0]["now"]), ("path", "config/settings.toml", None)
        )
        self.assertEqual(
            handwritten.context_line(found[0]),
            "`CLAUDE.md` line 1 names `config/settings.toml`, which is gone. Don't rely on that part of the line, and tell the person.",
        )

    def test_paths_that_are_there_are_fine(self):
        self.write("src/api/client.ts", "\n")
        self.write("docs/guide.md", "\n")
        self.assertEqual(self.spans("See `src/api/client.ts`, `./docs/guide.md`, `src/api/` and `docs`.\n"), [])

    def test_a_bare_name_is_stale_only_when_no_file_has_that_name(self):
        self.write(".claude/agents/reviewer.md", "\n")
        self.write("tools/notes.txt", "\n")
        self.assertEqual(self.spans("Use `reviewer.md` and `notes.txt`; never `old_plan.md`.\n"), [(1, "old_plan.md")])

    def test_a_slash_path_without_an_extension_counts_only_under_a_folder_that_is_there(self):
        self.write("tools/x.py", "\n")
        found = self.spans("Push to `origin/main`; see `owner/repo`, `text/html`, `@types/node`; run `tools/deploy`.\n")
        self.assertEqual(found, [(1, "tools/deploy")])

    def test_shapes_that_stay_silent(self):
        text = (
            "`./try-plugin <folder>` and `.worklog/<time>-<a-few-words>.md` and `/Users/<name>/…`\n"
            "`~/.claude/settings.json` and `/checkpoint` and `https://example.com/a/b.py` and `src/**/*.ts`\n"
            "`3.8` and `os.path` and `e.g.` and `console.log` and `$HOME/x.py` and `{a,b}/c.py` and `../x/y.py`\n"
            "`retryFetch` and `-m unittest` and `a/b.py c/d.py` and `'quoted/x.py'` and `x/y.py | tail`\n"
        )
        self.assertEqual(self.spans(text), [])

    def test_fenced_code_is_not_read(self):
        self.assertEqual(self.spans("```\n`gone/x.py`\npython3 gone/y.py\n```\n~~~\n`gone/z.py`\n~~~\n"), [])
        self.assertEqual(self.spans("```bash\nx\n```\nThen `gone/x.py`.\n"), [(4, "gone/x.py")])

    def test_double_backticks_and_several_spans_on_a_line(self):
        self.assertEqual(self.spans("Use ``gone/a.py`` or `gone/b.py`.\n"), [(1, "gone/a.py"), (1, "gone/b.py")])


class Commands(Base):
    def test_a_project_script_run_with_dot_slash(self):
        self.write("test", "#!/bin/sh\n")
        self.write("scripts/deploy", "#!/bin/sh\n")
        found = self.stale("Run `./test`, then `./deploy --dry-run`.\n")
        self.assertEqual(
            [(f["span"], f["missing"], f["now"]) for f in found], [("./deploy --dry-run", "deploy", "scripts/deploy")]
        )

    def test_interpreters(self):
        self.write("tools/ok.py", "\n")
        found = self.spans(
            "`python3 tools/ok.py`, `node gone/a.js`, `bash gone/b.sh x`, `python3 -m unittest`, `python -c x`\n"
        )
        self.assertEqual(found, [(1, "node gone/a.js"), (1, "bash gone/b.sh x")])

    def test_npm_run(self):
        self.write("package.json", json.dumps({"scripts": {"test": "jest", "build": "tsc"}}))
        found = self.stale("`npm run build`, `npm run lint`, `npm run test -- --watch`, `npm test`\n")
        self.assertEqual([(f["span"], f["kind"]) for f in found], [("npm run lint", "script")])
        self.assertEqual(
            handwritten.context_line(found[0]),
            "`CLAUDE.md` line 1 names `npm run lint`, but `package.json` has no script `lint`. "
            "Don't rely on that part of the line, and tell the person.",
        )

    def test_npm_run_stays_silent_without_a_readable_package_json(self):
        self.assertEqual(self.spans("`npm run lint`\n"), [])
        self.write("package.json", "{not json")
        self.assertEqual(self.spans("`npm run lint`\n"), [])
        self.write("package.json", json.dumps({"scripts": ["lint"]}))
        self.assertEqual(self.spans("`npm run lint`\n"), [])

    def test_make(self):
        self.write(
            "Makefile", ".PHONY: test lint\n\ntest lint: deps\n\tpython3 -m unittest\nVAR := x\nbuild::\n\techo\n"
        )
        found = self.stale("`make test`, `make lint`, `make build`, `make docs`, `make -C sub x`, `make VAR=1`\n")
        self.assertEqual([(f["span"], f["kind"]) for f in found], [("make docs", "target")])
        self.assertEqual(
            handwritten.context_line(found[0]),
            "`CLAUDE.md` line 1 names `make docs`, but `Makefile` has no target `docs`. "
            "Don't rely on that part of the line, and tell the person.",
        )

    def test_make_stays_silent_when_it_cant_be_sure(self):
        self.assertEqual(self.spans("`make docs`\n"), [])  # no Makefile: it may be generated
        self.write("Makefile", "include common.mk\ntest:\n\techo\n")
        self.assertEqual(self.spans("`make docs`\n"), [])
        self.write("Makefile", "%:\n\techo\n")
        self.assertEqual(self.spans("`make docs`\n"), [])
        self.write("Makefile", "$(TARGETS):\n\techo\n")
        self.assertEqual(self.spans("`make docs`\n"), [])

    def test_npm_run_and_make_in_a_folder_the_line_names_stay_silent(self):
        # the folder rule (a line that names the folder) covers scripts and targets too, when that folder has its
        # own package.json or Makefile
        self.write("package.json", json.dumps({"scripts": {"test": "jest"}}))
        self.write("web/package.json", json.dumps({"scripts": {"dev": "vite"}}))
        self.write("Makefile", "test:\n\techo\n")
        self.write("backend/Makefile", "lint:\n\techo\n")
        text = (
            "In `web/`, run `npm run dev`.\n"
            "In backend/, run `make lint`.\n"
            "In the web app, run `npm run dev`.\n"
            "In `backend`, run `npm run dev`.\n"
            "In `docs/`, run `make lint`.\n"
        )
        self.assertEqual(self.spans(text), [(3, "npm run dev"), (4, "npm run dev"), (5, "make lint")])

    def test_gnumakefile_comes_first(self):
        self.write("GNUmakefile", "docs:\n\techo\n")
        self.write("Makefile", "test:\n\techo\n")
        self.assertEqual(self.spans("`make docs` and `make test`\n"), [(1, "make test")])


class Files(Base):
    def test_both_claude_md_files_are_read(self):
        self.write("CLAUDE.md", "`gone/a.py`\n")
        self.write(".claude/CLAUDE.md", "\n`gone/b.py`\n")
        self.assertEqual(
            [(s["file"], s["line"]) for s in handwritten.stale_lines(self.root)],
            [("CLAUDE.md", 1), (".claude/CLAUDE.md", 2)],
        )

    def test_no_claude_md_finds_nothing(self):
        self.assertEqual(handwritten.stale_lines(self.root), [])

    def test_a_symlinked_claude_md_is_not_read(self):
        outside = tempfile.mkdtemp(prefix="nsit-outside-")
        self.addCleanup(shutil.rmtree, outside)
        with open(os.path.join(outside, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("`gone/a.py`\n")
        os.symlink(os.path.join(outside, "CLAUDE.md"), os.path.join(self.root, "CLAUDE.md"))
        self.assertEqual(handwritten.stale_lines(self.root), [])

    def test_a_span_holding_a_secret_is_never_named(self):
        fakes = ps.fake_secrets()
        secret = fakes["github"]
        found = self.stale(f"`gone/{secret}.py` and `python3 gone/{secret}.py`\n")
        self.assertEqual(found, [])
        self.assertNotEqual(scrub.scrub(f"gone/{secret}.py"), f"gone/{secret}.py")

    def test_at_most_max_items(self):
        found = self.stale("".join(f"`gone/f{i}.py`\n" for i in range(handwritten.MAX_ITEMS + 5)))
        self.assertEqual(len(found), handwritten.MAX_ITEMS)

    def test_a_walk_cut_short_never_calls_a_path_gone(self):
        self.write("CLAUDE.md", "`gone/a.py` and `old_plan.md`\n")
        self.assertEqual(handwritten.stale_lines(self.root, expiry.Files(self.root, deadline=0)), [])

    def test_this_repos_own_claude_md_has_nothing_stale(self):
        # real hand-written text: placeholders, home paths, slash commands, scripts that are there
        self.assertEqual(handwritten.stale_lines(ps.REPO), [])


class ReviewFindings(Base):
    """Shapes easy to misread as stale (or as not stale), each pinned."""

    def test_dotted_code_names_stay_silent(self):
        text = "Guard with `threading.Lock`, not `asyncio.Lock`; call `response.json`, `mutex.lock`; use `next.js`.\n"
        self.assertEqual(self.spans(text), [])

    def test_a_bare_doc_or_config_name_still_counts(self):
        self.assertEqual(self.spans("See `old_plan.md` and `setup.cfg`.\n"), [(1, "old_plan.md"), (1, "setup.cfg")])

    def test_build_and_install_output_stays_silent(self):
        text = "`node dist/cli.js`, `./node_modules/.bin/eslint src`, `.venv/bin/python`, `web/build/app.js`\n"
        self.assertEqual(self.spans(text), [])

    def test_a_git_ignored_path_stays_silent(self):
        subprocess.run(["git", "init", "-q", self.root], capture_output=True, check=True)
        self.write(".gitignore", "generated/\n")
        self.assertEqual(
            self.spans("Run `python3 generated/api.py`; see `generated/api.py`; `gone/x.py`.\n"), [(1, "gone/x.py")]
        )

    def test_npm_run_and_make_with_options_stay_silent(self):
        self.write("package.json", json.dumps({"scripts": {"test": "jest"}}))
        self.write("Makefile", "test:\n\techo\n")
        self.assertEqual(self.spans("`npm run dev -w web`, `make docs -C sub`, `make docs -f other.mk`\n"), [])

    def test_an_unreadable_file_stays_silent(self):
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            self.skipTest("root reads any file")
        self.write("package.json", json.dumps({"scripts": {}}))
        self.write("Makefile", "test:\n\techo\n")
        for name in ("package.json", "Makefile"):
            os.chmod(os.path.join(self.root, name), 0)
        self.assertEqual(self.spans("`npm run lint` and `make docs`\n"), [])
        os.chmod(os.path.join(self.root, "CLAUDE.md"), 0)
        self.assertEqual(handwritten.stale_lines(self.root), [])


if __name__ == "__main__":
    unittest.main()
