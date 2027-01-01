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


# 8x8 pixel icons
ICONS = {
    "Python": ".####... ##.##... #####... ...###.. .####... ##...... ##....## .######.",  # snake
    "SQL": ".######. ######## .######. #......# ######## #......# ######## .######.",  # database
    "Jupyter Notebook": "......## ......## ...##.## ...##.## ...##.## ##.##.## ##.##.## ##.##.##",  # bar chart
    "Dart": ".######. .#....#. .#....#. .#....#. .#....#. .######. .##..##. .######.",  # phone
    "Java": "..#..#.. .#..#... ........ ######.. ######## ######.# ######## .####...",  # coffee
    "C++": "...##... .######. .##..##. ##....## ##....## .##..##. .######. ...##...",  # gear
}
CHEST = ".######. ######## #......# ######## ###..### ###..### ######## ########"
TURN = .7  # seconds the menu cursor stays on each stage


def pixel_box(x, y, w, h, c=6):
    """Rectangle with stepped, 8-bit style corners."""
    return (f"M{x + 2 * c} {y}h{w - 4 * c}v{c / 2:g}h{c}v{c / 2:g}h{c / 2:g}v{c / 2:g}h{c / 2:g}v{h - 3 * c}h-{c / 2:g}v{c / 2:g}h-{c / 2:g}v{c / 2:g}h-{c}v{c / 2:g}"
            f"h-{w - 4 * c}v-{c / 2:g}h-{c}v-{c / 2:g}h-{c / 2:g}v-{c / 2:g}h-{c / 2:g}v-{h - 3 * c}h{c / 2:g}v-{c / 2:g}h{c / 2:g}v-{c / 2:g}h{c}z")


def tile(i, title, language, date, stars, count):
    color = COLORS.get(language, "#FFF8E7")
    label = {"Jupyter Notebook": "Jupyter", "Dart": "Flutter"}.get(language, language)
    size = min(25, int(286 / (len(title) * .68)))
    title, label = html.escape(title), html.escape(label)
    icon = "".join(f"M{18 + x * 4} {16 + y * 4}h4v4h-4z" for y, row in enumerate(ICONS.get(language, CHEST).split())
                   for x, bit in enumerate(row) if bit == "#")
    loop = count * TURN  # every tile shares one loop, and its own slot in it
    on, off = (i - 1) / count * 100, i / count * 100
    rest = f"{max(0, on - .01):.2f}%" if i > 1 else ""
    idle = (lambda prop: f"0%,{rest}{{{prop}}}" if rest else "")
    tail = "" if i == count else f"{off + .01:.2f}%,"
    extra = f" · ★ {stars}" if stars >= 5 else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 88" role="img" aria-label="Stage {i}: {title}, {label}, {date}">
<style>.a{{animation-duration:{loop:.1f}s;animation-iteration-count:infinite}}.o{{opacity:0;animation-name:o}}.b{{animation-name:b}}.i{{animation:i 1s steps(2) infinite}}.k{{animation:k .35s steps(2) infinite}}
@keyframes o{{{idle("opacity:0")}{on:.2f}%,{off:.2f}%{{opacity:1}}{tail}100%{{opacity:0}}}}
@keyframes b{{{idle("transform:translateY(0)")}{on:.2f}%{{transform:translateY(0)}}{(on + off) / 2:.2f}%{{transform:translateY(-5px)}}{off:.2f}%,100%{{transform:translateY(0)}}}}
@keyframes i{{50%{{transform:translateY(-4px)}}}}@keyframes k{{50%{{opacity:.35}}}}
@media (prefers-reduced-motion:reduce){{.a,.i,.k{{animation:none}}}}</style>
<g class="a b"><path d="{pixel_box(3, 8, 374, 74)}" fill="{color}"/><path d="{pixel_box(5, 10, 58, 70)}" fill="{INK}"/>
<g class="i"><path d="{icon}" fill="{color}"/></g>
<text x="34" y="72" text-anchor="middle" font-size="17" fill="#FFF8E7" {BLACK}>{i:02d}</text>
<text x="76" y="42" font-size="{size}" fill="{INK}" {BLACK}>{title}</text>
<text x="76" y="67" font-size="18" fill="{INK}" {SANS}>{label} · {date}{extra}</text>
<g class="a o"><path d="{pixel_box(3, 8, 374, 74)}" fill="none" stroke="#fff" stroke-width="5"/><g class="k"><path d="M296 53h4v2h4v2h4v2h4v4h-4v2h-4v2h-4v2h-4z" fill="{INK}"/><text x="314" y="67" font-size="17" fill="{INK}" {BLACK}>PLAY</text></g></g></g></svg>
'''


tiles, kept = [], set()
for i, r in enumerate(repos, 1):
    name = r["name"]
    title = NAMES.get(name, name)
    language = LANGUAGES.get(name) or r["language"] or "Repo"
    date = f'{dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")):%b %Y}'
    svg = tile(i, title, language, date, r["stargazers_count"], len(repos))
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
block = f"{START}\n## Stage select: saare {len(repos)} repos\n\n{grid}\n{END}"
with open("README.md", encoding="utf-8") as f:
    text = f.read()
text, n = re.subn(re.escape(START) + ".*?" + re.escape(END), lambda _: block, text, flags=re.S)
if n != 1:
    raise SystemExit("Repo list markers not found in README.md")
with open("README.md", "w", encoding="utf-8") as f:
    f.write(text)
print(len(repos), "repos listed")
