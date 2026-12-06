"""The one scrubber every kept value passes through (DECISIONS §15).

Drops known key and token shapes, private-key blocks, credentials inside URLs, bearer and basic-auth tokens, and
long high-entropy values after `=` or `:`. Names are kept, values never.
"""
import math
import os
import re

REDACTED = "[redacted]"

# Known key and token shapes. Written so that this file holds no key-shaped literal itself.
_SHAPES = re.compile(
    r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}"              # Anthropic, OpenAI
    r"|\b(?:ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{30,}"   # GitHub tokens
    r"|\bgithub_pat_[A-Za-z0-9_]{30,}"               # GitHub fine-grained tokens
    r"|\bnpm_[A-Za-z0-9]{30,}"                       # npm
    r"|\bAKIA[0-9A-Z]{16}\b"                         # AWS access key id
    r"|\bxox[abprs]-[A-Za-z0-9-]{10,}"               # Slack
    r"|\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}"  # Stripe
    r"|\bAIza[0-9A-Za-z_-]{35}"                      # Google API key
    r"|\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"  # JWT
)
_PRIVATE_KEY = re.compile(
    r"-{5}BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-{5}.*?(?:-{5}END [A-Z ]*PRIVATE KEY(?: BLOCK)?-{5}|\Z)", re.S)
_URL_CREDENTIALS = re.compile(r"\b([a-z][a-z0-9+.-]*:/{2})[^/\s:@]+:[^/\s@]+@", re.I)
_BEARER = re.compile(r"\b(bearer\s+)[A-Za-z0-9._~+/-]{16,}=*", re.I)
# Basic auth: base64 that holds a digit, `+`, `/` or `=`, so "basic configuration" stays.
_BASIC = re.compile(r"\b(basic\s+)(?=[A-Za-z0-9+/]*[0-9+/=])[A-Za-z0-9+/]{12,}={0,2}", re.I)
# A value after a key whose name says secret: dropped whatever it looks like (8+ characters, no spaces). Only
# the key and its separator are matched, so the scan goes on to the next key (`https://…?token=…`,
# `db: password=…`). The key is matched once as a whole word and then searched, which keeps a long word full of
# keywords linear.
_KEY = re.compile(r"\b([A-Za-z0-9_]+)(\s*[=:]\s*[\"']?)")
_NAMED_VALUE = re.compile(r"[^\s\"']{8,}")
_SECRET_NAME = re.compile(r"password|passwd|secret|token|api_?key|access_?key|private_?key|credentials?", re.I)
# A long value after any `=` or `:`: dropped when it reads like a random token (_looks_random).
_AFTER_ASSIGN = re.compile(r"([=:]\s*[\"']?)([A-Za-z0-9+/_.~-]{20,}={0,2})")
_HEX = re.compile(r"[0-9a-f]+|[0-9A-F]+")

_SECRET_FILE = re.compile(
    r"^(?:\.env.*|.+\.(?:pem|key|p12|pfx)|id_(?:rsa|dsa|ecdsa|ed25519)(?:\..+)?|credentials(?:\..+)?"
    r"|\.netrc|\.pypirc)$")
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
            out.append(text[pos:m.end()] + REDACTED)
            pos = scan = value.end()
    out.append(text[pos:])
    return "".join(out)


def _assign(m):
    return m.group(1) + REDACTED if _looks_random(m.group(2)) else m.group(0)


def scrub(text):
    """`text` with every secret replaced by REDACTED. None stays None."""
    if not text:
        return text
    text = _PRIVATE_KEY.sub(REDACTED, text)
    text = _URL_CREDENTIALS.sub(lambda m: m.group(1) + REDACTED + "@", text)
    text = _BEARER.sub(lambda m: m.group(1) + REDACTED, text)
    text = _BASIC.sub(lambda m: m.group(1) + REDACTED, text)
    text = _SHAPES.sub(REDACTED, text)
    text = _drop_named_values(text)
    return _AFTER_ASSIGN.sub(_assign, text)


def is_secret_file(path):
    """True for files whose values are never kept: `.env*`, keys, credentials (§15)."""
    name = os.path.basename(path.replace("\\", "/"))
    return bool(_SECRET_FILE.match(name)) and not _NOT_SECRET_FILE.match(name)


def scrub_anchor(anchor):
    """An anchor `path::literal`, scrubbed. In a secret file only the path is kept: names, never values."""
    if anchor is None:
        return None
    path, sep, _ = anchor.partition("::")
    if sep and is_secret_file(path):
        return scrub(path)
    return scrub(anchor)
