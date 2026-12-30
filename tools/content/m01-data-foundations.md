@module 01-data-foundations
title: Data and Excel foundations for analysts
short: Data foundations
summary: Data types, tidy data, the intuition behind star schemas, the statistics every analyst uses, and the Excel skills that carry straight into Power BI.
outcomes: Choose the right data type for a column and explain why it matters | Recognise untidy data and describe how to reshape it | Sketch a star schema from a flat spreadsheet | Summarise data with mean, median, percentiles and standard deviation without misleading anyone
@lesson data-types | Data types and why they matter | 14
summary: Text, whole numbers, decimals, dates, booleans: how each behaves, how Power BI stores it, and the mistakes that cause wrong totals.

Every column has a data type. The type decides what you can do with the column (add it, sort it chronologically, filter it by date), how much memory it uses, and whether totals are right.

## The types you will use in Power BI

| Power BI type | Examples | Typical use |
|---|---|---|
| Text | `"SO100234"`, `"Mumbai"` | Names, codes, categories |
| Whole number | `42`, `-7` | Counts, integer keys |
| Decimal number | `1499.5` | Prices, rates, measurements |
| Fixed decimal number (Currency) | `1499.50` | Money: stored with exactly four decimal places, avoids rounding drift |
| Date | `2025-03-31` | Order date, hire date |
| Date/Time | `2025-03-31 14:05:00` | Timestamps (call start time) |
| True/False | `TRUE` | Flags such as *IsActive* |

In Power Query, types are shown by the icon at the left of each column header (*ABC* for text, *123* for whole number, *1.2* for decimal, a calendar for date).

## Why types matter

- **Calculations.** You cannot sum a column stored as text. If `SalesAmount` arrives as text, a visual will offer *Count* instead of *Sum*.
- **Sorting.** Text sorts alphabetically: `"10"` comes before `"9"`. Months stored as text sort April, August, December…
- **Relationships.** Both sides of a relationship need the same type. A whole-number `ProductKey` will not match a text `"101"`.
- **Memory and speed.** Numbers compress far better than text in Power BI's VertiPaq engine. A date/time column with seconds has many more unique values than a date column, which makes it larger.

:::mistake Codes that look like numbers
Postcodes, phone numbers and IDs such as `00742` look numeric, but you never add them up. Store them as text, or leading zeros disappear and totals of “customer IDs” start showing up in visuals.
:::

## Categorical, numeric and temporal data

Analysts also think about data in terms of how it is used:

- **Categorical (dimensions):** values you group or filter by, such as region, product category or segment.
- **Numeric (facts):** values you aggregate, such as quantity, amount or duration.
- **Temporal:** dates and times, which you analyse by day, month, quarter and year, and compare across periods.

This split leads directly to fact and dimension tables later in the module.

## Exercise

+++ Assign the types
Look at the header of `sales_orders.csv`: `OrderID, OrderLine, OrderDate, ShipDate, CustomerKey, ProductKey, StoreKey, Channel, Quantity, UnitPrice, DiscountPct, SalesAmount, TotalCost`. Which Power BI type would you give each column?

| Column | Type | Reason |
|---|---|---|
| OrderID | Text | An identifier with letters (`SO100001`) |
| OrderLine | Whole number | Line position within the order |
| OrderDate, ShipDate | Date | No time component is needed |
| CustomerKey, ProductKey, StoreKey | Whole number | Integer keys for relationships; compress well |
| Channel | Text | Category |
| Quantity | Whole number | Units |
| UnitPrice, SalesAmount, TotalCost | Fixed decimal number | Money |
| DiscountPct | Decimal number (formatted as percentage) | A rate between 0 and 0.2 |
+++

@lesson tidy-data | Tidy data: the shape analysis tools expect | 16
summary: One row per observation, one column per variable. How to spot untidy layouts and what to do about them.

Power BI, Excel pivot tables, SQL and Python all work best with **tidy** data, a term popularised by the statistician Hadley Wickham:

1. Each **variable** is a column.
2. Each **observation** is a row.
3. Each **type of observational unit** is a table.

## Spotting untidy data

Most data from finance teams and exported reports is formatted for people to read, not for analysis. Watch for:

- **Values in column headers.** Months across the top (`Jan`, `Feb`, `Mar` …) means *month* is a variable hiding in the headers.
- **Merged cells and subtotals.** Subtotal rows double-count when you aggregate.
- **Several variables in one column.** `"Mumbai - West"` holds a city and a region.
- **Notes and titles above the table.** These need to be skipped on import.
- **Repeated groups.** Columns like `Phone1`, `Phone2`, `Phone3`.

## Example: unpivoting a budget

A typical budget arrives like this:

| Cost centre | Jan | Feb | Mar |
|---|---|---|---|
| Head Office | 120,000 | 118,000 | 125,000 |
| R&D | 80,000 | 82,500 | 81,000 |

The tidy version has one row per cost centre per month:

| Cost centre | Month | Budget |
|---|---|---|
| Head Office | Jan | 120,000 |
| Head Office | Feb | 118,000 |
| Head Office | Mar | 125,000 |
| R&D | Jan | 80,000 |

It is longer, but now *Month* can join to a date table, a slicer can filter it, and a single measure `SUM(Budget[Budget])` works for any month or quarter. In Power Query this is one operation: select the *Cost centre* column and choose **Unpivot Other Columns** (module 3).

:::tip Long beats wide
When in doubt, make tables long and narrow. Power BI's engine compresses long tables of repeated values very efficiently, and DAX is written for columns, not for lists of similar columns.
:::

## Granularity

The **grain** of a table is what one row represents: one order line, one employee, one call, one month per account. Always be able to state the grain in a sentence. Mixing grains in one table (daily sales and monthly targets in the same columns) is a classic source of wrong numbers. Keep them in separate tables and relate both to a shared date table.

## Exercise

+++ Make it tidy
A survey export has the columns `RespondentID, Q1_Score, Q2_Score, Q3_Score, Q1_Comment, Q2_Comment, Q3_Comment`. Describe a tidy structure.

**Answer:** one row per respondent per question: `RespondentID, Question, Score, Comment`. In Power Query, unpivot all the question columns, split the attribute name on `_` into *Question* and *Field*, then pivot *Field* back into `Score` and `Comment` columns.
+++

@lesson star-schema-intuition | Facts, dimensions and the star schema | 18
summary: Why analysts split data into fact and dimension tables, and how that structure makes reports fast and measures simple.

Imagine one huge spreadsheet with every order line and, on each row, the customer name, city, segment, product name, category and store details. It works for a few thousand rows, but it is slow, repetitive and fragile. Analysts split it into two kinds of tables.

## Fact tables

A **fact table** records events or measurements: sales transactions, calls, GL postings, inventory snapshots. It has:

- **Keys** pointing to dimensions (`CustomerKey`, `ProductKey`, `OrderDate`).
- **Numeric columns** you aggregate (`Quantity`, `SalesAmount`).
- Many rows, and it grows over time.

## Dimension tables

A **dimension table** describes the *who, what, where and when*: customers, products, stores, dates. It has:

- One row per item, with a unique key.
- Descriptive attributes you filter and group by (`Category`, `Region`, `Segment`).
- Relatively few rows.

## The star

Put the fact table in the middle, connect each dimension to it with a one-to-many relationship, and you get a star:

<figure class="diagram">
<svg viewBox="0 0 720 330" role="img" aria-labelledby="star-t star-d">
<title id="star-t">Star schema for retail sales</title>
<desc id="star-d">A central Sales fact table connected to Date, Product, Customer and Store dimension tables.</desc>
<line class="d-line" x1="360" y1="165" x2="130" y2="60"/><line class="d-line" x1="360" y1="165" x2="590" y2="60"/>
<line class="d-line" x1="360" y1="165" x2="130" y2="270"/><line class="d-line" x1="360" y1="165" x2="590" y2="270"/>
<rect class="d-fact" x="270" y="115" width="180" height="100" rx="6"/>
<text x="360" y="145" text-anchor="middle" class="d-title">Sales (fact)</text>
<text x="360" y="167" text-anchor="middle" class="d-small">OrderDate · ProductKey</text>
<text x="360" y="185" text-anchor="middle" class="d-small">CustomerKey · StoreKey</text>
<text x="360" y="203" text-anchor="middle" class="d-small">Quantity · SalesAmount</text>
<rect class="d-box" x="40" y="25" width="180" height="70" rx="6"/><text x="130" y="55" text-anchor="middle" class="d-title">Date</text><text x="130" y="75" text-anchor="middle" class="d-small">Date · Month · Year</text>
<rect class="d-box" x="500" y="25" width="180" height="70" rx="6"/><text x="590" y="55" text-anchor="middle" class="d-title">Product</text><text x="590" y="75" text-anchor="middle" class="d-small">Name · Category</text>
<rect class="d-box" x="40" y="235" width="180" height="70" rx="6"/><text x="130" y="265" text-anchor="middle" class="d-title">Customer</text><text x="130" y="285" text-anchor="middle" class="d-small">Segment · City</text>
<rect class="d-box" x="500" y="235" width="180" height="70" rx="6"/><text x="590" y="265" text-anchor="middle" class="d-title">Store</text><text x="590" y="285" text-anchor="middle" class="d-small">Name · Region</text>
<text x="235" y="98" class="d-small">1</text><text x="335" y="128" class="d-small">*</text>
</svg>
<figcaption>Each dimension filters the fact table through a one-to-many relationship: one product, many sales rows.</figcaption>
</figure>

## Why it works so well in Power BI

- **Simple filtering.** Selecting *Category = Electronics* filters Product, which filters Sales through the relationship.
- **Simple measures.** `Total Sales = SUM(Sales[SalesAmount])` works by product, region, month or any combination, with no lookups.
- **Performance.** Power BI's engine is built for this shape: narrow fact tables with integer keys compress extremely well.
- **Understandable.** Business users see *Customer*, *Product* and *Date* tables that match how they think.

Microsoft's own guidance, [Understand star schema and the importance for Power BI](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema), is worth reading once you finish module 4.

:::exam Exam focus
PL-300 expects you to identify fact and dimension tables, create them from flat data in Power Query, and choose the right keys. If a question describes one wide table, the answer often involves splitting it into a star.
:::

## Exercise

+++ Find the facts and dimensions
The HR dataset has `hr_employees.csv` (one row per employee with department, role, salary, hire and termination dates) and `hr_departments.csv`. Which is a fact and which is a dimension?

**Answer:** `hr_departments` is clearly a dimension. `hr_employees` is a dimension of employees *and* contains events (hire, termination). In the HR project you will use it as the main table and add a date table with two relationships: hire date (active) and termination date (inactive), activated with `USERELATIONSHIP` in measures.
+++

@lesson basic-stats | The statistics every analyst uses | 20
summary: Mean, median, mode, percentiles, spread, distributions, correlation and the traps that make honest numbers misleading.

You do not need a statistics degree, but you do need to describe data without misleading people. These concepts come up every week.

## Centre: mean, median, mode

- **Mean (average):** the sum divided by the count. Sensitive to extreme values.
- **Median:** the middle value when sorted. Robust to outliers.
- **Mode:** the most common value. Useful for categories.

Salaries are a classic case: a few very high earners pull the mean above what a typical employee earns, so report the **median** salary. In DAX: `AVERAGE`, `MEDIAN`, and for a mode you rank values by count.

## Spread: range, standard deviation, percentiles

- **Range:** maximum minus minimum. Very sensitive to outliers.
- **Standard deviation:** the typical distance from the mean. In DAX, `STDEV.S` for a sample and `STDEV.P` for a whole population.
- **Percentiles:** the value below which a percentage of observations fall. The 90th percentile of call wait time answers “how long do the slowest 10% of callers wait?” In DAX: `PERCENTILE.INC` or `PERCENTILEX.INC`.

```dax
Wait Time P90 (sec) =
PERCENTILEX.INC (
    FILTER ( Calls, Calls[Abandoned] = "No" ),
    Calls[WaitSeconds],
    0.9
)
```

## Distributions

Plot a histogram before you summarise. A **normal** distribution is symmetric; most business data is **skewed** (order values, wait times, salaries), with a long tail to the right. For skewed data, the median and percentiles describe the typical case better than the mean.

## Rates and ratios

Most KPIs are ratios: conversion rate, attrition rate, margin percentage. Two rules:

1. **Aggregate first, then divide.** The overall margin is `SUM(Profit) / SUM(Sales)`, not the average of row-level margins. Averaging percentages gives every row equal weight regardless of size.
2. **Watch the denominator.** Attrition rate needs average headcount over the period, not the headcount at year end.

:::mistake Averaging averages
If store A has a 10% margin on ₹1 crore of sales and store B has 40% on ₹10 lakh, the average of the two margins is 25%, but the real combined margin is about 12.7%. In DAX this is why you write `DIVIDE ( [Total Profit], [Total Sales] )` as a measure instead of averaging a margin column.
:::

## Correlation is not causation

A correlation coefficient (between −1 and 1) measures how strongly two numbers move together. In the HR data, overtime correlates with attrition. That is a strong lead, not proof: people who work overtime may also be in roles with other pressures. Present correlations as “associated with”, and suggest how to test the cause.

## Exercise

+++ Pick the right statistic
For each question, choose mean, median or a percentile: (a) typical order value in a store with a few huge corporate orders; (b) total revenue per customer to forecast next year; (c) a service-level target for call wait time.

**Answers:** (a) median, because outliers would inflate the mean; (b) mean, because you need totals, and mean × customers = total; (c) a percentile, such as “90% of calls answered within 60 seconds”.
+++

@lesson excel-skills | Excel skills that carry into Power BI | 15
summary: Pivot tables, lookups, Power Query in Excel and structured tables: what transfers directly and what changes in Power BI.

Many analysts start in Excel, and that is a strength. Power BI shares much of its DNA with Excel: Power Query exists in both, and the Data Model in Excel (Power Pivot) uses the same engine and the same DAX language.

## What maps directly

| Excel | Power BI | Notes |
|---|---|---|
| Format as Table (structured tables) | Tables in the model | Power BI only works with tables |
| Pivot table | Matrix visual | Rows, columns, values, filters |
| Slicers | Slicers | Same idea, more formats |
| `XLOOKUP` / `VLOOKUP` | Relationships, or a merge in Power Query | Do not copy lookup columns into the fact table unless you need to |
| `SUMIFS`, `COUNTIFS` | Measures with `CALCULATE` | Filters become filter context |
| Get & Transform (Power Query) | Power Query | Identical engine and M language |
| Power Pivot measures | DAX measures | Same language |

## What changes

- **No cell references.** DAX works on columns and tables, never on `A2` or `B$1`. You stop thinking about “the cell to the left”.
- **Measures recalculate for every cell of a visual.** One `Total Sales` measure replaces dozens of `SUMIFS` formulas.
- **Data and presentation are separate.** In Power BI you import data once into a model, then build many visuals on it.

## Excel skills worth polishing

1. **Pivot tables:** grouping dates, value field settings, show values as % of total.
2. **XLOOKUP:** to understand what a relationship does.
3. **Power Query in Excel:** if your company does not have Power BI yet, you can practise module 3 in Excel.
4. **Charts:** choosing bar versus line and removing clutter.

:::tip Analyze in Excel
Business users love Excel. In the Power BI Service, **Analyze in Excel** creates a pivot table connected live to a published semantic model, so people can explore your trusted measures in the tool they know. You will meet it in module 8.
:::

## Exercise

+++ Translate a SUMIFS
An Excel workbook calculates `=SUMIFS(Sales[SalesAmount], Sales[Channel], "Online", Sales[Region], "South")`. How would you get the same number in Power BI?

**Answer:** create a measure `Total Sales = SUM(Sales[SalesAmount])`, put it in a card or matrix, and filter by Channel = Online and Region = South using slicers or the filter pane. If you need a fixed version, write `CALCULATE ( [Total Sales], Sales[Channel] = "Online", Store[Region] = "South" )`. The second is exactly what you will learn in module 5.
+++

@quiz
Q: A column of postcodes such as 00742 is imported as a whole number. What problem does this cause?
- Nothing, numbers are always preferred
* Leading zeros are lost and Power BI may try to sum the column
- The column cannot be used in a slicer
- It breaks all relationships in the model
E: Identifiers that you never do arithmetic on should be text. Converting them to numbers drops leading zeros and encourages meaningless sums.

Q: Which layout is tidy?
- One row per cost centre with a column for each month
* One row per cost centre per month, with Month and Budget columns
- One row per month with a column for each cost centre
- One sheet per cost centre
E: Tidy data has one variable per column and one observation per row. Month is a variable, so it belongs in a column of its own.

Q: What is the grain of the sales_orders table?
- One row per order
* One row per order line (OrderID plus OrderLine)
- One row per customer per day
- One row per product
E: An order can have several lines, so each row is one line of an order. Knowing the grain prevents double counting.

Q: In a star schema, what does a dimension table typically contain?
- Many rows of numeric transactions
* One row per item with descriptive attributes and a unique key
- Only date columns
- Pre-calculated totals
E: Dimensions describe the who, what, where and when, with one row per item. Facts record events and numbers.

Q: Call wait times are heavily right-skewed. Which statistic best describes the typical caller's wait?
- Mean
* Median
- Range
- Sum
E: For skewed data, the median is robust to the long tail of very long waits. Percentiles such as P90 describe the slow tail.

Q: Store A has 10% margin on ₹1 crore of sales and store B has 40% margin on ₹10 lakh. What is the combined margin?
- 25%
* About 12.7%
- 40%
- 50%
E: Profit is ₹10 lakh plus ₹4 lakh = ₹14 lakh, on sales of ₹1.1 crore, which is about 12.7%. Aggregate first, then divide.

Q: Which DAX function returns the 90th percentile of a column?
- MEDIAN
- PERCENTRANK
* PERCENTILE.INC
- TOPN
E: PERCENTILE.INC (or PERCENTILEX.INC for an expression over a table) returns a percentile. MEDIAN returns only the 50th percentile.

Q: What is the Power BI equivalent of an Excel pivot table?
- The card visual
* The matrix visual
- The table view
- The Power Query editor
E: The matrix visual has rows, columns and values just like a pivot table, and supports drill-down and subtotals.
