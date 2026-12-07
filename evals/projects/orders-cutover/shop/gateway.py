"""Requests to the Shop API through the gateway."""
import json
import urllib.parse
import urllib.request

from . import config


def dispatch(method, path, params=None, body=None):
    """Send `method` to `path` and return the decoded JSON body, or None if it is empty."""
    url = config.GATEWAY_URL + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Token " + config.token())
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=config.TIMEOUT) as resp:
        raw = resp.read()
    return json.loads(raw) if raw else None
