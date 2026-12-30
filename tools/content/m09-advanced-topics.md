@module 09-advanced-topics
title: Advanced topics: Copilot, storage modes, automation and SQL
short: Advanced topics
summary: Copilot in Power BI, paginated reports, Python and R visuals, Power Automate, Import versus DirectQuery versus Direct Lake, composite models and aggregations, and the SQL every analyst job asks for.
outcomes: Use Copilot to create report pages, narratives and DAX, and know its requirements and limits | Decide when a paginated report is the right tool | Choose between Import, DirectQuery, Direct Lake and composite models, and use aggregations | Trigger Power Automate flows from a report | Write SQL with joins, grouping, CTEs and window functions
@lesson copilot | Copilot in Power BI | 16
summary: What Copilot can do for authors and consumers, what it needs, and how to prepare a semantic model so its answers are good.

**Copilot in Power BI** uses generative AI to help build and understand reports. Capabilities expand frequently; the main ones today:

| For | Copilot can |
|---|---|
| Report authors | Suggest content and **create a report page** from a prompt (“a page showing sales trends by region and top products”) |
| Report authors | Add a **narrative visual** that summarises a page or the whole report, and updates with filters |
| Model authors | Write and explain **DAX queries** in the DAX query view; suggest measures; generate descriptions for measures |
| Consumers | **Summarise** a report or the underlying semantic model; answer questions about the data in a Copilot pane |
| Everyone | A standalone Copilot experience to find and ask questions across reports and models they can access |

## Requirements

Copilot requires the content to be in a workspace on a **paid Fabric capacity (F2 or higher)** or a Power BI Premium capacity (P1 or higher), and the tenant admin must enable Copilot settings. It is not available on Pro or PPU alone or on trial capacities. Requirements change, so check the current documentation before you promise Copilot to a client.

## Make your model “AI-ready”

Copilot answers from your semantic model's metadata, so the model quality decides the answer quality:

- Use clear, business-friendly names (`Total Sales`, not `SumAmt2`).
- Add **descriptions** to tables, columns and measures.
- Hide technical columns and keys.
- Set data categories, sort orders and formats.
- Add synonyms through the linguistic schema / Q&A setup.
- Build a star schema with explicit measures.
- Newer releases let you mark the model as prepared for AI and add AI instructions and verified answers.

## Use it critically

Copilot can misunderstand a question or pick a different measure than you intended. Always check generated DAX and visuals against known numbers. In interviews, a mature answer is: “Copilot speeds up first drafts and documentation, but I validate every number and keep the semantic model as the single source of truth.”

:::exam Exam focus
PL-300 includes: create a narrative visual with Copilot, use Copilot to create a new report page, use Copilot to suggest content for a new report page, and use Copilot to summarise the underlying semantic model.
:::

## Exercise

+++ Prompt for a page
Write a Copilot prompt that would produce a useful first page for the HR attrition project.

**Example:** “Create a page that shows active headcount, number of leavers and attrition rate for 2025, attrition rate by department, leavers by quarter, and the top termination reasons. Highlight departments with attrition above the company average.”
+++

@lesson paginated-reports | Paginated reports | 14
summary: Pixel-perfect, printable, multi-page reports for invoices, statements and operational lists, built with Power BI Report Builder.

Power BI reports are interactive canvases. **Paginated reports** are designed to be printed or exported: every row of a long table, page headers and footers, exact layout. They use the RDL format (from SQL Server Reporting Services).

## When to choose a paginated report

- Invoices, statements, purchase orders and certificates with a fixed layout.
- Operational lists that run to many pages (all open orders, every employee).
- Exports to PDF, Excel or Word that must look exactly the same every time.
- Subscriptions that email a file per recipient.

If users need to explore, slice and drill, use a Power BI report instead. PL-300 asks you to “choose when to use a paginated report”.

## Building one

1. Install **Power BI Report Builder** (free, Windows).
2. Connect to a data source: a published Power BI semantic model (the most common choice) or a database.
3. Create a **dataset** (a query; for a semantic model, use the query designer to drag fields and filters, which generates DAX).
4. Add a **table**, **matrix** or **list** region, headers, footers, page numbers and parameters (for example *Region*, *Month*).
5. Publish to a workspace. Paginated reports can be viewed with Pro or PPU, or in a capacity.

You can also create a basic paginated report from a table visual in the Service (*Export > Paginated report* options) or embed one in a Power BI report with the **paginated report visual**.

## Exercise

+++ Which tool?
For each, choose a Power BI report or a paginated report: (a) a monthly PDF statement per customer; (b) an executive sales overview with drill-down; (c) a 40-page list of all stock positions to print for an audit.

**Answers:** (a) paginated (with a per-recipient subscription or parameter); (b) Power BI report; (c) paginated.
+++

@lesson python-r | Python and R in Power BI | 14
summary: Run Python or R scripts in Power Query, and create Python or R visuals, with their requirements and limits.

Power BI Desktop can run Python and R in two places.

## As a Power Query step or source

**Get data > Python script** (or **Transform > Run Python script**) runs a script that receives the current table as a pandas DataFrame named `dataset` and returns DataFrames:

```python
# 'dataset' holds the input data for this script
import pandas as pd

df = dataset.copy()
df["OrderDate"] = pd.to_datetime(df["OrderDate"])
df["DaysSinceFirst"] = (df["OrderDate"] - df.groupby("CustomerKey")["OrderDate"].transform("min")).dt.days
result = df
```

Useful for statistical transformations that M cannot do easily. Scripts in Power Query need a **personal mode gateway** to refresh in the Service, so they are rarely used in enterprise models. Do heavy Python work upstream (for example in a Fabric notebook) instead.

## As a visual

Add a **Python visual**, drag fields into its Values well, and write a script that plots with matplotlib or seaborn. The fields arrive as a DataFrame named `dataset`, with duplicate rows removed.

```python
import matplotlib.pyplot as plt

plt.figure(figsize=(6, 4))
plt.hist(dataset["WaitSeconds"], bins=30, color="#D4A500")
plt.xlabel("Wait time (seconds)")
plt.ylabel("Calls")
plt.title("Distribution of wait times")
plt.show()
```

## Requirements and limits

- Install Python (with pandas and matplotlib) or R locally, and point Power BI to it in **Options > Python scripting / R scripting**.
- Python and R visuals render as static images and do not cross-filter other visuals.
- In the Service, visuals support a specific list of packages and have time and data size limits (for example, a limit on rows passed to the visual).

## Exercise

+++ When is Python worth it?
Give one example where a Python visual is a good choice and one where it is not.

**Answers:** good: a statistical chart that has no built-in equivalent, such as a violin plot or a correlation heatmap for an analysis page. Not good: a standard bar chart on an executive page, where native visuals are interactive, faster and accessible.
+++

@lesson power-automate | Power Automate and Power Apps integration | 12
summary: Trigger flows from a report button, react to data alerts, and embed Power Apps for write-back.

## Power Automate visual

The **Power Automate visual** puts a button on a report that runs a flow with the data in the current filter context.

1. Add the Power Automate visual, drag fields into its *Power Automate data* well (for example `Customer[CustomerName]`, `[Total Sales]`).
2. Select **Edit** to create a flow with the *When a Power BI button was clicked* trigger.
3. Add actions: send an email to the account manager, post a Teams message, create a task, or write to a SharePoint list.
4. Save, and users can click the button in the report.

## Other integrations

- **Data alerts** on dashboard tiles can trigger flows.
- **Refresh a semantic model** action in a flow, run after an upstream load completes.
- **Export to file for Power BI reports** action to send PDFs on a schedule.
- **Power Apps visual** embeds an app in a report for *write-back*, for example letting managers enter a forecast or a comment next to the numbers.
- **Translytical task flows** in Fabric let report buttons call user data functions to write data back to Fabric sources.

## Exercise

+++ Escalate a late supplier
Design a button that lets a buyer email a supplier when their OTIF is below target.

**Answer:** in the supply chain report, add a Power Automate visual with `Supplier[SupplierName]`, `Supplier[ContactEmail]` (if available) and `[OTIF %]`. The flow uses the *Power BI button clicked* trigger, then *Send an email (V2)* to the contact with a templated message including the OTIF value. Restrict the button's page to buyers via app audiences.
+++

@lesson storage-modes | Import, DirectQuery, Direct Lake and composite models | 22
summary: The trade-offs between storage modes, dual mode, composite models and when each is the right call.

<figure class="diagram">
<svg viewBox="0 0 720 230" role="img" aria-labelledby="sm-t sm-d">
<title id="sm-t">Storage modes compared</title>
<desc id="sm-d">Import copies data into the model at refresh. DirectQuery sends queries to the source at report time. Direct Lake loads Delta tables from OneLake into memory on demand.</desc>
<rect class="d-box" x="20" y="20" width="210" height="180" rx="6"/><text x="125" y="48" text-anchor="middle" class="d-title">Import</text>
<text x="125" y="76" text-anchor="middle" class="d-small">Data copied at refresh</text><text x="125" y="98" text-anchor="middle" class="d-small">Fastest queries</text><text x="125" y="120" text-anchor="middle" class="d-small">Full DAX and Power Query</text><text x="125" y="142" text-anchor="middle" class="d-small">As fresh as last refresh</text><text x="125" y="164" text-anchor="middle" class="d-small">Size limits apply</text>
<rect class="d-box" x="255" y="20" width="210" height="180" rx="6"/><text x="360" y="48" text-anchor="middle" class="d-title">DirectQuery</text>
<text x="360" y="76" text-anchor="middle" class="d-small">Queries sent at view time</text><text x="360" y="98" text-anchor="middle" class="d-small">Near real-time data</text><text x="360" y="120" text-anchor="middle" class="d-small">Speed depends on source</text><text x="360" y="142" text-anchor="middle" class="d-small">Some DAX/M limits</text><text x="360" y="164" text-anchor="middle" class="d-small">Huge data stays in source</text>
<rect class="d-fact" x="490" y="20" width="210" height="180" rx="6"/><text x="595" y="48" text-anchor="middle" class="d-title">Direct Lake</text>
<text x="595" y="76" text-anchor="middle" class="d-small">Delta tables in OneLake</text><text x="595" y="98" text-anchor="middle" class="d-small">Loaded to memory on demand</text><text x="595" y="120" text-anchor="middle" class="d-small">Near Import speed</text><text x="595" y="142" text-anchor="middle" class="d-small">No import refresh copy</text><text x="595" y="164" text-anchor="middle" class="d-small">Fabric capacity only</text>
</svg>
<figcaption>Default to Import; choose DirectQuery or Direct Lake for a specific reason.</figcaption>
</figure>

## Import

The data is compressed into the model. Best performance and full functionality. Limits: data freshness depends on refresh; model size limits (1 GB per model in Pro; larger in capacities with the large model format); refresh time for very large data.

## DirectQuery

Visuals generate queries (SQL for relational sources) sent to the source every time. Use it when data must be near real-time, when data is too large to import, or when the source enforces security that must apply. Downsides: performance depends entirely on the source and network; complex DAX can generate expensive SQL; some transformations and DAX functions are restricted; the source gets load from every report user.

Tips: keep the model simple, use star schemas in the source with indexes or columnstore, set **Assume referential integrity** where valid, reduce visuals per page, and consider aggregations.

## Direct Lake

Covered in the [Fabric lesson](@/course/08-service-fabric/fabric-overview.html): Delta tables in OneLake, loaded into memory as needed. Great for large Fabric data with frequent updates.

## Composite models and Dual mode

A **composite model** mixes storage modes, for example a large fact table in DirectQuery with small dimensions in Import. Tables can also be in **Dual** mode: they act as Import when queried with Import tables and as DirectQuery when joined with DirectQuery tables, avoiding limited relationships and improving performance.

Composite models also let you **extend a published semantic model**: connect to a shared model with *DirectQuery for Power BI semantic models*, then add your own tables (for example a local budget file) and measures. This is powerful for self-service, but chains of models add complexity and security considerations.

## Choosing

| Situation | Choose |
|---|---|
| Data fits in memory, refresh daily or hourly is fine | Import |
| Data must be seconds-fresh from an operational database | DirectQuery (consider hybrid tables with incremental refresh) |
| Data lives in Fabric OneLake as Delta, large and frequently updated | Direct Lake |
| Huge fact table, but most queries are at summary level | DirectQuery fact plus Import aggregations, or Import with aggregations |
| Add a local table to a certified shared model | Composite model on the published semantic model |

## Exercise

+++ The 5-billion-row fact
A telecom has 5 billion call detail records in a SQL data warehouse. Executives need daily summaries by region; network engineers occasionally need row-level detail for one day. Propose a design.

**Answer:** keep the detail fact in **DirectQuery** and add an **Import aggregation table** at day × region × product grain (a few million rows). Set dimensions to **Dual**. Executive visuals hit the in-memory aggregation; engineers' detail visuals fall through to DirectQuery for the filtered day. Alternatively, in Fabric, land the data as Delta and use Direct Lake with a summary table.
+++

@lesson aggregations | Aggregations and large-model techniques | 14
summary: User-defined and automatic aggregations, the large semantic model format, and techniques for very large data.

## User-defined aggregations

An **aggregation table** stores pre-summarised data (for example sales by date, product and store) alongside a detailed fact table, typically in DirectQuery.

1. Create the aggregation table (in the source, or with Power Query Group By) and import it.
2. In Model view, select the table > **Manage aggregations**, and map each column: `SalesAmount` → *Sum* of `Sales[SalesAmount]`, `DateKey` → *GroupBy* `Sales[DateKey]`, a count column → *Count table rows*.
3. Hide the aggregation table. Power BI now answers queries at or above its grain from the aggregation, and falls back to the detail table otherwise.

Check hits with DAX Studio (look for *aggregate rewrite* events) or SQL Profiler.

## Automatic aggregations

In Premium and Fabric capacities, **automatic aggregations** use machine learning to build and maintain aggregations for DirectQuery models based on query patterns.

## Large semantic model storage format

In capacities, the **large semantic model storage format** allows Import models beyond 10 GB (up to the capacity's memory limit) and improves write operations through the XMLA endpoint. It is required for many large-scale incremental refresh scenarios.

## Other techniques

- Reduce cardinality and columns (module 4).
- Incremental refresh with hybrid tables.
- Split very wide tables, and move rarely used detail to drill-through pages backed by DirectQuery.
- Query caching and query scale-out in capacities.

## Exercise

+++ Will the aggregation be hit?
An aggregation is at `Date` × `ProductKey` grain with Sum of SalesAmount. Which of these visuals use it? (a) Sales by Year and Category; (b) Sales by Customer; (c) Distinct count of OrderID by Month.

**Answers:** (a) yes, because Year (from Date) and Category (from Product, through ProductKey) are at or above the grain; (b) no, because Customer is not in the aggregation, so it falls back to detail; (c) no, because a distinct count cannot be derived from summed values unless the aggregation includes a pre-computed distinct count at that grain, which is generally not possible.
+++

@lesson sql-basics | SQL for analysts: SELECT, WHERE, JOIN and GROUP BY | 26
summary: The SQL that appears in almost every analyst job description and interview, with examples on the course data.

Nearly every analyst role asks for SQL. In Power BI work you use it to explore source databases, write views for clean star schemas, query Fabric warehouses and lakehouse SQL endpoints, and debug DirectQuery. These examples use the course data loaded into tables named after the CSV files; they run on SQL Server, Azure SQL and Fabric with little or no change.

## SELECT, FROM, WHERE, ORDER BY

```sql
SELECT TOP 10
    OrderID,
    OrderDate,
    Channel,
    SalesAmount
FROM sales_orders
WHERE Channel = 'Online'
  AND OrderDate >= '2025-01-01'
ORDER BY SalesAmount DESC;
```

- `TOP 10` is SQL Server syntax; PostgreSQL and MySQL use `LIMIT 10` at the end.
- Text literals use single quotes.
- `IN ('Online', 'Store')`, `BETWEEN … AND …`, `LIKE 'Mum%'` and `IS NULL` are common filters. Never write `= NULL`.

## Aggregation with GROUP BY and HAVING

```sql
SELECT
    p.Category,
    SUM(o.SalesAmount)          AS TotalSales,
    COUNT(DISTINCT o.OrderID)   AS Orders,
    AVG(o.SalesAmount)          AS AvgLineValue
FROM sales_orders AS o
JOIN sales_products AS p
    ON p.ProductKey = o.ProductKey
GROUP BY p.Category
HAVING SUM(o.SalesAmount) > 1000000
ORDER BY TotalSales DESC;
```

`WHERE` filters rows **before** grouping; `HAVING` filters groups **after** aggregation. Every selected column must either be in `GROUP BY` or inside an aggregate function.

## JOINs

| Join | Returns | Power Query equivalent |
|---|---|---|
| `INNER JOIN` | Matching rows only | Inner |
| `LEFT JOIN` | All rows from the left, matches from the right (NULL if none) | Left outer |
| `RIGHT JOIN` | All rows from the right | Right outer |
| `FULL OUTER JOIN` | All rows from both | Full outer |
| `LEFT JOIN … WHERE right.key IS NULL` | Rows with no match | Left anti |
| `CROSS JOIN` | Every combination | Cross join (custom column) |

```sql
-- Products that have never been sold (anti join)
SELECT p.ProductKey, p.ProductName
FROM sales_products AS p
LEFT JOIN sales_orders AS o
    ON o.ProductKey = p.ProductKey
WHERE o.ProductKey IS NULL;
```

:::mistake Join fan-out
Joining orders to a table with several rows per key (for example returns, where an order line can have several returns) multiplies rows, and sums become too large. Aggregate the many-side table first in a subquery or CTE, then join.
:::

## CASE expressions

```sql
SELECT
    OrderID,
    SalesAmount,
    CASE
        WHEN DiscountPct = 0 THEN 'Full price'
        WHEN DiscountPct < 0.1 THEN 'Light discount'
        ELSE 'Deep discount'
    END AS DiscountBand
FROM sales_orders;
```

## Dates

SQL Server date functions you will use constantly: `YEAR(OrderDate)`, `MONTH(OrderDate)`, `DATEADD(day, 30, OrderDate)`, `DATEDIFF(day, OrderDate, ShipDate)`, `EOMONTH(OrderDate)`, `DATEFROMPARTS(2025, 1, 1)`, `CAST(CallStart AS date)`.

## Exercise

+++ Sales by region and year
Write a query returning total sales by store region and year for 2024 and 2025, sorted by region and year.

**Solution:**

```sql
SELECT
    s.Region,
    YEAR(o.OrderDate)       AS OrderYear,
    SUM(o.SalesAmount)      AS TotalSales
FROM sales_orders AS o
JOIN sales_stores AS s
    ON s.StoreKey = o.StoreKey
WHERE o.OrderDate >= '2024-01-01'
  AND o.OrderDate <  '2026-01-01'
GROUP BY s.Region, YEAR(o.OrderDate)
ORDER BY s.Region, OrderYear;
```

Filtering with a half-open date range (`>=` start and `<` next start) is index-friendly and avoids time-of-day bugs.
+++

@lesson sql-advanced | SQL for analysts: CTEs, subqueries and window functions | 24
summary: Common table expressions, ranking, running totals, period-over-period comparisons and the interview classics.

## Common table expressions (CTEs)

A CTE names a subquery so you can build a query in readable steps.

```sql
WITH customer_totals AS (
    SELECT
        CustomerKey,
        COUNT(DISTINCT OrderID) AS Orders,
        SUM(SalesAmount)        AS Revenue
    FROM sales_orders
    GROUP BY CustomerKey
)
SELECT
    c.Segment,
    AVG(ct.Revenue)                                              AS AvgRevenuePerCustomer,
    SUM(CASE WHEN ct.Orders > 1 THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS RepeatRate
FROM customer_totals AS ct
JOIN sales_customers AS c
    ON c.CustomerKey = ct.CustomerKey
GROUP BY c.Segment;
```

Multiplying by `1.0` avoids integer division, which would return 0 in SQL Server.

## Window functions

Window functions calculate across a set of rows related to the current row **without collapsing** them, using `OVER ( PARTITION BY … ORDER BY … )`.

### Ranking

```sql
SELECT
    p.Category,
    p.ProductName,
    SUM(o.SalesAmount) AS Revenue,
    RANK()       OVER (PARTITION BY p.Category ORDER BY SUM(o.SalesAmount) DESC) AS RankInCategory,
    DENSE_RANK() OVER (ORDER BY SUM(o.SalesAmount) DESC)                         AS OverallDenseRank
FROM sales_orders AS o
JOIN sales_products AS p ON p.ProductKey = o.ProductKey
GROUP BY p.Category, p.ProductName;
```

`ROW_NUMBER()` gives unique numbers (ties broken arbitrarily), `RANK()` leaves gaps after ties, `DENSE_RANK()` does not.

### Top N per group (interview classic)

```sql
WITH ranked AS (
    SELECT
        p.Category,
        p.ProductName,
        SUM(o.SalesAmount) AS Revenue,
        ROW_NUMBER() OVER (PARTITION BY p.Category ORDER BY SUM(o.SalesAmount) DESC) AS rn
    FROM sales_orders AS o
    JOIN sales_products AS p ON p.ProductKey = o.ProductKey
    GROUP BY p.Category, p.ProductName
)
SELECT Category, ProductName, Revenue
FROM ranked
WHERE rn <= 3;
```

You cannot filter on a window function in `WHERE` of the same query, hence the CTE.

### Running totals and moving averages

```sql
WITH monthly AS (
    SELECT
        DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS MonthStart,
        SUM(SalesAmount) AS Revenue
    FROM sales_orders
    GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
)
SELECT
    MonthStart,
    Revenue,
    SUM(Revenue) OVER (PARTITION BY YEAR(MonthStart) ORDER BY MonthStart
                       ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS RevenueYTD,
    AVG(Revenue) OVER (ORDER BY MonthStart
                       ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)         AS Revenue3MAvg,
    LAG(Revenue, 12) OVER (ORDER BY MonthStart)                          AS RevenueSameMonthLY
FROM monthly
ORDER BY MonthStart;
```

`LAG` and `LEAD` read previous and next rows, the SQL equivalents of DAX `OFFSET`.

## Subqueries

```sql
-- Orders above the average order value
SELECT OrderID, SUM(SalesAmount) AS OrderValue
FROM sales_orders
GROUP BY OrderID
HAVING SUM(SalesAmount) > (
    SELECT AVG(OrderValue)
    FROM (SELECT OrderID, SUM(SalesAmount) AS OrderValue FROM sales_orders GROUP BY OrderID) AS t
);
```

## Views for Power BI

Encapsulate clean, star-shaped logic in database **views** (`CREATE VIEW dbo.vFactSales AS SELECT …`) and point Power BI at them. Views keep logic upstream, fold naturally and are reused by other tools.

## Exercise

+++ Month-over-month growth in SQL
Using the `monthly` CTE above, return each month's revenue and its growth percentage versus the previous month.

**Solution:**

```sql
WITH monthly AS (
    SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS MonthStart,
           SUM(SalesAmount) AS Revenue
    FROM sales_orders
    GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
)
SELECT
    MonthStart,
    Revenue,
    (Revenue - LAG(Revenue) OVER (ORDER BY MonthStart)) * 1.0
        / NULLIF(LAG(Revenue) OVER (ORDER BY MonthStart), 0) AS MoMGrowth
FROM monthly
ORDER BY MonthStart;
```

`NULLIF(x, 0)` returns NULL instead of dividing by zero, much like DAX `DIVIDE`.
+++

@quiz
Q: Which of these is required for Copilot in Power BI?
- A Power BI Pro licence only
* Content in a workspace on a paid Fabric (F2 or higher) or Premium capacity, with Copilot enabled by the admin
- Power BI Desktop on macOS
- A DirectQuery model
E: Copilot needs a supported paid capacity and tenant settings enabled. It is not available with Pro or PPU alone.

Q: A finance team needs a monthly 30-page statement per customer, exported to PDF with exact layout. What should you build?
- A Power BI report with bookmarks
* A paginated report
- A dashboard
- A Python visual
E: Paginated reports are designed for pixel-perfect, multi-page, printable output.

Q: Which statement about Python visuals is true?
- They cross-filter other visuals
* They render as static images and need Python installed locally in Desktop
- They support any Python package in the Service
- They replace Power Query
E: Python visuals are images produced by a script. Desktop needs a local Python installation, and the Service supports a set list of packages.

Q: A large fact table is in DirectQuery and dimensions are small. Which storage mode for the dimensions avoids limited relationships while staying fast?
- Import
- DirectQuery
* Dual
- Direct Lake
E: Dual tables behave as Import or DirectQuery depending on the query, which keeps relationships regular and queries efficient.

Q: An aggregation table is at Date × Product grain. Which visual cannot be answered from it?
- Sales by year
- Sales by product category
* Sales by customer
- Sales by month and product
E: Customer is not part of the aggregation's grain, so the query falls back to the detailed table.

Q: In SQL, what is the difference between WHERE and HAVING?
* WHERE filters rows before grouping; HAVING filters groups after aggregation
- They are interchangeable
- HAVING filters rows before grouping
- WHERE only works with numbers
E: WHERE applies to individual rows; HAVING applies to aggregated groups.

Q: Which SQL query returns products that have never been sold?
- SELECT * FROM products INNER JOIN orders ON …
* SELECT p.* FROM products p LEFT JOIN orders o ON o.ProductKey = p.ProductKey WHERE o.ProductKey IS NULL
- SELECT * FROM orders WHERE ProductKey IS NULL
- SELECT p.* FROM products p RIGHT JOIN orders o ON …
E: A left join keeps every product; where no order matches, the order columns are NULL. This is an anti join.

Q: Which window function returns 1, 2, 2, 3 for values 100, 90, 90, 80 ordered descending?
- ROW_NUMBER()
- RANK()
* DENSE_RANK()
- NTILE(3)
E: DENSE_RANK gives ties the same rank and continues without gaps. RANK would return 1, 2, 2, 4.

Q: Select the TWO valid reasons to choose DirectQuery over Import.
* The report must show data that is minutes old from an operational database
- DAX measures must be as fast as possible
* The data volume is too large to import into the available capacity
- You want to use calculated columns freely
E: DirectQuery suits near-real-time needs and very large data. Import is faster and supports every modeling feature.
