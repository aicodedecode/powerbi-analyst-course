---
slug: hr-attrition
title: HR Attrition Analysis
level: Beginner
dash: hr
datasets: hr_employees.csv, hr_departments.csv
summary: Find out who is leaving, when and why: headcount, hires, leavers, attrition rate and the factors most associated with attrition.
hours: 8–10
skills: Role-playing dates, semi-additive headcount, USERELATIONSHIP, key influencers, OLS
---
## Business problem

The CHRO of a 1,100-person services company says attrition “feels high”, especially in support teams. She wants to know:

1. What is our headcount and attrition rate, and how have they moved over time?
2. Which departments, levels and groups have the highest attrition?
3. What factors are most associated with people leaving, and what should we do?

Salary data is sensitive: only HR may see it. **Prerequisites:** modules 3–6, and module 8 for security.

## The data

{{datasets}}

### Data dictionary

| Column | Description |
|---|---|
| EmployeeID | Unique ID (E00001…) |
| FullName, Gender, Age | Demographics (synthetic) |
| DepartmentID | Key to hr_departments |
| JobRole, JobLevel | Role title and level 1 (junior) to 4 (manager) |
| HireDate | Start date |
| TerminationDate | Leaving date, blank for active employees |
| TerminationReason | Reason recorded at exit, blank for active employees |
| MonthlySalaryINR | Monthly salary (₹), sensitive |
| PerformanceRating | 2 to 5 |
| JobSatisfaction | Survey score 1 (low) to 4 (high) |
| OverTime | Yes / No: regularly works overtime |
| DistanceFromHomeKm | Commute distance |
| Education | Highest qualification |

## Step 1: Power Query

1. Load both files; rename to `Employee` and `Department`.
2. Types: dates as Date, `Age`, `JobLevel`, `PerformanceRating`, `JobSatisfaction`, `DistanceFromHomeKm` as whole numbers, salary as fixed decimal.
3. `TerminationDate` has blanks for active staff; make sure they are **null**, not empty text (set the type to Date; empty strings become null).
4. Add columns:

```m
AddStatus = Table.AddColumn(Typed, "Status", each if [TerminationDate] = null then "Active" else "Left", type text),
AddAgeBand = Table.AddColumn(AddStatus, "Age Band", each
    if [Age] < 25 then "Under 25"
    else if [Age] < 35 then "25–34"
    else if [Age] < 45 then "35–44"
    else "45+", type text),
AddTenure = Table.AddColumn(AddAgeBand, "Tenure Years", each
    Number.Round(Duration.Days((if [TerminationDate] = null then #date(2025, 12, 31) else [TerminationDate]) - [HireDate]) / 365.25, 1), type number)
```

5. Create a **Date** table covering 2016-01-01 to 2025-12-31 (hire dates start in 2016).

## Step 2: Model

- `Department[DepartmentID]` 1 → * `Employee[DepartmentID]`.
- `Date[Date]` 1 → * `Employee[HireDate]` (**active**).
- `Date[Date]` 1 → * `Employee[TerminationDate]` (**inactive**).

Sort `Age Band` with a helper column, and hide `MonthlySalaryINR` from non-HR roles using object-level security (stretch goal).

## Step 3: DAX measures

```dax
Employees = COUNTROWS ( Employee )

Hires = COUNTROWS ( Employee )   // uses the active HireDate relationship

Leavers =
CALCULATE (
    COUNTROWS ( Employee ),
    USERELATIONSHIP ( Employee[TerminationDate], 'Date'[Date] )
)

Headcount =
VAR AsOf = MAX ( 'Date'[Date] )
RETURN
    CALCULATE (
        COUNTROWS ( Employee ),
        REMOVEFILTERS ( 'Date' ),
        Employee[HireDate] <= AsOf,
        OR ( ISBLANK ( Employee[TerminationDate] ), Employee[TerminationDate] > AsOf )
    )

Headcount Start of Period =
VAR StartDate = MIN ( 'Date'[Date] ) - 1
RETURN
    CALCULATE (
        COUNTROWS ( Employee ),
        REMOVEFILTERS ( 'Date' ),
        Employee[HireDate] <= StartDate,
        OR ( ISBLANK ( Employee[TerminationDate] ), Employee[TerminationDate] > StartDate )
    )

Avg Headcount = DIVIDE ( [Headcount Start of Period] + [Headcount], 2 )

Attrition Rate = DIVIDE ( [Leavers], [Avg Headcount] )

Active Employees =
CALCULATE ( COUNTROWS ( Employee ), Employee[Status] = "Active", REMOVEFILTERS ( 'Date' ) )

Avg Tenure (Active) =
CALCULATE ( AVERAGE ( Employee[Tenure Years] ), Employee[Status] = "Active", REMOVEFILTERS ( 'Date' ) )

Early Leavers % =
DIVIDE (
    CALCULATE ( [Leavers], Employee[Tenure Years] < 1 ),
    [Leavers]
)

Median Salary = MEDIAN ( Employee[MonthlySalaryINR] )
```

`Attrition Rate` divides leavers in the period by the average of opening and closing headcount, the standard HR definition. For a year, this gives an annual rate; for a month, a monthly rate (multiply by 12 only if you clearly label it as annualised).

## Step 4: Report

**Overview:** KPIs (Active headcount, Leavers 2025, Attrition rate 2025, Avg tenure), headcount trend by month (line), leavers by quarter (column), attrition rate by department (bar, sorted), termination reasons (bar or donut).

**Drivers page:** a **Key influencers** visual analysing `Status` = *Left* by OverTime, JobSatisfaction, JobLevel, Age Band, Department, DistanceFromHomeKm and PerformanceRating. Add a **decomposition tree** of Leavers by Department → JobRole → OverTime.

**Employee list:** a table with conditional formatting, accessible only through drill-through.

{{dashboard}}

## Insights to present

Measured for 2025 using average headcount (people employed at some point in the year):

- **Overall attrition** was about **12–13%**, with 145 leavers.
- **Customer Support** is the outlier at about **24%**, nearly double the company rate.
- **Overtime:** employees who regularly work overtime left at about **23%** versus **10%** for those who do not.
- **Satisfaction:** attrition is about **21%** for satisfaction score 1 versus **10%** for score 4.
- **Early exits:** around **31%** of all leavers left within their first year, and **53%** within two years, which points to onboarding and early career support.
- **Reasons:** *Better opportunity* and *Compensation* are the top recorded reasons.

**Recommendation:** focus on Customer Support workload (overtime) and first-year experience: workload balancing, a structured onboarding programme and a 6-month check-in. Track the effect on overtime share and 12-month retention.

:::warning Talk about associations, not causes
Overtime and low satisfaction are associated with leaving. They may share causes (difficult roles, specific managers). Present them as priorities to investigate and test.
:::

## Publish it to your portfolio

Use the [README template](@/course/11-job-readiness/github-portfolio.html) with these sections: problem, insights (the five bullets above), model (Employee with role-playing dates), measures (Headcount, Leavers, Attrition Rate), features (key influencers, decomposition tree, OLS on salary), and screenshots. Mention that the data is synthetic.

## Stretch goals

- **Object-level security:** create a role *Managers* where `Employee[MonthlySalaryINR]` has no access (Tabular Editor or TMDL), and test it.
- **Dynamic RLS** so each department head sees only their department.
- A **what-if parameter** for “reduce overtime share by X%” estimating avoided leavers, clearly labelled as a scenario.
