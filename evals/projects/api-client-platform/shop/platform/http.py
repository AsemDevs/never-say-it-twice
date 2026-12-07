"""JSON requests to the Shop API."""
import json
import urllib.parse
import urllib.request

from .. import config


def _send(method, path, params=None, body=None):
    url = config.API_URL + path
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


def get_json(path, params=None):
    """GET `path` and return the decoded JSON body, or None if it is empty."""
    return _send("GET", path, params=params)


def post_json(path, body=None):
    """POST `body` to `path` and return the decoded JSON body, or None if it is empty."""
    return _send("POST", path, body=body)


def put_json(path, body=None):
    """PUT `body` to `path` and return the decoded JSON body, or None if it is empty."""
    return _send("PUT", path, body=body)


def delete_json(path):
    """DELETE `path` and return the decoded JSON body, or None if it is empty."""
    return _send("DELETE", path)
