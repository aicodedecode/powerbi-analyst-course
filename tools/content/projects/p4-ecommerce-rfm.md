---
slug: ecommerce-rfm
title: E-commerce Customer Analytics and RFM Segmentation
level: Intermediate
dash: ecommerce
datasets: ecom_orders.csv, ecom_order_items.csv, ecom_customers.csv, ecom_products.csv
summary: Understand an online beauty retailer's customers: revenue, order value, repeat behaviour, cohorts and RFM segments that marketing can act on.
hours: 10–12
skills: Header-detail facts, customer-level virtual tables, RFM scoring, cohorts, dynamic segmentation
---
## Business problem

*Glow & Co*, an online beauty and wellness retailer selling in eight countries, wants to spend its marketing budget smarter. The CMO asks:

1. How are revenue, orders and average order value developing?
2. How many customers come back, and which acquisition channels bring the most valuable customers?
3. Which customers should we reward, win back or stop discounting? (RFM segmentation)

**Prerequisites:** modules 3–6.

## The data

{{datasets}}

### Data dictionary

| Table | Column | Description |
|---|---|---|
| ecom_orders | OrderID, CustomerID, OrderDate | Order header |
| | Status | Delivered, Returned or Cancelled |
| | Device | Mobile, Desktop, Tablet |
| | CouponCode | Blank, WELCOME10, SAVE15 or FREESHIP |
| | ShippingFee | USD; free over $50 or with FREESHIP |
| ecom_order_items | OrderID, LineNumber, ProductID, Quantity, UnitPrice | Order lines; UnitPrice is after coupon discount |
| ecom_customers | CustomerID, SignupDate, Country, AcquisitionChannel, AgeBand | One row per customer |
| ecom_products | ProductID, ProductName, Category, ListPrice | 120 products in 5 categories |

## Step 1: Power Query

1. Load all four files with clean names: `Orders`, `OrderItems`, `Customer`, `Product`.
2. Decide the fact grain. Revenue lives in **OrderItems**, while Status, Device and Coupon live in **Orders**. Two good options:
   - **Merge** the header columns you need (OrderDate, CustomerID, Status, Device, CouponCode) into OrderItems to make one fact at line grain, and keep `Orders` only for shipping fees; or
   - Keep both as facts with a relationship Orders 1 → * OrderItems. This is a *header-detail* pattern; it works, but filters from Orders' dimensions reach OrderItems through Orders, which can be slower.
   This guide uses the first option: a `Sales` fact at line grain.
3. In `Sales`, add `LineAmount = [Quantity] * [UnitPrice]` (Currency).
4. Replace blank `CouponCode` with `"None"`.

```m
let
    Items = OrderItems,
    Merged = Table.NestedJoin(Items, {"OrderID"}, Orders, {"OrderID"}, "Hdr", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Merged, "Hdr", {"CustomerID", "OrderDate", "Status", "Device", "CouponCode"}),
    Amount = Table.AddColumn(Expanded, "LineAmount", each [Quantity] * [UnitPrice], Currency.Type),
    Coupon = Table.ReplaceValue(Amount, "", "None", Replacer.ReplaceValue, {"CouponCode"})
in
    Coupon
```

## Step 2: Model

- `Customer[CustomerID]` 1 → * `Sales[CustomerID]`; `Product[ProductID]` 1 → * `Sales[ProductID]`.
- `Date[Date]` 1 → * `Sales[OrderDate]` (active) and 1 → * `Customer[SignupDate]` (inactive, for acquisition trends).
- `Orders` (for shipping) related to Date on OrderDate, or hidden if you do not analyse shipping.

## Step 3: DAX measures

```dax
// ---------- Core (delivered orders only)
Net Revenue = CALCULATE ( SUM ( Sales[LineAmount] ), Sales[Status] = "Delivered" )
Orders = CALCULATE ( DISTINCTCOUNT ( Sales[OrderID] ), Sales[Status] = "Delivered" )
AOV = DIVIDE ( [Net Revenue], [Orders] )
Active Customers = CALCULATE ( DISTINCTCOUNT ( Sales[CustomerID] ), Sales[Status] = "Delivered" )
Revenue per Customer = DIVIDE ( [Net Revenue], [Active Customers] )

Return Rate (orders) =
DIVIDE (
    CALCULATE ( DISTINCTCOUNT ( Sales[OrderID] ), Sales[Status] = "Returned" ),
    DISTINCTCOUNT ( Sales[OrderID] )
)

// ---------- Repeat behaviour
Repeat Customers =
COUNTROWS (
    FILTER (
        VALUES ( Sales[CustomerID] ),
        CALCULATE ( DISTINCTCOUNT ( Sales[OrderID] ), Sales[Status] = "Delivered" ) > 1
    )
)
Repeat Rate = DIVIDE ( [Repeat Customers], [Active Customers] )

New Customers =
VAR MinD = MIN ( 'Date'[Date] )
VAR MaxD = MAX ( 'Date'[Date] )
RETURN
    COUNTROWS (
        FILTER (
            ADDCOLUMNS (
                VALUES ( Sales[CustomerID] ),
                "@First", CALCULATE ( MIN ( Sales[OrderDate] ), REMOVEFILTERS ( 'Date' ), Sales[Status] = "Delivered" )
            ),
            [@First] >= MinD && [@First] <= MaxD
        )
    )

// ---------- RFM inputs (as of the last order date in the data)
RFM As Of = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )

Recency Days =
VAR LastBuy = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS ( 'Date' ), Sales[Status] = "Delivered" )
RETURN IF ( NOT ISBLANK ( LastBuy ), [RFM As Of] - LastBuy )

Frequency = CALCULATE ( [Orders], REMOVEFILTERS ( 'Date' ) )
Monetary = CALCULATE ( [Net Revenue], REMOVEFILTERS ( 'Date' ) )
```

### RFM scores and segments in a calculated table

RFM segments are attributes you want to slice by, so they must be **columns**, calculated once at refresh. The cleanest way is a small calculated table with one row per customer who has bought (**Modeling > New table**):

```dax
CustomerRFM =
VAR AsOf = MAX ( Sales[OrderDate] )
RETURN
    ADDCOLUMNS (
        SUMMARIZE ( FILTER ( Sales, Sales[Status] = "Delivered" ), Sales[CustomerID] ),
        "Recency", AsOf - CALCULATE ( MAX ( Sales[OrderDate] ), Sales[Status] = "Delivered" ),
        "Frequency", CALCULATE ( DISTINCTCOUNT ( Sales[OrderID] ), Sales[Status] = "Delivered" ),
        "Monetary", CALCULATE ( SUM ( Sales[LineAmount] ), Sales[Status] = "Delivered" )
    )
```

`CALCULATE` inside `ADDCOLUMNS` performs context transition, so each row gets that customer's values. Then add calculated columns to `CustomerRFM`. Aggregations such as `PERCENTILE.INC` inside a calculated column see the whole table, which is exactly what quintile thresholds need:

```dax
R Score =
VAR d = CustomerRFM[Recency]
RETURN
    SWITCH (
        TRUE (),
        d <= PERCENTILE.INC ( CustomerRFM[Recency], 0.2 ), 5,
        d <= PERCENTILE.INC ( CustomerRFM[Recency], 0.4 ), 4,
        d <= PERCENTILE.INC ( CustomerRFM[Recency], 0.6 ), 3,
        d <= PERCENTILE.INC ( CustomerRFM[Recency], 0.8 ), 2,
        1
    )

F Score =
VAR f = CustomerRFM[Frequency]
RETURN
    SWITCH (
        TRUE (),
        f >= PERCENTILE.INC ( CustomerRFM[Frequency], 0.8 ), 5,
        f >= PERCENTILE.INC ( CustomerRFM[Frequency], 0.6 ), 4,
        f >= PERCENTILE.INC ( CustomerRFM[Frequency], 0.4 ), 3,
        f >= PERCENTILE.INC ( CustomerRFM[Frequency], 0.2 ), 2,
        1
    )

Segment =
VAR R = CustomerRFM[R Score]
VAR F = CustomerRFM[F Score]
RETURN
    SWITCH (
        TRUE (),
        R >= 4 && F >= 4, "Champions",
        F >= 4, "Loyal",
        R >= 4 && F <= 2, "New / promising",
        R <= 2 && F >= 3, "At risk",
        R <= 2, "Hibernating",
        "Needs attention"
    )
```

Relate `CustomerRFM[CustomerID]` to `Customer[CustomerID]` (**one-to-one**, which filters in both directions), so `CustomerRFM[Segment]` filters customers and, through them, Sales. An *M Score* on `Monetary` follows the same pattern if you want a three-digit RFM code. Doing the same work in Power Query (Group By per customer, then score) is an equally good choice.

:::tip Many frequency ties
Most customers have one to three orders, so frequency quintiles have many ties. That is why F uses `>=` thresholds; check the distribution with a histogram and adjust the cut-offs (for example 1, 2, 3, 4–5, 6+ orders) if quintiles do not separate customers well.
:::

## Step 4: Report

**Overview:** KPIs (Net revenue, Orders, AOV, Repeat rate), monthly revenue trend, revenue by category, orders by device.

**Customers:** customers by RFM segment (bar), revenue by segment, a scatter of Frequency versus Monetary coloured by segment, and a table of top customers with drill-through.

**Acquisition:** revenue per customer by acquisition channel and country; new customers by month (signup or first-order date).

**Cohorts (stretch):** a matrix of first-order month × months since first order showing retained customers.

{{dashboard}}

## Insights to present

- **Growth:** delivered revenue grew from about $125K in 2024 to about **$278K in 2025**; AOV is about **$97**.
- **Concentration:** the top 20% of customers generate about **56%** of revenue. Losing a few Champions hurts.
- **Repeat behaviour:** about **72%** of customers with a delivered order have ordered more than once.
- **Acquisition:** customers from **Paid Search** (about $413 lifetime revenue) and **Paid Social** (about $379) are worth more than Organic Search, Email or Affiliate customers (about $275–280).
- **Coupons:** SAVE15 orders have the lowest AOV (about $88 versus $98 without a coupon), suggesting it attracts smaller baskets.
- **Mix:** Fragrance is the largest category by revenue, followed by Wellness.

**Recommendation:** protect Champions with early access instead of discounts; run a win-back campaign for *At risk* customers; shift budget towards paid channels that bring higher-value customers; test replacing SAVE15 with a minimum-basket offer.

## Publish it to your portfolio

RFM is a favourite interview topic. In the README, explain the scoring method in plain language, show the segment definitions table, and include the scatter chart. Mention that segments are calculated at refresh as of the last order date.

## Stretch goals

- Make segments **dynamic** for a selected date (as a measure-based segmentation with a disconnected segment table), so marketing can see segments as of any month.
- Build a **cohort retention** matrix.
- Add **customer lifetime value** estimates by acquisition channel.
