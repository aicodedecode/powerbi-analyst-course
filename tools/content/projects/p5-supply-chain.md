---
slug: supply-chain
title: Supply Chain and Inventory Performance
level: Advanced
dash: supply
datasets: sc_purchase_orders.csv, sc_inventory_snapshots.csv, sc_demand.csv, sc_products.csv, sc_suppliers.csv, sc_warehouses.csv
summary: Track supplier on-time-in-full delivery, inventory value, stock-outs and days of cover across five warehouses, using semi-additive measures and multiple fact tables.
hours: 12–14
skills: Multiple facts, semi-additive measures, OTIF, days of cover, conditional formatting, Power Automate
---
## Business problem

The supply chain director of a components distributor with five warehouses in India needs one view of:

1. **Supplier performance:** are purchase orders arriving on time and in full (OTIF)? Which suppliers are worst?
2. **Inventory health:** how much stock do we hold, where, and how many SKUs are out of stock or overstocked?
3. **Demand coverage:** how many months of demand does current stock cover?

**Prerequisites:** modules 3–7. This project practises three fact tables at different grains and semi-additive logic.

## The data

{{datasets}}

### Data dictionary

| Table | Grain | Key columns |
|---|---|---|
| sc_purchase_orders | One row per PO line | PONumber, SupplierID, SKU, WarehouseID, OrderDate, PromisedDate, ReceivedDate, QtyOrdered, QtyReceived, UnitCost |
| sc_inventory_snapshots | SKU × warehouse × month end | SnapshotDate, SKU, WarehouseID, OnHandQty |
| sc_demand | SKU × warehouse × month | MonthStart, SKU, WarehouseID, UnitsDemanded |
| sc_products | One row per SKU | SKU, ProductName, Category, PrimarySupplierID, UnitCost, ReorderPoint |
| sc_suppliers | One row per supplier | SupplierID, SupplierName, Country, StandardLeadTimeDays |
| sc_warehouses | One row per warehouse | WarehouseID, WarehouseName, Region |

## Step 1: Power Query

1. Load the six files: `PO`, `Inventory`, `Demand`, `SCProduct`, `Supplier`, `Warehouse`. Set dates and numeric types.
2. In `PO`, add flags and durations:

```m
AddOnTime = Table.AddColumn(Typed, "On Time", each if [ReceivedDate] <= [PromisedDate] then 1 else 0, Int64.Type),
AddInFull = Table.AddColumn(AddOnTime, "In Full", each if [QtyReceived] >= [QtyOrdered] then 1 else 0, Int64.Type),
AddOTIF = Table.AddColumn(AddInFull, "OTIF", each [On Time] * [In Full], Int64.Type),
AddDaysLate = Table.AddColumn(AddOTIF, "Days Late", each List.Max({0, Duration.Days([ReceivedDate] - [PromisedDate])}), Int64.Type),
AddLeadTime = Table.AddColumn(AddDaysLate, "Lead Time Days", each Duration.Days([ReceivedDate] - [OrderDate]), Int64.Type),
AddValue = Table.AddColumn(AddLeadTime, "PO Value", each [QtyOrdered] * [UnitCost], Currency.Type)
```

3. Build a **Date** table for 2024–2025.

## Step 2: Model

All three facts share the `SCProduct`, `Warehouse` and `Date` dimensions:

| Dimension | PO | Inventory | Demand |
|---|---|---|---|
| Date | OrderDate (active), ReceivedDate (inactive) | SnapshotDate | MonthStart |
| SCProduct (SKU) | ✓ | ✓ | ✓ |
| Warehouse | ✓ | ✓ | ✓ |
| Supplier | SupplierID | (through SCProduct's primary supplier, optional) | – |

Keep every relationship one-to-many and single direction. Because the dimensions are shared, one slicer on Warehouse filters all three facts.

## Step 3: DAX measures

```dax
// ---------- Purchasing
PO Lines = COUNTROWS ( PO )
PO Value = SUM ( PO[PO Value] )
On Time % = DIVIDE ( SUM ( PO[On Time] ), [PO Lines] )
In Full % = DIVIDE ( SUM ( PO[In Full] ), [PO Lines] )
OTIF % = DIVIDE ( SUM ( PO[OTIF] ), [PO Lines] )
Avg Days Late (late lines) = CALCULATE ( AVERAGE ( PO[Days Late] ), PO[Days Late] > 0 )
Avg Lead Time Days = AVERAGE ( PO[Lead Time Days] )
Fill Rate % = DIVIDE ( SUM ( PO[QtyReceived] ), SUM ( PO[QtyOrdered] ) )

OTIF by Received Date % =
CALCULATE ( [OTIF %], USERELATIONSHIP ( PO[ReceivedDate], 'Date'[Date] ) )

// ---------- Inventory (semi-additive)
On Hand Qty (sum) = SUM ( Inventory[OnHandQty] )

Closing On Hand Qty =
CALCULATE ( [On Hand Qty (sum)], LASTNONBLANK ( 'Date'[Date], [On Hand Qty (sum)] ) )

Closing Inventory Value =
CALCULATE (
    SUMX ( Inventory, Inventory[OnHandQty] * RELATED ( SCProduct[UnitCost] ) ),
    LASTNONBLANK ( 'Date'[Date], [On Hand Qty (sum)] )
)

Stock-out SKU-Sites =
CALCULATE (
    COUNTROWS ( FILTER ( Inventory, Inventory[OnHandQty] = 0 ) ),
    LASTNONBLANK ( 'Date'[Date], [On Hand Qty (sum)] )
)

Below Reorder Point SKU-Sites =
CALCULATE (
    COUNTROWS (
        FILTER ( Inventory, Inventory[OnHandQty] < RELATED ( SCProduct[ReorderPoint] ) )
    ),
    LASTNONBLANK ( 'Date'[Date], [On Hand Qty (sum)] )
)

// ---------- Demand and cover
Units Demanded = SUM ( Demand[UnitsDemanded] )

Avg Monthly Demand (3M) =
VAR EndDate = MAX ( 'Date'[Date] )
RETURN
    DIVIDE (
        CALCULATE ( [Units Demanded], DATESINPERIOD ( 'Date'[Date], EndDate, -3, MONTH ) ),
        3
    )

Months of Cover = DIVIDE ( [Closing On Hand Qty], [Avg Monthly Demand (3M)] )

Cover Status =
SWITCH (
    TRUE (),
    ISBLANK ( [Months of Cover] ), BLANK (),
    [Months of Cover] < 0.5, "Critical",
    [Months of Cover] < 1, "Low",
    [Months of Cover] > 6, "Overstock",
    "Healthy"
)
```

`Months of Cover` is evaluated per SKU and warehouse in a table visual; at total level it compares total stock with total demand, which is still meaningful for a warehouse or category.

## Step 4: Report

**Supplier page:** KPIs (OTIF %, On Time %, In Full %, Avg lead time); OTIF by quarter; a supplier table with OTIF %, lines, average days late and conditional formatting (red below 75%, amber to 90%, green above); a scatter of PO volume versus OTIF.

**Inventory page:** month-end inventory value (line), value by warehouse (bar or donut), stock-outs and below-reorder counts, a SKU × warehouse matrix of Months of Cover coloured by Cover Status.

**Action button:** a Power Automate visual that emails the buyer a list of SKUs below their reorder point for the selected warehouse.

{{dashboard}}

## Insights to present

- **OTIF** across 2024–2025 is about **77%**: about 85% of lines arrive on time and about 92% arrive in full.
- **Worst suppliers:** Supplier A (China) and Supplier I (Germany) deliver OTIF on fewer than **60%** of lines, averaging 3–4 days late. Supplier I is a high-volume supplier, so its delays hurt most.
- **Best suppliers:** Supplier K (India) and Supplier C (Vietnam) are close to **90%** OTIF.
- **Stock-outs:** at the end of December 2025, about 32 SKU-warehouse combinations are at zero stock; Kolkata DC has the most zero-stock snapshots over the period.
- **Inventory value** at the end of 2025 is about **$7.9M**.

**Recommendation:** start a supplier performance review with Suppliers A and I (late-delivery penalties, safety stock for their SKUs, or dual sourcing), and use the Months of Cover view to rebalance stock between warehouses before placing new orders.

## Publish it to your portfolio

Supply chain dashboards are popular with manufacturing, retail and logistics employers. In the README, define OTIF precisely (both on time **and** in full, per line), explain why inventory needs semi-additive measures, and show the supplier scorecard screenshot.

## Stretch goals

- Add **safety stock** and **reorder quantity** calculations using demand variability (standard deviation of monthly demand).
- Add an **ABC classification** of SKUs by inventory value (calculated column with cumulative share).
- Build a **forecast** of next month's demand using the line chart forecast feature, and compare with a 3-month moving average.
