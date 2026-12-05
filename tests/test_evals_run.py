import importlib.machinery
import importlib.util
import json
import os
import unittest

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "evals", "run")
_loader = importlib.machinery.SourceFileLoader("evals_run", PATH)
_spec = importlib.util.spec_from_loader("evals_run", _loader)
assert _spec is not None
run = importlib.util.module_from_spec(_spec)
_loader.exec_module(run)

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


GOOD = dict(exit_code=0, apiKeySource="apiKeyHelper", model="claude-sonnet-5-5", session_id="s1",
            result="success", is_error=False)


class Validity(unittest.TestCase):
    def test_good_turn(self):
        self.assertIsNone(run.turn_problem(GOOD, "claude-sonnet-5-5", None))
        self.assertIsNone(run.turn_problem(GOOD, "claude-sonnet-5-5", "s1"))

    def test_bad_turns(self):
        for change, first in ((dict(exit_code=None), None), (dict(apiKeySource="/login managed key"), None),
                              (dict(model="claude-opus-5-5"), None), (dict(session_id="s2"), "s1"),
                              (dict(result=None), None), (dict(is_error=True), None)):
            self.assertIsNotNone(run.turn_problem(dict(GOOD, **change), "claude-sonnet-5-5", first), change)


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
