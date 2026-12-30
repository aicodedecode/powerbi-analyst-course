@module 04-data-modeling
title: Data modeling
short: Data modeling
summary: Design star schemas, configure relationships, build a proper date table, handle role-playing dimensions and many-to-many cases, and keep the model fast and small.
outcomes: Build a star schema from raw tables and explain each design choice | Configure cardinality, cross-filter direction and active or inactive relationships | Create and mark a date table, and use it for role-playing dates | Solve many-to-many problems with bridge tables or TREATAS | Reduce model size and improve performance
@lesson star-schema-design | Designing a star schema in Power BI | 20
summary: From raw files to a clean model: identify facts and dimensions, choose keys, and build the Sales model step by step.

You met the idea of facts and dimensions in module 1. Now you will design the model for the retail data properly.

## Step 1: state the grain of each fact

| Fact table | Grain |
|---|---|
| Sales | One row per order line |
| Targets | One row per region per month |
| Returns (capstone) | One row per returned order line |

Different grains mean **separate fact tables**. Never force targets into the Sales table.

## Step 2: list the dimensions and their keys

| Dimension | Key | Used by |
|---|---|---|
| Date | Date | Sales (OrderDate, ShipDate), Targets (MonthStart), Returns (ReturnDate) |
| Product | ProductKey | Sales |
| Customer | CustomerKey | Sales |
| Store | StoreKey | Sales |
| Region | Region | Store, Targets |

The Region dimension is interesting: Targets are set per region, not per store. A small `Region` table (North, South, East, West, Online) lets both Store and Targets filter by region consistently. Store relates to Region, and Region relates to Targets. Strictly that makes Store → Region a *snowflake*, which is acceptable here. An alternative is to relate Targets directly to a Region column derived from Store.

## Step 3: build the dimensions in Power Query

- **Product**: from `sales_products.csv`; check that `ProductKey` is unique.
- **Customer** and **Store**: from their files.
- **Region**: reference the Store query, keep the `Region` column, remove duplicates. Or create it with **Enter data**.
- **Date**: generate with M or DAX (see the date table lesson).

## Step 4: relate and hide

In Model view, create one-to-many relationships from each dimension key to the fact table, single direction. Then:

- Hide the foreign key columns in the fact table (`Sales[ProductKey]` and so on), so report authors use the dimension attributes instead.
- Hide raw numeric columns you have wrapped in measures.
- Put measures in a dedicated table or keep them on the fact table, organised with display folders.

:::tip A measures table
Many teams create an empty table named *_Measures* (with **Enter data**, one dummy column you then hide) to hold all measures, so they appear at the top of the Data pane.
:::

## Why not one big flat table?

Flat tables seem simpler, but they repeat text attributes on millions of rows, make some calculations (like counting products with no sales) awkward, and cannot handle facts at different grains. Star schemas are smaller, faster and easier to extend.

## Snowflakes

A snowflake normalises dimensions further: Product → Subcategory → Category as separate tables. Power BI handles snowflakes, but every extra relationship adds a hop at query time and clutters the field list. Generally **flatten** snowflaked dimensions in Power Query by merging them into one Product table.

## Exercise

+++ Design the HR model
The HR files are `hr_employees.csv` and `hr_departments.csv`. Sketch the model you would build for an attrition dashboard that shows hires and leavers by month and department.

**Suggested design:**

- `Employee` (one row per employee) with `DepartmentID`, `HireDate`, `TerminationDate` and attributes.
- `Department` dimension related one-to-many to Employee on `DepartmentID`. Alternatively merge the department name into Employee, since it is small.
- `Date` dimension with an **active** relationship to `Employee[HireDate]` and an **inactive** one to `Employee[TerminationDate]`.
- Measures: *Hires* (counts rows by hire date), *Leavers* (uses `USERELATIONSHIP` to the termination date), *Headcount* (employees hired on or before the date and not yet terminated), *Attrition Rate*.
+++

@lesson relationships | Relationships: cardinality, direction and activity | 22
summary: One-to-many, one-to-one and many-to-many, single versus both directions, and active versus inactive relationships.

A relationship tells Power BI how filters flow from one table to another. Getting them right is the difference between correct numbers and confident nonsense.

## Cardinality

| Cardinality | Meaning | Example |
|---|---|---|
| **One-to-many (1:\*)** | Each value appears once on the one side, many times on the many side | Product → Sales |
| **Many-to-one (\*:1)** | The same thing seen from the other table | Sales → Product |
| **One-to-one (1:1)** | Unique on both sides | Employee → EmployeeDetails |
| **Many-to-many (\*:\*)** | Duplicates on both sides | Targets by region ↔ Store region |

One-to-many is the backbone of a star schema. One-to-one usually means the two tables should be merged. Many-to-many relationships work but need care (covered later in this module).

## Cross-filter direction

- **Single**: filters flow from the one side to the many side only. Product filters Sales; Sales does not filter Product. This is the default and the right choice in almost every case.
- **Both** (bidirectional): filters flow both ways. Selecting a store would also filter the Product table to products sold in that store.

Bidirectional relationships are tempting (for example to make a product slicer show only products with sales in the selected region), but they can create ambiguous paths, slow down queries and produce surprising results. Prefer alternatives:

- Filter a slicer with a visual-level filter such as `[Total Sales]` *is not blank*.
- Use `CROSSFILTER ( ..., Both )` inside a specific measure.

:::warning Ambiguity
Power BI does not allow two active paths between the same pair of tables. If you turn several relationships to *Both*, you may be blocked, or relationships may become inactive. Keep bidirectional filters rare and deliberate.
:::

## Active and inactive relationships

Only one active relationship can exist between two tables. Sales has `OrderDate` and `ShipDate`, both related to Date. One relationship is active (solid line), the other inactive (dashed). Measures use the active one by default; `USERELATIONSHIP` switches to the inactive one inside a calculation:

```dax
Sales by Ship Date =
CALCULATE (
    [Total Sales],
    USERELATIONSHIP ( Sales[ShipDate], 'Date'[Date] )
)
```

## Relationship properties

Double-click a relationship line to edit it:

- Columns on each side, cardinality and cross-filter direction.
- **Make this relationship active**.
- **Apply security filter in both directions**: makes row-level security filter across a bidirectional relationship.
- **Assume referential integrity** (DirectQuery only): lets Power BI use inner joins, which are faster, when you guarantee every fact key exists in the dimension.

## Blank rows and referential integrity

If Sales contains a `ProductKey` that does not exist in Product, Power BI adds a hidden **blank** row to Product so the totals still add up. Visuals then show a *(Blank)* category. The fix is in the data: find orphans with a left anti merge and correct them, or map them to an *Unknown* member.

## Limited relationships

A relationship is **regular** when the engine can determine the one side within the same source group. It is **limited** when it is many-to-many or crosses source groups in a composite model (for example Import to DirectQuery). Limited relationships use inner-join semantics, do not create blank rows, and some DAX functions behave differently across them. Model view shows them with gaps at the line ends.

## Exercise

+++ Diagnose the model
A colleague's model has Sales related to Product with direction *Both*, and Product related to a Promotions table with direction *Both*. Selecting a promotion now changes the *Total Customers* card in odd ways. What is happening, and what would you change?

**Answer:** filters flow from Promotions to Product, then from Product to Sales and (because of *Both*) onward through other bidirectional paths, so the promotion slicer filters tables it should not. Set both relationships to **Single**. If the product slicer must show only promoted products, use a visual-level filter on the slicer or `CROSSFILTER` in a specific measure.
+++

@lesson model-properties | Table and column properties that make a model usable | 14
summary: Sort by column, data categories, formats, summarization, hiding, display folders, synonyms and descriptions.

A model is a product for other people. These properties turn a technically correct model into one that report authors and Copilot can use without asking you questions.

## Sort by column

Month names sort alphabetically unless you tell Power BI otherwise. In Table view, select `Date[Month]`, then **Column tools > Sort by column > Month Number**. Do the same for weekday names (sort by weekday number) and any custom ordering such as P&L lines (sort by `PLSortOrder`).

## Data category

Tell Power BI what a column contains: **City**, **State or Province**, **Country/Region**, **Postal code**, **Latitude**, **Longitude**, **Web URL**, **Image URL**, **Barcode**. Geographic categories improve map accuracy; URL categories make links clickable in tables.

## Format and summarization

- Set formats on measures and columns once (currency, percentage, thousands separator), so every visual is consistent.
- Set **Summarization** to *Don't summarize* for numeric columns that should never be added up, such as `Year`, `Age` or keys. This prevents visuals from showing “Sum of Year”.

## Hide, organise and describe

- **Hide** keys, technical columns and raw values wrapped by measures (right-click > Hide in report view).
- **Display folders** group measures (*Sales*, *Margin*, *Time intelligence*). Set them in the Properties pane in Model view; use `\` for subfolders.
- **Descriptions** appear as tooltips in the Data pane and help Copilot and other authors understand intent.
- **Synonyms** help Q&A and Copilot match natural language (“revenue” for *Total Sales*).

## Hierarchies

Create hierarchies such as *Category > Subcategory > Product* or *Year > Quarter > Month* in Model view (right-click a column > Create hierarchy). Visuals can then drill down through levels.

:::exam Exam focus
“Configure table and column properties” is a listed PL-300 skill. Expect questions on sort by column, data categories for maps, hiding fields, and setting summarization.
:::

## Exercise

+++ Fix the month order
Your line chart shows months in the order Apr, Aug, Dec, Feb… What two things might be wrong, and how do you fix them?

**Answer:** the axis uses the `Month` text column with no sort order, or the visual is sorted by the measure rather than the axis. Set **Sort by column** on `Date[Month]` to `Month Number`, then in the visual choose **Sort axis > Month** and **Sort ascending**. For multi-year charts, use a `Year Month` column (sorted by a numeric year-month key) on a continuous axis.
+++

@lesson date-table | Building a proper date table | 20
summary: Why every model needs one, how to create it in DAX or Power Query, and how to mark it as a date table.

Time intelligence functions (year to date, same period last year, rolling averages) need a **date table**: one row per day, no gaps, covering the full range of your data.

## Requirements

1. A column of type **Date** with one row per day and no duplicates.
2. No missing days between the first and last date.
3. Whole years are recommended (1 January to 31 December, or full fiscal years).
4. Marked as a date table.

## Option 1: create it in DAX

**Modeling > New table**:

```dax
Date =
VAR MinYear = YEAR ( MIN ( Sales[OrderDate] ) )
VAR MaxYear = YEAR ( MAX ( Sales[OrderDate] ) )
RETURN
    ADDCOLUMNS (
        CALENDAR ( DATE ( MinYear, 1, 1 ), DATE ( MaxYear, 12, 31 ) ),
        "Year", YEAR ( [Date] ),
        "Quarter", "Q" & QUARTER ( [Date] ),
        "Month Number", MONTH ( [Date] ),
        "Month", FORMAT ( [Date], "MMM" ),
        "Year Month", FORMAT ( [Date], "YYYY-MM" ),
        "Year Month Number", YEAR ( [Date] ) * 100 + MONTH ( [Date] ),
        "Weekday", FORMAT ( [Date], "ddd" ),
        "Weekday Number", WEEKDAY ( [Date], 2 ),
        "Is Weekend", WEEKDAY ( [Date], 2 ) >= 6
    )
```

`CALENDARAUTO()` is an alternative that scans every date column in the model, but it can pick up unexpected dates (such as birth dates in 1950), so explicit bounds are safer.

## Option 2: create it in Power Query

Use the M script from the [M language lesson](@/course/03-power-query/m-language.html). Power Query date tables are refreshed with the rest of your data and keep calculation logic out of the model, which many teams prefer. In an enterprise setting, the best option is often a date table maintained in the data warehouse.

## Mark as date table

Select the table, then **Table tools > Mark as date table** and choose the `Date` column. This tells DAX which column to use for time intelligence, and Power BI validates uniqueness and gaps. It also removes the need for Auto date/time.

## Fiscal years

Many organisations use a fiscal year (in India, typically April to March). Add columns for it:

```dax
Fiscal Year =
VAR FYStart = IF ( MONTH ( 'Date'[Date] ) >= 4, YEAR ( 'Date'[Date] ), YEAR ( 'Date'[Date] ) - 1 )
RETURN "FY" & FYStart & "-" & RIGHT ( FYStart + 1, 2 )
```

This calculated column returns values like `FY2025-26`. For fiscal year-to-date, `TOTALYTD` accepts a year-end date such as `"3-31"` (module 6).

## Relate and sort

- Relate `Date[Date]` to `Sales[OrderDate]` (active) and `Sales[ShipDate]` (inactive).
- Sort `Month` by `Month Number`, `Year Month` by `Year Month Number`, `Weekday` by `Weekday Number`.
- Hide `Month Number` and the other sort helpers if you like.

:::mistake Date/time keys
If the fact column is Date/Time with times (for example call start times), it will not match a Date column except at midnight. Split it in Power Query into a Date column for the relationship and a Time column (or hour) for intraday analysis.
:::

## Exercise

+++ Targets at month level
`Targets[MonthStart]` contains the first day of each month. Can you relate it directly to `Date[Date]`? What happens when you show targets by day?

**Answer:** yes: each `MonthStart` matches one date, so the relationship is many-to-one from Targets to Date. By month, quarter and year the totals are correct. By day, the whole month's target appears on the 1st and nothing on other days. Avoid showing targets at day level, or allocate them with a measure (for example divide by days in month).
+++

@lesson role-playing | Role-playing dimensions | 14
summary: One dimension, several meanings: order date versus ship date, hire date versus termination date. Two ways to model it.

A **role-playing dimension** is one dimension used for several purposes in the same fact table. Dates are the classic case: Sales has an order date and a ship date; HR has hire and termination dates; flights have departure and arrival airports.

## Approach 1: one table, inactive relationships

Keep one Date table. Make the most common relationship active (OrderDate) and the others inactive, then write measures that activate them:

```dax
Shipped Sales =
CALCULATE ( [Total Sales], USERELATIONSHIP ( Sales[ShipDate], 'Date'[Date] ) )

Leavers =
CALCULATE (
    COUNTROWS ( Employee ),
    USERELATIONSHIP ( Employee[TerminationDate], 'Date'[Date] ),
    NOT ISBLANK ( Employee[TerminationDate] )
)
```

**Pros:** one date table and one set of slicers; measures compare roles directly (orders versus shipments in the same month).
**Cons:** every role needs its own measures.

## Approach 2: duplicate the dimension

Create a second date table (for example a calculated table `Ship Date = 'Date'` or a referenced Power Query query) with an active relationship to `ShipDate`.

**Pros:** users can slice by either role with no special measures, and can analyse order date against ship date in the same visual.
**Cons:** larger model, more tables to maintain, and two date slicers can confuse users.

## Which to choose?

Use inactive relationships and `USERELATIONSHIP` when a few measures need the second role, which is the common case. Duplicate the dimension when users need to filter by both roles independently and freely.

:::exam Exam focus
PL-300 lists “implement role-playing dimensions”. Know both approaches and that `USERELATIONSHIP` only works when a relationship (inactive) already exists between the columns.
:::

## Exercise

+++ Orders shipped late
Write a measure that counts order lines shipped more than three days after ordering, evaluated by ship date.

**Solution:**

```dax
Late Shipments =
CALCULATE (
    COUNTROWS ( Sales ),
    USERELATIONSHIP ( Sales[ShipDate], 'Date'[Date] ),
    FILTER ( Sales, Sales[ShipDate] - Sales[OrderDate] > 3 )
)
```

Subtracting dates in DAX returns a number of days. If you added a `Ship Days` column in Power Query, `Sales[Ship Days] > 3` is simpler and faster.
+++

@lesson many-to-many | Many-to-many relationships and bridge tables | 18
summary: When both sides have duplicates: bridge tables, many-to-many cardinality, facts at different grains and TREATAS.

## Where many-to-many appears

- **Facts at a coarser grain:** targets by region and month, while sales are by store and day.
- **Multi-valued attributes:** a customer belongs to several marketing segments; a movie has several genres; a bank account has several owners.

## Pattern 1: a shared dimension (preferred)

For targets, build a `Region` dimension with one row per region. Relate it one-to-many to both `Store` (or directly to Sales through Store) and `Targets`. Both facts are now filtered by the same dimension, and measures from both can sit side by side.

## Pattern 2: a bridge table

For true many-to-many membership (customers and segments):

| Customer | Bridge (CustomerSegment) | Segment |
|---|---|---|
| CustomerKey (unique) | CustomerKey, SegmentKey | SegmentKey (unique) |

Relationships: Customer 1:\* Bridge \*:1 Segment, with the Customer–Bridge relationship set to filter **both** directions (or use `CROSSFILTER` in measures) so a segment filter can reach Customer, and from there Sales.

Totals behave in a specific way: a customer in two segments counts in each segment, but only once in the grand total. That is correct, but explain it to users.

## Pattern 3: many-to-many cardinality

Power BI allows a direct relationship with **many-to-many** cardinality between two columns that both contain duplicates, for example `Targets[Region]` to `Store[Region]`. It works, but it is a limited relationship, and it hides the modeling decision. A small dimension table is clearer and more flexible.

## Virtual relationships with TREATAS

When you cannot or do not want to create a physical relationship, `TREATAS` applies the values of one column as a filter on another, inside a measure:

```dax
Target Amount =
CALCULATE (
    SUM ( Targets[TargetAmount] ),
    TREATAS ( VALUES ( Store[Region] ), Targets[Region] ),
    TREATAS ( VALUES ( 'Date'[Year Month Number] ), Targets[Year Month Number] )
)
```

This assumes you added a `Year Month Number` column to Targets. `TREATAS` is efficient and often used for budget-versus-actual models.

:::warning Bidirectional filters and performance
Bridge tables with bidirectional relationships work, but they make every query traverse extra paths. On large models, measure-level `CROSSFILTER` or `TREATAS` gives you control over when the extra filtering happens.
:::

## Exercise

+++ Sales versus target by region
Build a matrix by `Region` and `Year` showing *Total Sales*, *Target Amount* and *% of Target*. Which model pattern did you use, and why do the totals add up?

**Solution:** create a `Region` dimension (five rows), relate it to `Store[Region]` and `Targets[Region]`, and relate `Date` to `Targets[MonthStart]`. Then:

```dax
Target Amount = SUM ( Targets[TargetAmount] )

% of Target = DIVIDE ( [Total Sales], [Target Amount] )
```

Totals add up because both facts are filtered by the same Region and Date dimensions, so each cell compares like with like.
+++

@lesson model-performance | Model size and performance | 18
summary: How VertiPaq stores data, why cardinality drives size, and a checklist to make models smaller and faster.

## How Import models store data

Import mode uses the **VertiPaq** engine, an in-memory columnar database. Each column is stored separately, compressed with dictionary and run-length encoding. Three consequences:

1. **Cardinality is king.** A column with 5 distinct values (Region) compresses to almost nothing. A column with millions of distinct values (a transaction GUID, a timestamp with seconds) is expensive.
2. **Fewer columns beat fewer rows.** Removing an unused high-cardinality column often saves more than filtering rows.
3. **Integers compress better than text.** Use integer surrogate keys for relationships.

## The checklist

- Remove columns you do not use in visuals, relationships, measures or security.
- Remove rows outside the analysis scope (old years, test data, cancelled records if never analysed).
- Split date/time into date and time, and round times to the minute or hour if seconds are not needed.
- Reduce precision: two decimals instead of fifteen.
- **Reduce granularity**: if reports only need daily totals by product, load an aggregated fact table (Group By in Power Query) instead of individual transactions.
- Turn off **Auto date/time**.
- Avoid calculated columns on large fact tables when the same column can be created in Power Query or the source; computed columns compress less well.
- Prefer star schemas over wide flat tables and over snowflakes.
- Keep relationships single-direction.

## Measuring it

- **VertiPaq Analyzer** in DAX Studio (module 6) shows the size of every table and column. Usually a handful of columns account for most of the model.
- **Performance Analyzer** (Optimize ribbon) shows how long each visual takes and splits time into DAX query, visual display and other.

:::exam Exam focus
PL-300 asks you to improve performance by removing unnecessary rows and columns, reducing granularity, and identifying slow measures and visuals with Performance Analyzer and the DAX query view.
:::

## Exercise

+++ Spot the expensive columns
The call centre table has `CallID` (text, unique), `CallStart` (date/time to the second), `AgentID`, `Reason`, `WaitSeconds`, `HandleSeconds` and `CSAT`. Which columns are likely to dominate model size, and what would you do?

**Answer:** `CallID` and `CallStart` have the highest cardinality. Remove `CallID` if no report needs it (counting rows does not need an ID). Split `CallStart` into `CallDate` (date, relates to Date) and `CallHour` (whole number 0–23) or a time rounded to the minute, which drastically reduces distinct values.
+++

@quiz
Q: Sales are recorded per order line and targets per region per month. How should you model them?
- Add the target to every sales row
* Keep two fact tables and relate both to shared Date and Region dimensions
- Use one table with a Type column
- Relate Targets directly to Sales
E: Facts at different grains belong in separate tables connected through shared dimensions, so each is aggregated correctly.

Q: What is the recommended cross-filter direction for most relationships in a star schema?
* Single, from the dimension to the fact table
- Both, so slicers stay in sync
- None
- It does not matter
E: Single direction is predictable and fast. Bidirectional filtering should be rare and deliberate, or applied inside measures with CROSSFILTER.

Q: Sales has OrderDate (active relationship to Date) and ShipDate (inactive). How do you calculate sales by ship date?
- Create a second active relationship
* Use CALCULATE with USERELATIONSHIP(Sales[ShipDate], 'Date'[Date])
- Use RELATED(Sales[ShipDate])
- Change the active relationship before each visual
E: USERELATIONSHIP activates an existing inactive relationship for the duration of the calculation.

Q: Your month axis sorts alphabetically (Apr, Aug, Dec…). What fixes it permanently in the model?
- Rename the months with numbers
* Set Sort by column on Month to Month Number
- Sort the visual by the measure
- Change the data type to Date
E: Sort by column tells Power BI to order the text column by a numeric column.

Q: Which is NOT a requirement for a date table used with time intelligence?
- One row per day with no gaps
- A column of Date type with unique values
* A relationship to every fact table in the model
- It covers the full date range of the data
E: The date table should relate to facts that need date analysis, but it is not required to relate to every table. Contiguous, unique dates are required.

Q: Which column is likely to use the most memory in an Import model?
- Region with 5 values
- Category with 4 values
* A transaction ID with a unique value on every row
- Year with 3 values
E: VertiPaq compresses repeated values. Unique, high-cardinality columns compress poorly and dominate model size.

Q: A customer can belong to several marketing segments. What is the standard model?
- Store segments as a comma-separated list in Customer
* A bridge table between Customer and Segment
- A one-to-one relationship
- Duplicate each customer row per segment in Sales
E: A bridge table with one row per customer-segment pair resolves the many-to-many relationship.

Q: Which DAX function applies the values of one column as filters on another column with no physical relationship?
- RELATED
- USERELATIONSHIP
* TREATAS
- LOOKUPVALUE
E: TREATAS creates a virtual relationship inside a measure, commonly used for budget-versus-actual.

Q: A Year column shows "Sum of Year" in visuals. What should you change?
* Set the column's summarization to Don't summarize
- Change its data type to text
- Hide the column
- Create a measure for Year
E: Setting summarization to Don't summarize stops visuals from aggregating numeric attributes such as Year or Age.
