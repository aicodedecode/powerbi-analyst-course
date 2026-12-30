"""Render favicon.ico, apple-touch-icon.png (Pillow) and og-image.png (Playwright)."""
import os
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def icon(size, radius=True):
    s = size / 32
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(7 * s) if radius else 0, fill="#1f2430")
    for x, y, h, c in [(6, 17, 9, "#f2f3f6"), (13.5, 11, 15, "#f2f3f6"), (21, 5, 21, "#f2c811")]:
        d.rounded_rectangle([x * s, y * s, (x + 5) * s, (y + h) * s], radius=max(1, int(s)), fill=c)
    return im
icon(64).save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
icon(180, radius=False).save(os.path.join(ROOT, "assets", "img", "apple-touch-icon.png"))
from playwright.sync_api import sync_playwright
import base64
font = "data:font/woff2;base64," + base64.b64encode(open(os.path.join(ROOT, "assets", "fonts", "bricolage-latin.woff2"), "rb").read()).decode()
html = f"""<html><head><style>
@font-face{{font-family:B;src:url('{font}') format('woff2');font-weight:400 800}}
body{{margin:0;width:1200px;height:630px;background:#1f2430;color:#f2f3f6;font-family:system-ui,sans-serif;position:relative;overflow:hidden}}
.bar{{position:absolute;bottom:0;width:120px;border-radius:6px 6px 0 0}}
h1{{font-family:B;font-size:78px;line-height:1.02;margin:0;letter-spacing:-2px;font-weight:750;max-width:760px}}
.wrap{{position:absolute;left:80px;top:96px}}
p{{font-size:30px;color:#c9ced8;margin:28px 0 0;max-width:700px}}
.rule{{position:absolute;left:0;right:0;top:0;height:14px;background:#f2c811}}
.url{{position:absolute;left:80px;bottom:56px;font-size:24px;color:#f2c811;font-weight:600}}
</style></head><body><div class="rule"></div>
<div class="wrap"><h1>Power BI Analyst Course</h1><p>Beginner to job-ready: Power Query, DAX, modeling, Fabric, SQL, PL-300 mock exam and portfolio projects.</p></div>
<div class="bar" style="left:860px;height:200px;background:#f2f3f6;opacity:.9"></div>
<div class="bar" style="left:1000px;height:330px;background:#f2f3f6;opacity:.9"></div>
<div class="bar" style="left:1140px;height:470px;background:#f2c811"></div>
<div class="url">aicodedecode.github.io/powerbi-analyst-course</div></body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.set_content(html); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(ROOT, "assets", "img", "og-image.png")); b.close()
print("icons done")
