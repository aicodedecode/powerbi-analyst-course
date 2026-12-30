import glob, re

old = 'if(t!=="dark"&&t!=="light"){t=window.matchMedia&&window.matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";}d.setAttribute("data-theme",t);}catch(e){d.setAttribute("data-theme","light");}'
new = 'if(t!=="dark"&&t!=="light"){t=window.matchMedia&&window.matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";}d.setAttribute("data-theme",t);}catch(e){d.setAttribute("data-theme","dark");}'

html_changed = 0
for p in glob.glob('**/*.html', recursive=True):
    if p.startswith(('tests/', 'tools/')):
        continue
    s = open(p, encoding='utf-8').read()
    if old in s:
        open(p, 'w', encoding='utf-8').write(s.replace(old, new))
        html_changed += 1
print('html patched:', html_changed)

css = open('assets/css/site.css', encoding='utf-8').read()
css, n_small = re.subn(r'font-size:\s*0\.7(?:[0258])?rem\b', 'font-size:0.8rem', css)
css, n_ink = re.subn(r'(--accent-ink:\s*)#6e5300', r'\g<1>#5e4700', css)
open('assets/css/site.css', 'w', encoding='utf-8').write(css)
print('font sizes bumped:', n_small)
print('accent-ink swapped:', n_ink)
assert html_changed == 125, 'expected 125 pages patched'
assert n_ink == 1, 'expected one accent-ink swap'
print('OK')
