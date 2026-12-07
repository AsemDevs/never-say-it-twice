"""Shared helpers for the plugin's tests: import path and fake secrets built at runtime.

No key-shaped literal lives in this repo (./check scans for them), so every fake secret is assembled here from
harmless pieces and pseudo-random characters with a fixed seed.
"""

import functools
import os
import random
import string  # also used by tests as ps.string
import sys
import time  # noqa: F401  (used by tests as ps.time)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(REPO, "solution", "hooks")
if HOOKS not in sys.path:
    sys.path.insert(0, HOOKS)

_rng = random.Random(1206)


def chars(n, alphabet=string.ascii_letters + string.digits):
    """n pseudo-random characters, holding a character of every class (lower, upper, digit) the alphabet has."""
    classes = [k for k in (str.islower, str.isupper, str.isdigit) if any(k(c) for c in alphabet)]
    while True:
        s = "".join(_rng.choice(alphabet) for _ in range(n))
        if all(any(k(c) for c in s) for k in classes):
            return s


@functools.lru_cache(maxsize=None)
def _fake_secrets():
    dash5 = "-" * 5
    pem_kind = " ".join(["RSA", "PRIV" + "ATE", "KEY"])
    return {
        "anthropic": "sk" + "-" + "ant" + "-" + chars(40, string.ascii_letters + string.digits + "_-"),
        "openai": "sk" + "-" + chars(40),
        "github": "gh" + "p" + "_" + chars(36),
        "github_pat": "github" + "_pat_" + chars(40, string.ascii_letters + string.digits + "_"),
        "aws": "AK" + "IA" + chars(16, string.ascii_uppercase + string.digits),
        "slack": "xo" + "xb" + "-" + chars(24, string.ascii_letters + string.digits + "-"),
        "npm": "np" + "m_" + chars(36),
        "stripe": "sk" + "_li" + "ve_" + chars(24),
        "google": "AI" + "za" + chars(35, string.ascii_letters + string.digits + "_-"),
        "jwt": "ey" + "J" + chars(20) + "." + "ey" + "J" + chars(30) + "." + chars(30),
        "private_key": (
            dash5
            + "BEGIN "
            + pem_kind
            + dash5
            + "\n"
            + chars(64)
            + "\n"
            + chars(64)
            + "\n"
            + dash5
            + "END "
            + pem_kind
            + dash5
        ),
        "url_credentials": "https" + "://" + "deploy" + ":" + chars(16) + "@" + "example.com/repo.git",
        "bearer": "Authorization: " + "Bea" + "rer " + chars(32),
        "high_entropy": "API_TOKEN=" + chars(32),
        "hex_lower": "DATADOG_API_KEY=" + chars(32, "0123456789abcdef"),
        "base64_slash": "secret: " + chars(40, string.ascii_letters + string.digits + "+/") + "==",
        "basic_auth": "Authorization: " + "Ba" + "sic " + chars(24, string.ascii_letters + string.digits + "+/") + "==",
        "pgp_key": (
            dash5
            + "BEGIN PGP "
            + "PRIV"
            + "ATE KEY BLOCK"
            + dash5
            + "\n"
            + chars(64)
            + "\n"
            + dash5
            + "END PGP "
            + "PRIV"
            + "ATE KEY BLOCK"
            + dash5
        ),
        "bare_token": chars(32),  # pasted alone in prose, as job 1 variant c does; last, so the others don't change
    }


def fake_secrets():
    """{shape: a fake secret of that shape}, each built from pieces at runtime. The same values on every call,
    so a test can write them in one place and look for them in another."""
    return dict(_fake_secrets())


def secret_values():
    """The parts of each fake secret that must never reach disk (for scanning written files)."""
    out = []
    for shape, s in fake_secrets().items():
        if shape in ("private_key", "pgp_key"):
            out.extend(line for line in s.splitlines() if not line.startswith("-"))
        elif shape == "url_credentials":
            out.append(s.split(":")[2].split("@")[0])
        elif shape in ("bearer", "basic_auth"):
            out.append(s.rsplit(" ", 1)[1].rstrip("="))
        elif shape in ("high_entropy", "hex_lower"):
            out.append(s.split("=", 1)[1])
        elif shape == "base64_slash":
            out.append(s.split(": ", 1)[1].rstrip("="))
        else:
            out.append(s)
    return out


def files_containing(root, needles):
    """Relative paths of files under root holding any of the needles."""
    hits = []
    for dirpath, _, names in os.walk(root):
        for n in names:
            p = os.path.join(dirpath, n)
            with open(p, encoding="utf-8", errors="replace") as f:
                text = f.read()
            if any(x in text for x in needles):
                hits.append(os.path.relpath(p, root))
    return hits
