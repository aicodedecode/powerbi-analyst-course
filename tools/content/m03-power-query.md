@module 03-power-query
title: Power Query and the M language
short: Power Query (M)
summary: Connect to sources, profile and clean data, reshape it, combine queries, write custom columns and functions, keep query folding working and handle errors like a professional.
outcomes: Profile data and fix types, nulls, errors and inconsistencies | Unpivot, pivot, group and transpose data into tidy tables | Merge and append queries and choose the right join kind | Create parameters and custom functions, and combine files from a folder | Read and write M, keep queries folding, and handle errors with try … otherwise
@lesson editor-basics | The Power Query editor and data profiling | 16
summary: Applied steps, the formula bar, the Advanced Editor, and the profiling tools that reveal data problems before they reach your model.

Open the editor with **Home > Transform data**. Everything you do here is recorded as a step and replayed on every refresh, so you clean data once and it stays clean.

## The layout

- **Queries pane** (left): every query. Right-click for Duplicate, Reference, Enable load and Group.
- **Data preview** (centre): a sample of rows from the current step.
- **Query settings** (right): the query name and the list of **Applied steps**. Select a step to see the data at that point.
- **Formula bar**: the M expression for the selected step. Turn it on with **View > Formula bar** if it is hidden.
- **Advanced Editor** (**Home > Advanced Editor**): the full M script for the query.

## Profiling the data

On the **View** ribbon, switch on:

- **Column quality**: the percentage of *Valid*, *Error* and *Empty* values under each header.
- **Column distribution**: a mini histogram with counts of distinct and unique values.
- **Column profile**: detailed statistics (min, max, average, standard deviation, value counts) for the selected column.

By default these profile only the **first 1,000 rows**. Change it in the status bar at the bottom: select *Column profiling based on top 1000 rows* and switch to *entire data set*. Do this before you trust the numbers.

:::tip Read the distinct and unique counts
In a dimension table, the key column should have **distinct = unique = row count**. If `Product[ProductKey]` has 65 rows but 64 distinct values, you have a duplicate key, and the relationship to Sales will fail or become many-to-many.
:::

## Working with steps

- Rename steps (right-click > Rename) to describe intent: *Removed test store* is better than *Filtered Rows1*.
- Delete or reorder steps carefully: later steps may refer to columns created earlier.
- Insert a step in the middle by selecting the step before it and applying a transformation; Power Query asks before inserting.
- Use **Right-click > Properties** on a step to add a description, which appears as a tooltip.

## Exercise

+++ Profile the customers
Open the `Customer` query, switch profiling to the entire data set, and answer: how many distinct segments are there, and is `CustomerKey` unique?

**Answer:** three segments (Consumer, Small Business, Corporate), and `CustomerKey` has 900 distinct and 900 unique values across 900 rows, so it is a valid key.
+++

@lesson cleaning | Cleaning data: types, text, nulls and errors | 22
summary: The everyday cleaning toolkit: data types and locale, trim and clean, replace values, split columns, fill down, remove duplicates and deal with errors.

## Set data types deliberately

Automatic detection guesses from the first 200 rows. Set types yourself, as early as practical, and in one step:

1. Select the columns (hold <kbd>Ctrl</kbd>).
2. Use the type icon in the header, or **Transform > Data type**.

```m
= Table.TransformColumnTypes(
    #"Promoted Headers",
    {
        {"OrderDate", type date},
        {"Quantity", Int64.Type},
        {"SalesAmount", Currency.Type},
        {"DiscountPct", type number}
    }
)
```

If dates arrive as text in a different regional format (for example `31/03/2025` while your settings are US), use **Using locale…** from the type menu and choose *English (India)* or *English (United Kingdom)*. This adds the culture to the step so the conversion is unambiguous.

## Clean text

- **Transform > Format > Trim** removes leading and trailing spaces. **Clean** removes non-printable characters. Untrimmed text is the most common reason a merge “mysteriously” fails to match.
- **Format > Capitalize Each Word**, **UPPERCASE**, **lowercase** standardise case. Power Query comparisons are case-sensitive; DAX relationships are not, which can produce surprises.
- **Replace values** fixes spelling variants (`"Bangalore"` to `"Bengaluru"`).

## Split, extract and merge columns

- **Split column > By delimiter**: `"Mumbai - West"` into City and Region on `" - "`.
- **Extract > Text before delimiter / Length / Range**: pull out part of a code.
- **Merge columns**: combine first and last name.

## Nulls and blanks

- **Fill down**: copy the value above into nulls, essential for reports where a category label only appears on the first row of a group.
- **Replace values**: replace `null` with `0` only when zero is truly correct. A missing sale is not always a zero sale.
- **Remove rows > Remove blank rows** drops rows that are entirely empty.

## Duplicates

Select the key column(s) and use **Remove rows > Remove duplicates**. Power Query keeps the first occurrence it finds, which is not always predictable after a sort. If you must keep the latest record, sort explicitly and then buffer the table, or better, use **Group By** and take the maximum date.

## Errors

Cell-level errors (shown as *Error* in yellow) usually come from type conversions, for example the text `"N/A"` in a number column.

- **Keep errors** (Home > Keep rows > Keep errors) to inspect them.
- **Replace errors** (Transform > Replace values > Replace errors) with a value such as null.
- **Remove errors** drops the affected rows. Use it only when you are sure those rows are junk.

:::mistake Removing errors without looking
Removing error rows hides data problems and can silently drop real sales. Always inspect errors first, fix the cause if possible (for example a different locale), and document what you removed.
:::

## Exercise

+++ Clean a messy city column
A column `CityRegion` contains values like `" mumbai - West"`, `"Mumbai-West"` and `"MUMBAI - west "`. Write the steps to produce clean *City* and *Region* columns.

**Solution:**

1. Trim and clean the column.
2. Replace `"-"` with `" - "`, then replace `"  "` (two spaces) with `" "` until consistent. Alternatively split by the delimiter `"-"` and trim both parts afterwards, which is simpler.
3. Split by delimiter `"-"` into two columns, then **Trim** both.
4. Apply **Capitalize Each Word** to both.

```m
let
    Source = Table.FromRecords({
        [CityRegion = " mumbai - West"],
        [CityRegion = "Mumbai-West"],
        [CityRegion = "MUMBAI - west "]
    }),
    Split = Table.SplitColumn(Source, "CityRegion",
        Splitter.SplitTextByDelimiter("-", QuoteStyle.None), {"City", "Region"}),
    Tidy = Table.TransformColumns(Split, {
        {"City", each Text.Proper(Text.Trim(_)), type text},
        {"Region", each Text.Proper(Text.Trim(_)), type text}
    })
in
    Tidy
```
+++

@lesson shaping | Shaping data: unpivot, pivot, group by and transpose | 20
summary: Turn wide reports into tidy tables, summarise rows, and handle headers that are not where you want them.

## Unpivot

Unpivot turns columns into rows. It is the most important reshaping tool for analysts.

1. Select the columns that should **stay** as they are (for example *Cost centre*).
2. Choose **Transform > Unpivot columns > Unpivot other columns**.
3. Rename *Attribute* to *Month* and *Value* to *Budget*.

```m
= Table.UnpivotOtherColumns(Source, {"Cost centre"}, "Month", "Budget")
```

Prefer **Unpivot other columns** over selecting the month columns and choosing Unpivot columns: when next year's file adds a new month column, “other columns” picks it up automatically.

## Pivot

Pivot does the opposite: values in one column become new column headers. Select the column whose values become headers (for example *Metric*) and choose **Transform > Pivot column**, picking the values column and the aggregation (or *Don't aggregate*).

## Group By

**Home > Group By** summarises rows, like a SQL `GROUP BY`. Use it to reduce granularity before loading (for example daily sales by product instead of individual transactions), or to build helper tables.

```m
= Table.Group(
    Sales,
    {"ProductKey"},
    {
        {"Total Sales", each List.Sum([SalesAmount]), type number},
        {"Orders", each Table.RowCount(_), Int64.Type},
        {"Last Order", each List.Max([OrderDate]), type date}
    }
)
```

The **All rows** aggregation keeps a nested table per group, which you can expand or use to pick the latest row per group.

## Transpose and headers

- **Use first row as headers** / **Use headers as first row** move header text.
- **Transpose** flips rows and columns, useful for reports where fields run down the side.
- For reports with two header rows (for example *Year* above *Month*), a common pattern is: transpose, fill down the year, merge year and month into one column, transpose back, promote headers, then unpivot.

## Semi-structured data: JSON and XML

API responses and some exports are JSON. Power Query shows them as **Record** and **List** values:

1. Get data from **Web** or **JSON**.
2. Select **To table** on a list, then use the expand icon (two arrows) on a column of records to choose fields.
3. Repeat for nested lists, expanding to new rows.

:::exam Exam focus
PL-300 lists “pivot, unpivot and transpose data” and “convert semi-structured data to a table”. Know which button produces which shape, and why *Unpivot other columns* is more robust.
:::

## Exercise

+++ Summarise demand by month
From `sc_demand.csv`, create a query that returns total units demanded per SKU per year.

**Solution:** add a *Year* column (**Add column > Date > Year > Year** on `MonthStart`), then **Group By** `SKU` and `Year` with *Sum* of `UnitsDemanded`.

```m
let
    Source = Csv.Document(File.Contents(DataFolder & "sc_demand.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"MonthStart", type date}, {"UnitsDemanded", Int64.Type}}),
    AddYear = Table.AddColumn(Typed, "Year", each Date.Year([MonthStart]), Int64.Type),
    Grouped = Table.Group(AddYear, {"SKU", "Year"}, {{"Units", each List.Sum([UnitsDemanded]), Int64.Type}})
in
    Grouped
```

`DataFolder` is a parameter you will create in the parameters lesson.
+++

@lesson merge-append | Combining data: merge and append | 20
summary: Joins (merge) add columns from another table; appends stack rows. Learn the six join kinds and when to use reference versus duplicate.

## Append: stacking rows

Use **Append queries** when tables have the same columns and you want one longer table, for example *Sales 2024* and *Sales 2025*, or the same report from several branches.

- **Append queries** adds rows to the current query.
- **Append queries as new** creates a new query, leaving the originals untouched.

Columns are matched by **name**, not position. A column missing from one table is filled with null, so check spelling and case.

## Merge: adding columns (joins)

Use **Merge queries** when you need columns from another table based on matching keys, like `XLOOKUP` or a SQL `JOIN`.

1. Select the main query, then **Home > Merge queries** (or *as new*).
2. Select the key column in the top table, choose the second table and its key column.
3. Choose the **join kind**.
4. Expand the new column to pick the fields you need.

| Join kind | Keeps | Typical use |
|---|---|---|
| Left outer | All rows from the first table, matches from the second | Add attributes; the default |
| Right outer | All rows from the second table | Rarely needed; swap the order instead |
| Full outer | All rows from both | Reconciling two lists |
| Inner | Only matching rows | Restrict to items present in both |
| Left anti | Rows in the first with **no** match | Find orphan sales with unknown products |
| Right anti | Rows in the second with no match | Find products never sold |

:::tip Anti joins are data-quality tools
Before building a relationship, merge Sales to Product with a **left anti** join. Any rows returned are sales whose `ProductKey` does not exist in Product. These cause blank rows in visuals and wrong totals by category.
:::

## Fuzzy matching

Merges can match approximately (**Use fuzzy matching to perform the merge**), with a similarity threshold and options to ignore case and spaces. Useful for messy names, but review the results; never use fuzzy joins for financial keys.

## Merge or relationship?

Do not merge dimension attributes into the fact table just because you can. In a star schema, the fact table keeps the key and the dimension keeps the attributes; a relationship does the lookup at query time. Merge when you are **building** a dimension (for example adding the department name to an employee table) or when combining two sources into one table.

## Reference versus duplicate

- **Duplicate** copies all the steps into a new, independent query.
- **Reference** creates a new query whose source is the output of the original. Change the original and the reference follows.

A common pattern: a *staging* query that connects and cleans the raw file, with **Enable load** turned off, and several queries that reference it to build fact and dimension tables.

## Exercise

+++ Find unmatched rows
Using the sales files, write the steps to list any `Sales` rows whose `StoreKey` has no match in `Store`.

**Solution:** select the Sales query, **Merge queries as new**, choose `StoreKey` in both tables, join kind **Left anti**. The result should be empty for the course data. In M:

```m
= Table.NestedJoin(Sales, {"StoreKey"}, Store, {"StoreKey"}, "StoreMatch", JoinKind.LeftAnti)
```
+++

@lesson custom-columns | Custom columns, conditional columns and column from examples | 18
summary: Add calculated columns in Power Query using the menus, conditional logic or your own M expressions.

## Column from examples

**Add column > Column from examples** lets you type the result you want for a few rows; Power Query writes the M for you. Great for extracting parts of text (“the part after the dash”) or formatting dates. Always check the generated formula in the formula bar.

## Conditional column

**Add column > Conditional column** builds `if … then … else` logic through a dialog:

- If `DiscountPct` is 0 then `"Full price"`
- Else if `DiscountPct` is less than 0.1 then `"Light discount"`
- Else `"Deep discount"`

## Custom column with M

**Add column > Custom column** accepts any M expression. Column references use square brackets:

```m
= Table.AddColumn(
    Typed,
    "Gross Margin",
    each [SalesAmount] - [TotalCost],
    Currency.Type
)
```

```m
= Table.AddColumn(
    Typed,
    "Discount Band",
    each if [DiscountPct] = 0 then "Full price"
         else if [DiscountPct] < 0.1 then "Light discount"
         else "Deep discount",
    type text
)
```

The fourth argument sets the column type in the same step. Without it, the new column is type *any* (shown as ABC123), which you then have to fix.

## Index columns and surrogate keys

**Add column > Index column** adds 0, 1, 2 … (or from 1). Use it to build a surrogate key for a dimension that has no clean key, for example a combination of city and state.

## Power Query or DAX?

A useful rule, often summarised as *Roche's maxim*: transform data **as far upstream as possible, and as far downstream as necessary**. Columns that do not depend on filters (a margin per row, a discount band, a full name) belong in Power Query or the source. Calculations that must respond to slicers (sales year to date, % of total) must be DAX measures.

## Exercise

+++ Ship days
Add a column to Sales with the number of days between `OrderDate` and `ShipDate`.

**Solution:**

```m
= Table.AddColumn(
    Typed,
    "Ship Days",
    each Duration.Days([ShipDate] - [OrderDate]),
    Int64.Type
)
```

Subtracting two dates gives a *duration*; `Duration.Days` turns it into a whole number.
+++

@lesson parameters-functions | Parameters, custom functions and combining files | 22
summary: Make queries reusable with parameters, write custom M functions, and combine a folder of files automatically.

## Parameters

A parameter is a named value that queries can use, such as a folder path, a server name or a date.

1. **Home > Manage parameters > New parameter**.
2. Name: `DataFolder`; Type: Text; Current value: `C:\PowerBI-Course\data\` (note the trailing backslash).
3. In each query's **Source** step, replace the hard-coded path:

```m
Source = Csv.Document(
    File.Contents(DataFolder & "sales_orders.csv"),
    [Delimiter = ",", Columns = 13, Encoding = 65001, QuoteStyle = QuoteStyle.None]
)
```

Now moving the files means changing one value. Parameters can also be changed in the Power BI Service under semantic model settings, which is how teams switch between test and production databases. Incremental refresh (module 8) relies on two special DateTime parameters, `RangeStart` and `RangeEnd`.

## Custom functions

A function is a query that takes inputs. In the Advanced Editor:

```m
(price as number, discount as number) as number =>
    let
        Net = price * (1 - discount)
    in
        Number.Round(Net, 2)
```

Save it as a query named `fnNetPrice`, then call it from a custom column: `fnNetPrice([UnitPrice], [DiscountPct])`, or use **Add column > Invoke custom function**.

You can also turn an existing query into a function: right-click it and choose **Create function**, which works when the query uses parameters.

## Combine files from a folder

When the same report arrives every month as a new file:

1. **Get data > Folder**, browse to the folder, and select **Combine & Transform Data**.
2. Choose the sample file and the object (sheet or table) to use.
3. Power Query creates a *Sample File* parameter, a *Transform Sample File* query, a function and the combined query. Edit the *Transform Sample File* query to clean one file; the function applies the same steps to every file.

New files dropped into the folder are included on the next refresh.

:::warning Keep the folder clean
Temporary Excel files (names starting with `~$`) and files with a different layout break the combine. Filter the file list on extension and name before the combine step.
:::

## Exercise

+++ A reusable date-range parameter
Create two Date parameters, `StartDate` and `EndDate`, and use them to filter the Sales query on `OrderDate`.

**Solution:** create the parameters, then add a filter step:

```m
= Table.SelectRows(Typed, each [OrderDate] >= StartDate and [OrderDate] <= EndDate)
```

This step also folds to SQL sources, so the database does the filtering.
+++

@lesson query-folding | Query folding, load settings and performance | 18
summary: What query folding is, how to check it, which steps break it, and how load settings keep your model lean.

## What query folding is

When the source is a database (SQL Server, Azure SQL, Fabric warehouse, many others), Power Query tries to translate your steps into a single native query, usually SQL, and lets the source do the work. This is **query folding**.

<figure class="diagram">
<svg viewBox="0 0 720 220" role="img" aria-labelledby="fold-t fold-d">
<title id="fold-t">Query folding</title>
<desc id="fold-d">When steps fold, Power Query sends one SQL query and receives only the filtered rows. When a step breaks folding, all rows are downloaded and processed locally.</desc>
<rect class="d-box" x="20" y="30" width="190" height="60" rx="6"/><text x="115" y="56" text-anchor="middle" class="d-title">Power Query steps</text><text x="115" y="76" text-anchor="middle" class="d-small">filter, remove columns</text>
<rect class="d-fact" x="510" y="30" width="190" height="60" rx="6"/><text x="605" y="56" text-anchor="middle" class="d-title">SQL database</text><text x="605" y="76" text-anchor="middle" class="d-small">does the work</text>
<line class="d-line" x1="212" y1="52" x2="505" y2="52"/><text x="360" y="44" text-anchor="middle" class="d-small">Folds: one SELECT … WHERE …</text>
<line class="d-line" x1="505" y1="72" x2="212" y2="72"/><text x="360" y="88" text-anchor="middle" class="d-small">returns 50,000 rows</text>
<rect class="d-box" x="20" y="130" width="190" height="60" rx="6"/><text x="115" y="156" text-anchor="middle" class="d-title">Step breaks folding</text><text x="115" y="176" text-anchor="middle" class="d-small">e.g. Table.Buffer</text>
<rect class="d-box" x="510" y="130" width="190" height="60" rx="6"/><text x="605" y="156" text-anchor="middle" class="d-title">SQL database</text><text x="605" y="176" text-anchor="middle" class="d-small">sends everything</text>
<line class="d-line" x1="505" y1="160" x2="212" y2="160"/><text x="360" y="152" text-anchor="middle" class="d-small">returns 20 million rows, processed locally</text>
</svg>
<figcaption>Folding moves work to the source, where it is fastest.</figcaption>
</figure>

Benefits: faster refreshes, less memory on the gateway or service, and for DirectQuery, folding is **required** for steps to work at all. Incremental refresh also depends on the date filter folding.

## How to check folding

- Right-click a step: if **View Native Query** is available (not greyed out), the step folds. It shows the SQL sent.
- **Query folding indicators** next to each step in Applied steps show whether a step folds, might fold or does not fold.
- **Query plan** (right-click the last step > View query plan) shows which parts run at the source.

Files (CSV, Excel) never fold; everything is processed by the Power Query engine.

## Steps that usually fold

Filtering rows, removing or renaming columns, changing types, simple merges between tables from the same source, group by, sorting, and simple custom columns.

## Steps that often break folding

Adding an index column, `Table.Buffer`, complex M functions with no SQL equivalent, merging tables from **different** sources, and pivot/unpivot on some sources. Once a step breaks folding, **every later step** runs locally. So do foldable steps first and non-foldable steps last.

:::tip Native SQL queries
You can type a SQL statement in the advanced options of the SQL Server connector. Subsequent steps do not fold on top of it unless you use `Value.NativeQuery` with `[EnableFolding = true]`. A database view is often a cleaner option.
:::

## Load settings

Right-click a query to control it:

- **Enable load**: untick for staging and helper queries. They still run, but do not create tables in the model.
- **Include in report refresh**: untick for static tables that never change (for example a manually entered mapping).

Every loaded column costs memory. Remove columns you do not need (especially high-cardinality text such as comments or GUIDs) and filter out rows you will never analyse, such as test transactions or years outside scope.

## Exercise

+++ Order the steps
A query against SQL Server has these steps: (a) Added index column, (b) Filtered OrderDate to the last 3 years, (c) Removed 20 unused columns, (d) Added a custom column using a complex M function. In which order should they be, and why?

**Answer:** (b) and (c) first, because they fold and drastically reduce the data the database returns; then (d) and (a), which may break folding. Once folding breaks, all later steps run locally on whatever data was returned.
+++

@lesson m-language | M language essentials and error handling | 24
summary: Read and write M with confidence: let expressions, values, records, lists, tables, each and _, and robust error handling with try.

Everything you click in Power Query generates M. Reading it lets you fix problems faster, and writing a little of it lets you do things the menus cannot.

## let … in

A query is usually a `let` expression: a list of named steps, followed by `in` and the step to return.

```m
let
    Source = Csv.Document(File.Contents(DataFolder & "sales_products.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"ProductKey", Int64.Type}, {"UnitCost", Currency.Type}, {"UnitPrice", Currency.Type}
    }),
    #"Added Margin %" = Table.AddColumn(Typed, "List Margin %",
        each ([UnitPrice] - [UnitCost]) / [UnitPrice], Percentage.Type)
in
    #"Added Margin %"
```

Step names with spaces or special characters are written as `#"Step name"`. Each step usually refers to the previous one, but it can refer to any earlier step.

## Values and types

| Kind | Example |
|---|---|
| Number | `42`, `3.14` |
| Text | `"Mumbai"` (double quotes only) |
| Logical | `true`, `false` |
| Null | `null` |
| Date, time, datetime | `#date(2025, 3, 31)`, `#datetime(2025, 3, 31, 9, 0, 0)` |
| Duration | `#duration(1, 0, 0, 0)` (one day) |
| List | `{1, 2, 3}`, `{"a".."e"}` |
| Record | `[Name = "Asha", Age = 29]` |
| Table | `#table({"A", "B"}, {{1, 2}, {3, 4}})` |
| Function | `(x) => x * 2` |

M is **case-sensitive**: `Table.AddColumn` works, `table.addcolumn` does not, and `"Mumbai" = "mumbai"` is `false`.

## Accessing values

- A column of a table as a list: `Sales[SalesAmount]`
- A row of a table as a record: `Sales{0}` (the first row, zero-based)
- A field of a record: `Sales{0}[SalesAmount]`
- An item in a list: `{10, 20, 30}{1}` returns 20

## each and _

`each` is shorthand for a one-argument function, and `_` is that argument. These are identical:

```m
Table.SelectRows(Sales, each [Quantity] > 2)
Table.SelectRows(Sales, (row) => row[Quantity] > 2)
```

Inside `each`, `[Quantity]` means `_[Quantity]`, the field of the current row.

## Useful function families

- `Table.*`: SelectRows, AddColumn, Group, NestedJoin, TransformColumns, RenameColumns, Distinct, Sort
- `List.*`: Sum, Max, Min, Count, Distinct, Dates, Generate, Contains
- `Text.*`: Trim, Proper, Upper, Contains, StartsWith, Replace, Split, BeforeDelimiter, PadStart
- `Date.*`: Year, Month, StartOfMonth, EndOfMonth, AddDays, DayOfWeek, ToText
- `Number.*`: Round, RoundDown, From, Mod

See the [M cheat sheet](@/reference/m-cheatsheet.html) for a searchable list.

## Error handling with try … otherwise

`try` evaluates an expression and catches errors.

```m
= Table.AddColumn(Raw, "Amount Clean",
    each try Number.From([Amount]) otherwise null, type nullable number)
```

Without `otherwise`, `try` returns a record you can inspect:

```m
= Table.AddColumn(Raw, "Amount Check", each
    let
        result = try Number.From([Amount])
    in
        if result[HasError]
        then "Bad value: " & Text.From([Amount])
        else "OK")
```

The record has `HasError`, and either `Value` or `Error` (itself a record with `Reason`, `Message` and `Detail`). Newer versions also support `try … catch (e) => …` to work with the error inside an expression.

You can raise your own errors with `error`, for example to stop a refresh when a required column is missing:

```m
if Table.HasColumns(Source, "OrderID") then Source
else error Error.Record("Missing column", "The source file has no OrderID column.")
```

## Building a date table in M

A small but very useful script, which you will use in module 4:

```m
let
    StartDate = #date(2023, 1, 1),
    EndDate = #date(2025, 12, 31),
    Dates = List.Dates(StartDate, Duration.Days(EndDate - StartDate) + 1, #duration(1, 0, 0, 0)),
    AsTable = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(AsTable, {{"Date", type date}}),
    AddYear = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),
    AddMonthNo = Table.AddColumn(AddYear, "Month Number", each Date.Month([Date]), Int64.Type),
    AddMonth = Table.AddColumn(AddMonthNo, "Month", each Date.ToText([Date], [Format = "MMM", Culture = "en-US"]), type text),
    AddYearMonth = Table.AddColumn(AddMonth, "Year Month", each Date.ToText([Date], [Format = "yyyy-MM", Culture = "en-US"]), type text),
    AddQuarter = Table.AddColumn(AddYearMonth, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    AddWeekday = Table.AddColumn(AddQuarter, "Weekday", each Date.DayOfWeekName([Date], "en-US"), type text),
    AddWeekdayNo = Table.AddColumn(AddWeekday, "Weekday Number", each Date.DayOfWeek([Date], Day.Monday) + 1, Int64.Type)
in
    AddWeekdayNo
```

## Exercise

+++ Write it in M
Write a single step that keeps only rows where `Channel` is `"Online"` and `SalesAmount` is at least 5,000, then a step that adds a text column `Size` with `"Large"` for amounts over 20,000 and `"Standard"` otherwise.

**Solution:**

```m
FilteredOnline = Table.SelectRows(Typed, each [Channel] = "Online" and [SalesAmount] >= 5000),
AddedSize = Table.AddColumn(FilteredOnline, "Size",
    each if [SalesAmount] > 20000 then "Large" else "Standard", type text)
```
+++

@quiz
Q: Column profiling shows statistics that look wrong for a 2-million-row table. What is the most likely reason?
- Power Query cannot profile large tables
* Profiling is based on the top 1,000 rows by default
- The column has the wrong data type
- Query folding is turned off
E: By default, profiling uses only the first 1,000 rows. Switch to profiling the entire data set from the status bar.

Q: A budget file has one column per month and next year a new month column will be added. Which operation keeps working when the new column appears?
- Select the month columns and Unpivot columns
* Select the cost centre column and Unpivot other columns
- Transpose
- Pivot column
E: Unpivot other columns keeps the selected columns fixed and unpivots everything else, including columns added later.

Q: You need to list sales rows whose ProductKey does not exist in the Product table. Which join kind should you use?
- Inner
- Full outer
* Left anti
- Right outer
E: A left anti join returns rows from the first table with no match in the second, which is exactly the orphan rows.

Q: What is the difference between a Reference and a Duplicate query?
* A reference uses the original query's output as its source; a duplicate copies all the steps into an independent query
- A duplicate refreshes faster
- A reference cannot be loaded to the model
- They are identical
E: A referenced query depends on the original, so changes to the original flow through. A duplicate is a standalone copy.

Q: Which of these steps is most likely to break query folding against SQL Server?
- Filtering rows on a date column
- Removing columns
* Adding an index column
- Renaming a column
E: Index columns usually have no SQL equivalent in the generated query, so folding stops there and later steps run locally.

Q: Which expression correctly adds a typed column in M?
- Table.AddColumn(T, "Margin", [SalesAmount] - [TotalCost])
* Table.AddColumn(T, "Margin", each [SalesAmount] - [TotalCost], Currency.Type)
- Table.AddColumn(T, Margin = SalesAmount - TotalCost)
- table.addcolumn(T, "Margin", each [SalesAmount] - [TotalCost])
E: The third argument must be a function (each …), the optional fourth sets the type, and M is case-sensitive.

Q: A staging query cleans a raw file and three other queries reference it. The staging table should not appear in the model. What should you do?
- Delete the staging query
* Turn off Enable load for the staging query
- Turn off Include in report refresh
- Hide the table in Model view
E: Disabling load keeps the query running for its references but stops it creating a table in the model.

Q: What does try Number.From([Amount]) otherwise null do when Amount contains the text "N/A"?
- Fails the refresh
* Returns null for that row
- Returns 0
- Returns the text "N/A"
E: try catches the conversion error and otherwise supplies the fallback value, here null.

Q: Which two parameters does incremental refresh require?
- StartDate and EndDate
* RangeStart and RangeEnd
- FromDate and ToDate
- MinDate and MaxDate
E: Incremental refresh needs DateTime parameters named exactly RangeStart and RangeEnd, used to filter the table.
