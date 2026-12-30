@module 05-dax-fundamentals
title: DAX fundamentals
short: DAX fundamentals
summary: Calculated columns versus measures, row context and filter context, CALCULATE, context transition, iterators, the ALL family of functions, variables, DIVIDE, RELATED and SWITCH.
outcomes: Decide when to use a calculated column, a measure or a calculated table | Explain row context, filter context and context transition with examples | Write CALCULATE expressions that add, replace and remove filters | Use iterators such as SUMX and AVERAGEX correctly | Write readable DAX with variables, DIVIDE and SWITCH
@lesson dax-intro | DAX syntax, measures and calculated columns | 18
summary: How DAX formulas are written, the difference between calculated columns, measures and calculated tables, and quick measures.

DAX (Data Analysis Expressions) is the formula language of Power BI, Analysis Services and Power Pivot. It looks like Excel formulas but works on tables and columns.

## Syntax basics

```dax
Total Sales = SUM ( Sales[SalesAmount] )
```

- `Total Sales` is the name. Names can contain spaces.
- `SUM` is a function; arguments go in parentheses, separated by commas.
- `Sales[SalesAmount]` is a fully qualified column reference: table name, then column name in square brackets. Table names with spaces or reserved words need single quotes: `'Date'[Year]`.
- Measures are referenced **without** a table name: `[Total Sales]`. Columns are referenced **with** one. This convention makes formulas easy to read.
- Comments: `//` or `--` for a line, `/* … */` for a block.
- Operators: `+ - * /`, `&` (text concatenation), `&&` (and), `||` (or), `=`, `<>`, `<`, `>`, `IN { … }`.

## Three kinds of DAX calculation

| Aspect | Calculated column | Measure | Calculated table |
|---|---|---|---|
| Evaluated | At refresh, once per row | At query time, for every cell of a visual | At refresh |
| Stored | Yes, uses memory | No | Yes |
| Context | Row context | Filter context | Filter-free |
| Typical use | Attributes to slice or filter by (age band, price tier) | Aggregations that respond to filters (sales, margin %) | Date tables, helper tables, bridges |

The golden rule: **if you want to put it on an axis, a slicer or a filter, it is a column; if you want to aggregate it, it is a measure.**

```dax
// Calculated column on Product: a static attribute
Price Band =
SWITCH (
    TRUE (),
    Product[UnitPrice] < 1000, "Under ₹1k",
    Product[UnitPrice] < 5000, "₹1k–5k",
    "₹5k and over"
)

// Measure: responds to every filter
Gross Margin % =
DIVIDE ( SUM ( Sales[SalesAmount] ) - SUM ( Sales[TotalCost] ), SUM ( Sales[SalesAmount] ) )
```

:::mistake A margin column summed up
A calculated column `Margin % = DIVIDE(Sales[SalesAmount] - Sales[TotalCost], Sales[SalesAmount])` looks fine per row, but in a visual Power BI sums (or averages) the row percentages, which is wrong. Ratios belong in measures.
:::

## Quick measures

Right-click a table > **New quick measure** generates DAX for common patterns: running totals, year-over-year change, weighted averages and more. They are great for learning: read the DAX they produce. Some tenants also offer Copilot to suggest measures from a description.

## Formatting your DAX

Readable DAX has one function per line for complex formulas, consistent indentation and spaces inside parentheses. The free *DAX Formatter* by SQLBI and the formatting option in the DAX query view do it for you.

## Exercise

+++ Column or measure?
Decide for each: (a) customer age band; (b) average order value; (c) number of distinct customers; (d) product profit flag (“High margin” if list margin is over 40%).

**Answers:** (a) column, because you slice by it; (b) measure; (c) measure (`DISTINCTCOUNT`); (d) column, because it is a static attribute of each product used to filter or group.
+++

@lesson evaluation-contexts | Row context and filter context | 24
summary: The two contexts that decide every DAX result. If you master one idea in this course, make it this one.

Every DAX expression is evaluated in a **context**. Understanding the two kinds is the difference between guessing and knowing.

## Filter context

**Filter context** is the set of filters active when a measure is evaluated. It comes from:

- Rows and columns of the visual (the cell for *Electronics* in *2025*).
- Slicers and the filter pane.
- Cross-filtering from other visuals.
- Row-level security.
- Filters added by `CALCULATE` inside the formula.

<figure class="diagram">
<svg viewBox="0 0 720 250" role="img" aria-labelledby="fc-t fc-d">
<title id="fc-t">Filter context for one matrix cell</title>
<desc id="fc-d">A matrix cell for Electronics in 2025 with the Online slicer selected gets three filters, which flow through relationships to the Sales table before SUM runs.</desc>
<rect class="d-box" x="20" y="20" width="200" height="40" rx="4"/><text x="120" y="45" text-anchor="middle" class="d-small">Slicer: Channel = Online</text>
<rect class="d-box" x="20" y="80" width="200" height="40" rx="4"/><text x="120" y="105" text-anchor="middle" class="d-small">Row: Category = Electronics</text>
<rect class="d-box" x="20" y="140" width="200" height="40" rx="4"/><text x="120" y="165" text-anchor="middle" class="d-small">Column: Year = 2025</text>
<line class="d-line" x1="222" y1="40" x2="330" y2="110"/><line class="d-line" x1="222" y1="100" x2="330" y2="115"/><line class="d-line" x1="222" y1="160" x2="330" y2="120"/>
<rect class="d-fact" x="330" y="80" width="170" height="70" rx="6"/><text x="415" y="108" text-anchor="middle" class="d-title">Sales rows</text><text x="415" y="128" text-anchor="middle" class="d-small">that match all three</text>
<line class="d-line" x1="502" y1="115" x2="560" y2="115"/>
<rect class="d-box" x="560" y="80" width="140" height="70" rx="6"/><text x="630" y="108" text-anchor="middle" class="d-title">SUM</text><text x="630" y="128" text-anchor="middle" class="d-small">= the cell value</text>
<text x="20" y="225" class="d-small">The same measure gives a different number in every cell because every cell has a different filter context.</text>
</svg>
<figcaption>Filters on dimensions travel along relationships to the fact table, then the aggregation runs on the remaining rows.</figcaption>
</figure>

## Row context

**Row context** means “the current row”. It exists:

- In a **calculated column**: the formula runs once per row, and `Sales[Quantity]` refers to the value in that row.
- Inside an **iterator** such as `SUMX`, `FILTER` or `ADDCOLUMNS`, which loops over a table.

Row context does **not** filter anything by itself. This is the most common misunderstanding.

## Seeing the difference

Add this calculated column to the Product table:

```dax
Product Sales (wrong) = SUM ( Sales[SalesAmount] )
```

Every product shows the **same** number: total sales for the whole table. Why? The calculated column has a row context on Product, but `SUM` is not affected by row context, and there is no filter context. So it sums all Sales.

Now try:

```dax
Product Sales = CALCULATE ( SUM ( Sales[SalesAmount] ) )
```

Each product now shows its own sales. `CALCULATE` performs **context transition**: it turns the current row context into an equivalent filter context (`Product[ProductKey] = this product`, and every other column of the row), and that filter flows through the relationship to Sales. You will study this in the next two lessons.

## RELATED goes the other way

In a calculated column on **Sales** (the many side), `RELATED ( Product[Category] )` fetches the category of the current row's product, following the relationship from many to one. From the one side, `RELATEDTABLE ( Sales )` returns the related rows.

## Mental model

When you read a measure, ask two questions:

1. **What filters are active?** (filter context: from the visual, slicers and CALCULATE)
2. **Is there a current row?** (row context: in a calculated column or an iterator)

## Exercise

+++ Predict the results
In a matrix with `Store[Region]` on rows, what do these measures return for the *South* row? (a) `SUM ( Sales[SalesAmount] )`; (b) `COUNTROWS ( Store )`; (c) `COUNTROWS ( ALL ( Store ) )`.

**Answers:** (a) sales of South stores only; (b) the number of South stores (4), because the row filters Store; (c) the total number of stores (17), because `ALL` removes the filter.
+++

@lesson calculate | CALCULATE: the most important function | 26
summary: How CALCULATE modifies filter context: adding filters, replacing them, removing them and keeping them.

`CALCULATE` evaluates an expression in a **modified filter context**.

```dax
CALCULATE ( <expression>, <filter1>, <filter2>, … )
```

## Adding a filter

```dax
Online Sales =
CALCULATE ( [Total Sales], Sales[Channel] = "Online" )
```

In a matrix by Region, each row shows online sales for that region. The filter `Sales[Channel] = "Online"` is **added** to the existing context.

## Filters replace filters on the same column

Here is the subtle part. A simple filter argument like `Product[Category] = "Electronics"` is shorthand for:

```dax
FILTER ( ALL ( Product[Category] ), Product[Category] = "Electronics" )
```

It removes any existing filter on `Product[Category]` and applies its own. So in a matrix by Category:

```dax
Electronics Sales =
CALCULATE ( [Total Sales], Product[Category] = "Electronics" )
```

…returns Electronics sales on **every** row, including the *Fashion* row, because the row's category filter is overwritten.

## Keeping existing filters with KEEPFILTERS

To intersect instead of overwrite:

```dax
Electronics Sales (kept) =
CALCULATE ( [Total Sales], KEEPFILTERS ( Product[Category] = "Electronics" ) )
```

Now the *Fashion* row shows blank (Fashion ∩ Electronics is empty), and the *Electronics* row shows its sales.

## Several filters are combined with AND

```dax
Online Electronics 2025 =
CALCULATE (
    [Total Sales],
    Sales[Channel] = "Online",
    Product[Category] = "Electronics",
    'Date'[Year] = 2025
)
```

For OR conditions on the same column use `IN` or `||`: `Product[Category] IN { "Electronics", "Fashion" }`. OR conditions across columns of **different** tables need a table filter that contains both columns, for example a `CROSSJOIN` of the visible values:

```dax
Online or Electronics =
CALCULATE (
    [Total Sales],
    FILTER (
        CROSSJOIN ( VALUES ( Sales[Channel] ), VALUES ( Product[Category] ) ),
        Sales[Channel] = "Online" || Product[Category] = "Electronics"
    )
)
```

## Removing filters

`REMOVEFILTERS` (or `ALL`) as a filter argument removes filters:

```dax
All Category Sales =
CALCULATE ( [Total Sales], REMOVEFILTERS ( Product[Category] ) )

% of Category Total =
DIVIDE ( [Total Sales], [All Category Sales] )
```

## Evaluation order in one sentence

`CALCULATE` first evaluates its filter arguments in the original context, performs context transition if there is a row context, applies the modifiers (`REMOVEFILTERS`, `USERELATIONSHIP`, `KEEPFILTERS`…) and the new filters, then evaluates the expression in the resulting context.

:::exam Exam focus
“Use the CALCULATE function” is an explicit PL-300 skill. Expect questions on percentage of total, filtering to a specific value, and the difference between filter arguments that replace filters and `KEEPFILTERS`.
:::

## Exercise

+++ Percentage of region
Write a measure that shows each city's share of its region's sales in a matrix with Region and City on rows.

**Solution:**

```dax
% of Region =
DIVIDE (
    [Total Sales],
    CALCULATE ( [Total Sales], REMOVEFILTERS ( Store[City] ) )
)
```

Removing only the City filter keeps the Region filter, so the denominator is the region total. `ALLEXCEPT ( Store, Store[Region] )` also works but removes filters from every other Store column, which matters if a slicer on another Store column is used.
+++

@lesson iterators | Iterators and context transition | 24
summary: SUMX, AVERAGEX, COUNTX, MAXX and friends; why iterators exist, and what happens when you call a measure inside one.

## Why iterators?

`SUM` adds up one column. But what if the value you need does not exist as a column, like *quantity × price* per row? An **iterator** loops over a table, evaluates an expression for each row (in row context), then aggregates:

```dax
Gross Sales =
SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] )
```

Iterators end in X: `SUMX`, `AVERAGEX`, `MINX`, `MAXX`, `COUNTX`, `CONCATENATEX`, `RANKX`, `PRODUCTX`, plus `FILTER`, `ADDCOLUMNS` and `SELECTCOLUMNS`, which also iterate.

In fact `SUM ( Sales[SalesAmount] )` is internally `SUMX ( Sales, Sales[SalesAmount] )`.

## Iterating a dimension

Average sales **per customer** (not per order line):

```dax
Avg Sales per Customer =
AVERAGEX ( VALUES ( Customer[CustomerKey] ), [Total Sales] )
```

`VALUES ( Customer[CustomerKey] )` returns the customers visible in the current filter context. For each one, `[Total Sales]` is evaluated. And here is the key: because `[Total Sales]` is a **measure**, it is automatically wrapped in `CALCULATE`, so **context transition** happens. The current customer row becomes a filter, and `[Total Sales]` returns that customer's sales.

## Context transition, precisely

When `CALCULATE` (explicitly, or implicitly around a measure reference) runs inside a row context, it converts **every column of the current row** into a filter. Two consequences:

1. **It is what makes per-row measure calls work.** `SUMX ( Customer, [Total Sales] )` gives each customer's sales.
2. **It can be expensive and surprising on fact tables.** `SUMX ( Sales, [Total Sales] )` filters Sales by every column of each row. If two rows are identical in every column, each sees both rows, and the result double-counts. Iterate dimensions or keys, not fact tables, when calling measures.

:::mistake Calling measures over a fact table
`SUMX ( Sales, [Total Sales] )` looks harmless but performs context transition for millions of rows and can double-count duplicate rows. Use `SUMX ( Sales, Sales[SalesAmount] )` (a column, no context transition) or iterate a dimension.
:::

## The average of averages, revisited

```dax
Avg Order Value =
DIVIDE ( [Total Sales], DISTINCTCOUNT ( Sales[OrderID] ) )

Avg of Monthly Sales =
AVERAGEX ( VALUES ( 'Date'[Year Month] ), [Total Sales] )
```

The first is the true average per order. The second is the average monthly sales across the months in context, a different and equally valid question. Choosing the iterator is choosing the question.

## Exercise

+++ Margin over a dimension
Write a measure that counts how many products have a gross margin above 40% in the current filter context.

**Solution:**

```dax
Gross Margin % =
DIVIDE ( [Total Sales] - SUM ( Sales[TotalCost] ), [Total Sales] )

High Margin Products =
COUNTROWS (
    FILTER ( VALUES ( Product[ProductKey] ), [Gross Margin %] > 0.4 )
)
```

`FILTER` iterates the visible products; the measure call performs context transition so each product's margin is calculated separately.
+++

@lesson filter-functions | FILTER, ALL, ALLEXCEPT, ALLSELECTED and REMOVEFILTERS | 22
summary: The table functions that shape filter context, and when to use each one.

## FILTER

`FILTER ( <table>, <condition> )` returns the rows of a table that meet a condition. It iterates row by row, so it is flexible but can be slow on large tables.

```dax
Large Orders Sales =
CALCULATE (
    [Total Sales],
    FILTER ( Sales, Sales[SalesAmount] > 20000 )
)
```

**Best practice:** filter **columns**, not entire tables, when you can. This is equivalent and faster:

```dax
Large Orders Sales =
CALCULATE ( [Total Sales], Sales[SalesAmount] > 20000 )
```

Use `FILTER` when the condition involves a measure (`[Total Sales] > 100000`) or several columns with OR logic.

## ALL and REMOVEFILTERS

- `ALL ( Table )` returns all rows of a table, ignoring filters. As a CALCULATE argument it removes all filters from the table.
- `ALL ( Table[Column] )` returns the distinct values of a column ignoring filters.
- `REMOVEFILTERS ( … )` does the same as `ALL` when used as a CALCULATE modifier, and its name says what it does. Prefer it for readability. Unlike `ALL`, it cannot be used as a table expression.

```dax
% of Grand Total =
DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], REMOVEFILTERS () ) )
```

`REMOVEFILTERS ()` with no arguments removes filters from every table. Beware: that includes slicers.

## ALLEXCEPT

`ALLEXCEPT ( Table, Table[Col1], … )` removes filters from every column of a table except those listed.

```dax
% of Region (ALLEXCEPT) =
DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], ALLEXCEPT ( Store, Store[Region] ) ) )
```

## ALLSELECTED

`ALLSELECTED` removes filters coming from **inside the visual** (rows, columns) but keeps filters from **outside** (slicers, page filters). It answers “percentage of what the user has selected”.

```dax
% of Selected =
DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], ALLSELECTED ( Product[Category] ) ) )
```

If the user selects two of four categories in a slicer, the two rows add up to 100%.

## Choosing between them

| Goal | Use |
|---|---|
| % of grand total, ignoring every filter | `REMOVEFILTERS ()` or `ALL ( Table )` |
| % of total for one dimension, keeping slicers on others | `REMOVEFILTERS ( Product[Category] )` |
| % of parent (city within region) | `REMOVEFILTERS ( Store[City] )` or `ALLEXCEPT` |
| % of what the user selected | `ALLSELECTED` |
| Rows meeting a condition involving a measure | `FILTER ( VALUES ( … ), [Measure] > x )` |

## Exercise

+++ Three percentages
In a matrix with `Product[Category]` on rows and a slicer on `Store[Region]` set to *South*, write measures for: (a) share of South's total; (b) share of all regions' total; (c) share of the categories selected in a category slicer.

**Solution:**

```dax
% of Region Total = DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], REMOVEFILTERS ( Product[Category] ) ) )

% of Company Total = DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], REMOVEFILTERS () ) )

% of Selected Categories = DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], ALLSELECTED ( Product[Category] ) ) )
```

Note that (b) still shows South's Electronics sales in the numerator, divided by every region and category: it is South Electronics' share of the whole company.
+++

@lesson variables-divide-switch | Variables, DIVIDE, RELATED, SWITCH and readable DAX | 20
summary: Write DAX that is correct, fast and easy to read: VAR and RETURN, safe division, lookups and multi-branch logic.

## Variables

`VAR` stores a value or a table; `RETURN` gives the result. Variables make measures readable, avoid repeating calculations, and are evaluated once, in the context where they are defined.

```dax
Sales YoY % =
VAR CurrentSales = [Total Sales]
VAR PriorSales =
    CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
RETURN
    DIVIDE ( CurrentSales - PriorSales, PriorSales )
```

Because variables are evaluated where they are defined, this does **not** work as you might expect:

```dax
// Returns total sales, not online sales
Wrong Online Sales =
VAR S = [Total Sales]
RETURN CALCULATE ( S, Sales[Channel] = "Online" )
```

`S` is already a number by the time `CALCULATE` runs; you cannot change its context afterwards.

## DIVIDE

`DIVIDE ( numerator, denominator [, alternate] )` returns blank (or the alternate result) when the denominator is zero or blank, instead of an error or infinity. Use it for every ratio. Microsoft's guidance on [DIVIDE versus the / operator](https://learn.microsoft.com/en-us/dax/best-practices/dax-divide-function-operator) explains that `/` is fine when the denominator can never be zero (such as a constant).

## RELATED and LOOKUPVALUE

- `RELATED ( Product[Category] )` in a row context on the many side fetches a value from the one side. Requires a relationship.
- `LOOKUPVALUE ( Result[Column], Search[Column], value )` finds a value without a relationship, like `XLOOKUP`. Slower and fails if several rows match with different results; prefer relationships.

## SWITCH

`SWITCH` replaces nested `IF`s. With `TRUE()` as the first argument it evaluates conditions in order:

```dax
Margin Rating =
VAR M = [Gross Margin %]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( M ), BLANK (),
        M >= 0.45, "Excellent",
        M >= 0.35, "Healthy",
        M >= 0.25, "Watch",
        "Poor"
    )
```

## Other everyday functions

- `COUNTROWS ( Table )`: counts rows; preferred over `COUNT` on a column.
- `DISTINCTCOUNT ( Column )`: unique values, for example customers.
- `HASONEVALUE ( Column )` and `SELECTEDVALUE ( Column, alternate )`: detect a single selection, useful for dynamic titles.
- `ISBLANK`, `COALESCE ( [A], 0 )`: handle blanks. Avoid turning every blank into zero: blanks keep visuals tidy by hiding empty rows.
- `FORMAT ( value, "0.0%" )`: returns **text**. Use it for titles and labels only, never for numbers you want to sort or plot.

```dax
Dynamic Title =
"Sales for " & SELECTEDVALUE ( Store[Region], "all regions" )
    & " in " & SELECTEDVALUE ( 'Date'[Year], "all years" )
```

Use this measure as a visual title through **Format > Title > fx** (conditional formatting of the title text).

## Exercise

+++ A traffic-light status
Write a measure `Target Status` that returns "Ahead" when sales are at least 100% of target, "Close" between 95% and 100%, "Behind" below 95%, and blank when there is no target.

**Solution:**

```dax
Target Status =
VAR Pct = DIVIDE ( [Total Sales], [Target Amount] )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( [Target Amount] ), BLANK (),
        Pct >= 1, "Ahead",
        Pct >= 0.95, "Close",
        "Behind"
    )
```
+++

@quiz
Q: You want to slice a report by product price band (Under ₹1k, ₹1k–5k, ₹5k and over). What should Price Band be?
* A calculated column (or a Power Query column) on Product
- A measure
- A calculated table
- A visual-level filter
E: Anything you put on an axis, slicer or filter must be a column. Measures cannot be used as slicer values.

Q: A calculated column on Product defined as SUM(Sales[SalesAmount]) shows the same value on every row. Why?
- The relationship is inactive
* Row context does not filter Sales, so SUM sees every row
- SUM does not work in calculated columns
- The column needs a data type
E: Row context is not a filter. Wrapping the SUM in CALCULATE triggers context transition so each product's sales are calculated.

Q: In a matrix by Category, what does CALCULATE([Total Sales], Product[Category] = "Electronics") return on the Fashion row?
- Blank
- Fashion sales
* Electronics sales
- Total sales of all categories
E: A filter argument on a column replaces existing filters on that column, so every row shows Electronics sales. KEEPFILTERS would intersect instead.

Q: Which function removes filters from the visual's rows and columns but keeps slicer filters?
- ALL
- REMOVEFILTERS
* ALLSELECTED
- ALLEXCEPT
E: ALLSELECTED returns the context as selected outside the visual, which is ideal for percentage of selected totals.

Q: Why does SUMX(Customer, [Total Sales]) return each customer's sales correctly during the iteration?
- SUMX ignores filter context
* The measure reference triggers context transition, turning the current customer row into a filter
- RELATED is called automatically
- Customer and Sales are in the same table
E: Every measure reference is implicitly wrapped in CALCULATE, which converts the iterator's row context into filter context.

Q: Which is the safest way to compute a ratio that may have a zero denominator?
- [A] / [B]
* DIVIDE([A], [B])
- IFERROR([A] / [B], 0)
- FORMAT([A] / [B], "0%")
E: DIVIDE returns blank (or an alternate result) when the denominator is zero or blank, and is optimised for this.

Q: What does this return? VAR S = [Total Sales] RETURN CALCULATE(S, Sales[Channel] = "Online")
- Online sales
* Total sales in the original context, because the variable was already evaluated
- An error
- Blank
E: Variables are evaluated once, where they are defined. CALCULATE cannot change the context of a value that is already computed.

Q: Select the TWO functions that can be used to fetch a value from the one side of a relationship or a lookup table into a row of a fact table.
* RELATED
- RELATEDTABLE
* LOOKUPVALUE
- VALUES
E: RELATED follows an existing many-to-one relationship; LOOKUPVALUE searches without a relationship. RELATEDTABLE goes the other way and returns a table.

Q: A measure uses FORMAT([Total Sales], "#,0") and is placed on a bar chart. What problem occurs?
- The numbers round incorrectly
* FORMAT returns text, so the value cannot be plotted or sorted as a number
- It only works in cards
- The measure becomes a column
E: FORMAT converts values to text. Use format strings in measure properties instead, and keep FORMAT for titles and labels.
