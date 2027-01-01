"""Draws assets/contributions.svg from the public GitHub contribution calendar."""
import datetime as dt
import re
import sys
import urllib.request

USER = "yavnish3"
OUT = "assets/contributions.svg"
INK, LIME, CREAM = "#14121F", "#D2FF3C", "#FFF8E7"
LEVELS = ["#2D2A42", "#2F3CFF", "#FF86C8", "#FF6A3D", LIME]
BLACK = "font-family=\"'Arial Black','Segoe UI Black','Helvetica Neue',Arial,sans-serif\" font-weight=\"900\""
SANS = "font-family=\"'Helvetica Neue','Segoe UI',Arial,sans-serif\" font-weight=\"600\""

req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                             headers={"User-Agent": "profile-readme"})
page = urllib.request.urlopen(req, timeout=30).read().decode()
days = {}
for td in re.findall(r"<td[^>]*data-date[^>]*>", page):
    date = re.search(r'data-date="([^"]+)"', td)
    level = re.search(r'data-level="(\d)"', td)
    if date and level:
        days[dt.date.fromisoformat(date[1])] = int(level[1])
total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
if len(days) < 300 or not total:
    sys.exit("Contribution calendar not available, keeping the old image")

total = total[1]
active = sum(1 for v in days.values() if v)
first = min(days)
first -= dt.timedelta(days=(first.weekday() + 1) % 7)  # back to Sunday
cells, months, last_x = "", "", -99
for day, level in sorted(days.items()):
    n = (day - first).days
    x, y = 36 + n // 7 * 21.2, 152 + n % 7 * 21.2
    cells += f'<rect class="c" style="animation-delay:{n // 7 * .025:.2f}s" x="{x:.1f}" y="{y:.1f}" width="17" height="17" rx="5" fill="{LEVELS[level]}"/>'
    if day.day == 1 and x - last_x > 50 and x < 1130:
        months += f'<text x="{x:.1f}" y="136" font-size="19" fill="{CREAM}" {SANS}>{day:%b}</text>'
        last_x = x
legend = "".join(f'<rect x="{1016 + i * 23}" y="316" width="17" height="17" rx="5" fill="{c}"/>' for i, c in enumerate(LEVELS))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1192 356" role="img" aria-label="{total} contributions in the last year, {active} active days">
<style>.c{{animation:c .6s ease-out}}@keyframes c{{from{{opacity:.3}}to{{opacity:1}}}}@media (prefers-reduced-motion:reduce){{.c{{animation:none}}}}</style>
<rect width="1192" height="356" rx="28" fill="{INK}"/>
<text x="36" y="84" font-size="54" fill="{LIME}" {BLACK}>{total} contributions</text>
<text x="1156" y="80" text-anchor="end" font-size="26" fill="{CREAM}" {SANS}>pichhle 1 saal mein, {active} active din</text>
{months}{cells}
<text x="1004" y="331" text-anchor="end" font-size="19" fill="{CREAM}" {SANS}>kam</text>{legend}<text x="1136" y="331" font-size="19" fill="{CREAM}" {SANS}>full</text></svg>
'''
with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print(total, "contributions,", active, "active days")
