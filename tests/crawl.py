"""Crawl every page reachable from the home page and check it.

    python tests/crawl.py [BASE_URL] [--part N/M] [--out results.json] [--no-browser]

Default BASE_URL is http://127.0.0.1:8765/powerbi-analyst-course/ (start tests/serve.py first).
For each internal HTML page it asserts:
  * HTTP 200 for the page and for every internal link and asset it references
  * zero console errors or warnings, zero page errors, zero failed requests
  * a <title>, a meta description, exactly one <h1>
  * no horizontal overflow at 390 px and 1440 px wide
Link discovery is done with an HTML parser (fast); browser checks can be split into parts.
"""
import json, re, sys, urllib.request, urllib.error, urllib.parse
from html.parser import HTMLParser

args = [a for a in sys.argv[1:]]
BASE = next((a for a in args if a.startswith("http")), "http://127.0.0.1:8765/powerbi-analyst-course/")
PART = next((args[i + 1] for i, a in enumerate(args) if a == "--part"), "1/1")
OUT = next((args[i + 1] for i, a in enumerate(args) if a == "--out"), None)
NO_BROWSER = "--no-browser" in args
part_n, part_m = [int(x) for x in PART.split("/")]
ORIGIN = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(BASE))
PREFIX = urllib.parse.urlsplit(BASE).path


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for key in ("href", "src"):
            if key in a and a[key]:
                self.links.append(a[key])


_LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "course-link-checker"})
    host = urllib.parse.urlsplit(url).hostname or ""
    opener = _LOCAL if host in ("127.0.0.1", "localhost") else urllib.request.build_opener()
    try:
        with opener.open(req, timeout=30) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", ""), b""
    except Exception as e:  # network error
        return 0, "", str(e).encode()


def internal(url):
    return url.startswith(ORIGIN + PREFIX)


def discover():
    seen, pages, assets, broken = set(), [], set(), []
    queue = [BASE, BASE + "search.html"]
    while queue:
        url = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        status, ctype, body = fetch(url)
        if status != 200:
            broken.append({"url": url, "status": status})
            continue
        if "text/html" not in ctype:
            continue
        pages.append(url)
        p = Links()
        p.feed(body.decode("utf-8", "replace"))
        for link in p.links:
            if link.startswith(("mailto:", "data:", "javascript:", "#")):
                continue
            absu = urllib.parse.urljoin(url, link)
            absu = absu.split("#")[0]
            if not absu.startswith(ORIGIN):
                continue  # external links are checked by check_external.py
            if not internal(absu):
                broken.append({"url": absu, "status": "outside-site-prefix", "from": url})
                continue
            path = urllib.parse.urlsplit(absu).path
            if path.endswith((".html", "/")) and "?" not in absu:
                if absu not in seen:
                    queue.append(absu)
            else:
                assets.add(absu)
    for a in sorted(assets):
        status, _, _ = fetch(a)
        if status != 200:
            broken.append({"url": a, "status": status})
    return pages, sorted(assets), broken


def browser_checks(pages):
    from playwright.sync_api import sync_playwright
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width, height in ((1440, 900), (390, 844)):
            ctx = browser.new_context(viewport={"width": width, "height": height})
            page = ctx.new_page()
            log = []
            page.on("console", lambda m: log.append(f"console.{m.type}: {m.text}") if m.type in ("error", "warning") else None)
            page.on("pageerror", lambda e: log.append(f"pageerror: {e}"))
            page.on("requestfailed", lambda r: log.append(f"requestfailed: {r.url} {r.failure}"))
            page.on("response", lambda r: log.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)
            for url in pages:
                log.clear()
                resp = page.goto(url, wait_until="networkidle")
                page.wait_for_timeout(120)
                info = page.evaluate("""() => ({
                    title: document.title,
                    desc: (document.querySelector('meta[name=description]') || {}).content || '',
                    h1: document.querySelectorAll('h1').length,
                    sw: document.documentElement.scrollWidth,
                    cw: document.documentElement.clientWidth
                })""")
                issues = list(log)
                if not resp or resp.status != 200:
                    issues.append(f"status {resp.status if resp else 'none'}")
                if width == 1440:
                    if not info["title"].strip():
                        issues.append("missing <title>")
                    if len(info["desc"]) < 40:
                        issues.append("missing or short meta description")
                    if info["h1"] != 1:
                        issues.append(f"{info['h1']} h1 elements")
                if info["sw"] > info["cw"] + 1:
                    issues.append(f"horizontal overflow {info['sw']} > {info['cw']} at {width}px")
                if issues:
                    problems.append({"url": url, "width": width, "issues": issues})
            ctx.close()
        browser.close()
    return problems


if __name__ == "__main__":
    pages, assets, broken = discover()
    mine = [u for i, u in enumerate(pages) if i % part_m == part_n - 1]
    problems = [] if NO_BROWSER else browser_checks(mine)
    result = {"base": BASE, "pages_found": len(pages), "assets_found": len(assets), "pages_checked_in_browser": 0 if NO_BROWSER else len(mine),
              "broken": broken, "problems": problems}
    if OUT:
        with open(OUT, "w") as f:
            json.dump(result, f, indent=1)
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in result.items()}))
    for b in broken[:30]:
        print("BROKEN", b)
    for pr in problems[:30]:
        print("PROBLEM", pr)
    sys.exit(1 if (broken or problems) else 0)
