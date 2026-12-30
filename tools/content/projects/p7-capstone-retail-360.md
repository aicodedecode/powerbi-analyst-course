---
slug: capstone-retail-360
title: Capstone: Retail 360 Executive Analytics
level: Capstone
dash: capstone
datasets: sales_orders.csv, sales_products.csv, sales_customers.csv, sales_stores.csv, sales_targets.csv, cap_returns.csv, cap_marketing_spend.csv
summary: Bring everything together: an enterprise-style semantic model with sales, returns, targets and marketing spend, secured, version-controlled and deployed, with an executive story.
hours: 20–25
skills: Multi-fact modeling, calculation groups, field parameters, RLS, PBIP and Git, deployment pipeline, Copilot-ready model
---
## The brief

You are the new BI developer at *Bharat Retail* (the company from the first project). The leadership team wants a single **Retail 360** report that answers:

1. **Net performance:** what are net sales after returns, and how do they compare with last year and with target?
2. **Returns:** what is returned, through which channel, and why? What does it cost us?
3. **Marketing efficiency:** what return do we get on marketing spend by region and channel?
4. **Accountability:** each regional manager sees only their region; executives see everything.

It must be built like a professional team would build it: a clean, documented semantic model, version control, a test stage and a production app. **Prerequisites:** the whole course. Treat this as your flagship portfolio piece.

## The data

{{datasets}}

### New tables

| Table | Grain | Columns |
|---|---|---|
| cap_returns | One row per return | ReturnID, OrderID, OrderLine, ReturnDate, ReturnReason, ReturnQty, RefundAmount |
| cap_marketing_spend | Month × region × channel | MonthStart, Region, Channel (Search Ads, Social Ads, Print & Outdoor, Email & CRM), Spend (₹) |

`cap_returns` links to an order line through `OrderID` + `OrderLine`. Online has no Print & Outdoor spend.

## Milestone 1: Requirements and KPI definitions (2 hours)

Write a one-page requirements document before you build (it goes in your repository as `docs/requirements.md`):

| KPI | Definition |
|---|---|
| Gross Sales | Sum of SalesAmount by order date |
| Refunds | Sum of RefundAmount by return date |
| Net Sales | Gross Sales − Refunds |
| Return Rate (value) | Refunds ÷ Gross Sales |
| Marketing Spend | Sum of Spend |
| Marketing ROI (sales ÷ spend) | Gross Sales ÷ Marketing Spend, by region and month |
| % of Target | Gross Sales ÷ Target |

Agree which date drives each measure (order date for sales, return date for refunds). This is the kind of decision interviewers love to discuss.

## Milestone 2: Power Query and the model (5 hours)

1. Reuse the parameterised queries from the [Sales Performance project](@/projects/sales-performance.html).
2. Load `Returns` and `Marketing`. In `Returns`, bring in the `ProductKey`, `StoreKey` and `Channel` of the original order line with a **merge** on OrderID and OrderLine, so returns can be analysed by product, store and channel directly. (Alternatively, add a composite `OrderLineKey` to both tables.)
3. Model: four fact tables (`Sales`, `Returns`, `Targets`, `Marketing`) sharing conformed dimensions:

| Dimension | Sales | Returns | Targets | Marketing |
|---|---|---|---|---|
| Date | OrderDate | ReturnDate | MonthStart | MonthStart |
| Product | ✓ | ✓ (merged key) | | |
| Store | ✓ | ✓ (merged key) | | |
| Region | via Store | via Store | ✓ | ✓ |
| Channel | Sales[Channel] | Returns[Channel] | | |
| Marketing Channel | | | | ✓ |

4. Create small `Channel` (Store, Online) and `MarketingChannel` dimensions so slicers work across facts.
5. Hide all keys, set formats, sort orders, display folders and **descriptions on every measure** (this also makes the model Copilot-ready).

## Milestone 3: DAX (5 hours)

```dax
Gross Sales = SUM ( Sales[SalesAmount] )
Refunds = SUM ( Returns[RefundAmount] )
Net Sales = [Gross Sales] - [Refunds]
Return Rate = DIVIDE ( [Refunds], [Gross Sales] )
Returned Units = SUM ( Returns[ReturnQty] )
Return Lines = COUNTROWS ( Returns )

Marketing Spend = SUM ( Marketing[Spend] )
Marketing ROI = DIVIDE ( [Gross Sales], [Marketing Spend] )
Spend per Order = DIVIDE ( [Marketing Spend], DISTINCTCOUNT ( Sales[OrderID] ) )

Target Amount = SUM ( Targets[TargetAmount] )
% of Target = DIVIDE ( [Gross Sales], [Target Amount] )

Top Return Reason =
VAR T =
    ADDCOLUMNS ( VALUES ( Returns[ReturnReason] ), "@n", CALCULATE ( COUNTROWS ( Returns ) ) )
RETURN
    MAXX ( TOPN ( 1, T, [@n], DESC ), Returns[ReturnReason] )

Executive Headline =
"Net sales " & FORMAT ( [Net Sales], "₹#,0" )
    & " (" & FORMAT ( DIVIDE ( [Net Sales] - CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) ),
        CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) ) ), "+0.0%;-0.0%" )
    & " vs last year). Return rate " & FORMAT ( [Return Rate], "0.0%" ) & "."
```

Then add:

- A **calculation group** *Time Calc* with Current, YTD, PY, YoY and YoY % (module 6), applied to Gross Sales, Net Sales, Refunds and Marketing Spend.
- A **field parameter** to switch the main trend chart between Net Sales, Return Rate and Marketing ROI.

## Milestone 4: Report (5 hours)

1. **Executive summary:** headline measure as a dynamic text, KPIs, net sales trend with PY, % of target by region (colour-coded), ROI by region.
2. **Returns deep-dive:** return rate by channel and category, reasons (bar), returns trend, decomposition tree from Return Rate to Channel → Category → Reason.
3. **Marketing:** spend by channel and month, ROI by region, scatter of spend versus sales by region-month.
4. **Region detail** (drill-through on Region) and a **tooltip** page.
5. Apply a custom **theme JSON**, add alt text, set tab order, and build a **mobile layout** for the executive summary.

{{dashboard}}

## Milestone 5: Security, version control and deployment (4 hours)

1. **RLS:** a `RegionAccess` table (UserEmail, Region) and a dynamic role filtering `Region` with `USERPRINCIPALNAME()`; an *Executives* role with no filter. Test with **View as**.
2. Save as **PBIP**, initialise a Git repository, commit with meaningful messages, and push to GitHub. Include a `.gitignore` and a `docs/measures.md` generated from your model (the DAX query view's `INFO.VIEW.MEASURES()` function can list measures with their expressions).
3. If you have access to a Fabric or PPU workspace: connect the Dev workspace to Git, create a **deployment pipeline** Dev → Test → Prod with a deployment rule for the data source, and publish an **app** with an Executives audience and a Regional managers audience.
4. Configure **scheduled refresh**, and describe in your README how incremental refresh would be configured on Sales at scale.

## Insights to present

- **2025 net sales** of about **₹88 lakh** after about 4.6% of gross sales was refunded.
- **Returns are an online problem:** online return rate is about **8.3%** of value versus **3.0%** in stores; online Fashion is worst at about **10%**.
- **Top return reasons:** *Changed mind* and *Not as described*, which point to product information and sizing, not logistics.
- **Marketing ROI** is about **4.1×** gross sales per rupee of spend in 2025; Online achieves the best ROI (about 5.5×) and East and West the lowest (about 3.4×).
- **Targets:** North beat its 2025 target by a wide margin while Online fell about 16% short.

**Executive recommendation:** improve online product content and size guidance for Fashion to cut avoidable returns; rebalance marketing budget towards higher-ROI channels and regions; investigate Online's decline against target.

## What to show in interviews

Prepare a 10-minute walkthrough: the business problem, your KPI definitions (especially which date drives refunds), the model diagram, two DAX measures you are proud of, RLS, the Git history, and three insights with a recommendation. This single project covers most of what PL-300 and real hiring managers test.
