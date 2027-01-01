"""Rewrites the repo table in README.md, most recently updated first."""
import datetime as dt
import json
import os
import re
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

rows = ["| # | Repo | Language | Last update |", "|:-:|:--|:--|:--|"]
for i, r in enumerate(repos, 1):
    name = r["name"]
    date = dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))
    language = LANGUAGES.get(name) or r["language"] or "-"
    rows.append(f"| {i} | [**{NAMES.get(name, name)}**]({r['html_url']}) | {language} | {date:%b %Y} |")

block = f"{START}\n### Saare {len(repos)} repos, naya se purana\n\n" + "\n".join(rows) + f"\n{END}"
with open("README.md", encoding="utf-8") as f:
    text = f.read()
text, n = re.subn(re.escape(START) + ".*?" + re.escape(END), lambda _: block, text, flags=re.S)
if n != 1:
    raise SystemExit("Repo table markers not found in README.md")
with open("README.md", "w", encoding="utf-8") as f:
    f.write(text)
print(len(repos), "repos listed")
