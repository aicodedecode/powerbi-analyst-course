@module 08-service-fabric
title: Power BI Service and Microsoft Fabric
short: Service and Fabric
summary: Workspaces and roles, publishing and apps, sharing and distribution, gateways and scheduled refresh, incremental refresh, row- and object-level security, deployment pipelines, Git and PBIP, governance and the Fabric platform.
outcomes: Publish content, organise workspaces and distribute it through apps, sharing and subscriptions | Configure gateways, scheduled refresh and incremental refresh | Implement row-level security with static and dynamic roles, and understand object-level security | Use deployment pipelines and Git integration with PBIP and TMDL | Explain Fabric items such as lakehouses, warehouses and Direct Lake semantic models
@lesson service-tour | The Power BI Service: workspaces, items and roles | 18
summary: What lives in the Service, how workspaces are organised, and what each workspace role can do.

The **Power BI Service** (app.powerbi.com, part of Microsoft Fabric at app.fabric.microsoft.com) is where reports are shared, refreshed, secured and governed.

## Items you will meet

| Item | What it is |
|---|---|
| **Semantic model** (formerly *dataset*) | The model: tables, relationships, measures, security and refresh settings |
| **Report** | Pages of visuals built on one semantic model |
| **Dashboard** | A single canvas of tiles pinned from reports; supports alerts |
| **App** | A packaged, read-only distribution of workspace content |
| **Dataflow Gen2** | Power Query Online that loads data to Fabric destinations |
| **Paginated report** | Pixel-perfect, printable report (module 9) |
| **Scorecard (metrics)** | Goals tracked against values from reports |
| **Lakehouse, Warehouse, Notebook, Pipeline** | Fabric items for data engineering (see the Fabric lesson) |

## Workspaces

A **workspace** is a container for items and the unit of collaboration and security. Every user has **My workspace** for personal work; real projects belong in shared workspaces, typically one per subject area and environment (for example *Sales [Dev]*, *Sales [Test]*, *Sales*).

Workspace settings include the licence mode (Pro, Premium per user, or a Fabric capacity), a contact list, and Git and OneLake options.

## Workspace roles

| Role | Can do |
|---|---|
| **Admin** | Everything, including managing access and deleting the workspace |
| **Member** | Add members and lower roles, publish and update the app, share items, edit content |
| **Contributor** | Create, edit and delete content; publish reports; cannot share or manage access (can update the app only if an admin allows it) |
| **Viewer** | View and interact with content; cannot edit |

:::exam Exam focus
Know which role a person needs: someone who edits reports but must not share them is a **Contributor**; someone who only consumes is a **Viewer**, or better, gets access through an **app**. Row-level security applies to Viewers only, not to Admins, Members or Contributors.
:::

## Publishing

In Power BI Desktop, **Home > Publish**, sign in, and choose a workspace. The report and its semantic model are uploaded as two items. Republishing with the same name replaces them. After publishing an Import model that uses on-premises or credential-based sources, set up credentials and refresh (next lessons).

## Exercise

+++ Assign roles
A finance team has: a lead analyst who manages the workspace, two analysts who build and publish reports but should not share them, and 40 managers who read the reports. How do you assign access?

**Answer:** lead analyst as **Admin** (or Member); the two analysts as **Contributors**; the 40 managers should not be workspace Viewers at all but get access through a published **app** assigned to a security group, which keeps the workspace clean and gives them a curated experience.
+++

@lesson sharing-apps | Distributing content: apps, sharing, subscriptions and alerts | 20
summary: Choose between apps, direct sharing, workspace access, embedding and Teams, and set up subscriptions, data alerts and endorsement.

## Distribution methods

| Method | Best for | Notes |
|---|---|---|
| **Workspace app** | Most business audiences | Curated, read-only, navigation and sections; *audiences* show different content to different groups |
| **Direct sharing** of a report | A few people, ad hoc | Easy to lose track of; use groups |
| **Workspace Viewer role** | Small teams that need everything in the workspace | Viewers see all items, including drafts |
| **Microsoft Teams** | Teams-centric organisations | Add a report as a tab; the Power BI app for Teams |
| **SharePoint, PowerPoint** | Embedding in existing documents | Report web part; live Power BI add-in for PowerPoint |
| **Embed (Power BI Embedded)** | Customer-facing apps | Developer scenario, needs capacity |
| **Publish to web** | Public, anonymous data only | Never for internal data; often disabled by admins |

Licensing reminder: viewers need **Pro** or **PPU**, unless the content is in a Fabric (F64 or larger) or Premium capacity, where free users can view.

## Create and update an app

1. In the workspace, select **Create app**.
2. **Setup**: name, description, logo, theme colour.
3. **Content**: choose reports and dashboards, organise them into sections, add links.
4. **Audience**: add one or more audiences (for example *Executives* and *Regional managers*), each seeing selected items. Add security groups rather than individuals.
5. **Publish app**.

Changes to workspace content are not visible to app users until you select **Update app**. That gives you a natural release step.

## Subscriptions and alerts

- **Subscriptions**: email a snapshot of a report page or paginated report on a schedule. Owners can subscribe others (with permissions). *Dynamic per-recipient* subscriptions filter content per recipient for paginated and Power BI reports in capacity.
- **Data alerts**: on dashboard tiles showing a single number (card, KPI, gauge), notify when the value goes above or below a threshold. Alerts can trigger Power Automate flows. In Fabric, **Activator** offers richer, rule-based alerting on reports and data streams.

## Dashboards

Pin visuals from reports to a dashboard (**Pin visual** icon). Dashboards combine tiles from several reports, support Q&A and alerts, and are useful as a single-screen summary. Many teams now build a summary *report page* instead, but PL-300 still covers creating dashboards.

## Endorsement

- **Promoted**: the owner marks content as ready for use.
- **Certified**: an authorised reviewer certifies that content meets organisational standards. Admins control who can certify.
- **Master data** label for core reference data items.

Endorsed items appear first in the OneLake catalog and in Get data, steering people to trusted semantic models.

## Exercise

+++ Two audiences, one app
Executives should see only the *Summary* report; regional managers should see *Summary* and *Regional details*. How do you set this up?

**Answer:** create one app with two **audiences**. In the *Executives* audience, include only *Summary* and assign the executives' security group. In the *Regional managers* audience, include both reports and assign that group. Row-level security on the semantic model further restricts each manager to their region.
+++

@lesson gateways-refresh | Gateways and scheduled refresh | 18
summary: When a gateway is needed, standard versus personal mode, credentials and privacy levels, and configuring scheduled refresh.

## Does the semantic model need a gateway?

A **gateway** is software that lets cloud services reach data that the cloud cannot reach directly.

| Source | Gateway needed? |
|---|---|
| Cloud sources (Azure SQL Database, SharePoint Online, Fabric lakehouse, Salesforce) | No |
| On-premises SQL Server, file shares, Oracle on a company network | **Yes** |
| Files on your laptop (`C:\...`) | **Yes**, and the laptop must be on. Better: move files to SharePoint or OneDrive |
| Data in an Azure virtual network | A **VNet data gateway** (managed by Microsoft) or a standard gateway |

## Standard versus personal mode

- **On-premises data gateway (standard mode)**: installed on a server, shared by many users and items, supports scheduled refresh and DirectQuery, managed centrally. Use this in organisations.
- **Personal mode**: for one user, Import refresh only, runs on their machine. Fine for experiments.

Admins add **data source connections** on the gateway with credentials, then semantic model owners map their sources to those connections.

## Credentials and privacy levels

In the semantic model's settings, **Data source credentials** must be valid (OAuth, Windows, basic, key). **Privacy levels** (Private, Organizational, Public) tell Power Query which sources can be combined. When a query merges data from two sources with incompatible privacy levels, Power Query may block folding or the combination to prevent data leaking between sources. Set them correctly in Desktop (**File > Options > Privacy** and **Data source settings**) and in the Service.

## Scheduled refresh

In the semantic model's **Settings > Refresh**:

1. Turn on **Configure a refresh schedule**.
2. Choose frequency, time zone and times. Pro allows up to **8** scheduled refreshes per day; Premium, PPU and Fabric capacities allow up to **48**.
3. Add failure notification recipients.

Refresh history shows each run with its duration and any error. Common failures: expired credentials, the gateway being offline, a renamed column in the source, or timeouts on very large models.

## Other refresh types

- **On-demand refresh**: the *Refresh now* button.
- **Refresh via API or Power Automate**: trigger refresh after an upstream load finishes.
- **DirectQuery and Direct Lake** models do not import data, so they do not need data refresh in the same way. Direct Lake models are reframed when the Delta tables change.

## Exercise

+++ Diagnose a failed refresh
Refresh worked yesterday but today fails with “The column 'Disc' of the table wasn't found”. What happened, and how do you fix it?

**Answer:** the source changed: a column was renamed or removed (perhaps `Disc` became `DiscountPct`). Open Power Query, find the step that references the old name (often *Changed Type* or *Renamed Columns*), update it, republish, and agree with the data owner on a stable schema. Removing unnecessary references to column names (for example avoiding a type step on every column) makes queries more robust.
+++

@lesson incremental-refresh | Incremental refresh | 16
summary: Refresh only recent data in large tables: RangeStart and RangeEnd, the policy, folding requirements and real-time options.

Refreshing a fact table with 200 million rows every night wastes time when only the last few days change. **Incremental refresh** keeps historical partitions and refreshes only the recent ones.

## Setup

1. In Power Query, create two parameters of type **Date/Time** named exactly `RangeStart` and `RangeEnd`, with any sample values.
2. Filter the fact table's date column:

```m
= Table.SelectRows(Source, each [OrderDateTime] >= RangeStart and [OrderDateTime] < RangeEnd)
```

Use `>=` on one boundary and `<` on the other, so no row is loaded twice. If the column is a Date (not Date/Time), convert inside the comparison, for example `DateTime.From([OrderDate]) >= RangeStart`, or use an integer date key with a conversion function.

3. Close & Apply. In the Data pane, right-click the table > **Incremental refresh**.
4. Define the policy: **Archive** data starting 5 years before the refresh date; **incrementally refresh** data starting 10 days before. Optionally:
   - **Get the latest data in real time with DirectQuery** (a hybrid table; requires capacity).
   - **Only refresh complete days**.
   - **Detect data changes** using a last-modified column, so unchanged partitions are skipped.
5. Publish. The first refresh in the Service creates partitions and loads all history; later refreshes only process the recent partitions.

## Requirements and tips

- The date filter must **fold** to the source, otherwise every refresh reads all the data and filters locally. Check with **View Native Query** on a database source.
- Works with Pro, PPU and capacities.
- After publishing, you cannot download the PBIX with partitions; keep your source PBIX or PBIP in source control.
- Partitions can be managed with tools such as SQL Server Management Studio or Tabular Editor through the XMLA endpoint (capacity required).

## Exercise

+++ Choose the policy
A call centre table holds 6 years of calls; calls can be updated (CSAT added) for up to 14 days after the call. Reports analyse the last 3 years. Propose a policy.

**Answer:** archive data starting **3 years** before the refresh date (older data is not needed in the model), incrementally refresh data starting **14 days** before the refresh date (to catch late CSAT updates), and enable *detect data changes* on a `LastModified` column if one exists.
+++

@lesson rls-ols | Row-level and object-level security | 22
summary: Static and dynamic RLS, testing with View as, assigning members, and hiding tables or columns with OLS.

## Row-level security (RLS)

RLS restricts which **rows** a user sees. It is defined in the semantic model as **roles** with DAX filter expressions, then users or groups are assigned to roles in the Service.

### Static roles

1. **Modeling > Manage roles > New**. Name it *South*.
2. Select the `Store` table and add the filter (in the newer editor you can use the dropdowns, or switch to the DAX editor):

```dax
[Region] = "South"
```

3. Create one role per region. Filters on Store flow to Sales through the relationship.

Static roles are simple but do not scale: 50 regions means 50 roles.

### Dynamic RLS

Store who can see what in a table, and filter by the signed-in user:

| UserEmail | Region |
|---|---|
| asha@contoso.com | South |
| ravi@contoso.com | North |
| ravi@contoso.com | West |

Load it as `RegionAccess`, relate it to a `Region` dimension (or Store) and create a single role:

```dax
// Role "Regional managers", filter on the RegionAccess table
[UserEmail] = USERPRINCIPALNAME ()
```

The relationship from RegionAccess to Region must let the filter reach Store and Sales. With RegionAccess (many) → Region (one), set that relationship to filter in **both directions** and tick **Apply security filter in both directions**, or instead put the filter on Region using a lookup:

```dax
// Role filter on the Region table
[Region]
    IN CALCULATETABLE (
        VALUES ( RegionAccess[Region] ),
        RegionAccess[UserEmail] = USERPRINCIPALNAME ()
    )
```

The second form avoids bidirectional relationships. `USERPRINCIPALNAME()` returns the user's sign-in name (usually their email) in the Service.

### Test and assign

- In Desktop, **Modeling > View as** and choose a role, and optionally *Other user* with an email to test dynamic roles.
- In the Service, open the semantic model's **Security** page, add users or (better) security groups to each role, and use **Test as role**.

:::warning Who RLS applies to
RLS only filters users with **Viewer** permissions (workspace Viewers, app users, people with shared access). Workspace Admins, Members and Contributors can edit the model, so RLS does not apply to them. Test with a real viewer account.
:::

## Object-level security (OLS)

OLS hides whole **tables or columns** from a role, for example the salary column in the HR model. Users in that role cannot see or query the object at all; visuals that use it show an error for them.

OLS is defined on roles with external tools such as Tabular Editor, or by editing the model in TMDL (`columnPermission` and `tablePermission` with `metadataPermission: none`), then publishing. The Service enforces it.

## Exercise

+++ Managers see their department only
In the HR project, each department head should see only their department's employees, and nobody outside HR should see salaries. Design the security.

**Answer:** add a `DeptAccess` table (`UserEmail`, `DepartmentID`); create a dynamic role with a filter on `Department` such as `[DepartmentID] IN CALCULATETABLE ( VALUES ( DeptAccess[DepartmentID] ), DeptAccess[UserEmail] = USERPRINCIPALNAME () )`. For salaries, create an OLS rule on a *Non-HR* role that sets `Employee[MonthlySalaryINR]` (and any salary measures' dependencies) to no access. Assign security groups in the Service and test with **Test as role**.
+++

@lesson deployment-git | Deployment pipelines, PBIP and Git integration | 18
summary: Move content safely from development to test to production, and put your reports and models under version control.

## Deployment pipelines

A **deployment pipeline** connects workspaces as stages, typically **Development → Test → Production**.

1. Create a pipeline (**Deployment pipelines** in the Service) and assign a workspace to each stage.
2. Develop in the Dev workspace. When ready, **Deploy** to Test; the pipeline compares stages and copies changed items.
3. Use **deployment rules** to change data source connections or parameter values per stage (for example the Test stage points at the test database).
4. Validate in Test, then deploy to Production and update the app.

Deployment pipelines need the workspaces to be in a Premium, PPU or Fabric capacity. Check current licensing rules in Microsoft's documentation.

## PBIP and TMDL

Saving as a **Power BI Project (.pbip)** writes:

- `Name.Report/`: the report definition (in the newer **PBIR** format, one JSON file per page and visual).
- `Name.SemanticModel/`: the model definition, with **TMDL** (Tabular Model Definition Language) files: one per table, plus relationships, roles, cultures and expressions.

A TMDL snippet for a measure looks like this:

```tmdl
table Sales
    measure 'Total Sales' = SUM ( Sales[SalesAmount] )
        formatString: #,0
        displayFolder: Sales

    column OrderDate
        dataType: dateTime
        formatString: Long Date
        sourceColumn: OrderDate
```

Because everything is text, Git shows exactly what changed: “someone edited the Gross Margin measure” instead of “the PBIX binary changed”. A `.gitignore` excludes the local data cache (`cache.abf`) and user settings.

## Git integration

A Fabric workspace can be connected to a branch in **Azure DevOps** or **GitHub** (**Workspace settings > Git integration**). Then:

- Changes made in the workspace can be **committed** to the branch.
- Changes pushed to the branch (from Desktop PBIP projects) can be **updated** into the workspace.
- Teams use branches and pull requests for review, then deployment pipelines (or APIs) to promote content.

## A practical team workflow

1. Each developer clones the repo, opens the `.pbip` in Desktop, and works on a feature branch.
2. They commit and open a pull request; a reviewer checks the TMDL diff (and optionally runs Best Practice Analyzer rules in CI).
3. Merged changes sync to the Dev workspace through Git integration.
4. A deployment pipeline promotes Dev → Test → Prod.

Even for personal portfolio projects, saving as PBIP and pushing to GitHub shows employers you understand modern BI development (module 11).

## Exercise

+++ Spot the change
A pull request changes the TMDL line `formatString: 0.00` to `formatString: 0.0%` for the measure `Margin`. What will users notice?

**Answer:** the Margin measure will display as a percentage with one decimal (for example 35.2%) instead of a decimal number (0.35). The value itself is unchanged; only its default format string changes.
+++

@lesson governance | Governance, sensitivity labels and access to semantic models | 16
summary: Item-level permissions, build permission, sensitivity labels, lineage, impact analysis and the admin settings that analysts should know.

## Access to semantic models

Permissions on a semantic model include:

- **Read**: view reports built on it.
- **Build**: create new reports on it (in Desktop, Excel, or the Service), and use it as a shared model. Grant Build to analysts who should self-serve.
- **Reshare**, and **Write** (edit the model, normally from workspace roles).

Sharing a report gives Read on its model, not Build. Analysts connecting from Desktop with **Get data > Power BI semantic models** need Build.

## Item-level access

Besides workspace roles, you can grant access to individual items (**Manage permissions** on the item). Use this sparingly; apps and workspace roles are easier to audit.

## Sensitivity labels

**Microsoft Purview Information Protection** labels (for example *Public*, *General*, *Confidential*, *Highly confidential*) can be applied to semantic models, reports, dashboards and dataflows, in Desktop and in the Service.

- Labels show on items so users know how to handle them.
- When data is exported to Excel, PowerPoint or PDF, the label and its protection (encryption) can travel with the file.
- Admins can enforce mandatory labelling and **downstream inheritance** (reports inherit the label of their semantic model).

## Lineage and impact analysis

The **lineage view** shows how sources, semantic models, reports and dashboards connect. Before changing a model, run **impact analysis** to see which reports and workspaces depend on it, and notify their contacts.

## Admin settings analysts should know

Tenant admins (in the **Admin portal**) control features such as Publish to web, export to Excel, custom visuals, Copilot, who can create workspaces, and who can certify content. If a feature is missing, a tenant setting is often the reason.

## Exercise

+++ Self-service for finance
Finance analysts want to build their own reports on your certified *Finance* semantic model without editing it. What do you grant?

**Answer:** **Build** permission on the semantic model (directly or through a security group), without workspace Member or Contributor roles. They connect with *Power BI semantic models* in Desktop, or use *Analyze in Excel*. Their reports go in their own workspace.
+++

@lesson fabric-overview | Microsoft Fabric for Power BI analysts | 20
summary: OneLake, lakehouses, warehouses, Dataflows Gen2, pipelines, notebooks and Direct Lake semantic models, and where an analyst fits.

**Microsoft Fabric** is Microsoft's unified analytics platform. Power BI is one of its experiences, alongside data engineering, data warehousing, data science and real-time intelligence, all on shared capacity and storage.

## OneLake

**OneLake** is a single, organisation-wide data lake for every Fabric item, storing tables in the open **Delta Parquet** format. Think of it as “OneDrive for data”. **Shortcuts** let OneLake reference data in other locations (Azure Data Lake, Amazon S3, other workspaces) without copying it.

## Fabric items an analyst meets

| Item | Use |
|---|---|
| **Lakehouse** | Files and Delta tables, loaded by notebooks, pipelines or dataflows; has a SQL analytics endpoint for read-only T-SQL |
| **Warehouse** | A full T-SQL data warehouse (read and write) over Delta tables |
| **Dataflow Gen2** | Power Query Online that writes to lakehouses, warehouses and other destinations |
| **Data pipeline** | Orchestration: copy data, run dataflows and notebooks on a schedule |
| **Notebook** | Python, Spark SQL or R for data engineering and data science |
| **Semantic model** | Your Power BI model, in Import, DirectQuery or **Direct Lake** mode |
| **Eventhouse, Activator** | Real-time data and alerts |

## Direct Lake

A **Direct Lake** semantic model reads Delta tables from OneLake **directly into memory** when queried, without importing a copy during refresh and without sending SQL queries to a source like DirectQuery does.

- **Speed**: close to Import, because the VertiPaq engine still answers queries from memory.
- **Freshness**: when the Delta tables are updated, the model is *reframed* (a quick metadata operation) to see the new data.
- **Limits**: tables must be Delta tables in OneLake; calculated columns and some Power Query features are not available on Direct Lake tables (do that work upstream); capacity guardrails limit rows and size per SKU, and some configurations can fall back to DirectQuery.

There are two flavours: Direct Lake on the **SQL analytics endpoint** (which can fall back to DirectQuery, for example for views or SQL-based security) and Direct Lake on **OneLake** (reads Delta tables directly). PL-300 asks you to choose between Direct Lake, DirectQuery and Import.

## Where the analyst fits

In a Fabric team, data engineers land and clean data in a lakehouse (bronze, silver, gold layers in a *medallion* architecture). Analytics engineers or analysts build gold tables shaped as a star schema, then a Direct Lake or Import semantic model on top, and reports for the business. Analysts who can write some SQL against the SQL analytics endpoint and create Dataflows Gen2 are very employable.

## Licensing in one line

Fabric items run on **Fabric capacity** (F SKUs, from F2 upward). A free **trial capacity** is often available for learning. Power BI Pro is still required to publish and share Power BI content unless viewers consume it from an F64 or larger capacity.

## Exercise

+++ Choose the storage mode
Gold tables (200 million rows) live in a Fabric lakehouse and are refreshed every hour by a pipeline. Reports need fast slicing and hourly freshness. Import, DirectQuery or Direct Lake?

**Answer:** **Direct Lake**. It avoids copying 200 million rows on every refresh (Import), gives in-memory query speed (unlike DirectQuery), and picks up the hourly Delta updates by reframing. Verify that the table sizes fit the capacity's Direct Lake guardrails.
+++

@quiz
Q: A user must create and edit reports in a workspace but must not be able to share content or manage access. Which role fits?
- Admin
- Member
* Contributor
- Viewer
E: Contributors can create, edit and publish content but cannot share items or manage workspace access.

Q: Which users are filtered by row-level security in the Power BI Service?
- Workspace Admins
- Workspace Members
- Contributors
* Users with Viewer permissions, including app users
E: RLS applies to users who consume content with read access. Admins, Members and Contributors can edit the model, so RLS does not restrict them.

Q: A semantic model imports data from SQL Server on the company network and must refresh daily. What is required?
- Nothing, the Service connects directly
* An on-premises data gateway in standard mode with a data source connection
- A Fabric capacity
- DirectQuery mode
E: The cloud service cannot reach on-premises sources without a gateway. Standard mode supports shared, centrally managed refresh.

Q: What is the maximum number of scheduled refreshes per day for a semantic model in a Pro workspace?
- 4
* 8
- 24
- 48
E: Pro allows 8 scheduled refreshes per day. Premium, PPU and Fabric capacities allow up to 48.

Q: What must be true for incremental refresh to avoid reading all source data on every refresh?
- The table must be in DirectQuery
* The RangeStart/RangeEnd filter step must fold to the source
- The model must use Direct Lake
- The table must have fewer than 1 million rows
E: If the filter folds, the source returns only the partition's rows. Otherwise Power Query reads everything and filters locally.

Q: Which DAX function returns the signed-in user's sign-in name for dynamic RLS?
- USERNAME()
* USERPRINCIPALNAME()
- CURRENTUSER()
- SELECTEDVALUE(User[Email])
E: USERPRINCIPALNAME returns the user's UPN, usually their email, in the Service. USERNAME returns DOMAIN\user in some contexts.

Q: Executives should see a curated, read-only set of reports, separate from work-in-progress items. What is the best distribution method?
- Add them as workspace Viewers
* Publish a workspace app with an audience for executives
- Share each report directly
- Publish to web
E: Apps package curated content, support audiences and only change when you update the app.

Q: Analysts want to build their own reports on your semantic model without editing it. Which permission do they need?
- Write
* Build
- Reshare
- Workspace Admin
E: Build permission allows creating new content on a semantic model without permission to change it.

Q: What does a Direct Lake semantic model read?
* Delta tables in OneLake, loaded into memory on demand
- CSV files on a gateway machine
- Only data imported at scheduled refresh
- A live connection to Excel
E: Direct Lake loads Delta table columns from OneLake into memory as needed, avoiding a full import refresh.

Q: Select the TWO items that store a semantic model as text files suitable for Git.
* PBIP project with a SemanticModel folder
- PBIX file
* TMDL files
- XLSX export
E: Power BI projects save the model in TMDL text files, which Git can diff. PBIX is a binary package.
