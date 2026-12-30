"""Capture desktop (1440px) and mobile (390px) screenshots of key pages and assert no horizontal overflow.

    python tests/screenshots.py [BASE_URL] [--out DIR]
"""
import os, sys, json
from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8765/powerbi-analyst-course/")
OUT = next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--out"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots"))
os.makedirs(OUT, exist_ok=True)
PAGES = {
    "home": "",
    "curriculum": "course/",
    "lesson-calculate": "course/05-dax-fundamentals/calculate.html",
    "lesson-m-language": "course/03-power-query/m-language.html",
    "project-sales": "projects/sales-performance.html",
    "projects": "projects/",
    "quiz": "course/06-advanced-dax/quiz.html",
    "exam": "exam/",
    "certificate": "certificate/",
    "dax-cheatsheet": "reference/dax-cheatsheet.html",
    "interview-questions": "course/11-job-readiness/interview-questions.html",
}
issues = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for theme in ("light", "dark"):
        for w, h in ((1440, 900), (390, 844)):
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1 if w > 500 else 2)
            ctx.add_init_script(f"localStorage.setItem('pbi-theme','{theme}')")
            pg = ctx.new_page()
            for name, path in PAGES.items():
                if theme == "dark" and name not in ("home", "lesson-calculate", "project-sales"):
                    continue
                pg.goto(BASE + path, wait_until="networkidle")
                pg.wait_for_timeout(250)
                sw = pg.evaluate("document.documentElement.scrollWidth")
                if sw > w + 1:
                    issues.append(f"{name} {w}px {theme}: scrollWidth {sw}")
                pg.screenshot(path=os.path.join(OUT, f"{name}-{'desktop' if w > 500 else 'mobile'}-{theme}.png"), full_page=False)
            ctx.close()
    # a full-page capture of the dashboard mock for the project page
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    pg.goto(BASE + "projects/sales-performance.html", wait_until="networkidle")
    pg.locator("figure.dash").scroll_into_view_if_needed()
    pg.wait_for_timeout(300)
    pg.locator("figure.dash").screenshot(path=os.path.join(OUT, "project-sales-dashboard-desktop-light.png"))
    ctx.close()
    # learning-layer states: self-assessment result, a returning learner's home, Review today in session, lesson checks
    import datetime
    t = datetime.date.today()
    seed = {"checks": {}, "days": [t.isoformat()], "plan": None, "review": {
        "05-dax-fundamentals/calculate#0": {"stage": 0, "due": t.isoformat()},
        "03-power-query/shaping#0": {"stage": 1, "due": t.isoformat()},
        "04-data-modeling/relationships#1": {"stage": 0, "due": (t + datetime.timedelta(days=2)).isoformat()}}}
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.goto(BASE, wait_until="networkidle")
    for key, val in (("excel", 2), ("pbi", 1), ("dax", 0), ("goal", 0), ("hours", 1)):
        pg.locator(f'.hero-onboard input[name="ob-home-{key}"][value="{val}"]').check(force=True)
    pg.click(".hero-onboard .ob-form button[type=submit]")
    pg.wait_for_timeout(300)
    pg.locator(".hero-onboard").screenshot(path=os.path.join(OUT, "self-assessment-result-mobile-light.png"))
    pg.goto(BASE + "course/05-dax-fundamentals/calculate.html", wait_until="networkidle")
    pg.click("#ck-0-2")
    pg.click("#ck-1-1")
    pg.wait_for_timeout(300)
    pg.locator("#check-yourself").screenshot(path=os.path.join(OUT, "lesson-checks-mobile-light.png"))
    ctx.close()
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    ctx.add_init_script("localStorage.setItem('pbi-learn-v1', " + json.dumps(json.dumps(seed)) + ")")
    pg = ctx.new_page()
    pg.goto(BASE, wait_until="networkidle")
    pg.screenshot(path=os.path.join(OUT, "home-returning-desktop-light.png"))
    pg.click("[data-review-start]")
    pg.wait_for_timeout(300)
    pg.locator("#review").screenshot(path=os.path.join(OUT, "review-today-desktop-light.png"))
    sw = pg.evaluate("document.documentElement.scrollWidth")
    if sw > 1441:
        issues.append(f"home returning 1440px: scrollWidth {sw}")
    b.close()
print(json.dumps({"screenshots_dir": OUT, "files": len(os.listdir(OUT)), "overflow_issues": issues}))
sys.exit(1 if issues else 0)
