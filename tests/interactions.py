"""Scripted end-to-end checks of the interactive features.

    python tests/interactions.py [BASE_URL]

Covers: theme toggle, header and page search, lesson completion and progress, resume,
module quiz (pass, fail, unanswered warning), mock exam (timer, flag, resume, scoring,
review), certificate (locked, unlocked, name validation, canvas, download), copy buttons,
mobile menu and course drawer, cheat-sheet and interview filters, charts, the 404 page,
skip link, and axe-core on dynamic states. Fails on any console error or warning.
"""
import json, os, sys, urllib.request, urllib.error
from playwright.sync_api import sync_playwright, expect

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8765/powerbi-analyst-course/")
AXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "axe.min.js")
results, console_problems = [], []


def check(name, cond, detail=""):
    results.append({"check": name, "ok": bool(cond), "detail": detail})
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))


def watch(page):
    page.on("console", lambda m: console_problems.append(f"{page.url} console.{m.type}: {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: console_problems.append(f"{page.url} pageerror: {e}"))


def axe(page, label):
    page.add_script_tag(path=AXE)
    v = page.evaluate("""async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa'] } }))
        .violations.filter(x => x.impact === 'serious' || x.impact === 'critical').map(x => x.id + ': ' + x.nodes.slice(0,2).map(n => n.target.join(' ')).join(' | '))""")
    check(f"axe no serious/critical violations: {label}", not v, "; ".join(v))


def store(page):
    return page.evaluate("JSON.parse(localStorage.getItem('pbi-course-v1') || '{}')")


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=BASE.split("/powerbi")[0])
        page = ctx.new_page()
        watch(page)

        # ---------------- skip link and theme
        page.goto(BASE, wait_until="networkidle")
        page.keyboard.press("Tab")
        focused = page.evaluate("document.activeElement.className + '|' + document.activeElement.getAttribute('href')")
        check("first Tab focuses the skip link", focused.startswith("skip-link") and focused.endswith("#main"), focused)
        start_theme = page.evaluate("document.documentElement.dataset.theme")
        page.click(".theme-toggle")
        new_theme = page.evaluate("document.documentElement.dataset.theme")
        check("theme toggle switches theme", new_theme != start_theme and new_theme in ("light", "dark"), f"{start_theme}->{new_theme}")
        page.reload(wait_until="networkidle")
        check("theme persists after reload", page.evaluate("document.documentElement.dataset.theme") == new_theme)
        check("theme toggle reports state with aria-pressed", page.get_attribute(".theme-toggle", "aria-pressed") == ("true" if new_theme == "dark" else "false"))
        if new_theme == "dark":
            axe(page, "home in dark theme")
        page.click(".theme-toggle")

        # ---------------- home progress chart
        check("home progress chart renders 12 module bars", page.locator("#home-progress-chart svg rect").count() >= 24)

        # ---------------- header search
        page.fill("#site-search", "calculate")
        page.wait_for_selector("#search-results:not([hidden]) a[role=option]")
        n = page.locator("#search-results a[role=option]").count()
        check("header search shows suggestions", n >= 2, f"{n} options")
        page.keyboard.press("ArrowDown")
        with page.expect_navigation():
            page.keyboard.press("Enter")
        page.wait_for_load_state("networkidle")
        check("arrow + Enter opens a search result", "/powerbi-analyst-course/" in page.url and page.url != BASE, page.url)

        page.goto(BASE + "search.html?q=query%20folding", wait_until="networkidle")
        page.wait_for_selector("#search-page-results li")
        cnt = page.locator("#search-page-results li").count()
        check("search page lists results for 'query folding'", cnt >= 2, f"{cnt}")
        check("search status announces count", "result" in page.inner_text("#search-status"))
        page.fill("#search-page-input", "zzqxv")
        page.click("#search-page-form button")
        check("search page handles no results", "0 results" in page.inner_text("#search-status"))

        # ---------------- lesson completion and progress
        lesson = BASE + "course/05-dax-fundamentals/calculate.html"
        page.goto(lesson, wait_until="networkidle")
        btn = page.locator(".complete-btn")
        btn.click()
        check("mark complete sets aria-pressed", btn.get_attribute("aria-pressed") == "true")
        s = store(page)
        check("completion saved to localStorage", "05-dax-fundamentals/calculate" in s.get("done", {}))
        check("sidebar tick updates", page.locator('.sidebar a[data-lesson-id="05-dax-fundamentals/calculate"].is-done').count() == 1)
        pct = page.inner_text('.sidebar [data-module-pct="05-dax-fundamentals"]')
        check("module percentage updates", pct.strip() == "17%", pct)
        check("last visited lesson recorded", s.get("last", {}).get("path") == "course/05-dax-fundamentals/calculate.html")
        page.goto(BASE, wait_until="networkidle")
        check("home KPI shows 1 lesson done", page.inner_text('[data-kpi="lessons"]').startswith("1 /"))
        href = page.get_attribute(".hero [data-resume]", "href")
        check("resume button points to last lesson", href.endswith("course/05-dax-fundamentals/calculate.html"), href)
        page.goto(BASE + "course/", wait_until="networkidle")
        check("curriculum overall bar shows progress", page.inner_text("[data-overall-count]").startswith("1 of"))
        page.goto(lesson, wait_until="networkidle")
        page.click(".complete-btn")
        check("unmarking a lesson removes it", "05-dax-fundamentals/calculate" not in store(page).get("done", {}))

        # ---------------- copy button
        page.locator(".code-block .copy-btn").first.click()
        page.wait_for_selector(".copy-btn.is-copied", timeout=3000)
        check("copy button confirms", page.locator(".copy-btn.is-copied").count() == 1)
        clip = page.evaluate("navigator.clipboard.readText()")
        check("clipboard receives code", "CALCULATE" in clip, clip[:40])

        # ---------------- module quiz
        quiz = BASE + "course/00-orientation/quiz.html"
        page.goto(quiz, wait_until="networkidle")
        data = json.loads(page.inner_text("#quiz-data"))
        page.click("#quiz-submit")
        check("unanswered quiz shows a warning first", "unanswered" in page.inner_text(".quiz-msg"))
        shown = page.evaluate("window.PBIQuiz.questions")
        for qi, q in enumerate(shown):
            for a in q["answer"]:
                page.check(f"#m-q{qi}-o{a}")
        page.click("#quiz-submit")
        res = page.inner_text("#quiz-result")
        check("perfect quiz scores 100%", "100%" in res, res[:60])
        check("quiz shows explanations", page.locator(".q-explain:not([hidden])").count() == len(data["questions"]))
        check("quiz best score saved", store(page).get("quiz", {}).get("00-orientation") == 100)
        axe(page, "quiz results")
        page.click("#quiz-retry")
        for qi, q in enumerate(page.evaluate("window.PBIQuiz.questions")):
            wrong = next(i for i in range(len(q["options"])) if i not in q["answer"])
            page.check(f"#m-q{qi}-o{wrong}")
        page.click("#quiz-submit")
        check("wrong answers fail the quiz", page.locator("#quiz-result.fail").count() == 1 and "0%" in page.inner_text("#quiz-result .score"))
        check("best score kept after a worse attempt", store(page).get("quiz", {}).get("00-orientation") == 100)

        # ---------------- mock exam
        page.goto(BASE + "exam/", wait_until="networkidle")
        exam = json.loads(page.inner_text("#exam-data"))
        Q = exam["questions"]
        check("mock exam has 50+ questions", len(Q) >= 50, str(len(Q)))
        page.click("#exam-start")
        t = page.inner_text("#exam-timer")
        check("exam timer starts near 100:00", t.startswith("99:") or t.startswith("100:"), t)
        page.click("#x-flag")
        check("flagging marks the question in the grid", page.locator("#exam-palette button.flagged").count() == 1)
        axe(page, "exam in progress")
        page.reload(wait_until="networkidle")
        check("in-progress exam can be resumed", page.locator("#exam-resume").count() == 1)
        page.click("#exam-resume")
        order = page.evaluate("JSON.parse(sessionStorage.getItem('pbi-exam-session')).order")
        for i, qi in enumerate(order):
            q = Q[qi]
            for a in q["answer"]:
                page.check(f"#x-q0-o{a}")
            if i < len(order) - 1:
                page.click("#x-next")
        check("all questions marked answered in grid", page.locator("#exam-palette button.answered").count() == len(order))
        page.click("#exam-finish")
        check("finish asks for confirmation", page.locator("#exam-confirm:not([hidden])").count() == 1)
        page.click("#exam-confirm-yes")
        score = page.inner_text("#exam-result .score")
        check("perfect exam scores 100%", score.strip() == "100%", score)
        check("exam review lists every question", page.locator("#exam-review .q-card").count() == len(Q))
        check("score by skill area table shown", page.locator(".domain-table tbody tr").count() == 4)
        check("exam best saved", store(page).get("exam", {}).get("best") == 100)
        axe(page, "exam review")

        # ---------------- certificate locked then unlocked
        ctx2 = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        p2 = ctx2.new_page()
        watch(p2)
        p2.goto(BASE + "certificate/", wait_until="networkidle")
        check("certificate locked for a new learner", p2.locator("#cert-locked:not([hidden])").count() == 1 and p2.locator("#cert-open[hidden]").count() == 1)
        check("checklist lists 12 modules + exam", p2.locator("#cert-checklist li").count() == 13)
        p2.evaluate("""() => {
            const s = { done: {}, quiz: {}, exam: { best: 84, attempts: [] }, last: null, name: '' };
            window.COURSE.modules.forEach(m => { m.lessons.forEach(l => s.done[l.id] = Date.now()); s.quiz[m.id] = 90; });
            localStorage.setItem('pbi-course-v1', JSON.stringify(s));
        }""")
        p2.goto(BASE + "certificate/", wait_until="networkidle")
        check("certificate unlocks when complete", p2.locator("#cert-open:not([hidden])").count() == 1)
        p2.click("#cert-form button[type=submit]")
        check("empty name is rejected with a message", "full name" in p2.inner_text("#cert-error"))
        p2.fill("#cert-name", "Priya Sharma")
        p2.click("#cert-form button[type=submit]")
        drawn = p2.evaluate("""() => { const c = document.getElementById('cert-canvas'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
            let dark = 0; for (let i = 0; i < d.length; i += 400) if (d[i] < 80) dark++; return dark; }""")
        check("certificate canvas is drawn", drawn > 100, str(drawn))
        with p2.expect_download() as dl:
            p2.click("#cert-download")
        check("certificate downloads as PNG", dl.value.suggested_filename == "powerbi-analyst-certificate.png")
        axe(p2, "certificate unlocked")
        p2.goto(BASE, wait_until="networkidle")
        check("home shows full progress", p2.inner_text('[data-kpi="overall"]') == "100%")
        ctx2.close()

        # ---------------- filters
        page.goto(BASE + "reference/dax-cheatsheet.html", wait_until="networkidle")
        total = page.locator("#dax-list [data-filter-item]").count()
        page.fill("#dax-list-in", "previous year")
        shown = page.locator("#dax-list [data-filter-item]:not([hidden])").count()
        check("DAX cheat sheet text filter narrows results", 0 < shown < total, f"{shown}/{total}")
        page.fill("#dax-list-in", "")
        page.click('[data-filter-cat="Time intelligence"]')
        cats = page.eval_on_selector_all("#dax-list [data-filter-item]:not([hidden])", "els => [...new Set(els.map(e => e.dataset.cat))]")
        check("category chip filters by category", cats == ["Time intelligence"], str(cats))
        page.goto(BASE + "course/11-job-readiness/interview-questions.html", wait_until="networkidle")
        allq = page.locator("#iq-list [data-filter-item]").count()
        check("100+ interview questions present", allq >= 100, str(allq))
        page.click('[data-filter-cat="SQL"]')
        sq = page.locator("#iq-list [data-filter-item]:not([hidden])").count()
        check("interview SQL chip shows SQL questions only", 10 <= sq < allq, str(sq))
        page.locator("#iq-list [data-filter-item]:not([hidden]) summary").first.click()
        check("interview answer expands", page.locator("#iq-list details[open] .qa-body").count() == 1)

        # ---------------- charts on project page
        page.goto(BASE + "projects/supply-chain.html", wait_until="networkidle")
        charts = page.locator(".dash .chart").count()
        drawn = page.locator(".dash .chart svg").count()
        check("project dashboard charts all render", charts == 4 and drawn == 4, f"{drawn}/{charts}")
        check("charts have accessible names", page.locator(".dash .chart svg[role=img][aria-label]").count() == 4)
        dl_status = page.evaluate("fetch(document.querySelector('a[download]').href).then(r => r.status)")
        check("dataset download link returns 200", dl_status == 200, str(dl_status))

        # ---------------- mobile
        m = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        mp = m.new_page()
        watch(mp)
        mp.goto(BASE + "course/04-data-modeling/date-table.html", wait_until="networkidle")
        check("desktop sidebar hidden on mobile", not mp.is_visible(".sidebar"))
        mp.click(".nav-toggle")
        check("mobile menu opens", mp.is_visible("#mobile-nav") and mp.get_attribute(".nav-toggle", "aria-expanded") == "true")
        axe(mp, "mobile menu open")
        mp.keyboard.press("Escape")
        check("Escape closes mobile menu", not mp.is_visible("#mobile-nav"))
        mp.click(".course-menu-btn")
        check("course drawer opens as dialog", mp.is_visible(".course-drawer[role=dialog]"))
        check("drawer lists lessons", mp.locator(".course-drawer .side-lessons a").count() > 60)
        axe(mp, "course drawer open")
        mp.keyboard.press("Escape")
        check("Escape closes drawer and returns focus", mp.locator(".course-drawer").count() == 0 and mp.evaluate("document.activeElement.className") == "course-menu-btn")
        sw = mp.evaluate("document.documentElement.scrollWidth")
        check("no horizontal overflow on mobile lesson", sw <= 391, str(sw))
        m.close()

        # ---------------- 404
        page2 = ctx.new_page()
        # the browser always logs "Failed to load resource: 404" for the 404 document itself; that is expected here
        page2.on("console", lambda m: console_problems.append(f"{page2.url} console.{m.type}: {m.text}") if m.type in ("error", "warning") and "status of 404" not in m.text else None)
        page2.on("pageerror", lambda e: console_problems.append(f"{page2.url} pageerror: {e}"))
        r = page2.goto(BASE + "this/does/not/exist.html", wait_until="networkidle")
        check("unknown URL returns 404 status", r.status == 404, str(r.status))
        check("404 page renders its heading", "not in the report" in page2.inner_text("h1"))
        font = page2.evaluate("getComputedStyle(document.querySelector('h1')).fontFamily")
        check("404 page loads site CSS from any depth", "Bricolage" in font, font)
        browser.close()

    check("no console errors or warnings during interactions", not console_problems, "; ".join(console_problems[:5]))
    failed = [r for r in results if not r["ok"]]
    print(json.dumps({"checks": len(results), "passed": len(results) - len(failed), "failed": len(failed)}))
    out = os.environ.get("INTERACTIONS_OUT")
    if out:
        with open(out, "w") as f:
            json.dump({"results": results, "console": console_problems}, f, indent=1)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    run()
