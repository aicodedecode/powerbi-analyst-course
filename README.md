# Power BI Analyst Course

A free, self-paced course that takes a learner from absolute beginner to job-ready Power BI / data analyst, at PL-300 level and beyond.

**Live site:** https://aicodedecode.github.io/powerbi-analyst-course/

![Course home page](assets/img/og-image.png)

## What is inside

| | |
|---|---|
| Modules | 12 (orientation → job readiness) |
| Lessons | 80, each with a job-relevance hook, learning objectives, worked examples, a common-mistake box, exercises with hidden solutions, 2 to 3 self-check questions and a "Stuck?" help box; technical lessons add a faded example to complete |
| Self-check questions | 163, with instant feedback, brought back by the Review today panel after 1, 3, 7 and 14 days |
| Module quizzes | 105 questions with explanations (pass mark 70%), shuffled per attempt, plus 3 interleaved questions from earlier modules |
| PL-300 mock exam | 59 questions, 100-minute timer, flagging, resume, review and score by skill area |
| Portfolio projects | 7 end-to-end projects with deterministic sample datasets, DAX, model diagrams, dashboard mock-ups and README templates |
| Interview questions | 115 with model answers (Power BI, Power Query, modeling, DAX, Service, SQL, scenario, behavioural) |
| Reference | Searchable DAX (131 functions) and M (78 functions) cheat sheets, glossary (109 terms), keyboard shortcuts, verified Microsoft Learn links, 12-week study plan |
| Certificate | Printable / downloadable certificate generated in the browser after all modules and the mock exam are passed |

Curriculum: 0 Orientation · 1 Data and Excel foundations · 2 Power BI basics · 3 Power Query and M · 4 Data modeling · 5 DAX fundamentals · 6 Advanced DAX · 7 Visualization and storytelling · 8 Power BI Service and Microsoft Fabric · 9 Advanced topics (Copilot, paginated reports, storage modes, SQL) · 10 PL-300 exam prep · 11 Job readiness.

Projects: Sales Performance · HR Attrition · Financial P&L and Budget Variance · E-commerce RFM · Supply Chain and Inventory · Contact Centre Operations · Capstone: Retail 360.

## Features

- Pure static HTML, CSS and vanilla JavaScript: no build step to run, no external runtime dependencies (the font and chart renderer are self-hosted).
- Progress tracking in `localStorage`: mark lessons complete, per-module and overall progress bars, resume where you left off.
- Learning layer (`assets/js/learn.js`): lesson self-checks, spaced review (Review today, 1/3/7/14-day schedule), a five-question "Find your starting point" self-assessment that recommends a first module and weekly pace, and a study-days strip without streak or guilt mechanics.
- Client-side search across every lesson, project, interview question and reference page (press `/`).
- DAX, M, SQL, Python, JSON and TMDL syntax highlighting (generated at build time) and copy buttons on code blocks.
- Light and dark themes, responsive from 320 px, keyboard accessible, skip link, WCAG 2.1 AA checked with axe-core.
- All internal links are relative, so the site works under `/powerbi-analyst-course/` on GitHub Pages.

## Repository structure

```text
index.html, 404.html, search.html, sitemap.xml, robots.txt, .nojekyll, favicon.ico
course/<module>/            module overview, lessons and quiz pages
projects/                   project guides
exam/                       PL-300 mock exam
certificate/                certificate page
reference/                  cheat sheets, glossary, shortcuts, resources, study plan
data/                       sample datasets (CSV)
assets/css, js, fonts, img  styles (_fonts.css + _main.css, built into site.css), scripts, self-hosted fonts (Source Sans 3, Fraunces, JetBrains Mono), icons
tools/                      generators: gen_data.py (datasets), build.py (HTML), make_icons.py
tools/content/              Markdown sources for every module, project and reference page
tests/                      quality gate (Playwright, axe-core, Nu HTML Checker, link checks)
```

## Run it locally

Any static server works. To mimic GitHub Pages (site under `/powerbi-analyst-course/`, real 404s):

```bash
python tests/serve.py 8765
# open http://127.0.0.1:8765/powerbi-analyst-course/
```

## Edit the content

The HTML is generated from Markdown in `tools/content/`. After editing:

```bash
pip install markdown
python tools/gen_data.py   # only if you change the datasets (deterministic seeds)
python tools/build.py      # regenerates all pages, search index and sitemap; fails on broken links
```

Each module also has a learning file, `tools/content/learning/mNN.txt`: per lesson (`@@ slug`) a `why:` hook, `goals:` (separated by `|`), a `hint:`, an optional `mistake: Title :: text`, an optional `faded:` example with `___` blanks and an `answer:`, then 2 or 3 self-check questions in the quiz format. The build fails if a lesson has no learning data.

Lesson files use a small format: `@module`, `@lesson slug | Title | minutes`, `:::tip` / `:::warning` / `:::mistake` / `:::exam` callouts, `+++ Show solution … +++` for hidden solutions, and `@/` for links relative to the site root. Quizzes use `Q:`, `* correct`, `- wrong`, `E: explanation`.

## Tests

```bash
pip install -r tests/requirements.txt
python -m playwright install --with-deps chromium
bash tests/run_all.sh                                                  # local
bash tests/run_all.sh https://aicodedecode.github.io/powerbi-analyst-course/   # live site
```

| Script | Checks |
|---|---|
| `tests/crawl.py` | Crawls every page from the home page; HTTP 200 for every internal link and asset; zero console errors/warnings and failed requests; title, meta description and one `h1` per page; no horizontal overflow at 390 px and 1440 px |
| `tests/a11y.py` | axe-core (vendored) on every page in light and dark themes; fails on serious or critical violations |
| `tests/interactions.py` | Theme toggle, search, progress tracking, resume, quizzes, mock exam, certificate, copy buttons, mobile menu and course drawer, filters, charts, 404 page, axe on dynamic states |
| `tests/learning.py` | Lesson brief, faded example order, self-checks (feedback, saving, restore, retry, scheduling), Review today (empty, nothing due, due, session, 1/3/7/14 rescheduling, load error and retry), self-assessment (validation, recommendations, plan, returning view), study days, interleaved quizzes, exam revise links, reduced motion, reset; axe (all impacts) on every new state in light and dark |
| `tests/validate_html.py` | Nu HTML Checker (if Java and `vnu.jar` are available) plus strict HTML parsing, duplicate ids, alt text, empty links and fragment targets |
| `tests/check_code.py` | Every DAX, M, SQL, JSON and Python example: balanced brackets, closed strings, no smart quotes, `let`/`in` pairs, JSON parses, Python compiles |
| `tests/check_external.py` | Every external link returns HTTP 2xx (two community sites that block scripted requests are reported separately) |
| `tests/screenshots.py` | Desktop and mobile screenshots of key pages in light and dark themes |

## Deploy

The site deploys with GitHub Actions (`.github/workflows/pages.yml`). In the repository, set **Settings → Pages → Build and deployment → Source: GitHub Actions** once; every push to `main` then publishes the site. Deploying from the `main` branch root also works, since the site needs no build and includes `.nojekyll`.

## Licence

- Code: [MIT](LICENSE)
- Course content and datasets: [CC BY 4.0](LICENSE-CONTENT.md)

The sample data is synthetic. Power BI and Microsoft Fabric are trademarks of Microsoft; this course is independent and not affiliated with Microsoft.

## Creators

Created by **Harsh Vardhan Singh** (Paytm) and **Abhit Tomar**.

This course is now also part of the combined [Data Analyst Course](https://aicodedecode.github.io/data-analyst-course/) (Excel, SQL, Power BI and career prep in one path).
