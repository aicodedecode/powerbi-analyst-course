NL = chr(10)
RUP = chr(0x20B9)
WS = chr(0x25A1)
XK = chr(0x2715)
SIG = chr(0x2211)

T = 'style="fill:#323130" font-family="Segoe UI, Arial, sans-serif"'
M = 'style="fill:#605e5c" font-family="Segoe UI, Arial, sans-serif"'

def callout(x, y, n, leader=None):
    s = f'<circle cx="{x}" cy="{y}" r="8.5" fill="#f2c811"/>'
    if leader:
        s += f'<line x1="{leader[0]}" y1="{leader[1]}" x2="{leader[2]}" y2="{leader[3]}" stroke="#a19f9d" stroke-width="1.4"/>'
    s += f'<text x="{x}" y="{y+3}" text-anchor="middle" style="font-weight:700;fill:#201f1e" font-size="9" font-family="Segoe UI, Arial, sans-serif">{n}</text>'
    return s

def svg_shell():
    g = []
    g.append('<svg viewBox="0 0 720 430" role="img" aria-labelledby="pbi-shell-t pbi-shell-d" xmlns="http://www.w3.org/2000/svg">')
    g.append('<title id="pbi-shell-t">The Power BI Desktop window in Report view</title>')
    g.append('<desc id="pbi-shell-d">A recreation of the Power BI Desktop window: ribbon on top, formula bar below it, a canvas with a KPI card and a column chart, the Visualizations pane with build wells, the Data pane, the view switcher and the page tabs, each marked with a numbered callout.</desc>')
    g.append('<rect x="10" y="8" width="700" height="408" rx="8" fill="#ffffff" stroke="#c8c6c4" stroke-width="1.5"/>')
    g.append('<rect x="10" y="8" width="700" height="30" rx="8" fill="#f3f2f1"/><rect x="10" y="26" width="700" height="12" fill="#f3f2f1"/>')
    g.append('<line x1="10" y1="38" x2="710" y2="38" stroke="#d2d0ce"/>')
    g.append('<rect x="22" y="15" width="4" height="14" rx="1" fill="#c9a600"/><rect x="28" y="11" width="4" height="18" rx="1" fill="#f2c811"/><rect x="34" y="19" width="4" height="10" rx="1" fill="#c9a600"/>')
    g.append('<text x="46" y="27" font-size="10" style="font-weight:700;fill:#323130" font-family="Segoe UI, Arial, sans-serif">Power BI Desktop</text>')
    g.append(f'<text x="152" y="27" font-size="9" {M}>Sales overview.pbix</text>')
    g.append(f'<text x="664" y="26" font-size="9" {M}>_ {WS} {XK}</text>')
    tabs = [('File',24,False),('Home',56,True),('View',100,False),('Modeling',134,False),('Insert',194,False),('Optimise',240,False),('Help',300,False)]
    for name,x,act in tabs:
        w = 'font-weight:700' if act else ''
        g.append(f'<text x="{x}" y="53" font-size="9.5" style="{w};fill:#323130" font-family="Segoe UI, Arial, sans-serif">{name}</text>')
    g.append('<rect x="53" y="56" width="32" height="3" fill="#f2c811"/>')
    g.append('<line x1="10" y1="58" x2="710" y2="58" stroke="#d2d0ce"/>')
    g.append('<rect x="10" y="58" width="700" height="44" fill="#faf9f8"/>')
    g.append('<line x1="232" y1="64" x2="232" y2="96" stroke="#e1dfdd"/><line x1="392" y1="64" x2="392" y2="96" stroke="#e1dfdd"/><line x1="500" y1="64" x2="500" y2="96" stroke="#e1dfdd"/>')
    def btn(x, label, icon):
        return icon + f'<text x="{x}" y="96" font-size="7.5" text-anchor="middle" style="fill:#323130" font-family="Segoe UI, Arial, sans-serif">{label}</text>'
    g.append(btn(58,'Get data', '<ellipse cx="58" cy="68" rx="9" ry="3.2" fill="#f2c811" stroke="#c9a600"/><path d="M49 68 v10 c0 1.8 4 3.2 9 3.2 s9-1.4 9-3.2 v-10" fill="none" stroke="#c9a600" stroke-width="1.2"/><path d="M63 79 l4 4 l4-4 M67 79 v7" stroke="#c9a600" stroke-width="1.2" fill="none"/>'))
    g.append(btn(104,'Enter data','<rect x="96" y="66" width="16" height="14" fill="none" stroke="#8a8886" stroke-width="1.2"/><line x1="104" y1="66" x2="104" y2="80" stroke="#8a8886"/><line x1="96" y1="73" x2="112" y2="73" stroke="#8a8886"/>'))
    g.append(btn(160,'Transform data','<path d="M148 80 l10-10 M154 68 h6 v6" stroke="#8a8886" stroke-width="1.2" fill="none"/><rect x="160" y="76" width="8" height="5" fill="#8a8886"/>'))
    g.append(btn(208,'Refresh','<path d="M200 74 a8 8 0 1 1 3 6.5 M203 66 v8 h-8" stroke="#8a8886" stroke-width="1.2" fill="none"/>'))
    g.append(btn(248,'New visual','<rect x="240" y="66" width="16" height="14" fill="none" stroke="#8a8886" stroke-width="1.2"/><rect x="243" y="73" width="3" height="5" fill="#118dff"/><rect x="248" y="70" width="3" height="8" fill="#118dff"/><rect x="253" y="75" width="3" height="3" fill="#118dff"/>'))
    g.append(btn(306,'New measure','<rect x="296" y="66" width="20" height="14" rx="2" fill="none" stroke="#8a8886" stroke-width="1.2"/><text x="306" y="77" font-size="9" text-anchor="middle" style="font-weight:700;fill:#8a8886" font-family="Segoe UI, Arial, sans-serif">fx</text>'))
    g.append(btn(358,'Text box','<rect x="348" y="66" width="18" height="14" fill="none" stroke="#8a8886" stroke-width="1.2"/><line x1="351" y1="71" x2="363" y2="71" stroke="#8a8886"/><line x1="351" y1="75" x2="363" y2="75" stroke="#8a8886"/>'))
    g.append(btn(420,'Slicer','<path d="M412 66 h16 l-6 8 v7 l-4 -3 v-4 z" fill="none" stroke="#8a8886" stroke-width="1.2"/>'))
    g.append(btn(476,'New card','<rect x="468" y="66" width="16" height="14" rx="2" fill="none" stroke="#8a8886" stroke-width="1.2"/><text x="476" y="77" font-size="8" text-anchor="middle" style="font-weight:700;fill:#118dff" font-family="Segoe UI, Arial, sans-serif">42</text>'))
    g.append('<rect x="604" y="64" width="76" height="18" rx="3" fill="#f2c811"/>')
    g.append('<text x="642" y="77" font-size="9" text-anchor="middle" style="font-weight:700;fill:#201f1e" font-family="Segoe UI, Arial, sans-serif">Publish</text>')
    g.append('<rect x="10" y="102" width="700" height="24" fill="#faf9f8"/><line x1="10" y1="126" x2="710" y2="126" stroke="#d2d0ce"/>')
    g.append('<rect x="16" y="107" width="24" height="14" rx="2" fill="none" stroke="#8a8886"/><text x="28" y="117" font-size="8" text-anchor="middle" style="font-weight:700;fill:#605e5c" font-family="Segoe UI, Arial, sans-serif">fx</text>')
    g.append(f'<text x="48" y="117" font-size="9" {T}>Total Sales = SUMX(Sales[Quantity] * Sales[Unit Price])</text>')
    g.append('<rect x="10" y="126" width="460" height="226" fill="#f5f4f2"/>')
    g.append('<rect x="26" y="140" width="424" height="198" fill="#ffffff" stroke="#d2d0ce"/>')
    g.append('<rect x="40" y="154" width="112" height="56" fill="#ffffff" stroke="#e1dfdd"/>')
    g.append(f'<text x="50" y="172" font-size="7.5" {M}>Total Sales</text>')
    g.append(f'<text x="50" y="194" font-size="13" style="font-weight:700;fill:#323130" font-family="Segoe UI, Arial, sans-serif">{RUP}2.41 Cr</text>')
    g.append('<rect x="164" y="154" width="272" height="168" fill="#ffffff" stroke="#e1dfdd"/>')
    g.append('<text x="174" y="168" font-size="8.5" style="font-weight:700;fill:#323130" font-family="Segoe UI, Arial, sans-serif">Sales by category</text>')
    bars = [('Phones',96),('TVs',120),('Audio',64),('Games',132),('Cameras',44),('Misc',76)]
    bx = 186
    for name,h in bars:
        g.append(f'<rect x="{bx}" y="{300-h}" width="24" height="{h}" fill="#118dff"/>')
        g.append(f'<text x="{bx+12}" y="312" font-size="6.5" text-anchor="middle" {M}>{name}</text>')
        bx += 40
    g.append('<line x1="176" y1="300" x2="424" y2="300" stroke="#8a8886"/>')
    g.append('<line x1="470" y1="126" x2="470" y2="352" stroke="#d2d0ce"/>')
    g.append('<line x1="578" y1="126" x2="578" y2="352" stroke="#d2d0ce"/>')
    g.append('<line x1="676" y1="126" x2="676" y2="352" stroke="#d2d0ce"/>')
    g.append('<text x="476" y="141" font-size="9" style="font-weight:700;fill:#323130" font-family="Segoe UI, Arial, sans-serif">Visualizations</text>')
    icons_x = 476
    g.append(f'<rect x="{icons_x}" y="148" width="14" height="14" fill="#fff" stroke="#f2c811" stroke-width="2"/>')
    g.append(f'<rect x="{icons_x+3}" y="156" width="2.5" height="4" fill="#323130"/><rect x="{icons_x+7}" y="153" width="2.5" height="7" fill="#323130"/><rect x="{icons_x+10.5}" y="158" width="2.5" height="2.5" fill="#323130"/>')
    for i in range(5):
        x = icons_x + 17*(i+1)
        g.append(f'<rect x="{x}" y="148" width="14" height="14" fill="#fff" stroke="#8a8886"/>')
        g.append(f'<rect x="{x+3}" y="153" width="8" height="6" fill="none" stroke="#8a8886" stroke-width="1"/>')
    g.append('<text x="476" y="176" font-size="8" style="font-weight:700;fill:#323130" font-family="Segoe UI, Arial, sans-serif">Build</text>')
    g.append(f'<text x="506" y="176" font-size="8" {M}>Format</text>')
    g.append(f'<text x="540" y="176" font-size="8" {M}>Analytics</text>')
    g.append('<rect x="474" y="179" width="26" height="2" fill="#f2c811"/>')
    g.append(f'<text x="476" y="194" font-size="7" {M}>Y-axis</text>')
    g.append('<rect x="474" y="198" width="98" height="16" rx="3" fill="#fff" stroke="#8a8886"/>')
    g.append(f'<text x="480" y="209" font-size="7.5" {T}>Sales Amount</text>')
    g.append(f'<text x="476" y="228" font-size="7" {M}>X-axis</text>')
    g.append('<rect x="474" y="232" width="98" height="16" rx="3" fill="#fff" stroke="#8a8886"/>')
    g.append(f'<text x="480" y="243" font-size="7.5" {T}>Category</text>')
    g.append('<text x="584" y="141" font-size="9" style="font-weight:700;fill:#323130" font-family="Segoe UI, Arial, sans-serif">Data</text>')
    rows = [('Sales',True,False),('SalesAmount',False,True),('Quantity',False,True),('UnitPrice',False,True),('Date',False,False),('Product',True,False),('Store',True,False),('Calendar',True,False)]
    ry = 158
    for name,bold,agg in rows:
        indent = 584 if bold else 598
        if not bold:
            g.append(f'<rect x="{indent-11}" y="{ry-6}" width="6" height="6" fill="none" stroke="#8a8886"/>')
        w = 'font-weight:700' if bold else ''
        g.append(f'<text x="{indent}" y="{ry}" font-size="8" style="{w};fill:#323130" font-family="Segoe UI, Arial, sans-serif">{name}</text>')
        if agg:
            g.append(f'<text x="{indent+66}" y="{ry}" font-size="8" style="fill:#8a8886" font-family="Segoe UI, Arial, sans-serif">{SIG}</text>')
        ry += 13
    g.append('<text x="680" y="141" font-size="7" style="font-weight:700;fill:#323130" font-family="Segoe UI, Arial, sans-serif">Filters</text>')
    g.append('<rect x="680" y="148" width="26" height="12" fill="#fff" stroke="#8a8886"/><rect x="680" y="166" width="26" height="12" fill="#fff" stroke="#8a8886"/>')
    g.append('<rect x="10" y="352" width="700" height="64" fill="#faf9f8"/><line x1="10" y1="352" x2="710" y2="352" stroke="#d2d0ce"/>')
    g.append('<rect x="20" y="360" width="26" height="26" fill="#e1dfdd"/>')
    g.append('<rect x="25" y="370" width="3" height="10" fill="#323130"/><rect x="30" y="365" width="3" height="15" fill="#323130"/><rect x="35" y="367" width="3" height="13" fill="#323130"/>')
    g.append(f'<text x="33" y="398" font-size="6" text-anchor="middle" {M}>Report</text>')
    g.append('<rect x="52" y="360" width="26" height="26" fill="none" stroke="#d2d0ce"/>')
    g.append('<rect x="57" y="365" width="16" height="16" fill="none" stroke="#605e5c"/><line x1="57" y1="370" x2="73" y2="370" stroke="#605e5c"/><line x1="57" y1="375" x2="73" y2="375" stroke="#605e5c"/>')
    g.append(f'<text x="65" y="398" font-size="6" text-anchor="middle" {M}>Table</text>')
    g.append('<rect x="84" y="360" width="26" height="26" fill="none" stroke="#d2d0ce"/>')
    g.append('<rect x="89" y="365" width="8" height="6" fill="none" stroke="#605e5c"/><rect x="99" y="373" width="8" height="6" fill="none" stroke="#605e5c"/><line x1="97" y1="368" x2="99" y2="376" stroke="#605e5c"/>')
    g.append(f'<text x="97" y="398" font-size="6" text-anchor="middle" {M}>Model</text>')
    g.append('<rect x="300" y="358" width="54" height="22" fill="#ffffff" stroke="#d2d0ce"/>')
    g.append('<rect x="300" y="377" width="54" height="3" fill="#f2c811"/>')
    g.append(f'<text x="327" y="372" font-size="8" text-anchor="middle" {T}>Page 1</text>')
    g.append(f'<text x="378" y="372" font-size="8" {M}>Page 2</text>')
    g.append(f'<text x="416" y="373" font-size="10" {M}>+</text>')
    g.append(callout(596,48,1,(588,53,560,70)))
    g.append(callout(392,114,2,(383,114,346,114)))
    g.append(callout(40,322,3,None))
    g.append(callout(526,120,4,(526,128,508,136)))
    g.append(callout(546,254,5,(540,246,524,241)))
    g.append(callout(664,120,6,(660,128,646,136)))
    g.append(callout(18,348,7,(24,354,32,360)))
    g.append(callout(292,346,8,(298,352,306,364)))
    g.append('</svg>')
    return NL.join(g)

def svg_csv():
    g = []
    g.append('<svg viewBox="0 0 720 400" role="img" aria-labelledby="pbi-csv-t pbi-csv-d" xmlns="http://www.w3.org/2000/svg">')
    g.append('<title id="pbi-csv-t">Get data and the Text/CSV preview</title>')
    g.append('<desc id="pbi-csv-d">The Home ribbon with Get data highlighted, and the Text/CSV preview dialog for sales_orders.csv with file origin, delimiter and data type detection dropdowns, a preview grid, and Transform Data and Load buttons, each marked with a numbered callout.</desc>')
    g.append('<rect x="10" y="8" width="700" height="384" rx="8" fill="#f5f4f2" stroke="#c8c6c4" stroke-width="1.5"/>')
    g.append('<rect x="10" y="8" width="700" height="30" rx="8" fill="#f3f2f1"/><rect x="10" y="26" width="700" height="12" fill="#f3f2f1"/>')
    g.append('<line x1="10" y1="38" x2="710" y2="38" stroke="#d2d0ce"/>')
    g.append('<rect x="22" y="15" width="4" height="14" rx="1" fill="#c9a600"/><rect x="28" y="11" width="4" height="18" rx="1" fill="#f2c811"/><rect x="34" y="19" width="4" height="10" rx="1" fill="#c9a600"/>')
    g.append('<text x="46" y="27" font-size="10" style="font-weight:700;fill:#323130" font-family="Segoe UI, Arial, sans-serif">Power BI Desktop</text>')
    g.append(f'<text x="152" y="27" font-size="9" {M}>Sales overview.pbix</text>')
    g.append(f'<text x="664" y="26" font-size="9" {M}>_ {WS} {XK}</text>')
    for name,x,act in [('File',24,False),('Home',56,True),('View',100,False),('Modeling',134,False),('Insert',194,False),('Optimise',240,False),('Help',300,False)]:
        w='font-weight:700' if act else ''
        g.append(f'<text x="{x}" y="53" font-size="9.5" style="{w};fill:#323130" font-family="Segoe UI, Arial, sans-serif">{name}</text>')
    g.append('<rect x="53" y="56" width="32" height="3" fill="#f2c811"/>')
    g.append('<line x1="10" y1="58" x2="710" y2="58" stroke="#d2d0ce"/>')
    g.append('<rect x="10" y="58" width="700" height="44" fill="#faf9f8"/>')
    g.append('<rect x="28" y="62" width="64" height="36" rx="3" fill="#fdf3c4" stroke="#c9a600" stroke-width="1.5"/>')
    g.append('<ellipse cx="46" cy="72" rx="8" ry="3" fill="#f2c811" stroke="#c9a600"/><path d="M38 72 v8 c0 1.6 3.6 3 8 3 s8-1.4 8-3 v-8" fill="none" stroke="#c9a600" stroke-width="1.2"/><path d="M42 80 l4 4 l4-4 M46 80 v6" stroke="#c9a600" stroke-width="1.2" fill="none"/>')
    g.append('<text x="76" y="82" font-size="7.5" style="fill:#323130" font-family="Segoe UI, Arial, sans-serif">Get</text><text x="76" y="91" font-size="7.5" style="fill:#323130" font-family="Segoe UI, Arial, sans-serif">data</text>')
    for label,x in [('Enter data',110),('Transform data',160),('Refresh',208)]:
        g.append(f'<rect x="{x-6}" y="66" width="14" height="12" fill="none" stroke="#b3b0ad" stroke-width="1"/>')
        g.append(f'<text x="{x}" y="96" font-size="7.5" text-anchor="middle" style="fill:#8a8886" font-family="Segoe UI, Arial, sans-serif">{label}</text>')
    g.append('<rect x="116" y="72" width="500" height="290" fill="#000000" opacity="0.10"/>')
    g.append('<rect x="110" y="66" width="500" height="290" fill="#ffffff" stroke="#8a8886" stroke-width="1.5"/>')
    g.append('<rect x="110" y="66" width="500" height="26" fill="#f3f2f1"/>')
    g.append(f'<text x="122" y="83" font-size="10" {T}>sales_orders.csv</text>')
    g.append(f'<text x="592" y="83" font-size="10" {M}>{XK}</text>')
    def dd(x,y,label,value):
        s = f'<text x="{x}" y="{y}" font-size="8" {M}>{label}</text>'
        s += f'<rect x="{x}" y="{y+6}" width="210" height="22" fill="#fff" stroke="#8a8886"/>'
        s += f'<text x="{x+8}" y="{y+21}" font-size="8.5" {T}>{value}</text>'
        s += f'<path d="M{x+196} {y+15} l4 5 l4-5" fill="none" stroke="#605e5c" stroke-width="1.2"/>'
        return s
    g.append(dd(126,102,'File Origin','65001: Unicode (UTF-8)'))
    g.append(dd(126,144,'Delimiter','Comma'))
    g.append(dd(126,186,'Data Type Detection','Based on first 200 rows'))
    cols = [('Date',56),('Store',46),('Product',62),('Qty',28),('Price',40)]
    gx, gy = 356, 100
    g.append(f'<rect x="{gx}" y="{gy}" width="234" height="164" fill="#fff" stroke="#8a8886"/>')
    hx = gx
    for name,w in cols:
        g.append(f'<rect x="{hx}" y="{gy}" width="{w}" height="20" fill="#e1dfdd" stroke="#c8c6c4"/>')
        g.append(f'<text x="{hx+5}" y="{gy+13}" font-size="7.5" style="font-weight:700;fill:#323130" font-family="Segoe UI, Arial, sans-serif">{name}</text>')
        hx += w
    rows = [['2026-12-01','N-101','Desk lamp','4','899'],['2026-12-01','N-104','Office chair','2','4,500'],['2026-12-02','N-101','Monitor arm','1','2,150'],['2026-12-02','N-102','Desk lamp','6','899'],['2026-12-03','N-103','Cable kit','10','349']]
    ry = gy + 20
    for r in rows:
        hx = gx
        for (name,w),val in zip(cols,r):
            g.append(f'<rect x="{hx}" y="{ry}" width="{w}" height="20" fill="#ffffff" stroke="#e1dfdd"/>')
            g.append(f'<text x="{hx+5}" y="{ry+13}" font-size="7.5" style="fill:#323130" font-family="Segoe UI, Arial, sans-serif">{val}</text>')
            hx += w
        ry += 20
    g.append('<rect x="380" y="306" width="106" height="24" rx="3" fill="#fff" stroke="#8a8886"/>')
    g.append(f'<text x="433" y="322" font-size="9" text-anchor="middle" {T}>Transform Data</text>')
    g.append('<rect x="498" y="306" width="70" height="24" rx="3" fill="#f2c811"/>')
    g.append('<text x="533" y="322" font-size="9" text-anchor="middle" style="font-weight:700;fill:#201f1e" font-family="Segoe UI, Arial, sans-serif">Load</text>')
    g.append('<circle cx="24" cy="108" r="8.5" fill="#f2c811"/><line x1="26" y1="100" x2="34" y2="92" stroke="#a19f9d" stroke-width="1.4"/><text x="24" y="111" style="font-weight:700;fill:#201f1e" font-size="9" font-family="Segoe UI, Arial, sans-serif">1</text>')
    g.append(callout(104,115,2,(113,115,122,115)))
    g.append(callout(104,157,3,(113,157,122,157)))
    g.append(callout(104,199,4,(113,199,122,199)))
    g.append(callout(360,318,5,(369,318,377,318)))
    g.append(callout(584,318,6,(576,318,571,318)))
    g.append('</svg>')
    return NL.join(g)

open('/tmp/built-shell.svg', 'w', encoding='utf-8').write(svg_shell())
open('/tmp/built-csv.svg', 'w', encoding='utf-8').write(svg_csv())

shell = open('/tmp/built-shell.svg', encoding='utf-8').read()
csv = open('/tmp/built-csv.svg', encoding='utf-8').read()

def fig(svg, caption):
    return '<figure class="diagram" tabindex="0">' + NL + svg + NL + '<figcaption>' + caption + '</figcaption>' + NL + '</figure>' + NL

jobs = [
    ('course/02-powerbi-basics/interface-tour.html',
     '<h2 id="the-views">The views</h2>',
     fig(shell, 'The Power BI Desktop window in Report view: 1 ribbon, 2 formula bar, 3 canvas, 4 Visualizations pane, 5 build wells, 6 Data pane, 7 the view switcher (Report, Table, Model), 8 page tabs.')),
    ('course/02-powerbi-basics/first-report.html',
     '<h2 id="step-1-your-first-measure">',
     fig(shell, 'The window every step below happens in: the build wells (5) take the fields, the canvas (3) takes the visual.')),
    ('course/02-powerbi-basics/get-data.html',
     '<h2 id="what-power-bi-did-automatically">',
     fig(csv, 'Get data and the Text/CSV preview: 1 Get data on the Home ribbon, 2 file origin, 3 delimiter, 4 data type detection, 5 Transform Data, 6 Load.')),
]
for path, anchor, block in jobs:
    s = open(path, encoding='utf-8').read()
    token = 'pbi-csv-t' if 'get-data' in path else 'pbi-shell-t'
    assert token not in s, path + ': already patched'
    assert anchor in s, path + ': anchor missing'
    s = s.replace(anchor, block + anchor, 1)
    open(path, 'w', encoding='utf-8').write(s)
    print('patched', path)
print('OK')
