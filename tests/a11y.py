"""Run axe-core (vendored in tests/vendor/axe.min.js) on every page, in light and dark themes.

    python tests/a11y.py [BASE_URL] [--part N/M] [--theme light|dark|both] [--out file.json]

Fails if any violation with impact "serious" or "critical" is found.
Page discovery reuses tests/crawl.py (HTML parser crawl from the home page).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crawl  # noqa: E402  (reads BASE/--part from argv the same way)

HERE = os.path.dirname(os.path.abspath(__file__))
AXE = os.path.join(HERE, "vendor", "axe.min.js")
args = sys.argv[1:]
THEME = next((args[i + 1] for i, a in enumerate(args) if a == "--theme"), "both")
themes = ["light", "dark"] if THEME == "both" else [THEME]


def main():
    from playwright.sync_api import sync_playwright
    pages, _, _ = crawl.discover()
    mine = [u for i, u in enumerate(pages) if i % crawl.part_m == crawl.part_n - 1]
    report, counts = [], {"minor": 0, "moderate": 0, "serious": 0, "critical": 0}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for theme in themes:
            ctx = browser.new_context(viewport={"width": 1280, "height": 900})
            ctx.add_init_script(f"try{{localStorage.setItem('pbi-theme','{theme}')}}catch(e){{}}")
            page = ctx.new_page()
            for url in mine:
                page.goto(url, wait_until="networkidle")
                page.add_script_tag(path=AXE)
                res = page.evaluate("""async () => {
                    const r = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice'] } });
                    return r.violations.map(v => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.slice(0, 3).map(n => n.target.join(' ') + ' :: ' + (n.failureSummary || '').slice(0, 160)) }));
                }""")
                for v in res:
                    counts[v["impact"] or "minor"] = counts.get(v["impact"] or "minor", 0) + 1
                    report.append({"url": url, "theme": theme, **v})
            ctx.close()
        browser.close()
    out = next((args[i + 1] for i, a in enumerate(args) if a == "--out"), None)
    result = {"pages": len(mine), "themes": themes, "violations_by_impact": counts, "violations": report}
    if out:
        with open(out, "w") as f:
            json.dump(result, f, indent=1)
    print(json.dumps({"pages": len(mine), "themes": themes, "violations_by_impact": counts}))
    seen = set()
    for v in report:
        key = (v["id"], v["impact"])
        if key in seen:
            continue
        seen.add(key)
        print(f"{v['impact']:>9} {v['id']}: {v['help']} | {v['url']} [{v['theme']}]\n           {v['nodes'][:2]}")
    sys.exit(1 if counts["serious"] or counts["critical"] else 0)


if __name__ == "__main__":
    main()
