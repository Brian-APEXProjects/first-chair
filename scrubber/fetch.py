"""Polite fetching: robots.txt check, honest user-agent, one request per call, no retries on refusal."""
import os, urllib.request, urllib.robotparser, urllib.error, urllib.parse, time

# The contact comes from the SCRUBBER_CONTACT secret so it reaches site operators without living in the repo.
_contact = os.environ.get("SCRUBBER_CONTACT", "").strip()
USER_AGENT = ("FirstChairBoard/0.1 (personal daily ski-conditions board; one fetch per source per day"
              + (f"; contact: {_contact}" if _contact else "") + ")")
TIMEOUT = 25
_robots = {}

class Blocked(Exception):
    """Source forbids or refuses automated access. Never worked around."""

def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/json;q=0.9,*/*;q=0.5"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.status, r.read().decode(r.headers.get_content_charset() or "utf-8", "replace")

def allowed(url):
    p = urllib.parse.urlsplit(url)
    root = f"{p.scheme}://{p.netloc}"
    if root not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            _, body = _get(root + "/robots.txt")
            rp.parse(body.splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                rp.disallow_all = True      # robots.txt itself refused: treat as "no"
            else:
                rp.allow_all = True         # 404 etc: no robots file, nothing forbidden
        _robots[root] = rp
        time.sleep(1)
    return _robots[root].can_fetch(USER_AGENT, url)

def fetch(url):
    if not allowed(url):
        raise Blocked(f"robots.txt disallows {url}")
    try:
        status, body = _get(url)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429, 451):
            raise Blocked(f"HTTP {e.code} from {url}")
        raise
    return body
