"""Draws a tile per public repo and lists them in README.md, most recently updated first."""
import datetime as dt
import hashlib
import html
import json
import os
import pathlib
import re
import urllib.request

USER = "yavnish3"
START, END = "<!-- repos:start -->", "<!-- repos:end -->"
NAMES = {
    "Walmart_Sales_Analysis": "Walmart Sales",
    "Black-Friday-Data-Analysis-": "Black Friday Sales",
    "IPL-Data-Analysis-using-SQL": "IPL Data Analysis",
    "Zomato-dataset-Analysis": "Zomato Dataset",
    "Flight-Prediction-Data-Analysis": "Flight Prediction",
    "Advanced-House-Price-Prediction": "House Price Prediction",
    "Social-Media-App": "Social Media App",
    "E-commerce-app": "E-commerce App",
    "QR-Bar-Scanner": "QR Bar Scanner",
    "My_School_App": "School App",
    "bike_rent_app": "Bike Rent App",
    "flutter_chat": "Flutter Chat",
    "shop_app": "Shop App",
    "meals_app": "Meals App",
    "great_places": "Great Places",
    "wall_decore": "Wall Decore",
}
# GitHub detects no language for these
LANGUAGES = {"Walmart_Sales_Analysis": "SQL", "IPL-Data-Analysis-using-SQL": "SQL"}

headers = {"User-Agent": "profile-readme"}
if os.environ.get("GITHUB_TOKEN"):
    headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
req = urllib.request.Request(
    f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner", headers=headers)
repos = [r for r in json.load(urllib.request.urlopen(req, timeout=30))
         if r["name"] != USER and not r["private"] and not r["fork"]]
repos.sort(key=lambda r: r["pushed_at"], reverse=True)

INK = "#14121F"
COLORS = {"Python": "#FF86C8", "SQL": "#D2FF3C", "Jupyter Notebook": "#FF6A3D",
          "Dart": "#FFE08A", "Java": "#9DB2FF", "C++": "#7FE7C4"}
BLACK = "font-family=\"'Arial Black','Segoe UI Black','Helvetica Neue',Arial,sans-serif\" font-weight=\"900\""
SANS = "font-family=\"'Helvetica Neue','Segoe UI',Arial,sans-serif\" font-weight=\"700\""
folder = pathlib.Path("assets/repos")
folder.mkdir(parents=True, exist_ok=True)


def tile(i, title, language, date):
    color = COLORS.get(language, "#FFF8E7")
    label = {"Jupyter Notebook": "Jupyter", "Dart": "Flutter"}.get(language, language)
    size = min(25, int(286 / (len(title) * .68)))
    title, label = html.escape(title), html.escape(label)
    delay = (i - 1) * .14  # staggered, so a wave runs through the grid
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 84" role="img" aria-label="{title}, {label}, {date}">
<style>.b{{animation:b 5s ease-in-out {delay:.2f}s infinite}}.s{{animation:s 5s ease-in-out {delay:.2f}s infinite}}
@keyframes b{{0%,24%,100%{{transform:translateY(0)}}12%{{transform:translateY(-5px)}}}}
@keyframes s{{0%{{transform:translateX(0)}}30%,100%{{transform:translateX(560px)}}}}
@media (prefers-reduced-motion:reduce){{.b,.s{{animation:none}}}}</style>
<clipPath id="c"><rect x="5" y="9" width="370" height="68" rx="18"/></clipPath>
<g class="b"><rect x="3" y="7" width="374" height="72" rx="20" fill="{color}"/><g clip-path="url(#c)"><rect x="5" y="9" width="370" height="68" fill="{color}"/><rect x="5" y="9" width="58" height="68" fill="{INK}"/>
<path class="s" d="M-90 77l30-68h44l-30 68z" fill="#fff" opacity=".45"/></g>
<text x="34" y="51" text-anchor="middle" font-size="22" fill="{color}" {BLACK}>{i:02d}</text>
<text x="76" y="40" font-size="{size}" fill="{INK}" {BLACK}>{title}</text>
<text x="76" y="65" font-size="18" fill="{INK}" {SANS}>{label} · {date}</text></g></svg>
'''


tiles, kept = [], set()
for i, r in enumerate(repos, 1):
    name = r["name"]
    title = NAMES.get(name, name)
    language = LANGUAGES.get(name) or r["language"] or "Repo"
    date = f'{dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")):%b %Y}'
    svg = tile(i, title, language, date)
    # New file name whenever the image changes: GitHub caches images by path and ignores query strings
    file = f"{name}-{hashlib.sha1(svg.encode()).hexdigest()[:8]}.svg"
    (folder / file).write_text(svg, encoding="utf-8")
    kept.add(file)
    tiles.append(f'<a href="{r["html_url"]}"><img src="assets/repos/{file}" width="32%" '
                 f'alt="{html.escape(title)}, {html.escape(language)}, {date}"></a>')
# GitHub serves the previous README for a minute or so, so keep the images it points to until the next run
with open("README.md", encoding="utf-8") as f:
    kept |= set(re.findall(r'assets/repos/([^"?]+\.svg)', f.read()))
for old in folder.glob("*.svg"):
    if old.name not in kept:
        old.unlink()

grid = "\n".join(" ".join(tiles[i:i + 3]) for i in range(0, len(tiles), 3))
block = f"{START}\n## Saare {len(repos)} repos, naya se purana\n\n{grid}\n{END}"
with open("README.md", encoding="utf-8") as f:
    text = f.read()
text, n = re.subn(re.escape(START) + ".*?" + re.escape(END), lambda _: block, text, flags=re.S)
if n != 1:
    raise SystemExit("Repo list markers not found in README.md")
with open("README.md", "w", encoding="utf-8") as f:
    f.write(text)
print(len(repos), "repos listed")
