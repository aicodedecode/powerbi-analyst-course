"""Validate every generated HTML file.

    VNU_JAR=/path/to/vnu.jar python tests/validate_html.py

1. If Java and the Nu HTML Checker (vnu.jar) are available, run it on every page (errors only).
2. Always: parse every page with html5lib in strict mode, and check for duplicate ids,
   images without alt text, links without text, and invalid internal #fragment targets.
Exit code 1 on any problem.
"""
import glob, json, os, re, shutil, subprocess, sys
import html5lib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(f for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True)
               if "/tests/" not in f and "/tools/" not in f and "/.git/" not in f)
problems = []

jar = os.environ.get("VNU_JAR", "/tmp/vnu.jar")
if shutil.which("java") and os.path.exists(jar):
    proc = subprocess.run(["java", "-jar", jar, "--errors-only", "--format", "json", *files], capture_output=True, text=True)
    msgs = json.loads(proc.stderr or proc.stdout or '{"messages": []}')["messages"]
    for m in msgs:
        problems.append(f"vnu: {os.path.relpath(m.get('url', '').replace('file:', ''), ROOT)}:{m.get('lastLine')} {m.get('message')}")
    print(f"Nu HTML Checker: {len(files)} files, {len(msgs)} errors")
else:
    print("Nu HTML Checker not available (needs java and vnu.jar); running parser checks only")

parser = html5lib.HTMLParser(strict=True, namespaceHTMLElements=False)
for f in files:
    rel = os.path.relpath(f, ROOT)
    src = open(f, encoding="utf-8").read()
    try:
        doc = parser.parse(src)
    except Exception as e:  # html5lib raises ParseError in strict mode
        problems.append(f"html5lib: {rel}: {e}")
        continue
    ids = re.findall(r'\sid="([^"]+)"', src)
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        problems.append(f"duplicate ids in {rel}: {sorted(dup)[:5]}")
    for img in doc.iter("img"):
        if img.get("alt") is None:
            problems.append(f"img without alt in {rel}")
    for a in doc.iter("a"):
        text = "".join(a.itertext()).strip()
        if not text and not a.get("aria-label"):
            problems.append(f"empty link in {rel}: {a.get('href')}")
        href = a.get("href") or ""
        if href.startswith("#") and len(href) > 1 and href[1:] not in ids:
            problems.append(f"broken fragment {href} in {rel}")

print(f"Parser checks: {len(files)} files")
for p in problems[:50]:
    print("PROBLEM", p)
print(json.dumps({"files": len(files), "problems": len(problems)}))
sys.exit(1 if problems else 0)
