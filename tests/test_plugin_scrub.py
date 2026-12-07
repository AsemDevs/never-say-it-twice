"""The scrubber (DECISIONS §15). Fake secrets are built at runtime in plugin_support."""

import unittest

import plugin_support as ps
from nsit import scrub

# Random tokens (seeded) that survive after an unnamed key like `value:`, out of 500 each. Measured 6 Dec 2026.
MISSED_OF_500 = {"alnum-20": 37, "base64-22": 20}
# Random values (seeded) that survive standing alone in a sentence, out of 500 each. Measured 7 Dec 2026. A base64
# key holding `/` and a base64url key holding `-` or `_` are never judged: the recorded gap (DECISIONS §15).
BARE_MISSED_OF_500 = {
    "alnum-24": 18,
    "alnum-32": 1,
    "base64-40": 242,
    "base64url-43": 389,
    "hex-32-with-suffix": 0,
    "uuid": 0,
}

ALNUM = ps.string.ascii_letters + ps.string.digits
HEX = "0123456789abcdef"


def seeded(seed):
    """token(n, alphabet) and uuid(), from their own seed, so the values don't depend on which tests ran first."""
    rng = ps.random.Random(seed)

    def token(n, alphabet=ALNUM):
        return "".join(rng.choice(alphabet) for _ in range(n))

    def uuid():
        return "-".join(token(n, HEX) for n in (8, 4, 4, 4, 12))

    return token, uuid


class Shapes(unittest.TestCase):
    def test_fake_secrets_are_stable_and_every_value_belongs_to_one(self):
        self.assertEqual(ps.fake_secrets(), ps.fake_secrets())
        joined = "\n".join(ps.fake_secrets().values())
        for value in ps.secret_values():
            self.assertIn(value, joined)

    def test_every_known_shape_is_dropped(self):
        for shape, secret in ps.fake_secrets().items():
            with self.subTest(shape=shape):
                out = scrub.scrub("before " + secret + " after")
                self.assertIn(scrub.REDACTED, out)
                values = [v for v in ps.secret_values() if v in secret]
                self.assertTrue(values)
                for value in values:
                    self.assertNotIn(value, out)
                self.assertTrue(out.startswith("before "), out)
                self.assertTrue(out.endswith(" after"), out)

    def test_url_keeps_scheme_and_host_drops_credentials(self):
        secret = ps.fake_secrets()["url_credentials"]
        out = scrub.scrub(secret)
        self.assertTrue(out.startswith("https://"), out)
        self.assertIn("example.com/repo.git", out)
        self.assertNotIn(secret.split(":")[2].split("@")[0], out)

    def test_high_entropy_keeps_the_key_name(self):
        out = scrub.scrub(ps.fake_secrets()["high_entropy"])
        self.assertTrue(out.startswith("API_TOKEN="), out)

    def test_high_entropy_after_colon(self):
        value = ps.chars(28)
        out = scrub.scrub("token: " + value)
        self.assertNotIn(value, out)

    def test_private_key_block_without_end_line(self):
        block = ps.fake_secrets()["private_key"]
        cut = block.rsplit("\n", 1)[0]  # the END line is missing, e.g. a pasted fragment
        out = scrub.scrub("key:\n" + cut)
        for line in cut.splitlines()[1:]:
            self.assertNotIn(line, out)

    def test_short_random_tokens_after_an_unnamed_key_are_dropped(self):
        b64 = ps.string.ascii_letters + ps.string.digits + "+/"
        for n, alphabet in [(20, None), (22, b64), (22, b64 + "/" * 8), (24, None), (32, None)]:
            value = ps.chars(n, alphabet) if alphabet else ps.chars(n)
            with self.subTest(value=value):
                self.assertNotIn(value, scrub.scrub("value: " + value))

    def test_miss_rate_on_short_random_tokens_after_an_unnamed_key(self):
        """Measured, then pinned, so a change to the rule shows. Recorded in DECISIONS "Slice 1's build"."""
        rng = ps.random.Random(42)
        b64 = ps.string.ascii_letters + ps.string.digits + "+/"
        alnum = ps.string.ascii_letters + ps.string.digits
        missed = {}
        for name, n, alphabet in [("alnum-20", 20, alnum), ("base64-22", 22, b64)]:
            tokens = ["".join(rng.choice(alphabet) for _ in range(n)) for _ in range(500)]
            missed[name] = sum(t in scrub.scrub("value: " + t) for t in tokens)
        self.assertEqual(missed, MISSED_OF_500)

    def test_named_secret_keys_drop_any_value(self):
        for key in [
            "password",
            "DB_PASSWORD",
            "client_secret",
            "API_TOKEN",
            "DATADOG_API_KEY",
            "accessKey",
            "private_key",
            "credentials",
        ]:
            value = "Xk9QmLp" + "WzRtBnC"  # one digit, short: only the key's name gives it away
            with self.subTest(key=key):
                self.assertEqual(scrub.scrub(key + "=" + value), key + "=" + scrub.REDACTED)
                self.assertEqual(scrub.scrub(key + ": " + value), key + ": " + scrub.REDACTED)

    def test_named_secret_keys_after_another_key_or_in_a_url(self):
        value = "Xk9QmLp" + "WzRtBnC"
        for text in [
            "https" + "://hooks.example.com/notify?token=" + value,
            "https" + "://api.example.com/v1/items?page=2&api_key=" + value,
            "db: password=" + value,
            "env: API_TOKEN=" + value,
            "a=1 b=2 secret=" + value,
        ]:
            with self.subTest(text=text):
                self.assertNotIn(value, scrub.scrub(text))

    def test_long_hex_after_assignment_is_dropped(self):
        value = ps.chars(40, "0123456789abcdef")  # a git sha looks the same: dropped too, on purpose
        self.assertNotIn(value, scrub.scrub("commit: " + value))

    def test_lower_case_password_with_digits_is_dropped(self):
        value = "correct" + "horse" + "battery" + "2024"
        self.assertNotIn(value, scrub.scrub("password: " + value))

    def test_a_value_standing_alone_in_prose_is_dropped_whole(self):
        # job 1 variant c's shape: a token pasted in a sentence, with no `Bearer `, `=` or `:`
        token, uuid = seeded(7)
        values = [
            token(32),
            token(40),
            token(30) + "==",
            token(40, ALNUM + "+"),  # base64 without `/`
            token(32, HEX),
            token(40, HEX.upper()),
            "key-" + token(32, HEX),  # the hex shape, with a short prefix or suffix
            token(32, HEX) + "-us21",
            uuid(),
        ]
        for value in values:
            for text in [
                "The backend blocked our token {} over it last week.",
                "({})",
                "`{}`",
                '"{}"',
                "use {}, then retry",
                "Our token is {}.",
                "Is it {}?",
                "Rotate {}!",
            ]:
                with self.subTest(text=text.format(value)):
                    self.assertEqual(scrub.scrub(text.format(value)), text.format(scrub.REDACTED))

    def test_the_hex_shape_is_dropped_after_an_unnamed_key(self):
        # _AFTER_ASSIGN's vowel test lets about half of these through on its own
        token, _ = seeded(8)
        for _ in range(50):
            value = token(32, HEX) + "-us21"
            with self.subTest(value=value):
                self.assertNotIn(value[:24], scrub.scrub("MAILCHIMP=" + value))
                self.assertNotIn(value[:24], scrub.scrub("value: " + value))

    def test_miss_rate_on_values_standing_alone(self):
        """Measured, then pinned, so a change to the rule shows."""
        token, uuid = seeded(42)
        b64, b64url = ALNUM + "+/", ALNUM + "-_"
        missed = {}
        for name, make in [
            ("alnum-24", lambda: token(24)),
            ("alnum-32", lambda: token(32)),
            ("base64-40", lambda: token(40, b64)),
            ("base64url-43", lambda: token(43, b64url)),
            ("hex-32-with-suffix", lambda: token(32, HEX) + "-us21"),
            ("uuid", uuid),
        ]:
            values = [make() for _ in range(500)]
            missed[name] = sum(v in scrub.scrub("our token " + v + " got blocked") for v in values)
        self.assertEqual(missed, BARE_MISSED_OF_500)

    def test_a_value_between_backslashes_or_escapes_is_dropped(self):
        # escaped text from logs and code: a quote, newline, unicode, hex, octal or NUL escape on either side, or a
        # plain backslash. Guards against any exception for text between two backslashes (KnownOverRedaction)
        token, _ = seeded(16)
        for value in [token(32), token(32, HEX), token(40)]:
            for text in [
                "\\0{}\\0",
                "\\042{}\\042",
                "\\s{}\\s",
                "\\Q{}\\E",
                'body: \\"{}\\"',
                "see \\{}",
                "{}\\ is the one",
                "line one\\n{}\\nline two",
                "\\t{}\\t",
                "{{\\u0022apiKey\\u0022:\\u0022{}\\u0022}}",
                "?token\\u003d{}\\u0026page=2",
                "{{\\x22api_key\\x22:\\x22{}\\x22}}",
                "\\b{}\\b",
                "\\f{}\\f",
                "\\a{}\\a",
                "\\e{}\\e",
                "\\v{}\\v",
                "\\U0001F600{}\\U0001F600",
                "\\N{{BULLET}}{}\\N",
            ]:
                with self.subTest(text=text.format(value)):
                    self.assertNotIn(value, scrub.scrub(text.format(value)))

    def test_none_and_empty(self):
        self.assertEqual(scrub.scrub(""), "")
        self.assertIsNone(scrub.scrub(None))


class FalsePositives(unittest.TestCase):
    KEEP = (
        "Use `gateway.dispatch` for every API call, never `get_json`.",
        "shop/**",
        "src/api/**/*.ts",
        "Bash(npm test*)",
        "Edit(src/legacy/**)",
        "2026-12-06",
        "until: branch-merged:redesign",
        "anchor: src/api/client.ts::retryFetch",
        "why: the http helpers skip the gateway's rate limiting",
        'said: "no, use retryFetch, fetch breaks auth" (you, 2026-12-05)',
        "Run tests with `make test`, not `npm test`.",
        "anchor: src/AuthenticationMiddlewareFactory.ts",
        "See https://github.com/Org/Repo/issues/42 for the bug.",
        "anchor: src/api/v2/UserClient.ts::retryFetch",
        "key: OAuth2ClientCredentialsFlow",
        "docs: https://example.com/issues/123456789/comments/987654321",
        "Use the basic configuration from the template.",
        "path: Services/Billing/V2/InvoiceRenderer2024.swift",
        "Timestamps use the format: iso8601_with_tz_offset",
        "handler: XMLHttpRequestFactory",
        "The secret: keep the cache warm before deploys.",
        "token: see the auth docs",
        "Keep DATABASE_URL in the environment, never in code.",
        "See https://example.com/docs/api for the endpoints.",
        "The bearer of bad news is the CI job.",
        # long words standing alone (the bare pass)
        "Wrap it in AuthenticationMiddlewareFactory first.",
        "Call OAuth2ClientCredentialsFlowHandlerFactory once.",
        "The internationalization_and_localization helpers live in core.",
        "test_a_scoped_rule_writes_the_pointer_into_project_md fails.",
        "Run it with --max-budget-usd-per-turn-and-session set.",
        "The CONFIGURATION_DIRECTORY_OVERRIDE variable wins.",
        "Upload to the s3_bucket_for_ec2_instances_backup bucket.",
        "Load settings.production.override.json first.",
        # names with several digit runs, and paths and dotted names: never judged
        "Always use claude-3-5-sonnet-20241022 here, not the latest alias.",
        'model="claude-sonnet-4-5-20250929"',
        "model: claude-3-5-haiku-20241022",
        "See 2026-12-07-release-notes for the list.",
        "Branch JIRA-1234-fix-oauth2-login-v3 is the one.",
        "test_http_401_403_and_404_are_mapped covers it.",
        "Edit packages/cli/src/commands/init.js, then run quick-check.",
        "Read docs.example.com/guide/getting-started-with-workspaces first.",
        "Services/Billing/V2/InvoiceRenderer2024.swift is the one.",
        "Edit src/UI/V2/AppShell/NavBar/TabView.tsx first.",
        "Edit src/Acme.Billing.Api/Controllers/InvoiceController2024V3.cs first.",
        "See https://github.com/Org/Repo/issues/42.",
        "com.example.payments.InvoiceServiceImpl2 handles it.",
        "Read docs/API/v2/ClientConfiguration/README.md first.",
    )

    def test_ordinary_text_survives(self):
        for text in self.KEEP:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_hex_and_uuids_inside_paths_and_urls_survive(self):
        token, uuid = seeded(9)
        for text in [
            "Load dist/app-" + token(32, HEX) + ".js first.",
            "Open https://example.com/items/" + uuid() + "/edit to see it.",
            "It lives in .git/objects/ab/" + token(38, HEX) + " now.",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_a_scope_glob_or_anchor_path_skips_the_bare_pass(self):
        token, _ = seeded(10)
        name = "Ec2Instance" + "S3BucketMigratorV2"  # dropped standing alone in prose (KnownOverRedaction)
        for glob in [name + "*", token(32, HEX) + "*.snap"]:
            with self.subTest(glob=glob):
                self.assertEqual(scrub.scrub(glob, bare=False), glob)
                self.assertNotEqual(scrub.scrub(glob), glob)
        secret = ps.fake_secrets()["bare_token"]
        self.assertEqual(scrub.scrub_anchor(name + "::" + secret), name + "::" + scrub.REDACTED)
        self.assertEqual(scrub.scrub_anchor(name + "::Run"), name + "::Run")


class KnownGaps(unittest.TestCase):
    """Values the bare pass never judges, because `/`, `.`, `-` or `_` sit inside them as in a path or a name
    (the person's call, 7 Dec: the scrubber rebuilt narrow). Their measured miss rates are BARE_MISSED_OF_500."""

    def test_base64_dotted_and_base64url_keys_alone_in_prose_are_kept(self):
        token, _ = seeded(11)
        for value in [
            token(20) + "/" + token(19),  # base64 with `/`, an AWS secret key's shape
            token(20) + "_" + token(22),  # base64url
            "SG." + token(22) + "." + token(43),  # a dotted key, SendGrid's shape
        ]:
            text = "The backend blocked our token " + value + " over it last week."
            with self.subTest(value=value):
                self.assertEqual(scrub.scrub(text), text)


class KnownOverRedaction(unittest.TestCase):
    """Accepted costs, pinned so a change shows (the person's call, 6 Dec: err on the safe side)."""

    def test_consonant_heavy_paths_and_identifiers_are_redacted(self):
        for text, kept in [
            ("Put the handlers in: cmd/k8s-ctrl/pkg/grpc/v2", "Put the handlers in: "),
            ("anchor: internal/pkg/grpc/svc2.go", "anchor: "),
            ("parser: getHTTP2ResponseXMLParser", "parser: "),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), kept + scrub.REDACTED)

    def test_a_long_camel_case_name_with_three_digit_runs_is_redacted(self):
        name = "Ec2Instance" + "S3BucketMigratorV2"  # no `/`, `.`, `-` or `_`, digits in three runs: reads as a token
        self.assertEqual(scrub.scrub(f"Use {name} here."), f"Use {scrub.REDACTED} here.")

    def test_a_random_looking_folder_in_a_windows_path_is_redacted(self):
        # `\` doesn't protect a folder the way `/` does: text between two backslashes can't be told apart from an
        # escaped value in a log (`\x22<token>\x22`, `\0<token>\0`), so it is judged as if standing alone. A
        # scope glob or an anchor's path skips the bare pass, so a rule's scope keeps such a path whole.
        token, uuid = seeded(17)
        name = "Ec2Instance" + "S3BucketMigratorV2"
        for folder in [name, token(32, HEX), uuid()]:
            text = "Edit src\\" + folder + "\\main.cs first."
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), "Edit src\\" + scrub.REDACTED + "\\main.cs first.")
        anchor = "src\\" + name + "\\main.cs::Run"
        self.assertEqual(scrub.scrub_anchor(anchor), anchor)

    def test_a_git_sha_in_prose_is_redacted(self):
        sha = "3f2a9c41d0b7e5a8" + "6c1f04b92e7d3a5c" + "8b0e6f21"  # 40 hex: a git sha, or a hex key
        for text, out in [
            (f"Don't revert past {sha}.", f"Don't revert past {scrub.REDACTED}."),
            (f"Branch fix-{sha} is the one.", f"Branch {scrub.REDACTED} is the one."),  # a short prefix goes too
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_code_after_a_secret_named_key_is_redacted(self):
        for text in ["token: process.env.GITHUB_TOKEN", "password=getpass.getpass()", "tokenizer=bert-base-uncased"]:
            with self.subTest(text=text):
                self.assertIn(scrub.REDACTED, scrub.scrub(text))


class Speed(unittest.TestCase):
    def test_a_long_word_full_of_keywords_is_linear(self):
        start = ps.time.monotonic()
        scrub.scrub("token" * 20000)
        scrub.scrub("password" * 20000 + "=" + "x" * 50)
        scrub.scrub("a:" * 50000)
        scrub.scrub("k=v&" * 25000)
        scrub.scrub("token:" * 20000)
        scrub.scrub("Xk9" * 30000)
        scrub.scrub("a b" * 30000 + "/" + "Xk9" * 30000)
        scrub.scrub("x" + "." * 100000)
        scrub.scrub("aB3/" * 25000)
        scrub.scrub("0a" * 50000 + "/")
        scrub.scrub(("ab12" * 8 + " ") * 3000)
        self.assertLess(ps.time.monotonic() - start, 1.0)

    def test_a_long_run_of_words_joined_by_dots_or_dashes_is_linear(self):
        # the credentials-in-a-URL pass scanned from every word start to the end of the run (CI: 2.9 s, 7 Dec)
        start = ps.time.monotonic()
        scrub.scrub(("ab12" * 8 + "-") * 3000)
        scrub.scrub("aB3." * 25000)
        self.assertLess(ps.time.monotonic() - start, 0.5)

    def test_url_credentials_with_a_long_scheme(self):
        token, _ = seeded(15)  # its own seed: the shared one feeds the fake secrets
        secret = token(16)
        for scheme in ["postgresql+psycopg2", "oracle+cx_oracle", "redshift+redshift_connector", "a" * 32]:
            with self.subTest(scheme=scheme):
                self.assertNotIn(secret, scrub.scrub(scheme + "://deploy:" + secret + "@example.com/x"))


class SecretFiles(unittest.TestCase):
    def test_secret_file_names(self):
        for path in [
            ".env",
            ".env.local",
            "config/.env.production",
            ".envrc",
            ".env-local",
            ".env_prod",
            "certs/server.pem",
            "deploy/id_rsa",
            "id_ed25519",
            "aws/credentials",
            "credentials.json",
            ".netrc",
            ".pypirc",
            "keys/app.key",
            "store.p12",
        ]:
            with self.subTest(path=path):
                self.assertTrue(scrub.is_secret_file(path))

    def test_ordinary_file_names(self):
        for path in [
            "shop/gateway.py",
            ".env.example",
            ".env.sample",
            "docs/environment.md",
            "src/keys.py",
            "README.md",
            "envoy.yaml",
        ]:
            with self.subTest(path=path):
                self.assertFalse(scrub.is_secret_file(path))

    def test_anchor_in_a_secret_file_keeps_only_the_path(self):
        self.assertEqual(scrub.scrub_anchor(".env::STRIPE_SECRET"), ".env")

    def test_ordinary_anchor_is_kept(self):
        self.assertEqual(scrub.scrub_anchor("src/api/client.ts::retryFetch"), "src/api/client.ts::retryFetch")

    def test_anchor_value_is_scrubbed(self):
        secret = ps.fake_secrets()["github"]
        anchor = scrub.scrub_anchor("src/x.py::" + secret)
        assert anchor is not None  # narrows the Optional; a None already failed this test (assertNotIn raised)
        self.assertNotIn(secret, anchor)

    def test_an_anchor_literal_is_still_judged_after_the_double_colon(self):
        # `::` puts the literal after a `:`, so the values the bare pass never judges are still caught there
        token, _ = seeded(13)
        for value in [token(20) + "/" + token(19), token(20) + "_" + token(22), "SG." + token(22) + "." + token(43)]:
            with self.subTest(value=value):
                self.assertEqual(scrub.scrub_anchor("src/aws.ts::" + value), "src/aws.ts::" + scrub.REDACTED)
        for _ in range(5):  # 20 to 23 characters: too short for the bare pass, judged as after `:`
            value = token(22)
            with self.subTest(value=value):
                self.assertEqual(scrub.scrub_anchor("src/aws.ts::" + value), "src/aws.ts::" + scrub.REDACTED)

    def test_a_secret_named_path_keeps_the_double_colon_and_the_literal_is_judged(self):
        # the word before `::` holds a secret name: scrubbing the whole anchor would eat the second colon
        token, uuid = seeded(14)
        for path in ["scripts/get-token", "bin/rotate_secret", "config/api_key"]:
            for literal in [
                "tenant_id " + uuid(),
                "refresh " + "7Hq" + "K2mZp9XwR4tLb8NcV3sJd",
                "deploy " + token(32, HEX),
            ]:
                secret = literal.split(" ", 1)[1]  # after the first space: left to the bare pass alone
                with self.subTest(path=path, literal=literal):
                    out = scrub.scrub_anchor(path + "::" + literal)
                    assert out is not None  # narrows the Optional
                    self.assertTrue(out.startswith(path + "::"), out)
                    self.assertNotIn(secret, out)

    def test_a_short_value_right_after_a_secret_named_path_is_dropped(self):
        # the word right before `::` names a secret, as `api_key:` would, so the value after it goes whatever it
        # looks like (8+ characters); too short for the `:` pass and the bare pass, it was kept
        value = "hunter2" * 2
        for path in ["config/api_key", "scripts/get-token", "bin/rotate_secret", "env/DB_PASSWORD"]:
            with self.subTest(path=path):
                self.assertEqual(scrub.scrub_anchor(path + "::" + value), path + "::" + scrub.REDACTED)
                self.assertEqual(
                    scrub.scrub_anchor(path + "::" + value + " rotated"), path + "::" + scrub.REDACTED + " rotated"
                )
                self.assertEqual(scrub.scrub_anchor(path + '::"' + value + '"'), path + '::"' + scrub.REDACTED + '"')
        # a secret word earlier in the path, not right before `::`, leaves an ordinary literal alone
        for anchor in ["src/token_utils.py::parse_header", "secrets/app.py::load_settings"]:
            with self.subTest(anchor=anchor):
                self.assertEqual(scrub.scrub_anchor(anchor), anchor)

    def test_no_anchor(self):
        self.assertIsNone(scrub.scrub_anchor(None))


if __name__ == "__main__":
    unittest.main()
