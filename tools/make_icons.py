"""Render favicon.svg, favicon.ico, apple-touch-icon.png (Pillow) and og-image.png (Playwright).

Same family as the SQL course: a dark code-coloured tile (#172029) as the mark, here three rising bars with the
tallest in Power BI yellow; the share image uses the paper background, Fraunces and a dark code card.
"""
import base64, os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILE, BAR, YELLOW = "#172029", "#e8e3d7", "#f2c811"
BARS = [(6, 17, 9, BAR), (13.5, 11, 15, BAR), (21, 5, 21, YELLOW)]

def icon(size, radius=True):
    s = size / 32
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(7 * s) if radius else 0, fill=TILE)
    for x, y, h, c in BARS:
        d.rounded_rectangle([x * s, y * s, (x + 5) * s, (y + h) * s], radius=max(1, int(s)), fill=c)
    return im

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="{TILE}"/>'
       + "".join(f'<rect x="{x}" y="{y}" width="5" height="{h}" rx="1" fill="{c}"/>' for x, y, h, c in BARS) + "</svg>")
with open(os.path.join(ROOT, "assets", "img", "favicon.svg"), "w") as f:
    f.write(svg)
icon(64).save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
icon(180, radius=False).save(os.path.join(ROOT, "assets", "img", "apple-touch-icon.png"))

from playwright.sync_api import sync_playwright

def font(name):
    return "data:font/woff2;base64," + base64.b64encode(open(os.path.join(ROOT, "assets", "fonts", name), "rb").read()).decode()

html = f"""<html><head><style>
@font-face{{font-family:F;src:url('{font("fraunces-normal-latin.woff2")}') format('woff2');font-weight:500 700}}
@font-face{{font-family:S;src:url('{font("source-sans-3-normal-latin.woff2")}') format('woff2');font-weight:400 700}}
@font-face{{font-family:M;src:url('{font("jetbrains-mono-normal-latin.woff2")}') format('woff2');font-weight:400}}
body{{margin:0;width:1200px;height:630px;background:#f6f3ec;color:#1d232b;font-family:S,sans-serif;position:relative;overflow:hidden;
background-image:repeating-linear-gradient(0deg,transparent 0 31px,#e9e3d3 31px 32px),repeating-linear-gradient(90deg,transparent 0 31px,#e9e3d3 31px 32px)}}
.mark{{position:absolute;left:80px;top:80px;width:120px;height:120px;border-radius:26px;background:{TILE}}}
.mark i{{position:absolute;bottom:26px;width:20px;border-radius:4px;background:{BAR}}}
h1{{position:absolute;left:80px;top:236px;margin:0;font-family:F;font-weight:700;font-size:84px;line-height:1.05;letter-spacing:-1px}}
h1 span{{color:#0b5d57}}
p{{position:absolute;left:82px;top:462px;margin:0;font-size:30px;line-height:1.4;color:#3d4550;max-width:900px}}
.card{{position:absolute;right:80px;top:90px;white-space:nowrap;padding:28px 30px;border-radius:18px;background:{TILE};font-family:M;font-size:22px;line-height:1.9;color:#e8e3d7}}
.k{{color:#f2ae6b}} .f{{color:#7fd8cb}} .q{{color:#e3c3ff}}
</style></head><body>
<div class="mark"><i style="left:26px;height:34px"></i><i style="left:50px;height:54px"></i><i style="left:74px;height:78px;background:{YELLOW}"></i></div>
<div class="card"><span class="q">Total Sales</span> =<br>&nbsp;&nbsp;<span class="f">SUMX</span>(<br>&nbsp;&nbsp;&nbsp;&nbsp;Sales,<br>&nbsp;&nbsp;&nbsp;&nbsp;Sales[Qty] * Sales[Price]<br>&nbsp;&nbsp;)</div>
<h1>Power BI<br><span>Analyst Course</span></h1>
<p>Free course, beginner to job-ready. Power Query, DAX, modeling, Fabric, SQL, a PL-300 mock exam and portfolio projects.</p>
</body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.set_content(html); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(ROOT, "assets", "img", "og-image.png")); b.close()
print("icons done")
