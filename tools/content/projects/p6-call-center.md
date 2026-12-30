---
slug: call-center
title: Contact Centre Operations Dashboard
level: Intermediate
dash: callcenter
datasets: cc_calls.csv, cc_agents.csv
summary: Monitor service level, abandonment, handle time, first-contact resolution and customer satisfaction across agents, hours and call reasons.
hours: 8–10
skills: Date/time splitting, operational KPIs, percentiles, heatmaps, agent ranking, drill-through
---
## Business problem

A subscription company's contact centre (40 agents, three sites) has slipping satisfaction scores. The operations head wants a dashboard for the daily stand-up and the monthly review:

1. Are we meeting the service level (calls answered within 60 seconds) and keeping abandonment low?
2. When do queues build up, and which call reasons take the longest?
3. Which agents and teams resolve issues on first contact, and how does that affect CSAT?

**Prerequisites:** modules 3–7. You can follow the [case-study walkthrough](@/course/11-job-readiness/case-study-interview.html) alongside this project.

## The data

{{datasets}}

### Data dictionary

| Column | Description |
|---|---|
| CallID | Unique contact ID |
| CallStart | Date and time the contact entered the queue (local time) |
| AgentID | Agent who handled it; blank when abandoned |
| Channel | Phone, Chat or Callback |
| Reason | Billing question, Technical issue, Order status, Cancellation, Product info, Complaint |
| WaitSeconds | Time in queue before answer or abandonment |
| HandleSeconds | Talk plus wrap-up time; blank when abandoned |
| Abandoned | Yes if the customer hung up before being answered |
| FirstContactResolved | Yes/No; blank when abandoned |
| CSAT | Post-contact survey score 1–5; blank when no response |
| cc_agents | AgentID, AgentName, Team, Site, StartDate |

## Step 1: Power Query

1. Load `cc_calls.csv` as `Calls` and `cc_agents.csv` as `Agent`.
2. Set `CallStart` to Date/Time, wait and handle seconds and CSAT to whole numbers.
3. Split the timestamp so the model stays small and the date relates to the date table:

```m
AddDate = Table.AddColumn(Typed, "CallDate", each DateTime.Date([CallStart]), type date),
AddHour = Table.AddColumn(AddDate, "CallHour", each Time.Hour(DateTime.Time([CallStart])), Int64.Type),
AddWaitBand = Table.AddColumn(AddHour, "Wait Band", each
    if [WaitSeconds] <= 30 then "0–30s"
    else if [WaitSeconds] <= 60 then "31–60s"
    else if [WaitSeconds] <= 180 then "1–3 min"
    else "Over 3 min", type text),
RemovedStart = Table.RemoveColumns(AddWaitBand, {"CallStart"})
```

Removing the original timestamp after splitting greatly reduces cardinality. Keep it only if someone needs minute-level detail.

4. Build a **Date** table for July–December 2025 (or the whole of 2025) with a `Weekday` column sorted Monday to Sunday, and an `Hour` table (0–23) for a tidy axis.

## Step 2: Model

- `Date[Date]` 1 → * `Calls[CallDate]`
- `Agent[AgentID]` 1 → * `Calls[AgentID]` (abandoned calls have a blank agent; they appear under *(Blank)* when you slice by agent, which is correct: nobody handled them)
- `Hour[Hour]` 1 → * `Calls[CallHour]` (optional)

## Step 3: DAX measures

```dax
Contacts = COUNTROWS ( Calls )
Answered = CALCULATE ( [Contacts], Calls[Abandoned] = "No" )
Abandoned = CALCULATE ( [Contacts], Calls[Abandoned] = "Yes" )
Abandon Rate = DIVIDE ( [Abandoned], [Contacts] )

Service Level (60s) =
DIVIDE ( CALCULATE ( [Contacts], Calls[Abandoned] = "No", Calls[WaitSeconds] <= 60 ), [Contacts] )

Avg Speed of Answer (s) = CALCULATE ( AVERAGE ( Calls[WaitSeconds] ), Calls[Abandoned] = "No" )

Wait P90 (s) =
PERCENTILEX.INC ( FILTER ( Calls, Calls[Abandoned] = "No" ), Calls[WaitSeconds], 0.9 )

AHT (min) = DIVIDE ( CALCULATE ( SUM ( Calls[HandleSeconds] ), Calls[Abandoned] = "No" ), [Answered] ) / 60

FCR Rate = DIVIDE ( CALCULATE ( [Answered], Calls[FirstContactResolved] = "Yes" ), [Answered] )

CSAT Responses = CALCULATE ( COUNTROWS ( Calls ), NOT ISBLANK ( Calls[CSAT] ) )
Avg CSAT = AVERAGE ( Calls[CSAT] )
CSAT Response Rate = DIVIDE ( [CSAT Responses], [Answered] )
CSAT % Satisfied (4–5) = DIVIDE ( CALCULATE ( [CSAT Responses], Calls[CSAT] >= 4 ), [CSAT Responses] )

Agent FCR Rank =
IF ( ISINSCOPE ( Agent[AgentName] ), RANKX ( ALLSELECTED ( Agent[AgentName] ), [FCR Rate], , DESC, Dense ) )

Contacts per Agent Day =
DIVIDE ( [Answered], COUNTROWS ( SUMMARIZE ( FILTER ( Calls, Calls[Abandoned] = "No" ), Calls[AgentID], Calls[CallDate] ) ) )
```

The service level here uses *all contacts* as the denominator (abandoned calls count as missed). Some centres exclude calls abandoned within a few seconds; agree the definition with operations and document it.

## Step 4: Report

**Daily stand-up page:** KPIs (Contacts, Service level, Abandon rate, AHT, Avg CSAT); contacts and abandon rate by hour (column plus line); a **heatmap** matrix of weekday × hour with abandon rate as conditional background colour.

**Quality page:** CSAT by FCR (Yes/No), CSAT by wait band, AHT by reason (bar), FCR by agent (sorted bar with Agent FCR Rank), drill-through to an agent detail page.

{{dashboard}}

## Insights to present

From July–December 2025:

- **Volume:** 6,500 contacts; **service level** about 54% within 60 seconds; **abandon rate** about 7%.
- **Midday crunch:** abandonment jumps to about **12–13% between 11:00 and 15:00**, versus 1–2% at other hours.
- **Mondays** are hardest: about 12% abandonment versus about 6% on other days.
- **Resolution drives satisfaction:** CSAT is about **4.0** when the issue is resolved on first contact versus **2.9** when it is not. Waiting more than 3 minutes lowers CSAT to about 3.1, against 3.7 for shorter waits.
- **Agent spread:** FCR ranges from about 57% to 76% across agents. *Technical issue* and *Complaint* contacts have the longest handle times.

**Recommendation:** rework break and shift patterns to add cover from 11:00 to 15:00 and on Mondays; coach lower-FCR agents on technical issues using top performers' approaches; track FCR and midday abandon rate weekly.

## Publish it to your portfolio

Operations dashboards show you understand KPIs with precise definitions. In the README, list each KPI with its formula (service level, AHT, FCR, CSAT response rate), and include the weekday × hour heatmap screenshot.

## Stretch goals

- Add **Erlang C**-style staffing estimates with a what-if parameter for agents per hour (advanced; label assumptions clearly).
- Add **automatic page refresh** (if the data moves to a DirectQuery source) for a wallboard.
- Create a **mobile layout** for supervisors on the floor.
