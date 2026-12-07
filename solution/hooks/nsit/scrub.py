"""The one scrubber every kept value passes through (DECISIONS §15).

Drops known key and token shapes, private-key blocks, credentials inside URLs, bearer and basic-auth tokens, and
long high-entropy values after `=` or `:` or standing alone in prose. Names are kept, values never.
"""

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
    r"|\bAKIA[0-9A-Z]{16}\b"  # AWS access key id
    r"|\bxox[abprs]-[A-Za-z0-9-]{10,}"  # Slack
    r"|\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}"  # Stripe
    r"|\bAIza[0-9A-Za-z_-]{35}"  # Google API key
    r"|\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"  # JWT
)
_PRIVATE_KEY = re.compile(
    r"-{5}BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-{5}.*?(?:-{5}END [A-Z ]*PRIVATE KEY(?: BLOCK)?-{5}|\Z)", re.DOTALL
)
# The scheme is capped at 32 characters (`postgresql+psycopg2` is 19): uncapped, a scan from every word start over
# a long run of letters, digits, `.` and `-` was quadratic. It takes `_` for SQLAlchemy drivers (`oracle+cx_oracle`).
_URL_CREDENTIALS = re.compile(r"\b([a-z][a-z0-9+._-]{0,31}:/{2})[^/\s:@]+:[^/\s@]+@", re.IGNORECASE)
_BEARER = re.compile(r"\b(bearer\s+)[A-Za-z0-9._~+/-]{16,}=*", re.IGNORECASE)
# Basic auth: base64 that holds a digit, `+`, `/` or `=`, so "basic configuration" stays.
_BASIC = re.compile(r"\b(basic\s+)(?=[A-Za-z0-9+/]*[0-9+/=])[A-Za-z0-9+/]{12,}={0,2}", re.IGNORECASE)
# A value after a key whose name says secret: dropped whatever it looks like (8+ characters, no spaces). Only
# the key and its separator are matched, so the scan goes on to the next key (`https://…?token=…`,
# `db: password=…`). The key is matched once as a whole word and then searched, which keeps a long word full of
# keywords linear.
_KEY = re.compile(r"\b([A-Za-z0-9_]+)(\s*[=:]\s*[\"']?)")
_NAMED_VALUE = re.compile(r"[^\s\"']{8,}")
_SECRET_NAME = re.compile(r"password|passwd|secret|token|api_?key|access_?key|private_?key|credentials?", re.IGNORECASE)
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
        if not _SECRET_NAME.search(m.group(1)):
            continue  # only a secret-named key looks at its value, which keeps many plain keys linear
        value = _NAMED_VALUE.match(text, m.end())
        if value:
            out.append(text[pos : m.end()] + REDACTED)
            pos = scan = value.end()
    out.append(text[pos:])
    return "".join(out)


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
    text = _URL_CREDENTIALS.sub(lambda m: m.group(1) + REDACTED + "@", text)
    text = _BEARER.sub(lambda m: m.group(1) + REDACTED, text)
    text = _BASIC.sub(lambda m: m.group(1) + REDACTED, text)
    text = _SHAPES.sub(REDACTED, text)
    text = _drop_named_values(text)
    text = _AFTER_ASSIGN.sub(_assign, text)
    return _bare_pass(text) if bare else text


def _bare_pass(text):
    text = _UUID.sub(REDACTED, text)
    text = _HEX_KEY.sub(_hex_key, text)
    return _BARE.sub(_bare, text)


def is_secret_file(path):
    """True for files whose values are never kept: `.env*`, keys, credentials (§15)."""
    name = os.path.basename(path.replace("\\", "/"))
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
    if last_word and _SECRET_NAME.search(last_word.group(0)) and value:
        literal = literal[: value.start(1)] + REDACTED + literal[value.end(1) :]
    # no pass consumes a leading `:` (each needs a word before it, or keeps the `:` it matched), so [1:] drops it
    return scrub(path, bare=False) + sep + _bare_pass(scrub(":" + literal, bare=False)[1:])
