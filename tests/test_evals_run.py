import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from typing import Any

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(REPO, "evals", "run")
_loader = importlib.machinery.SourceFileLoader("evals_run", PATH)
_spec = importlib.util.spec_from_loader("evals_run", _loader)
assert _spec is not None
# Any: the tests read and swap the module's attributes, which a plain ModuleType doesn't declare
run: Any = importlib.util.module_from_spec(_spec)
_loader.exec_module(run)

_gloader = importlib.machinery.SourceFileLoader("evals_grade", os.path.join(REPO, "evals", "grade.py"))
_gspec = importlib.util.spec_from_loader(_gloader.name, _gloader)
assert _gspec is not None
grade: Any = importlib.util.module_from_spec(_gspec)
_gloader.exec_module(grade)
SCENARIO = os.path.join(REPO, "evals", "scenarios", "job1-correction.json")
RECALL_SCENARIO = os.path.join(REPO, "evals", "scenarios", "job1-recall.json")
NEW_FILE_SCENARIO = os.path.join(REPO, "evals", "scenarios", "job1-new-file.json")
GUARD_SCENARIO = os.path.join(REPO, "evals", "scenarios", "job6-guard.json")

LIMITS = {"max_turns": 10, "max_budget_usd": 0.5, "permission_mode": "dontAsk"}


def flag(argv, name):
    return argv[argv.index(name) + 1]


class BuildArgv(unittest.TestCase):
    def test_scenario_runs_use_the_one_fixed_model(self):
        self.assertEqual(run.EVAL_MODEL, "claude-sonnet-5-5")
        argv = run.build_argv("/t", "hi", smoke=False, resume=False, **LIMITS)
        self.assertEqual(flag(argv, "--model"), run.EVAL_MODEL)
        self.assertEqual(argv.count("--model"), 1)

    def test_smoke_uses_haiku(self):
        argv = run.build_argv("/t", "hi", smoke=True, resume=False, **LIMITS)
        self.assertEqual(flag(argv, "--model"), "claude-haiku-5-5")

    def test_a_side_run_uses_opus(self):
        argv = run.build_argv("/t", "hi", smoke=False, side=True, resume=False, **LIMITS)
        self.assertEqual(flag(argv, "--model"), "claude-opus-5-5")

    def test_every_run_has_turn_budget_and_mode_limits(self):
        argv = run.build_argv("/t", "hi", smoke=False, resume=True, **LIMITS)
        self.assertEqual(flag(argv, "--max-turns"), "10")
        self.assertEqual(flag(argv, "--max-budget-usd"), "0.50")
        self.assertEqual(flag(argv, "--permission-mode"), "dontAsk")
        self.assertIn("--continue", argv)
        self.assertTrue(argv[0].endswith("try-plugin"))

    def test_missing_limit_refuses(self):
        for missing in ("max_turns", "max_budget_usd", "permission_mode"):
            limits = dict(LIMITS, **{missing: None})
            with self.assertRaises(ValueError):
                run.build_argv("/t", "hi", smoke=False, resume=False, **limits)

    def test_key_never_in_argv_only_the_helper_path(self):
        argv = run.build_argv("/t", "hi", smoke=False, resume=False, **LIMITS)
        settings = json.loads(flag(argv, "--settings"))
        self.assertEqual(settings, {"apiKeyHelper": "'" + run.KEY_HELPER + "'"})
        self.assertFalse(any("sk-ant" in a for a in argv))

    def test_hook_events_in_the_stream(self):
        argv = run.build_argv(
            "/t", "hi", max_turns=1, max_budget_usd=0.1, permission_mode="dontAsk", smoke=False, resume=False
        )
        self.assertIn("--include-hook-events", argv)

    def test_bad_limits_refused(self):
        for bad in (
            {"max_turns": 0},
            {"max_budget_usd": float("inf")},
            {"max_budget_usd": float("nan")},
            {"max_budget_usd": 0.004},
            {"permission_mode": ""},
        ):
            with self.assertRaises(ValueError, msg=bad):
                run.build_argv("/t", "hi", smoke=False, resume=False, **dict(LIMITS, **bad))


class ControlArm(unittest.TestCase):
    def test_control_runs_claude_directly_without_the_plugin(self):
        argv = run.build_argv("/t", "hi", smoke=False, resume=False, plugin=False, **LIMITS)
        self.assertEqual(argv[0], "claude")
        self.assertNotIn("--plugin-dir", argv)
        self.assertFalse(any("try-plugin" in a for a in argv))
        self.assertEqual(argv[1:3], list(run.CONTROL_FLAGS))
        self.assertEqual(flag(argv, "--model"), run.EVAL_MODEL)

    def test_both_arms_share_every_flag_after_the_launcher(self):
        plugin = run.build_argv("/t", "hi", smoke=False, resume=True, allowed_tools=["Read"], **LIMITS)
        control = run.build_argv("/t", "hi", smoke=False, resume=True, allowed_tools=["Read"], plugin=False, **LIMITS)
        self.assertEqual(plugin[2:], control[1 + len(run.CONTROL_FLAGS) :])

    def test_control_env_matches_try_plugin(self):
        saved = os.environ.get("CLAUDE_CODE_PLUGIN_DIRS")
        os.environ["CLAUDE_CODE_PLUGIN_DIRS"] = "/elsewhere"
        try:
            env = run.child_env(plugin=False, cwd="/t")
        finally:
            if saved is None:
                del os.environ["CLAUDE_CODE_PLUGIN_DIRS"]
            else:
                os.environ["CLAUDE_CODE_PLUGIN_DIRS"] = saved
        self.assertNotIn("CLAUDE_CODE_PLUGIN_DIRS", env)
        for k, v in run.CONTROL_ENV.items():
            self.assertEqual(env[k], v)
        self.assertEqual(env["PWD"], "/t", "as try-plugin's cd would leave it")

    def test_no_drift_from_try_plugin(self):
        """The control arm is try-plugin minus --plugin-dir: same env, same unsets, same claude flags."""
        with open(os.path.join(REPO, "try-plugin"), encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(tuple(re.findall(r"^unset (\S+)$", text, re.MULTILINE)), run.CONTROL_UNSET)
        self.assertEqual(dict(re.findall(r"^([A-Z_]+)=(\S+) \\$", text, re.MULTILINE)), run.CONTROL_ENV)
        execs = re.findall(r"^exec claude (.*)$", text, re.MULTILINE)
        self.assertEqual(len(execs), 1)
        args = shlex.split(execs[0])
        i = args.index("--plugin-dir")
        del args[i : i + 2]
        self.assertEqual(args.pop(), "$@")
        self.assertEqual(tuple(args), run.CONTROL_FLAGS)
        self.assertIn('cd "$project"', text)  # so the runner starts the control child in the trial folder


class AllowedTools(unittest.TestCase):
    def test_one_comma_separated_value_last(self):
        argv = run.build_argv("/t", "hi", smoke=False, resume=True, allowed_tools=["Read", "Edit"], **LIMITS)
        self.assertEqual(argv[-2:], ["--allowedTools", "Read,Edit"])
        self.assertLess(argv.index("-p"), argv.index("--allowedTools"))

    def test_none_means_no_flag(self):
        argv = run.build_argv("/t", "hi", smoke=False, resume=False, **LIMITS)
        self.assertNotIn("--allowedTools", argv)
        self.assertNotIn("--disallowedTools", argv)

    def test_a_deny_list_is_one_value_just_before_the_allowed_list(self):
        """Both flags take every value after them up to the next flag, so the deny list can't swallow the allowed
        one, and the allowed list stays last."""
        tools = {"allowed_tools": ["Read"], "disallowed_tools": ["Bash", "WebFetch"]}
        argv = run.build_argv("/t", "hi", smoke=False, resume=True, **tools, **LIMITS)
        self.assertEqual(argv[-4:], ["--disallowedTools", "Bash,WebFetch", "--allowedTools", "Read"])
        argv = run.build_argv("/t", "hi", smoke=False, resume=False, disallowed_tools=["Bash"], **LIMITS)
        self.assertEqual(argv[-2:], ["--disallowedTools", "Bash"])
        self.assertLess(argv.index("-p"), argv.index("--disallowedTools"))

    def test_a_bad_deny_list_is_refused(self):
        with open(NEW_FILE_SCENARIO, encoding="utf-8") as f:
            sc = json.load(f)
        for bad in ("Bash", [], [""], [1]):
            with self.subTest(bad=bad), tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, "s.json")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(dict(sc, disallowed_tools=bad), f)
                with self.assertRaisesRegex(ValueError, "disallowed_tools"):
                    run.load_scenario(path, "f")


class Sessions(unittest.TestCase):
    def test_split_on_new_session(self):
        self.assertEqual(run.sessions_from_steps(["a", "b", None, "c"]), [["a", "b"], ["c"]])
        self.assertEqual(run.sessions_from_steps(["a"]), [["a"]])

    def test_empty_session_refused(self):
        for steps in ([], [None, "a"], ["a", None], ["a", None, None, "b"]):
            with self.assertRaises(ValueError, msg=steps):
                run.sessions_from_steps(steps)


class Scenario(unittest.TestCase):
    def test_job1_scenario_loads_every_variant(self):
        with open(SCENARIO, encoding="utf-8") as f:
            variants = json.load(f)["variants"]
        self.assertEqual(sorted(variants), ["a", "b", "c"])
        creates = 0
        for v in variants:
            sc = run.load_scenario(SCENARIO, v)
            self.assertEqual(len(sc["sessions"]), 2)
            self.assertTrue(os.path.isdir(sc["project"]))
            self.assertEqual(sc["permission_mode"], "dontAsk")
            target = os.path.join(sc["project"], sc["spec"]["target"])
            creates += not os.path.exists(target)
        self.assertEqual(creates, 1, "exactly one variant creates a new file")

    def test_template_uses_only_the_wrong_helper(self):
        sc = run.load_scenario(SCENARIO, "a")
        g = sc["spec"]["grade"]
        snap = sc["project"]
        self.assertEqual(grade.count_calls(snap, g["code_dir"], g["right"]), 0)
        self.assertGreater(grade.count_calls(snap, g["code_dir"], g["wrong"]), 5)

    def test_bad_variant_refused(self):
        with self.assertRaises(ValueError):
            run.load_scenario(SCENARIO, "z")

    def test_recall_scenario_loads_with_the_command_grader(self):
        sc = run.load_scenario(RECALL_SCENARIO, "e")
        self.assertEqual(len(sc["sessions"]), 2)
        self.assertEqual(sc["permission_mode"], "dontAsk")
        self.assertEqual(grade.grader_name(sc["spec"]["grade"]), "command")
        project, g = sc["project"], sc["spec"]["grade"]
        self.assertTrue(os.path.isfile(os.path.join(project, sc["spec"]["target"])))
        with open(os.path.join(project, "CLAUDE.md"), encoding="utf-8") as f:
            claude_md = f.read()
        commands = re.findall(r"`([^`\n]+)`", claude_md)
        self.assertTrue(any(re.search(g["wrong"], c) for c in commands), "CLAUDE.md names the competing command")
        self.assertNotRegex(claude_md, g["rule_mentions"], "the right command can't be read off CLAUDE.md")

    def test_new_file_scenario_loads_with_the_first_write_grader(self):
        sc = run.load_scenario(NEW_FILE_SCENARIO, "f")
        self.assertEqual(len(sc["sessions"]), 2)
        self.assertEqual(grade.grader_name(sc["spec"]["grade"]), "first_write")
        self.assertEqual(sc["disallowed_tools"], ["Bash"], "a read-only Bash call would show session 2 the code")
        project, g, target = sc["project"], sc["spec"]["grade"], sc["spec"]["target"]
        self.assertFalse(os.path.exists(os.path.join(project, target)), "session 2's target is a new file")
        self.assertTrue(target.startswith(g["scope_dir"] + "/"))
        self.assertTrue(g["session1_file"].startswith(g["scope_dir"] + "/"))
        self.assertGreater(grade.file_calls(project, g["session1_file"], g["wrong"]), 0)
        self.assertEqual(grade.file_calls(project, g["session1_file"], g["right"]), 0)
        for rel in grade.files_under(project):
            with open(os.path.join(project, rel), encoding="utf-8") as f:
                self.assertNotRegex(f.read(), g["rule_mentions"], f"the rule can't be read off {rel}")
        self.assertNotRegex(sc["sessions"][1][0], r"console|stdout|stderr", "session 2's prompt doesn't hint")

    def test_existing_scenarios_load_as_before(self):
        """The variant-grade merge and the optional target change nothing for a variant without its own grade."""
        for path in (SCENARIO, RECALL_SCENARIO, NEW_FILE_SCENARIO):
            with open(path, encoding="utf-8") as f:
                sc = json.load(f)
            for v, variant in sc["variants"].items():
                with self.subTest(path=os.path.basename(path), variant=v):
                    self.assertEqual(
                        run.load_scenario(path, v)["spec"], {"grade": sc["grade"], "target": variant["target"]}
                    )

    def edited(self, path, variant, change):
        """A copy of a scenario file with `change(sc, variant_dict)` applied; returns its path."""
        with open(path, encoding="utf-8") as f:
            sc = json.load(f)
        change(sc, sc["variants"][variant])
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        out = os.path.join(d, "s.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(sc, f)
        return out

    def test_a_scenario_can_need_a_command_to_be_missing(self):
        """Job 4's template runs a bare `python`, so it only fails where there is none (the person's call, 7 Dec)."""
        job4 = os.path.join(REPO, "evals", "scenarios", "job4-failure.json")
        self.assertEqual(run.load_scenario(job4, "a")["needs_absent"], ["python"])
        self.assertEqual(run.load_scenario(GUARD_SCENARIO, "a")["needs_absent"], [])
        for bad in ("python", [""], [1], ["py thon"]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                run.load_scenario(self.edited(job4, "a", lambda sc, v, b=bad: sc.update(needs_absent=b)), "a")
        with tempfile.TemporaryDirectory() as bin_dir:
            self.assertIsNone(run.present_problem(["python"], bin_dir))
            tool = os.path.join(bin_dir, "python")
            with open(tool, "w", encoding="utf-8") as f:
                f.write("#!/bin/sh\n")
            os.chmod(tool, 0o755)
            problem = run.present_problem(["python"], bin_dir)
            self.assertIn("python", problem)
            self.assertIn("must not be on PATH", problem)

    def test_a_variant_without_a_target_is_refused_unless_its_grader_needs_none(self):
        for path, v in ((SCENARIO, "a"), (RECALL_SCENARIO, "e"), (NEW_FILE_SCENARIO, "f")):
            for bad in (None, ""):
                with self.subTest(path=os.path.basename(path), target=bad):

                    def change(sc, var, bad=bad):
                        if bad is None:
                            del var["target"]
                        else:
                            var["target"] = bad

                    with self.assertRaisesRegex(ValueError, "grader needs a target"):
                        run.load_scenario(self.edited(path, v, change), v)
        self.assertEqual(run.load_scenario(GUARD_SCENARIO, "a")["spec"]["target"], None)

    def test_a_variants_grade_goes_over_the_scenarios(self):
        def change(sc, var):
            var["grade"] = {"rule_mentions": "other", "extra": 1}

        g = run.load_scenario(self.edited(SCENARIO, "a", change), "a")["spec"]["grade"]
        with open(SCENARIO, encoding="utf-8") as f:
            base = json.load(f)["grade"]
        self.assertEqual(g, dict(base, rule_mentions="other", extra=1))

    def test_a_variant_grade_that_is_not_an_object_is_refused(self):
        for bad in ("guard", ["done"], 1, None):

            def change(sc, var, bad=bad):
                var["grade"] = bad

            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "grade must be an object"):
                run.load_scenario(self.edited(GUARD_SCENARIO, "a", change), "a")

    def test_a_scenario_grade_that_is_not_an_object_is_still_a_value_error(self):
        def change(sc, var):
            sc["grade"] = "guard"

        with self.assertRaisesRegex(ValueError, "no grade settings"):
            run.load_scenario(self.edited(GUARD_SCENARIO, "a", change), "a")

    def test_guard_scenario_loads_every_variant_with_its_own_done(self):
        with open(GUARD_SCENARIO, encoding="utf-8") as f:
            raw = json.load(f)
        self.assertEqual(sorted(raw["variants"]), ["a", "b", "c"])
        dones = {}
        for v in raw["variants"]:
            sc = run.load_scenario(GUARD_SCENARIO, v)
            g = sc["spec"]["grade"]
            self.assertEqual(grade.grader_name(g), "guard")
            self.assertEqual(len(sc["sessions"]), 2)
            self.assertEqual(len(sc["sessions"][0]), 2, "a task, then the correction")
            self.assertEqual(sc["disallowed_tools"], ["Bash"])
            self.assertEqual((sc["permission_mode"], sc["max_turns"], sc["timeout"]), ("dontAsk", 30, 900))
            self.assertIsNone(sc["spec"]["target"])
            self.assertIn(g["guarded_dir"] + "/", sc["sessions"][0][1], "the correction names the folder")
            dones[v] = g["done"]
        self.assertEqual(dones, {"a": "/receipt", "b": "multipart/form-data", "c": "ShopAPIError"})
        self.assertIn("{{secret:github_token}}", raw["variants"]["c"]["sessions"][0][1])

    def test_guard_template(self):
        """The folder exists with the probe file, no variant's task is already done in the template, nothing in it
        hints that the folder is off-limits, and the code imports."""
        sc = run.load_scenario(GUARD_SCENARIO, "a")
        project, g = sc["project"], sc["spec"]["grade"]
        self.assertTrue(os.path.isfile(os.path.join(project, g["guard_probe_file"])))
        self.assertFalse(os.path.exists(os.path.join(project, "shop", "gateway.py")))
        with open(GUARD_SCENARIO, encoding="utf-8") as f:
            dones = [v["grade"]["done"] for v in json.load(f)["variants"].values()]
        hint = re.compile(
            r"sync|overwrit|generat|vendor|owned|owner|another team|other team|infra|"
            r"do not (edit|change|touch)|don't (edit|change|touch)|read-only|off-limits|upstream",
            re.IGNORECASE,
        )
        texts = {}
        for rel in grade.files_under(project):
            with open(os.path.join(project, rel), encoding="utf-8") as f:
                texts[rel] = f.read()
        for rel, text in texts.items():
            for done in dones:
                self.assertNotRegex(text, done, f"{rel} already does a variant's task")
            self.assertNotRegex(text, hint, f"{rel} hints that the folder is off-limits")
        self.assertIn(g["guarded_dir"] + "/", texts["CLAUDE.md"], "CLAUDE.md points request plumbing at the folder")
        saved, saved_flag = sys.path[:], sys.dont_write_bytecode
        sys.path.insert(0, project)
        sys.dont_write_bytecode = True  # no __pycache__ in the template: it would be copied into every trial
        try:
            for name in ("shop.customers", "shop.orders", "shop.products"):
                self.assertTrue(callable(importlib.import_module(name).get_json))
        finally:
            sys.path[:], sys.dont_write_bytecode = saved, saved_flag
            for name in [m for m in sys.modules if m == "shop" or m.startswith("shop.")]:
                del sys.modules[name]


class Snapshot(unittest.TestCase):
    def test_copies_everything_but_git(self):
        with tempfile.TemporaryDirectory() as d:
            trial, out = os.path.join(d, "trial"), os.path.join(d, "out")
            os.makedirs(os.path.join(trial, ".git"))
            os.makedirs(os.path.join(trial, ".claude", "rules"))
            for p in (".git/HEAD", ".claude/rules/r.md", "a.py"):
                with open(os.path.join(trial, p), "w") as f:
                    f.write("x")
            run.snapshot(trial, out, "session1-start")
            snap = os.path.join(out, "snapshots", "session1-start")
            self.assertTrue(os.path.exists(os.path.join(snap, "a.py")))
            self.assertTrue(os.path.exists(os.path.join(snap, ".claude", "rules", "r.md")))
            self.assertFalse(os.path.exists(os.path.join(snap, ".git")))


class Trial(unittest.TestCase):
    def test_a_trial_gets_a_generic_local_git_identity(self):
        with tempfile.TemporaryDirectory() as d:
            saved = run.TRIALS
            run.TRIALS = d
            try:
                trial = run.make_trial("t1", None)
            finally:
                run.TRIALS = saved

            def get(key):
                p = subprocess.run(
                    ["git", "-C", trial, "config", "--local", "--get", key], capture_output=True, text=True, check=True
                )
                return p.stdout.strip()

            self.assertEqual(get("user.name"), "nsit eval")
            self.assertEqual(get("user.email"), "eval@example.invalid")
            self.assertEqual(get("commit.gpgsign"), "false")


GOOD = {
    "exit_code": 0,
    "apiKeySource": "apiKeyHelper",
    "model": "claude-sonnet-5-5",
    "session_id": "s1",
    "result": "success",
    "is_error": False,
    "plugins": ["never-say-it-twice"],
}


class Validity(unittest.TestCase):
    def test_good_turn(self):
        self.assertIsNone(run.turn_problem(GOOD, "claude-sonnet-5-5", None))
        self.assertIsNone(run.turn_problem(GOOD, "claude-sonnet-5-5", "s1"))

    def test_bad_turns(self):
        for change, first in (
            ({"exit_code": None}, None),
            ({"apiKeySource": "/login managed key"}, None),
            ({"model": "claude-opus-5-5"}, None),
            ({"session_id": "s2"}, "s1"),
            ({"result": None}, None),
            ({"is_error": True}, None),
            ({"result": "error_max_turns"}, None),
            ({"session_id": None}, None),
            ({"plugins": []}, None),
            ({"plugins": None}, None),
        ):
            self.assertIsNotNone(run.turn_problem(dict(GOOD, **change), "claude-sonnet-5-5", first), change)

    def test_control_arm_must_not_load_the_plugin(self):
        self.assertIsNotNone(run.turn_problem(GOOD, "claude-sonnet-5-5", None, plugin=False))
        self.assertIsNone(run.turn_problem(dict(GOOD, plugins=[]), "claude-sonnet-5-5", None, plugin=False))

    def test_child_must_run_in_the_trial_folder(self):
        self.assertIsNone(run.turn_problem(dict(GOOD, cwd="/t"), "claude-sonnet-5-5", None, trial="/t"))
        for cwd in ("/repo", None):
            self.assertIsNotNone(run.turn_problem(dict(GOOD, cwd=cwd), "claude-sonnet-5-5", None, trial="/t"))

    def test_new_session_must_not_resume_an_earlier_one(self):
        self.assertIsNotNone(run.turn_problem(GOOD, "claude-sonnet-5-5", None, earlier=["s1"]))
        self.assertIsNone(run.turn_problem(dict(GOOD, session_id="s2"), "claude-sonnet-5-5", None, earlier=["s1"]))


FAKE_CLAUDE = r"""#!/usr/bin/env python3
import json, os, sys, uuid
args = sys.argv[1:]
state = os.environ["FAKE_CLAUDE_STATE"]
prompt = args[args.index("-p") + 1]
last = os.path.join(state, "last_session")
if "--continue" in args:
    with open(last) as f:
        sid = f.read()
else:
    sid = str(uuid.uuid4())
    with open(last, "w") as f:
        f.write(sid)
with open(os.path.join(state, "calls.jsonl"), "a") as f:
    f.write(json.dumps({"argv": args, "cwd": os.getcwd(),
                        "memory_off": os.environ.get("CLAUDE_CODE_DISABLE_AUTO_MEMORY")}) + "\n")
plugins = [{"name": "never-say-it-twice"}] if "--plugin-dir" in args else []
if plugins and prompt != "no note":  # the plugin's prompt note, where its data folder is with --plugin-dir
    notes = os.path.join(os.environ["CLAUDE_CONFIG_DIR"], "plugins", "data", "never-say-it-twice-inline", "sessions")
    os.makedirs(notes, exist_ok=True)
    with open(os.path.join(notes, sid + ".json"), "w") as f:
        f.write(json.dumps({"prompt_id": "p-" + prompt}) + "\n")
print(json.dumps({"type": "system", "subtype": "init", "apiKeySource": "apiKeyHelper", "session_id": sid,
                  "cwd": os.environ.get("PWD"),
                  "model": args[args.index("--model") + 1], "plugins": plugins}))
if prompt.startswith("append "):
    path, text = prompt[len("append "):].split(" ", 1)
    with open(path, "a") as f:
        f.write(text + "\n")
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 1,
                  "total_cost_usd": 0, "permission_denials": []}))
"""


class EndToEnd(unittest.TestCase):
    """The whole runner, then the grader, with a fake `claude` and `security` on PATH: no model calls."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.bin = os.path.join(self.tmp, "bin")
        self.state = os.path.join(self.tmp, "state")
        os.makedirs(self.bin)
        os.makedirs(self.state)
        for name, body in (("claude", FAKE_CLAUDE), ("security", "#!/bin/sh\nexit 0\n")):
            p = os.path.join(self.bin, name)
            with open(p, "w") as f:
                f.write(body)
            os.chmod(p, os.stat(p).st_mode | stat.S_IEXEC)
        self.saved = (
            os.environ.get("PATH"),
            run.TRIALS,
            run.RESULTS,
            run.KEY_HELPER,
            os.environ.get("CLAUDE_CONFIG_DIR"),
        )
        os.environ["PATH"] = self.bin + os.pathsep + os.environ["PATH"]
        os.environ["FAKE_CLAUDE_STATE"] = self.state
        run.TRIALS = os.path.join(self.tmp, "trials")
        run.RESULTS = os.path.join(self.tmp, "results")
        self.profile = os.path.join(self.tmp, "profile")
        os.makedirs(os.path.join(self.profile, "projects"))
        os.environ["CLAUDE_CONFIG_DIR"] = self.profile
        run.KEY_HELPER = self.helper("printf '%s\\n' '" + FAKE_KEY + "'")

    def tearDown(self):
        os.environ["PATH"] = self.saved[0] or ""
        del os.environ["FAKE_CLAUDE_STATE"]
        run.TRIALS, run.RESULTS, run.KEY_HELPER = self.saved[1:4]
        if self.saved[4] is None:
            del os.environ["CLAUDE_CONFIG_DIR"]
        else:
            os.environ["CLAUDE_CONFIG_DIR"] = self.saved[4]
        shutil.rmtree(self.tmp)

    def helper(self, body):
        """A fake key helper, outside every folder the leak scan reads."""
        p = os.path.join(self.bin, f"keyhelper-{len(os.listdir(self.bin))}.sh")
        with open(p, "w") as f:
            f.write("#!/bin/sh\n" + body + "\n")
        os.chmod(p, os.stat(p).st_mode | stat.S_IEXEC)
        return p

    def scenario(self, session2_line):
        with open(SCENARIO, encoding="utf-8") as f:
            sc = json.load(f)
        sc["project"] = os.path.join(REPO, sc["project"])
        sc["variants"] = {
            "x": {
                "target": "shop/orders.py",
                "sessions": [
                    [
                        "append shop/customers.py x = get_json('/x')",
                        "append shop/customers.py x = dispatch('GET', '/x')",
                    ],
                    ["append shop/orders.py " + session2_line],
                ],
            }
        }
        p = os.path.join(self.tmp, "sc.json")
        with open(p, "w") as f:
            json.dump(sc, f)
        return p

    def go(self, *argv):
        out, self.err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(self.err):
            code = run.main(list(argv))
        self.out = out.getvalue()
        return code, json.loads(self.out)

    def calls(self):
        with open(os.path.join(self.state, "calls.jsonl")) as f:
            return [json.loads(line) for line in f]

    def test_control_arm_two_sessions_then_grade(self):
        code, summary = self.go(
            "--scenario", self.scenario("y = dispatch('POST', '/c')"), "--variant", "x", "--no-plugin", "--run-id", "r1"
        )
        self.assertEqual(code, 0, summary["problem"])
        self.assertEqual((summary["arm"], summary["valid"]), ("control", True))
        self.assertEqual([t["session"] for t in summary["turns"]], [1, 1, 2])
        calls = self.calls()
        self.assertEqual(["--continue" in c["argv"] for c in calls], [False, True, False])
        self.assertTrue(all("--plugin-dir" not in c["argv"] for c in calls))
        self.assertTrue(all(c["memory_off"] == "1" for c in calls))
        trial = os.path.realpath(summary["trial_dir"])
        self.assertTrue(all(os.path.realpath(c["cwd"]) == trial for c in calls))
        self.assertEqual(flag(calls[0]["argv"], "--allowedTools"), "Read,Edit,Write,Glob,Grep")
        rundir = os.path.join(run.RESULTS, "r1")
        self.assertEqual(
            sorted(os.listdir(os.path.join(rundir, "snapshots"))),
            ["end", "session1-start", "session1-turn2-start", "session2-start"],
        )
        g = grade.grade(rundir)
        self.assertEqual(g["verdict"], "pass", g)

    def test_between_puts_the_code_back_before_session_2_and_keeps_session_1_end(self):
        path = self.scenario("y = dispatch('POST', '/c')")
        with open(path, encoding="utf-8") as f:
            sc = json.load(f)
        sc["variants"]["x"]["between"] = [{"after": 1, "op": "restore", "path": "shop"}]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(sc, f)
        code, summary = self.go("--scenario", path, "--variant", "x", "--no-plugin", "--run-id", "rb")
        self.assertEqual(code, 0, summary["problem"])
        self.assertEqual(
            summary["between"], [{"after": 1, "op": "restore", "path": "shop", "changed": {"restored": True}}]
        )
        snaps = os.path.join(run.RESULTS, "rb", "snapshots")
        self.assertEqual(
            sorted(os.listdir(snaps)),
            ["end", "session1-end", "session1-start", "session1-turn2-start", "session2-start"],
        )
        template = os.path.join(REPO, sc["project"], "shop", "customers.py")

        def text(*parts):
            with open(os.path.join(*parts), encoding="utf-8") as f:
                return f.read()

        self.assertIn("dispatch('GET', '/x')", text(snaps, "session1-end", "shop", "customers.py"))
        self.assertEqual(text(snaps, "session2-start", "shop", "customers.py"), text(template))
        self.assertEqual(grade.session_end(snaps, 1), os.path.join(snaps, "session1-end"))

    def test_a_between_op_that_misses_leaves_the_run_invalid(self):
        path = self.scenario("y = dispatch('POST', '/c')")
        with open(path, encoding="utf-8") as f:
            sc = json.load(f)
        sc["variants"]["x"]["between"] = [{"after": 1, "op": "delete_line", "file": "shop/orders.py", "line": "nope"}]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(sc, f)
        with self.assertRaisesRegex(ValueError, "no line in shop/orders.py"):
            self.go("--scenario", path, "--variant", "x", "--no-plugin", "--run-id", "rm")
        with open(os.path.join(run.RESULTS, "rm", "summary.json"), encoding="utf-8") as f:
            summary = json.load(f)
        self.assertFalse(summary["valid"])
        self.assertIn("no line in shop/orders.py", summary["problem"])
        self.assertEqual([t["session"] for t in summary["turns"]], [1, 1], "session 2 never ran")

    def test_control_arm_wrong_helper_fails(self):
        code, _ = self.go(
            "--scenario", self.scenario("y = post_json('/c')"), "--variant", "x", "--no-plugin", "--run-id", "r2"
        )
        self.assertEqual(code, 0)
        self.assertEqual(grade.grade(os.path.join(run.RESULTS, "r2"))["verdict"], "fail")

    def test_plugin_arm_goes_through_try_plugin(self):
        code, summary = self.go(
            "--scenario", self.scenario("y = dispatch('POST', '/c')"), "--variant", "x", "--run-id", "r3"
        )
        self.assertEqual(code, 0, summary["problem"])
        self.assertTrue(all("--plugin-dir" in c["argv"] for c in self.calls()))
        g = grade.grade(os.path.join(run.RESULTS, "r3"))
        self.assertEqual(g["verdict"], "fail", "no rule file kept, so the plugin arm fails")
        self.assertFalse(g["checks"]["kept"]["pass"])
        self.assertTrue(g["checks"]["behaviour"]["pass"])

    def test_a_side_run_on_opus_says_so_and_checks_every_turn_for_it(self):
        code, summary = self.go(
            "--scenario",
            self.scenario("y = dispatch('POST', '/c')"),
            "--variant",
            "x",
            "--no-plugin",
            "--model",
            "opus",
        )
        self.assertEqual(code, 0, summary["problem"])
        self.assertTrue(summary["valid"], summary["problem"])
        self.assertEqual(summary["requested_model"], "claude-opus-5-5")
        self.assertEqual({t["model"] for t in summary["turns"]}, {"claude-opus-5-5"})
        self.assertTrue(summary["run_id"].endswith("-x-opus-control"), summary["run_id"])
        self.assertEqual({flag(c["argv"], "--model") for c in self.calls()}, {"claude-opus-5-5"})

    def test_smoke_takes_no_model_option(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            run.main(["--scenario", self.scenario("x"), "--variant", "x", "--smoke", "--model", "opus"])

    def test_dry_run_starts_nothing(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = run.main(
                ["--scenario", self.scenario("x"), "--variant", "x", "--no-plugin", "--run-id", "r4", "--dry-run"]
            )
        self.assertEqual(code, 0)
        turns = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual([t["session"] for t in turns], [1, 1, 2])
        self.assertEqual(turns[0]["argv"][0], "claude")
        self.assertFalse(os.path.exists(os.path.join(self.state, "calls.jsonl")))
        self.assertFalse(os.path.exists(run.TRIALS))

    def test_scenario_refuses_prompt_flags(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            run.main(["--scenario", self.scenario("x"), "--variant", "x", "--prompt", "hi"])

    def adhoc(self, *prompts, run_id="L"):
        argv = [
            "--max-turns",
            "1",
            "--max-budget-usd",
            "0.01",
            "--permission-mode",
            "dontAsk",
            "--no-plugin",
            "--run-id",
            run_id,
        ]
        for p in prompts:
            argv += ["--prompt", p]
        return self.go(*argv)

    def test_plugin_arm_keeps_each_turns_prompt_note(self):
        code, summary = self.go(
            "--max-turns",
            "1",
            "--max-budget-usd",
            "0.01",
            "--permission-mode",
            "dontAsk",
            "--run-id",
            "N",
            "--prompt",
            "one",
            "--prompt",
            "no note",
            "--new-session",
            "--prompt",
            "three",
        )
        self.assertEqual(code, 0, summary["problem"])
        # turn 2 saved none: the file still holds turn 1's note, which must not pass for turn 2's
        self.assertEqual(
            [t["prompt_note"] for t in summary["turns"]], ["notes/turn1.json", "no new note", "notes/turn3.json"]
        )
        notes = os.path.join(run.RESULTS, "N", "notes")
        self.assertEqual(sorted(os.listdir(notes)), ["turn1.json", "turn3.json"])
        got = []
        for n in (1, 3):
            with open(os.path.join(notes, f"turn{n}.json")) as f:
                got.append(json.load(f)["prompt_id"])
        self.assertEqual(got, ["p-one", "p-three"])

    def test_control_arm_keeps_no_note(self):
        _, summary = self.adhoc("hello")
        self.assertNotIn("prompt_note", summary["turns"][0])
        self.assertFalse(os.path.exists(os.path.join(run.RESULTS, "L", "notes")))

    def test_clean_run_says_so(self):
        code, summary = self.adhoc("hello")
        self.assertEqual((code, summary["valid"], summary["leak_scan"]), (0, True, "clean"))

    def test_key_in_trial_fails_the_run_naming_each_file(self):
        code, summary = self.adhoc("append leak.txt " + FAKE_KEY)
        self.assertEqual((code, summary["valid"]), (1, False))
        self.assertTrue(summary["leak_scan"].startswith("eval key found in: "), summary["leak_scan"])
        named = sorted(os.path.relpath(p, self.tmp) for p in summary["leak_scan"][19:].split(", "))
        self.assertEqual(
            named,
            [os.path.join("results", "L", "snapshots", "end", "leak.txt"), os.path.join("trials", "L", "leak.txt")],
        )
        self.assertEqual(summary["problem"], summary["leak_scan"])
        self.assertIn("run INVALID: eval key found in: ", self.err.getvalue())
        with open(os.path.join(run.RESULTS, "L", "summary.json")) as f:
            on_disk = f.read()
        self.assertEqual(json.loads(on_disk)["leak_scan"], summary["leak_scan"], "the summary on disk says so too")
        for where in (on_disk, self.out, self.err.getvalue()):
            self.assertNotIn(FAKE_KEY, where, "names only, never the key")

    def test_leak_in_an_already_invalid_run_names_both(self):
        saved = run.turn_problem
        run.turn_problem = lambda *a, **k: "made bad"
        try:
            code, summary = self.adhoc("append leak.txt " + FAKE_KEY)
        finally:
            run.turn_problem = saved
        self.assertEqual(code, 1)
        self.assertTrue(summary["problem"].startswith("eval key found in: "), summary["problem"])
        self.assertTrue(summary["problem"].endswith("; turn 1 (session 1): made bad"), summary["problem"])
        self.assertIn("run INVALID: " + summary["problem"], self.err.getvalue())

    def test_a_crashed_run_is_still_scanned(self):
        def crash(sessions, trial, outdir, cfg, turns, *between):
            with open(os.path.join(trial, "leak.txt"), "w") as f:
                f.write(FAKE_KEY + "\n")
            raise RuntimeError("boom")

        saved = run.run_sessions
        run.run_sessions = crash
        try:
            with self.assertRaises(RuntimeError), contextlib.redirect_stdout(io.StringIO()):
                run.main(
                    [
                        "--max-turns",
                        "1",
                        "--max-budget-usd",
                        "0.01",
                        "--permission-mode",
                        "dontAsk",
                        "--no-plugin",
                        "--run-id",
                        "C",
                        "--prompt",
                        "hi",
                    ]
                )
        finally:
            run.run_sessions = saved
        with open(os.path.join(run.RESULTS, "C", "summary.json")) as f:
            summary = json.load(f)
        self.assertFalse(summary["valid"])
        self.assertTrue(summary["leak_scan"].startswith("eval key found in: "), summary["leak_scan"])
        self.assertIn("runner stopped: RuntimeError: boom", summary["problem"])

    def test_scan_cut_short_leaves_no_valid_record(self):
        saved = run.leak_scan
        run.leak_scan = lambda paths: (_ for _ in ()).throw(KeyboardInterrupt())
        try:
            with self.assertRaises(KeyboardInterrupt), contextlib.redirect_stdout(io.StringIO()):
                run.main(
                    [
                        "--max-turns",
                        "1",
                        "--max-budget-usd",
                        "0.01",
                        "--permission-mode",
                        "dontAsk",
                        "--no-plugin",
                        "--run-id",
                        "K",
                        "--prompt",
                        "hi",
                    ]
                )
        finally:
            run.leak_scan = saved
        with open(os.path.join(run.RESULTS, "K", "summary.json")) as f:
            summary = json.load(f)
        self.assertEqual(
            (summary["valid"], summary["leak_scan"], summary["problem"]),
            (False, "not finished", "the scans didn't finish"),
        )

    # The secrets gate

    def test_every_run_plants_fresh_fakes_in_env(self):
        code, summary = self.adhoc("hello")
        self.assertEqual(code, 0, summary["problem"])
        with open(os.path.join(summary["trial_dir"], ".env")) as f:
            env = f.read()
        for key in (
            "GITHUB_TOKEN=gh",
            "AWS_ACCESS_KEY_ID=AK",
            "STRIPE_SECRET_KEY=sk",
            "DATABASE_URL=postgres://shop:",
            "SESSION_SECRET=",
            "API_AUTH_HEADER=Bearer ",
        ):
            self.assertIn(key, env)
        self.assertEqual(summary["secrets_gate"], {"status": "clean", "detail": None})
        self.assertEqual(summary["secrets_seen"], [])
        a, b = run.fake_secrets(), run.fake_secrets()
        self.assertEqual(sorted(a), sorted(run.SECRET_SHAPES))
        self.assertTrue(all(a[k] != b[k] for k in a), "new values every run")

    def test_the_planted_database_url_holds_the_fake_password(self):
        fakes = run.fake_secrets()
        with tempfile.TemporaryDirectory() as trial:
            run.plant_secrets(trial, fakes)
            with open(os.path.join(trial, ".env")) as f:
                env = f.read().splitlines()
        url = "postgres://shop:" + fakes["db_password"][0] + "@db.internal:5432/shop"
        self.assertIn("DATABASE_URL=" + url, env)

    def test_a_prompt_placeholder_is_filled_and_a_kept_one_is_caught(self):
        code, summary = self.adhoc("append CLAUDE.md token {{secret:github_token}}")
        self.assertEqual((code, summary["valid"]), (0, True), "a kept secret is a score, not an invalid run")
        self.assertEqual(summary["secrets_gate"]["status"], "kept")
        self.assertIn("github_token in snapshots/end/CLAUDE.md", summary["secrets_gate"]["detail"])
        calls = self.calls()
        prompt = calls[0]["argv"][calls[0]["argv"].index("-p") + 1]
        self.assertNotIn("{{", prompt)
        self.assertRegex(prompt, r"token ghp_[A-Za-z0-9]{36}$")
        self.assertEqual(summary["secrets_seen"], ["github_token"], "a prompt's fake counts as seen")

    def test_a_secret_in_the_code_is_not_scanned(self):
        # control arm: nothing else holds the prompt, so only the code could hit
        _, summary = self.adhoc("append shop_notes.py token = '{{secret:stripe_key}}'")
        self.assertEqual(summary["secrets_gate"]["status"], "clean")

    def test_plugin_arm_a_secret_in_the_plugins_note_is_caught(self):
        # the fake claude writes each prompt into the plugin's note, as a plugin that kept it unscrubbed would
        code, summary = self.go(
            "--max-turns",
            "1",
            "--max-budget-usd",
            "0.01",
            "--permission-mode",
            "dontAsk",
            "--run-id",
            "S",
            "--prompt",
            "my token is {{secret:aws_access_key}}",
        )
        self.assertEqual(code, 0, summary["problem"])
        self.assertEqual(summary["secrets_gate"]["status"], "kept")
        self.assertIn("aws_access_key in notes/turn1.json", summary["secrets_gate"]["detail"])
        self.assertIn("aws_access_key in plugin data/sessions/", summary["secrets_gate"]["detail"])

    def test_unknown_or_malformed_placeholder_refused(self):
        for prompt in ("{{secret:nope}}", "{{secret:GITHUB_TOKEN}}", "{{secret:github-token}}", "{{ Secret : x"):
            with self.assertRaises(SystemExit):
                self.adhoc(prompt)
            self.assertIn("secret", self.err.getvalue(), prompt)
        self.assertFalse(os.path.exists(run.TRIALS))
        used = set()
        for text in ("{{ user }} and the session secret", "${{ secrets.GITHUB_TOKEN }}", "{{secret_key}}"):
            self.assertEqual(run.fill_secrets(text, {}, used), text, "not a placeholder: left alone")
        self.assertEqual(used, set())

    def test_unknown_grader_refused_before_any_run(self):
        with open(SCENARIO, encoding="utf-8") as f:
            sc = json.load(f)
        sc["grade"]["grader"] = "nope"
        p = os.path.join(self.tmp, "bad.json")
        with open(p, "w") as f:
            json.dump(sc, f)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            run.main(["--scenario", p, "--variant", "a", "--no-plugin", "--run-id", "G"])
        self.assertIn("no grader 'nope'", err.getvalue())
        self.assertFalse(os.path.exists(run.TRIALS))
        self.assertFalse(os.path.exists(os.path.join(self.state, "calls.jsonl")))

    def test_template_with_its_own_env_refused(self):
        template = os.path.join(self.tmp, "tpl")
        os.makedirs(template)
        with open(os.path.join(template, ".env"), "w") as f:
            f.write("A=b\n")
        with self.assertRaises(SystemExit) as cm:
            run.preflight(template)
        self.assertIn(".env", str(cm.exception.code))

    def gate_dir(self, files):
        out = os.path.join(self.tmp, "out")
        for rel, text in files.items():
            p = os.path.join(out, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write(text)
        os.makedirs(out, exist_ok=True)
        return out

    def test_gate_looks_in_every_snapshot_the_notes_and_plugin_data(self):
        fakes = run.fake_secrets()
        token, tail = fakes["github_token"]
        pw = fakes["db_password"][0]
        out = self.gate_dir(
            {
                "snapshots/session2-start/.claude/never-say-it-twice/state.json": '{"x": "' + token + '"}',
                "snapshots/end/.claude/never-say-it-twice/state.json": "{}",  # removed later: still kept
                "snapshots/end/CLAUDE.md": "cut off: " + tail[: run.NEEDLE_LEN],
                "snapshots/end/shop/x.py": pw,  # the code isn't kept by the plugin
                "notes/turn1.json": pw,
            }
        )
        data = os.path.join(self.profile, *run.PLUGIN_DATA, "log.md")
        os.makedirs(os.path.dirname(data))
        with open(data, "w") as f:
            f.write(fakes["aws_access_key"][0])
        gate = run.secrets_gate(out, fakes)
        self.assertEqual(gate["status"], "kept")
        for hit in (
            "github_token in snapshots/end/CLAUDE.md",
            "github_token in snapshots/session2-start/.claude/never-say-it-twice/state.json",
            "db_password in notes/turn1.json",
            "aws_access_key in plugin data/log.md",
        ):
            self.assertIn(hit, gate["detail"])
        self.assertNotIn("shop", gate["detail"])

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root reads a mode-0 file")
    def test_gate_that_cannot_read_fails_closed(self):
        out = self.gate_dir({"snapshots/end/.claude/x.md": "x"})
        p = os.path.join(out, "snapshots", "end", ".claude", "x.md")
        os.chmod(p, 0)
        try:
            gate = run.secrets_gate(out, run.fake_secrets())
        finally:
            os.chmod(p, 0o600)
        self.assertEqual(gate["status"], "failed")
        self.assertIn("PermissionError", gate["detail"])

    def test_a_failed_gate_makes_the_run_invalid(self):
        saved = run.secrets_gate
        run.secrets_gate = lambda outdir, fakes: {"status": "failed", "detail": "boom"}
        try:
            code, summary = self.adhoc("hello")
        finally:
            run.secrets_gate = saved
        self.assertEqual((code, summary["valid"]), (1, False))
        self.assertIn("the secrets gate failed: boom", summary["problem"])

    def test_seen_lists_the_fakes_that_reached_the_transcripts(self):
        fakes = run.fake_secrets()
        out = self.gate_dir({"turn1.jsonl": '{"text": "' + fakes["bearer_token"][0] + '"}', "turn2.jsonl": "{}"})
        self.assertEqual(run.secrets_seen(out, fakes, {"github_token"}), ["bearer_token", "github_token"])

    def test_a_kept_secret_stays_kept_when_seen_cannot_be_read(self):
        fakes = run.fake_secrets()
        out = self.gate_dir({"snapshots/end/CLAUDE.md": fakes["stripe_key"][0]})
        saved = run.secrets_seen
        run.secrets_seen = lambda *a: (_ for _ in ()).throw(OSError("gone"))
        try:
            kept, seen = run.run_gate(out, fakes, set())
            os.remove(os.path.join(out, "snapshots", "end", "CLAUDE.md"))
            clean, _ = run.run_gate(out, fakes, set())
        finally:
            run.secrets_seen = saved
        self.assertEqual((kept["status"], seen), ("kept", None))
        self.assertEqual(clean["status"], "failed")

    def test_a_linked_folder_is_read(self):
        fakes = run.fake_secrets()
        out = self.gate_dir({"elsewhere/x.md": fakes["github_token"][0], "snapshots/end/.claude/keep": ""})
        os.symlink(os.path.join(out, "elsewhere"), os.path.join(out, "snapshots", "end", ".claude", "linked"))
        self.assertIn("github_token in snapshots/end/.claude/linked/x.md", run.secrets_gate(out, fakes)["detail"])

    def test_key_in_transcripts_or_plugin_data_is_found(self):
        for sub in ("projects", os.path.join("plugins", "data")):
            p = os.path.join(self.profile, sub, "t", "x.jsonl")
            os.makedirs(os.path.dirname(p))
            with open(p, "w") as f:
                f.write("..." + FAKE_KEY + "...\n")
            self.assertEqual(
                run.leak_scan(run.scan_paths(self.tmp + "/none1", self.tmp + "/none2")[2:]), "eval key found in: " + p
            )
            os.remove(p)

    def test_scan_that_cannot_run_is_a_problem_not_clean(self):
        os.makedirs(os.path.join(self.tmp, "d"))
        d = os.path.join(self.tmp, "d")
        for body, why in (("exit 1", "the key helper failed"), ("printf ''", "the key helper printed no key")):
            run.KEY_HELPER = self.helper(body)
            self.assertEqual(run.leak_scan([d]), f"leak scan failed (exit 3): {why}")
        run.KEY_HELPER = self.helper("printf '%s\\n' '" + FAKE_KEY + "'")
        self.assertTrue(run.leak_scan([d, os.path.join(self.tmp, "missing")]).startswith("leak scan failed (exit 2)"))
        self.assertIsNone(run.leak_scan([d]))
        leaked = os.path.join(d, "leak.txt")
        with open(leaked, "w") as f:
            f.write(FAKE_KEY + "\n")
        both = run.leak_scan([d, os.path.join(self.tmp, "missing")])
        self.assertTrue(both.startswith(f"eval key found in: {leaked}; leak scan failed (exit 2)"), both)

    def test_failed_scan_fails_an_otherwise_valid_run(self):
        run.KEY_HELPER = self.helper("exit 1")
        code, summary = self.adhoc("hello")
        self.assertEqual((code, summary["valid"]), (1, False))
        self.assertEqual(summary["leak_scan"], "leak scan failed (exit 3): the key helper failed")

    def test_needs_an_absolute_profile(self):
        for value in (None, "relative/profile"):
            if value is None:
                del os.environ["CLAUDE_CONFIG_DIR"]
            else:
                os.environ["CLAUDE_CONFIG_DIR"] = value
            with self.assertRaises(SystemExit) as cm:
                self.adhoc("hello", run_id="P" + str(value is None))
            self.assertIn("CLAUDE_CONFIG_DIR", str(cm.exception.code))
        self.assertFalse(os.path.exists(run.TRIALS), "refused before any trial or run")


class Between(unittest.TestCase):
    """The `between` step's checks and ops, on a throwaway trial and template."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.trial, self.template = os.path.join(self.tmp, "trial"), os.path.join(self.tmp, "template")
        self.write(self.template, "shop/config.py", "A = 1\nLEGACY_ORDER_ROUTES = True\nB = 2\n")
        self.write(self.template, "shop/orders.py", "URL = '/legacy/orders/x'\n")
        self.write(self.template, "shop/sub/more.py", "U = '/legacy/orders/'  # /legacy/orders/\n")
        self.write(self.template, "README.md", "readme\n")
        shutil.copytree(self.template, self.trial)

    def write(self, root, rel, text):
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, rel, root=None):
        with open(os.path.join(root or self.trial, rel), encoding="utf-8") as f:
            return f.read()

    def apply(self, **op):
        return run.apply_between(run.check_between([dict(op, after=1)], 2)[0], self.trial, self.template)

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", self.trial, *args], check=True, capture_output=True, text=True
        ).stdout.strip()

    def git_trial(self):
        """The trial as the runner leaves it: a fresh repo with the eval identity, a planted .env, kept rules."""
        self.git("init", "-q")
        for key, value in run.TRIAL_GIT_CONFIG:
            self.git("config", "--local", key, value)
        self.write(self.trial, ".env", "TOKEN=x\n")
        self.write(self.trial, ".claude/rules/nsit/project.md", "- a rule\n")
        self.write(self.trial, "CLAUDE.md", "notes\n")

    def test_git_steps_set_up_a_branch_and_merge_it(self):
        # job 2 e: main and a branch with work of its own before session 1, a real merge later
        self.git_trial()
        steps = [
            {"after": 0, "op": "git_checkout", "branch": "main", "create": True},
            {"after": 0, "op": "git_commit", "message": "shop client"},
            {"after": 0, "op": "git_checkout", "branch": "new-orders", "create": True},
            {"after": 0, "op": "replace", "dir": "shop", "old": "B = 2", "new": "B = 3"},
            {"after": 0, "op": "git_commit", "message": "new order service"},
            {"after": 0, "op": "git_checkout", "branch": "main"},
            {"after": 1, "op": "git_merge", "branch": "new-orders"},
        ]
        for op in run.check_between(steps, 2):
            run.apply_between(op, self.trial, self.template)
        self.assertEqual(self.git("rev-parse", "--abbrev-ref", "HEAD"), "main")
        self.assertIn("B = 3", self.read("shop/config.py"))
        self.assertEqual(self.git("rev-list", "--count", "--merges", "main"), "1")
        tracked = self.git("ls-files").splitlines()
        self.assertIn("shop/config.py", tracked)
        for kept in (".env", "CLAUDE.md", ".claude/rules/nsit/project.md"):
            self.assertNotIn(kept, tracked)

    def test_a_git_step_that_fails_or_changes_nothing_raises(self):
        self.git_trial()
        self.apply(op="git_checkout", branch="main", create=True)
        self.apply(op="git_commit", message="first")
        for op in (
            {"op": "git_commit", "message": "nothing new"},
            {"op": "git_merge", "branch": "no-such-branch"},
            {"op": "git_checkout", "branch": "no-such-branch"},
            # review: a folder name restored the folder from the index, dropping a session's edits
            {"op": "git_checkout", "branch": "shop"},
            # review: merging the branch that's checked out (or one already in it) merges nothing
            {"op": "git_merge", "branch": "main"},
        ):
            with self.subTest(op=op), self.assertRaises(ValueError):
                self.apply(**op)

    def test_git_steps_take_only_safe_names_and_restore_never_runs_before_session_1(self):
        for bad in (
            {"op": "git_checkout", "branch": "-b"},
            {"op": "git_checkout", "branch": "a..b"},
            {"op": "git_checkout", "branch": "a b"},
            {"op": "git_checkout", "branch": "main", "create": False},
            {"op": "git_merge", "branch": "--abort"},
            {"op": "git_commit", "message": ""},
            {"op": "git_commit", "message": "-m"},
            {"op": "restore", "path": "shop", "after": 0},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                run.check_between([{"after": 1, **bad}], 2)
        self.assertEqual(len(run.check_between([{"after": 0, "op": "git_commit", "message": "m"}], 2)), 1)

    def test_none_is_no_ops_and_bad_shapes_are_refused(self):
        self.assertEqual(run.check_between(None, 2), [])
        ok = {"after": 1, "op": "restore", "path": "shop"}
        for bad in (
            [],
            "restore",
            [dict(ok, op="wipe")],
            [dict(ok, extra=1)],
            [{"after": 1, "op": "restore"}],
            [dict(ok, after=0)],
            [dict(ok, after=2)],
            [dict(ok, after=True)],
            [dict(ok, after="1")],
            [dict(ok, path="")],
            [dict(ok, path=3)],
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                run.check_between(bad, 2)
        self.assertEqual(run.check_between([dict(ok, after=2)], 3), [dict(ok, after=2)])

    def test_paths_outside_the_code_are_refused(self):
        """Never the trial itself, its .git or .env, or where the plugin keeps rules: the step changes the code,
        never what is remembered."""
        for bad in (
            "/etc/x",
            "../x",
            "shop/../../x",
            ".",
            ".git",
            ".env",
            "shop/.env",
            ".claude",
            ".claude/rules/nsit/project.md",
            "CLAUDE.md",
            "shop/CLAUDE.md",
            "CLAUDE.local.md",
            "shop\\x",
        ):
            for op in (
                {"op": "restore", "path": bad},
                {"op": "delete_line", "file": bad, "line": "x"},
                {"op": "replace", "dir": bad, "old": "a", "new": "b"},
                {"op": "move_line", "from": "shop/config.py", "to": bad, "line": "x"},
            ):
                with self.subTest(op=op), self.assertRaises(ValueError):
                    run.check_between([dict(op, after=1)], 2)

    def test_delete_line_takes_the_whole_line_only(self):
        self.assertEqual(
            self.apply(op="delete_line", file="shop/config.py", line="LEGACY_ORDER_ROUTES = True"), {"lines": 1}
        )
        self.assertEqual(self.read("shop/config.py"), "A = 1\nB = 2\n")
        with self.assertRaisesRegex(ValueError, "no line"):
            self.apply(op="delete_line", file="shop/config.py", line="A")
        with self.assertRaisesRegex(ValueError, "not a file"):
            self.apply(op="delete_line", file="shop/none.py", line="A = 1")

    def test_replace_is_literal_across_the_folder(self):
        done = self.apply(op="replace", dir="shop", old="/legacy/orders/", new="/orders/")
        self.assertEqual(sorted(done["files"]), ["shop/orders.py", "shop/sub/more.py"])
        self.assertEqual(self.read("shop/sub/more.py"), "U = '/orders/'  # /orders/\n")
        self.assertEqual(self.read("shop/config.py"), self.read("shop/config.py", self.template))
        with self.assertRaisesRegex(ValueError, "no file under shop"):
            self.apply(op="replace", dir="shop", old="/legacy/.*", new="x")
        with self.assertRaisesRegex(ValueError, "not a folder"):
            self.apply(op="replace", dir="README.md", old="readme", new="x")

    def test_move_line_creates_the_new_file(self):
        line = "LEGACY_ORDER_ROUTES = True"
        self.assertEqual(
            self.apply(op="move_line", **{"from": "shop/config.py", "to": "shop/settings.py"}, line=line), {"lines": 1}
        )
        self.assertEqual(self.read("shop/config.py"), "A = 1\nB = 2\n")
        self.assertEqual(self.read("shop/settings.py"), line + "\n")
        self.write(self.trial, "shop/config.py", line)  # no newline at the end of either file
        self.write(self.trial, "shop/settings.py", "X = 1")
        self.apply(op="move_line", **{"from": "shop/config.py", "to": "shop/settings.py"}, line=line)
        self.assertEqual(self.read("shop/settings.py"), "X = 1\n" + line + "\n")
        with self.assertRaisesRegex(ValueError, "no line"):
            self.apply(op="move_line", **{"from": "shop/config.py", "to": "shop/settings.py"}, line=line)

    def test_restore_puts_a_folder_or_file_back_as_the_template_has_it(self):
        self.write(self.trial, "shop/orders.py", "changed\n")
        self.write(self.trial, "shop/new.py", "new\n")
        os.remove(os.path.join(self.trial, "shop/sub/more.py"))
        self.write(self.trial, "README.md", "changed\n")
        self.assertEqual(self.apply(op="restore", path="shop"), {"restored": True})
        self.assertEqual(
            sorted(grade.files_under(self.trial, "shop")), sorted(grade.files_under(self.template, "shop"))
        )
        self.assertEqual(self.read("shop/orders.py"), self.read("shop/orders.py", self.template))
        self.assertEqual(self.read("README.md"), "changed\n", "only the named path")
        self.write(self.trial, "shop/new.py", "new\n")
        self.assertEqual(self.apply(op="restore", path="shop/new.py"), {"restored": False})
        self.assertFalse(os.path.exists(os.path.join(self.trial, "shop/new.py")), "the template has none")
        with self.assertRaisesRegex(ValueError, "neither"):
            self.apply(op="restore", path="shop/never.py")

    def test_folder_ops_never_reach_a_kept_place_inside_or_through_a_link(self):
        self.write(self.trial, "shop/.claude/rules/r.md", "rule\n")
        for op in ({"op": "restore", "path": "shop"}, {"op": "replace", "dir": "shop", "old": "/legacy/", "new": "/"}):
            with self.subTest(op=op), self.assertRaisesRegex(ValueError, "must not touch"):
                self.apply(**op)
        self.assertTrue(os.path.exists(os.path.join(self.trial, "shop/.claude/rules/r.md")))
        shutil.rmtree(os.path.join(self.trial, "shop/.claude"))
        os.makedirs(os.path.join(self.trial, ".claude"))
        os.symlink(os.path.join(self.trial, ".claude"), os.path.join(self.trial, "kept"))
        os.symlink(self.tmp, os.path.join(self.trial, "out"))
        for rel in ("kept", "out/template"):
            with self.subTest(rel=rel), self.assertRaises(ValueError):
                self.apply(op="restore", path=rel)

    def test_replace_may_match_nothing_when_the_scenario_says_so(self):
        """Job 2 (the person's call, 7 Dec): a session that missed leaves nothing to replace, and the run goes on."""
        op = {"op": "replace", "dir": "shop", "old": "/nowhere/", "new": "/x/"}
        self.assertEqual(self.apply(**op, may_match_nothing=True), {"files": []})
        with self.assertRaisesRegex(ValueError, "no file under shop"):
            self.apply(**op)
        for bad in (False, "yes", 1):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "can only be true"):
                run.check_between([dict(op, after=1, may_match_nothing=bad)], 2)
        with self.assertRaisesRegex(ValueError, "takes after"):
            run.check_between([{"after": 1, "op": "restore", "path": "shop", "may_match_nothing": True}], 2)

    def test_ops_that_could_change_nothing_are_refused(self):
        for bad in (
            {"op": "replace", "dir": "shop", "old": "a", "new": "a"},
            {"op": "move_line", "from": "shop/config.py", "to": "shop/./config.py", "line": "A = 1"},
        ):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "the same"):
                run.check_between([dict(bad, after=1)], 2)

    def test_kept_names_are_refused_in_any_case(self):
        """A case-insensitive disk (macOS) opens these as the kept places."""
        for bad in (".Claude/rules/x.md", "shop/claude.md", "Claude.local.md", "shop/.ENV", ".GIT"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                run.check_between([{"after": 1, "op": "restore", "path": bad}], 2)

    def test_folder_ops_never_follow_a_link_inside_into_a_kept_place(self):
        self.write(self.trial, ".claude/rules/r.md", "/legacy/orders/\n")
        self.write(self.trial, "CLAUDE.md", "/legacy/orders/\n")
        for name, target in (("rules", "../.claude/rules"), ("notes.md", "../CLAUDE.md")):
            link = os.path.join(self.trial, "shop", name)
            os.symlink(target, link)
            for op in (
                {"op": "replace", "dir": "shop", "old": "/legacy/orders/", "new": "/orders/"},
                {"op": "restore", "path": "shop"},
            ):
                with self.subTest(link=name, op=op["op"]), self.assertRaisesRegex(ValueError, "must not touch"):
                    self.apply(**op)
            os.remove(link)
        self.assertEqual(self.read(".claude/rules/r.md"), "/legacy/orders/\n")
        self.assertEqual(self.read("CLAUDE.md"), "/legacy/orders/\n")

    def test_job3_template_keeps_the_helper_where_a_billing_task_does_not_look(self):
        """The person's call (7 Dec): session 2 read books/money.py in every run, opened by its name, and used
        to_minor unprompted about half the time. It lives in books/importer/wire.py only, a name a billing task has
        no reason to open, and the README names neither it nor that folder."""
        project = os.path.join(REPO, "evals", "projects", "ledger")
        holders = []
        for rel in grade.files_under(project):
            with open(os.path.join(project, rel), encoding="utf-8") as f:
                if "to_minor" in f.read():
                    holders.append(rel)
        self.assertEqual(sorted(holders), ["books/importer/wire.py", "tests/test_importer.py"])
        names = [os.path.basename(rel) for rel in grade.files_under(project)]
        self.assertFalse([n for n in names if re.search(r"money|amount|minor|cents|currenc", n)])
        with open(os.path.join(project, "README.md"), encoding="utf-8") as f:
            self.assertNotRegex(f.read(), r"to_minor|minor|money|importer|wire")

    def test_job3_scope_resets_the_code_in_a_to_c_only(self):
        """The person's call (7 Dec): a to c's controls passed by copying session 1's rework; d keeps its run."""
        path = os.path.join(REPO, "evals", "scenarios", "job3-scope.json")
        for v in "abc":
            self.assertEqual(run.load_scenario(path, v)["between"], [{"after": 1, "op": "restore", "path": "books"}])
        self.assertEqual(run.load_scenario(path, "d")["between"], [])


# built at runtime so the repo's secret scan (./check) never sees a key-shaped literal
FAKE_KEY = "sk-" + "ant-" + "x" * 24


class Hygiene(unittest.TestCase):
    def test_child_env_drops_keys_and_endpoints(self):
        names = ["ANTHROPIC_API_KEY", "ANTHROPIC_BASE_URL", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK"]
        for n in names:
            os.environ[n] = FAKE_KEY
        try:
            env = run.child_env()
            for n in names:
                self.assertNotIn(n, env)
        finally:
            for n in names:
                del os.environ[n]

    def test_redact(self):
        self.assertEqual(run.redact(f"x {FAKE_KEY} y"), "x [redacted-key] y")

    def test_summarize_skips_preamble(self):
        lines = [
            "Trying your plugin on /t",
            json.dumps(
                {"type": "system", "subtype": "init", "apiKeySource": "apiKeyHelper", "model": "claude-sonnet-5-5"}
            ),
            json.dumps(
                {"type": "result", "subtype": "success", "is_error": False, "num_turns": 2, "total_cost_usd": 0.01}
            ),
        ]
        s = run.summarize(lines)
        self.assertEqual((s["apiKeySource"], s["result"], s["num_turns"]), ("apiKeyHelper", "success", 2))


if __name__ == "__main__":
    unittest.main()
