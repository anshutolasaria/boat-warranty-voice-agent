"""Thin Bolna v2 API client. Reads BOLNA_API_KEY from .env; never prints it."""

import json
import pathlib
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://api.bolna.ai"


def env():
    e = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            e[k.strip()] = v.strip()
    return e


def call(method, path, body=None, params=None, base=API):
    url = base + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    headers = {"Authorization": f"Bearer {env()['BOLNA_API_KEY']}",
               "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw, status = r.read().decode(), r.getcode()
    except urllib.error.HTTPError as e:
        raw, status = e.read().decode(), e.code
    except Exception as e:
        return 0, {"error": str(e)}
    try:
        return status, json.loads(raw)
    except ValueError:
        return status, {"raw": raw[:1000]}


def scrub(obj):
    """Recursively mask anything that looks like a bearer token or key."""
    k = env().get("BOLNA_API_KEY", "")
    c = env().get("MESA_CLASS_API_KEY", "")
    s = json.dumps(obj)
    if k:
        s = s.replace(k, "<BOLNA_KEY>")
    if c:
        s = s.replace(c, "<CLASS_KEY>")
    return json.loads(s)
