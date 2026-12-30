---
slug: financial-pnl
title: Financial P&L and Budget Variance
level: Intermediate
dash: finance
datasets: fin_gl_transactions.csv, fin_accounts.csv, fin_cost_centers.csv, fin_budget.csv
summary: Build a profit and loss statement from general ledger postings, compare actuals with budget, and explain the variances finance leaders ask about.
hours: 10–12
skills: Chart of accounts modeling, P&L layout table, sign handling, budget vs actual, waterfall, calculation groups
---
## Business problem

The CFO of a manufacturer with three sales regions wants a monthly management pack in Power BI instead of Excel:

1. A **P&L statement** (revenue, COGS, gross profit, operating expenses, net income) by month, quarter and year.
2. **Actual versus budget** with variances by account and cost centre.
3. Clear explanations of the biggest variances, ready for the board.

**Prerequisites:** modules 3–6. This project teaches a classic finance pattern: a layout table that drives the P&L rows.

## The data

{{datasets}}

### Data dictionary

| Table | Column | Description |
|---|---|---|
| fin_gl_transactions | EntryID | Journal entry line ID |
| | PostingDate | Date posted to the ledger |
| | AccountKey | Key to the chart of accounts |
| | CostCenterKey | Key to cost centres |
| | Amount | Posted amount in USD. Revenue and costs are both positive; *Discounts & Returns* (4900) is negative revenue |
| | SourceSystem | AR, AP, GL or Payroll |
| fin_accounts | AccountKey, AccountName | 16 accounts |
| | AccountClass | Revenue, Cost of Goods Sold, Operating Expenses, Other |
| | AccountGroup | Revenue, COGS, People, Facilities, Sales & Marketing, Technology, Admin, Finance Costs, Tax |
| | PLSortOrder | Order of classes in the P&L |
| fin_cost_centers | CostCenterKey, CostCenterName, Division | Head Office, three commercial regions, Manufacturing, R&D |
| fin_budget | MonthStart, AccountKey, CostCenterKey, BudgetAmount | Monthly budget at account × cost centre grain |

## Step 1: Power Query

1. Load the four files: `GL`, `Account`, `CostCenter`, `Budget`. Set `PostingDate` and `MonthStart` to Date, amounts to fixed decimal.
2. Build a **P&L layout** table with **Enter data** (or a small CSV you add to the repository). It defines the rows of the statement, including subtotals that are not accounts:

| LineOrder | Line | LineType |
|---|---|---|
| 1 | Revenue | Group |
| 2 | Cost of goods sold | Group |
| 3 | Gross profit | Subtotal |
| 4 | Operating expenses | Group |
| 5 | Operating profit | Subtotal |
| 6 | Finance costs | Group |
| 7 | Tax | Group |
| 8 | Net income | Subtotal |
| 9 | Gross margin % | Ratio |

3. Create the **Date** table for 2024–2025 and add a `Fiscal Year` column if your company's year does not match the calendar.

## Step 2: Model

- `Account[AccountKey]` 1 → * `GL[AccountKey]` and 1 → * `Budget[AccountKey]`.
- `CostCenter[CostCenterKey]` 1 → * `GL` and `Budget`.
- `Date[Date]` 1 → * `GL[PostingDate]` and 1 → * `Budget[MonthStart]`.
- `PLLayout` is **disconnected** (no relationships). Sort `Line` by `LineOrder`.

Both facts share Account, CostCenter and Date, so actual and budget measures sit side by side in any visual.

## Step 3: DAX measures

```dax
// ---------- Base amounts
Actual = SUM ( GL[Amount] )
Budget = SUM ( Budget[BudgetAmount] )

Revenue = CALCULATE ( [Actual], Account[AccountGroup] = "Revenue" )
COGS = CALCULATE ( [Actual], Account[AccountGroup] = "COGS" )
Gross Profit = [Revenue] - [COGS]
Gross Margin % = DIVIDE ( [Gross Profit], [Revenue] )
Opex =
CALCULATE ( [Actual], Account[AccountClass] = "Operating Expenses" )
Operating Profit = [Gross Profit] - [Opex]
Finance Costs = CALCULATE ( [Actual], Account[AccountGroup] = "Finance Costs" )
Tax = CALCULATE ( [Actual], Account[AccountGroup] = "Tax" )
Net Income = [Operating Profit] - [Finance Costs] - [Tax]
Net Margin % = DIVIDE ( [Net Income], [Revenue] )

// ---------- Budget versions
Revenue Budget = CALCULATE ( [Budget], Account[AccountGroup] = "Revenue" )
COGS Budget = CALCULATE ( [Budget], Account[AccountGroup] = "COGS" )
Opex Budget = CALCULATE ( [Budget], Account[AccountClass] = "Operating Expenses" )
Net Income Budget =
[Revenue Budget] - [COGS Budget] - [Opex Budget]
    - CALCULATE ( [Budget], Account[AccountGroup] IN { "Finance Costs", "Tax" } )

// ---------- Variance with the right sign
// Favourable = positive for revenue and profit, and for costs BELOW budget
Variance =
VAR IsRevenue = SELECTEDVALUE ( Account[AccountGroup] ) = "Revenue"
RETURN
    IF ( IsRevenue, [Actual] - [Budget], [Budget] - [Actual] )

Variance % = DIVIDE ( [Variance], [Budget] )

// ---------- P&L statement driven by the layout table
P&L Value =
SWITCH (
    SELECTEDVALUE ( PLLayout[Line] ),
    "Revenue", [Revenue],
    "Cost of goods sold", [COGS],
    "Gross profit", [Gross Profit],
    "Operating expenses", [Opex],
    "Operating profit", [Operating Profit],
    "Finance costs", [Finance Costs],
    "Tax", [Tax],
    "Net income", [Net Income],
    "Gross margin %", [Gross Margin %]
)

P&L Budget =
SWITCH (
    SELECTEDVALUE ( PLLayout[Line] ),
    "Revenue", [Revenue Budget],
    "Cost of goods sold", [COGS Budget],
    "Gross profit", [Revenue Budget] - [COGS Budget],
    "Operating expenses", [Opex Budget],
    "Operating profit", [Revenue Budget] - [COGS Budget] - [Opex Budget],
    "Finance costs", CALCULATE ( [Budget], Account[AccountGroup] = "Finance Costs" ),
    "Tax", CALCULATE ( [Budget], Account[AccountGroup] = "Tax" ),
    "Net income", [Net Income Budget],
    "Gross margin %", DIVIDE ( [Revenue Budget] - [COGS Budget], [Revenue Budget] )
)

P&L Variance =
VAR Line = SELECTEDVALUE ( PLLayout[Line] )
VAR IsCost = Line IN { "Cost of goods sold", "Operating expenses", "Finance costs", "Tax" }
RETURN IF ( IsCost, [P&L Budget] - [P&L Value], [P&L Value] - [P&L Budget] )

P&L Format =
IF ( SELECTEDVALUE ( PLLayout[Line] ) = "Gross margin %", "0.0%", "$#,0" )
```

Set `P&L Value`, `P&L Budget` and `P&L Variance` to use a **dynamic format string** (Measure tools > Format > Dynamic) with the expression of `P&L Format`, so the ratio row shows as a percentage.

## Step 4: Report

**P&L page:** a matrix with `PLLayout[Line]` on rows, `'Date'[Year]` and `'Date'[Quarter]` on columns, and P&L Value, P&L Budget and P&L Variance as values. Bold subtotal rows with conditional formatting driven by `LineType`. Colour variances green or red.

**Variance page:** bar chart of `Variance` by `Account[AccountName]` sorted by size, a matrix of variance by cost centre and month, and a **waterfall** from budgeted net income to actual net income by account group.

**Trend page:** revenue and net income by month with budget lines.

{{dashboard}}

## Insights to present

From the 2025 data:

- **Revenue** reached about **$23.0M**, up about 18% on 2024 and about **4% above budget**.
- **Asia Pacific (CC40)** is the driver: revenue about **15% above budget** and up about 26% year on year, while North America and Europe were each about 2% below budget.
- **Gross margin** improved to about 42%, but **freight-in costs spiked in Q4 2025**, about **35% over budget**, eroding margin late in the year.
- **Europe's marketing spend** ran about **17% over budget** for the year, concentrated in the second half.
- **Net income** was about **$1.8M** (7.7% net margin), up from about $0.9M in 2024.

**Board summary:** “Growth is ahead of plan thanks to Asia Pacific. Two cost lines need control: Q4 freight and Europe marketing. We recommend renegotiating freight contracts and a mid-year review of regional marketing budgets.”

## Publish it to your portfolio

Finance projects impress hiring managers because they show you understand signs, subtotals and variance conventions. In your README, explain the layout-table pattern and the favourable/adverse sign convention, and include a screenshot of the P&L matrix.

## Stretch goals

- Replace the SWITCH measures with a **calculation group** for Actual, Budget, Variance and Variance %.
- Add **YTD** and **full-year forecast** (actuals to date plus budget for remaining months).
- Add an **account hierarchy** (Class > Group > Account) with drill-down in the P&L matrix.
