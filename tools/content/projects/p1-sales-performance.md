---
slug: sales-performance
title: Sales Performance Dashboard
level: Beginner
dash: sales
datasets: sales_orders.csv, sales_products.csv, sales_customers.csv, sales_stores.csv, sales_targets.csv
summary: Build a retail sales dashboard for an Indian chain: revenue, growth, margin and performance against target by region, category and channel.
hours: 8–10
skills: Power Query, star schema, date table, core DAX, time intelligence
---
## Business problem

*Bharat Retail* runs 16 stores in four regions plus an online store. The Head of Sales asks:

1. How are sales and margin trending, and how does 2025 compare with 2024?
2. Which regions, categories and channels are ahead of or behind target?
3. Which products drive revenue, and how much do discounts cost us?

She will use the dashboard in a monthly review with regional managers. **Prerequisites:** modules 2–5 (module 6 for the time intelligence extras).

## The data

{{datasets}}

### Data dictionary

| Table | Column | Description |
|---|---|---|
| sales_orders | OrderID, OrderLine | Order number and line; together they identify a row |
| | OrderDate, ShipDate | Dates the order was placed and shipped (online orders ship 1–6 days later) |
| | CustomerKey, ProductKey, StoreKey | Keys to the dimensions |
| | Channel | `Store` or `Online` |
| | Quantity, UnitPrice | Units and list price per unit (₹) |
| | DiscountPct | Discount rate, 0 to 0.2 |
| | SalesAmount | Net revenue = Quantity × UnitPrice × (1 − DiscountPct) |
| | TotalCost | Quantity × unit cost |
| sales_products | ProductKey, ProductName, Category, Subcategory, UnitCost, UnitPrice | 65 products in 4 categories |
| sales_customers | CustomerKey, CustomerName, Segment, City, State, Region | 900 customers |
| sales_stores | StoreKey, StoreName, City, State, Region, OpenDate | 16 stores plus *Online Store* (Region = Online) |
| sales_targets | MonthStart, Region, TargetAmount | Monthly revenue target per region (₹) |

## Step 1: Prepare the data in Power Query

1. Create a text parameter `DataFolder` pointing to your data folder (with a trailing backslash).
2. Load each CSV with **Get data > Text/CSV**, choose **Transform Data**, and rename the queries: `Sales`, `Product`, `Customer`, `Store`, `Targets`.
3. Set types explicitly: dates as **Date**, keys and Quantity as **Whole number**, money as **Fixed decimal number**, DiscountPct as **Decimal number**.
4. In `Sales`, add a **Gross Margin** custom column (`[SalesAmount] - [TotalCost]`, type Currency), or keep it as a measure (both are fine; the measure approach is shown below).
5. Create a `Region` query: reference `Store`, keep only `Region`, **Remove duplicates**. You get North, South, East, West, Online.
6. Check keys: in `Product`, `Customer` and `Store`, column distribution should show distinct = unique = row count. Merge Sales to each dimension with a **left anti** join to confirm there are no orphan keys, then delete those test queries.
7. Create the **Date** table with the M script from the [M language lesson](@/course/03-power-query/m-language.html) (2023-01-01 to 2025-12-31), or with DAX after loading.

The `Sales` query in full:

```m
let
    Source = Csv.Document(File.Contents(DataFolder & "sales_orders.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"OrderID", type text}, {"OrderLine", Int64.Type},
        {"OrderDate", type date}, {"ShipDate", type date},
        {"CustomerKey", Int64.Type}, {"ProductKey", Int64.Type}, {"StoreKey", Int64.Type},
        {"Channel", type text}, {"Quantity", Int64.Type},
        {"UnitPrice", Currency.Type}, {"DiscountPct", type number},
        {"SalesAmount", Currency.Type}, {"TotalCost", Currency.Type}
    })
in
    Typed
```

## Step 2: Build the model

<figure class="diagram">
<svg viewBox="0 0 760 330" role="img" aria-labelledby="p1m-t p1m-d">
<title id="p1m-t">Sales performance model</title>
<desc id="p1m-d">Sales fact related to Date, Product, Customer and Store. Store relates to Region, and Region and Date also filter the Targets fact.</desc>
<rect class="d-fact" x="290" y="120" width="170" height="80" rx="6"/><text x="375" y="155" text-anchor="middle" class="d-title">Sales</text><text x="375" y="176" text-anchor="middle" class="d-small">6,001 rows</text>
<rect class="d-box" x="30" y="20" width="150" height="54" rx="6"/><text x="105" y="52" text-anchor="middle" class="d-title">Date</text>
<rect class="d-box" x="300" y="12" width="150" height="54" rx="6"/><text x="375" y="44" text-anchor="middle" class="d-title">Product</text>
<rect class="d-box" x="30" y="250" width="150" height="54" rx="6"/><text x="105" y="282" text-anchor="middle" class="d-title">Customer</text>
<rect class="d-box" x="300" y="258" width="150" height="54" rx="6"/><text x="375" y="290" text-anchor="middle" class="d-title">Store</text>
<rect class="d-box" x="575" y="258" width="150" height="54" rx="6"/><text x="650" y="290" text-anchor="middle" class="d-title">Region</text>
<rect class="d-fact" x="575" y="120" width="150" height="80" rx="6"/><text x="650" y="155" text-anchor="middle" class="d-title">Targets</text><text x="650" y="176" text-anchor="middle" class="d-small">month × region</text>
<line class="d-line" x1="180" y1="50" x2="290" y2="140"/><line class="d-line" x1="375" y1="66" x2="375" y2="120"/>
<line class="d-line" x1="180" y1="276" x2="290" y2="185"/><line class="d-line" x1="375" y1="258" x2="375" y2="200"/>
<line class="d-line" x1="450" y1="285" x2="575" y2="285"/><line class="d-line" x1="650" y1="258" x2="650" y2="200"/>
<path class="d-line" d="M105 20 C 105 0, 650 0, 650 120"/>
<text x="470" y="278" class="d-small">1 → *</text><text x="660" y="235" class="d-small">1 → *</text><text x="380" y="10" class="d-small" text-anchor="middle"> </text>
</svg>
<figcaption>Single-direction, one-to-many relationships. Sales[ShipDate] to Date is an inactive second relationship.</figcaption>
</figure>

Relationships (all one-to-many, single direction):

| From (one side) | To (many side) | Active |
|---|---|---|
| Date[Date] | Sales[OrderDate] | Yes |
| Date[Date] | Sales[ShipDate] | No |
| Product[ProductKey] | Sales[ProductKey] | Yes |
| Customer[CustomerKey] | Sales[CustomerKey] | Yes |
| Store[StoreKey] | Sales[StoreKey] | Yes |
| Region[Region] | Store[Region] | Yes |
| Region[Region] | Targets[Region] | Yes |
| Date[Date] | Targets[MonthStart] | Yes |

Then: mark `Date` as a date table, sort `Month` by `Month Number`, hide the key columns in Sales and Targets, and create a `_Measures` table.

## Step 3: DAX measures

```dax
// ---------- Base
Total Sales = SUM ( Sales[SalesAmount] )
Total Cost = SUM ( Sales[TotalCost] )
Gross Margin = [Total Sales] - [Total Cost]
Gross Margin % = DIVIDE ( [Gross Margin], [Total Sales] )
Total Quantity = SUM ( Sales[Quantity] )
Order Count = DISTINCTCOUNT ( Sales[OrderID] )
Avg Order Value = DIVIDE ( [Total Sales], [Order Count] )
Customers = DISTINCTCOUNT ( Sales[CustomerKey] )

// ---------- Discounts
List Price Sales = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] )
Discount Amount = [List Price Sales] - [Total Sales]
Discount % = DIVIDE ( [Discount Amount], [List Price Sales] )

// ---------- Time intelligence
Sales YTD = TOTALYTD ( [Total Sales], 'Date'[Date] )
Sales PY = CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
Sales YoY % = DIVIDE ( [Total Sales] - [Sales PY], [Sales PY] )
Sales Rolling 3M =
CALCULATE ( [Total Sales], DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -3, MONTH ) )

// ---------- Target
Target Amount = SUM ( Targets[TargetAmount] )
Sales vs Target = [Total Sales] - [Target Amount]
% of Target = DIVIDE ( [Total Sales], [Target Amount] )
Target Colour =
SWITCH ( TRUE (), ISBLANK ( [% of Target] ), BLANK (), [% of Target] >= 1, "#1D6F46", [% of Target] >= 0.95, "#B98900", "#A32018" )

// ---------- Mix and ranking
% of Total Sales = DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], REMOVEFILTERS ( Product ) ) )
Product Rank =
IF ( ISINSCOPE ( Product[ProductName] ), RANKX ( ALLSELECTED ( Product[ProductName] ), [Total Sales], , DESC, Dense ) )
Online Share = DIVIDE ( CALCULATE ( [Total Sales], Sales[Channel] = "Online" ), [Total Sales] )
```

`% of Target` works at month, quarter and year level, by region. At store or product level there is no target, so it returns blank, which is the honest answer.

## Step 4: Build the report

**Page 1: Overview.** Slicers for Year and Channel; KPI cards for Total Sales, Sales YoY %, Gross Margin % and % of Target; a line chart of monthly sales with Sales PY as a second line; bar chart by category; a matrix of Region × Year with `% of Target` coloured by `Target Colour`.

**Page 2: Product details** (drill-through on `Product[ProductName]`): sales trend, margin, discount %, top customers.

**Tooltip page:** monthly sales and margin for the hovered region or category.

Your overview page should look like this when built from the same data:

{{dashboard}}

## Insights to present

Numbers below come from the dataset; confirm them in your report.

- **Growth:** 2025 sales of about ₹92.7 lakh are up **13.9%** on 2024, after 21.6% growth in 2024.
- **Channel shift:** store sales grew about **26%** in 2025 while **online fell about 7%**, missing its target by roughly 16%. Online needs attention.
- **Regions:** North grew fastest (about +54%) and beat its 2025 target by a wide margin; East and West were close to target.
- **Seasonality:** October and November bring about 21% of annual sales in two months, and the average discount rises from about 4.5% to over 6% in those months.
- **Margin:** gross margin is steady at about 35%; Home & Kitchen has the lowest margin (about 32%).

**Recommendation to present:** investigate the online decline (traffic, conversion, pricing versus stores), and review festive discount depth, since margin holds but discounts cost more in Q4.

## Publish it to your portfolio

1. Save as **PBIP** (`File > Save as > Power BI project`).
2. Create a GitHub repository `sales-performance-powerbi`, add the project folder, the CSVs in `data/`, screenshots in `images/` and the `.gitignore` from the [portfolio lesson](@/course/11-job-readiness/github-portfolio.html).
3. Write the README using this template:

```markdown
# Sales Performance Dashboard (Power BI)
![Overview](images/overview.png)

**Business question:** Where are we growing, where are we behind target, and why?

**Key insights**
- Sales +13.9% YoY in 2025; stores +26%, online −7% (16% below target)
- North region +54% YoY; festive months = 21% of annual sales
- Gross margin stable at ~35%; discounts deepest in Oct–Nov

**Built with:** Power Query (parameterised folder), star schema with Region bridge,
date table with role-playing ship date, 20 DAX measures incl. YTD/PY/YoY and target colouring,
drill-through and tooltip pages.

**Files:** `SalesPerformance.pbip` · `data/` · `docs/measures.md`
```

## Stretch goals

- Add **row-level security** so each regional manager sees only their region (module 8).
- Add a **calculation group** for Current / YTD / PY / YoY % and use it in the matrix.
- Add a **field parameter** to switch the bar chart between Category, Segment and Channel.
