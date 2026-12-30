@module 07-visualization
title: Visualization and data storytelling
short: Visualization
summary: Choose the right visual, design clean pages, build themes, add bookmarks, drill-through, tooltips and navigation, use conditional formatting and analytics features, and design for mobile and accessibility.
outcomes: Pick the right visual for comparison, trend, composition, distribution and relationship questions | Design report pages with a clear hierarchy, consistent layout and purposeful colour | Create a theme JSON file and apply it | Build interactive reports with bookmarks, drill-through, report-page tooltips and navigation buttons | Make reports accessible and mobile friendly
@lesson choosing-visuals | Choosing the right visual | 18
summary: Match the visual to the question: comparison, trend, composition, distribution, relationship, KPI or detail.

Start from the question, not the chart gallery.

| Question type | Good visuals | Avoid |
|---|---|---|
| **Comparison** (which region sells most?) | Bar chart (horizontal, for long labels), column chart | Pie with many slices, 3D anything |
| **Trend over time** | Line chart, area chart (for a single series), column chart for few periods | Bar chart with time on the vertical axis |
| **Part of whole** | Stacked bar, 100% stacked bar, treemap, donut with 2–5 parts | Pie with 10 slices |
| **Variance and bridge** | Waterfall chart, bar with target line (bullet-style) | Two separate cards |
| **Distribution** | Histogram (column chart on binned values), box plot (custom visual) | Average-only cards |
| **Relationship** | Scatter chart, with size for a third measure (bubble) | Dual-axis lines for unrelated measures |
| **Single number** | Card, KPI visual (value, goal and trend) | Gauge for everything |
| **Detail and lookup** | Table, matrix with conditional formatting | Huge tables on the first page |
| **Geography** | Filled map (shape), map with bubbles, Azure Maps | Maps when location does not matter |
| **Ranking** | Sorted bar chart | Unsorted bars |

## Rules of thumb

- **Bars start at zero.** Truncated axes exaggerate differences. Line charts may start elsewhere, but say so.
- **Sort bars** by value unless the category has a natural order (months, age bands).
- **Horizontal bars** read better than vertical columns when labels are long.
- **Pies and donuts** only for a few parts of one whole, and only when the exact split matters less than “a big part is X”.
- **One message per visual.** If a chart needs a paragraph of explanation, split it.

## The visuals most used in real jobs

Card (and multi-row card or the new card visual), clustered bar and column, line, line and clustered column combo, matrix, table, slicer, map, scatter, waterfall, KPI, decomposition tree, key influencers and treemap. Master the formatting of these and you can build almost any business report.

## AppSource and custom visuals

The Visualizations pane has **Get more visuals** to add certified custom visuals from AppSource (for example a box plot or a Gantt chart). Many organisations restrict custom visuals, and some are not certified, so check your tenant's policy and prefer built-in visuals.

## Exercise

+++ Pick the visual
Choose a visual for each: (a) attrition rate by department; (b) monthly calls versus abandon rate; (c) how net income is built from revenue, costs and tax; (d) relationship between discount and margin by product.

**Answers:** (a) sorted horizontal bar chart; (b) line and clustered column combo, with calls as columns and abandon rate as a line on a secondary axis, clearly labelled; (c) waterfall; (d) scatter chart with discount on X, margin on Y and sales as bubble size.
+++

@lesson design-principles | Designing report pages people understand | 20
summary: Layout, hierarchy, whitespace, colour and text: the design habits that make a report feel professional.

## Start with the user and the questions

Write the three to five questions the page must answer, in order of importance. Each becomes a visual or a group of visuals. Anything that does not answer one of the questions is a candidate for removal.

## Layout: the Z pattern

People scan a page top-left to top-right, then down. Put:

1. **Top:** title, key filters (date, region) and KPI cards.
2. **Middle:** the main explanatory visuals (trend, breakdown).
3. **Bottom or next page:** details and tables.

Align visuals to a grid. In **View**, turn on *Gridlines* and *Snap to grid*, and use **Format > Align** and **Distribute**. Keep the same margins and gaps everywhere.

## Hierarchy and size

The most important number should be the biggest. KPIs at the top, then supporting charts. Use consistent visual sizes for things of equal importance.

## Colour with purpose

- Use a **neutral** base (greys) and one or two **accent** colours to highlight what matters (the current year, the selected region, values below target).
- Use colour consistently: if *Online* is blue on page 1, it is blue on page 5.
- Use red and green sparingly and never as the only signal; about 1 in 12 men has some colour vision deficiency. Add icons, labels or position.
- Keep the theme's colours rather than formatting visuals one by one.

## Declutter

- Remove default titles that repeat axis labels, gridlines you do not need, borders and shadows.
- Show **data labels** instead of axes when there are few bars.
- Use clear number formats: ₹2.4 Cr rather than 24,087,497.00.
- Replace legends with direct labels where possible.

## Text that guides

- Titles that state the insight help: “Online sales grew 31% while stores were flat” rather than “Sales by channel”.
- Use a text box or **smart narrative / Copilot narrative visual** for a short summary.
- Add a small *last refreshed* note.

## Storytelling structure

A good executive report follows **situation, complication, resolution**: what is happening (KPIs, trend), what is wrong or interesting (variance, outliers), and what to do (drill-down to the cause, recommended action). Build pages in this order and the meeting runs itself.

<figure class="diagram">
<svg viewBox="0 0 720 200" role="img" aria-labelledby="story-t story-d">
<title id="story-t">Story structure for a report</title>
<desc id="story-d">Three steps: situation shows KPIs and trend, complication shows variance and outliers, resolution shows drill-down and action.</desc>
<rect class="d-box" x="20" y="40" width="200" height="110" rx="6"/><text x="120" y="70" text-anchor="middle" class="d-title">1. Situation</text><text x="120" y="96" text-anchor="middle" class="d-small">KPIs, trend vs last year</text><text x="120" y="116" text-anchor="middle" class="d-small">"Where are we?"</text>
<line class="d-line" x1="222" y1="95" x2="258" y2="95"/>
<rect class="d-fact" x="260" y="40" width="200" height="110" rx="6"/><text x="360" y="70" text-anchor="middle" class="d-title">2. Complication</text><text x="360" y="96" text-anchor="middle" class="d-small">Variance, outliers, drivers</text><text x="360" y="116" text-anchor="middle" class="d-small">"What changed and why?"</text>
<line class="d-line" x1="462" y1="95" x2="498" y2="95"/>
<rect class="d-box" x="500" y="40" width="200" height="110" rx="6"/><text x="600" y="70" text-anchor="middle" class="d-title">3. Resolution</text><text x="600" y="96" text-anchor="middle" class="d-small">Drill-through, detail, action</text><text x="600" y="116" text-anchor="middle" class="d-small">"What do we do?"</text>
</svg>
<figcaption>Pages ordered as a story make reviews faster and decisions clearer.</figcaption>
</figure>

## Exercise

+++ Critique a page
A page has 14 visuals, five different colours for the same category, a pie chart with 12 slices, and a title “Dashboard”. List five improvements.

**Possible answers:** reduce to five or six visuals that answer the key questions and move the rest to a details page; apply a theme so categories keep consistent colours; replace the pie with a sorted bar chart; rename the title to state the insight or at least the scope; align visuals to a grid and add KPI cards at the top.
+++

@lesson themes | Report themes and theme JSON | 16
summary: Apply built-in themes, customise them, and write a theme JSON file that standardises colours, fonts and visual defaults.

A theme sets colours, fonts and default formatting for every visual, so you format once and every report looks consistent.

## Built-in and customised themes

**View > Themes** offers built-in themes. **Customize current theme** lets you change the data colours, text, visuals, page and filter pane defaults. **Save current theme** exports it as a JSON file you can reuse and share.

## A theme JSON file

```json
{
  "name": "Course Amber",
  "dataColors": ["#D4A500", "#2F4B7C", "#1B8A7A", "#B4532A", "#6B7486", "#7D8A2E"],
  "background": "#FFFFFF",
  "foreground": "#1C2130",
  "tableAccent": "#D4A500",
  "good": "#1D6F46",
  "neutral": "#D4A500",
  "bad": "#A32018",
  "textClasses": {
    "title": { "fontFace": "Segoe UI Semibold", "fontSize": 12, "color": "#1C2130" },
    "label": { "fontFace": "Segoe UI", "fontSize": 10, "color": "#505869" },
    "callout": { "fontFace": "Segoe UI Semibold", "fontSize": 28, "color": "#1C2130" }
  },
  "visualStyles": {
    "*": {
      "*": {
        "border": [{ "show": false }],
        "dropShadow": [{ "show": false }]
      }
    },
    "card": {
      "*": {
        "categoryLabels": [{ "fontSize": 10 }]
      }
    }
  }
}
```

Save it as `course-amber.json` and apply it with **View > Themes > Browse for themes**.

- `dataColors` is the series palette, in order.
- `good`, `neutral` and `bad` drive KPI and some conditional formatting colours.
- `textClasses` set fonts for titles, labels and callout values.
- `visualStyles` sets defaults per visual type (`*` means all visuals), using the same property names as the Format pane.

:::tip Use theme colours, not hex codes
When you pick a colour in the Format pane, choose from the theme palette rather than typing a hex code. Then changing the theme updates every visual. Hard-coded colours stay as they are.
:::

## Accessibility of themes

Check contrast between text and background (aim for at least 4.5:1 for normal text) and make sure the first few data colours are distinguishable for people with colour vision deficiencies. Built-in *Accessible* themes are a good starting point.

## Exercise

+++ Brand a report
Your company's colours are navy `#14213D` and orange `#FCA311`. Write the `dataColors`, `foreground` and `good`/`bad` entries for a theme, and explain one risk.

**Possible answer:**

```json
{
  "name": "Company",
  "dataColors": ["#14213D", "#FCA311", "#5C7AEA", "#8D99AE", "#2A9D8F", "#E76F51"],
  "foreground": "#14213D",
  "good": "#2A9D8F",
  "bad": "#E76F51"
}
```

Risk: orange text on white fails contrast, so use orange for bars and highlights, not for small text.
+++

@lesson interactivity | Bookmarks, drill-through, tooltips and navigation | 26
summary: Build interactive reports: drill-down, drill-through pages, report-page tooltips, bookmarks with buttons, page navigation, the selection pane and sync slicers.

## Drill-down in a hierarchy

Put a hierarchy (Year > Quarter > Month, or Category > Subcategory > Product) on a visual's axis. The drill icons at the top of the visual let users go down a level, expand all levels, or drill into a selected item.

## Drill-through pages

Drill-through lets users right-click a data point and jump to a detail page filtered to it.

1. Create a page named *Product details* with visuals about a single product.
2. In its **Visualizations pane > Build > Drill through** well, add `Product[ProductName]`.
3. Keep **Keep all filters** on if the page should also respect slicers from the source page.
4. Power BI adds a back button automatically. On any other page, right-click a product and choose **Drill through > Product details**.

**Cross-report drill-through** works between reports in the same workspace when enabled in both.

## Report-page tooltips

Replace the default tooltip with a small page:

1. Create a new page; in **Format > Page information**, turn on **Allow use as tooltip**.
2. Set **Canvas settings > Type** to *Tooltip* (a small size).
3. Add visuals: a mini trend, top products, a KPI.
4. In the page's **Tooltip** fields well, add the fields it should respond to (or leave it to respond automatically).
5. On the main visual, **Format > Properties > Tooltips** (location varies by version), set the type to *Report page* and choose the page.

Hovering a bar now shows a rich, filtered mini-report.

## Bookmarks

A bookmark captures the state of a page: filters, slicers, sort order, drill location, and which visuals are visible.

1. **View > Bookmarks** and **View > Selection** to open both panes.
2. Arrange the page (for example show a chart, hide a table) and select **Add** in Bookmarks. Rename it *Chart view*.
3. Hide the chart and show the table in the Selection pane; add another bookmark *Table view*.
4. In each bookmark's **…** menu, choose what it captures: *Data* (filters and slicers), *Display* (visibility, spotlight) and *Current page*, and whether it applies to *All visuals* or *Selected visuals*. Turning off *Data* for a view toggle stops it from resetting the user's slicers.
5. **Insert > Buttons** (or a shape or image), then set **Action > Type: Bookmark** and choose the bookmark.

A **bookmark navigator** (Insert > Buttons > Navigator > Bookmark navigator) creates a set of buttons from a bookmark group in one step.

## Page navigation

- **Page navigator** (Insert > Buttons > Navigator > Page navigator) creates tabs for every visible page.
- A button with **Action > Page navigation** goes to a specific page; the destination can also be conditional, driven by a measure that returns a page name.
- Hide utility pages (tooltips, drill-through targets) from the page tabs.

## Selection pane, grouping and layering

The Selection pane lists every object on the page. Use it to rename objects meaningfully, show and hide them, set **tab order** for keyboard users, and group objects (select several > **Group**) so they move and hide together.

## Sync slicers and edit interactions

Revisit [filters and interactions](@/course/02-powerbi-basics/filters-interactions.html): **Sync slicers** keeps selections consistent across pages, and **Edit interactions** controls which visuals respond to which.

:::exam Exam focus
PL-300's “Enhance reports for usability and storytelling” covers bookmarks, custom tooltips, interactions, navigation, sorting, sync slicers, the selection pane, drill-through (pages, filters, buttons), export settings, mobile design, personalization, accessibility and automatic page refresh. Most questions are about which feature solves a described need.
:::

## Exercise

+++ Chart or table toggle
Describe the steps to give users two buttons that switch between a chart and a table in the same spot, without resetting their slicer selections.

**Solution:** place the chart and table on top of each other. Hide the table in the Selection pane and add bookmark *Chart view*; then hide the chart, show the table and add bookmark *Table view*. For both bookmarks, untick **Data** so slicers are not captured, and set them to **Selected visuals** with the chart and table selected. Add two buttons with bookmark actions, or a bookmark navigator over a bookmark group.
+++

@lesson conditional-formatting | Conditional formatting | 16
summary: Colour scales, rules, field values, icons, data bars, and measure-driven formatting for backgrounds, fonts, titles and more.

Conditional formatting draws attention to what matters without extra visuals.

## In tables and matrices

Right-click a value field in the visual's well > **Conditional formatting**, then choose:

- **Background colour** or **Font colour**: by **gradient** (colour scale), **rules** (if value ≥ 1 then green) or **field value** (a measure that returns a colour).
- **Data bars**: in-cell bars.
- **Icons**: arrows, flags and traffic lights by rules.
- **Web URL**: make a column clickable.

## Measure-driven colours

The most flexible method is a measure that returns a colour, then **Format style: Field value**:

```dax
Target Colour =
VAR Pct = DIVIDE ( [Total Sales], [Target Amount] )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( Pct ), BLANK (),
        Pct >= 1, "#1D6F46",
        Pct >= 0.95, "#B98900",
        "#A32018"
    )
```

The same measure can colour bar charts (**Format > Bars > Colors > fx**), card values, titles and shapes, so your logic lives in one place. Colour names (`"Green"`) and hex codes both work.

## Beyond tables

Almost every property with an **fx** button accepts conditional formatting: data colours, titles, backgrounds, borders, and button text. This is how you build dynamic titles and alert banners.

## Good practice

- Do not rely on colour alone: add icons or values for accessibility.
- Use one consistent rule set (for example the same thresholds for “behind target”) across the report.
- Gradients work best for a single direction (low to high). For good versus bad around a target, use diverging colours with a clear centre.

## Exercise

+++ Highlight the worst suppliers
In the supply chain project, colour each supplier's OTIF % red below 75%, amber from 75% to 90%, and green above 90%, using rules.

**Solution:** right-click OTIF % in the table > Conditional formatting > Background colour. Format style **Rules**: *If value ≥ 0 and < 0.75* (number) then red; *≥ 0.75 and < 0.9* then amber; *≥ 0.9 and ≤ 1* then green. Because OTIF is stored as a decimal (0 to 1), enter the thresholds as decimals, or switch the rule type to *Percent* only if you mean percentiles of the range, which is a common mistake.
+++

@lesson analytics-features | Analytics features: trends, forecasts, outliers and AI visuals | 18
summary: Reference lines, error bars, forecasting, anomaly detection, Analyze, grouping and binning, clustering, and the AI visuals.

## The Analytics pane

Select a visual and open the **Analytics** tab (magnifying glass) in the Visualizations pane. Depending on the visual you can add:

- **Constant line** (a target), **average**, **median**, **min**, **max** and **percentile** lines.
- **Trend line** (linear) on line and scatter charts.
- **Forecast** on line charts with a continuous date axis: set the forecast length, confidence interval and seasonality.
- **Error bars** using upper and lower bound measures.
- **Find anomalies** on line charts: Power BI flags points outside the expected range and can explain possible causes.

## Analyze: explain the increase

Right-click a data point on a column or line chart > **Analyze > Explain the increase** (or decrease), or **Find where this distribution is different**. Power BI looks for dimensions that contribute most to the change and shows candidate visuals.

## Grouping, binning and clustering

- **Groups**: select several data points or values (Ctrl+click), right-click > **Group data**. Useful for ad hoc categories such as “Metro cities”.
- **Bins**: right-click a numeric column > **New group** > **Bin**, by size (every ₹1,000) or count of bins. Bins turn a continuous number into a histogram axis.
- **Clustering**: on a scatter chart, **…** > **Automatically find clusters** creates a cluster field from the measures shown.

## AI visuals

- **Key influencers**: which factors drive an outcome (for example, what increases the likelihood an employee leaves). Great for the HR project.
- **Decomposition tree**: drill into a measure by any dimension, choosing the next split yourself or letting AI pick the highest or lowest value.
- **Q&A**: users ask questions in natural language and get a visual.
- **Smart narrative / narrative visual with Copilot**: generates text summarising the page.

:::warning Explain, do not overclaim
Key influencers and anomaly explanations are statistical associations. Present them as leads (“employees with overtime are 2.3 times more likely to leave”), not proof of cause.
:::

## Exercise

+++ Find seasonality
On a monthly line chart of sales, add a forecast for the next 6 months. What seasonality setting suits the course data, and what does the forecast show?

**Answer:** monthly data with an annual pattern has a seasonality of 12 points. The forecast continues the upward trend with a peak in October and November, reflecting the festive season in the data.
+++

@lesson mobile-accessibility | Mobile layouts, accessibility and report settings | 18
summary: Design phone layouts, make reports usable with keyboards and screen readers, and configure export, personalization and automatic page refresh.

## Mobile layout

1. **View > Mobile layout** opens a phone-shaped canvas.
2. Drag visuals from the page visuals pane onto the phone canvas; resize them for a portrait screen.
3. Put KPIs and the one or two most important visuals first; long tables rarely work on a phone.
4. Visuals can have mobile-specific formatting (smaller fonts, hidden legends).

In the Power BI mobile app, users see this layout in portrait mode. Pages without a mobile layout show the desktop page.

## Accessibility checklist

Microsoft's [accessibility guidance for Power BI reports](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-overview) covers the details. The essentials:

- **Alt text** for every visual (Format > General > Alt text). Describe the insight, and use a dynamic measure for alt text when values change.
- **Tab order** in the Selection pane, so keyboard users move through visuals in a logical order. Hide decorative shapes from tab order.
- **Titles and labels** on every visual; avoid relying on legends and colour alone.
- **Contrast** of at least 4.5:1 for text.
- **Markers** on line charts (different shapes per series) for people who cannot distinguish colours.
- **Show as a table** (<kbd>Alt</kbd>+<kbd>Shift</kbd>+<kbd>F11</kbd>) lets screen reader users read a visual's data.

## Personalization

**Report settings > Personalize visuals** lets viewers change a visual's type, fields and formatting for themselves in the Service, without editing the report, and save it as a personal bookmark.

## Export settings

In the Service and in **File > Options > Report settings**, control whether users can **export data** (summarised only, underlying data, or none), and whether visuals can be exported to PowerPoint, PDF or Excel. Sensitive reports often allow only summarised data.

## Automatic page refresh

For DirectQuery sources, **Page refresh** (Format pane for the page) refreshes visuals on an interval (fixed interval) or when a change-detection measure changes. Capacity admins set minimum intervals. Import models do not benefit; they refresh on schedule.

## Exercise

+++ Make a page accessible
List the steps to make the sales overview page accessible.

**Answer:** add alt text to each visual that states the key message; set a logical tab order and hide decorative shapes from it; ensure each visual has a clear title; check text contrast against the theme; add markers to line charts; use data labels or icons so colour is not the only signal; test with the keyboard (Tab, Ctrl+Right arrow into visuals, Esc to leave) and with Show as a table.
+++

@quiz
Q: Which visual is best to show how net income is built up from revenue, costs and tax?
- Pie chart
* Waterfall chart
- Scatter chart
- Gauge
E: A waterfall chart shows how positive and negative contributions add up from a starting value to an ending value.

Q: A report must show a detailed page for a product when a user right-clicks that product on any page. Which feature do you use?
- Bookmarks
* Drill-through
- Report-page tooltip
- Sync slicers
E: Drill-through pages are filtered to the selected item and are reached from a right-click menu or a button.

Q: A bookmark that toggles between a chart and a table keeps resetting users' slicer selections. What should you change?
* Turn off the Data option for the bookmark
- Turn off the Display option for the bookmark
- Add a page navigator
- Group the visuals
E: The Data option captures filters and slicers. Turning it off lets the bookmark change only visibility.

Q: Where do you set the order in which keyboard users move between visuals?
- The Filters pane
* The Selection pane (tab order)
- The Bookmarks pane
- Report settings
E: The Selection pane has a Tab order view that controls keyboard navigation and can hide decorative objects.

Q: Which file format do Power BI report themes use?
- XML
* JSON
- CSV
- TMDL
E: Themes are JSON files with properties such as dataColors, textClasses and visualStyles.

Q: You need bar colours that turn red when sales are below target, with the logic reused on several visuals. What is the best approach?
- Format each bar manually
* A measure that returns a colour, used with Field value conditional formatting
- A theme JSON with red as the first colour
- A bookmark per state
E: A colour measure centralises the logic and works anywhere a property offers fx conditional formatting.

Q: Which AI visual helps you find the factors most associated with employees leaving?
- Decomposition tree
* Key influencers
- Q&A
- Smart narrative
E: Key influencers analyses which factors are associated with an outcome or with a measure increasing.

Q: Select the TWO features that help screen reader users understand a visual.
* Alt text
- Gradient backgrounds
* Show as a table
- Drop shadows
E: Alt text describes the visual, and Show as a table exposes its data in a readable grid.

Q: Automatic page refresh is most useful for which kind of semantic model?
- Import models refreshed daily
* DirectQuery models over frequently changing data
- Models with calculation groups
- Paginated reports
E: Automatic page refresh re-queries DirectQuery sources on an interval or on change detection. Import data only changes at refresh.
