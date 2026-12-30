@module 00-orientation
title: Orientation: the job, the path and your setup
short: Orientation
summary: What a data analyst really does, the roadmap from beginner to hired, how this course works, and getting Power BI running on Windows or a Mac.
outcomes: Describe the day-to-day work of a Power BI data analyst and how it differs from related roles | Plan your own route through the course and the PL-300 exam | Install Power BI Desktop (or choose a Mac option) and download every sample dataset
@lesson what-analysts-do | What a data analyst actually does | 14
summary: The real work behind the dashboards: questions, data, models, measures and conversations with people who make decisions.

A data analyst turns raw data into decisions. The dashboard is the visible part, but most of the job happens before and after it: understanding what a manager actually needs to know, finding and cleaning the data, building a model that answers the question correctly, and explaining the answer so someone acts on it.

## A typical week

Here is what a week looks like for a Power BI analyst at a mid-sized retailer. The details change by company, but the shape is very common.

| Day | What happens | Skills used |
|---|---|---|
| Monday | Sales head asks why the South region missed target last month | Requirements, questioning |
| Monday | Pull orders, targets and returns; find that returns doubled in two cities | Power Query, SQL |
| Tuesday | Add a returns table to the semantic model, write *Net Sales* and *Return Rate* measures | Data modeling, DAX |
| Wednesday | Add a drill-through page from region to city to product | Report design |
| Thursday | Publish, update the workspace app, check scheduled refresh | Power BI Service |
| Friday | Ten-minute walkthrough with the sales head; agree on an action | Storytelling |

Notice that only one day is mainly about visuals. Employers hire analysts who can get from a vague question to a trustworthy number.

## The analytics workflow

Almost every piece of work follows the same loop:

1. **Ask.** Clarify the business question, who will use the answer, and what decision it supports.
2. **Acquire.** Connect to the sources: databases, Excel files, SharePoint lists, APIs, Fabric lakehouses.
3. **Prepare.** Clean and shape the data in Power Query so it is reliable and in the right structure.
4. **Model.** Arrange tables into a star schema with correct relationships and a date table.
5. **Calculate.** Write DAX measures that answer the question in every context.
6. **Visualize.** Design report pages that make the answer obvious.
7. **Share and maintain.** Publish, secure, refresh and support the content.

This course follows the same order, so by the end you will have practised every step.

## Analyst, BI developer, data engineer: what is the difference?

Job titles overlap, so read the job description rather than the title.

- **Data analyst / business analyst**: focuses on questions and answers. Uses Power BI, Excel and SQL. Talks to stakeholders a lot.
- **Power BI developer / BI developer**: focuses on building and maintaining semantic models and reports at scale. Deeper DAX, performance tuning, deployment and security.
- **Analytics engineer**: builds clean, tested data models upstream (often in SQL, dbt or Fabric) that analysts consume.
- **Data engineer**: builds pipelines that move and transform large volumes of data. Python, Spark, SQL, orchestration.
- **Data scientist**: builds statistical and machine learning models to predict or explain.

This course prepares you for the first two roles, with enough SQL and Fabric knowledge to work comfortably with the others.

:::tip What hiring managers look for
In interviews for analyst roles, three things come up again and again: can you write correct DAX (especially `CALCULATE` and time intelligence), can you design a sensible model, and can you explain a finding to a non-technical person. A portfolio that shows all three beats a long list of certificates.
:::

## Exercise

+++ Try it: rewrite a vague request
A manager says: "Can you make me a dashboard of our sales?" Write three clarifying questions you would ask before opening Power BI.

**One good answer:**

1. What decision will you make with it? (For example, which regions to visit, which products to discount.)
2. Which measures matter most: revenue, margin, units, growth versus last year, or versus target?
3. How often will you look at it, and at what level of detail: daily by store, or monthly by region?

The answers decide the grain of the data, the measures, the refresh schedule and the page layout.
+++

@lesson career-roadmap | The roadmap from beginner to hired | 12
summary: A realistic sequence of skills, milestones and proof points, with time estimates for people starting from zero.

You do not need a computer science degree to become a Power BI analyst. You need a structured path, regular practice and visible proof of your skills. Here is the roadmap this course follows.

<figure class="diagram">
<svg viewBox="0 0 760 210" role="img" aria-labelledby="roadmap-t roadmap-d">
<title id="roadmap-t">Career roadmap in five stages</title>
<desc id="roadmap-d">Foundations, Core Power BI, Advanced, Proof, Job search, with typical weeks for each stage.</desc>
<line class="d-line" x1="40" y1="70" x2="720" y2="70"/>
<g><circle cx="60" cy="70" r="14" class="d-accent"/><text x="60" y="110" text-anchor="middle" class="d-title">Foundations</text><text x="60" y="130" text-anchor="middle" class="d-small">Weeks 1–2</text><text x="60" y="148" text-anchor="middle" class="d-small">Data, Excel, stats</text></g>
<g><circle cx="220" cy="70" r="14" class="d-accent"/><text x="220" y="110" text-anchor="middle" class="d-title">Core Power BI</text><text x="220" y="130" text-anchor="middle" class="d-small">Weeks 3–6</text><text x="220" y="148" text-anchor="middle" class="d-small">Power Query, model, DAX</text></g>
<g><circle cx="380" cy="70" r="14" class="d-accent"/><text x="380" y="110" text-anchor="middle" class="d-title">Advanced</text><text x="380" y="130" text-anchor="middle" class="d-small">Weeks 7–9</text><text x="380" y="148" text-anchor="middle" class="d-small">Time intelligence, Service, SQL</text></g>
<g><circle cx="540" cy="70" r="14" class="d-accent"/><text x="540" y="110" text-anchor="middle" class="d-title">Proof</text><text x="540" y="130" text-anchor="middle" class="d-small">Weeks 9–11</text><text x="540" y="148" text-anchor="middle" class="d-small">Projects, PL-300</text></g>
<g><circle cx="700" cy="70" r="14" class="d-accent"/><text x="700" y="110" text-anchor="middle" class="d-title">Job search</text><text x="700" y="130" text-anchor="middle" class="d-small">Week 12 onward</text><text x="700" y="148" text-anchor="middle" class="d-small">Resume, interviews</text></g>
</svg>
<figcaption>Roughly 12 weeks at 8–10 hours a week. Faster if you study full time, slower if you are working.</figcaption>
</figure>

## Stage 1: Foundations

Learn how data is structured, what tidy data and a star schema look like, and enough statistics to describe data honestly. If you already use Excel pivot tables and lookups daily, skim module 1 and take its quiz.

## Stage 2: Core Power BI

This is the heart of the course: Power Query for preparing data, data modeling, and DAX. Expect DAX to feel strange at first. The concept of *filter context* is the single biggest hurdle, and you will meet it repeatedly until it clicks.

## Stage 3: Advanced skills

Time intelligence, calculation groups, performance tuning, the Power BI Service, security and Microsoft Fabric. Add SQL here: nearly every analyst job description asks for it.

## Stage 4: Proof

Build at least three of the portfolio projects, publish them to GitHub with screenshots and a README, and sit the PL-300 exam. The certification is not required for every job, but it helps you pass resume filters, especially for your first role.

## Stage 5: Job search

Tailor your resume, optimise LinkedIn, practise the interview questions and a case study, and apply consistently. Module 11 covers this in detail.

:::note Already working with data?
If you use Excel or SQL at work, you can move faster: do modules 0, 2 and 3 quickly, spend most of your time on modules 4 to 8, and start a portfolio project early. Moving internally into an analyst role is often the quickest route.
:::

## Milestones to track

- You can build a star schema model from three or four raw CSV files without help.
- You can explain filter context and context transition in your own words.
- You can write year-to-date, prior-year and rolling-average measures from memory.
- You have published a report, set up scheduled refresh and row-level security.
- You have three portfolio projects on GitHub and a passing mock exam score.

@lesson how-to-use | How to use this course | 8
summary: Lessons, exercises, quizzes, projects, progress tracking and the certificate, and how to get the most from each.

## The building blocks

- **Lessons** follow the same order every time, so you always know where you are:
  1. *Why it matters on the job* and *By the end you can*: the reason to learn it and what to check yourself against.
  2. The explanation, with **worked examples** you repeat in Power BI.
  3. A **common mistake** box: the error most beginners make, and how to avoid it.
  4. In technical lessons, **Your turn: finish it**: a worked example with a few parts left blank for you to fill.
  5. **Exercises**, with the solution hidden behind a toggle: try first, then check.
  6. **Check yourself**: two or three quick questions, answered from memory, with instant feedback.
  7. **Stuck?**: a hint for that lesson and where to ask for help.
- **Review today** (on the home page and the curriculum page) brings back the quick-check questions you answered, 1, 3, 7 and 14 days later. Getting a review wrong simply brings that question back sooner. A few minutes of review a day does more for your memory than rereading a whole lesson.
- **Module quizzes** have about eight questions each, with an explanation for every answer. They also mix in three questions from earlier modules, so you keep practising older topics; those are shown separately and do not count towards the score. Score 70% or more to pass. Retake them as often as you like; your best score is kept and the questions come in a new order.
- **Portfolio projects** are end-to-end builds with downloadable data. Do them alongside the modules, as each project page lists the modules it needs.
- **The mock exam** has PL-300 style questions on a 100-minute timer.
- **Reference pages** include a searchable DAX cheat sheet, a Power Query M cheat sheet, keyboard shortcuts, a glossary and a 12-week study plan.

## Find your starting point

Not everyone needs to start at module 0. The **Find your starting point** check on the home page (and on the [module 0 page](@/course/00-orientation/)) asks five questions about your Excel, Power BI and DAX experience, your goal and your weekly time. It suggests a first module, a weekly pace and roughly how many weeks the lessons will take. You can change your answers at any time.

## Progress tracking

Press **Mark lesson complete** at the bottom of each lesson. The home page also shows which days you studied this week; any lesson, quick check, quiz or review counts. There is no streak to lose: a quiet week is fine, and the next study day counts just the same. Your progress, quiz scores, exam scores, review schedule and plan are saved in your browser's local storage, which means:

- Nothing is sent to a server, and there is no account to create.
- Progress stays on the device and browser you used. Clearing browser data erases it.
- The home page and the course contents show progress per module and overall, and the *Resume* button takes you back to the last page you opened.

## The certificate

When every module is complete (all lessons marked done and the quiz passed) and you have scored 70% or more on the mock exam, the [certificate page](@/certificate/) lets you generate a certificate with your name, download it as an image, or print it to PDF.

## How to study

1. Keep Power BI Desktop open next to the lesson and repeat every step.
2. Type DAX and M code yourself rather than pasting it. Use the copy button only for long code.
3. Do the exercises before opening the solution, even if you only get halfway.
4. After each module, explain its main idea out loud in two minutes, as if to a colleague. If you cannot, reread that lesson.
5. Use the search box (press <kbd>/</kbd> on a desktop keyboard) to jump to any function or topic.

@lesson setup | Set up Power BI on Windows or a Mac | 18
summary: Install Power BI Desktop, understand the free and paid options, and choose a route if you use a Mac.

## What you need

| Tool | Cost | Needed for |
|---|---|---|
| Power BI Desktop | Free | Building models and reports: most of this course |
| Power BI Service (app.powerbi.com) | Free account; Pro or a Fabric capacity to share | Publishing, sharing, refresh, security (module 8) |
| A text editor (VS Code is a good choice) | Free | Editing theme JSON, PBIP files, SQL |
| DAX Studio, Tabular Editor 2 | Free | Performance and advanced modeling (module 6) |

## Install Power BI Desktop on Windows

Power BI Desktop runs on Windows 10 and Windows 11. There are two ways to install it:

1. **Microsoft Store (recommended).** Search for *Power BI Desktop* in the Microsoft Store app and select **Get**. It updates automatically every month.
2. **Direct download.** Download the installer from the Microsoft Download Center. Use this if your organisation blocks the Store, and remember to update manually.

After installing, open Power BI Desktop. You can close the sign-in prompt: you do not need an account to build reports locally.

:::tip Keep it current
Power BI Desktop gets a new release almost every month, and features such as the DAX query view and visual calculations arrived through these updates. The Store version keeps you current, which matters when you follow tutorials and the exam.
:::

## Using a Mac

There is no Power BI Desktop for macOS. You have three realistic options:

- **Run Windows in a virtual machine.** Parallels Desktop (paid) runs Windows 11 on Apple silicon Macs, and many analysts use Power BI Desktop this way. Give the virtual machine at least 8 GB of memory. Check Microsoft's current documentation for its official support position on Arm-based Windows.
- **Use a Windows PC in the cloud.** Windows 365 or Azure Virtual Desktop give you a Windows desktop in the browser, usually through an employer.
- **Work in the browser.** In the Power BI Service you can create reports from a semantic model, and in many tenants you can edit semantic models on the web. With a Microsoft Fabric trial or capacity you also get Power Query Online through Dataflows Gen2. This covers a lot of the course, but not everything, and the PL-300 exam assumes Desktop.

## Signing up for the Power BI Service

The Power BI Service needs a work or school email address. Personal addresses such as Gmail or Outlook.com are not accepted for sign-up. Options for learners:

- Use your employer's or university's Microsoft account, if allowed.
- Start a Microsoft Fabric free trial from inside the Service once you have an eligible account. It gives you capacity features for a limited period.
- If you have no eligible account, you can still complete everything except module 8's hands-on steps; read those lessons and practise the Desktop parts.

## Licences in one minute

- **Free**: build in Desktop; in the Service, use *My workspace* only. You cannot share content with others.
- **Pro**: per user. Publish to shared workspaces, share and collaborate. Everyone who views shared content also needs Pro, unless the content is in a capacity.
- **Premium Per User (PPU)**: per user, adds capacity features such as larger models, more refreshes and deployment pipelines.
- **Fabric capacity (F SKUs)**: bought per organisation. Content in an F64 or larger capacity can be viewed by users with free licences. Fabric workloads such as lakehouses and Direct Lake run on capacity.

Prices change, so check Microsoft's pricing page before quoting numbers in an interview.

## Exercise

+++ Check your install
Open Power BI Desktop, go to **File > Options and settings > Options > Preview features**, and look at what is listed. Then go to **Help > About** and note your version number. Why does it matter which version you have when following a tutorial?

**Answer:** menus, preview features and defaults change between releases. If a step in a tutorial does not match your screen, compare versions first. A preview feature might need to be switched on, or the option might have moved.
+++

@lesson sample-datasets | The sample datasets | 10
summary: Download the course data, understand how it was generated and which project uses which files.

Every project in this course uses realistic, synthetic data generated by a script with fixed random seeds. That means the numbers in each guide match the numbers you will see, and you can regenerate the files yourself.

## The datasets

| Dataset | Files | Used in |
|---|---|---|
| Retail sales (India, INR) | `sales_orders`, `sales_products`, `sales_customers`, `sales_stores`, `sales_targets` | Modules 2–7, [Sales Performance project](@/projects/sales-performance.html) |
| HR attrition | `hr_employees`, `hr_departments` | [HR Attrition project](@/projects/hr-attrition.html) |
| Finance (USD) | `fin_gl_transactions`, `fin_accounts`, `fin_cost_centers`, `fin_budget` | [Financial P&L project](@/projects/financial-pnl.html) |
| E-commerce (USD) | `ecom_orders`, `ecom_order_items`, `ecom_customers`, `ecom_products` | [Customer Analytics project](@/projects/ecommerce-rfm.html) |
| Supply chain | `sc_purchase_orders`, `sc_inventory_snapshots`, `sc_demand`, `sc_products`, `sc_suppliers`, `sc_warehouses` | [Supply Chain project](@/projects/supply-chain.html) |
| Contact centre | `cc_calls`, `cc_agents` | [Call Center project](@/projects/call-center.html) |
| Capstone extras | `cap_returns`, `cap_marketing_spend` plus the sales files | [Capstone](@/projects/capstone-retail-360.html) |

You can download each file from its project page, or see them all on the [projects overview](@/projects/). All files are UTF-8 CSV with a header row and ISO dates (`2025-03-31`), which Power BI reads reliably in any locale.

## Make a working folder

Create a folder such as `C:\PowerBI-Course\data` and save all the CSVs there. Keeping one folder makes it easy to use a folder path *parameter* later (module 3), so your reports keep working if you move the files.

:::warning Synthetic data, real patterns
The data contains no real people or companies. It does contain realistic patterns that you will discover in the projects, such as festive-season sales peaks, higher attrition among people working overtime, and late deliveries from a few suppliers. Finding those patterns is the point.
:::

## Microsoft's own samples

Power BI Desktop also offers built-in sample data. On the start screen, choose **Learn with sample data** (or **Try a sample semantic model**) to load the Financials sample, which is useful for quick experiments. The Microsoft Learn page on [sample datasets for Power BI](https://learn.microsoft.com/en-us/power-bi/create-reports/sample-datasets) lists more.

@quiz
Q: Which step of the analytics workflow usually takes the most time on real projects?
- Choosing chart colours
* Acquiring and preparing data so it is reliable
- Publishing to the Power BI Service
- Writing the final presentation
E: Surveys of analysts consistently show that finding, cleaning and shaping data takes the largest share of time. That is why Power Query and modeling get so much attention in this course and on the PL-300.

Q: A manager asks for "a sales dashboard". What should you do first?
- Build a quick draft with every available chart
- Ask IT for database access
* Clarify the decision it supports, the key measures and the level of detail needed
- Download a template from the internet
E: Requirements come first. The decision, measures and grain determine which data you need, how to model it and how to design the pages.

Q: Which role focuses mainly on building pipelines that move and transform large volumes of data?
- Data analyst
- Power BI developer
* Data engineer
- Business analyst
E: Data engineers build and run pipelines. Analysts and BI developers consume the prepared data to model, calculate and visualize.

Q: On which operating systems does Power BI Desktop run natively?
* Windows 10 and Windows 11
- Windows and macOS
- macOS and Linux
- Any operating system through the browser
E: Power BI Desktop is a Windows application. Mac users run it in a virtual machine or a cloud PC, or use the browser-based authoring in the Power BI Service.

Q: Why is installing Power BI Desktop from the Microsoft Store generally recommended?
- It includes extra visuals not available otherwise
* It updates automatically, keeping you on the current monthly release
- It is the only version that can publish to the Service
- It does not need Windows
E: The Store version updates itself. The download-centre version works the same way but has to be updated manually.

Q: Which licence lets you share content in a shared workspace with colleagues who also have the same licence?
- Free
* Pro
- No licence is needed in Desktop
- A Microsoft 365 personal subscription
E: Pro (or PPU) is required to publish to shared workspaces and share content. Free users can only use My workspace, unless content sits in a large enough capacity.

Q: Why does the course data use ISO dates such as 2025-03-31?
- Power BI can only read ISO dates
* They are unambiguous, so Power BI parses them correctly regardless of locale
- They take less storage
- They are required for relationships
E: A date like 03/04/2025 means different things in different locales. ISO format avoids that ambiguity.

Q: Where is your course progress stored?
- On a course server, tied to your email
* In your browser's local storage on the device you used
- In your Power BI Service account
- In a cookie shared across all browsers
E: Progress is stored locally in your browser. Nothing is sent to a server, and clearing site data resets it.
