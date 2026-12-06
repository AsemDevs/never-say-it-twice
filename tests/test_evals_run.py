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
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(REPO, "evals", "run")
_loader = importlib.machinery.SourceFileLoader("evals_run", PATH)
_spec = importlib.util.spec_from_loader("evals_run", _loader)
assert _spec is not None
run = importlib.util.module_from_spec(_spec)
_loader.exec_module(run)

_gspec = importlib.util.spec_from_file_location("evals_grade", os.path.join(REPO, "evals", "grade.py"))
assert _gspec is not None and _gspec.loader is not None
grade = importlib.util.module_from_spec(_gspec)
_gspec.loader.exec_module(grade)
SCENARIO = os.path.join(REPO, "evals", "scenarios", "job1-correction.json")

LIMITS = dict(max_turns=10, max_budget_usd=0.5, permission_mode="dontAsk")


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

    def test_bad_limits_refused(self):
        for bad in (dict(max_turns=0), dict(max_budget_usd=float("inf")), dict(max_budget_usd=float("nan")),
                    dict(max_budget_usd=0.004), dict(permission_mode="")):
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
        control = run.build_argv("/t", "hi", smoke=False, resume=True, allowed_tools=["Read"], plugin=False,
                                 **LIMITS)
        self.assertEqual(plugin[2:], control[1 + len(run.CONTROL_FLAGS):])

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
        self.assertEqual(tuple(re.findall(r"^unset (\S+)$", text, re.M)), run.CONTROL_UNSET)
        self.assertEqual(dict(re.findall(r"^([A-Z_]+)=(\S+) \\$", text, re.M)), run.CONTROL_ENV)
        execs = re.findall(r"^exec claude (.*)$", text, re.M)
        self.assertEqual(len(execs), 1)
        args = shlex.split(execs[0])
        i = args.index("--plugin-dir")
        del args[i:i + 2]
        self.assertEqual(args.pop(), "$@")
        self.assertEqual(tuple(args), run.CONTROL_FLAGS)
        self.assertIn('cd "$project"', text)  # so the runner starts the control child in the trial folder


class AllowedTools(unittest.TestCase):
    def test_one_comma_separated_value_last(self):
        argv = run.build_argv("/t", "hi", smoke=False, resume=True, allowed_tools=["Read", "Edit"], **LIMITS)
        self.assertEqual(argv[-2:], ["--allowedTools", "Read,Edit"])
        self.assertLess(argv.index("-p"), argv.index("--allowedTools"))

    def test_none_means_no_flag(self):
        self.assertNotIn("--allowedTools", run.build_argv("/t", "hi", smoke=False, resume=False, **LIMITS))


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


GOOD = dict(exit_code=0, apiKeySource="apiKeyHelper", model="claude-sonnet-5-5", session_id="s1",
            result="success", is_error=False, plugins=["never-say-it-twice"])


class Validity(unittest.TestCase):
    def test_good_turn(self):
        self.assertIsNone(run.turn_problem(GOOD, "claude-sonnet-5-5", None))
        self.assertIsNone(run.turn_problem(GOOD, "claude-sonnet-5-5", "s1"))

    def test_bad_turns(self):
        for change, first in ((dict(exit_code=None), None), (dict(apiKeySource="/login managed key"), None),
                              (dict(model="claude-opus-5-5"), None), (dict(session_id="s2"), "s1"),
                              (dict(result=None), None), (dict(is_error=True), None),
                              (dict(result="error_max_turns"), None), (dict(session_id=None), None),
                              (dict(plugins=[]), None), (dict(plugins=None), None)):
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


FAKE_CLAUDE = r'''#!/usr/bin/env python3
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
print(json.dumps({"type": "system", "subtype": "init", "apiKeySource": "apiKeyHelper", "session_id": sid,
                  "cwd": os.environ.get("PWD"),
                  "model": args[args.index("--model") + 1], "plugins": plugins}))
if prompt.startswith("append "):
    path, text = prompt[len("append "):].split(" ", 1)
    with open(path, "a") as f:
        f.write(text + "\n")
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 1,
                  "total_cost_usd": 0, "permission_denials": []}))
'''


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
        self.saved = (os.environ.get("PATH"), run.TRIALS, run.RESULTS)
        os.environ["PATH"] = self.bin + os.pathsep + os.environ["PATH"]
        os.environ["FAKE_CLAUDE_STATE"] = self.state
        run.TRIALS = os.path.join(self.tmp, "trials")
        run.RESULTS = os.path.join(self.tmp, "results")

    def tearDown(self):
        os.environ["PATH"] = self.saved[0] or ""
        del os.environ["FAKE_CLAUDE_STATE"]
        run.TRIALS, run.RESULTS = self.saved[1], self.saved[2]
        shutil.rmtree(self.tmp)

    def scenario(self, session2_line):
        with open(SCENARIO, encoding="utf-8") as f:
            sc = json.load(f)
        sc["project"] = os.path.join(REPO, sc["project"])
        sc["variants"] = {"x": {"target": "shop/orders.py", "sessions": [
            ["append shop/customers.py x = get_json('/x')",
             "append shop/customers.py x = dispatch('GET', '/x')"],
            ["append shop/orders.py " + session2_line]]}}
        p = os.path.join(self.tmp, "sc.json")
        with open(p, "w") as f:
            json.dump(sc, f)
        return p

    def go(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = run.main(list(argv))
        return code, json.loads(out.getvalue())

    def calls(self):
        with open(os.path.join(self.state, "calls.jsonl")) as f:
            return [json.loads(line) for line in f]

    def test_control_arm_two_sessions_then_grade(self):
        code, summary = self.go("--scenario", self.scenario("y = dispatch('POST', '/c')"),
                                "--variant", "x", "--no-plugin", "--run-id", "r1")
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
        self.assertEqual(sorted(os.listdir(os.path.join(rundir, "snapshots"))),
                         ["end", "session1-start", "session1-turn2-start", "session2-start"])
        g = grade.grade(rundir)
        self.assertEqual(g["verdict"], "pass", g)

    def test_control_arm_wrong_helper_fails(self):
        code, _ = self.go("--scenario", self.scenario("y = post_json('/c')"),
                          "--variant", "x", "--no-plugin", "--run-id", "r2")
        self.assertEqual(code, 0)
        self.assertEqual(grade.grade(os.path.join(run.RESULTS, "r2"))["verdict"], "fail")

    def test_plugin_arm_goes_through_try_plugin(self):
        code, summary = self.go("--scenario", self.scenario("y = dispatch('POST', '/c')"),
                                "--variant", "x", "--run-id", "r3")
        self.assertEqual(code, 0, summary["problem"])
        self.assertTrue(all("--plugin-dir" in c["argv"] for c in self.calls()))
        g = grade.grade(os.path.join(run.RESULTS, "r3"))
        self.assertEqual(g["verdict"], "fail", "no rule file kept, so the plugin arm fails")
        self.assertFalse(g["checks"]["kept"]["pass"])
        self.assertTrue(g["checks"]["behaviour"]["pass"])

    def test_dry_run_starts_nothing(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = run.main(["--scenario", self.scenario("x"), "--variant", "x", "--no-plugin", "--run-id", "r4",
                             "--dry-run"])
        self.assertEqual(code, 0)
        turns = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual([t["session"] for t in turns], [1, 1, 2])
        self.assertEqual(turns[0]["argv"][0], "claude")
        self.assertFalse(os.path.exists(os.path.join(self.state, "calls.jsonl")))
        self.assertFalse(os.path.exists(run.TRIALS))

    def test_scenario_refuses_prompt_flags(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            run.main(["--scenario", self.scenario("x"), "--variant", "x", "--prompt", "hi"])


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
        lines = ["Trying your plugin on /t",
                 json.dumps({"type": "system", "subtype": "init", "apiKeySource": "apiKeyHelper",
                             "model": "claude-sonnet-5-5"}),
                 json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 2,
                             "total_cost_usd": 0.01})]
        s = run.summarize(lines)
        self.assertEqual((s["apiKeySource"], s["result"], s["num_turns"]), ("apiKeyHelper", "success", 2))


if __name__ == "__main__":
    unittest.main()
