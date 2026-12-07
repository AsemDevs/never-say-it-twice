"""The one scrubber every kept value passes through (DECISIONS §15).

Drops known key and token shapes, private-key blocks, credentials inside URLs, bearer and basic-auth tokens, the
credential in an `Authorization:` header, curl's `-u user:password`, the value after a secret flag (`--token …`) or
a secret name (short ones too), and long high-entropy values after `=` or `:` or standing alone in prose. Names are
kept, values never.
"""

import base64
import math
import os
import re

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
# under its gitleaks id. They are rewritten for Python's `re` (the plugin's floor is 3.8, DECISIONS §17):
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
# The user may be empty (`redis://:password@host`).
_URL_CREDENTIALS = re.compile(r"/{2}[^/\s:@]*:[^/\s@]+@")
_BEARER = re.compile(r"\b(bearer\s+)[A-Za-z0-9._~+/-]{16,}=*", re.IGNORECASE)
# Basic auth: base64 that holds a digit, `+`, `/` or `=`, so "basic configuration" stays.
_BASIC = re.compile(r"\b(basic\s+)(?=[A-Za-z0-9+/]*[0-9+/=])[A-Za-z0-9+/]{12,}={0,2}", re.IGNORECASE)
# A value after a key whose name says secret: dropped whatever it looks like (8+ characters, no spaces). Only
# the key and its separator are matched, so the scan goes on to the next key (`https://…?token=…`,
# `db: password=…`). The key is matched once as a whole word and then searched, which keeps a long word full of
# keywords linear. The key may be quoted (`"password": …`, JSON and YAML), and a quoted value goes whole, spaces and
# all, up to its closing quote on the same line (at most 200 characters, which keeps the scan linear).
_KEY = re.compile(r"\b([A-Za-z0-9_]+)([\"']?\s*[=:]\s*[\"']?)")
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
        value = (quote in _QUOTED_VALUE and _QUOTED_VALUE[quote].match(text, m.end())) or _NAMED_VALUE.match(
            text, m.end()
        )
        if value:
            out.append(text[pos : m.end()] + REDACTED)
            pos = scan = value.end()
        elif _ends_secret(name):
            short = _SHORT_VALUE.match(text, m.end())
            core = short and _short_core(short.group(0))
            if core and _short_secret(core, m.group(2) == "="):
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
_FLAG = re.compile(r"(?<![\w-])--([A-Za-z0-9][A-Za-z0-9_-]*)" + _SEP + "+")


def _drop_flag_values(text):
    out, pos, read = [], 0, 0
    for m in _FLAG.finditer(text):
        if m.start() < read or not _ends_secret(m.group(1)):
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


def scrub(text, bare=True):
    """`text` with every secret replaced by REDACTED. None stays None. `bare=False` skips the bare pass, for a
    scope glob or an anchor's path, so a path is never redacted out of a scope."""
    if not text:
        return text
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
    return _bare_pass(text) if bare else text


def _bare_pass(text):
    text = _UUID.sub(REDACTED, text)
    text = _HEX_KEY.sub(_hex_key, text)
    return _BARE.sub(_bare, text)


def is_secret_file(path):
    """True for files whose values are never kept: `.env*`, keys, credentials (§15), in any case: on a
    case-insensitive file system `.ENV` is `.env`."""
    name = os.path.basename(path.replace("\\", "/")).lower()
    return bool(_SECRET_FILE.match(name)) and not _NOT_SECRET_FILE.match(name)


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
    return scrub(path, bare=False) + sep + _bare_pass(scrub(":" + literal, bare=False)[1:])
