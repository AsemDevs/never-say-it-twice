"""The one scrubber every kept value passes through (DECISIONS, Secrets).

Drops known key and token shapes, private-key blocks, credentials inside URLs, bearer and basic-auth tokens, the
credential in an `Authorization:` header, curl's `-u user:password`, the value after a secret flag (`--token …`) or
a secret name (short ones too), and long high-entropy values after `=` or `:` or standing alone in prose. It also
drops every value in the project's own `.env` files, whatever its name, wherever it shows up, except one too short
or common to be a secret (use_project). Names are kept, values never.
"""

import base64
import math
import os
import re
import stat
import urllib.parse

REDACTED = "[redacted]"

# Known key and token shapes. Written so that this file holds no key-shaped literal itself.
_SHAPES = re.compile(
    r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}"  # Anthropic, OpenAI
    r"|\b(?:ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{30,}"  # GitHub tokens
    r"|\bgithub_pat_[A-Za-z0-9_]{30,}"  # GitHub fine-grained tokens
    r"|\bnpm_[A-Za-z0-9]{30,}"  # npm
    r"|\b(?:A3T[A-Z0-9]|AKIA|ASIA|ABIA|ACCA)[0-9A-Z]{16}\b"  # AWS access key id (prefixes from gitleaks)
    r"|\bxox[abeoprs]-[A-Za-z0-9-]{10,}"  # Slack
    r"|\b(?:sk|rk)_(?:live|test|prod)_[A-Za-z0-9]{10,}"  # Stripe secret keys (`prod` and 10+ from gitleaks)
    r"|\bpk_(?:live|test)_[A-Za-z0-9]{16,}"  # Stripe publishable keys
    r"|\bAIza[0-9A-Za-z_-]{35}"  # Google API key
    # JWT. With `\b`, `"eyJ-" * 25000` started a scan at every `eyJ`, each to the end of the run: quadratic. So the
    # match starts only where a run of its characters starts, takes that whole run as the header (a word glued on by
    # `-` or `_`, `x-eyJ…`, goes with it), and a lookahead first checks that the run holds `eyJ` and 10 more. Each
    # run is scanned by at most three starts, so the pass is linear. No length cap: a payload can run to kilobytes.
    r"|(?<![A-Za-z0-9_-])(?=[A-Za-z0-9_-]*?eyJ[A-Za-z0-9_-]{10})"
    r"[A-Za-z0-9_-]{13,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"
)
# Key shapes adapted from gitleaks' default rules: https://github.com/gitleaks/gitleaks, config/gitleaks.toml at
# commit 09242ce9c8a60d9b051fc2d166f9e849b88c7ac0 (20 Nov 2025). MIT License, Copyright (c) 2019 Zachary Rice; the
# licence text is in solution/THIRD_PARTY_NOTICES. Only rules that start with a fixed vendor prefix are taken, each
# under its gitleaks id. They are rewritten for Python's `re` (the plugin's floor is 3.8, DECISIONS, Hook language):
# - a value is taken whole: a detector needs only a hit, but a scrubber that matched exactly 20 characters of a
#   longer token would keep its tail. So the last count is open-ended, as in _SHAPES;
# - the trailing boundary groups are dropped: after an open-ended count they would backtrack from every start;
# - a case-insensitive part is spelled out in its character class (3.8 has no `(?i)` mid-pattern);
# - rules already covered by _SHAPES (Anthropic, OpenAI, GitHub, npm, Google) are not repeated, and AWS, Slack and
#   Stripe there take gitleaks' extra prefixes;
# - a few long or slow shapes are simplified to their prefix plus the token's characters (sentry-org-token,
#   jwt-base64, bedrock short-lived); a bare 40-hex value (sourcegraph's third form, any git sha) is left out.
# Each row is (gitleaks id, a lower-case literal every match holds, pattern). A pattern runs only when its literal is
# in the lower-cased text: one alternation of them all, tried at every position, made the scrubber 5 times slower on
# long text, while `in` on a string costs next to nothing.
_GITLEAKS_SHAPES = (
    ("1password-secret-key", "a3-", r"\bA3-[A-Z0-9]{6}-(?:[A-Z0-9]{11}|[A-Z0-9]{6}-[A-Z0-9]{5})(?:-[A-Z0-9]{5}){3}\b"),
    ("1password-service-account-token", "ops_eyj", r"\bops_eyJ[A-Za-z0-9+/]{250,}={0,3}"),
    ("adobe-client-secret", "p8e-", r"\bp8e-[A-Za-z0-9]{32,}"),
    ("age-secret-key", "age-secret-key-1", r"\bAGE-SECRET-KEY-1[QPZRY9X8GF2TVDW0S3JN54KHCE6MUA7L]{58,}"),
    ("airtable-personnal-access-token", "pat", r"\bpat[A-Za-z0-9]{14}\.[a-f0-9]{64,}"),
    ("alibaba-access-key-id", "ltai", r"\bLTAI[A-Za-z0-9]{20,}"),
    ("artifactory-api-key", "akcp", r"\bAKCp[A-Za-z0-9]{69,}"),
    ("artifactory-reference-token", "cmvmd", r"\bcmVmd[A-Za-z0-9]{59,}"),
    ("atlassian-api-token", "atatt3", r"\bATATT3[A-Za-z0-9_=-]{186,}"),
    (
        "authress-service-client-access-key",
        ".acc",
        (
            r"\b(?:sc|ext|scauth|authress)_[A-Za-z0-9]{5,30}\.[A-Za-z0-9]{4,6}\.acc[_-][A-Za-z0-9-]{10,32}"
            r"\.[A-Za-z0-9+/_=-]{30,}"
        ),
    ),
    ("aws-amazon-bedrock-api-key-long-lived", "absk", r"\bABSK[A-Za-z0-9+/]{109,}={0,2}"),
    (
        "aws-amazon-bedrock-api-key-short-lived",
        "bedrock-api-key-",
        r"\bbedrock-api-key-YmVkcm9jay5hbWF6b25hd3MuY29t[A-Za-z0-9+/=]*",
    ),
    ("azure-ad-client-secret", "q~", r"(?<![A-Za-z0-9_~.-])[A-Za-z0-9_~.]{3}\dQ~[A-Za-z0-9_~.-]{31,}"),
    ("clickhouse-cloud-api-secret-key", "4b1d", r"\b4b1d[A-Za-z0-9]{38,}"),
    ("clojars-api-token", "clojars_", r"\b[Cc][Ll][Oo][Jj][Aa][Rr][Ss]_[A-Za-z0-9]{60,}"),
    ("cloudflare-origin-ca-key", "v1.0-", r"\bv1\.0-[a-f0-9]{24}-[a-f0-9]{146,}"),
    ("databricks-api-token", "dapi", r"\bdapi[a-f0-9]{32,}(?:-\d)?"),
    ("digitalocean-access-token, -pat, -refresh-token", "_v1_", r"\bdo[oprOPR]_v1_[a-f0-9]{64,}"),
    ("doppler-api-token", "dp.pt.", r"\bdp\.pt\.[A-Za-z0-9]{43,}"),
    ("duffel-api-token", "duffel_", r"\bduffel_(?:test|live)_[A-Za-z0-9_=-]{43,}"),
    ("dynatrace-api-token", "dt0c01.", r"\bdt0c01\.[A-Za-z0-9]{24}\.[A-Za-z0-9]{64,}"),
    ("easypost-api-token", "ezak", r"\bEZAK[A-Za-z0-9]{54,}"),
    ("easypost-test-api-token", "eztk", r"\bEZTK[A-Za-z0-9]{54,}"),
    ("facebook-page-access-token", "eaa", r"\bEAA[MC][A-Za-z0-9]{100,}"),
    (
        "flutterwave-encryption-key, -public-key, -secret-key",
        "_test-",
        r"\bFLW(?:SECK|PUBK)_TEST-[A-Ha-h0-9]{12,}(?:-X)?",
    ),
    ("flyio-access-token", "fo1_", r"\bfo1_[A-Za-z0-9_-]{43,}"),
    ("flyio-access-token", "fm1", r"\bfm1[ar]_[A-Za-z0-9+/]{100,}={0,3}"),
    ("flyio-access-token", "fm2_", r"\bfm2_[A-Za-z0-9+/]{100,}={0,3}"),
    ("frameio-api-token", "fio-u-", r"\bfio-u-[A-Za-z0-9_=-]{64,}"),
    # gitlab's pat, cicd job, deploy, feature flag, feed, mail, agent, oauth, ptt, runner and scim tokens, routable too
    (
        "gitlab-*-token",
        "gl",
        r"\bgl(?:pat|cbt|dt|ffct|ft|imt|agent|oas|ptt|rt|soat)-[A-Za-z0-9_-]{20,}(?:\.[0-9a-z]{9}\b)?",
    ),
    ("gitlab-rrt", "gr1348941", r"\bGR1348941[A-Za-z0-9_-]{20,}"),
    ("gitlab-session-cookie", "_gitlab_session=", r"(?<=_gitlab_session=)[0-9a-z]{32,}"),  # the name stays
    ("grafana-api-key", "eyjrijoi", r"\beyJrIjoi[A-Za-z0-9]{70,}={0,3}"),
    ("grafana-cloud-api-token", "glc_", r"\b[Gg][Ll][Cc]_[A-Za-z0-9+/]{32,}={0,3}"),
    ("grafana-service-account-token", "glsa_", r"\b[Gg][Ll][Ss][Aa]_[A-Za-z0-9]{32}_[A-Fa-f0-9]{8,}"),
    ("hashicorp-tf-api-token", ".atlasv1.", r"\b[A-Za-z0-9]{14}\.atlasv1\.[A-Za-z0-9_=-]{60,}"),
    ("heroku-api-key-v2", "hrku-aa", r"\bHRKU-AA[A-Za-z0-9_-]{58,}"),
    ("huggingface-access-token", "hf_", r"\bhf_[A-Za-z]{34,}"),
    ("huggingface-organization-api-token", "api_org_", r"\bapi_org_[A-Za-z]{34,}"),
    ("infracost-api-token", "ico-", r"\bico-[A-Za-z0-9]{32,}"),
    ("intra42-client-secret", "s-s4t2", r"\bs-s4t2(?:ud|af)-[A-Fa-f0-9]{64,}"),
    ("jwt-base64", "zxlk", r"\bZXlK[A-Za-z0-9/+_-]{40,}={0,2}"),
    ("linear-api-key", "lin_api_", r"\blin_api_[A-Za-z0-9]{40,}"),
    ("maxmind-license-key", "_mmk", r"\b[A-Za-z0-9]{6}_[A-Za-z0-9]{29}_mmk\b"),
    (
        "microsoft-teams-webhook",
        ".webhook.office.com/",
        (
            r"https://[a-z0-9]+\.webhook\.office\.com/webhookb2/[a-z0-9]{8}-(?:[a-z0-9]{4}-){3}[a-z0-9]{12}"
            r"@[a-z0-9]{8}-(?:[a-z0-9]{4}-){3}[a-z0-9]{12}/IncomingWebhook/[a-z0-9]{32}"
            r"/[a-z0-9]{8}-(?:[a-z0-9]{4}-){3}[a-z0-9]{12}"
        ),
    ),
    ("notion-api-token", "ntn_", r"\bntn_[0-9]{11}[A-Za-z0-9]{35,}"),
    ("openshift-user-token", "sha256~", r"\bsha256~[A-Za-z0-9_-]{43,}"),
    ("perplexity-api-key", "pplx-", r"\bpplx-[A-Za-z0-9]{48,}"),
    ("planetscale-api-token, -oauth-token, -password", "pscale_", r"\bpscale_(?:tkn|oauth|pw)_[A-Za-z0-9_=.-]{32,}"),
    ("postman-api-token", "pmak-", r"\bPMAK-[A-Fa-f0-9]{24}-[A-Fa-f0-9]{34,}"),
    ("prefect-api-token", "pnu_", r"\bpnu_[A-Za-z0-9]{36,}"),
    ("pulumi-api-token", "pul-", r"\bpul-[a-f0-9]{40,}"),
    ("pypi-upload-token", "pypi-ageichlwas5vcmc", r"\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{50,}"),
    ("readme-api-token", "rdme_", r"\brdme_[a-z0-9]{70,}"),
    ("rubygems-api-token", "rubygems_", r"\brubygems_[a-f0-9]{48,}"),
    ("scalingo-api-token", "tk-us-", r"\btk-us-[A-Za-z0-9_-]{48,}"),
    ("sendgrid-api-token", "sg.", r"\bSG\.[A-Za-z0-9=_.-]{66,}"),
    ("sendinblue-api-token", "xkeysib-", r"\bxkeysib-[a-f0-9]{64}-[A-Za-z0-9]{16,}"),
    ("sentry-org-token", "sntrys_", r"\bsntrys_eyJpYXQiO[A-Za-z0-9+/=_]{20,}"),
    ("sentry-user-token", "sntryu_", r"\bsntryu_[a-f0-9]{64,}"),
    ("settlemint-*-access-token", "sm_", r"\bsm_(?:aat|pat|sat)_[A-Za-z0-9]{16,}"),
    ("shippo-api-token", "shippo_", r"\bshippo_(?:live|test)_[a-fA-F0-9]{40,}"),
    ("shopify-access-token, -custom-, -private-app-, -shared-secret", "shp", r"\bshp(?:at|ca|pa|ss)_[a-fA-F0-9]{32,}"),
    ("slack-app-token", "xapp-", r"\b[Xx][Aa][Pp][Pp]-\d-[A-Za-z0-9]+-\d+-[A-Za-z0-9]+"),
    (
        "slack-webhook-url",
        "hooks.slack.com/",
        r"(?:https?://)?hooks\.slack\.com/(?:services|workflows|triggers)/[A-Za-z0-9+/]{43,}",
    ),
    ("sourcegraph-access-token", "sgp_", r"\bsgp_(?:[a-fA-F0-9]{16}_|local_)?[a-fA-F0-9]{40,}"),
    ("square-access-token", "eaaa", r"\bEAAA[A-Za-z0-9_-]{22,}"),
    ("square-access-token", "sq0atp-", r"\bsq0atp-[A-Za-z0-9_-]{22,}"),
    ("twilio-api-key", "sk", r"\bSK[0-9a-fA-F]{32}\b"),
    ("vault-batch-token", "hvb.", r"\bhvb\.[A-Za-z0-9_-]{138,}"),
    ("vault-service-token", "hvs.", r"\bhvs\.[A-Za-z0-9_-]{90,}"),
)
_GITLEAKS = tuple((literal, re.compile(pattern)) for _, literal, pattern in _GITLEAKS_SHAPES)


def _gitleaks(text):
    """`text` with every gitleaks shape replaced by REDACTED. A shape runs only when its literal is in the text."""
    lower = text.lower()
    for literal, pattern in _GITLEAKS:
        if literal in lower:
            text = pattern.sub(REDACTED, text)
    return text


_PRIVATE_KEY = re.compile(
    r"-{5}BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-{5}.*?(?:-{5}END [A-Z ]*PRIVATE KEY(?: BLOCK)?-{5}|\Z)", re.DOTALL
)
# Matched on `//user:pass@` alone, with no scheme part: any scheme keeps its password out (`oracle+cx_oracle://`, one
# of any length), so does a URL with none, and a scan starts only at `//`, which keeps it linear on a long word.
# The user may be empty (`redis://:password@host`), and the password may be missing: a token alone in the user part
# goes too (`https://<token>@github.com/…`), so every user part before an `@` does (`ssh://git@…` loses `git`). One
# with no `:` stops at `?`, `#` or `,`, which no user part holds (`https://example.com?ref=ops@example.com` stays); a
# password may hold them, so the `user:password` form reads as before, now with the password possibly empty (a key as
# the user, `https://<key>:@api…`, basic auth's usual form for one).
_URL_CREDENTIALS = re.compile(r"/{2}(?:[^/\s:@]*:[^/\s@]*|[^/\s:@?#,]+)@")
_BEARER = re.compile(r"\b(bearer\s+)[A-Za-z0-9._~+/-]{16,}=*", re.IGNORECASE)
# Basic auth: base64 that holds a digit, `+`, `/` or `=`, so "basic configuration" stays.
_BASIC = re.compile(r"\b(basic\s+)(?=[A-Za-z0-9+/]*[0-9+/=])[A-Za-z0-9+/]{12,}={0,2}", re.IGNORECASE)
# A value after a key whose name says secret: dropped whatever it looks like (8+ characters, no spaces). Only
# the key and its separator are matched, so the scan goes on to the next key (`https://…?token=…`,
# `db: password=…`). The key is matched once as a whole word and then searched, which keeps a long word full of
# keywords linear. The key may be quoted (`"password": …`, JSON and YAML), and a quoted value goes whole, spaces and
# all, up to its closing quote on the same line (at most 200 characters, which keeps the scan linear).
# The separator may be a two-character operator (`:=`, `==`, `=>`, `!=`, `+=`, `?=`) or `===`, so a secret after
# one is not kept.
_KEY = re.compile(r"\b([A-Za-z0-9_]+)([\"']?\s*(?:===|[:=!+?]=|=>|[=:])\s*[\"']?)")
# An arrow or a comparison spaced on both sides drops only a quoted value, so code such as `token => token.trim()`
# keeps its text. Written tight (`api_key==value`, HTTPie's query form) its value goes.
_QUOTED_ONLY = frozenset(["=>", "==", "===", "!="])


_NAMED_VALUE = re.compile(r"[^\s\"']{8,}")
_QUOTED_VALUE = {q: re.compile("[^" + q + r"\n]{1,200}(?=" + q + ")") for q in "\"'"}
_SECRET_NAME = re.compile(
    r"password|passwd|secret|token|credentials?"
    r"|(?:api|access|private|secret|auth|encryption|signing|master|license|client|app|deploy|service|ssh)[_-]?key",
    re.IGNORECASE,
)
# Name parts that say secret on their own, from gitleaks' generic-api-key keywords (`auth`, `creds`; see
# _GITLEAKS_SHAPES for the credit) plus common short forms. A name is split on `_`, `-` and case changes (`DB_PASS`,
# `dbPass`), and only whole parts count, so `author` and `bypass` don't. A bare `key` isn't one (`sort_key`,
# `key: OAuth2ClientCredentialsFlow`); `key` counts after a word that makes it a secret, in _SECRET_NAME.
_NAME_PART = re.compile(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|[0-9]+")
_SECRET_PARTS = frozenset(
    ["pass", "passwd", "pwd", "pw", "passphrase", "auth", "creds", "cred", "dsn", "salt"]
    + ["cookie", "session", "sid", "jwt", "bearer", "otp"]
)


def _secret_name(name):
    """True when a key's name says its value is a secret: a known name inside it, or a part that is one."""
    return bool(_SECRET_NAME.search(name)) or any(p.lower() in _SECRET_PARTS for p in _NAME_PART.findall(name))


_SECRET_NAME_END = re.compile("(?:" + _SECRET_NAME.pattern + ")$", re.IGNORECASE)


def _ends_secret(name):
    """True when a name ends in its secret word (`DB_PASS`, `api_key`, `--token`), so even a short value after it is
    one. `TOKEN_TTL`, `--token-file` and `--password-stdin` only start with one."""
    parts = _NAME_PART.findall(name)
    return bool(parts) and (parts[-1].lower() in _SECRET_PARTS or bool(_SECRET_NAME_END.search(name.rstrip("_-"))))


# A value under 8 characters after a name that ends in a secret word, a secret flag or an `Authorization:` with no
# scheme. It can't start like an operator (`:=`), a `$VAR` reference or a `<placeholder>`, and it ends where a word
# ends, so a longer one is left to the 8+ passes. A full stop or the like after it stays (_short_core).
_VALUE_CHARS = "[^\\s\"'`,;()\\[\\]{}<>]"
_SHORT_VALUE = re.compile("[^\\s\"'`,;()\\[\\]{}<>=:$]" + _VALUE_CHARS + "{0,6}(?!" + _VALUE_CHARS + ")")
_LITERALS = frozenset(["none", "null", "nil", "true", "false", "undefined", "yes", "no", "on", "off"])
_REFERENCE = re.compile(r"\$\{?[A-Za-z_][A-Za-z0-9_]*\}?|<[^<>\s]+>")


def _short_core(value):
    return value.rstrip(".!?:")


def _short_secret(value, tight):
    """Whether a short value is a secret rather than a word. After a tight `=` (`DB_PASS=hunter`, env and command
    line style) anything is, except a literal such as `None` or `true`. After `:`, a spaced `=` or a flag it must
    hold a digit or a symbol (`abc123`, `p@ss`): a plain word is read as prose (`token: none`, `--token on the…`)."""
    if not any(c.isalnum() for c in value):
        return False
    if tight:
        return value.lower() not in _LITERALS
    return any(not c.isalpha() and c not in "._-/'" for c in value)


def _dashed_name(text, start):
    """The key's name at `start` with the words joined to it by `-` before it (`X-Api-Key`), at most 64 characters
    back. The walk stops at the character before the name's run, so all the walks together read the text once."""
    i = start
    while i > 0 and start - i < 64 and (text[i - 1].isalnum() or text[i - 1] in "_-"):
        i -= 1
    return text[i:start]


# A long value after any `=` or `:`: dropped when it reads like a random token (_looks_random).
_AFTER_ASSIGN = re.compile(r"([=:]\s*[\"']?)([A-Za-z0-9+/_.~-]{20,}={0,2})")
_HEX = re.compile(r"[0-9a-f]+|[0-9A-F]+")
# The bare pass: values standing alone in prose ("our token 7Hq…Zp2 got blocked."). It never looks inside a
# path, URL or name: a value with `/`, `.`, `-` or `_` next to it is not judged, except a full stop that ends a
# sentence (`.` followed by a letter or digit is a dotted name).
_ALONE_BEFORE = r"(?<![A-Za-z0-9+/_.~-])"
_ALONE_AFTER = r"(?![A-Za-z0-9+/_~=-]|\.[A-Za-z0-9])"
# Two tight shapes, dropped whatever they look like: a UUID, and 24+ hex characters, with a short prefix or suffix
# joined by `-` or `_` (`key-<hex>`, `<hex>-us21`). The hex must hold a digit and a letter (_hex_key). Allowed
# right after `=` or `:`, where _AFTER_ASSIGN's vowel test misses about half of the joined ones.
_UUID = re.compile(_ALONE_BEFORE + r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}" + _ALONE_AFTER)
_HEX_KEY = re.compile(
    _ALONE_BEFORE
    + r"(?:[A-Za-z0-9]{1,8}[-_])?(?P<hex>[0-9a-f]{24,}|[0-9A-F]{24,})(?:[-_][A-Za-z0-9]{1,8})?"
    + _ALONE_AFTER
)
# Any other run of 24+ letters and digits standing alone (`+` and `=` padding included, so a base64 key without
# `/` goes whole): dropped when _looks_random says so, or when it holds digits in three or more separate runs (a
# random token holds about four; `InvoiceRenderer2024` holds one). A run right after `=` or `:` is _AFTER_ASSIGN's.
_BARE = re.compile(r"(?<![A-Za-z0-9+/_.~=:-])[A-Za-z0-9+]{24,}={0,2}" + _ALONE_AFTER)
_DIGIT_RUN = re.compile(r"[0-9]+")
# The word right before an anchor's `::`: when it names a secret (`config/api_key::…`), the literal is its value.
_LAST_WORD = re.compile(r"[A-Za-z0-9_]+$")
_LEADING_VALUE = re.compile(r"\s*[\"']?([^\s\"']{8,})")
_LEADING_SHORT = re.compile(r"\s*(" + _SHORT_VALUE.pattern + ")")

_SECRET_FILE = re.compile(
    r"^(?:\.env.*|.+\.(?:pem|key|p12|pfx)|id_(?:rsa|dsa|ecdsa|ed25519)(?:\..+)?|credentials(?:\..+)?"
    r"|\.netrc|\.pypirc)$"
)
_NOT_SECRET_FILE = re.compile(r"^\.env\.(?:example|sample|template)$")


def _entropy(s):
    counts = {}
    for c in s:
        counts[c] = counts.get(c, 0) + 1
    return -sum(n / len(s) * math.log2(n / len(s)) for n in counts.values())


def _looks_random(value):
    """A token rather than words, a path, a URL or an identifier. Long hex counts (git shas too). Otherwise it
    needs a digit (or 32+ characters) and must read as random: few vowels among its letters, or frequent case
    changes between neighbouring letters. Words and the names built from them have both plenty of vowels and few
    case changes (`OAuth2ClientCredentialsFlow`, `src/api/v2/UserClient.ts`, `iso8601_with_tz_offset`)."""
    core = value.rstrip("=")
    letters = [c for c in core if c.isalpha()]
    has_digit = any(c.isdigit() for c in core)
    if _HEX.fullmatch(core):
        return has_digit and bool(letters)
    if not letters or not (has_digit or len(core) >= 32) or _entropy(core) < 3.0:
        return False
    vowels = sum(c in "aeiouAEIOU" for c in letters) / len(letters)
    pairs = list(zip(letters, letters[1:]))
    case_changes = sum(a.isupper() != b.isupper() for a, b in pairs) / len(pairs) if pairs else 0.0
    return vowels < 0.3 or case_changes >= 0.4


def _drop_named_values(text):
    out, pos, scan = [], 0, 0
    while True:
        m = _KEY.search(text, scan)
        if not m:
            break
        scan = m.end()
        name = m.group(1)
        if m.start(1) and text[m.start(1) - 1] == "-":
            name = _dashed_name(text, m.start(1)) + name
        if not _secret_name(name):
            continue  # only a secret-named key looks at its value, which keeps many plain keys linear
        quote = m.group(2)[-1]
        sep = m.group(2).strip("\"'")
        spaced = sep[:1].isspace() and sep[-1:].isspace()
        if spaced and sep.strip() in _QUOTED_ONLY and quote not in _QUOTED_VALUE:
            continue
        value = (quote in _QUOTED_VALUE and _QUOTED_VALUE[quote].match(text, m.end())) or _NAMED_VALUE.match(
            text, m.end()
        )
        op = sep.strip()
        if not value and len(op) > 1 and sep.endswith(op):
            # a tight operator's rest may be read as part of the value (`password==letmein`: `=letmein`, 8
            # characters), so such a value is still dropped
            value = _NAMED_VALUE.match(text, m.end() - len(op) + 1)
            value = value if value and value.end() > m.end() else None
        if value:
            out.append(text[pos : m.end()] + REDACTED)
            pos = scan = value.end()
        elif _ends_secret(name):
            short = _SHORT_VALUE.match(text, m.end())
            core = short and _short_core(short.group(0))
            # a spaced `=` after an env-style name reads as tight (`DB_PASSWORD = letmein`): a lower-case name with
            # one is code (`const token = await …`)
            tight = m.group(2) == "=" or (m.group(2).strip(" \t") == "=" and name.isupper())
            if core and _short_secret(core, tight):
                out.append(text[pos : m.end()] + REDACTED)
                pos = scan = m.end() + len(core)
    out.append(text[pos:])
    return "".join(out)


# A command-line value is read as the shell reads one word: quoted and unquoted pieces joined (`admin:"pw"`,
# `"$USER":pw`), each quote closed on its line. Between a flag and its value, a space or a line continued with `\`
# (sh), `^` (cmd) or a backtick (PowerShell). Each piece's alternatives start with different characters, so a word
# is read once.
_SEP = "(?:[ \\t]|[\\\\^`]\\r?\\n)"
_WORD = re.compile("(?:\"[^\"\\n]*\"|'[^'\\n]*'|[^\\s\"'`])+")
_PIECE = re.compile("\"([^\"\\n]*)\"|'([^'\\n]*)'|([^\\s\"'`]+)")
_CONTINUED = ("\\", "^", "`")


def _only_references(word):
    """True when every piece of a word, split at `:`, is empty, a `$VAR` or a `<placeholder>`: names, no values."""
    for piece in _PIECE.finditer(word):
        text = next(g for g in piece.groups() if g is not None)
        if any(part and not _REFERENCE.fullmatch(part) for part in text.split(":")):
            return False
    return True


# A command-line flag whose name ends in a secret word (`--token`, `--api-key`, `--http-password`), then its value.
# `--token=…` is _drop_named_values'. A value with a quote in it goes whole, unless it is only references. An
# unquoted one goes when it is 8+ characters or _short_secret says so, unless it is another flag, a reference or a
# placeholder.
_FLAG = re.compile(r"(?<![\w-])(--?)([A-Za-z0-9][A-Za-z0-9_-]*)" + _SEP + "+")
# Single-dash flags are read only for keytool's own password flags (a wider reading cut `Xvfb -auth`, `tmux -session`
# and the like), in any case, as keytool reads them, and its `-new` in a command that runs keytool.
# `-storepass:env NAME` names a variable and isn't matched.
_KEYTOOL_PASS = frozenset(["storepass", "srcstorepass", "deststorepass", "keypass", "srckeypass", "destkeypass"])


def _secret_flag(m, keytool):
    name = m.group(2)
    if m.group(1) == "--":
        return _ends_secret(name)
    return name.lower() in _KEYTOOL_PASS or (keytool and name.lower() == "new")


def _drop_flag_values(text):
    out, pos, read = [], 0, 0
    keytool = "keytool" in text.lower()  # once per text: per match it would read the text again
    for m in _FLAG.finditer(text):
        if m.start() < read or not _secret_flag(m, keytool):
            continue  # inside a word already read: each word is read once
        if text.startswith("-", m.end()):
            continue  # another flag, not a value: never read, so its own match still runs (`--ask-pass --x-password …`)
        word = _WORD.match(text, m.end())
        if not word:
            continue
        read = word.end()
        if "'" in word.group(0) or '"' in word.group(0):
            if not _only_references(word.group(0)):
                out.append(text[pos : m.end()] + REDACTED)
                pos = word.end()
            continue
        core = _short_core(word.group(0))
        if not core or core.startswith("-") or _REFERENCE.fullmatch(core):
            continue
        if len(core) >= 8 or _short_secret(core, False):
            out.append(text[pos : m.end()] + REDACTED)
            pos = m.end() + len(core)
    out.append(text[pos:])
    return "".join(out)


# curl's login (`-u user:password`, `--user`, `--proxy-user`, `-U`, with short flags joined: `-sSu`), read only in a
# command that runs curl: elsewhere `-u` is a docker uid, a git upstream or rsync's update. A key can sit in the user
# slot (`-u <key>:`), so the whole word goes. A login with no `:` is a user alone (curl asks for the rest).
_CURL = re.compile(r"\bcurl\b", re.IGNORECASE)
_CURL_FLAG = re.compile(
    r"(?<![\w-])(?:--(?:proxy-)?user(?:=|" + _SEP + "+)|-[A-Za-z]{0,8}[uU]" + _SEP + "*)"  # {0,8}: `-uuuu…` linear
)


def _drop_logins(command):
    out, pos, read = [], 0, 0
    for m in _CURL_FLAG.finditer(command):
        if m.start() < read:
            continue  # inside a word already read: each word is read once (`-u'-u'-u'…` was quadratic)
        if command.startswith("-", m.end()):
            continue  # another flag, not a login: never read, so its own match still runs (`-u --user a:b`)
        word = _WORD.match(command, m.end())
        if not word:
            continue
        read = word.end()
        if ":" in word.group(0) and not _only_references(word.group(0)):
            out.append(command[pos : m.end()] + REDACTED)
            pos = word.end()
    out.append(command[pos:])
    return "".join(out)


def _drop_curl_logins(text):
    """Lines are read as commands: a line ending in `\\`, `^` or a backtick goes on to the next one (API docs show
    curl that way). A command is read when it holds `curl`."""
    if "curl" not in text.lower():
        return text
    out, command = [], []
    for line in text.split("\n"):
        command.append(line)
        if not line.rstrip().endswith(_CONTINUED):
            joined = "\n".join(command)
            out.append(_drop_logins(joined) if _CURL.search(joined) else joined)
            command = []
    if command:
        joined = "\n".join(command)
        out.append(_drop_logins(joined) if _CURL.search(joined) else joined)
    return "\n".join(out)


# An `Authorization:` (or `Proxy-Authorization:`) header: the credential after a known scheme goes whatever its
# length, and the scheme word stays. With no known scheme, a value goes when _short_secret says so (`abc123`, not
# `required`); a long random one is left to the `=`/`:` pass. A reference or placeholder stays.
_AUTH_HEADER = re.compile(r"\b(?:proxy-)?authorization[\"']?[ \t]*[:=][ \t]*[\"']?", re.IGNORECASE)
_AUTH_SCHEME = re.compile(
    r"(?:bearer|basic|token|api-?key|key|bot|oauth|jwt|ssws|negotiate|ntlm|dpop|splunk|sso-key)[ \t]+"
    "(?=[^\\s\"'`,;])",
    re.IGNORECASE,
)
_AUTH_VALUE = re.compile("[^\\s\"'`,;]+")


def _drop_authorization(text):
    out, pos = [], 0
    for m in _AUTH_HEADER.finditer(text):
        if m.start() < pos:
            continue
        scheme = _AUTH_SCHEME.match(text, m.end())
        start = scheme.end() if scheme else m.end()
        value = _AUTH_VALUE.match(text, start)
        if not value or _REFERENCE.fullmatch(value.group(0)):
            continue
        if scheme or _short_secret(_short_core(value.group(0)), False):
            out.append(text[pos:start] + REDACTED)
            pos = value.end()
    out.append(text[pos:])
    return "".join(out)


# Basic auth of any length when its value decodes to printable text holding `:` (`user:password`); _BASIC takes the
# 12+ ones holding a digit or a symbol whatever they decode to. "basic configuration" isn't valid base64 at all.
# re.ASCII: with IGNORECASE alone, `[A-Za-z]` also takes `ı`, `İ`, `ſ` and the Kelvin sign, which b64decode refuses.
_BASIC_LOGIN = re.compile(r"\b(basic[ \t]+)([A-Za-z0-9+/]{4,}={0,2})(?![A-Za-z0-9+/=])", re.IGNORECASE | re.ASCII)


def _basic_login(m):
    core = m.group(2).rstrip("=")
    if len(core) % 4 == 1:
        return m.group(0)  # no base64 string has this length
    raw = base64.b64decode(core + "=" * (-len(core) % 4), validate=True)
    is_login = b":" in raw and all(32 <= b < 127 for b in raw)
    return m.group(1) + REDACTED if is_login else m.group(0)


def _assign(m):
    return m.group(1) + REDACTED if _looks_random(m.group(2)) else m.group(0)


def _hex_key(m):
    hex_part = m.group("hex")
    has_letter = any(c.isalpha() for c in hex_part)
    return REDACTED if has_letter and any(c.isdigit() for c in hex_part) else m.group(0)


def _bare(m):
    value = m.group(0).rstrip("=")
    has_letter = any(c.isalpha() for c in value)
    return REDACTED if _looks_random(value) or (has_letter and len(_DIGIT_RUN.findall(value)) >= 3) else m.group(0)


# Words that mention a password, token, key or secret: the user's words are then not quoted in the rule file at all;
# the said line keeps only who and when. Hiding a quote costs little, so where a word can't be told it counts: password,
# passphrase, passwd, token, secret and key anywhere (`PGPASSWORD`, `privateKeyPem`; `tokenizer`, `monkey` and
# `keyboard` too), and pass, pw or pwd anywhere in a word (`--db-pass`, `smtp.pass`, `DBPASS`, `userPW`, `pw`; also
# `bypass`, `compass`, `upward`), except the plain English words "pass", "passes", "passed", "passing" and the command
# "pwd" when no `=` or `:` follows ("tests pass", "run pwd"; `PASS=…`, `pass: …` count). Listing name forms one by
# one kept missing some, so every form counts but those words. `credential` and `creds` count anywhere (`credsfile`),
# and `cred` where no lower-case letter follows (`dbCred`, `CredStore`; not `credit`, `incredible`). `auth` and
# `cookie` are common words in rules about code ("the auth middleware", "the cookie banner"), so they count only as a
# part of a name that a `=` or `:` follows (`auth: …`, `REDIS_AUTH=…`, `Set-Cookie: …`, `Cookies: …`,
# `Authorization: …`, `OAUTH=…`; not `author:`).
_MENTIONS_SECRET = re.compile(
    r"pass(?:word|phrase|wd)|token|secret|key|credential|creds|cred(?-i:(?![a-z]))", re.IGNORECASE
)
_NAME_RUN = re.compile(r"[A-Za-z0-9_.-]+")
_PLAIN_WORDS = frozenset(["pass", "passes", "passed", "passing", "pwd"])
_ASSIGNED = re.compile(r"[ \t]*[=:]")
_ASSIGNED_PARTS = frozenset(["auth", "oauth", "authorization", "cookie", "cookies"])


def mentions_secret(text):
    """True when `text` mentions a password, passphrase, token, key, secret or credentials (_MENTIONS_SECRET,
    _PLAIN_WORDS, _ASSIGNED_PARTS)."""
    if not text:
        return False
    if _MENTIONS_SECRET.search(text):
        return True
    for m in _NAME_RUN.finditer(text):
        word = m.group(0).lower()
        named = ("auth" in word or "cookie" in word) and _ASSIGNED.match(text, m.end())
        if named and any(p.lower() in _ASSIGNED_PARTS for p in _NAME_PART.findall(m.group(0))):
            return True
        if "pass" not in word and "pw" not in word:
            continue
        core = word.rstrip(".-")
        if core in _PLAIN_WORDS and not _ASSIGNED.match(text, m.start() + len(core)):
            continue  # "tests pass.", "run pwd"
        return True
    return False


def scrub(text, bare=True, source=None):
    """`text` with every secret replaced by REDACTED. None stays None. `bare=False` skips the bare pass, for a
    scope glob or an anchor's path, so a path is never redacted out of a scope. `source` is the text as it was
    before a caller cut it (scrub_anchor), for _drop_env_values."""
    if not text:
        return text
    original = text if source is None else source
    text = _PRIVATE_KEY.sub(REDACTED, text)
    text = _URL_CREDENTIALS.sub("//" + REDACTED + "@", text)
    text = _BEARER.sub(lambda m: m.group(1) + REDACTED, text)
    text = _BASIC.sub(lambda m: m.group(1) + REDACTED, text)
    text = _BASIC_LOGIN.sub(_basic_login, text)
    text = _drop_authorization(text)
    text = _drop_curl_logins(text)
    text = _SHAPES.sub(REDACTED, text)
    text = _gitleaks(text)
    text = _drop_flag_values(text)
    text = _drop_named_values(text)
    text = _AFTER_ASSIGN.sub(_assign, text)
    if bare:
        text = _bare_pass(text)
    # The project's `.env` values go last, so they can only take more: dropped first, a value that is part of a key
    # name, a flag or a marker (`admin` in `admin_password`) hid it from the passes above, which kept the secret.
    return _drop_env_values(text, original)


def _bare_pass(text):
    text = _UUID.sub(REDACTED, text)
    text = _HEX_KEY.sub(_hex_key, text)
    return _BARE.sub(_bare, text)


def is_secret_file(path):
    """True for files whose values are never kept: `.env*`, keys, credentials, in any case: on a
    case-insensitive file system `.ENV` is `.env`."""
    name = os.path.basename(path.replace("\\", "/")).lower()
    return bool(_SECRET_FILE.match(name)) and not _NOT_SECRET_FILE.match(name)


# The project's own `.env` values. Every value, whatever its name, goes wherever it shows up, as an exact match that
# isn't part of a longer word or number, except one too short or common to be a secret (_env_dropped). Set once per
# hook call by use_project; empty until then. The line pattern takes the name and `=` only, and the value is the
# rest, stripped: a pattern that also took the value was quadratic on a run of spaces in it.
_ENV_LINE = re.compile(r"[ \t]*(?:export[ \t]+)?([A-Za-z_][A-Za-z0-9_.-]*)[ \t]*=")
_ENV_MIN_VALUE = 4  # shorter values are too common to drop everywhere
_ENV_MAX_BYTES = 1 << 20
# In a `.env` these often open a group of settings (`SESSION_DRIVER`, `AUTH_URL`, `JWT_ALGORITHM`). So there they
# say secret only as the name's last part (`REDIS_AUTH`) or right before `key` (`SECURE_AUTH_KEY`, `SESSION_KEY`).
_ENV_GROUP_PARTS = frozenset(["auth", "session", "sid", "cookie", "jwt", "bearer", "otp"])
_ENV_SHORT_NUMBER = re.compile(r"[0-9]{1,5}")
# Setting words that common frameworks' `.env` files ship as plain defaults, kept under a name that doesn't look
# secret so a rule's wording isn't eaten. Never a default login (`admin`, `root`, `guest`, `postgres`, `test`,
# `user`): each kept word is a value someone could set as a secret, so the list stays short and literal.
_ENV_COMMON = frozenset(
    ["production", "prod", "development", "staging", "stage", "testing", "local", "localhost", "0.0.0.0", "127.0.0.1"]
    + ["debug", "info", "notice", "warn", "warning", "error", "trace", "fatal", "critical", "verbose", "silent"]
    + ["database", "file", "redis", "memcached", "cookie", "array", "sync", "cache", "smtp", "sendmail", "log"]
    + ["pgsql", "postgresql", "mysql", "mariadb", "sqlite", "mongodb", "single", "stack", "daily", "public"]
    + ["http", "https", "json", "text", "utf8", "utf-8", "lax", "strict", "enabled", "disabled", "auto"]
    + ["hs256", "rs256", "es256", "bcrypt", "argon2id"]
)
# a loopback URL with at most a port (`http://localhost:3000`); any other URL goes, as a webhook URL is a secret
_ENV_LOOPBACK_URL = re.compile(r"https?://(?:localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\])(?::[0-9]{1,5})?/?")
# Only a token-shaped value is judged random, as after `=` (_AFTER_ASSIGN): a URL with a port has few vowels too.
_ENV_TOKEN = re.compile(r"[A-Za-z0-9+/_.~-]+={0,2}")
# What a pass left of a value it cut short is looked for only in values up to this long, which keeps that look cheap.
_ENV_MAX_CUT = 256
_ALNUM = re.compile(r"[A-Za-z0-9]")
_env_values = ()  # (value, pattern), longest first


def _env_secret_name(name):
    """_secret_name for a `.env` name: a settings-group part counts only last, or right before `key`."""
    if _SECRET_NAME.search(name):
        return True
    parts = [p.lower() for p in _NAME_PART.findall(name)]
    return any(
        p in _SECRET_PARTS and (p not in _ENV_GROUP_PARTS or i == len(parts) - 1 or parts[i + 1] == "key")
        for i, p in enumerate(parts)
    )


def _env_dropped(name, value):
    """Every value goes, whatever its name (`ADMIN_PIN=482193`, `WEBHOOK_SIGNING=walrus`), except one too short or
    too common to be a secret (_env_too_common). A common setting word stays only under a name that doesn't look
    secret: `DB_PASSWORD=mysql` still goes."""
    if _env_too_common(value):
        return False
    if _ENV_TOKEN.fullmatch(value) and _looks_random(value):
        return True
    return _env_secret_name(name) or not (value.lower() in _ENV_COMMON or _ENV_LOOPBACK_URL.fullmatch(value))


def _env_too_common(value):
    """Under 4 characters, a yes/no word, or a number of up to 5 digits (a port, `TOKEN_TTL=86400`): kept under any
    name. A 6-digit number goes (a PIN)."""
    return len(value) < _ENV_MIN_VALUE or value.lower() in _LITERALS or bool(_ENV_SHORT_NUMBER.fullmatch(value))


# `.env` files are read in subfolders too (`config/.env`), down to this depth, skipping
# dependency and tool folders, and at most this many folders, so a big tree can't slow every hook call.
_ENV_DEPTH = 4
_ENV_MAX_DIRS = 3000
_ENV_SKIP_DIRS = frozenset(
    [".git", ".hg", ".svn", ".venv", "venv", "node_modules", "vendor", "bower_components", "site-packages"]
    + ["__pycache__", ".tox", ".nox", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".cache", ".next", ".nuxt"]
    + ["dist", "build", "target", ".terraform", ".gradle", ".idea"]
)
# the password inside a URL value (a DATABASE_URL with a user and password) is a value of its own: it is used alone
# (`PGPASSWORD=PASS`), as written and %-decoded
# The userinfo runs to the last `@` before the host (an unencoded `@` in a password, as urlsplit reads it), and a
# password may sit in the query string instead (`?user=app&password=…`, JDBC). Each starts at a fixed `://`, `?` or
# `&`, so the scan stays linear on a long value with none.
_ENV_URL_USERINFO = re.compile(r"://([^\s/?#]*)@")
_ENV_URL_QUERY = re.compile(r"[?&;](?:password|passwd|pass|pwd)=([^&;#\s]+)", re.IGNORECASE)


def _url_passwords(value):
    for m in _ENV_URL_USERINFO.finditer(value):
        if ":" in m.group(1):
            yield m.group(1).split(":", 1)[1]
    for m in _ENV_URL_QUERY.finditer(value):
        yield m.group(1)


def _env_files(root):
    """([relative path of each `.env*` file], [problems]). Level by level, so a shallow file is read before the folder
    cap; symlinked folders are never followed."""
    found, problems = [], []
    level, seen = [""], 0
    for depth in range(_ENV_DEPTH + 1):
        below = []
        for rel in level:
            seen += 1
            if seen > _ENV_MAX_DIRS:
                problems.append(f"over {_ENV_MAX_DIRS} folders: .env files past them weren't read or dropped")
                return found, problems
            try:
                with os.scandir(os.path.join(root, rel)) as it:
                    entries = sorted(it, key=lambda e: e.name)
            except OSError as e:
                problems.append(f"could not list {rel or 'the project folder'} for .env files ({type(e).__name__})")
                continue
            for e in entries:
                path = os.path.join(rel, e.name) if rel else e.name
                # a folder named like one (`.env.d`) is listed too, so _read_env reports it by name
                if e.name.lower().startswith(".env") and is_secret_file(e.name):
                    found.append(path)
                try:
                    folder = e.is_dir(follow_symlinks=False)
                except OSError:
                    folder = False
                if folder and e.name.lower() not in _ENV_SKIP_DIRS and depth < _ENV_DEPTH:
                    below.append(path)
        level = below
    return found, problems


def use_project(root):
    """Read the `.env*` files in the project's folder and its subfolders (never `.env.example`, `.sample` or
    `.template`), and drop their secret values from everything scrubbed after this. None clears them. Returns one line
    per problem, naming the file, never a value."""
    global _env_values
    _env_values = ()
    if root is None:
        return []
    try:
        os.listdir(root)
    except OSError as e:
        return [f"could not list the project folder for .env files ({type(e).__name__}); their values aren't dropped"]
    names, problems = _env_files(root)
    values = set()
    for name in names:
        text, problem = _read_env(os.path.join(root, name), name)
        if problem:
            problems.append(problem)
            continue
        for line in text.splitlines():
            m = _ENV_LINE.match(line)
            if m:
                value = _env_value(line[m.end() :].strip())
                if _env_dropped(m.group(1), value):
                    values.add(value)
                for raw in _url_passwords(value):
                    for pw in {raw, urllib.parse.unquote(raw)}:
                        if not _env_too_common(pw):
                            values.add(pw)
    _env_values = _env_patterns(values)
    return problems


def _read_env(path, name):
    """(text, None), or (None, a problem). Only a regular file under 1 MB is opened: a named pipe would block every
    hook call. The open doesn't wait either, and the type is checked again on what was opened."""
    skipped = "its values aren't dropped"
    try:
        if not stat.S_ISREG(os.stat(path).st_mode):
            return None, f"{name} isn't a regular file, so it wasn't read; {skipped}"
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
        with os.fdopen(fd, "rb") as f:
            info = os.fstat(f.fileno())
            if not stat.S_ISREG(info.st_mode):
                return None, f"{name} isn't a regular file, so it wasn't read; {skipped}"
            if info.st_size > _ENV_MAX_BYTES:
                return None, f"{name} is over 1 MB, so it wasn't read; {skipped}"
            data = f.read(_ENV_MAX_BYTES + 1)
    except OSError as e:
        return None, f"could not read {name} ({type(e).__name__}); {skipped}"
    if len(data) > _ENV_MAX_BYTES:
        return None, f"{name} is over 1 MB, so it wasn't read; {skipped}"
    return data.decode("utf-8", "replace"), None


def _env_value(raw):
    """A `.env` value as the program sees it: quotes taken off, or a trailing ` # comment` cut."""
    if raw[:1] in ("'", '"'):
        end = raw.find(raw[0], 1)
        return raw[1:end] if end > 0 else raw[1:]
    return raw.split(" #", 1)[0].split("\t#", 1)[0].rstrip()


# the flag starts a word: anything but a letter, digit or `-` before it (a space, a quote, a backtick, a bracket)
_ENV_BEFORE = r"(?:(?<![A-Za-z0-9])|(?<=[^A-Za-z0-9-]-[A-Za-z])|(?<=^-[A-Za-z]))"


def _env_patterns(values):
    # longest first, so a value that holds a shorter one goes whole. A value glued to a one-letter flag counts as
    # whole too (`mysql -pVALUE`, `sshpass -pVALUE`)
    return tuple(
        (v, re.compile(_ENV_BEFORE + re.escape(v) + r"(?![A-Za-z0-9])")) for v in sorted(values, key=len, reverse=True)
    )


def _drop_env_values(text, original):
    """Drop each `.env` value that was whole in `original` from `text`, the passes' output. A value a pass cut short
    (a passphrase after its name loses its first word; `…$Tail9876` its head) loses what is left of it too: a part
    of the value right before or right after a REDACTED."""
    for value, pattern in _env_values:
        if value not in original:  # a plain `in` first: most text holds none of them, and it costs next to nothing
            continue
        text = pattern.sub(REDACTED, text)
        if len(value) <= _ENV_MAX_CUT and REDACTED in text:
            text = _drop_what_is_left(text, value)
    return text


def _drop_what_is_left(text, value):
    out, pos = [], 0
    i = text.find(REDACTED)
    while i != -1:
        j = i + len(REDACTED)
        before, after = _left_before(text, pos, i, value), _left_after(text, j, value)
        if (before or after) and before + after < len(value):
            out.append(text[pos : i - before] + REDACTED)
            pos = j = j + after
        i = text.find(REDACTED, j)
    out.append(text[pos:])
    return "".join(out)


def _left_before(text, floor, end, value):
    """The length of the longest proper start of `value` that ends at `end` and starts a word, or 0."""
    for n in range(min(len(value) - 1, end - floor), 0, -1):
        start = end - n
        if (
            text[start] == value[0]
            and text.startswith(value[:n], start)
            and _ALNUM.search(value, 0, n)
            and not (start and text[start - 1].isalnum())
        ):
            return n
    return 0


def _left_after(text, start, value):
    """The length of the longest proper end of `value` that starts at `start` and ends a word, or 0."""
    if start >= len(text):
        return 0
    for k in range(1, len(value)):
        end = start + len(value) - k
        if (
            value[k] == text[start]
            and text.startswith(value[k:], start)
            and _ALNUM.search(value, k)
            and not (end < len(text) and text[end].isalnum())
        ):
            return len(value) - k
    return 0


def scrub_anchor(anchor):
    """An anchor `path::literal` (or a bare path), split once, before any scrubbing. The path skips the bare pass.
    When the word right before `::` names a secret (`config/api_key`), the literal's first 8+ characters are its
    value and go, as after `api_key:`. Then the literal is scrubbed behind a `:`, so the `:` passes judge it as they
    would after `::`, and it gets the bare pass on its own. In a secret file only the path is kept: names, never
    values."""
    if anchor is None:
        return None
    path, sep, literal = anchor.partition("::")
    if not sep or is_secret_file(path):
        return scrub(path, bare=False)
    last_word = _LAST_WORD.search(path)
    value = _LEADING_VALUE.match(literal)
    short = _LEADING_SHORT.match(literal)
    if last_word and _secret_name(last_word.group(0)) and value:
        literal = literal[: value.start(1)] + REDACTED + literal[value.end(1) :]
    elif last_word and _ends_secret(last_word.group(0)) and short:
        core = _short_core(short.group(1))
        if core and _short_secret(core, False):
            literal = literal[: short.start(1)] + REDACTED + literal[short.start(1) + len(core) :]
    # no pass consumes a leading `:` (each needs a word before it, or keeps the `:` it matched), so [1:] drops it
    # the `.env` values are looked for in the literal as written, before its first value was cut above
    literal = _bare_pass(scrub(":" + literal, bare=False, source=anchor)[1:])
    return scrub(path, bare=False) + sep + _drop_env_values(literal, anchor)
