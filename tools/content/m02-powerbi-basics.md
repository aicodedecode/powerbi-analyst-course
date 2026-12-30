@module 02-powerbi-basics
title: Power BI basics: interface, Get Data and your first report
short: Power BI basics
summary: Find your way around Power BI Desktop, load the sales data, build a first report page and learn how filters, slicers and visual interactions work.
outcomes: Name the views and panes of Power BI Desktop and what each is for | Load CSV files with Get Data and choose between Load and Transform | Build a report page with cards, a bar chart, a line chart, a matrix and slicers | Control filtering with the filter pane, slicers and edit interactions
@lesson interface-tour | A tour of Power BI Desktop | 15
summary: The ribbon, the four views, the Data, Visualizations and Filters panes, and where everything lives.

Open Power BI Desktop and start a blank report. Here is what you see and what each part does.

{{pbi_shell_interface}}

## The views

On the left edge are the view icons. In current versions there are up to five:

| View | What you do there |
|---|---|
| **Report view** | Build pages with visuals. This is where users see your work. |
| **Table view** (formerly *Data view*) | See the rows of a loaded table, check values, add calculated columns. |
| **Model view** | See tables and relationships as a diagram, set properties, create relationships. |
| **DAX query view** | Write and run DAX queries against your model, for testing and debugging. |
| **TMDL view** | Script and edit the model definition as code (TMDL). Appears in newer releases. |

## The ribbon

Across the top: **Home** (Get data, Transform data, Refresh, Publish), **Insert** (visuals, text boxes, buttons, shapes), **Modeling** (new measure, new column, manage roles), **View** (themes, page view, mobile layout, panes), **Optimize** (Performance Analyzer, pause visuals) and **Help**. Ribbon layouts change slightly between releases, so if a button moves, use the search box in the title bar.

## The panes on the right

- **Data pane** (formerly *Fields*): every table, column and measure in the model. Drag fields onto visuals.
- **Visualizations pane**: choose a visual type; the *Build* tab has wells such as X-axis, Y-axis, Legend and Values; the *Format* tab styles the visual; the *Analytics* tab adds reference lines and forecasts.
- **Filters pane**: filters on this visual, on this page or on all pages.

Other panes open from the **View** ribbon: Bookmarks, Selection, Sync slicers, Performance analyzer.

## The canvas and pages

The white area is the canvas, by default 16:9. Pages appear as tabs along the bottom, like sheets in Excel. Double-click a tab to rename it.

:::tip Learn three shortcuts now
<kbd>Ctrl</kbd>+<kbd>S</kbd> saves, <kbd>Ctrl</kbd>+<kbd>Z</kbd> undoes, and holding <kbd>Ctrl</kbd> while clicking a visual element in Report view multi-selects data points. The [shortcuts page](@/reference/shortcuts.html) has many more.
:::

## Options worth setting once

Go to **File > Options and settings > Options**:

- **Current file > Data load**: untick **Auto date/time** for new files. It creates a hidden date table for every date column, which bloats models. You will build a proper date table in module 4.
- **Global > Data load**: untick Auto date/time for new files, so every new report starts clean.
- **Current file > Regional settings**: set the locale used to interpret dates and numbers in imported text.

@lesson get-data | Get Data: connecting to files and databases | 16
summary: Load the course CSVs, preview data, and decide between Load and Transform Data. Plus a first look at other sources.

## Load the sales files

1. On the **Home** ribbon select **Get data > Text/CSV**.
2. Browse to `sales_orders.csv` and select **Open**.
3. A preview appears. Check the **File origin** (65001: Unicode UTF-8), the **Delimiter** (comma) and **Data type detection** (*Based on first 200 rows*).
4. Choose **Transform Data** rather than **Load**. Transform opens Power Query so you can check types and rename the query before anything is loaded.
5. In Power Query, rename the query from `sales_orders` to `Sales` by double-clicking its name in the Queries pane.
6. Repeat for `sales_products` (rename to `Product`), `sales_customers` (`Customer`) and `sales_stores` (`Store`).
7. Select **Close & Apply**.

:::note Load or Transform?
**Load** sends the data straight into the model with Power Query's automatic steps. **Transform Data** opens the Power Query editor first. In real work, almost always choose Transform: it lets you fix types, remove columns you do not need and give queries good names before they become tables.
:::

{{pbi_csv_get_data}}

## What Power BI did automatically

Look at **Applied steps** in Power Query for the Sales query. You will see:

- **Source**: reads the CSV file.
- **Promoted Headers**: uses the first row as column names.
- **Changed Type**: guesses a type for each column.

Automatic type detection is helpful but not always right. Here it may set `DiscountPct` to decimal (correct) and the money columns to decimal (better as fixed decimal). You will refine these in module 3.

## Other common sources

| Source | Where in Get data | Notes |
|---|---|---|
| Excel workbook | Excel workbook | Choose sheets or named tables; prefer tables |
| Folder | More > Folder | Combine many files with the same structure |
| SQL Server / Azure SQL | SQL Server | Import or DirectQuery; can write a native SQL query |
| SharePoint folder / list | More > Online Services | Common for team-maintained files |
| Web / API | Web | Tables from pages, or JSON from APIs |
| Power BI semantic models | Power BI semantic models | Live connection to a published, shared model |
| OneLake catalog / Fabric | OneLake catalog | Lakehouses, warehouses and semantic models in Fabric |
| Dataverse | Dataverse | Data from Power Apps and Dynamics 365 |

## Storage mode at a glance

When you connect to a database, Power BI asks how to connect:

- **Import** copies the data into the model. Fastest queries and full DAX and Power Query support, but data is only as fresh as the last refresh.
- **DirectQuery** leaves data in the source and sends queries at report time. Always current, but slower and with some limitations.
- **Direct Lake** (Fabric only) reads Delta tables in OneLake directly into memory: close to Import speed without copying data on refresh.

Module 9 compares them in depth. For files, Import is the only option.

## Exercise

+++ Load the rest of the sales data
Load `sales_targets.csv` as a query named `Targets`. What type should `MonthStart` have, and what is the grain of this table?

**Answer:** `MonthStart` should be a Date. The grain is one row per month per region, which is coarser than the Sales table (one row per order line). That difference matters when you relate Targets to the model in module 4: it will relate to the date table at month level and to region, not to individual stores.
+++

@lesson first-report | Build your first report page | 22
summary: Step by step: KPI cards, a bar chart, a line chart, a matrix and slicers, then format it into something presentable.

With Sales, Product, Customer and Store loaded, go to **Model view**. Power BI has probably detected relationships automatically (lines between tables) because the key columns share names. Check that `Sales[ProductKey]` connects to `Product[ProductKey]`, `Sales[CustomerKey]` to `Customer[CustomerKey]` and `Sales[StoreKey]` to `Store[StoreKey]`. If one is missing, drag the key from Sales onto the matching key in the dimension.

{{pbi_shell_first_report}}

## Step 1: your first measure

Rather than dragging the raw `SalesAmount` column into visuals (an *implicit* measure), create an explicit measure:

1. In the Data pane, right-click the **Sales** table and choose **New measure**.
2. Type the formula below and press <kbd>Enter</kbd>.

```dax
Total Sales = SUM ( Sales[SalesAmount] )
```

3. With the measure selected, use **Measure tools** on the ribbon to set the format to currency with no decimals.

Add two more the same way:

```dax
Total Quantity = SUM ( Sales[Quantity] )

Order Count = DISTINCTCOUNT ( Sales[OrderID] )
```

:::tip Why explicit measures?
Explicit measures have a name, a format and one definition reused everywhere. They are required for features such as calculation groups, and they make your model clear for anyone connecting to it. Many teams hide raw numeric columns so only measures are used.
:::

## Step 2: KPI cards

1. Select an empty part of the canvas, then select the **Card** visual in the Visualizations pane. (Recent releases also offer a new *Card* visual with multiple values; either works.)
2. Drag **Total Sales** into the card's field well.
3. Repeat for **Order Count** and **Total Quantity**. Arrange the three cards across the top.

## Step 3: sales by category

1. Add a **Clustered bar chart**.
2. Drag `Product[Category]` to the Y-axis and **Total Sales** to the X-axis.
3. Sort by Total Sales descending (the **…** menu on the visual > **Sort axis**).

## Step 4: trend over time

1. Add a **Line chart**.
2. Drag `Sales[OrderDate]` to the X-axis. If Auto date/time is on, Power BI shows a Year > Quarter > Month > Day hierarchy; otherwise it plots individual dates. For now, use the hierarchy and drill down to month.
3. Drag **Total Sales** to the Y-axis.

You will replace this with a proper date table in module 4.

## Step 5: a matrix

1. Add a **Matrix**.
2. Rows: `Store[Region]`, then `Store[City]` below it.
3. Columns: `Product[Category]`.
4. Values: **Total Sales**.
5. Use the drill-down icons at the top of the matrix to expand regions into cities.

## Step 6: slicers

1. Add a **Slicer** with `Sales[Channel]`. In Format, set the style to **Tile** buttons.
2. Add another slicer with `Customer[Segment]`, set to **Dropdown**.
3. Click *Online* and watch every visual on the page update.

## Step 7: make it presentable

- Add a title with **Insert > Text box**: “Sales overview”.
- Apply a theme from **View > Themes**.
- Align visuals with **Format > Align** and leave consistent gaps.
- Give each visual a clear title, for example “Sales by category” rather than “Total Sales by Category”.

Save the file as `Sales Overview.pbix`.

<figure class="diagram">
<svg viewBox="0 0 720 360" role="img" aria-labelledby="wf-t wf-d">
<title id="wf-t">Wireframe of the first report page</title>
<desc id="wf-d">Title and slicers at the top, three KPI cards, a bar chart of sales by category, a line chart of the monthly trend and a matrix by region and category.</desc>
<rect class="d-box" x="20" y="16" width="420" height="34" rx="4"/><text x="34" y="38" class="d-title">Sales overview</text>
<rect class="d-box" x="460" y="16" width="110" height="34" rx="4"/><text x="472" y="38" class="d-small">Channel slicer</text>
<rect class="d-box" x="585" y="16" width="115" height="34" rx="4"/><text x="597" y="38" class="d-small">Segment slicer</text>
<rect class="d-fact" x="20" y="66" width="220" height="64" rx="4"/><text x="34" y="92" class="d-small">Total Sales</text><text x="34" y="118" class="d-title">₹2.41 Cr</text>
<rect class="d-fact" x="250" y="66" width="220" height="64" rx="4"/><text x="264" y="92" class="d-small">Order Count</text><text x="264" y="118" class="d-title">4,035</text>
<rect class="d-fact" x="480" y="66" width="220" height="64" rx="4"/><text x="494" y="92" class="d-small">Total Quantity</text><text x="494" y="118" class="d-title">11,141</text>
<rect class="d-box" x="20" y="146" width="300" height="200" rx="4"/><text x="34" y="168" class="d-small">Sales by category</text>
<rect class="d-accent" x="34" y="184" width="240" height="22" rx="2"/><rect class="d-accent" x="34" y="214" width="190" height="22" rx="2"/><rect class="d-accent" x="34" y="244" width="120" height="22" rx="2"/><rect class="d-accent" x="34" y="274" width="40" height="22" rx="2"/>
<rect class="d-box" x="336" y="146" width="364" height="96" rx="4"/><text x="350" y="168" class="d-small">Monthly trend</text>
<polyline class="d-line" points="352,226 400,214 448,220 496,200 544,206 592,184 640,190 684,176" style="stroke:var(--accent-strong);stroke-width:3"/>
<rect class="d-box" x="336" y="250" width="364" height="96" rx="4"/><text x="350" y="272" class="d-small">Matrix: region × category</text>
</svg>
<figcaption>A simple, common layout: filters on top, KPIs, then the breakdown and the trend.</figcaption>
</figure>

@lesson filters-interactions | Filters, slicers and visual interactions | 18
summary: Visual, page and report filters, how slicers differ, cross-filtering versus cross-highlighting, and editing interactions.

Filtering is how people ask their own questions of your report. There are several ways to filter, and users will judge your report by whether they behave as expected.

## Levels of filters in the Filters pane

| Level | Affects | Example |
|---|---|---|
| **Filters on this visual** | One visual | Top 5 products by sales in one bar chart |
| **Filters on this page** | All visuals on the page | Only the year 2025 |
| **Filters on all pages** | Every page | Exclude the test store |
| **Drill-through filters** | A drill-through target page | Show details for the selected product |

Filter types include **basic** (tick values), **advanced** (contains, is greater than, is blank) and **Top N** (top or bottom N items by a measure). You can lock or hide filters in the pane, so report consumers cannot change filters that define the report.

## Slicers versus the filter pane

Slicers are visuals on the canvas, so they are obvious to users and can be styled. The filter pane is tidier and supports more filter types. A good rule: use slicers for the two or three filters people change all the time (date range, region, channel), and the filter pane for the rest.

Slicers can be **synced** across pages (**View > Sync slicers**), so a region chosen on page 1 stays selected on page 2.

## Cross-filtering and cross-highlighting

Click a bar in one visual and the others react:

- **Cross-highlighting** (default for most column and bar charts): other visuals show the selected portion highlighted and the rest dimmed.
- **Cross-filtering**: other visuals are filtered to show only the selected data.

## Edit interactions

Sometimes you do not want a visual to react. A card showing *Total Sales for the whole company* should not change when someone clicks a category.

1. Select the visual that will *send* the filter (the bar chart).
2. On the **Format** ribbon, select **Edit interactions**.
3. Small icons appear on every other visual: **Filter**, **Highlight** or **None**. Select **None** on the card.
4. Select **Edit interactions** again to turn editing off.

:::exam Exam focus
Expect questions such as “a user selects a category in a bar chart; the card must not change. What should you do?” The answer is **Edit interactions** and **None**, not a visual-level filter.
:::

## Saving: PBIX and PBIP

- **PBIX** is a single file containing report, model and (for Import) data. Easy to share and back up.
- **PBIP** (Power BI Project) saves the report and semantic model as folders of text files, including the model in **TMDL** format. It is designed for source control with Git, which you will use in module 8. Save as PBIP from **File > Save as** and choose *Power BI project files (*.pbip)*.

## Exercise

+++ Configure the interactions
On your first report page: (1) make clicking a category in the bar chart filter (not highlight) the line chart; (2) stop the three KPI cards from reacting to the matrix; (3) add a page-level filter that keeps only 2024 and 2025 orders.

**Solution:**

1. Select the bar chart, select **Format > Edit interactions**, and choose the **Filter** icon on the line chart.
2. Select the matrix and choose **None** on each card.
3. In the Filters pane, drag `Sales[OrderDate]` to **Filters on this page**, choose **Advanced filtering**, and set *is on or after* 1 January 2024. (Once you have a date table, filter on `Date[Year]` instead.)
+++

@quiz
Q: Which Power BI Desktop view do you use to create and inspect relationships between tables?
- Report view
- Table view
* Model view
- DAX query view
E: Model view shows tables as a diagram and is where you create, edit and inspect relationships and table properties.

Q: You load a CSV with Get data. Why is Transform Data usually better than Load?
- Load cannot read CSV files
* It opens Power Query so you can fix types, rename queries and remove columns before loading
- Transform Data loads data faster
- Load creates DirectQuery tables
E: Transform Data opens the Power Query editor first, so problems are fixed before they reach the model.

Q: What is the main advantage of creating an explicit measure instead of dragging a numeric column into a visual?
- Implicit measures cannot be summed
* An explicit measure has one reusable definition, a name and a format, and is required for features such as calculation groups
- Explicit measures are stored on disk
- Visuals refresh faster with implicit measures
E: Explicit measures are reusable, documented and formatted once. Calculation groups only work with explicit measures.

Q: Which setting should you usually turn off before building a model with its own date table?
- Background data
* Auto date/time
- Relationship auto-detection
- Q&A
E: Auto date/time creates a hidden date table for every date column, which bloats the model. A proper date table replaces it.

Q: A card should always show company-wide sales, even when a user clicks a bar in a category chart. What should you do?
- Add a visual-level filter to the card
* Use Edit interactions and set the card's interaction to None
- Lock the card
- Put the card on another page
E: Edit interactions controls how visuals respond to selections in other visuals. None stops the card from reacting.

Q: Which filter level applies to every page in a report?
- Filters on this visual
- Filters on this page
* Filters on all pages
- Drill-through filters
E: Report-level filters, shown as Filters on all pages, apply to every page.

Q: Which file format stores the report and semantic model as folders of text files suited to Git?
- PBIX
- PBIT
* PBIP
- CSV
E: The Power BI Project format (PBIP) stores definitions as text, including the semantic model in TMDL, which works well with source control.

Q: A user wants a region selected on the Overview page to stay selected on the Details page. Which feature does this?
- Bookmarks
* Sync slicers
- Drill-through
- Edit interactions
E: The Sync slicers pane lets the same slicer selection apply across chosen pages.
