"""Generate the course's sample datasets deterministically (stdlib only).

Run:  python tools/gen_data.py
Writes CSV files into /data and dashboard aggregates into assets/data/dashboards.json.
Every dataset uses its own fixed seed, so re-running produces identical files.
"""
import csv, json, math, os, random
from datetime import date, datetime, timedelta
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

FIRST = ["Aarav","Vivaan","Aditya","Ananya","Diya","Isha","Rohan","Kabir","Meera","Priya","Arjun","Sara","Neha","Rahul","Zoya",
         "Liam","Emma","Noah","Olivia","Mateo","Sofia","Lucas","Amara","Kenji","Yuki","Omar","Layla","Chen","Mei","Ethan","Ava",
         "Ravi","Pooja","Farhan","Tanvi","Nikhil","Sneha","Karan","Ritika","Dev","Leah","Hugo","Nora","Ivan","Elena","Tariq","Fatima"]
LAST = ["Sharma","Patel","Iyer","Reddy","Khan","Gupta","Nair","Singh","Das","Mehta","Joshi","Kapoor","Bose","Rao","Verma",
        "Smith","Garcia","Nguyen","Müller","Rossi","Kim","Tanaka","Silva","Brown","Wilson","Haddad","Ali","Wang","Lopez","Kowalski"]

def write(name, header, rows):
    path = os.path.join(DATA, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return len(rows)

def daterange(start, end):
    d = start
    while d <= end:
        yield d
        d += timedelta(days=1)

def month_start(d):
    return date(d.year, d.month, 1)

def eom(d):
    nxt = date(d.year + (d.month // 12), d.month % 12 + 1, 1)
    return nxt - timedelta(days=1)

def seasonal(d):
    # festive Q4 lift (Diwali/holiday), mild mid-year dip
    return 1.0 + 0.35 * (d.month in (10, 11)) + 0.2 * (d.month == 12) - 0.1 * (d.month in (6, 7))

counts = {}
dash = {}

# ---------------------------------------------------------------- 1. SALES (India retail, INR)
r = random.Random(101)
REGIONS = {
    "North": [("Delhi", "Delhi"), ("Jaipur", "Rajasthan"), ("Lucknow", "Uttar Pradesh"), ("Chandigarh", "Chandigarh")],
    "South": [("Bengaluru", "Karnataka"), ("Chennai", "Tamil Nadu"), ("Hyderabad", "Telangana"), ("Kochi", "Kerala")],
    "East":  [("Kolkata", "West Bengal"), ("Bhubaneswar", "Odisha"), ("Patna", "Bihar"), ("Guwahati", "Assam")],
    "West":  [("Mumbai", "Maharashtra"), ("Pune", "Maharashtra"), ("Ahmedabad", "Gujarat"), ("Indore", "Madhya Pradesh")],
}
CATS = {
    "Electronics": {"Headphones": (1200, 9000), "Smartwatches": (2500, 18000), "Chargers": (400, 2500), "Speakers": (1500, 12000)},
    "Home & Kitchen": {"Cookware": (800, 6000), "Appliances": (2000, 15000), "Storage": (300, 2000)},
    "Fashion": {"Footwear": (900, 6000), "Bags": (700, 5000), "Apparel": (400, 3500)},
    "Stationery": {"Notebooks": (60, 450), "Pens": (20, 300), "Desk Accessories": (200, 1800)},
}
SINGULAR = {"Headphones": "Headphones", "Smartwatches": "Smartwatch", "Chargers": "Charger", "Speakers": "Speaker", "Appliances": "Appliance",
            "Footwear": "Shoes", "Bags": "Bag", "Notebooks": "Notebook", "Pens": "Pen", "Desk Accessories": "Desk Organiser", "Storage": "Storage Box"}
products = []
pk = 1
for cat, subs in CATS.items():
    for sub, (lo, hi) in subs.items():
        for i in range(5):
            price = round(r.uniform(lo, hi) / 10) * 10
            cost = round(price * r.uniform(0.48, 0.72), 2)
            products.append([pk, f"{SINGULAR.get(sub, sub)} {chr(65 + i)}{r.randint(10, 99)}", cat, sub, cost, price])
            pk += 1
counts["sales_products.csv"] = write("sales_products.csv", ["ProductKey", "ProductName", "Category", "Subcategory", "UnitCost", "UnitPrice"], products)

stores = []
sk = 1
for reg, cities in REGIONS.items():
    for city, state in cities:
        od = date(2018, 1, 1) + timedelta(days=r.randint(0, 1800))
        stores.append([sk, f"{city} Central", city, state, reg, od.isoformat()])
        sk += 1
stores.append([sk, "Online Store", "Online", "Online", "Online", "2019-04-01"])
online_store = sk
counts["sales_stores.csv"] = write("sales_stores.csv", ["StoreKey", "StoreName", "City", "State", "Region", "OpenDate"], stores)

customers = []
for ck in range(1, 901):
    reg = r.choice(list(REGIONS))
    city, state = r.choice(REGIONS[reg])
    seg = r.choices(["Consumer", "Small Business", "Corporate"], [0.65, 0.22, 0.13])[0]
    customers.append([ck, f"{r.choice(FIRST)} {r.choice(LAST)}", seg, city, state, reg])
counts["sales_customers.csv"] = write("sales_customers.csv", ["CustomerKey", "CustomerName", "Segment", "City", "State", "Region"], customers)

cust_region = {c[0]: c[5] for c in customers}
stores_by_region = defaultdict(list)
for s in stores[:-1]:
    stores_by_region[s[4]].append(s[0])
prod_weights = [1.0 / (1 + (p[5] / 4000)) for p in products]
orders = []
oid = 100000
start, end = date(2023, 1, 1), date(2025, 12, 31)
days = list(daterange(start, end))
day_w = [seasonal(d) * (1 + 0.18 * (d.year - 2023)) * (1.15 if d.weekday() >= 5 else 1.0) for d in days]
while len(orders) < 6000:
    oid += 1
    od = r.choices(days, day_w)[0]
    ck = r.randint(1, 900)
    online = r.random() < 0.34
    stk = online_store if online else r.choice(stores_by_region[cust_region[ck]])
    nlines = r.choices([1, 2, 3], [0.6, 0.3, 0.1])[0]
    ship = od + timedelta(days=r.randint(1, 6) if online else 0)
    for ln in range(1, nlines + 1):
        p = r.choices(products, prod_weights)[0]
        qty = r.choices([1, 2, 3, 4, 5], [0.55, 0.22, 0.12, 0.07, 0.04])[0]
        disc = r.choices([0, 0.05, 0.1, 0.15, 0.2], [0.55, 0.18, 0.14, 0.08, 0.05])[0]
        if od.month in (10, 11) and disc == 0 and r.random() < 0.3:
            disc = 0.1
        amt = round(qty * p[5] * (1 - disc), 2)
        cost = round(qty * p[4], 2)
        orders.append([f"SO{oid}", ln, od.isoformat(), ship.isoformat(), ck, p[0], stk, "Online" if online else "Store", qty, p[5], disc, amt, cost])
counts["sales_orders.csv"] = write("sales_orders.csv", ["OrderID", "OrderLine", "OrderDate", "ShipDate", "CustomerKey", "ProductKey", "StoreKey", "Channel", "Quantity", "UnitPrice", "DiscountPct", "SalesAmount", "TotalCost"], orders)

# targets: monthly by region (incl. Online), roughly prior-year actual * 1.12
store_region = {s[0]: s[4] for s in stores}
act_m_reg = defaultdict(float)
for o in orders:
    d = date.fromisoformat(o[2])
    act_m_reg[(d.year, d.month, store_region[o[6]])] += o[11]
targets = []
for y in (2023, 2024, 2025):
    for m in range(1, 13):
        for reg in list(REGIONS) + ["Online"]:
            base = act_m_reg.get((y - 1, m, reg)) or act_m_reg[(y, m, reg)] * 0.95
            targets.append([date(y, m, 1).isoformat(), reg, round(base * r.uniform(1.06, 1.16), -2)])
counts["sales_targets.csv"] = write("sales_targets.csv", ["MonthStart", "Region", "TargetAmount"], targets)

prod_by_key = {p[0]: p for p in products}
by_month = defaultdict(float); by_cat = defaultdict(float); by_reg = defaultdict(float); by_year = defaultdict(float); prof_year = defaultdict(float)
by_prod = defaultdict(float); ord_year = defaultdict(set)
for o in orders:
    d = date.fromisoformat(o[2])
    by_month[f"{d.year}-{d.month:02d}"] += o[11]
    by_cat[prod_by_key[o[5]][2]] += o[11]
    by_reg[store_region[o[6]]] += o[11]
    by_year[d.year] += o[11]
    prof_year[d.year] += o[11] - o[12]
    if d.year == 2025:
        by_prod[prod_by_key[o[5]][1]] += o[11]
    ord_year[d.year].add(o[0])
tgt_2025 = sum(t[2] for t in targets if t[0].startswith("2025"))
dash["sales"] = {
    "kpis": [
        {"label": "Sales 2025", "value": by_year[2025], "fmt": "inr"},
        {"label": "YoY growth", "value": by_year[2025] / by_year[2024] - 1, "fmt": "pctd"},
        {"label": "Gross margin 2025", "value": prof_year[2025] / by_year[2025], "fmt": "pct"},
        {"label": "Sales vs target", "value": by_year[2025] / tgt_2025 - 1, "fmt": "pctd"},
    ],
    "line": {"title": "Monthly sales (₹)", "labels": [k for k in sorted(by_month)], "values": [round(by_month[k]) for k in sorted(by_month)]},
    "bar": {"title": "Sales by category, 2023–2025 (₹)", "labels": sorted(by_cat, key=by_cat.get, reverse=True), "values": [round(by_cat[k]) for k in sorted(by_cat, key=by_cat.get, reverse=True)]},
    "donut": {"title": "Share of sales by region", "labels": sorted(by_reg, key=by_reg.get, reverse=True), "values": [round(by_reg[k]) for k in sorted(by_reg, key=by_reg.get, reverse=True)]},
    "top": {"title": "Top 5 products, 2025 (₹)", "labels": sorted(by_prod, key=by_prod.get, reverse=True)[:5], "values": [round(by_prod[k]) for k in sorted(by_prod, key=by_prod.get, reverse=True)[:5]]},
}

# ---------------------------------------------------------------- 2. HR ATTRITION
r = random.Random(202)
DEPTS = [("D01", "Engineering", "Bengaluru"), ("D02", "Sales", "Mumbai"), ("D03", "Customer Support", "Hyderabad"),
         ("D04", "Finance", "Mumbai"), ("D05", "Human Resources", "Pune"), ("D06", "Marketing", "Delhi"), ("D07", "Operations", "Chennai")]
ROLES = {"Engineering": ["Software Engineer", "QA Engineer", "Data Engineer", "Engineering Manager"],
         "Sales": ["Sales Executive", "Account Manager", "Sales Manager"],
         "Customer Support": ["Support Associate", "Support Lead"],
         "Finance": ["Accountant", "Financial Analyst", "Finance Manager"],
         "Human Resources": ["HR Generalist", "Recruiter", "HR Manager"],
         "Marketing": ["Marketing Analyst", "Content Specialist", "Marketing Manager"],
         "Operations": ["Operations Analyst", "Logistics Coordinator", "Operations Manager"]}
dept_w = [0.3, 0.18, 0.2, 0.08, 0.05, 0.08, 0.11]
counts["hr_departments.csv"] = write("hr_departments.csv", ["DepartmentID", "DepartmentName", "PrimaryLocation"], [list(d) for d in DEPTS])
emps = []
asof = date(2025, 12, 31)
reasons = ["Better opportunity", "Compensation", "Relocation", "Work-life balance", "Manager relationship", "Career change", "Retirement"]
for i in range(1, 2201):
    d = r.choices(DEPTS, dept_w)[0]
    role = r.choice(ROLES[d[1]])
    mgr = "Manager" in role or "Lead" in role
    level = r.choice([3, 4]) if mgr else r.choices([1, 2, 3], [0.5, 0.35, 0.15])[0]
    age = max(21, min(60, int(r.gauss(31 + level * 3, 6))))
    hire = date(2016, 1, 1) + timedelta(days=r.randint(0, 3600))
    if hire > asof:
        hire = asof - timedelta(days=r.randint(30, 400))
    ot = r.random() < (0.38 if d[1] in ("Customer Support", "Engineering", "Operations") else 0.22)
    sat = r.choices([1, 2, 3, 4], [0.12, 0.23, 0.38, 0.27])[0]
    perf = r.choices([2, 3, 4, 5], [0.08, 0.55, 0.3, 0.07])[0]
    dist = int(abs(r.gauss(12, 9))) + 1
    base = {1: 38000, 2: 62000, 3: 98000, 4: 165000}[level]
    sal = round(base * r.uniform(0.85, 1.25) * (1.15 if d[1] == "Engineering" else 1.0), -2)
    p_leave = 0.08 + 0.13 * ot + 0.11 * (sat == 1) + 0.05 * (sat == 2) + 0.06 * (level == 1) + 0.04 * (dist > 25) - 0.04 * (perf >= 4) + 0.06 * (d[1] == "Customer Support")
    term, reason = "", ""
    t = hire + timedelta(days=r.randint(90, 365))
    while t <= asof:
        if r.random() < p_leave:
            term = t.isoformat()
            reason = r.choices(reasons, [0.3, 0.22, 0.1, 0.16, 0.12, 0.08, 0.02])[0]
            break
        t += timedelta(days=365)
    gender = r.choices(["Female", "Male", "Non-binary"], [0.44, 0.54, 0.02])[0]
    edu = r.choices(["Diploma", "Bachelor's", "Master's", "PhD"], [0.1, 0.58, 0.3, 0.02])[0]
    emps.append([f"E{i:05d}", f"{r.choice(FIRST)} {r.choice(LAST)}", gender, age, d[0], role, level, hire.isoformat(), term, reason,
                 sal, perf, sat, "Yes" if ot else "No", dist, edu])
counts["hr_employees.csv"] = write("hr_employees.csv", ["EmployeeID", "FullName", "Gender", "Age", "DepartmentID", "JobRole", "JobLevel", "HireDate", "TerminationDate", "TerminationReason", "MonthlySalaryINR", "PerformanceRating", "JobSatisfaction", "OverTime", "DistanceFromHomeKm", "Education"], emps)
dept_name = {d[0]: d[1] for d in DEPTS}
active = [e for e in emps if not e[8]]
left25 = [e for e in emps if e[8].startswith("2025")]
start25 = [e for e in emps if e[7] <= "2025-01-01" and (not e[8] or e[8] >= "2025-01-01")]
dept_att = {}
for dn in dept_name.values():
    hc = [e for e in start25 if dept_name[e[4]] == dn]
    lv = [e for e in left25 if dept_name[e[4]] == dn]
    dept_att[dn] = len(lv) / max(1, (len(hc) + len([e for e in active if dept_name[e[4]] == dn])) / 2)
ot_rate = {k: len([e for e in left25 if e[13] == k]) / max(1, len([e for e in start25 if e[13] == k])) for k in ("Yes", "No")}
term_by_q = defaultdict(int)
for e in emps:
    if e[8] and e[8] >= "2023-01-01":
        d = date.fromisoformat(e[8])
        term_by_q[f"{d.year} Q{(d.month - 1) // 3 + 1}"] += 1
rs = defaultdict(int)
for e in emps:
    if e[9]:
        rs[e[9]] += 1
dash["hr"] = {
    "kpis": [
        {"label": "Active headcount", "value": len(active), "fmt": "int"},
        {"label": "Leavers in 2025", "value": len(left25), "fmt": "int"},
        {"label": "Attrition rate 2025", "value": len(left25) / ((len(start25) + len(active)) / 2), "fmt": "pct"},
        {"label": "Avg tenure (yrs, active)", "value": sum((asof - date.fromisoformat(e[7])).days for e in active) / 365.25 / len(active), "fmt": "dec"},
    ],
    "line": {"title": "Leavers per quarter", "labels": sorted(term_by_q), "values": [term_by_q[k] for k in sorted(term_by_q)]},
    "bar": {"title": "Attrition rate by department, 2025", "labels": sorted(dept_att, key=dept_att.get, reverse=True), "values": [round(dept_att[k] * 100, 1) for k in sorted(dept_att, key=dept_att.get, reverse=True)], "fmt": "pct1"},
    "donut": {"title": "Why people leave (all time)", "labels": sorted(rs, key=rs.get, reverse=True), "values": [rs[k] for k in sorted(rs, key=rs.get, reverse=True)]},
    "top": {"title": "2025 attrition: overtime vs none (%)", "labels": ["Overtime", "No overtime"], "values": [round(ot_rate["Yes"] * 100, 1), round(ot_rate["No"] * 100, 1)], "fmt": "pct1"},
}

# ---------------------------------------------------------------- 3. FINANCE P&L (USD)
r = random.Random(303)
accounts = [
    (4000, "Product Revenue", "Revenue", "Revenue", 1), (4100, "Service Revenue", "Revenue", "Revenue", 1), (4900, "Discounts & Returns", "Revenue", "Revenue", 1),
    (5000, "Materials", "Cost of Goods Sold", "COGS", 2), (5100, "Direct Labour", "Cost of Goods Sold", "COGS", 2), (5200, "Freight In", "Cost of Goods Sold", "COGS", 2),
    (6000, "Salaries & Wages", "Operating Expenses", "People", 3), (6100, "Benefits", "Operating Expenses", "People", 3),
    (6200, "Rent & Utilities", "Operating Expenses", "Facilities", 3), (6300, "Marketing", "Operating Expenses", "Sales & Marketing", 3),
    (6400, "Travel", "Operating Expenses", "Sales & Marketing", 3), (6500, "Software & Cloud", "Operating Expenses", "Technology", 3),
    (6600, "Professional Fees", "Operating Expenses", "Admin", 3), (6700, "Depreciation", "Operating Expenses", "Admin", 3),
    (8000, "Interest Expense", "Other", "Finance Costs", 4), (8100, "Income Tax", "Other", "Tax", 5),
]
counts["fin_accounts.csv"] = write("fin_accounts.csv", ["AccountKey", "AccountName", "AccountClass", "AccountGroup", "PLSortOrder"], [list(a) for a in accounts])
ccs = [("CC10", "Head Office", "Corporate"), ("CC20", "North America", "Commercial"), ("CC30", "Europe", "Commercial"), ("CC40", "Asia Pacific", "Commercial"), ("CC50", "Manufacturing", "Operations"), ("CC60", "R&D", "Operations")]
counts["fin_cost_centers.csv"] = write("fin_cost_centers.csv", ["CostCenterKey", "CostCenterName", "Division"], [list(c) for c in ccs])
monthly_rev = {}
gl, budget = [], []
eid = 1
for y in (2024, 2025):
    for m in range(1, 13):
        growth = 1 + 0.012 * ((y - 2024) * 12 + m)
        season = 1 + 0.12 * math.sin((m - 3) / 12 * 2 * math.pi)
        for a in accounts:
            for cc in ccs:
                comm = cc[2] == "Commercial"
                if a[3] == "Revenue" and not comm:
                    continue
                if a[3] == "COGS" and cc[0] not in ("CC50",) and a[0] != 5200:
                    continue
                if a[0] == 5200 and cc[0] != "CC50":
                    continue
                if a[3] == "Tax" and cc[0] != "CC10":
                    continue
                if a[3] == "Finance Costs" and cc[0] != "CC10":
                    continue
                base = {4000: 420000, 4100: 90000, 4900: -21000, 5000: 610000, 5100: 240000, 5200: 42000, 6000: 32000, 6100: 7000,
                        6200: 7000, 6300: 22000, 6400: 4000, 6500: 5000, 6600: 3500, 6700: 3000, 8000: 15000, 8100: 45000}[a[0]]
                if a[0] == 6300 and not comm:
                    base *= 0.2
                if a[0] == 6000 and cc[0] == "CC60":
                    base *= 1.8
                mult = growth * (season if a[3] in ("Revenue", "COGS") else 1)
                bud = round(base * mult * 1.03, 2)
                budget.append([date(y, m, 1).isoformat(), a[0], cc[0], bud])
                actual = base * mult * r.uniform(0.92, 1.1)
                # stories hidden in the data
                if a[0] == 6300 and cc[0] == "CC30" and y == 2025 and m >= 7:
                    actual *= 1.35          # Europe marketing overspend in H2 2025
                if a[0] == 5200 and y == 2025 and m >= 10:
                    actual *= 1.45          # freight cost spike in Q4 2025
                if a[3] == "Revenue" and cc[0] == "CC40":
                    actual *= 1 + 0.01 * ((y - 2024) * 12 + m)   # APAC outgrows plan
                n = r.randint(2, 4) if a[3] in ("Revenue", "COGS", "People") else 1
                parts = [r.random() + 0.3 for _ in range(n)]
                for pp in parts:
                    day = r.randint(1, eom(date(y, m, 1)).day)
                    amt = round(actual * pp / sum(parts), 2)
                    gl.append([f"JE{eid:06d}", date(y, m, day).isoformat(), a[0], cc[0], amt, r.choice(["AP", "AR", "GL", "Payroll"]) if a[3] != "Revenue" else "AR"])
                    eid += 1
counts["fin_gl_transactions.csv"] = write("fin_gl_transactions.csv", ["EntryID", "PostingDate", "AccountKey", "CostCenterKey", "Amount", "SourceSystem"], gl)
counts["fin_budget.csv"] = write("fin_budget.csv", ["MonthStart", "AccountKey", "CostCenterKey", "BudgetAmount"], budget)
grp = {a[0]: a[3] for a in accounts}
pl = defaultdict(float); bpl = defaultdict(float); mrev = defaultdict(float); mni = defaultdict(float)
for g in gl:
    y = g[1][:4]
    pl[(y, grp[g[2]])] += g[4]
    ym = g[1][:7]
    if grp[g[2]] == "Revenue":
        mrev[ym] += g[4]; mni[ym] += g[4]
    else:
        mni[ym] -= g[4]
for b in budget:
    bpl[(b[0][:4], grp[b[1]])] += b[3]
def pl_lines(src, y):
    rev = src[(y, "Revenue")]; cogs = src[(y, "COGS")]
    opex = sum(src[(y, k)] for k in ("People", "Facilities", "Sales & Marketing", "Technology", "Admin"))
    ebitda_ish = rev - cogs - opex
    ni = ebitda_ish - src[(y, "Finance Costs")] - src[(y, "Tax")]
    return rev, cogs, opex, ni
rev25, cogs25, opex25, ni25 = pl_lines(pl, "2025")
brev25, _, _, bni25 = pl_lines(bpl, "2025")
dash["finance"] = {
    "kpis": [
        {"label": "Revenue 2025", "value": rev25, "fmt": "usd"},
        {"label": "Gross margin", "value": (rev25 - cogs25) / rev25, "fmt": "pct"},
        {"label": "Net income 2025", "value": ni25, "fmt": "usd"},
        {"label": "Revenue vs budget", "value": rev25 / brev25 - 1, "fmt": "pctd"},
    ],
    "line": {"title": "Monthly revenue (USD)", "labels": sorted(mrev), "values": [round(mrev[k]) for k in sorted(mrev)]},
    "bar": {"title": "2025 P&L walk (USD)", "labels": ["Revenue", "COGS", "Opex", "Interest & tax", "Net income"], "values": [round(rev25), round(-cogs25), round(-opex25), round(-(pl[("2025", "Finance Costs")] + pl[("2025", "Tax")])), round(ni25)], "kind": "waterfall"},
    "donut": {"title": "2025 opex by group", "labels": ["People", "Facilities", "Sales & Marketing", "Technology", "Admin"], "values": [round(pl[("2025", k)]) for k in ("People", "Facilities", "Sales & Marketing", "Technology", "Admin")]},
    "top": {"title": "Net income by month, 2025 (USD)", "labels": [k for k in sorted(mni) if k.startswith("2025")], "values": [round(mni[k]) for k in sorted(mni) if k.startswith("2025")]},
}

# ---------------------------------------------------------------- 4. E-COMMERCE (USD)
r = random.Random(404)
COUNTRIES = [("United States", 0.34), ("United Kingdom", 0.14), ("India", 0.16), ("Germany", 0.1), ("Canada", 0.08), ("Australia", 0.07), ("UAE", 0.05), ("Singapore", 0.06)]
CHANNELS = [("Organic Search", 0.3), ("Paid Social", 0.22), ("Email", 0.12), ("Referral", 0.1), ("Paid Search", 0.2), ("Affiliate", 0.06)]
ecust = []
for i in range(1, 1601):
    sd = date(2023, 1, 1) + timedelta(days=int(r.random() ** 0.8 * 1050))
    ecust.append([f"C{i:05d}", sd.isoformat(), r.choices([c[0] for c in COUNTRIES], [c[1] for c in COUNTRIES])[0],
                  r.choices([c[0] for c in CHANNELS], [c[1] for c in CHANNELS])[0], r.choices(["18-24", "25-34", "35-44", "45-54", "55+"], [0.18, 0.36, 0.24, 0.14, 0.08])[0]])
counts["ecom_customers.csv"] = write("ecom_customers.csv", ["CustomerID", "SignupDate", "Country", "AcquisitionChannel", "AgeBand"], ecust)
ECATS = {"Skincare": (8, 60), "Haircare": (6, 45), "Fragrance": (25, 120), "Wellness": (10, 70), "Accessories": (5, 40)}
eprods = []
for i in range(1, 121):
    c = list(ECATS)[(i - 1) % 5]
    lo, hi = ECATS[c]
    eprods.append([f"P{i:04d}", f"{c} item {i:03d}", c, round(r.uniform(lo, hi), 2)])
counts["ecom_products.csv"] = write("ecom_products.csv", ["ProductID", "ProductName", "Category", "ListPrice"], eprods)
eorders, eitems = [], []
loyalty = {c[0]: r.paretovariate(1.6) for c in ecust}
lw = [loyalty[c[0]] for c in ecust]
on = 500000
while len(eorders) < 5200:
    c = r.choices(ecust, lw)[0]
    sd = date.fromisoformat(c[1])
    if sd > date(2025, 12, 20):
        continue
    od = sd + timedelta(days=int(r.random() ** 1.7 * (date(2025, 12, 31) - sd).days))
    on += 1
    status = r.choices(["Delivered", "Returned", "Cancelled"], [0.88, 0.08, 0.04])[0]
    dev = r.choices(["Mobile", "Desktop", "Tablet"], [0.62, 0.32, 0.06])[0]
    coupon = r.choices(["", "WELCOME10", "SAVE15", "FREESHIP"], [0.7, 0.12, 0.1, 0.08])[0]
    nl = r.choices([1, 2, 3, 4], [0.45, 0.32, 0.15, 0.08])[0]
    sub = 0
    for ln in range(1, nl + 1):
        p = r.choice(eprods)
        q = r.choices([1, 2, 3], [0.75, 0.2, 0.05])[0]
        price = round(p[3] * (0.9 if coupon == "WELCOME10" else 0.85 if coupon == "SAVE15" else 1), 2)
        eitems.append([f"O{on}", ln, p[0], q, price])
        sub += q * price
    ship = 0 if (coupon == "FREESHIP" or sub >= 50) else 4.99
    eorders.append([f"O{on}", c[0], od.isoformat(), status, dev, coupon, ship])
eorders.sort(key=lambda x: x[2])
counts["ecom_orders.csv"] = write("ecom_orders.csv", ["OrderID", "CustomerID", "OrderDate", "Status", "Device", "CouponCode", "ShippingFee"], eorders)
counts["ecom_order_items.csv"] = write("ecom_order_items.csv", ["OrderID", "LineNumber", "ProductID", "Quantity", "UnitPrice"], eitems)
ord_val = defaultdict(float)
for it in eitems:
    ord_val[it[0]] += it[3] * it[4]
delivered = [o for o in eorders if o[3] == "Delivered"]
rev_m = defaultdict(float); rev_y = defaultdict(float); ords_y = defaultdict(int); cust_orders = defaultdict(list)
for o in delivered:
    rev_m[o[2][:7]] += ord_val[o[0]]; rev_y[o[2][:4]] += ord_val[o[0]]; ords_y[o[2][:4]] += 1
    cust_orders[o[1]].append(o)
# RFM as of 2025-12-31 (quintiles)
ref = date(2025, 12, 31)
rfm = []
for cid, os_ in cust_orders.items():
    rec = (ref - max(date.fromisoformat(o[2]) for o in os_)).days
    rfm.append((cid, rec, len(os_), sum(ord_val[o[0]] for o in os_)))
def quint(vals, v, reverse=False):
    s = sorted(vals)
    rank = sum(1 for x in s if x <= v) / len(s)
    q = min(5, int(rank * 5) + 1) if rank < 1 else 5
    return 6 - q if reverse else q
recs = [x[1] for x in rfm]; fr = [x[2] for x in rfm]; mo = [x[3] for x in rfm]
seg = defaultdict(int)
for cid, rec, f, m in rfm:
    R = quint(recs, rec, reverse=True); F = quint(fr, f); M = quint(mo, m)
    if R >= 4 and F >= 4: s = "Champions"
    elif F >= 4: s = "Loyal"
    elif R >= 4 and F <= 2: s = "New / promising"
    elif R <= 2 and F >= 3: s = "At risk"
    elif R <= 2: s = "Hibernating"
    else: s = "Needs attention"
    seg[s] += 1
repeat = len([1 for v in cust_orders.values() if len(v) > 1]) / len(cust_orders)
dash["ecommerce"] = {
    "kpis": [
        {"label": "Net revenue 2025", "value": rev_y["2025"], "fmt": "usd"},
        {"label": "Orders 2025", "value": ords_y["2025"], "fmt": "int"},
        {"label": "Avg order value 2025", "value": rev_y["2025"] / ords_y["2025"], "fmt": "usd2"},
        {"label": "Repeat customer rate", "value": repeat, "fmt": "pct"},
    ],
    "line": {"title": "Monthly delivered revenue (USD)", "labels": sorted(rev_m), "values": [round(rev_m[k]) for k in sorted(rev_m)]},
    "bar": {"title": "Customers by RFM segment", "labels": sorted(seg, key=seg.get, reverse=True), "values": [seg[k] for k in sorted(seg, key=seg.get, reverse=True)]},
    "donut": {"title": "Orders by device", "labels": ["Mobile", "Desktop", "Tablet"], "values": [len([o for o in eorders if o[4] == d]) for d in ("Mobile", "Desktop", "Tablet")]},
    "top": {"title": "Order status mix", "labels": ["Delivered", "Returned", "Cancelled"], "values": [len([o for o in eorders if o[3] == s]) for s in ("Delivered", "Returned", "Cancelled")]},
}

# ---------------------------------------------------------------- 5. SUPPLY CHAIN (USD)
r = random.Random(505)
whs = [("W1", "Delhi DC", "North"), ("W2", "Mumbai DC", "West"), ("W3", "Chennai DC", "South"), ("W4", "Kolkata DC", "East"), ("W5", "Nagpur Hub", "Central")]
counts["sc_warehouses.csv"] = write("sc_warehouses.csv", ["WarehouseID", "WarehouseName", "Region"], [list(w) for w in whs])
sups = []
for i in range(1, 16):
    sups.append([f"S{i:03d}", f"Supplier {chr(64 + i)} Ltd", r.choice(["India", "China", "Vietnam", "Germany", "USA"]), r.randint(5, 30)])
counts["sc_suppliers.csv"] = write("sc_suppliers.csv", ["SupplierID", "SupplierName", "Country", "StandardLeadTimeDays"], sups)
scp = []
for i in range(1, 41):
    s = r.choice(sups)
    scp.append([f"SKU{i:03d}", f"Component {i:03d}", r.choice(["Packaging", "Raw Material", "Spare Part", "Finished Good"]), s[0], round(r.uniform(2, 180), 2), r.choice([50, 100, 200, 500])])
counts["sc_products.csv"] = write("sc_products.csv", ["SKU", "ProductName", "Category", "PrimarySupplierID", "UnitCost", "ReorderPoint"], scp)
sup_lt = {s[0]: s[3] for s in sups}
pos, inv, demand = [], [], []
months = [date(2024, m, 1) for m in range(1, 13)] + [date(2025, m, 1) for m in range(1, 13)]
sup_rel = {s[0]: r.uniform(0.6, 0.97) for s in sups}
pon = 70000
onhand = {(p[0], w[0]): r.randint(200, 1500) for p in scp for w in whs}
for mth in months:
    for p in scp:
        for w in whs:
            dmd = max(0, int(r.gauss(p[5] * 1.4, p[5] * 0.4) * seasonal(mth)))
            demand.append([mth.isoformat(), p[0], w[0], dmd])
            recv = 0
            if onhand[(p[0], w[0])] - dmd < p[5] * 2 and r.random() < 0.55:
                pon += 1
                od = mth + timedelta(days=r.randint(0, 20))
                promised = od + timedelta(days=sup_lt[p[3]])
                late = 0 if r.random() < sup_rel[p[3]] else r.randint(2, 20)
                received = promised + timedelta(days=late - r.randint(0, 2))
                qo = p[5] * r.choice([3, 4, 5])
                qr = qo if r.random() < 0.92 else int(qo * r.uniform(0.7, 0.98))
                pos.append([f"PO{pon}", p[3], p[0], w[0], od.isoformat(), promised.isoformat(), received.isoformat(), qo, qr, round(p[4] * r.uniform(0.95, 1.05), 2)])
                recv = qr
            onhand[(p[0], w[0])] = max(0, onhand[(p[0], w[0])] - dmd + recv)
            inv.append([eom(mth).isoformat(), p[0], w[0], onhand[(p[0], w[0])]])
counts["sc_purchase_orders.csv"] = write("sc_purchase_orders.csv", ["PONumber", "SupplierID", "SKU", "WarehouseID", "OrderDate", "PromisedDate", "ReceivedDate", "QtyOrdered", "QtyReceived", "UnitCost"], pos)
counts["sc_inventory_snapshots.csv"] = write("sc_inventory_snapshots.csv", ["SnapshotDate", "SKU", "WarehouseID", "OnHandQty"], inv)
counts["sc_demand.csv"] = write("sc_demand.csv", ["MonthStart", "SKU", "WarehouseID", "UnitsDemanded"], demand)
cost = {p[0]: p[4] for p in scp}
otif_m = defaultdict(lambda: [0, 0])
for po in pos:
    k = po[4][:7]
    otif_m[k][1] += 1
    if po[6] <= po[5] and po[8] >= po[7]:
        otif_m[k][0] += 1
inv_val = defaultdict(float)
for i in inv:
    inv_val[i[0][:7]] += i[3] * cost[i[1]]
last = max(i[0] for i in inv)
stockouts = len([i for i in inv if i[0] == last and i[3] == 0])
sup_otif = defaultdict(lambda: [0, 0])
for po in pos:
    sup_otif[po[1]][1] += 1
    if po[6] <= po[5] and po[8] >= po[7]:
        sup_otif[po[1]][0] += 1
worst = sorted(sup_otif, key=lambda s: sup_otif[s][0] / sup_otif[s][1])[:5]
tot = [sum(v[0] for v in otif_m.values()), sum(v[1] for v in otif_m.values())]
wh_val = defaultdict(float)
for i in inv:
    if i[0] == last:
        wh_val[i[2]] += i[3] * cost[i[1]]
whn = {w[0]: w[1] for w in whs}
dash["supply"] = {
    "kpis": [
        {"label": "Inventory value (Dec 2025)", "value": inv_val[last[:7]], "fmt": "usd"},
        {"label": "Supplier OTIF (2 yrs)", "value": tot[0] / tot[1], "fmt": "pct"},
        {"label": "Purchase orders", "value": len(pos), "fmt": "int"},
        {"label": "SKU-sites out of stock", "value": stockouts, "fmt": "int"},
    ],
    "line": {"title": "Month-end inventory value (USD)", "labels": sorted(inv_val), "values": [round(inv_val[k]) for k in sorted(inv_val)]},
    "bar": {"title": "Lowest OTIF suppliers (%)", "labels": worst, "values": [round(sup_otif[s][0] / sup_otif[s][1] * 100, 1) for s in worst], "fmt": "pct1"},
    "donut": {"title": "Inventory value by warehouse", "labels": [whn[k] for k in sorted(wh_val, key=wh_val.get, reverse=True)], "values": [round(wh_val[k]) for k in sorted(wh_val, key=wh_val.get, reverse=True)]},
    "top": {"title": "OTIF by quarter (%)", "labels": [], "values": [], "fmt": "pct1"},
}
q = defaultdict(lambda: [0, 0])
for k, v in otif_m.items():
    y, m = int(k[:4]), int(k[5:])
    qq = f"{y} Q{(m - 1) // 3 + 1}"
    q[qq][0] += v[0]; q[qq][1] += v[1]
dash["supply"]["top"]["labels"] = sorted(q)
dash["supply"]["top"]["values"] = [round(q[k][0] / q[k][1] * 100, 1) for k in sorted(q)]

# ---------------------------------------------------------------- 6. CALL CENTER
r = random.Random(606)
agents = []
for i in range(1, 41):
    agents.append([f"A{i:03d}", f"{r.choice(FIRST)} {r.choice(LAST)}", r.choice(["Team Alpha", "Team Bravo", "Team Cedar", "Team Delta"]), r.choice(["Hyderabad", "Manila", "Kraków"]), (date(2019, 1, 1) + timedelta(days=r.randint(0, 2300))).isoformat()])
counts["cc_agents.csv"] = write("cc_agents.csv", ["AgentID", "AgentName", "Team", "Site", "StartDate"], agents)
skill = {a[0]: r.uniform(0.75, 1.25) for a in agents}
REASONS = [("Billing question", 0.27, 360), ("Technical issue", 0.24, 720), ("Order status", 0.18, 240), ("Cancellation", 0.09, 540), ("Product info", 0.12, 300), ("Complaint", 0.1, 660)]
calls = []
cstart = datetime(2025, 7, 1)
for i in range(1, 6501):
    d = cstart + timedelta(days=r.randint(0, 183))
    hour = int(min(21, max(8, r.gauss(13, 3))))
    dt = d.replace(hour=hour, minute=r.randint(0, 59), second=r.randint(0, 59))
    reason = r.choices(REASONS, [x[1] for x in REASONS])[0]
    ag = r.choice(agents)
    peak = 1.8 if hour in (11, 12, 13, 14) else 1.0
    mon = 1.4 if dt.weekday() == 0 else 1.0
    wait = int(abs(r.gauss(42, 34)) * peak * mon)
    ab = wait > 120 and r.random() < 0.5
    ch = r.choices(["Phone", "Chat", "Callback"], [0.68, 0.25, 0.07])[0]
    if ab:
        calls.append([f"CL{i:06d}", dt.isoformat(sep=" "), "", ch, reason[0], wait, "", "Yes", "", ""])
        continue
    aht = int(abs(r.gauss(reason[2], reason[2] * 0.35)) / skill[ag[0]])
    res = r.random() < (0.62 + 0.2 * (skill[ag[0]] - 0.75))
    csat = "" if r.random() < 0.45 else max(1, min(5, int(round(r.gauss(4.1 if res else 2.9, 0.8) - (0.6 if wait > 180 else 0)))))
    calls.append([f"CL{i:06d}", dt.isoformat(sep=" "), ag[0], ch, reason[0], wait, aht, "No", "Yes" if res else "No", csat])
calls.sort(key=lambda c: c[1])
counts["cc_calls.csv"] = write("cc_calls.csv", ["CallID", "CallStart", "AgentID", "Channel", "Reason", "WaitSeconds", "HandleSeconds", "Abandoned", "FirstContactResolved", "CSAT"], calls)
answered = [c for c in calls if c[7] == "No"]
sl = len([c for c in answered if c[5] <= 60]) / len(calls)
csats = [c[9] for c in answered if c[9] != ""]
by_hour = defaultdict(int); by_reason_aht = defaultdict(list); wk = defaultdict(lambda: [0, 0])
for c in calls:
    by_hour[int(c[1][11:13])] += 1
for c in answered:
    by_reason_aht[c[4]].append(c[6])
for c in calls:
    d = datetime.fromisoformat(c[1])
    k = f"{d.isocalendar()[0]}-W{d.isocalendar()[1]:02d}"
    wk[k][1] += 1
    if c[7] == "Yes":
        wk[k][0] += 1
dash["callcenter"] = {
    "kpis": [
        {"label": "Calls (Jul–Dec 2025)", "value": len(calls), "fmt": "int"},
        {"label": "Abandon rate", "value": 1 - len(answered) / len(calls), "fmt": "pct"},
        {"label": "Service level (≤60s)", "value": sl, "fmt": "pct"},
        {"label": "Avg CSAT (1–5)", "value": sum(csats) / len(csats), "fmt": "dec"},
    ],
    "line": {"title": "Weekly abandon rate (%)", "labels": sorted(wk), "values": [round(wk[k][0] / wk[k][1] * 100, 1) for k in sorted(wk)], "fmt": "pct1"},
    "bar": {"title": "Average handle time by reason (min)", "labels": sorted(by_reason_aht, key=lambda k: -sum(by_reason_aht[k]) / len(by_reason_aht[k])), "values": [round(sum(by_reason_aht[k]) / len(by_reason_aht[k]) / 60, 1) for k in sorted(by_reason_aht, key=lambda k: -sum(by_reason_aht[k]) / len(by_reason_aht[k]))], "fmt": "dec"},
    "donut": {"title": "Contacts by channel", "labels": ["Phone", "Chat", "Callback"], "values": [len([c for c in calls if c[3] == ch]) for ch in ("Phone", "Chat", "Callback")]},
    "top": {"title": "Calls by hour of day", "labels": [f"{h}:00" for h in sorted(by_hour)], "values": [by_hour[h] for h in sorted(by_hour)]},
}

# ---------------------------------------------------------------- 7. CAPSTONE (reuses sales tables)
r = random.Random(707)
returns = []
rid = 1
RR = ["Damaged in transit", "Wrong item", "Not as described", "Changed mind", "Defective", "Late delivery"]
for o in orders:
    p = 0.09 if o[7] == "Online" else 0.035
    cat = prod_by_key[o[5]][2]
    if cat == "Fashion":
        p *= 1.8
    if r.random() < p:
        rd = date.fromisoformat(o[3]) + timedelta(days=r.randint(2, 25))
        if rd > date(2025, 12, 31):
            continue
        q_ = r.randint(1, o[8])
        returns.append([f"RT{rid:05d}", o[0], o[1], rd.isoformat(), r.choices(RR, [0.15, 0.12, 0.2, 0.25, 0.18, 0.1])[0], q_, round(o[11] / o[8] * q_, 2)])
        rid += 1
counts["cap_returns.csv"] = write("cap_returns.csv", ["ReturnID", "OrderID", "OrderLine", "ReturnDate", "ReturnReason", "ReturnQty", "RefundAmount"], returns)
mkt = []
for y in (2023, 2024, 2025):
    for m in range(1, 13):
        for reg in list(REGIONS) + ["Online"]:
            for ch in ["Search Ads", "Social Ads", "Print & Outdoor", "Email & CRM"]:
                if reg == "Online" and ch == "Print & Outdoor":
                    continue
                base = {"Search Ads": 14000, "Social Ads": 11000, "Print & Outdoor": 8000, "Email & CRM": 2500}[ch]
                mkt.append([date(y, m, 1).isoformat(), reg, ch, round(base * seasonal(date(y, m, 1)) * r.uniform(0.75, 1.25) * (1.4 if reg == "Online" else 1), -2)])
counts["cap_marketing_spend.csv"] = write("cap_marketing_spend.csv", ["MonthStart", "Region", "Channel", "Spend"], mkt)
refund_y = defaultdict(float)
for rt in returns:
    refund_y[rt[3][:4]] += rt[6]
spend_y = defaultdict(float); spend_ch = defaultdict(float)
for mk in mkt:
    spend_y[mk[0][:4]] += mk[3]
    if mk[0].startswith("2025"):
        spend_ch[mk[2]] += mk[3]
net25 = by_year[2025] - refund_y["2025"]
rr = defaultdict(int)
for rt in returns:
    rr[rt[4]] += 1
reg_vs_t = {}
for reg in list(REGIONS) + ["Online"]:
    a = sum(v for (y, m, rg), v in act_m_reg.items() if y == 2025 and rg == reg)
    t = sum(t[2] for t in targets if t[0].startswith("2025") and t[1] == reg)
    reg_vs_t[reg] = round((a / t - 1) * 100, 1)
dash["capstone"] = {
    "kpis": [
        {"label": "Net sales 2025", "value": net25, "fmt": "inr"},
        {"label": "Return rate (value)", "value": refund_y["2025"] / by_year[2025], "fmt": "pct"},
        {"label": "Marketing ROI (sales ÷ spend)", "value": by_year[2025] / spend_y["2025"], "fmt": "x"},
        {"label": "Orders 2025", "value": len(ord_year[2025]), "fmt": "int"},
    ],
    "line": {"title": "Monthly gross sales (₹)", "labels": [k for k in sorted(by_month)], "values": [round(by_month[k]) for k in sorted(by_month)]},
    "bar": {"title": "2025 sales vs target by region (%)", "labels": list(reg_vs_t), "values": list(reg_vs_t.values()), "fmt": "pct1"},
    "donut": {"title": "2025 marketing spend by channel", "labels": sorted(spend_ch, key=spend_ch.get, reverse=True), "values": [round(spend_ch[k]) for k in sorted(spend_ch, key=spend_ch.get, reverse=True)]},
    "top": {"title": "Returns by reason (count)", "labels": sorted(rr, key=rr.get, reverse=True), "values": [rr[k] for k in sorted(rr, key=rr.get, reverse=True)]},
}

with open(os.path.join(ROOT, "assets", "data", "dashboards.json"), "w", encoding="utf-8") as f:
    json.dump(dash, f, ensure_ascii=False, separators=(",", ":"))
with open(os.path.join(ROOT, "tools", "data_counts.json"), "w") as f:
    json.dump(counts, f, indent=1)
for k, v in counts.items():
    print(f"{k:32s}{v:>7}")
