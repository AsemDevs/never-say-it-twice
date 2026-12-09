"""The scrubber (DECISIONS.md, Secrets). Fake secrets are built at runtime in plugin_support."""

import os
import re
import shutil
import tempfile
import threading
import time
import unittest

import plugin_support as ps
from nsit import guards, scrub, store


class MentionsSecret(unittest.TestCase):
    """Words that mention a password, token, key or secret are not quoted in the said line. Hiding more costs only a
    quote; where it can't tell, it hides (only the quote of the person's words is skipped)."""

    def test_mentions(self):
        for text in [
            "the password is hunter2",
            "PGPASSWORD",
            "MySQLPassword",
            "the passphrase",
            "a token",
            "Secrets go in the vault",
            "use the APIKEY",
            "apikey",
            "APIKey",
            "the privatekey is in the vault",
            "sshkey",
            "rotate the keys",
            "DB_PASS",
            "db_pw",
            "dbPass",
            "DB_PWD",
            # a key inside a camelCase name, and pass or pw joined without `_`
            "the privateKeyPem is hunter2hunter2",
            "the apiKeyValue is abc123",
            "always export DBPASS=hunter2 before the deploy",
            "the dbpass is hunter2",
            "the DBPass is hunter2",
            "the userPW is hunter2",
            "the dbPassValue is x",
            # joined by `-` or `.`, standing alone as a name, and pw (pass, pw and pwd count anywhere but in the plain
            # English words)
            "always run it with --db-pass hunter2",
            "db-pass: hunter2",
            "DB-PASS=hunter2",
            "smtp.pass = hunter2",
            "db.pw = x",
            "db-pwd x",
            "the pw is hunter2",
            "PW=hunter2",
            "PASS=hunter2",
            "export PASS=hunter2",
            "pass: 'hunter2'",
            "PWD=hunter2",
            "--pwd hunter2",
            "--pass hunter2",
            "passFile",
            "pass1=hunter2",
            # credentials and creds, anywhere (DECISIONS, Source: who said it, when)
            "prod db credentials are admin / Hunter-22",
            "the credential is admin / Hunter-22",
            "CREDENTIALS_FILE=x",
            "creds are admin / Hunter-22",
            "the cred is x",
            "DB_CREDS=x",
            "dbCreds",
            # a part after it in a camelCase name starts with a capital: still a name form of creds
            "credsFile: admin / Hunter-22",
            "dbCredsFile has admin / Hunter-22",
            "CredsProvider=admin/Hunter-22",
            "the CredStore holds admin / Hunter-22",
            # creds runs on in lower case too (the person: "count credsfile and cookies")
            "credsfile: admin / Hunter-22",
            "dbcredsfile=admin / Hunter-22",
            # auth and cookie only as a name a value follows
            "auth: admin / Hunter-22",
            "AUTH=admin:Hunter-22",
            "basic_auth: admin / x",
            "redisAuth = x",
            "Cookie: sid=x",
            "Set-Cookie: sid=x",
            "session_cookie=x",
            "authorization: admin / Hunter-22",
            "Proxy-Authorization: admin / Hunter-22",
            "OAUTH=admin:Hunter-22",
            "Cookies: sid=abc",
            "cookies=sid=abc",
            "SESSION_COOKIES=abc",
        ]:
            with self.subTest(text=text):
                self.assertTrue(scrub.mentions_secret(text))

    def test_the_example_is_not_quoted(self):
        said = "prod db credentials are admin / Hunter-22"
        self.assertEqual(store.quoted(said), store.NOT_QUOTED)

    def test_no_mention(self):
        for text in [
            "tests pass on main",
            "the tests pass.",
            "it passed",
            "it passes now",
            "passing tests",
            "Pass the flag through",
            "run pwd before the build",
            "PWD",
            "",
            # cred inside other words, and auth or cookie with no value after them
            "the credit card form",
            "an incredible speedup",
            "credits roll at the end",
            "accredited builds only",
            "the auth middleware retries once",
            "auth goes through the gateway",
            "author: Jane",
            "OAuth flow first",
            "authentication lives in auth/reset.py",
            "the cookie banner shows once",
            "cookies expire nightly",
        ]:
            with self.subTest(text=text):
                self.assertFalse(scrub.mentions_secret(text))

    def test_listed_limits_are_still_quoted(self):
        # known limits, listed rather than fixed (DECISIONS.md, Source: who said it, when)
        for text in [
            "the staging pass is hunter2",  # a plain word, then a value with no `=` or `:`
            "the db pwd is hunter2",
            "pass：hunter2",  # a full-width colon
            "the db pswd is hunter2",  # other short forms and look-alike spellings
            "p@ssword x",
            "pa55word x",
            "Ｐａｓｓｗｏｒｄ",  # another script
        ]:
            with self.subTest(text=text):
                self.assertFalse(scrub.mentions_secret(text))

    def test_a_long_text_is_read_fast(self):
        started = time.monotonic()
        for unit in ("pass", "pw", "pass ", "a-pass.", "pwd "):
            scrub.mentions_secret(unit * 200000)
        self.assertLess(time.monotonic() - started, 5.0)


# Random tokens (seeded) that survive after an unnamed key like `value:`, out of 500 each, as measured.
MISSED_OF_500 = {"alnum-20": 37, "base64-22": 20}
# Random values (seeded) that survive standing alone in a sentence, out of 500 each, as measured. A base64
# key holding `/` and a base64url key holding `-` or `_` are never judged: the recorded gap (DECISIONS.md, Secrets).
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


UPPER_ALNUM = ps.string.ascii_uppercase + ps.string.digits
LOWER_ALNUM = ps.string.ascii_lowercase + ps.string.digits
WORD = ALNUM + "_-"
B64 = ALNUM + "+/"


def gitleaks_samples():
    """[(gitleaks rule id, prefix, a value of that shape)] for the shapes taken from gitleaks, built at runtime from
    their own seed. Each prefix is written in pieces, so no file in the repo holds a key-shaped literal."""
    t, uuid = seeded(23)
    teams = uuid() + "@" + uuid() + "/IncomingWebhook/" + t(32, LOWER_ALNUM) + "/" + uuid()
    rows = [
        ("1password-secret-key", "A3" + "-", "-".join(t(n, UPPER_ALNUM) for n in (6, 11, 5, 5, 5))),
        ("1password-service-account-token", "ops" + "_eyJ", t(260, B64)),
        ("age-secret-key", "AGE-SECRET" + "-KEY-1", t(58, "QPZRY9X8GF2TVDW0S3JN54KHCE6MUA7L")),
        ("alibaba-access-key-id", "LT" + "AI", t(20)),
        ("artifactory-api-key", "AK" + "Cp", t(69)),
        ("artifactory-reference-token", "cmV" + "md", t(59)),
        ("atlassian-api-token", "ATA" + "TT3", t(186, WORD)),
        (
            "authress-service-client-access-key",
            "auth" + "ress_",
            t(10, LOWER_ALNUM) + "." + t(5) + ".acc_" + t(20) + "." + t(40, B64),
        ),
        ("aws-access-token", "AS" + "IA", t(16, "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567")),
        ("aws-amazon-bedrock-api-key-long-lived", "AB" + "SK", t(120, B64)),
        ("aws-amazon-bedrock-api-key-short-lived", "bedrock-api-key-" + "YmVkcm9jay5hbWF6b25hd3MuY29t", t(80, B64)),
        ("azure-ad-client-secret", t(3) + "8Q" + "~", t(32)),
        ("clickhouse-cloud-api-secret-key", "4b" + "1d", t(38)),
        ("clojars-api-token", "CLO" + "JARS_", t(60, LOWER_ALNUM)),
        ("cloudflare-origin-ca-key", "v1" + ".0-", t(24, HEX) + "-" + t(146, HEX)),
        ("databricks-api-token", "da" + "pi", t(32, HEX)),
        ("digitalocean-pat", "dop" + "_v1_", t(64, HEX)),
        ("doppler-api-token", "dp" + ".pt.", t(43)),
        ("duffel-api-token", "duf" + "fel_live_", t(43, WORD)),
        ("dynatrace-api-token", "dt0" + "c01.", t(24, UPPER_ALNUM) + "." + t(64)),
        ("easypost-api-token", "EZ" + "AK", t(54)),
        ("facebook-page-access-token", "EA" + "AM", t(120)),
        ("flutterwave-secret-key", "FLWSECK" + "_TEST-", t(32, "abcdefgh0123456789") + "-X"),
        ("flyio-access-token", "fo" + "1_", t(43, WORD)),
        ("frameio-api-token", "fio" + "-u-", t(64, WORD)),
        ("gitlab-pat", "gl" + "pat-", t(20, WORD)),
        ("gitlab-pat-routable", "gl" + "pat-", t(27, WORD) + "." + t(9, LOWER_ALNUM)),
        ("gitlab-runner-authentication-token", "gl" + "rt-", t(20, WORD)),
        ("gitlab-rrt", "GR13" + "48941", t(20, WORD)),
        ("grafana-api-key", "eyJr" + "Ijoi", t(80)),
        ("grafana-cloud-api-token", "gl" + "c_", t(40, B64)),
        ("grafana-service-account-token", "gl" + "sa_", t(32) + "_" + t(8, HEX)),
        ("hashicorp-tf-api-token", t(14, LOWER_ALNUM) + ".atlas" + "v1.", t(64, WORD)),
        ("heroku-api-key-v2", "HRKU" + "-AA", t(58, WORD)),
        ("huggingface-access-token", "h" + "f_", t(34, ps.string.ascii_letters)),
        ("infracost-api-token", "ic" + "o-", t(32)),
        ("intra42-client-secret", "s-s4" + "t2ud-", t(64, HEX)),
        ("jwt-base64", "ZXl" + "K", t(60, B64)),
        ("linear-api-key", "lin" + "_api_", t(40)),
        ("maxmind-license-key", t(6) + "_", t(29) + "_m" + "mk"),
        ("microsoft-teams-webhook", "https://acme.web" + "hook.office.com/webhookb2/", teams),
        ("notion-api-token", "nt" + "n_", t(11, "0123456789") + t(35)),
        ("openshift-user-token", "sha256" + "~", t(43, WORD)),
        ("perplexity-api-key", "pp" + "lx-", t(48)),
        ("planetscale-api-token", "pscale" + "_tkn_", t(40, WORD)),
        ("postman-api-token", "PM" + "AK-", t(24, HEX) + "-" + t(34, HEX)),
        ("prefect-api-token", "pn" + "u_", t(36)),
        ("pulumi-api-token", "pu" + "l-", t(40, HEX)),
        ("pypi-upload-token", "pypi-" + "AgEIcHlwaS5vcmc", t(60, WORD)),
        ("readme-api-token", "rd" + "me_", t(70, LOWER_ALNUM)),
        ("rubygems-api-token", "ruby" + "gems_", t(48, HEX)),
        ("scalingo-api-token", "tk" + "-us-", t(48, WORD)),
        ("sendgrid-api-token", "S" + "G.", t(22, WORD) + "." + t(43, WORD)),
        ("sendinblue-api-token", "xkey" + "sib-", t(64, HEX) + "-" + t(16)),
        ("sentry-org-token", "sntrys" + "_eyJpYXQiO", t(60, B64) + "_" + t(43, B64)),
        ("sentry-user-token", "sntr" + "yu_", t(64, HEX)),
        ("settlemint-personal-access-token", "sm" + "_pat_", t(16)),
        ("shippo-api-token", "shippo" + "_live_", t(40, HEX)),
        ("shopify-access-token", "shp" + "at_", t(32, HEX)),
        (
            "slack-app-token",
            "xa" + "pp-",
            "1-" + t(11, UPPER_ALNUM) + "-" + t(13, "0123456789") + "-" + t(64, LOWER_ALNUM),
        ),
        ("slack-config-refresh-token", "xo" + "xe-", "1-" + t(146, UPPER_ALNUM)),
        (
            "slack-webhook-url",
            "hooks.slack.com/" + "services/",
            t(9, UPPER_ALNUM) + "/" + t(11, UPPER_ALNUM) + "/" + t(24),
        ),
        ("sourcegraph-access-token", "sg" + "p_", t(16, HEX) + "_" + t(40, HEX)),
        ("square-access-token", "sq0" + "atp-", t(22, WORD)),
        ("stripe-access-token", "sk" + "_prod_", t(24)),
        ("twilio-api-key", "S" + "K", t(32, HEX)),
        ("vault-batch-token", "hv" + "b.", t(140, WORD)),
        ("vault-service-token", "hv" + "s.", t(95, WORD)),
        ("easypost-test-api-token", "EZ" + "TK", t(54)),
        ("flyio-access-token", "fm" + "2_", t(120, B64)),
        ("square-access-token", "EA" + "AA", t(30, WORD)),
        ("digitalocean-refresh-token", "dor" + "_v1_", t(64, HEX)),
        ("flyio-access-token", "fm" + "1a_", t(120, B64)),
        ("huggingface-organization-api-token", "api" + "_org_", t(34, ps.string.ascii_letters)),
        ("adobe-client-secret", "p8" + "e-", t(32)),
        ("airtable-personnal-access-token", "pa" + "t", t(14) + "." + t(64, HEX)),
        ("gitlab-session-cookie", "_gitlab_" + "session=", t(32, LOWER_ALNUM)),
    ]
    return [(rule, prefix, prefix + body) for rule, prefix, body in rows]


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

    def test_url_credentials_without_a_scheme_or_after_any_scheme(self):
        # matched on `//user:pass@` alone, so the scheme's length or characters no longer matter
        token, _ = seeded(19)
        secret = token(16)
        for before in ["", "git+ssh:", "a" * 40 + ":", "Clone from "]:
            text = before + "//deploy:" + secret + "@example.com/x"
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), before + "//" + scrub.REDACTED + "@example.com/x")

    def test_url_credentials_with_an_empty_user(self):
        # Redis's usual form: no user, only a password
        text = "REDIS_URL=redis://:" + "hunter2pass@localhost:6379/0"
        self.assertEqual(scrub.scrub(text), "REDIS_URL=redis://" + scrub.REDACTED + "@localhost:6379/0")

    def test_a_long_jwt_is_dropped_whole(self):
        token, _ = seeded(21)
        jwt = "ey" + "J" + token(36, ALNUM + "_-") + "." + "ey" + "J" + token(6000, WORD) + "." + token(342, WORD)
        for before in ["", "Use ", "auth=", "Use /"]:
            with self.subTest(before=before):
                self.assertEqual(scrub.scrub(before + jwt + " now"), before + scrub.REDACTED + " now")

    def test_a_jwt_glued_to_a_word_is_dropped_with_the_word(self):
        # the match starts where the run of JWT characters starts, so a word joined by `-` or `_` goes too (a
        # token dropped before must still be dropped; a few extra characters are fine)
        token, _ = seeded(27)
        jwt = "ey" + "J" + token(20) + "." + "ey" + "J" + token(30) + "." + token(30)
        for before, out in [
            ("x-", "Send " + scrub.REDACTED + " now."),
            ("x_", "Send " + scrub.REDACTED + " now."),
            ("auth-token_", "Send " + scrub.REDACTED + " now."),
            ("api.example.com/", "Send api.example.com/" + scrub.REDACTED + " now."),
            ("abcdefghijklmnop.", "Send abcdefghijklmnop." + scrub.REDACTED + " now."),  # a dotted word stays
        ]:
            with self.subTest(before=before):
                self.assertEqual(scrub.scrub("Send " + before + jwt + " now."), out)

    def test_every_gitleaks_shape_is_dropped_whole(self):
        for rule, prefix, value in gitleaks_samples():
            kept = prefix if rule == "gitlab-session-cookie" else ""  # a cookie keeps its name, as after `token=`
            with self.subTest(rule=rule):
                out = scrub.scrub("before " + value + " after")
                self.assertEqual(out, "before " + kept + scrub.REDACTED + " after")

    def test_every_gitleaks_pattern_matches_a_sample(self):
        # so a typo in a pattern without a sample of its own can't turn that shape off unseen
        values = [value for _, _, value in gitleaks_samples()]
        for rule, _, pattern in scrub._GITLEAKS_SHAPES:
            with self.subTest(rule=rule, pattern=pattern):
                self.assertTrue(any(re.search(pattern, value) for value in values))

    def test_a_gitleaks_value_longer_than_its_rule_is_dropped_whole(self):
        # gitleaks only needs a hit; a scrubber must take the whole value, so the counts are open-ended
        more = {"gitlab-pat": "x9-Q", "huggingface-access-token": "abcd", "shopify-access-token": "0f0f"}
        samples = {rule: value for rule, _, value in gitleaks_samples()}
        for rule, extra in more.items():
            with self.subTest(rule=rule):
                out = scrub.scrub("before " + samples[rule] + extra + " after")
                self.assertEqual(out, "before " + scrub.REDACTED + " after")

    def test_the_widened_built_in_shapes(self):
        token, _ = seeded(25)
        for value in [
            "AB" + "IA" + token(16, UPPER_ALNUM),  # AWS: ASIA, ABIA, ACCA and A3T join AKIA
            "AC" + "CA" + token(16, UPPER_ALNUM),
            "A3" + "TX" + token(16, UPPER_ALNUM),
            "rk" + "_prod_" + token(12),  # Stripe: `prod`, and 10+ characters
            "xo" + "xo-" + token(20, ALNUM + "-"),  # Slack: `xoxo-` and `xoxe-`
        ]:
            with self.subTest(value=value):
                self.assertEqual(scrub.scrub("x " + value + " y"), "x " + scrub.REDACTED + " y")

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

    def test_a_quoted_secret_key_drops_its_value(self):
        # JSON and YAML quote the key, so its closing quote sits between the name and the `:`. A quoted value goes
        # whole, whatever its length or spaces, up to its closing quote.
        value = "Xk9QmLp" + "WzRtBnC"
        r = scrub.REDACTED
        for text, out in [
            ('{"password": "' + value + '"}', '{"password": "' + r + '"}'),
            ('{"api_key":"' + value + '"}', '{"api_key":"' + r + '"}'),
            ("'secret' : 'hunter2'", "'secret' : '" + r + "'"),
            ('"password": "correct horse battery staple",', '"password": "' + r + '",'),
            ('{"token": "' + value + '", "user": "ada"}', '{"token": "' + r + '", "user": "ada"}'),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_names_outside_the_known_list_drop_their_value(self):
        # a key's name is split on `_`, `-` and case changes, and a part that says secret on its own counts: the names
        # are not a closed list
        value = "Xk9QmLp" + "WzRtBnC"
        for key in ["DB_PASS", "SMTP_PASS", "MYSQL_PWD", "dbPass", "REDIS_AUTH", "X-Api-Key", "session_cookie", "JWT"]:
            with self.subTest(key=key):
                self.assertEqual(scrub.scrub(key + "=" + value), key + "=" + scrub.REDACTED)
                self.assertEqual(
                    scrub.scrub('"' + key + '": "' + value + '"'), '"' + key + '": "' + scrub.REDACTED + '"'
                )
        self.assertEqual(
            scrub.scrub_anchor("config/db_pass::" + value + " x"), "config/db_pass::" + scrub.REDACTED + " x"
        )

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
        # a token pasted in a sentence, with no `Bearer `, `=` or `:`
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

    def test_a_name_that_only_holds_a_secret_word_inside_a_part_keeps_its_value(self):
        # name parts count whole: `author` isn't `auth`, `bypass` isn't `pass`
        for text in [
            "author: JaneSmithson",
            "bypass_cache=disabledNow",
            "compass=northwest",
            '"passenger": "Ada Love"',
            "sort_key: created_at",  # a bare `key` isn't a secret name; `api_key` and `X-Api-Key` are
        ]:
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


class CommandLinesAndHeaders(unittest.TestCase):
    """Secrets on a command line, in an `Authorization` header and short ones after a secret name (DECISIONS.md,
    Secrets). Each row: the text, then what is left of it."""

    def assert_rows(self, rows):
        for text, out in rows:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_a_secret_flag_drops_its_value_whatever_its_length(self):
        r = scrub.REDACTED
        self.assert_rows(
            [
                ("gh auth login --token Zq8vLm" + "3TxQ", "gh auth login --token " + r),
                ("db_tool --password hunter2 --host db", "db_tool --password " + r + " --host db"),
                ("db_tool --password  hunter2", "db_tool --password  " + r),
                ("deploy --api-key ab1 now", "deploy --api-key " + r + " now"),
                ("deploy --client-secret x9", "deploy --client-secret " + r),
                ("wget --http-password p@ss https://example.com", "wget --http-password " + r + " https://example.com"),
                ('login --password "correct horse 9"', "login --password " + r),
                ("login --password correcthorse", "login --password " + r),  # 8+ letters, as after `password:`
                ("login --token=x9", "login --token=" + r),
                ("login --password=hunter", "login --password=" + r),
                ("`db_tool --password hunter2`", "`db_tool --password " + r + "`"),
            ]
        )

    def test_a_flag_that_only_names_a_secret_keeps_what_follows(self):
        for text in [
            "Never pass --token on the command line.",
            "Use --password to be prompted instead.",
            "Run `gh auth login --token` once.",
            "db_tool --password --host db",
            "docker login --password-stdin registry.example.com",
            "gh auth login --with-token < token.txt",
            "tool --token-file secrets/token.txt",
            "tool --token $GH_TOKEN",
            "tool --token ${GH_TOKEN}",
            "tool --password <your-password>",
            "Bash(gh auth login --token*)",
            "Bash(curl -u*)",
            "Run it with --max-budget-usd-per-turn-and-session set.",
            "claude --session-id 3f2a9c41 resumes it",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_curl_user_drops_the_whole_user_and_password(self):
        # the key can sit in the user slot (`-u <key>:`), so the whole argument goes
        r = scrub.REDACTED
        self.assert_rows(
            [
                ("curl -u admin:hunter22 https://api.example.com", "curl -u " + r + " https://api.example.com"),
                ("curl -u admin:pw https://api.example.com", "curl -u " + r + " https://api.example.com"),
                ("curl --user admin:pw https://x.example", "curl --user " + r + " https://x.example"),
                ("curl --user=admin:pw https://x.example", "curl --user=" + r + " https://x.example"),
                ("curl -uadmin:pw https://x.example", "curl -u" + r + " https://x.example"),
                ("curl -sSu admin:pw https://x.example", "curl -sSu " + r + " https://x.example"),
                ("curl -u 'admin:p w' https://x.example", "curl -u " + r + " https://x.example"),
                ('curl -u "admin:pw" https://x.example', "curl -u " + r + " https://x.example"),
                ("curl -u keyabc: https://x.example", "curl -u " + r + " https://x.example"),
                ("curl -x proxy:3128 -U bob:pw https://x.example", "curl -x proxy:3128 -U " + r + " https://x.example"),
                ("curl --proxy-user bob:pw https://x.example", "curl --proxy-user " + r + " https://x.example"),
                ("CURL -u admin:pw https://x.example", "CURL -u " + r + " https://x.example"),
            ]
        )

    def test_dash_u_outside_curl_and_curl_without_a_password_are_kept(self):
        for text in [
            "git push -u origin main",
            "docker run -u 1000:1000 app",
            "rsync -u host:/srv/data backup/",
            "sort -u names.txt",
            "curl -u admin https://api.example.com",
            "curl --user-agent 'Mozilla/5.0 (X11; Linux)' https://x.example",
            "curl https://x.example | sort -u",
            "Run curl with -u when the API asks for a login.",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_an_authorization_header_drops_its_credential_and_keeps_the_scheme(self):
        r = scrub.REDACTED
        self.assert_rows(
            [
                ("Authorization: Token abc123", "Authorization: Token " + r),
                ("Authorization: token ab", "Authorization: token " + r),
                ("authorization:Token abc", "authorization:Token " + r),
                (
                    'curl -H "Authorization: Token 9f8e7d6c5b4a" https://x.example',
                    'curl -H "Authorization: Token ' + r + '" https://x.example',
                ),
                ("-H 'Authorization: Basic YTpi'", "-H 'Authorization: Basic " + r + "'"),
                ("Authorization: Basic dXNlcjpwYXNz", "Authorization: Basic " + r),
                ("Authorization: Bearer abc", "Authorization: Bearer " + r),
                ("Authorization: Bot xyz", "Authorization: Bot " + r),
                ("Authorization: ApiKey k1", "Authorization: ApiKey " + r),
                ("Authorization: SSWS 00ab", "Authorization: SSWS " + r),
                ("Proxy-Authorization: Basic YTpi", "Proxy-Authorization: Basic " + r),
                ('{"Authorization": "Token abc123"}', '{"Authorization": "Token ' + r + '"}'),
                ("Authorization: abc123", "Authorization: " + r),  # no scheme, a digit: a credential
            ]
        )

    def test_an_authorization_header_without_a_credential_is_kept(self):
        for text in [
            "Authorization: Bearer",
            "Authorization: required",
            "Send it in the Authorization header.",
            "Authorization: Token $API_TOKEN",
            "Authorization: Bearer ${TOKEN}",
            "Authorization: Token <your-token>",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_a_short_basic_value_that_decodes_to_a_login_is_dropped(self):
        # base64 of `user:password`, any length: the check is that it decodes to printable text holding `:`
        r = scrub.REDACTED
        self.assert_rows(
            [
                ("use basic dXNlcjpwYXNz for it", "use basic " + r + " for it"),
                ("Basic YTpi", "Basic " + r),
                ("basic YWRtaW46cHc=", "basic " + r),
            ]
        )
        for text in [
            "Use the basic configuration from the template.",
            "basic auth is enough here",
            "Basic Usage",
            "basic test coverage",
            "basic tests first",
            "a basic list of tools",
            "basic data only",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_a_short_value_after_a_name_that_ends_in_a_secret_word_is_dropped(self):
        r = scrub.REDACTED
        self.assert_rows(
            [
                ("DB_PASS=hunter2", "DB_PASS=" + r),
                ("DB_PASS=hunter", "DB_PASS=" + r),  # a tight `=`: any value but a literal
                ("password: abc123", "password: " + r),
                ("API_TOKEN=x9Kp2", "API_TOKEN=" + r),
                ("api_key = ab1", "api_key = " + r),
                ("secret: p@ss", "secret: " + r),
                ("REDIS_AUTH=a1", "REDIS_AUTH=" + r),
                ("password=ab1.", "password=" + r + "."),
                ("login(password=ab1)", "login(password=" + r + ")"),
            ]
        )

    def test_a_short_word_after_a_secret_name_or_a_name_that_only_starts_with_one_is_kept(self):
        for text in [
            "token: none",
            "token: see the auth docs",
            "The secret: keep the cache warm before deploys.",
            "TOKEN_TTL=86400",
            "TOKEN_TYPE=jwt",
            "token=None",
            "secret=True",
            "password=null",
            "def login(user: str, password: str):",
            "password: ...",
            "password: n/a",
            "password=$PW",
            "token: e.g. the CI one",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_a_short_value_after_a_secret_key_or_auth_key_is_dropped(self):
        # `secret` and `auth` before `key`, as `api` and the others: Django's and Flask's `SECRET_KEY`
        r = scrub.REDACTED
        self.assert_rows(
            [
                ("SECRET_KEY=hunter2", "SECRET_KEY=" + r),
                ("secret_key: abc123", "secret_key: " + r),
                ("JWT_SECRET_KEY=ab1", "JWT_SECRET_KEY=" + r),
                ("AUTH_KEY=ab1", "AUTH_KEY=" + r),
                ("tool --secret-key ab1", "tool --secret-key " + r),
            ]
        )

    def test_a_curl_login_on_a_continued_line_is_dropped(self):
        r = scrub.REDACTED
        self.assert_rows(
            [
                (
                    "curl \\\n  -u admin:hunter22 \\\n  https://x.example",
                    "curl \\\n  -u " + r + " \\\n  https://x.example",
                ),
                ("curl \\\n  -H 'X: y' \\\n  --user a:pw", "curl \\\n  -H 'X: y' \\\n  --user " + r),
            ]
        )
        # a line after a continued curl line ends the command when it doesn't end in `\` itself
        text = "curl \\\n  https://x.example\ndocker run -u 1000:1000 app"
        self.assertEqual(scrub.scrub(text), text)

    def test_a_login_or_flag_value_is_read_as_one_shell_word(self):
        # quoted and unquoted pieces joined, as the shell reads them: the whole word goes
        r = scrub.REDACTED
        self.assert_rows(
            [
                ('curl -u admin:"hunter2" https://x.example', "curl -u " + r + " https://x.example"),
                ("curl -u admin:'hunter2' https://x.example", "curl -u " + r + " https://x.example"),
                ('curl -u "$USER":hunter2 https://x.example', "curl -u " + r + " https://x.example"),
                ("curl -u 'admin':hunter2 https://x.example", "curl -u " + r + " https://x.example"),
                ('tool --token "$TOKEN"hunter2x9 now', "tool --token " + r + " now"),
                ("tool --token 'ab'1 now", "tool --token " + r + " now"),
            ]
        )

    def test_a_flag_right_after_a_secret_flag_still_drops_its_value(self):
        # a flag with no value (`--ask-pass`) must not hide the next flag's value
        r = scrub.REDACTED
        self.assert_rows(
            [
                (
                    "ansible-playbook site.yml --ask-pass --become-password hunter2x",
                    "ansible-playbook site.yml --ask-pass --become-password " + r,
                ),
                ("tool --no-token --api-key correcthorse", "tool --no-token --api-key " + r),
                ("tool --token --password hunter2x", "tool --token --password " + r),
                ("login --token \\\n  --password correcthorse", "login --token \\\n  --password " + r),
                ("curl -u --user admin:hunter2 https://x.example", "curl -u --user " + r + " https://x.example"),
                ("tool --verbose --password hunter2x", "tool --verbose --password " + r),
            ]
        )

    def test_a_following_login_flag_glued_to_a_continuation_still_drops_its_value(self):
        # reading `--user\` as the first flag's login would hide the real one
        r = scrub.REDACTED
        self.assert_rows(
            [
                ("curl -u --user\\\n a:hunter2 https://x.example", "curl -u --user\\\n " + r + " https://x.example"),
                ("curl -u -U\\\n a:hunter2", "curl -u -U\\\n " + r),
                ("curl -u -u^\n a:hunter2", "curl -u -u^\n " + r),
                ("curl -u --proxy-user\\\r\n a:hunter2", "curl -u --proxy-user\\\r\n " + r),
            ]
        )

    def test_a_command_continued_over_lines_is_read_as_one(self):
        r = scrub.REDACTED
        self.assert_rows(
            [
                ("curl https://x.example ^\n  -u admin:pw", "curl https://x.example ^\n  -u " + r),
                ("curl https://x.example `\n  -u admin:pw", "curl https://x.example `\n  -u " + r),
                ("curl --user \\\n  admin:pw https://x.example", "curl --user \\\n  " + r + " https://x.example"),
                ("curl -u \\\r\n  admin:pw", "curl -u \\\r\n  " + r),
                ("tool --password \\\n  hunter2", "tool --password \\\n  " + r),
            ]
        )

    def test_a_quoted_reference_stays(self):
        for text in [
            'gh auth login --token "$GH_TOKEN"',
            'curl -u "$USER:$PASS" https://x.example',
            'curl -u "$USER":"$PASS" https://x.example',
            "curl -u '<user>':'<pass>' https://x.example",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_non_ascii_text_after_basic_is_kept_and_never_raises(self):
        for text in ["Basic İstanbul", "Basic sınıfı", "Basic KKKK", "basic ſſſſ:"]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_a_short_value_right_after_a_secret_named_anchor_path(self):
        self.assertEqual(scrub.scrub_anchor("config/db_pass::ab1 x"), "config/db_pass::" + scrub.REDACTED + " x")
        self.assertEqual(scrub.scrub_anchor("config/db_pass::load"), "config/db_pass::load")


class TwoGapsClosed(unittest.TestCase):
    """Two scrubber gaps, closed: a secret after a two-character operator, and a name colon description rule."""

    def test_a_secret_after_a_two_character_operator_under_a_secret_name(self):
        r = scrub.REDACTED
        for text, out in [
            ('dbPassword := "hunter2hunter2"', 'dbPassword := "' + r + '"'),
            ("dbPassword := hunter2hunter2", "dbPassword := " + r),
            ('api_key == "hunter2hunter2"', 'api_key == "' + r + '"'),
            ("'password' => 'hunter2hunter2',", "'password' => '" + r + "',"),
            ('"token" => "abc12345xyz"', '"token" => "' + r + '"'),
            ("$password = 'Tr0ub4dor&3';", "$password = '" + r + "';"),
            ("password != 'hunter2hunter2'", "password != '" + r + "'"),
            ("DB_PASS ?= hunter2hunter2", "DB_PASS ?= " + r),
            ("TOKEN += abcdefgh12345", "TOKEN += " + r),
            ("password === 'hunter2hunter2'", "password === '" + r + "'"),
            ("dbPass := ab12", "dbPass := " + r),  # short, with a digit, as after `:`
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_an_arrow_or_comparison_drops_only_a_quoted_value(self):
        # code with a parameter named token keeps its text
        for text in [
            "tokens.map(token => token.trim())",
            "if (token === storedToken) return next()",
            "if password == expected_password_value:",
            "assert api_key != previous_api_key",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_a_tight_arrow_or_comparison_still_drops_an_unquoted_value(self):
        # with no space after the operator, the value is still dropped
        r = scrub.REDACTED
        for text, out in [
            ("http GET example.com/v1 api_key==Hq7xZp2Lm9Kv4", "http GET example.com/v1 api_key==" + r),
            ("http :8000/login password==Hunter2024!", "http :8000/login password==" + r),
            ("password==hunter2", "password==" + r),
            ("password=>Zq8xP4vLmN2rT", "password=>" + r),
            ("password =>Zq8xP4vLmN2rT", "password =>" + r),
            ("password ==Zq8xP4vLmN2rT", "password ==" + r),
            ("PASSWORD==Zq8xP4vLmN2rT", "PASSWORD==" + r),
            # short values: read with the operator's second character, they reach 8 characters, and they are still
            # dropped without it
            (
                "http POST :8000/login username==admin password==letmein",
                "http POST :8000/login username==admin password==" + r,
            ),
            ("password:=letmein", "password:=" + r),
            ("password=>letmein", "password=>" + r),
            ("password ==letmein", "password ==" + r),
            ("password===hunter", "password===" + r),
            ("token_value==abc1234", "token_value==" + r),
            ("api_key_prod=>Xy7#k9q", "api_key_prod=>" + r),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_a_tight_assignment_then_a_command_keeps_the_command(self):
        # a tight `=` on a command line is an environment value and then a command: only the value goes
        r = scrub.REDACTED
        for text, out in [
            ("PGPASSWORD=hunter2hunter2 psql shop", "PGPASSWORD=" + r + " psql shop"),
            ("mysql --password=Str0ngPass99 shop", "mysql --password=" + r + " shop"),
            ("DB_PASS=hunter psql shop", "DB_PASS=" + r + " psql shop"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_name_colon_description_rules_keep_their_text(self):
        # "Name: description" rules after a secret word keep their text
        for text in [
            "Password: minimum twelve characters",
            "token: expires hourly",
            "Session: cookies expire nightly",
            "API token: rotated monthly by platform team",
            "Auth: tokens expire after an hour",
            "OTP: six digits, valid thirty seconds",
            "Password: bcrypt hashed, salted, never plain",
            "why: password: leaked once",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_a_rule_that_only_mentions_the_word_password_keeps_its_text(self):
        for text in [
            "Never log the password.",
            "Never log the password, mask it with ***",
            "The password reset flow lives in auth/reset.py",
            "Don't hardcode the database password in settings.py; read DB_PASSWORD from the environment",
            "Rotate the admin password every quarter.",
            "Passwords go in the vault, never in the repo.",
            "Use the password manager for shared logins | why: a password leaked in a log last week",
            "password: never log it",
            "Password: never commit it, read it from the vault.",
            "Database password: read it from the vault at runtime",
            "API token: see the auth docs",
            "token: use the CI one",
            "password: must be at least 12 characters",
            "password: hunter",
            "token: none",
            "password: n/a",
            "The secret: keep the cache warm before deploys.",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_many_operators_are_fast(self):
        started = time.monotonic()
        for unit in ["x := ", "token => ", "password == ", "pass: pass: ", "token==", "a !== "]:
            scrub.scrub(unit * 50000)
        # about 7x its local time (0.7 s), as the other speed bounds: Python 3.8 on CI took 2.2 s
        self.assertLess(time.monotonic() - started, 5.0)


class KnownGaps(unittest.TestCase):
    """Values the bare pass never judges, because `/`, `.`, `-` or `_` sit inside them as in a path or a name
    (the scrubber is kept narrow). Their measured miss rates are BARE_MISSED_OF_500."""

    def test_a_passphrase_after_a_secret_name_is_kept_whole_or_in_part(self):
        # a passphrase is a known limit (DECISIONS §15)
        r = scrub.REDACTED
        for text, out in [
            ("password: correct horse battery staple", "password: correct horse battery staple"),
            ("password = purple monkey dishwasher", "password = purple monkey dishwasher"),
            ("password: correcthorse batterystaple", "password: " + r + " batterystaple"),
            ("DB_PASSWORD=correct horse battery staple", "DB_PASSWORD=" + r + " horse battery staple"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_a_short_plain_word_after_a_secret_name_or_flag_is_kept(self):
        # letters only, under 8, after `:`, a spaced `=` or a flag: read as prose, so `token: none` stays readable
        for text in ["password: hunter", "db_tool --password hunter", "password = hunter"]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_command_line_shapes_the_word_reading_misses_are_kept(self):
        # listed, not fixed
        for text, secret in [
            ("curl -X POST https://x.example -d '{\n  \"a\": 1\n}' -u admin:hunter2", "hunter2"),  # quoted body
            ("deploy --password '$ecureP4ss'", "$ecureP4ss"),  # single-quoted `$` read as a reference
            ("curl -u \\  \nadmin:hunter2 https://x.example", "hunter2"),  # spaces after the `\`
            ('run(["deploy", "--token", "abc123xyz9"])', "abc123xyz9"),  # an argv list
            ("curl -u admin:pa\\ ss1word https://x.example", "ss1word"),  # an escaped space
            ("deploy --password 'hunter2", "hunter2"),  # an unclosed quote
            ("curl -u -dev:hunter2 https://x.example", "hunter2"),  # a curl login starting with `-`
            ("curl -u-svc:Pa55word https://x.example", "Pa55word"),
            ("tool --password -Pa55word", "Pa55word"),  # a secret flag's value starting with `-`
        ]:
            with self.subTest(text=text):
                self.assertIn(secret, scrub.scrub(text))

    def test_a_short_flag_or_another_tool_login_is_kept(self):
        # `-p` is a port as often as a password, and only curl's `-u` is read
        for text in ["mysql -u root -phunter2 shop", "http -a admin:pw https://x.example"]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_base64_dotted_and_base64url_keys_alone_in_prose_are_kept(self):
        token, _ = seeded(11)
        for value in [
            token(20) + "/" + token(19),  # base64 with `/`, an AWS secret key's shape
            token(20) + "_" + token(22),  # base64url
            "AB." + token(22) + "." + token(43),  # a dotted key with no known prefix (SendGrid's `SG.` is a shape)
        ]:
            text = "The backend blocked our token " + value + " over it last week."
            with self.subTest(value=value):
                self.assertEqual(scrub.scrub(text), text)


class UrlUsersAndEnvStyleNames(unittest.TestCase):
    """Two secrets the person found kept: a token alone before a URL's `@`, and a short word after an
    env-style name and a spaced `=`. A database client's `-p`, asked for in the same unit, is parked (DECISIONS §15)."""

    def test_the_user_part_of_a_url_is_dropped_without_a_colon(self):
        r = scrub.REDACTED
        for text, out in [
            ("https://abc123456789xyz@github.com/org/repo.git", "https://" + r + "@github.com/org/repo.git"),
            ("git clone https://ghp_" + "x" * 8 + "@github.com/o/r", "git clone https://" + r + "@github.com/o/r"),
            ("ssh://git@github.com/org/repo.git", "ssh://" + r + "@github.com/org/repo.git"),
            ("//deploy@example.com/x", "//" + r + "@example.com/x"),
            # a key as the user with an empty password (basic auth's usual form for an API key; the review's bug)
            ("https://abc123456789xyz:@github.com/org/repo.git", "https://" + r + "@github.com/org/repo.git"),
            (
                "curl https://k7Hq2Zp9Xw4:@api.example.com/v1/charges",
                "curl https://" + r + "@api.example.com/v1/charges",
            ),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_the_parked_client_p_is_still_kept(self):
        # pinned known limits (DECISIONS §15): the parked `-p` pass would change these
        for text in [
            "mysql -u root -phunter2 shop",
            "sshpass -p hunter2 ssh deploy@host",
            "mysql --password letmein db",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_the_user_password_form_reads_as_before(self):
        # a password may hold `?`, `#` or `,`, which stop a user part with no `:`
        r = scrub.REDACTED
        for text, out in [
            ("redis://:pa,ss#1@localhost:6379/0", "redis://" + r + "@localhost:6379/0"),
            # built in two parts so the repo's own secret check (./check) doesn't read the test as a secret
            ("https://user:" + "pa?ss@host/x", "https://" + r + "@host/x"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_an_at_sign_after_the_host_is_not_a_user(self):
        for text in [
            "https://example.com/@user/post",
            "https://medium.com/@someone",
            "see deploy@host.example",
            "https://example.com?ref=ops@example.com",
            "https://example.com#ops@example.com",
            "https://a.example,ops@b.example",
            "https://cdn.jsdelivr.net/npm/react@18.3.1",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)

    def test_an_env_style_name_with_a_spaced_equals_drops_a_short_word(self):
        r = scrub.REDACTED
        for text, out in [
            ("DB_PASSWORD = letmein", "DB_PASSWORD = " + r),
            ("REDIS_PASS = hunter", "REDIS_PASS = " + r),
            ("export DB_PASSWORD = letmein", "export DB_PASSWORD = " + r),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_code_with_a_spaced_equals_after_a_lower_case_name_keeps_its_words(self):
        for text in [
            "const token = await getToken(user)",
            "password = None",
            "DB_PASSWORD = None",
            "DbPassword = letmein",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)


class KeytoolPasswords(unittest.TestCase):
    """keytool's password flags drop their values: keytool's own password flags only, in any case, as keytool reads
    them."""

    def test_keytool_s_password_flags_drop_their_values(self):
        r = scrub.REDACTED
        for text, out in [
            ("keytool -list -keystore k.jks -storepass Ch4ngeIt99", "keytool -list -keystore k.jks -storepass " + r),
            (
                "keytool -importkeystore -srcstorepass changeit -deststorepass hunter2x",
                "keytool -importkeystore -srcstorepass " + r + " -deststorepass " + r,
            ),
            (
                "keytool -importkeystore -srckeypass Secr3tPw -destkeypass Secr3tPw",
                "keytool -importkeystore -srckeypass " + r + " -destkeypass " + r,
            ),
            (
                "openssl pkcs12 -export -keypass Secr3tPw -out a.p12",
                "openssl pkcs12 -export -keypass " + r + " -out a.p12",
            ),
            ("keytool -list -StorePass Ch4ngeIt99", "keytool -list -StorePass " + r),
            ("keytool -list -STOREPASS Ch4ngeIt99", "keytool -list -STOREPASS " + r),
            ("keytool -list -storepass 'Ch4nge It'", "keytool -list -storepass " + r),
            ("keytool -keypasswd -alias a -keypass old12345 -new New12345", None),
            ("keytool -keypasswd -alias a -keypass old12345 -NEW New12345", None),
            ("KEYTOOL -storepasswd -keystore k.jks -New New12345", None),
        ]:
            with self.subTest(text=text):
                got = scrub.scrub(text)
                if out is None:
                    for secret in ("old12345", "New12345"):
                        self.assertNotIn(secret, got)
                else:
                    self.assertEqual(got, out)

    def test_other_single_dash_flags_and_references_stay(self):
        # a wider reading would cut these; they are flags of other tools, or not secrets
        for text in [
            "keytool -storepass:env KS_PASS",
            "keytool -storepass $KS_PASS",
            "keytool -storepass -v",
            "use -bypass whenever possible",
            "openssl pkcs12 -nopass something",
            "gcc -compass directory",
            "git log -new something",
            "Xvfb :99 -auth /tmp/xvfb.auth -screen 0 1024x768x24",
            "Xorg -auth /var/run/lightdm/root/:0",
            "Get-CimInstance Win32_OS -CimSession Server01",
            r"Invoke-Command -ComputerName s1 -Credential CONTOSO\admin",
            "tmux attach -session mywork12",
            "java -jar app.jar -session myproject",
            "isql -dsn production_db",
            "chromium -cookie session.txt",
            "openssl passwd -6 -salt saltsalt",
            "-session handling is in the middleware",
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), text)


class KnownOverRedaction(unittest.TestCase):
    """Accepted costs, pinned so a change shows (err on the safe side)."""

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

    def test_code_after_an_auth_or_session_named_key_is_redacted(self):
        # `auth` and `session` are secret name parts, so ordinary code after them goes
        for text, kept in [
            ("auth: middleware.require_login", "auth: "),
            ("session_store=RedisStore()", "session_store="),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), kept + scrub.REDACTED)

    def test_code_after_a_bare_auth_session_or_jwt_name_loses_text(self):
        # pinned (DECISIONS, Known limits): a `::` path, a type after `: ` and a command name after `:` read as the
        # name's value. Narrowing it kept secrets shaped like code in two review rounds, so it stays as it is
        r = scrub.REDACTED
        for text, out in [
            ("auth::verify_token(t) checks it", "auth:" + r + " checks it"),
            ("Auth::attempt($credentials) logs in", "Auth:" + r + " logs in"),
            (
                "async def list_users(session: AsyncSession, limit: int):",
                "async def list_users(session: " + r + " limit: int):",
            ),
            ("Bash(npm run auth:generate-keys*)", "Bash(npm run auth:" + r),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_a_command_guard_with_an_auth_command_name_is_refused(self):
        # pinned with the test above: the scrubber cuts its tail, so the guard can't be used
        self.assertIsNone(guards.clean("Bash(npm run auth:generate-keys*)"))

    def test_words_after_a_widened_slack_or_stripe_prefix_are_redacted(self):
        # gitleaks' `xoxo-` and `sk_test_` with 10+ characters (16+ before) make these read as keys
        for text in ["Sign off with xoxo-see-you-soon please.", "Rename sk_test_connection first."]:
            with self.subTest(text=text):
                self.assertIn(scrub.REDACTED, scrub.scrub(text))

    def test_two_slashes_then_a_colon_and_an_at_sign_read_as_url_credentials(self):
        # matched on `//user:pass@` with no scheme, so a comment shaped like it loses that part
        self.assertEqual(scrub.scrub("see //foo::bar@baz"), "see //" + scrub.REDACTED + "@baz")

    def test_a_short_number_or_the_word_after_a_scheme_is_redacted(self):
        # a digit makes a short value a secret, and any word after a scheme is its credential
        r = scrub.REDACTED
        for text, out in [
            ("password: 8 characters minimum", "password: " + r + " characters minimum"),
            ("token: 1h", "token: " + r),
            ("Authorization: Bearer token required", "Authorization: Bearer " + r + " required"),
        ]:
            with self.subTest(text=text):
                self.assertEqual(scrub.scrub(text), out)

    def test_code_after_a_secret_named_key_is_redacted(self):
        for text in ["token: process.env.GITHUB_TOKEN", "password=getpass.getpass()", "tokenizer=bert-base-uncased"]:
            with self.subTest(text=text):
                self.assertIn(scrub.REDACTED, scrub.scrub(text))


class Speed(unittest.TestCase):
    """Wall-clock bounds: each is about five times this machine's time or more, so a runner five times slower
    passes, and stays under the time its slow shape took, so that shape still fails."""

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
        self.assertLess(ps.time.monotonic() - start, 2.0)  # 0.28 s here

    def test_the_flag_curl_header_and_basic_passes_are_linear(self):
        start = ps.time.monotonic()
        scrub.scrub("--token " * 20000)
        scrub.scrub("--token-x-token " * 10000 + "ab1")
        scrub.scrub("--" + "a-" * 50000 + "token ab1")
        scrub.scrub("curl " + "-u " * 30000 + "a:b")
        scrub.scrub("curl " + "-u a:b " * 20000)
        scrub.scrub("curl -u " + "a:" * 50000)
        scrub.scrub("curl -" + "u" * 50000)
        scrub.scrub("curl -u '" + "a:" * 50000)
        scrub.scrub("curl -u " + "'a'" * 30000 + ":b")
        scrub.scrub("curl \\\n" * 20000 + "-u a:b")
        scrub.scrub("tool --token \\\n" * 20000 + "x")
        scrub.scrub("curl " + "-u'" * 20000)  # each glued `-u` read the same tail again: 31 s at 120 KB
        scrub.scrub("curl " + '-u"' * 20000)
        scrub.scrub("curl " + "-u'a " * 20000)
        scrub.scrub("--token " + "'--token " * 20000)
        scrub.scrub("curl -u" + "-a'b'-u" * 15000)  # words starting with `-`, each holding the next `-u`
        scrub.scrub("--token " + "--token " * 20000 + "x")
        scrub.scrub("curl " * 20000 + "\n" + "-u a:b " * 20000)
        self.assertLess(ps.time.monotonic() - start, 4.0)  # 0.6 s here; an unclosed quote after `-u` took 15 s

    def test_the_header_basic_and_short_value_passes_are_linear(self):
        start = ps.time.monotonic()
        scrub.scrub("Authorization: " * 20000)
        scrub.scrub("Authorization: Token " * 15000)
        scrub.scrub("basic " * 20000)
        scrub.scrub("basic YTpi " * 20000)
        scrub.scrub("basic " + "YTpi" * 25000)
        scrub.scrub("password: a1 " * 20000)
        self.assertLess(ps.time.monotonic() - start, 2.5)  # 0.35 s here

    def test_a_long_run_of_words_joined_by_dots_or_dashes_is_linear(self):
        # a credentials-in-a-URL pass that scanned from every word start to the end of the run took 2.9 s on CI
        start = ps.time.monotonic()
        scrub.scrub(("ab12" * 8 + "-") * 3000)
        scrub.scrub("aB3." * 25000)
        self.assertLess(ps.time.monotonic() - start, 0.5)

    def test_url_credentials_with_a_long_scheme(self):
        token, _ = seeded(15)  # its own seed: the shared one feeds the fake secrets
        secret = token(16)
        for scheme in ["postgresql+psycopg2", "oracle+cx_oracle", "redshift+redshift_connector", "a" * 32, "a" * 40]:
            with self.subTest(scheme=scheme):
                self.assertNotIn(secret, scrub.scrub(scheme + "://deploy:" + secret + "@example.com/x"))

    def test_url_credentials_and_jwt_passes_are_linear(self):
        start = ps.time.monotonic()
        scrub.scrub("eyJ-" * 25000)
        scrub.scrub("eyJ_" * 25000)
        scrub.scrub("eyJ" + "a" * 20 + ".eyJ" + "-eyJ" * 25000)
        scrub.scrub("a-" * 50000 + "eyJ")
        scrub.scrub(("x" * 30 + ".eyJ" + "y" * 30 + ".") * 1500)
        scrub.scrub(("eyJ" + "a" * 12 + ".") * 6000)
        scrub.scrub("//a:b" * 25000)
        scrub.scrub("//" + "a:" * 50000)
        scrub.scrub("//a" * 33000 + ":b")
        self.assertLess(ps.time.monotonic() - start, 2.5)  # 0.2 s here; the JWT pass alone took 3.6 s before

    def test_the_gitleaks_shapes_are_linear(self):
        # each prefix repeated, and each value repeated without its last character: the inputs that make a pattern
        # with a fixed prefix rescan from every start. Timed one by one on the gitleaks pass alone, so one slow shape
        # can't hide in a total: the old JWT pattern took 0.43 s at this size.
        for rule, prefix, value in gitleaks_samples():
            for text in [prefix * (50000 // len(prefix)), value[:-1] * (50000 // len(value))]:
                with self.subTest(rule=rule, text=text[:40]):
                    start = ps.time.monotonic()
                    scrub._gitleaks(text)
                    self.assertLess(ps.time.monotonic() - start, 0.3)  # under the old JWT pattern's 0.43 s

    def test_every_gitleaks_literal_is_in_its_pattern(self):
        # a shape runs only when its literal is in the text, so a literal that its own match can't hold would turn
        # that shape off. The pattern is read as plain text: `[Xx]` becomes `x`, and escapes lose their backslash.
        either_case = re.compile(r"\[([A-Za-z])([A-Za-z])\]")
        for rule, literal, pattern in scrub._GITLEAKS_SHAPES:
            with self.subTest(rule=rule, literal=literal):
                plain = either_case.sub(
                    lambda m: m.group(1) if m.group(1).lower() == m.group(2).lower() else m.group(0), pattern
                )
                self.assertEqual(literal, literal.lower())
                self.assertIn(literal, plain.lower().replace("\\", ""))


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

    def test_secret_file_names_in_any_case(self):
        # a case-insensitive file system opens `.env` for `.ENV`, so the value there is the same secret
        for path in (".ENV", ".Env.Local", "certs/Server.PEM", "deploy/ID_RSA", "aws/Credentials", ".NETRC"):
            with self.subTest(path=path):
                self.assertTrue(scrub.is_secret_file(path))
                self.assertEqual(scrub.scrub_anchor(path + "::STRIPE_SECRET"), path)
        for path in (".ENV.EXAMPLE", ".Env.Sample", "src/Keys.py"):
            with self.subTest(path=path):
                self.assertFalse(scrub.is_secret_file(path))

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


_ENV_TOKEN, _ = seeded(29)
_RANDOM_16, _RANDOM_20, _TAIL = _ENV_TOKEN(16), _ENV_TOKEN(20), _ENV_TOKEN(16)
_PEM_BODY = "MIIEvQIBADANBgkqhkiG9w0BAQEFAASC/xyz+abc"
_SETTINGS = (
    "# DB_PASSWORD=" + "oldvalue1\n"
    "APP_ENV=production\nHOST=localhost\nPORT=3000\n"
    'API_URL="https://api.example.com"\n'
    "SESSION_DRIVER=database\nSESSION_COOKIE_AGE=1209600\nAUTH_TRUST_HOST=true\n"
    "AUTH_URL=http://localhost:3000\nJWT_ALGORITHM=HS256\nTOKEN_TTL=86400\nDB_PASSWORD=none\nDB_PASS=abc\n"
)

# One row per case: the project's `.env`, a text, what must be gone from it and what must stay. Every row holds in
# rule text (scrub), in a scope or a guard (scrub, bare=False) and in an anchor's literal (scrub_anchor).
ENV_TABLE = [
    # a value only the `.env` pass can catch
    ("SMTP_PASS=tangerine\n", "No, the mail password is tangerine in production.", ["tangerine"], ["in production."]),
    ("DB_PASSWORD=hunter\n", "password: hunter", ["hunter"], ["password:"]),
    ("BASIC_AUTH=admin:hunter22\n", "http -a admin:hunter22 GET example.com", ["hunter22"], ["GET example.com"]),
    ("REDIS_AUTH=myRedisPassw0rd\n", "redis-cli -a myRedisPassw0rd ping", ["myRedisPassw0rd"], ["redis-cli -a"]),
    ('SECURE_AUTH_KEY="gr8 !salt words"\n', "salt is gr8 !salt words here", ["gr8 !salt words"], ["salt is"]),
    ("SESSION_KEY=plainword\n", "the key plainword", ["plainword"], ["the key"]),
    ("MAIL_PW=" + _RANDOM_20 + "  # local only\n", "local " + _RANDOM_20 + ".", [_RANDOM_20], ["local"]),
    ("UPLOAD_ID=" + _RANDOM_16 + "\n", "upload " + _RANDOM_16 + " failed", [_RANDOM_16], ["upload", "failed"]),
    ("export SESSION_SECRET='" + _RANDOM_20 + "'\n", "session " + _RANDOM_20, [_RANDOM_20], ["session"]),
    # any name: a hand-in review kept both, under names with no key, pass, secret or password in them
    ("ADMIN_PIN=482193\n", "the admin pin is 482193, ask ops", ["482193"], ["the admin pin is", ", ask ops"]),
    ("WEBHOOK_SIGNING=walrus\n", "sign webhooks with walrus first", ["walrus"], ["sign webhooks with", "first"]),
    # a value another pass would cut short goes whole
    ('SMTP_PASSWORD="tangerines are orange"\n', "SMTP_PASSWORD=tangerines are orange", ["are orange"], ["SMTP"]),
    ("API_SECRET=Xk9QmLpWzRtBnCvD8fGh$Tail9876\n", "x: Xk9QmLpWzRtBnCvD8fGh$Tail9876", ["Tail9876"], ["x:"]),
    ("API_SECRET=secret_Xk9QmLpWzRtB$Tail9876\n", "use secret_Xk9QmLpWzRtB$Tail9876 now", ["Tail9876"], ["now"]),
    ('COOKIE_SECRET="Strawberry cookie jar"\n', "COOKIE_SECRET: Strawberry cookie jar", ["cookie jar"], ["COOKIE"]),
    # a value joined to a longer token: the passes judge the whole token first, as without a `.env`
    ("API_TOKEN=Qz7Wd2Lp\n", "x: Qz7Wd2Lp-" + _TAIL + " and y", ["Qz7Wd2Lp", _TAIL], ["x:", "and y"]),
    ("API_TOKEN=Qz7Wd2Lp\n", "the Qz7Wd2Lpx value", [], ["the Qz7Wd2Lpx value"]),  # inside a longer word: stays
    # a value that reads as a key name, a scheme or a marker must not hide it from the other passes
    ("DB_PASSWORD=password\n", "mysql --password=Str0ngPass99 shop", ["Str0ngPass99"], ["shop"]),
    ("DB_PASSWORD=password\n", '{"password": "Str0ngPass99"}', ["Str0ngPass99"], []),
    ("JWT_SECRET=secret\n", "client_secret=Xk9QmLpWzRtB", ["Xk9QmLpWzRtB"], []),
    # split strings below: this file is pushed, and the pre-hand-in check reads whole key shapes in it as secrets
    ("TOKEN_TYPE=Bearer\n", "Authorization: Bearer " + "abc_def-ghi_jkl-mno_pqr", ["abc_def-ghi_jkl-mno_pqr"], []),
    ("TOKEN_TYPE=OAuth\n", "Authorization: OAuth Xy7pq2Lm", ["Xy7pq2Lm"], []),
    ("API_KEY_HEADER=X-Api-Key\n", "X-Api-Key: abc123", ["abc123"], []),
    (
        'PRIVATE_KEY="-----BEGIN ' + "PRIVATE KEY-----\n",
        "-----BEGIN " + "PRIVATE KEY-----\n" + _PEM_BODY + "\n-----END PRIVATE KEY-----",
        [_PEM_BODY],
        [],
    ),
    # accepted cost, pinned: such a value goes from the rule's wording too
    ("DB_PASSWORD=password\n", "never log the password", ["password"], ["never log the"]),
    # too common to be a secret, under a name that doesn't look secret: a common setting word, a number of up to 5
    # digits, a yes/no word, a loopback URL, a commented-out line, a short value and a longer word stay
    (_SETTINGS, "never edit database/migrations by hand", [], ["database/migrations"]),
    (_SETTINGS, "sessions last 1209600 seconds, tokens 86400, trust host is true", ["1209600"], ["86400", "true"]),
    (_SETTINGS, "sign with HS256 at http://localhost:3000, keep none", [], ["HS256", "localhost:3000", "none"]),
    (_SETTINGS, "Deploy to production on localhost via https://api.example.com", ["api.example"], ["production"]),
    ("ADMIN_PIN=48219\n", "the pin is 48219", [], ["48219"]),  # known limit: a PIN of up to 5 digits stays
    # a common word still goes under a secret-looking name, and any URL but a loopback one goes
    ("DB_PASSWORD=mysql\nDB_CONNECTION=mysql\n", "use mysql here", ["mysql"], ["use", "here"]),
    ("SLACK_HOOK=https://hooks.example.com/T0/B1\n", "post to https://hooks.example.com/T0/B1", ["hooks.example"], []),
    ("DATABASE_URL=postgres://app:" + "482193@db/shop\n", "the db pin 482193", ["482193"], ["the db pin"]),
    (_SETTINGS, "Old one was oldvalue1, see the abc module", [], ["oldvalue1", "abc module"]),
    ("SMTP_PASS=tangerine\n", "Bring tangerines.", [], ["tangerines"]),
]


class ProjectEnvLeaks(unittest.TestCase):
    """Three `.env` leaks, reproduced: a kept `.env` value is a failure."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nsit-env-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.addCleanup(scrub.use_project, None)

    def write(self, name, text):
        path = os.path.join(self.tmp, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def check(self, text, gone, kept):
        for where, out in [
            ("rule text", scrub.scrub(text)),
            ("scope or guard", scrub.scrub(text, bare=False)),
            ("anchor", scrub.scrub_anchor("src/app.py::" + text)),
        ]:
            with self.subTest(text=text, where=where):
                self.assertNotIn(gone, out)
                for k in kept:
                    self.assertIn(k, out)

    def test_a_value_glued_to_a_short_flag_goes(self):
        for value in ["Hx4v" + "Tq9z", "ab" + "12", "letme" + "in"]:
            self.write(".env", "DB_PASSWORD=" + value + "\n")
            self.assertEqual(scrub.use_project(self.tmp), [])
            self.check("mysql -u root -p" + value + " shop", value, ["mysql -u root -p", " shop"])
            self.check("sshpass -p" + value + " ssh deploy@host", value, ["sshpass -p", "ssh deploy@host"])
            self.check('sshpass "-p' + value + '" ssh host', value, ["sshpass", "ssh host"])
            self.check("mysql -p " + value + " shop", value, ["mysql -p ", " shop"])  # as before

    def test_the_password_in_a_url_in_env_goes_when_used_alone(self):
        pw = "Wq8r" + "Nz3k"
        redis = "REDIS_URL=redis://:Zk2m" + "Qw9p@cache:6379\n"
        self.write(".env", "DATABASE_URL=postgres://app:" + pw + "@db.local:5432/shop\n" + redis)
        self.assertEqual(scrub.use_project(self.tmp), [])
        self.check("PGPASSWORD=" + pw + " psql -h db.local shop", pw, ["psql -h db.local shop"])
        self.check("the database password is " + pw + ", ask ops", pw, ["the database password is", ", ask ops"])
        self.check("mysql -p" + pw, pw, ["mysql -p"])
        self.check("redis-cli -a Zk2m" + "Qw9p ping", "Zk2m" + "Qw9p", ["redis-cli -a", "ping"])
        self.check("connect as app to db.local", "never-there", ["connect as app to db.local"])  # user and host stay

    def test_review_round_1_shapes(self):
        # a glued flag in backticks or brackets, a password in the query string, an unencoded `@`
        value = "Hx4v" + "Tq9z"
        self.write(".env", "DB_PASSWORD=" + value + "\n")
        self.assertEqual(scrub.use_project(self.tmp), [])
        for text in [
            "use `-p" + value + "` with mysql",
            "mysql [-p" + value + "]",
            "{-p" + value + "}",
            "x;-p" + value,
        ]:
            self.check(text, value, ["-p"])
        self.check("`-pab12`", "never-there", ["`-pab12`"])  # not in the .env
        query = "Kd8s" + "Lm2x"
        at = "Pq7@" + "zz9x"
        self.write(
            ".env",
            "DATABASE_URL=postgres://db.local/shop?user=app&password=" + query + "\n"
            "JDBC_URL=jdbc:mysql://db/shop?user=app&pwd=" + query + "x\n"
            "OTHER_URL=postgres://app:" + at + "@db.local:5432/shop\n",
        )
        self.assertEqual(scrub.use_project(self.tmp), [])
        self.check("the db password is " + query + " ok", query, ["the db password is", " ok"])
        self.check("jdbc pwd " + query + "x", query + "x", ["jdbc pwd"])
        self.check("the database password is " + at, at, ["the database password is"])

    def test_an_everyday_url_password_goes_from_rule_text_too(self):
        # accepted cost: URL passwords are dropped
        self.write(".env", "AMQP_URL=amqp://guest:" + "guest@localhost:5672\n")
        self.assertEqual(scrub.use_project(self.tmp), [])
        self.assertEqual(scrub.scrub("guest checkout must stay"), scrub.REDACTED + " checkout must stay")

    def test_a_long_value_with_no_url_is_read_fast(self):
        self.write(".env", "BLOB=" + "a1" * 400000 + "\n")
        started = time.monotonic()
        scrub.use_project(self.tmp)
        self.assertLess(time.monotonic() - started, 3.5)

    def test_a_shallow_env_is_read_before_the_folder_cap(self):
        for i in range(40):
            for j in range(80):
                os.makedirs(os.path.join(self.tmp, f"a{i:02d}", f"b{j:02d}"))
        self.write("zz/.env", "API_SECRET=Jt5w" + "Lp8q\n")
        problems = scrub.use_project(self.tmp)
        self.assertEqual(len(problems), 1, problems)  # the cap is still logged
        self.assertEqual(scrub.scrub("the key Jt5w" + "Lp8q"), "the key " + scrub.REDACTED)

    def test_a_percent_encoded_url_password_goes_in_both_forms(self):
        self.write(".env", "DATABASE_URL=postgres://app:" + "p%40ss%21Word9" + "@h/db\n")
        self.assertEqual(scrub.use_project(self.tmp), [])
        self.check("PGPASSWORD='p@ss!Word9' psql", "p@ss!Word9", ["psql"])
        self.check("the url holds p%40ss%21Word9 encoded", "p%40ss%21Word9", ["the url holds", "encoded"])

    def test_a_env_in_a_subfolder_is_read(self):
        for name in ["config/.env", "services/api/.env.local", "deploy/staging/app/.env"]:
            with self.subTest(name=name):
                value = "Jt5w" + "Lp8q"
                shutil.rmtree(self.tmp)
                self.write(name, "API_SECRET=" + value + "\n")
                self.assertEqual(scrub.use_project(self.tmp), [])
                self.check("export API_SECRET=" + value + " && run", value, ["export API_SECRET=", " && run"])
                self.check("the key " + value + " is old", value, ["the key", "is old"])

    def test_templates_and_dependency_folders_are_not_read(self):
        value = "Jt5w" + "Lp8q"
        for name in ["config/.env.example", "node_modules/pkg/.env", ".git/x/.env", "venv/lib/.env", ".venv/a/.env"]:
            with self.subTest(name=name):
                shutil.rmtree(self.tmp)
                self.write(name, "API_SECRET=" + value + "\n")
                self.assertEqual(scrub.use_project(self.tmp), [])
                self.assertEqual(scrub.scrub("the key " + value), "the key " + value)

    def test_a_big_tree_is_read_fast(self):
        for i in range(300):
            os.makedirs(os.path.join(self.tmp, f"pkg{i}", "sub", "deeper"))
        self.write("pkg299/sub/.env", "API_SECRET=Jt5w" + "Lp8q\n")
        started = time.monotonic()
        self.assertEqual(scrub.use_project(self.tmp), [])
        self.assertLess(time.monotonic() - started, 3.5)
        self.assertNotIn("Jt5w" + "Lp8q", scrub.scrub("the key Jt5w" + "Lp8q"))


class ProjectEnv(unittest.TestCase):
    """The project's own `.env` values (DECISIONS.md, Secrets): every value, whatever its name, goes wherever it shows
    up, as an exact, whole match, except one too short or common to be a secret."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="nsit-env-")
        self.addCleanup(shutil.rmtree, self.tmp)
        self.addCleanup(scrub.use_project, None)  # the other classes here run without a project

    def write(self, name, text):
        with open(os.path.join(self.tmp, name), "w", encoding="utf-8") as f:
            f.write(text)

    def test_the_table(self):
        for env, text, gone, kept in ENV_TABLE:
            self.write(".env", env)
            self.assertEqual(scrub.use_project(self.tmp), [])
            for where, out in [
                ("rule text", scrub.scrub(text)),
                ("scope or guard", scrub.scrub(text, bare=False)),
                ("anchor", scrub.scrub_anchor("src/app.py::" + text)),
            ]:
                with self.subTest(env=env, text=text, where=where):
                    for g in gone:
                        self.assertNotIn(g, out)
                    for k in kept:
                        self.assertIn(k, out)

    def test_a_guard_or_scope_holding_a_value_is_refused_never_kept_broken(self):
        # kept, `Edit(app/admin)` would become `app/[redacted]/**`, a guard that blocks nothing, and a scope
        # `db/postgres/**` one that loads nowhere, and neither would be reported
        from nsit import guards, store

        self.assertEqual(guards.clean("Edit(app/admin)"), "Edit(app/admin/**)")  # no `.env` yet
        self.write(".env", "DB_PASSWORD=admin\nPOSTGRES_PASSWORD=postgres\n")
        self.assertEqual(scrub.use_project(self.tmp), [])
        self.assertIsNone(guards.clean("Edit(app/admin)"))
        self.assertIsNone(guards.clean("Bash(psql -U postgres *)"))
        self.assertEqual(guards.clean("Edit(shop/platform)"), "Edit(shop/platform/**)")
        item = {
            "scope": ["db/postgres/**"],
            "text": "Run migrations with the migrate script",
            "why": "the raw SQL path skips the lock",
            "said": "use the migrate script",
            "until": None,
            "anchor": None,
            "guard": None,
        }
        [r] = store.add(self.tmp, [item], "2026-12-07")
        self.assertFalse(r["ok"])
        self.assertIn("scope", r["reason"])
        self.assertFalse(os.path.isdir(os.path.join(self.tmp, store.RULES_DIR)))

    def test_an_env_value_never_hides_what_the_other_passes_drop(self):
        # Every 4+ character word of the text, other than the secret, sits under a secret name in the `.env`. Dropping
        # any of them first hid a key name, a flag or a marker from the other passes, which then kept the secret.
        ssh_body = "b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQ"
        for text, secret in [
            ("admin_password: correcthorse99", "correcthorse99"),
            ("export admin_password=hunter2", "hunter2"),
            ("mytool --admin-password hunter22", "hunter22"),
            ("admin-token: Xk3abcde", "Xk3abcde"),
            ("postgres_password: letmein123", "letmein123"),
            ("mysql root-password=s3cr3tpw", "s3cr3tpw"),
            ("admin password: hunter22", "hunter22"),
            ("curl -u admin:hunter22 https://example.com", "hunter22"),
            ("Authorization: OAuth Xy7pq2Lm", "Xy7pq2Lm"),
            ("-----BEGIN " + "OPENSSH PRIVATE KEY-----\n" + ssh_body + "\n-----END OPENSSH PRIVATE KEY-----", ssh_body),
        ]:
            words = sorted({w for w in re.findall(r"[A-Za-z0-9]{4,}", text) if w not in secret})
            env = "".join(f"W{i}_PASSWORD={w}\n" for i, w in enumerate(words))
            self.write(".env", env + 'PHRASE_PASSWORD="admin password"\n')
            self.assertEqual(scrub.use_project(self.tmp), [])
            for where, out in [
                ("rule text", scrub.scrub(text)),
                ("scope or guard", scrub.scrub(text, bare=False)),
                ("anchor", scrub.scrub_anchor("src/app.py::" + text)),
            ]:
                with self.subTest(text=text, where=where):
                    self.assertNotIn(secret, out)

    def test_an_anchor_value_cut_short_goes_whole(self):
        self.write(".env", 'SMTP_PASSWORD="tangerines are orange"\n')
        scrub.use_project(self.tmp)
        out = scrub.scrub_anchor("config/smtp_password::tangerines are orange")
        self.assertNotIn("orange", out)
        self.assertTrue(out.startswith("config/smtp_password::"), out)

    def test_known_gap_an_escaped_quote_cuts_the_value_short(self):
        # read up to the first `"`, escaped or not, so the value as the program sees it isn't dropped
        self.write(".env", 'DB_PASSWORD="s3cr\\"et99"\n')
        scrub.use_project(self.tmp)
        self.assertIn('s3cr"et99', scrub.scrub('the password is s3cr"et99 there'))

    def test_known_costs_and_gap_of_what_is_left(self):
        # accepted cost: any `[redacted]` in a text that holds a value whole counts as a cut in it, so a part of the
        # value next to an unrelated one goes too; a value is matched with `_` as a break, so a key name is cut
        self.write(".env", 'SMTP_PASSWORD="correct horse battery"\nDB_PASSWORD=admin\n')
        scrub.use_project(self.tmp)
        out = scrub.scrub("pw correct horse battery. Also API_KEY=Xk9QmLpWzRtBnCvD8fGh battery is low")
        self.assertNotIn("battery is low", out)
        self.assertEqual(scrub.scrub("set admin_password in config"), "set " + scrub.REDACTED + "_password in config")
        # known gap: a value cut twice keeps its middle (no worse than with no `.env`)
        token, _ = seeded(37)
        a, b = "ghp_" + token(36), "ghp_" + token(36)
        self.write(".env", f'DB_PASSWORD="alpha {a} middleword {b} omega"\n')
        scrub.use_project(self.tmp)
        self.assertIn("middleword", scrub.scrub(f"x alpha {a} middleword {b} omega y"))

    def test_which_files_are_read(self):
        self.write(".env", "SMTP_PASS=tangerine\n")
        self.write(".env.local", "MAIL_PW=clementine\n")
        self.write(".envrc", "export DEPLOY_TOKEN=kumquat9\n")
        self.write(".Env.Prod", "PROD_TOKEN=yuzu4567\n")  # any case, as is_secret_file reads names
        self.write(".env.example", "EXAMPLE_TOKEN=satsuma1\n")  # placeholders, not the project's secrets
        self.write(".ENV.SAMPLE", "SAMPLE_TOKEN=mandarin\n")
        os.mkdir(os.path.join(self.tmp, "app"))
        self.write("app/.env", "NESTED_PASS=pomelo12\n")  # subfolders are read too
        self.assertEqual(scrub.use_project(self.tmp), [])
        out = scrub.scrub("tangerine clementine kumquat9 yuzu4567 satsuma1 mandarin pomelo12")
        self.assertEqual(out, " ".join([scrub.REDACTED] * 4) + " satsuma1 mandarin " + scrub.REDACTED)

    def test_no_project_or_no_env_file_drops_nothing_more(self):
        self.write(".env", "SMTP_PASS=tangerine\n")
        scrub.use_project(self.tmp)
        empty = tempfile.mkdtemp(prefix="nsit-env-empty-")
        self.addCleanup(shutil.rmtree, empty)
        for root in (None, empty):
            with self.subTest(root=root):
                self.assertEqual(scrub.use_project(root), [])
                self.assertEqual(scrub.scrub("mail tangerine"), "mail tangerine")

    def test_a_folder_or_named_pipe_named_like_an_env_file_is_reported_by_name_and_never_opened(self):
        self.write(".env", "SMTP_PASS=tangerine\n")
        os.mkdir(os.path.join(self.tmp, ".env.d"))
        os.mkfifo(os.path.join(self.tmp, ".env.pipe"))  # an open would block until something writes to it
        result = []
        reader = threading.Thread(target=lambda: result.append(scrub.use_project(self.tmp)), daemon=True)
        reader.start()
        reader.join(5)
        self.assertFalse(reader.is_alive(), "use_project blocked on a named pipe")
        problems = result[0]
        self.assertEqual(len(problems), 2, problems)
        self.assertIn(".env.d", problems[0])
        self.assertIn(".env.pipe", problems[1])
        self.assertNotIn("tangerine", " ".join(problems))
        self.assertEqual(scrub.scrub("tangerine"), scrub.REDACTED)  # the regular file still counts

    def test_a_file_over_1_mb_is_reported_and_not_read(self):
        self.write(".env", "SMTP_PASS=tangerine\n" + "#" * (1 << 20))
        problems = scrub.use_project(self.tmp)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn(".env", problems[0])
        self.assertEqual(scrub.scrub("tangerine"), "tangerine")

    def test_many_values_on_long_text_stay_fast(self):
        token, _ = seeded(31)
        self.write(".env", "".join(f"K{i}_TOKEN={token(20)}\n" for i in range(300)) + "SMTP_PASS=tangerine\n")
        scrub.use_project(self.tmp)
        for text in ["Xk9 " * 25000, "tangerine-" * 25000, "tangerine" + "-a" * 50000, "a-" * 50000 + "tangerine"]:
            with self.subTest(text=text[:20]):
                start = ps.time.monotonic()
                scrub.scrub(text)
                self.assertLess(ps.time.monotonic() - start, 1.0)

    def test_what_is_left_of_a_value_cut_short_is_found_fast(self):
        spaced = " ".join(["ab"] * 85)
        self.write(".env", f'P_PASSWORD="{spaced}"\n')
        scrub.use_project(self.tmp)
        start = ps.time.monotonic()
        scrub.scrub(spaced + " " + ("password: abcdefgh1 " + spaced[:200]) * 2000)
        self.assertLess(ps.time.monotonic() - start, 1.0)

    def test_a_run_of_spaces_in_a_value_reads_fast(self):
        self.write(".env", "A_TOKEN=a" + " " * 500000 + "b\n")
        start = ps.time.monotonic()
        self.assertEqual(scrub.use_project(self.tmp), [])
        self.assertLess(ps.time.monotonic() - start, 1.5)  # 0.2 s here


if __name__ == "__main__":
    unittest.main()
