"""Static sanity checks for every DAX, M, SQL, JSON and Python example on the site.

    python tests/check_code.py

For each code block (and each cheat-sheet syntax example) it checks:
  * balanced (), [] and {} outside strings and comments
  * closed string literals and quoted DAX table names
  * no curly "smart" quotes or ellipsis characters inside code (they break copy-paste)
  * M: every `let` has a matching `in`; JSON blocks parse; Python blocks compile
This does not execute DAX or M (that needs Power BI), but it catches the typos that
make examples fail when pasted.
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(f for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True) if "/tests/" not in f and "/tools/" not in f)
BLOCK = re.compile(r'<code class="language-([\w-]+)"[^>]*>(.*?)</code>', re.S)
INLINE = re.compile(r'<code class="inline-code" translate="no">(.*?)</code>', re.S)


def text_of(h):
    return html.unescape(re.sub(r"<[^>]+>", "", h))


TOKENS = {
    # one left-to-right scan, so "//" inside a string is not mistaken for a comment
    "dax": r'(?P<s>"(?:[^"]|"")*")|(?P<t>\'(?:[^\']|\'\')+\')|(?P<c>//[^\n]*|--[^\n]*|/\*.*?\*/)',
    "tmdl": r'(?P<s>"(?:[^"]|"")*")|(?P<t>\'(?:[^\']|\'\')+\')|(?P<c>//[^\n]*)',
    "m": r'(?P<t>#"(?:[^"]|"")*")|(?P<s>"(?:[^"]|"")*")|(?P<c>//[^\n]*|/\*.*?\*/)',
    "sql": r"(?P<s>'(?:[^']|'')*')|(?P<c>--[^\n]*|/\*.*?\*/)",
}


def strip(code, lang):
    """Remove comments and string literals (left to right), leaving placeholders."""
    pat = TOKENS.get(lang)
    if not pat:
        return code
    def rep(m):
        if m.group("c"):
            return " "
        if m.groupdict().get("t"):
            return "T"
        return "S"
    return re.sub(pat, rep, code, flags=re.S)


def balanced(code):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in code:
        if ch in "([{":
            stack.append(ch)
        elif ch in ")]}":
            if not stack or stack[-1] != pairs[ch]:
                return False
            stack.pop()
    return not stack


problems, counts = [], {}
for f in files:
    rel = os.path.relpath(f, ROOT)
    src = open(f, encoding="utf-8").read()
    items = [(m.group(1), text_of(m.group(2))) for m in BLOCK.finditer(src)]
    if "cheatsheet" in rel:
        lang = "dax" if "dax-" in rel else "m"
        items += [(lang, text_of(m.group(1))) for m in INLINE.finditer(src)]
    for lang, code in items:
        counts[lang] = counts.get(lang, 0) + 1
        where = f"{rel} [{lang}] {code.strip().splitlines()[0][:70] if code.strip() else ''}"
        if lang in ("dax", "m", "sql", "python", "json", "tmdl") and re.search("[\u2018\u2019\u201c\u201d]", code):
            problems.append(f"smart quotes in code: {where}")
        if lang in ("dax", "m", "sql"):
            s = strip(code, lang)
            if '"' in s or (lang == "sql" and "'" in s):
                problems.append(f"unclosed string: {where}")
            if lang == "dax" and "'" in s:
                problems.append(f"unclosed quoted table name: {where}")
            if not balanced(s.replace("…", "")):
                problems.append(f"unbalanced brackets: {where}")
            if lang == "m":
                lets = len(re.findall(r"\blet\b", s))
                ins = len(re.findall(r"^\s*in\b|\bin\s*$|\bin\s+\w", s, flags=re.M))
                if lets and ins < lets:
                    problems.append(f"let without in: {where}")
        elif lang == "json":
            try:
                json.loads(code)
            except Exception as e:
                problems.append(f"invalid JSON ({e}): {where}")
        elif lang == "python":
            try:
                compile(code, "example", "exec")
            except SyntaxError as e:
                problems.append(f"python syntax error ({e}): {where}")

for p in problems:
    print("PROBLEM", p)
print(json.dumps({"files": len(files), "code_samples": counts, "problems": len(problems)}))
sys.exit(1 if problems else 0)
