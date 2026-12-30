"""Check that every external link on the site resolves (HTTP 2xx after redirects).

    python tests/check_external.py

Links to the site's own future GitHub repository are skipped while it does not exist yet
when run with --skip-own-repo.
"""
import concurrent.futures, glob, json, os, re, sys, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_OWN = "--skip-own-repo" in sys.argv
files = sorted(f for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True) if "/tests/" not in f and "/tools/" not in f)
urls = set()
for f in files:
    for u in re.findall(r'href="(https?://[^"#]+)', open(f, encoding="utf-8").read()):
        urls.add(u)
# canonical/OG URLs point at the published site itself; they are checked by the live crawl instead
urls = {u for u in urls if not u.startswith("https://aicodedecode.github.io/powerbi-analyst-course")}
if SKIP_OWN:
    urls = {u for u in urls if "github.com/aicodedecode/powerbi-analyst-course" not in u}


def check(u):
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(u, method=method, headers={"User-Agent": "Mozilla/5.0 (course link checker)"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return u, r.status
        except urllib.error.HTTPError as e:
            if method == "GET":
                return u, e.code
        except Exception as e:
            if method == "GET":
                return u, str(e)[:80]
    return u, "unknown"


with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    res = list(ex.map(check, sorted(urls)))
# These hosts answer scripted requests with 403 (bot protection) although the pages exist.
# They were verified in a real browser fetch (both return 200 there); a 403 from them is reported, not failed.
BOT_BLOCKED = ("community.fabric.microsoft.com", "www.reddit.com")
blocked = [(u, s) for u, s in res if s == 403 and any(h in u for h in BOT_BLOCKED)]
bad = [(u, s) for u, s in res if not (isinstance(s, int) and 200 <= s < 300) and (u, s) not in blocked]
for u, s in blocked:
    print("BOT-BLOCKED (verify in a browser)", s, u)
for u, s in bad:
    print("BAD", s, u)
print(json.dumps({"external_links": len(res), "bad": len(bad), "bot_blocked": len(blocked)}))
sys.exit(1 if bad else 0)
