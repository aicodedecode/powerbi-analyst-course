"""End-to-end checks of the learning features.

    python tests/learning.py [BASE_URL]

Covers: lesson brief, common-mistake box, faded example, Check yourself (instant feedback,
saving, restore, retry, scheduling), the Review today panel (loading, empty, nothing due,
due, session, rescheduling at 1/3/7/14 days, error and retry), the starting-point
self-assessment (validation, recommendation, plan saved, returning-learner view, reopen),
the study-days strip, interleaved module quizzes, exam revise links and focus mode,
reduced motion, reset, and axe-core on every new dynamic state in light and dark themes.
Fails on any console error or warning.
"""
import datetime, json, os, re, sys
from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8765/powerbi-analyst-course/")
AXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "axe.min.js")
results, console_problems = [], []
TODAY = datetime.date.today()
D = lambda n: (TODAY + datetime.timedelta(days=n)).isoformat()


def check(name, cond, detail=""):
    results.append({"check": name, "ok": bool(cond), "detail": detail})
    print(("PASS " if cond else "FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))


def watch(page, allow=()):
    def on_console(m):
        if m.type in ("error", "warning") and not any(a in m.text for a in allow):
            console_problems.append(f"{page.url} console.{m.type}: {m.text}")
    page.on("console", on_console)
    page.on("pageerror", lambda e: console_problems.append(f"{page.url} pageerror: {e}"))


def axe(page, label):
    page.wait_for_timeout(350)  # let 220 ms entrance fades finish, so contrast is measured at rest
    page.add_script_tag(path=AXE)
    v = page.evaluate("""async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] } }))
        .violations.map(x => x.impact + ' ' + x.id + ': ' + x.nodes.slice(0,2).map(n => n.target.join(' ')).join(' | '))""")
    check(f"axe zero violations: {label}", not v, "; ".join(v))


def learn(page):
    return page.evaluate("JSON.parse(localStorage.getItem('pbi-learn-v1') || '{}')")


def seed(page, value):
    page.evaluate("v => localStorage.setItem('pbi-learn-v1', JSON.stringify(v))", value)


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        watch(page)

        # ---------------- lesson structure
        lesson = BASE + "course/05-dax-fundamentals/calculate.html"
        page.goto(lesson, wait_until="networkidle")
        check("lesson opens with why-it-matters and objectives", page.locator(".brief .brief-why p").count() == 1 and page.locator(".brief .brief-goals li").count() >= 2)
        check("lesson has a common-mistake box", page.locator(".callout-mistake").count() >= 1)
        order = page.evaluate("""() => { const ids = [...document.querySelectorAll('.prose h2')].map(h => h.id);
            return [ids.indexOf('your-turn-finish-it'), ids.indexOf('exercise')]; }""")
        check("faded example comes before the exercise", order[0] != -1 and order[0] < order[1], str(order))
        check("faded example hides the completed version", page.locator("#your-turn-finish-it ~ details summary", has_text="completed version").count() == 1)
        check("stuck box links to Fabric Community and r/PowerBI",
              page.locator('.stuck a[href*="community.fabric.microsoft.com"]').count() == 1 and page.locator('.stuck a[href*="reddit.com/r/PowerBI"]').count() == 1)
        check("table of contents links to the checks and the help box", page.locator('.toc a[href="#check-yourself"]').count() == 1 and page.locator('.toc a[href="#stuck"]').count() == 1)
        # the meta line is a kicker shown in capitals (CSS text-transform), which inner_text reports
        check("lesson shows estimated time", re.search(r"\b\d+ min\b", page.inner_text(".lesson-meta"), re.I) is not None, page.inner_text(".lesson-meta"))

        # ---------------- Check yourself
        data = json.loads(page.inner_text(".checks-data"))
        check("lesson has 2 or 3 self-check questions", 2 <= len(data) <= 3, str(len(data)))
        page.check(f"#ck-0-{data[0]['a']}")
        check("correct answer shows instant feedback", "Correct." in page.inner_text('.check[data-q="0"] .q-explain') and page.locator('.check[data-q="0"] .opt.is-correct').count() == 1)
        check("answered question locks its options", page.locator('.check[data-q="0"] input:disabled').count() == len(page.locator('.check[data-q="0"] input').all()))
        wrong = next(i for i in range(4) if i != data[1]["a"])
        page.check(f"#ck-1-{wrong}")
        fb = page.inner_text('.check[data-q="1"] .q-explain')
        check("wrong answer names the right one and explains", "Not quite." in fb and "The answer is" in fb, fb[:80])
        st = learn(page)
        check("answers saved in localStorage", st.get("checks", {}).get("05-dax-fundamentals/calculate", {}).get("0") == data[0]["a"])
        rv = st.get("review", {})
        check("answered questions scheduled for review tomorrow", rv.get("05-dax-fundamentals/calculate#0", {}).get("due") == D(1) and rv.get("05-dax-fundamentals/calculate#1", {}).get("due") == D(1))
        check("answering marks today as a study day", D(0) in st.get("days", []))
        for qi in range(2, len(data)):
            page.check(f"#ck-{qi}-{data[qi]['a']}")
        summ = page.inner_text(".checks-summary")
        check("summary reports score when all answered", f"of {len(data)} right" in summ, summ)
        axe(page, "lesson checks answered (light)")
        page.reload(wait_until="networkidle")
        check("answers restored after reload", page.locator(".check .q-explain:not([hidden])").count() == len(data))
        page.click(".checks-reset")
        check("Try these again clears the answers", page.locator(".check .q-explain:not([hidden])").count() == 0 and page.locator(".check input:disabled").count() == 0)
        check("retry keeps the review schedule", "05-dax-fundamentals/calculate#0" in learn(page).get("review", {}))
        page.locator(".stuck summary").click()
        check("stuck box opens", page.locator(".stuck[open] .stuck-body").count() == 1)
        page.click(".complete-btn")
        check("completion message mentions study days this week", "this week" in page.inner_text(".complete-msg"))
        page.click(".complete-btn")

        # ---------------- Review today: due, session, rescheduling
        seed(page, {"checks": {}, "days": [], "plan": None, "review": {
            "05-dax-fundamentals/calculate#0": {"stage": 0, "due": D(0), "seen": D(-1)},
            "05-dax-fundamentals/calculate#1": {"stage": 1, "due": D(-2), "seen": D(-5)},
            "03-power-query/shaping#0": {"stage": 2, "due": D(0), "seen": D(-11)},
            "04-data-modeling/relationships#1": {"stage": 0, "due": D(3), "seen": D(-1)},
            "02-powerbi-basics/get-data#0": {"stage": 4, "done": True, "due": None, "seen": D(-30)}}})
        page.goto(BASE, wait_until="networkidle")
        page.wait_for_selector("[data-review].has-due")
        check("returning learner sees Review today on home", page.is_visible(".home-review [data-review]"))
        check("review shows due count", "3 questions due today" in page.inner_text(".review-status"), page.inner_text(".review-status"))
        counts = page.inner_text(".review-counts")
        check("review shows schedule counts (due, next 7 days, learned)", "Due today\n3" in counts and "Next 7 days\n1" in counts and "Fully learned\n1" in counts, counts.replace("\n", " "))
        axe(page, "review due (light)")
        page.click("[data-review-start]")
        checks_data = page.evaluate("window.PBI_CHECKS")
        answers = []
        for i in range(3):
            frm = page.inner_text(".rv-from")
            key = None
            legend = page.inner_text("#rv-legend")
            for k in ("05-dax-fundamentals/calculate#1", "05-dax-fundamentals/calculate#0", "03-power-query/shaping#0"):
                lid, qi = k.split("#")
                q = checks_data[lid]["q"][int(qi)]
                if re.sub("<[^>]+>", "", q["q"]).strip()[:30] in legend:
                    key = k
                    break
            q = checks_data[key.split("#")[0]]["q"][int(key.split("#")[1])]
            ok = key != "03-power-query/shaping#0"
            choice = q["a"] if ok else next(j for j in range(len(q["o"])) if j != q["a"])
            page.check(f"#rv-{choice}")
            answers.append((key, ok))
            check(f"review question {i + 1} gives instant feedback", page.locator(".rv-card .q-explain:not([hidden])").count() == 1 and "From" in frm)
            if i == 0:
                axe(page, "review question answered")
            page.click("[data-rv-next]")
        check("review finishes with a score", "Review finished: 2 of 3 right" in page.inner_text(".review-status"), page.inner_text(".review-status"))
        check("missed lesson linked for a second look", page.locator('.rv-done a[href$="course/03-power-query/shaping.html"]').count() == 1)
        r = learn(page)["review"]
        check("correct at stage 0 moves to 3 days", r["05-dax-fundamentals/calculate#0"]["stage"] == 1 and r["05-dax-fundamentals/calculate#0"]["due"] == D(3), str(r["05-dax-fundamentals/calculate#0"]))
        check("correct at stage 1 moves to 7 days", r["05-dax-fundamentals/calculate#1"]["stage"] == 2 and r["05-dax-fundamentals/calculate#1"]["due"] == D(7), str(r["05-dax-fundamentals/calculate#1"]))
        check("wrong answer goes back to 1 day", r["03-power-query/shaping#0"]["stage"] == 0 and r["03-power-query/shaping#0"]["due"] == D(1), str(r["03-power-query/shaping#0"]))
        axe(page, "review finished")
        seed(page, {"checks": {}, "days": [], "plan": None, "review": {"a/b#0": {"stage": 0, "due": D(0)}, "05-dax-fundamentals/calculate#0": {"stage": 3, "due": D(0), "seen": D(-25)}}})
        page.reload(wait_until="networkidle")
        page.wait_for_selector("[data-review-start]")
        page.click("[data-review-start]")
        q = checks_data["05-dax-fundamentals/calculate"]["q"][0]
        page.check(f"#rv-{q['a']}")
        check("correct at 14-day stage marks the question learned", learn(page)["review"]["05-dax-fundamentals/calculate#0"].get("done") is True)
        check("unknown review keys are ignored safely", page.locator(".rv-card").count() == 1)

        # nothing due / empty states on the curriculum page
        seed(page, {"checks": {}, "days": [], "plan": None, "review": {"05-dax-fundamentals/calculate#0": {"stage": 1, "due": D(3), "seen": D(-1)}}})
        page.goto(BASE + "course/", wait_until="networkidle")
        page.wait_for_function("document.querySelector('.review-status').textContent.indexOf('Loading') === -1")
        check("nothing-due state names the next review", "Nothing due today" in page.inner_text(".review-status") and "Next review" in page.inner_text(".review-body"))
        page.evaluate("localStorage.removeItem('pbi-learn-v1')")
        page.reload(wait_until="networkidle")
        page.wait_for_function("document.querySelector('.review-status').textContent.indexOf('Loading') === -1")
        check("empty state explains how review works", "Nothing to review yet" in page.inner_text(".review-status") and "1, 3, 7 and 14 days" in page.inner_text(".review-body"))
        axe(page, "review empty state")

        # error state: block the questions file, then retry
        e_ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        ep = e_ctx.new_page()
        watch(ep, allow=("checks-data.js", "Failed to load resource", "ERR_FAILED"))
        blocked = {"on": True}
        ep.route("**/checks-data.js", lambda route: route.abort() if blocked["on"] else route.continue_())
        ep.goto(BASE + "course/", wait_until="networkidle")
        ep.wait_for_selector("[data-review].is-error")
        check("error state when review questions cannot load", "could not load" in ep.inner_text(".review-status") and ep.locator("[data-review-retry]").count() == 1)
        axe(ep, "review error state")
        blocked["on"] = False
        ep.click("[data-review-retry]")
        ep.wait_for_function("document.querySelector('.review-status').textContent.indexOf('Nothing to review') !== -1")
        check("retry recovers from the error state", ep.locator("[data-review].is-error").count() == 0)
        e_ctx.close()

        # ---------------- self-assessment (new learner)
        n_ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        np_ = n_ctx.new_page()
        watch(np_)
        np_.goto(BASE, wait_until="networkidle")
        check("new learner sees the starting-point check", np_.is_visible(".hero-onboard [data-onboard]") and not np_.is_visible(".hero-progress"))
        check("Review today hidden for a brand-new learner", not np_.is_visible(".home-review"))
        np_.click(".hero-onboard .ob-form button[type=submit]")
        err = np_.inner_text(".hero-onboard .ob-error")
        check("empty submit lists the unanswered questions", "1, 2, 3, 4, 5" in err, err)
        axe(np_, "self-assessment validation error")
        for key, val in (("excel", 2), ("pbi", 1), ("dax", 0), ("goal", 1), ("hours", 1)):
            np_.locator(f'.hero-onboard input[name="ob-home-{key}"][value="{val}"]').check(force=True)
        np_.click(".hero-onboard .ob-form button[type=submit]")
        head = np_.inner_text(".hero-onboard .ob-head")
        check("recommends module 3 for someone who built reports but is new to DAX", head.startswith("Start with module 3"), head)
        check("result shows weekly pace and duration", "8 hours over 4 days" in np_.inner_text(".hero-onboard .ob-plan") and "week" in np_.inner_text(".hero-onboard .ob-plan"))
        check("result focuses for screen readers", np_.evaluate("document.activeElement.classList.contains('ob-result')"))
        plan = learn(np_).get("plan") or {}
        check("plan saved", plan.get("start") == 3 and plan.get("days") == 4)
        axe(np_, "self-assessment result")
        np_.click(".hero-onboard [data-ob-edit]")
        check("change answers keeps previous choices", np_.locator('.hero-onboard input[name="ob-home-pbi"][value="1"]:checked').count() == 1)
        np_.reload(wait_until="networkidle")
        check("after a plan, home shows the progress report", np_.is_visible(".hero-progress") and not np_.is_visible(".hero-onboard"))
        check("progress report shows the plan", "Start with module 3" in np_.inner_text("[data-plan-summary]"))
        np_.click("[data-onboard-reopen]")
        check("Change my plan reopens the check", np_.is_visible(".hero-onboard .ob-form"))
        # other recommendations
        recs = np_.evaluate("""() => [
            window.PBILearn.plan({excel:0,pbi:0,dax:0,goal:0,hours:0}).start,
            window.PBILearn.plan({excel:2,pbi:2,dax:1,goal:0,hours:2}).start,
            window.PBILearn.plan({excel:2,pbi:2,dax:2,goal:1,hours:1}).start,
            window.PBILearn.plan({excel:0,pbi:0,dax:0,goal:0,hours:0}).weeks > window.PBILearn.plan({excel:0,pbi:0,dax:0,goal:0,hours:2}).weeks ]""")
        check("recommendation rules: beginner 0, DAX basics 4, advanced 6; more hours means fewer weeks", recs == [0, 4, 6, True], str(recs))
        np_.goto(BASE + "course/00-orientation/", wait_until="networkidle")
        check("module 0 page shows the same check with the saved result", np_.is_visible(".module-onboard .ob-result") and "module 3" in np_.inner_text(".module-onboard .ob-head"))
        axe(np_, "module 0 self-assessment")

        # ---------------- study days strip
        np_.evaluate("""() => { const s = JSON.parse(localStorage.getItem('pbi-learn-v1')); s.days = [new Date().toISOString().slice(0,10)]; localStorage.setItem('pbi-learn-v1', JSON.stringify(s)); }""")
        np_.goto(BASE, wait_until="networkidle")
        np_.evaluate("window.PBILearn.markDay()")
        check("study-days strip marks today", np_.locator(".wk-day.is-on.is-today").count() == 1)
        note = np_.inner_text("[data-week-note]")
        check("weekly note compares with the plan, no streak or guilt wording", "planned study days" in note and "streak" not in note.lower() and "lose" not in note.lower(), note)
        check("strip has a text alternative", "Studied this week on" in np_.get_attribute(".week", "aria-label"))
        axe(np_, "home returning learner (light)")
        np_.evaluate("localStorage.setItem('pbi-theme','dark')")
        np_.reload(wait_until="networkidle")
        axe(np_, "home returning learner (dark)")
        np_.goto(lesson, wait_until="networkidle")
        d2 = json.loads(np_.inner_text(".checks-data"))
        np_.check(f"#ck-0-{d2[0]['a']}")
        np_.check(f"#ck-1-{next(i for i in range(4) if i != d2[1]['a'])}")
        axe(np_, "lesson checks answered (dark)")
        np_.evaluate("localStorage.setItem('pbi-theme','light')")
        n_ctx.close()

        # ---------------- interleaved module quiz
        page.goto(BASE + "course/05-dax-fundamentals/quiz.html", wait_until="networkidle")
        shown = page.evaluate("window.PBIQuiz.questions")
        own = [q for q in shown if q["own"]]
        mixed = [q for q in shown if not q["own"]]
        check("module quiz mixes in 3 questions from earlier modules", len(mixed) == 3 and page.locator(".q-card.is-mixed .q-tag").count() == 3)
        check("mixed questions come from different earlier modules", len({q["from"] for q in mixed}) == 3, str([q["from"] for q in mixed]))
        for qi, q in enumerate(shown):
            choice = q["answer"] if q["own"] else [next(i for i in range(len(q["options"])) if i not in q["answer"])]
            for a in choice:
                page.check(f"#m-q{qi}-o{a}")
        page.click("#quiz-submit")
        res = page.inner_text("#quiz-result")
        check("mixed questions do not change the module score", "100%" in page.inner_text("#quiz-result .score") and "0 of 3 right" in res, res[:120])
        check("missed mixed questions link back to their module", page.locator(".q-revisit a").count() == 3)
        first_order = [q["q"] for q in own]
        page.click("#quiz-retry")
        second_order = [q["q"] for q in page.evaluate("window.PBIQuiz.questions") if q["own"]]
        check("retake shows questions in a new order", sorted(first_order) == sorted(second_order) and first_order != second_order)
        axe(page, "interleaved quiz")

        # ---------------- exam: focus mode and revise links
        page.goto(BASE + "exam/", wait_until="networkidle")
        page.click("#exam-start")
        check("exam hides the page extras while running", not page.is_visible("#exam ~ h2"))
        page.click("#exam-finish")
        page.click("#exam-confirm-yes")
        check("failed exam lists modules to revise per skill area", page.locator(".domain-table td a").count() >= 4)
        check("extras return after the exam", page.is_visible("#exam ~ h2"))

        # ---------------- reduced motion
        rm = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        rp = rm.new_page()
        watch(rp)
        rp.goto(lesson, wait_until="networkidle")
        dd = json.loads(rp.inner_text(".checks-data"))
        rp.check(f"#ck-0-{dd[0]['a']}")
        anim = rp.evaluate("getComputedStyle(document.querySelector('.check .q-explain')).animationName")
        check("reduced motion swaps slide-in for a plain fade", anim == "fade", anim)
        press = rp.evaluate("""() => { const b = document.querySelector('.complete-btn'); return getComputedStyle(b).transitionProperty; }""")
        check("feedback colour still transitions under reduced motion", "background-color" in press, press)
        rm.close()

        # ---------------- reset clears learning data
        page.goto(BASE + "course/", wait_until="networkidle")
        seed(page, {"checks": {"x": {"0": 1}}, "review": {"05-dax-fundamentals/calculate#0": {"stage": 0, "due": D(0)}}, "days": [D(0)], "plan": None})
        page.click("#reset-progress")
        page.click("#reset-yes")
        check("reset clears checks, reviews and plan", page.evaluate("localStorage.getItem('pbi-learn-v1')") is None)

        # ---------------- mobile layout of the new parts
        m = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        mp = m.new_page()
        watch(mp)
        mp.goto(BASE, wait_until="networkidle")
        check("self-assessment fits a 390px screen", mp.evaluate("document.documentElement.scrollWidth") <= 391)
        h = mp.evaluate("Math.min(...[...document.querySelectorAll('.seg span')].map(e => e.getBoundingClientRect().height))")
        check("self-assessment choices are at least 44px tall", h >= 44, str(h))
        mp.goto(lesson, wait_until="networkidle")
        check("lesson with checks has no horizontal overflow at 390px", mp.evaluate("document.documentElement.scrollWidth") <= 391)
        axe(mp, "lesson on mobile")
        m.close()
        browser.close()

    check("no console errors or warnings", not console_problems, "; ".join(console_problems[:5]))
    failed = [r for r in results if not r["ok"]]
    print(json.dumps({"checks": len(results), "passed": len(results) - len(failed), "failed": len(failed)}))
    out = os.environ.get("LEARNING_OUT")
    if out:
        with open(out, "w") as f:
            json.dump({"results": results, "console": console_problems}, f, indent=1)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    run()
