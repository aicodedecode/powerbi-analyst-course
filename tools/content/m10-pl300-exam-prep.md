@module 10-pl300-exam-prep
title: PL-300 exam preparation
short: PL-300 prep
summary: What the Microsoft Power BI Data Analyst exam measures, how to book and sit it, a focused revision plan, question-type strategy and worked scenario questions.
outcomes: Map every PL-300 skill area to the lessons that teach it | Book the exam and know what to expect on the day | Use a 2-week revision plan with practice assessments | Answer scenario, case study and multi-select questions methodically
@lesson skills-measured | What PL-300 measures | 16
summary: The four skill areas and their weights as of April 2026, mapped to the lessons in this course.

The exam is **PL-300: Microsoft Power BI Data Analyst**. Passing it earns the **Microsoft Certified: Power BI Data Analyst Associate** certification. The skills outline below follows Microsoft's [official study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/pl-300) (skills measured as of April 20, 2026). Always check the study guide before your exam, as Microsoft updates it periodically.

## Skill areas and weights

| Skill area | Weight | Where it is covered |
|---|---|---|
| Prepare the data | 25–30% | Modules 2 and 3 |
| Model the data | 25–30% | Modules 4, 5 and 6 |
| Visualize and analyze the data | 25–30% | Modules 7 and 9 |
| Manage and secure Power BI | 15–20% | Module 8 |

## Prepare the data

- Get or connect to data: identify and connect to sources or a shared semantic model; change data source settings, credentials and privacy levels; **choose between Direct Lake, DirectQuery and Import**; create and modify parameters. → [Get Data](@/course/02-powerbi-basics/get-data.html), [parameters](@/course/03-power-query/parameters-functions.html), [storage modes](@/course/09-advanced-topics/storage-modes.html)
- Profile and clean: column statistics and properties; inconsistencies, nulls and data quality; import errors. → [profiling](@/course/03-power-query/editor-basics.html), [cleaning](@/course/03-power-query/cleaning.html)
- Transform and load: data types; create and transform columns; group and aggregate; pivot, unpivot and transpose; semi-structured data; fact and dimension tables; reference versus duplicate queries; merge and append; keys for relationships; data loading configuration. → [shaping](@/course/03-power-query/shaping.html), [merge and append](@/course/03-power-query/merge-append.html), [load settings](@/course/03-power-query/query-folding.html)

## Model the data

- Design and implement a model: table and column properties; role-playing dimensions; cardinality and cross-filter direction; a common date table; when to use calculated columns and tables. → [relationships](@/course/04-data-modeling/relationships.html), [properties](@/course/04-data-modeling/model-properties.html), [date table](@/course/04-data-modeling/date-table.html), [role-playing](@/course/04-data-modeling/role-playing.html)
- Create calculations with DAX: single aggregation measures; `CALCULATE`; time intelligence; basic statistical functions; semi-additive measures; quick measures; calculated tables or columns; **calculation groups**. → modules 5 and 6
- Optimize performance: remove unnecessary rows and columns; identify poorly performing measures, relationships and visuals with Performance Analyzer and the DAX query view; reduce granularity. → [model performance](@/course/04-data-modeling/model-performance.html), [performance tuning](@/course/06-advanced-dax/performance-tuning.html)

## Visualize and analyze the data

- Create reports: select and format visuals; **narrative visual with Copilot**; themes; conditional formatting; slicing and filtering; **Copilot to create or suggest a report page**; page configuration; when to use a paginated report; **visual calculations**.
- Enhance usability and storytelling: bookmarks; custom tooltips; interactions; navigation; sorting; sync slicers; selection pane grouping and layering; drill-through; export settings; mobile design; personalization; accessibility; automatic page refresh.
- Identify patterns and trends: Analyze feature; grouping, binning, clustering; AI visuals; reference lines, error bars, forecasting; outliers and anomalies; **Copilot to summarise the semantic model**.

## Manage and secure Power BI

- Workspaces and assets: create and configure a workspace; configure and update an app; publish, import or update items; create dashboards; choose a distribution method; subscriptions and data alerts; promote or certify content; when a gateway is required; scheduled refresh.
- Secure and govern: workspace roles; item-level access; access to semantic models; RLS roles; RLS group membership; sensitivity labels.

## Exam facts

- A score of **700** (on a 1–1,000 scale) is needed to pass. Scores are scaled, not a simple percentage.
- Expect roughly 40–60 questions in about 100 minutes, including multiple choice, multi-select, drag-and-drop ordering, drop-down completion of DAX or M, and case studies. Microsoft does not publish exact numbers, and formats vary.
- The certification is valid for one year; renew for free with an online assessment on Microsoft Learn in the six months before it expires.
- Microsoft's free **Practice Assessment** and the **exam sandbox** (a demo of the exam interface) are linked from the study guide page.

@lesson study-plan-exam | A two-week revision plan | 12
summary: A focused plan for the last two weeks before your exam, after you have completed modules 2 to 9.

Use this once you have worked through the core modules. If you are starting from zero, follow the [12-week study plan](@/reference/study-plan.html) first.

## Week 1: close the gaps

| Day | Focus | Activity |
|---|---|---|
| 1 | Baseline | Take the [mock exam](@/exam/) under timed conditions. Note the score per skill area. |
| 2 | Prepare the data | Redo the Power Query lessons' exercises; rebuild the HR project's queries from scratch |
| 3 | Modeling | Build the sales model from raw CSVs without notes; role-playing dates; Region bridge |
| 4 | DAX core | CALCULATE, filter functions and iterators: write ten measures from memory |
| 5 | DAX advanced | Time intelligence, semi-additive, calculation groups; test in DAX query view |
| 6 | Visualize | Bookmarks, drill-through, tooltips, sync slicers, accessibility settings: build each once |
| 7 | Rest or light review | Flashcards of [glossary](@/reference/glossary.html) terms |

## Week 2: exam conditions

| Day | Focus | Activity |
|---|---|---|
| 8 | Service | Workspaces, roles, apps, gateways, refresh, RLS: read module 8 again and do its exercises |
| 9 | Practice | Microsoft's official Practice Assessment; review every wrong answer against the docs |
| 10 | Weakest area | Whatever scored lowest on days 1 and 9 |
| 11 | Mock exam | Retake the mock exam; aim for 80% or more |
| 12 | Scenarios | Work through the [scenario questions](@/course/10-pl300-exam-prep/practice-scenarios.html) |
| 13 | Light review | Exam tips, cheat sheets, sleep well |
| 14 | Exam | Arrive early or check in online 30 minutes before |

:::tip Hands-on beats reading
The exam rewards people who have clicked through Power BI Desktop and the Service. When a question describes a menu path, you should be able to picture it. Do every exercise in Desktop, not just in your head.
:::

@lesson exam-day | Booking the exam and exam-day strategy | 14
summary: Booking, online versus test centre, question types and a method for answering under time pressure.

## Booking

1. Go to the [PL-300 exam page](https://learn.microsoft.com/en-us/credentials/certifications/exams/pl-300/) and select **Schedule exam**. You need a Microsoft account linked to a certification profile; use a personal email you will keep, not a work address that may disappear.
2. Choose online proctored (from home) or a test centre. Pricing varies by country, and students may be eligible for discounts. Microsoft also runs events and challenges that sometimes offer discounted exams.
3. For online exams, run the system test on the exact computer and network you will use. Work laptops with security software often fail.

## On the day (online)

- A quiet room, clear desk, government ID, webcam and stable internet.
- Check-in opens 30 minutes before. You will photograph the room.
- No notes, second monitors or phone within reach. Do not read questions aloud.

## Question types

- **Single and multiple choice.** Multi-select tells you how many to choose.
- **Drag and drop / ordering.** For example, order Power Query steps or choose which DAX functions complete a measure.
- **Drop-down completion.** Fill gaps in a DAX or M expression.
- **Case studies.** A scenario with tabs (requirements, existing environment, problem statements) and several questions. Read the questions first, then search the case for the relevant details.
- **Yes/No series.** The same scenario with different proposed solutions; you cannot go back after answering.

## Method for each question

1. Read the **last line first** (what is being asked), then the scenario.
2. Underline constraints mentally: *minimise effort*, *without changing the model*, *users must not*, *at the lowest cost*.
3. Eliminate obviously wrong answers (features that do not exist, wrong product).
4. Choose the answer that meets **all** stated requirements with the **least** complexity. Microsoft exams favour built-in features over workarounds.
5. Flag and move on if stuck for more than 90 seconds.

## Time management

With around 100 minutes, aim to finish the first pass with 15 minutes to spare for flagged questions. Case studies can take longer; budget 15–20 minutes for each.

## Common traps

- *Single* versus *both* cross-filter direction: the exam usually prefers single plus a targeted fix.
- RLS: applies only to viewers; test with **View as**.
- Gateways are needed for on-premises sources, not for cloud ones.
- **Edit interactions** versus filters; **sync slicers** versus copying slicers.
- `ALL` versus `ALLSELECTED` versus `ALLEXCEPT`.
- Reference versus duplicate queries.

@lesson practice-scenarios | Worked scenario questions | 22
summary: Exam-style scenarios with full reasoning, so you learn how to think, not just what to answer.

Try each scenario before opening the explanation.

## Scenario 1: the slicer that shows everything

A report has a product slicer and a region slicer. Users want the product slicer to list only products sold in the selected region. Relationships are single direction from Product and Store to Sales. What is the simplest solution that does not change the model?

+++ Show the answer
Add a **visual-level filter** to the product slicer: `[Total Sales]` *is not blank*. The slicer is then filtered by the measure, which respects the region selection. Changing the relationship to bidirectional also works but affects the whole model, which the requirement rules out.
+++

## Scenario 2: refresh without a gateway

A semantic model imports an Excel file from a user's laptop (`C:\Reports\budget.xlsx`) and needs daily refresh in the Service. The company wants no gateway. What should you do?

+++ Show the answer
Move the file to **SharePoint Online or OneDrive for Business** and connect to it with the SharePoint folder or Web connector (using the file's URL). Cloud sources refresh without a gateway. Keeping the file on the laptop would require a gateway and the laptop being on.
+++

## Scenario 3: two date roles

The Sales table has OrderDate and DeliveryDate. A visual must show sales by order date and another sales by delivery date, both sliced by the same Year slicer. What do you do?

+++ Show the answer
Create one date table with an **active** relationship to OrderDate and an **inactive** relationship to DeliveryDate. Write `Sales by Delivery Date = CALCULATE ( [Total Sales], USERELATIONSHIP ( Sales[DeliveryDate], 'Date'[Date] ) )`. Both visuals respond to the same `'Date'[Year]` slicer. Duplicating the date table would need two slicers.
+++

## Scenario 4: percentage of selected

A matrix shows sales by category. When a user selects three of five categories in a slicer, the share column should total 100% across the three. Which function?

+++ Show the answer
`DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], ALLSELECTED ( Product[Category] ) ) )`. `ALLSELECTED` keeps the slicer selection but removes the matrix row filter. `ALL` would divide by all five categories.
+++

## Scenario 5: the regional manager can see everything

Dynamic RLS uses `USERPRINCIPALNAME()`. A regional manager tests the report and sees all regions. She is a Member of the workspace. Why?

+++ Show the answer
RLS does not apply to workspace **Admins, Members or Contributors**. Give her the **Viewer** role or app access instead, and test again. In Desktop, test with **View as > Other user**.
+++

## Scenario 6: the slow page

A report page has 25 visuals, and users complain it takes 12 seconds to load. Performance Analyzer shows each visual's DAX query is under 200 ms, but *Other* is high. What should you do first?

+++ Show the answer
Reduce the number of visuals on the page: *Other* includes time waiting for other visuals to finish, because visuals are queued. Combine KPIs into one card visual, move details to a drill-through page, or use bookmarks to show some visuals only on demand. The DAX is not the bottleneck.
+++

## Scenario 7: unpivot for the future

A monthly KPI file arrives with columns `Metric, Jan, Feb, …` and a new month column each month. Which Power Query step should you use to make the query robust?

+++ Show the answer
Select `Metric` and choose **Unpivot other columns**. New month columns are unpivoted automatically. Selecting the month columns and choosing *Unpivot columns* hard-codes the column names.
+++

## Scenario 8: share with free users

A company with a Fabric F64 capacity wants 500 employees with free licences to view a report. The report is in a Pro workspace. What change is needed?

+++ Show the answer
Move the workspace to (assign it to) the **F64 capacity**. Content in an F64 or larger capacity can be viewed by users with free licences. Authors who publish still need Pro (or PPU).
+++

@quiz
Q: Which PL-300 skill area carries the lowest weight?
- Prepare the data
- Model the data
- Visualize and analyze the data
* Manage and secure Power BI
E: Manage and secure Power BI is weighted 15–20%; the other three are 25–30% each.

Q: What score is required to pass PL-300?
- 70%
* 700 on a scaled score from 1 to 1,000
- 800
- 50% in each section
E: Microsoft exams use scaled scores; 700 is the passing score.

Q: How do you renew the Power BI Data Analyst Associate certification?
- Retake PL-300 every year
* Pass a free online renewal assessment on Microsoft Learn before it expires
- It never expires
- Pay an annual fee
E: Associate certifications are valid for one year and can be renewed with a free online assessment.

Q: Users want the product slicer to show only products sold in the selected region, without changing relationships. What is the simplest solution?
- Set the relationships to Both
* Add a visual-level filter on the slicer: Total Sales is not blank
- Use bookmarks
- Create a calculated table of sold products
E: A measure-based visual filter limits slicer items to those with data in the current context.

Q: A model imports an Excel file stored on a laptop and must refresh daily without a gateway. What should you do?
* Move the file to SharePoint Online or OneDrive for Business and connect to it there
- Use DirectQuery
- Schedule refresh every hour
- Publish to web
E: Cloud file locations can be refreshed by the Service without a gateway.

Q: A workspace Member says dynamic RLS does not restrict her view. Why?
- USERPRINCIPALNAME() is not supported in the Service
* RLS does not apply to workspace Admins, Members or Contributors
- The role needs a static filter
- RLS only works in Desktop
E: Users who can edit the model are not restricted by RLS. Test with a Viewer or app user.

Q: In a case study, what is the most efficient way to read it?
- Read every tab in full before looking at the questions
* Read the question first, then search the case for the relevant requirements
- Skip case studies
- Answer from memory without reading
E: Knowing the question tells you which details in the case matter.

Q: Which is the best way to let 500 users with free licences view a report?
- Buy Pro for the authors only and share
* Put the workspace in an F64 or larger Fabric capacity
- Publish to web
- Export to PDF daily
E: Free users can view content hosted in F64 or larger (or Premium P1 or larger) capacities.
