@module 06-advanced-dax
title: Advanced DAX
short: Advanced DAX
summary: Time intelligence, rolling and custom periods, semi-additive measures, ranking and Top N, calculation groups, field parameters, window functions and visual calculations, virtual tables, the DAX query view and performance tuning.
outcomes: Write year-to-date, prior-year, year-over-year and rolling-average measures | Build semi-additive measures for balances and inventory | Rank items and show a dynamic Top N with Others | Replace dozens of measures with calculation groups and let users switch fields with field parameters | Use WINDOW, OFFSET and INDEX, test DAX in the query view and diagnose slow measures
@lesson time-intelligence | Time intelligence: YTD, prior year and growth | 24
summary: The standard time intelligence functions, how they rely on the date table, and the measures every sales report needs.

Time intelligence functions shift or extend the dates in the filter context. They all need a [marked date table](@/course/04-data-modeling/date-table.html) with contiguous dates, and they all take the date column (`'Date'[Date]`) as an argument.

## Year to date, quarter to date, month to date

```dax
Sales YTD =
TOTALYTD ( [Total Sales], 'Date'[Date] )

Sales QTD =
TOTALQTD ( [Total Sales], 'Date'[Date] )

Sales MTD =
TOTALMTD ( [Total Sales], 'Date'[Date] )
```

`TOTALYTD ( expr, dates )` is shorthand for `CALCULATE ( expr, DATESYTD ( dates ) )`. The `CALCULATE` form is more flexible, and lets you combine filters:

```dax
Sales FYTD (Apr–Mar) =
CALCULATE ( [Total Sales], DATESYTD ( 'Date'[Date], "3-31" ) )
```

The second argument of `DATESYTD` is the fiscal year-end date, here 31 March for an Indian fiscal year.

## Prior year

```dax
Sales PY =
CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )

Sales PY (DATEADD) =
CALCULATE ( [Total Sales], DATEADD ( 'Date'[Date], -1, YEAR ) )

Sales YTD PY =
CALCULATE ( [Sales YTD], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

`DATEADD` can shift by any number of days, months, quarters or years: `DATEADD ( 'Date'[Date], -1, MONTH )` gives the previous month. `PARALLELPERIOD` shifts and returns **whole** periods: in March, `PARALLELPERIOD ( 'Date'[Date], -1, YEAR )` returns all of last year.

## Growth

```dax
Sales YoY =
[Total Sales] - [Sales PY]

Sales YoY % =
DIVIDE ( [Total Sales] - [Sales PY], [Sales PY] )
```

## The incomplete-period trap

If your data ends on 31 December 2025, the YTD for 2025 is complete. But suppose data ends on 15 October: the 2025 total covers 9.5 months, while *Sales PY* for 2025 covers all of 2024, so growth looks terrible. Two fixes:

- Limit the date table (or the report) to complete periods.
- Compare like for like, up to the last date with data:

```dax
Last Sales Date =
CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )

Sales PY (to date) =
VAR LastDate = [Last Sales Date]
RETURN
    CALCULATE (
        [Sales PY],
        KEEPFILTERS ( 'Date'[Date] <= LastDate )
    )
```

The filter first trims the **current** period to dates up to the last sale (1 January to 15 October 2025); `SAMEPERIODLASTYEAR` inside *Sales PY* then shifts exactly those dates back a year, so both sides cover the same 9.5 months.

:::tip Hide future dates
Add a calculated column `Is Past = 'Date'[Date] <= MAX ( Sales[OrderDate] )` to the date table (evaluated at refresh) and use it as a filter, so charts do not show empty future months.
:::

:::exam Exam focus
“Implement time intelligence measures” is a core PL-300 skill. Know `TOTALYTD`, `DATESYTD` with a fiscal year end, `SAMEPERIODLASTYEAR`, `DATEADD`, `PARALLELPERIOD` and why they need a marked date table.
:::

## Exercise

+++ Month-over-month growth
Write a measure for month-over-month growth percentage.

**Solution:**

```dax
Sales PM =
CALCULATE ( [Total Sales], DATEADD ( 'Date'[Date], -1, MONTH ) )

Sales MoM % =
DIVIDE ( [Total Sales] - [Sales PM], [Sales PM] )
```

In a visual by month, January 2025 compares with December 2024 correctly because `DATEADD` shifts the dates in context, not the month number.
+++

@lesson rolling-periods | Rolling averages and custom periods | 18
summary: Moving totals and averages with DATESINPERIOD, last-N-days measures, and periods that time intelligence functions do not cover.

## Rolling 3-month total and average

```dax
Sales Rolling 3M =
CALCULATE (
    [Total Sales],
    DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -3, MONTH )
)

Sales Rolling 3M Avg =
DIVIDE (
    [Sales Rolling 3M],
    CALCULATE (
        DISTINCTCOUNT ( 'Date'[Year Month] ),
        DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -3, MONTH )
    )
)
```

`DATESINPERIOD ( dates, start, -3, MONTH )` returns the dates from three months before `start` up to `start`. Using `MAX ( 'Date'[Date] )` anchors the window to the last date in the current context (for example the last day of the month on the axis).

The average divides by the number of months in the window, which handles the first months of the data where fewer than three months exist. An alternative is `AVERAGEX ( DATESINPERIOD(…) grouped by month, [Total Sales] )`:

```dax
Sales Rolling 3M Avg (AVERAGEX) =
AVERAGEX (
    CALCULATETABLE (
        VALUES ( 'Date'[Year Month] ),
        DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -3, MONTH )
    ),
    [Total Sales]
)
```

## Last 30 days, relative to today or to the data

```dax
Sales Last 30 Days =
VAR EndDate = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )
RETURN
    CALCULATE (
        [Total Sales],
        DATESINPERIOD ( 'Date'[Date], EndDate, -30, DAY )
    )
```

Anchoring to the last date with data (rather than `TODAY()`) keeps the measure meaningful when data arrives with a lag, and makes it testable.

## Running total (cumulative)

```dax
Sales Running Total =
CALCULATE (
    [Total Sales],
    FILTER (
        ALLSELECTED ( 'Date'[Date] ),
        'Date'[Date] <= MAX ( 'Date'[Date] )
    )
)
```

This accumulates within the dates the user has selected. Replace `ALLSELECTED` with `ALL` to accumulate from the very first date regardless of slicers.

## Custom periods: weeks and 4-4-5 calendars

Standard time intelligence understands years, quarters, months and days. For ISO weeks, retail 4-4-5 calendars or fiscal weeks, add columns to the date table (for example `Fiscal Week Number`, a sequential `Week Index`) and shift with ordinary filters:

```dax
Sales Prior Week =
VAR CurrentWeek = MAX ( 'Date'[Week Index] )
RETURN
    CALCULATE (
        [Total Sales],
        REMOVEFILTERS ( 'Date' ),
        'Date'[Week Index] = CurrentWeek - 1
    )
```

A sequential index column (1, 2, 3 … across years) makes “previous” and “last N” calculations simple for any custom period. Recent Power BI releases also add calendar-based time intelligence that lets you define custom calendars in the model; check whether your version supports it.

## Exercise

+++ 12-month rolling total
Write a measure for the rolling 12-month sales total, and describe what it shows on a monthly line chart.

**Solution:**

```dax
Sales Rolling 12M =
CALCULATE (
    [Total Sales],
    DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -12, MONTH )
)
```

Each point shows the total of the past 12 months, which removes seasonality and shows the underlying trend. In the course data, the line rises steadily from early 2024 as sales grow year on year.
+++

@lesson semi-additive | Semi-additive measures: balances and inventory | 16
summary: Numbers you can add across products but not across time: closing balances, inventory levels and headcount.

Most measures are **additive**: you can sum them across any dimension. Some are **semi-additive**: they add across some dimensions but not time. Inventory on hand is the classic example. Summing month-end stock across 12 months gives a meaningless number; the year's value should be the **closing** balance (or an average).

## Closing balance

The supply chain data has `sc_inventory_snapshots.csv` with month-end `OnHandQty` per SKU per warehouse.

```dax
On Hand (sum) = SUM ( Inventory[OnHandQty] )

Closing Stock =
CALCULATE (
    [On Hand (sum)],
    LASTNONBLANK ( 'Date'[Date], [On Hand (sum)] )
)
```

`LASTNONBLANK` returns the last date in the current context for which the expression is not blank, which is the last snapshot date in the period. At month level that is the month end; at year level, the last month end of the year; for a partial year, the latest available snapshot.

`LASTDATE ( 'Date'[Date] )` is simpler but returns the last calendar date in context, which may have no snapshot (for example 31 December when the last snapshot was 30 November), giving a blank.

## Opening balance and average

```dax
Opening Stock =
CALCULATE (
    [On Hand (sum)],
    FIRSTNONBLANK ( 'Date'[Date], [On Hand (sum)] )
)

Average Stock =
AVERAGEX (
    VALUES ( 'Date'[Year Month] ),
    [Closing Stock]
)
```

## Headcount from start and end dates

When the data has start and end dates instead of snapshots (employees), count the rows *active* on the last date of the period:

```dax
Headcount =
VAR AsOf = MAX ( 'Date'[Date] )
RETURN
    CALCULATE (
        COUNTROWS ( Employee ),
        REMOVEFILTERS ( 'Date' ),
        Employee[HireDate] <= AsOf,
        OR ( ISBLANK ( Employee[TerminationDate] ), Employee[TerminationDate] > AsOf )
    )
```

`REMOVEFILTERS ( 'Date' )` removes the date filter so the active hire-date relationship does not restrict employees to those hired in the period. If the model has no active relationship between Date and Employee, it is not needed, but it is harmless.

:::exam Exam focus
PL-300 lists “create semi-additive measures”. Recognise balances, inventory and headcount, and the functions `LASTNONBLANK`, `LASTDATE`, `CLOSINGBALANCEMONTH` (and its quarter and year versions).
:::

## Exercise

+++ Inventory value
Write *Closing Stock Value* using the SKU unit cost from the Product table.

**Solution:**

```dax
Closing Stock Value =
CALCULATE (
    SUMX ( Inventory, Inventory[OnHandQty] * RELATED ( SCProduct[UnitCost] ) ),
    LASTNONBLANK ( 'Date'[Date], [On Hand (sum)] )
)
```

`SUMX` multiplies quantity by cost row by row, and the `LASTNONBLANK` filter keeps only the last snapshot in the period.
+++

@lesson ranking-topn | Ranking and Top N | 20
summary: RANKX and RANK, dense versus skip ties, dynamic Top N with a parameter, and the Top N plus Others pattern.

## RANKX

```dax
Product Rank =
RANKX (
    ALL ( Product[ProductName] ),
    [Total Sales],
    ,
    DESC,
    Dense
)
```

- The first argument is the table of items to rank against. `ALL ( Product[ProductName] )` ranks against all products; `ALLSELECTED` ranks among those visible after slicers.
- The second is the expression to rank by.
- The third (blank here) is an optional value to rank; usually omit it.
- `DESC` ranks the largest first; `Dense` gives 1, 2, 2, 3 for ties; `Skip` (default) gives 1, 2, 2, 4.

At the total row, `RANKX` ranks the grand total against individual products and returns 1, which is meaningless. Hide it:

```dax
Product Rank (clean) =
IF (
    ISINSCOPE ( Product[ProductName] ),
    RANKX ( ALLSELECTED ( Product[ProductName] ), [Total Sales], , DESC, Dense )
)
```

## RANK (window function)

Newer DAX offers `RANK`, which can break ties on several columns:

```dax
Product Rank (RANK) =
RANK (
    DENSE,
    ALLSELECTED ( Product[ProductName] ),
    ORDERBY ( [Total Sales], DESC )
)
```

## Top N with TOPN

`TOPN ( n, table, orderBy, order )` returns a table of the top rows.

```dax
Top 5 Products Sales =
CALCULATE (
    [Total Sales],
    TOPN ( 5, ALL ( Product[ProductName] ), [Total Sales], DESC )
)
```

For a simple visual, the **Top N filter** in the filter pane is often enough: drag `ProductName` to *Filters on this visual*, choose *Top N*, show items 5, by value *Total Sales*.

## Dynamic Top N with a parameter

1. **Modeling > New parameter > Numeric range**: name it *Top N*, minimum 3, maximum 20, increment 1, default 5, with *Add slicer to this page* ticked. This creates a table `'Top N'` with a measure `[Top N Value]`.
2. Create a flag measure and use it as a visual-level filter (*is 1*):

```dax
Show In Top N =
VAR R = RANKX ( ALLSELECTED ( Product[ProductName] ), [Total Sales], , DESC )
RETURN IF ( R <= [Top N Value], 1, 0 )
```

## Top N plus Others

Executives often want “top 5 and everything else”. You need an *Others* row that does not exist in Product, so create a small table of product names plus “Others” (in Power Query or DAX), relate it to nothing, and compute:

```dax
Sales Top N + Others =
VAR N = [Top N Value]
VAR CurrentName = SELECTEDVALUE ( ProductOthers[ProductName] )
VAR TopProducts = TOPN ( N, ALLSELECTED ( Product[ProductName] ), [Total Sales], DESC )
RETURN
    IF (
        CurrentName = "Others",
        CALCULATE ( [Total Sales], EXCEPT ( ALLSELECTED ( Product[ProductName] ), TopProducts ) ),
        IF (
            CurrentName IN TopProducts,
            CALCULATE ( [Total Sales], TREATAS ( { CurrentName }, Product[ProductName] ) )
        )
    )
```

`ProductOthers` holds every product name plus one row “Others”. The measure returns blank for products outside the top N, so they disappear from the visual.

## Exercise

+++ Rank within category
Write a measure that ranks products within their own category, so each category has its own number 1.

**Solution:**

```dax
Rank in Category =
IF (
    ISINSCOPE ( Product[ProductName] ),
    RANKX (
        CALCULATETABLE ( VALUES ( Product[ProductName] ), REMOVEFILTERS ( Product[ProductName] ) ),
        [Total Sales],
        ,
        DESC,
        Dense
    )
)
```

Removing only the product-name filter keeps the category filter from the matrix row, so products are ranked against others in the same category.
+++

@lesson calculation-groups | Calculation groups | 20
summary: Define time intelligence once and apply it to any measure, control format strings dynamically, and avoid measure explosion.

A model with 10 base measures and 8 time variations (YTD, PY, YoY…) needs 80 measures. **Calculation groups** let you define the 8 variations once as **calculation items** that apply to whichever measure is in the visual.

## Create a calculation group in Power BI Desktop

1. Go to **Model view**. In the **Model** (Model explorer) pane, select **Calculation groups > New calculation group**. (Or use the *Calculation group* button on the Home ribbon in Model view.)
2. Power BI may ask to turn on **Discourage implicit measures**. Accept: calculation groups only apply to explicit measures.
3. Rename the group to *Time Calc* and its column to *Calculation*.
4. Add calculation items:

```dax
// Current
SELECTEDMEASURE ()

// YTD
CALCULATE ( SELECTEDMEASURE (), DATESYTD ( 'Date'[Date] ) )

// PY
CALCULATE ( SELECTEDMEASURE (), SAMEPERIODLASTYEAR ( 'Date'[Date] ) )

// YoY
VAR Curr = SELECTEDMEASURE ()
VAR Prev = CALCULATE ( SELECTEDMEASURE (), SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
RETURN Curr - Prev

// YoY %
VAR Curr = SELECTEDMEASURE ()
VAR Prev = CALCULATE ( SELECTEDMEASURE (), SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
RETURN DIVIDE ( Curr - Prev, Prev )
```

5. Set the **Ordinal** of each item to control display order.
6. For *YoY %*, set a **dynamic format string** expression so it shows as a percentage while other items keep the base measure's format:

```dax
"0.0%"
```

For the other items, leave the format string empty (they inherit the measure's format), or use `SELECTEDMEASUREFORMATSTRING ()`.

## Using it

Put `Time Calc[Calculation]` on the columns of a matrix, any measure in Values, and you get Current, YTD, PY, YoY and YoY % for that measure. Or use the column in a slicer so users pick the variation.

## Things to know

- `SELECTEDMEASURE ()` refers to the measure being evaluated; `SELECTEDMEASURENAME ()` returns its name, so you can exclude measures: `IF ( SELECTEDMEASURENAME () = "Margin %", SELECTEDMEASURE (), … )`.
- If two calculation groups apply at once, **precedence** decides which is applied first.
- Calculation groups do not work with implicit measures (dragging a numeric column).
- In PBIP/TMDL, calculation groups are stored as text, which makes them easy to review and copy between models.

:::exam Exam focus
PL-300 now includes “create calculation groups”. Know that items use `SELECTEDMEASURE`, that implicit measures are discouraged, and the role of format string expressions and precedence.
:::

## Exercise

+++ A currency-free group
Add a calculation item *Rolling 3M* to the Time Calc group.

**Solution:**

```dax
CALCULATE (
    SELECTEDMEASURE (),
    DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -3, MONTH )
)
```
+++

@lesson field-parameters | Field parameters and dynamic measures | 14
summary: Let report users swap the measure or the dimension in a visual, without bookmarks or dozens of duplicate visuals.

**Field parameters** let users choose which fields a visual uses.

## Create a measure switcher

1. **Modeling > New parameter > Fields**.
2. Name it *Metric*. Add the measures *Total Sales*, *Gross Margin*, *Order Count* and *Total Quantity*.
3. Keep *Add slicer to this page* ticked and select **Create**.
4. Build a line chart with `'Date'[Year Month]` on the X-axis and the **Metric** parameter field on the Y-axis.

The slicer now switches the chart between measures. The generated table looks like this:

```dax
Metric = {
    ( "Total Sales", NAMEOF ( [Total Sales] ), 0 ),
    ( "Gross Margin", NAMEOF ( [Gross Margin] ), 1 ),
    ( "Order Count", NAMEOF ( [Order Count] ), 2 ),
    ( "Total Quantity", NAMEOF ( [Total Quantity] ), 3 )
}
```

You can edit this DAX to rename items or change their order.

## Dimension switcher

Create another field parameter with columns (`Product[Category]`, `Store[Region]`, `Customer[Segment]`) and put it on a bar chart's axis. Users choose how to break down the numbers.

## Field parameters versus alternatives

| Need | Use |
|---|---|
| Swap measures or columns in the same visual | Field parameters |
| Same measure, different time calculations | Calculation groups |
| Swap whole layouts or chart types | Bookmarks with buttons |
| A measure that changes logic based on a slicer | `SWITCH ( SELECTEDVALUE ( … ) )` over a disconnected table |

The older disconnected-table pattern is still useful when you need custom logic:

```dax
Selected Metric Value =
SWITCH (
    SELECTEDVALUE ( MetricPicker[Metric], "Sales" ),
    "Sales", [Total Sales],
    "Margin", [Gross Margin],
    "Orders", [Order Count]
)
```

Its weakness: the result has one format string, so mixing currency and counts needs a dynamic format string on the measure.

## Exercise

+++ Dynamic title
Write a measure that produces the title “Sales by Region” or “Order Count by Category” depending on the selections in the Metric and Dimension field parameters.

**Solution:** field parameter tables have a display column with the item names (by default named after the parameter, for example `Metric[Metric]`).

```dax
Chart Title =
SELECTEDVALUE ( Metric[Metric], "Metric" ) & " by " & SELECTEDVALUE ( Dimension[Dimension], "Dimension" )
```

Apply it with **Format > Title > Text > fx**.
+++

@lesson window-functions | Window functions and visual calculations | 20
summary: OFFSET, WINDOW and INDEX for previous, moving and first or last calculations, and visual calculations for quick, visual-level maths.

## Window functions

DAX window functions work like SQL window functions: they find rows relative to the current one in an ordered set.

- `OFFSET ( delta, relation, orderBy, … )`: a row a number of positions before or after.
- `WINDOW ( from, fromType, to, toType, relation, orderBy, … )`: a range of rows.
- `INDEX ( position, relation, orderBy, … )`: a row at an absolute position (1 is first, −1 is last).

They return tables, so you use them as `CALCULATE` filters.

### Previous month (by the month on the axis)

```dax
Sales Previous Month (OFFSET) =
CALCULATE (
    [Total Sales],
    OFFSET (
        -1,
        ALLSELECTED ( 'Date'[Year Month], 'Date'[Year Month Number] ),
        ORDERBY ( 'Date'[Year Month Number], ASC )
    )
)
```

### Three-month moving average

```dax
Sales 3M Moving Avg (WINDOW) =
AVERAGEX (
    WINDOW (
        -2, REL, 0, REL,
        ALLSELECTED ( 'Date'[Year Month], 'Date'[Year Month Number] ),
        ORDERBY ( 'Date'[Year Month Number], ASC )
    ),
    [Total Sales]
)
```

`-2, REL, 0, REL` means “from two rows before the current row to the current row”.

### Best month so far

```dax
Best Month Sales =
CALCULATE (
    [Total Sales],
    INDEX (
        1,
        ALLSELECTED ( 'Date'[Year Month], 'Date'[Year Month Number] ),
        ORDERBY ( [Total Sales], DESC )
    )
)
```

Window functions also take `PARTITIONBY`, to restart the sequence (for example per year), and handle custom orderings that classic time intelligence cannot.

## Visual calculations

**Visual calculations** are DAX calculations defined on a visual and evaluated on the data already in it, like formulas on a pivot table. Select a visual and choose **New calculation** (Home ribbon) to open the visual calculations editor.

```dax
Running total = RUNNINGSUM ( [Total Sales] )
Moving avg 3 = MOVINGAVERAGE ( [Total Sales], 3 )
vs previous = [Total Sales] - PREVIOUS ( [Total Sales] )
% of parent = DIVIDE ( [Total Sales], COLLAPSE ( [Total Sales], ROWS ) )
```

They are simpler than model measures because they work on the visual's own grid, but they live only in that visual and cannot be reused. Use measures for business logic you need everywhere, and visual calculations for presentation-specific maths. PL-300 includes “create visual calculations by using DAX”.

## Exercise

+++ Month-over-month change with OFFSET
Using the previous-month measure, write a month-over-month change percentage measure.

**Solution:**

```dax
Sales MoM % (OFFSET) =
VAR Curr = [Total Sales]
VAR Prev = [Sales Previous Month (OFFSET)]
RETURN DIVIDE ( Curr - Prev, Prev )
```
+++

@lesson virtual-tables | Virtual tables and table functions | 20
summary: SUMMARIZECOLUMNS, ADDCOLUMNS, SUMMARIZE, VALUES, TREATAS, GENERATESERIES and how to build calculated tables and complex measures.

Many advanced measures build a temporary (**virtual**) table, then aggregate it. Learn these table functions and you can express almost any business rule.

## The key table functions

| Function | Returns |
|---|---|
| `VALUES ( col )` / `DISTINCT ( col )` | Distinct values visible in context (`VALUES` may include the blank row) |
| `ALL ( … )`, `ALLSELECTED ( … )` | Values ignoring some filters |
| `FILTER ( table, cond )` | Rows meeting a condition |
| `ADDCOLUMNS ( table, "Name", expr )` | The table plus calculated columns |
| `SELECTCOLUMNS ( table, "Name", expr )` | Only the listed columns |
| `SUMMARIZE ( table, groupCols… )` | Distinct combinations of columns (use with ADDCOLUMNS for values) |
| `SUMMARIZECOLUMNS ( groupCols…, filters…, "Name", expr )` | Grouped results with measures; what visuals generate |
| `TOPN`, `GENERATESERIES`, `CALENDAR`, `DATATABLE`, `UNION`, `EXCEPT`, `INTERSECT`, `CROSSJOIN`, `TREATAS` | Specialised tables |

## Example: customers who bought more than once

```dax
Repeat Customers =
VAR CustOrders =
    ADDCOLUMNS (
        VALUES ( Customer[CustomerKey] ),
        "@Orders", CALCULATE ( DISTINCTCOUNT ( Sales[OrderID] ) )
    )
RETURN
    COUNTROWS ( FILTER ( CustOrders, [@Orders] > 1 ) )
```

Prefixing virtual column names with `@` is a convention that distinguishes them from model columns.

## Example: new customers in the period

A customer is *new* if their first purchase ever falls within the current period.

```dax
New Customers =
VAR PeriodStart = MIN ( 'Date'[Date] )
VAR PeriodEnd = MAX ( 'Date'[Date] )
VAR FirstPurchase =
    ADDCOLUMNS (
        VALUES ( Sales[CustomerKey] ),
        "@First", CALCULATE ( MIN ( Sales[OrderDate] ), REMOVEFILTERS ( 'Date' ) )
    )
RETURN
    COUNTROWS ( FILTER ( FirstPurchase, [@First] >= PeriodStart && [@First] <= PeriodEnd ) )
```

## Calculated tables

Virtual tables can also be materialised as calculated tables (**Modeling > New table**), for example a summary for a specific visual, or a bridge:

```dax
Category Year Summary =
SUMMARIZECOLUMNS (
    Product[Category],
    'Date'[Year],
    "Sales", [Total Sales],
    "Orders", [Order Count]
)
```

Use calculated tables sparingly: they are recalculated at refresh, use memory, and are not filtered by slicers at query time.

## What-if tables with GENERATESERIES

```dax
Price Change = GENERATESERIES ( -0.2, 0.2, 0.05 )
```

A numeric range parameter creates this for you, plus a measure that reads the selected value.

## Exercise

+++ Average days between orders
Write a measure for the average number of days between a customer's first and last order, across customers with at least two orders.

**Solution:**

```dax
Avg Customer Lifespan (days) =
VAR T =
    ADDCOLUMNS (
        VALUES ( Sales[CustomerKey] ),
        "@First", CALCULATE ( MIN ( Sales[OrderDate] ) ),
        "@Last", CALCULATE ( MAX ( Sales[OrderDate] ) ),
        "@Orders", CALCULATE ( DISTINCTCOUNT ( Sales[OrderID] ) )
    )
RETURN
    AVERAGEX ( FILTER ( T, [@Orders] >= 2 ), [@Last] - [@First] )
```
+++

@lesson dax-query-view | The DAX query view | 14
summary: Run DAX queries inside Power BI Desktop to test measures, inspect tables and debug, with EVALUATE, DEFINE and quick queries.

The **DAX query view** (the fourth icon on the left in Power BI Desktop) lets you write **queries**, not just measures. A query returns a table, which makes it perfect for testing.

## EVALUATE

Every query starts with `EVALUATE` followed by a table expression:

```dax
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Year],
    Product[Category],
    "Sales", [Total Sales],
    "Margin %", [Gross Margin %]
)
ORDER BY 'Date'[Year], [Sales] DESC
```

Select **Run** (or press <kbd>F5</kbd>) to see the results grid.

## DEFINE: test a measure before you create it

```dax
DEFINE
    MEASURE Sales[Test Avg Order] =
        DIVIDE ( [Total Sales], DISTINCTCOUNT ( Sales[OrderID] ) )
    VAR Years = { 2024, 2025 }
EVALUATE
CALCULATETABLE (
    SUMMARIZECOLUMNS ( 'Date'[Year], "Avg Order", [Test Avg Order] ),
    TREATAS ( Years, 'Date'[Year] )
)
```

If the result looks right, the view shows a CodeLens link **Update model: Add new measure** above the `MEASURE` line, which adds it to the model.

## Quick queries

Right-click a table or measure in the Data pane in DAX query view and choose **Quick queries**: *Show top 100 rows*, *Show column statistics*, *Define all measures in this table* and more. *Define with references* writes out a measure and every measure it depends on, which is excellent for debugging.

## Copilot in the DAX query view

With Copilot enabled, you can describe a query in natural language and Copilot writes DAX, or ask it to explain a query. Always read and test generated DAX.

## Debugging technique

To debug a measure that is wrong in one cell of a visual, reproduce that cell's filter context in a query:

```dax
EVALUATE
CALCULATETABLE (
    ROW ( "Sales", [Total Sales], "PY", [Sales PY], "YoY %", [Sales YoY %] ),
    'Date'[Year] = 2025,
    Store[Region] = "South"
)
```

Also use **Performance Analyzer > Copy query** to get the exact DAX a visual sends, then paste it here.

## Exercise

+++ Top 3 products per category
Write a query that returns the top three products by sales in each category.

**Solution:**

```dax
EVALUATE
GENERATE (
    VALUES ( Product[Category] ),
    TOPN (
        3,
        CALCULATETABLE ( VALUES ( Product[ProductName] ) ),
        [Total Sales], DESC
    )
)
```

`GENERATE` evaluates the second table once per category, and `CALCULATETABLE` performs context transition so only that category's products are considered. Add `ADDCOLUMNS` to show the sales value.
+++

@lesson performance-tuning | Performance tuning with Performance Analyzer, DAX Studio and VertiPaq Analyzer | 22
summary: Find the slow visual, the slow measure and the expensive column, then fix them with proven patterns.

A report that takes ten seconds per click will not be used, however good its numbers. Tune in this order: **model first, then DAX, then visuals**.

## Step 1: Performance Analyzer

1. **Optimize > Performance analyzer > Start recording**.
2. Select **Refresh visuals**.
3. Expand each visual: time is split into **DAX query**, **Visual display** and **Other** (waiting for other visuals, preparing queries).

Long *DAX query* times point to the model or measures. Long *Visual display* times point to too many data points or complex custom visuals. Long *Other* usually means too many visuals on the page.

Use **Copy query** on a slow visual and paste it into the DAX query view or DAX Studio.

## Step 2: DAX Studio

[DAX Studio](https://daxstudio.org) is a free tool that connects to your open Power BI file (**External Tools** ribbon, or connect from DAX Studio).

- Turn on **Server Timings** and run the query. Look at the split between the **storage engine** (SE, fast, multi-threaded scans of compressed data) and the **formula engine** (FE, single-threaded, evaluates complex logic).
- High FE time usually means row-by-row iteration over large tables or heavy context transition. Many SE queries in a sequence (“callbacks”) also signal FE-heavy logic.

## Step 3: VertiPaq Analyzer

In DAX Studio, **Advanced > View Metrics** shows table and column sizes, cardinality and relationship details. Sort columns by size; the top few usually explain most of the model. Check relationships for high-cardinality keys and referential integrity violations.

## Common fixes

| Symptom | Fix |
|---|---|
| Huge model, slow everything | Remove unused high-cardinality columns; split date/time; reduce granularity |
| Slow measure with `FILTER ( FactTable, … )` | Filter columns instead: `CALCULATE ( [M], Fact[Col] = x )` |
| Repeated sub-expressions | Store them in variables |
| `SUMX ( Fact, [Measure] )` | Iterate a dimension or use columns directly |
| `IF` inside iterators producing blanks | Push filters outside the iterator |
| Many-to-many and bidirectional relationships | Use single direction and `TREATAS` / `CROSSFILTER` in specific measures |
| Visual with 50,000 points | Aggregate, add Top N, or use a different visual |
| 30 visuals on one page | Split pages, use drill-through, combine cards into one multi-row card |

## Tabular Editor and the Best Practice Analyzer

Tabular Editor (version 2 is free) connects to your model and runs the **Best Practice Analyzer**, a rule set that flags problems such as floating-point keys, unused columns, missing format strings and bidirectional relationships. In PBIP projects you can run these checks as part of a Git workflow.

## Exercise

+++ Rewrite for speed
Rewrite this measure to be faster: `High Value Sales = CALCULATE ( [Total Sales], FILTER ( Sales, Sales[SalesAmount] > 10000 && Sales[Channel] = "Online" ) )`.

**Solution:**

```dax
High Value Sales =
CALCULATE (
    [Total Sales],
    Sales[SalesAmount] > 10000,
    Sales[Channel] = "Online"
)
```

Column filters are applied by the storage engine without iterating the whole fact table in the formula engine. Note one subtle difference: column filters replace existing filters on those two columns, whereas `FILTER ( Sales, … )` keeps them. Wrap them in `KEEPFILTERS` if you need identical semantics.
+++

@quiz
Q: Which expression returns fiscal year-to-date sales for a fiscal year ending 31 March?
- TOTALYTD([Total Sales], 'Date'[Date], "4-1")
* CALCULATE([Total Sales], DATESYTD('Date'[Date], "3-31"))
- CALCULATE([Total Sales], DATEADD('Date'[Date], -3, MONTH))
- SAMEPERIODLASTYEAR('Date'[Date], "3-31")
E: The optional year_end_date argument of DATESYTD (and TOTALYTD) is the last day of the fiscal year, here "3-31".

Q: What does DATESINPERIOD('Date'[Date], MAX('Date'[Date]), -3, MONTH) return?
* The dates in the three months ending on the last date in the current context
- The first three dates of the month
- Dates three months in the future
- The same period three years ago
E: DATESINPERIOD returns a contiguous range of dates of the given length, ending (for a negative interval) at the start date.

Q: Inventory snapshots exist at each month end. Which measure gives the correct value for a full year?
- SUM(Inventory[OnHandQty])
- AVERAGE(Inventory[OnHandQty])
* CALCULATE(SUM(Inventory[OnHandQty]), LASTNONBLANK('Date'[Date], CALCULATE(SUM(Inventory[OnHandQty]))))
- MAX(Inventory[OnHandQty])
E: Inventory is semi-additive: across time you take the closing balance, the value at the last date with data in the period.

Q: In RANKX, what does the Dense option do with ties?
- Skips the next rank after a tie (1, 2, 2, 4)
* Gives the next rank without gaps (1, 2, 2, 3)
- Breaks ties randomly
- Excludes tied items
E: Dense ranking continues with the next integer after ties. Skip (the default) leaves gaps.

Q: What does SELECTEDMEASURE() refer to inside a calculation item?
- The first measure in the model
* The measure currently being evaluated in the visual
- A measure chosen in a slicer
- The measure with the same name as the item
E: Calculation items wrap whatever measure the visual evaluates, which SELECTEDMEASURE returns.

Q: A report must let users switch a chart between Sales, Margin and Orders with a slicer, while keeping each measure's own format. What is the simplest feature?
- Calculation groups
* Field parameters
- Bookmarks
- Drill-through
E: Field parameters swap the fields used by a visual, and each measure keeps its own format string.

Q: Which window function returns rows relative to the current row, for example the previous month?
- INDEX
* OFFSET
- RANKX
- TOPN
E: OFFSET returns a row a given number of positions away in an ordered relation. INDEX returns a row at an absolute position.

Q: Performance Analyzer shows a visual with 3 seconds of DAX query time and 50 ms of visual display. Where should you look first?
* The model and the measures used by the visual
- The visual's formatting options
- The report theme
- The number of pages in the report
E: DAX query time is spent by the engine computing the result, so optimise the model and the DAX first.

Q: Which tool shows the size and cardinality of every column in a model?
- Performance Analyzer
- Quick measures
* VertiPaq Analyzer (in DAX Studio)
- Q&A
E: VertiPaq Analyzer, available in DAX Studio and Tabular Editor, reports storage statistics per table and column.

Q: Select the TWO statements about visual calculations that are true.
* They are evaluated on the data already in a visual
- They can be reused in any visual in the model
* Functions such as RUNNINGSUM and MOVINGAVERAGE are available
- They replace the need for a date table
E: Visual calculations live in one visual and work on its grid, using helper functions like RUNNINGSUM, MOVINGAVERAGE and PREVIOUS. They are not reusable model measures.
