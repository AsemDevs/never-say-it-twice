"""The scrubber (DECISIONS §15). Fake secrets are built at runtime in plugin_support."""

import unittest

import plugin_support as ps
from nsit import scrub

# Random tokens (seeded) that survive after an unnamed key like `value:`, out of 500 each. Measured 6 Dec 2026.
MISSED_OF_500 = {"alnum-20": 37, "base64-22": 20}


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
    )

    def test_ordinary_text_survives(self):
        for text in self.KEEP:
            with self.subTest(text=text):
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
        self.assertLess(ps.time.monotonic() - start, 1.0)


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

    def test_no_anchor(self):
        self.assertIsNone(scrub.scrub_anchor(None))


if __name__ == "__main__":
    unittest.main()
