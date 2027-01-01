"""Draws a tile per public repo and lists them in README.md, most recently updated first."""
import datetime as dt
import html
import json
import os
import pathlib
import re
import textwrap
import urllib.request

USER = "yavnish3"
START, END = "<!-- repos:start -->", "<!-- repos:end -->"
NAMES = {
    "Walmart_Sales_Analysis": "Walmart Sales Analysis",
    "Black-Friday-Data-Analysis-": "Black Friday Data Analysis",
    "IPL-Data-Analysis-using-SQL": "IPL Data Analysis",
    "Zomato-dataset-Analysis": "Zomato Dataset Analysis",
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
          "Dart": "#FFF8E7", "Java": "#9DB2FF", "C++": "#FFD23C"}
BLACK = "font-family=\"'Arial Black','Segoe UI Black','Helvetica Neue',Arial,sans-serif\" font-weight=\"900\""
SANS = "font-family=\"'Helvetica Neue','Segoe UI',Arial,sans-serif\" font-weight=\"700\""
folder = pathlib.Path("assets/repos")
folder.mkdir(parents=True, exist_ok=True)


def tile(i, title, language, date):
    color = COLORS.get(language, "#FFF8E7")
    label = {"Jupyter Notebook": "Jupyter", "Dart": "Flutter"}.get(language, language)
    lines = textwrap.wrap(title, 16)[:2]
    size = min(34, int(324 / (max(map(len, lines)) * .68)))
    text = "".join(f'<text x="26" y="{96 + n * 38}" font-size="{size}" fill="{INK}" {BLACK}>{html.escape(line)}</text>'
                   for n, line in enumerate(lines))
    w = len(label) * 13 + 34
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 216" role="img" aria-label="{html.escape(title)}, {html.escape(label)}, {date}">
<rect x="4" y="4" width="372" height="208" rx="24" fill="{color}" stroke="{INK}" stroke-width="6"/>
<text x="26" y="46" font-size="22" fill="{INK}" {BLACK}>{i:02d}</text>
<text x="354" y="46" text-anchor="end" font-size="22" fill="{INK}" {SANS}>{date}</text>
{text}
<rect x="26" y="154" width="{w}" height="40" rx="20" fill="{INK}"/><text x="{26 + w / 2}" y="181" text-anchor="middle" font-size="21" fill="{color}" {SANS}>{html.escape(label)}</text></svg>
'''


tiles, kept = [], set()
for i, r in enumerate(repos, 1):
    name = r["name"]
    title = NAMES.get(name, name)
    language = LANGUAGES.get(name) or r["language"] or "Repo"
    date = f'{dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")):%b %Y}'
    (folder / f"{name}.svg").write_text(tile(i, title, language, date), encoding="utf-8")
    kept.add(f"{name}.svg")
    tiles.append(f'<a href="{r["html_url"]}"><img src="assets/repos/{name}.svg" width="32%" '
                 f'alt="{html.escape(title)}, {html.escape(language)}, {date}"></a>')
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
