"""Polite fetching: robots.txt check, honest user-agent, one request per call, no retries on refusal."""
import os, urllib.request, urllib.robotparser, urllib.error, urllib.parse, time

# The contact comes from the SCRUBBER_CONTACT secret so it reaches site operators without living in the repo.
_contact = os.environ.get("SCRUBBER_CONTACT", "").strip()
USER_AGENT = ("FirstChairBoard/0.1 (personal daily ski-conditions board; one fetch per source per day"
              + (f"; contact: {_contact}" if _contact else "") + ")")
TIMEOUT = 25
_robots = {}

class Blocked(Exception):
    """Source forbids or refuses automated access. Never worked around.

    refused=True means the server turned this one request away (HTTP 401/403/429) rather than
    publishing a rule against it. The run still stops there; it only changes what the board shows.
    """
    def __init__(self, message, refused=False):
        super().__init__(message)
        self.refused = refused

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
            if e.code in (401, 403, 429):
                # robots.txt itself refused: that is a "no" for this run. Not remembered as a rule.
                raise Blocked(f"robots.txt request refused (HTTP {e.code}) at {root}", refused=True)
            else:
                rp.allow_all = True         # 404 etc: no robots file, nothing forbidden
        _robots[root] = rp
        time.sleep(1)
    return _robots[root].can_fetch(USER_AGENT, url)

# Published data APIs, called the way their own documentation says to. robots.txt on these hosts
# keeps web crawlers out of the API; it is the API's terms that govern a documented API call.
# Only an exact host listed here skips the robots check. Never add a website to this list.
# Owner approved this one exception on 2026-12-13.
DOCUMENTED_APIS = {"api.open-meteo.com"}   # open-meteo.com/en/terms: free for non-commercial use, CC BY 4.0

def fetch(url):
    if urllib.parse.urlsplit(url).netloc not in DOCUMENTED_APIS and not allowed(url):
        raise Blocked(f"robots.txt disallows {url}")
    try:
        status, body = _get(url)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 429, 451):
            raise Blocked(f"HTTP {e.code} from {url}", refused=e.code != 451)
        raise
    return body
