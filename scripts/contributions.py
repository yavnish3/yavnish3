"""Draws assets/game.svg: the public contribution calendar as a looping arcade shooter.

Every active day is a monster that needs as many bullets as its level (1 to 4).
The ship clears them in date order and the score adds up that day's real contributions.
Then the final boss, Manual Excel, falls to SQL and Python.
"""
import datetime as dt
import random
import re
import sys
import urllib.request

USER = "yavnish3"
OUT = "assets/game.svg"
INK, LIME, CREAM, PINK = "#14121F", "#D2FF3C", "#FFF8E7", "#FF86C8"
EMPTY = "#2D2A42"
LEVELS = [EMPTY, "#5B6BFF", PINK, "#FF6A3D", LIME]
BLACK = "font-family=\"'Arial Black','Segoe UI Black','Helvetica Neue',Arial,sans-serif\" font-weight=\"900\""
SANS = "font-family=\"'Helvetica Neue','Segoe UI',Arial,sans-serif\" font-weight=\"700\""
STEP, SIZE, LEFT, TOP, SHIP_Y = 21.2, 17, 36, 136, 306
MAX_PLAY = 24  # seconds

req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                             headers={"User-Agent": "profile-readme"})
page = urllib.request.urlopen(req, timeout=30).read().decode()
counts = {i: int(n.replace(",", "")) for i, n in
          re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*([\d,]+) contribution', page)}
days = {}
for td in re.findall(r"<td[^>]*data-date[^>]*>", page):
    date, level, cell = (re.search(p, td) for p in (r'data-date="([^"]+)"', r'data-level="(\d)"', r'\bid="([^"]+)"'))
    if date and level:
        lv = int(level[1])
        days[dt.date.fromisoformat(date[1])] = (lv, counts.get(cell[1] if cell else "", lv))
if len(days) < 300:
    sys.exit("Contribution calendar not available, keeping the old image")

first = min(days)
first -= dt.timedelta(days=(first.weekday() + 1) % 7)  # back to Sunday


def spot(day):
    n = (day - first).days
    return LEFT + n // 7 * STEP, TOP + n % 7 * STEP


grid, months, last_x = "", "", -99
columns = {}
for day, (level, count) in sorted(days.items()):
    x, y = spot(day)
    grid += f'<rect x="{x:.1f}" y="{y:.1f}" width="{SIZE}" height="{SIZE}" rx="5"/>'
    if level:
        columns.setdefault(x, []).append((y, level, count))
    if day.day == 1 and x - last_x > 50 and x < 1130:
        months += f'<text x="{x:.1f}" y="122" font-size="18" fill="{CREAM}" opacity=".75" {SANS}>{day:%b}</text>'
        last_x = x

# Plan the run: fly to each column, then shoot its monsters from the bottom up
t, at, path, shots = .6, LEFT, [(0, LEFT)], []
for x, monsters in columns.items():
    path.append((t, at))
    t += .12 + abs(x - at) / 420
    path.append((t, x))
    at = x
    for y, level, count in sorted(monsters, reverse=True):
        shots.append(([t + .04 + n * .24 for n in range(level)], x, y, level, count))
        t += .06 + level * .24
    path.append((t, x))
scale = min(1, MAX_PLAY / t)
clear = t * scale
boss_hits = [clear + 2 + n * .4 for n in range(6)]
won = boss_hits[-1]
total_time = won + 4.6
MID = 596  # the boss sits in the middle
path = [(a * scale, b) for a, b in path]


def pct(s):
    return f"{min(100, max(0, s / total_time * 100)):.2f}%"


css, art, score = [], "", 0
ship = "".join(f"{pct(s)}{{transform:translateX({x - LEFT:.1f}px)}}" for s, x in path)
css.append(f"@keyframes ship{{{ship}{pct(clear + .8)}{{transform:translateX({at - LEFT:.1f}px)}}{pct(clear + 1.6)},{pct(won + 3.4)}{{transform:translateX({MID - SIZE / 2 - LEFT:.1f}px)}}100%{{transform:translateX(0)}}}}")
scores = [(0, 0)]
for i, (fires, x, y, level, count) in enumerate(shots):
    hits = [(f + .2) * scale for f in fires]
    hit = hits[-1]  # the one that finishes it
    score += count
    scores.append((hit, score))
    color, cx = LEVELS[level], x + SIZE / 2
    # Each hit flashes white, then the monster drops to the colour of the level below
    fill, kick, left, since = "", "", level, 0
    for h in hits[:-1]:
        fill += f"{pct(since)},{pct(h)}{{fill:{LEVELS[left]}}}{pct(h + .01)},{pct(h + .07)}{{fill:#fff}}"
        kick += f"{pct(h)}{{opacity:1;transform:translateY(0)}}{pct(h + .02)}{{opacity:1;transform:translateY(-4px)}}{pct(h + .1)}{{opacity:1;transform:translateY(0)}}"
        left, since = left - 1, h + .08
    if level > 1:
        css.append(f"@keyframes c{i}{{{fill}{pct(since)},{pct(total_time - 1.1)}{{fill:{LEVELS[left]}}}{pct(total_time - 1)},100%{{fill:{color}}}}}")
    css.append(
        f"@keyframes m{i}{{0%{{opacity:1;transform:translateY(0)}}{kick}{pct(hit)}{{opacity:1}}{pct(hit + .03)},{pct(total_time - 1)}{{opacity:0}}{pct(total_time - .5)},100%{{opacity:1}}}}"
        f"@keyframes x{i}{{0%,{pct(hit)}{{opacity:0;transform:scale(.3)}}{pct(hit + .02)}{{opacity:1;transform:scale(.5)}}{pct(hit + .4)},100%{{opacity:0;transform:scale({1.5 + level * .35:.2f})}}}}")
    for n, (fire, h) in enumerate(zip(fires, hits)):
        fire *= scale
        up = f"translateY({y + 8 - SHIP_Y:.1f}px)"
        css.append(f"@keyframes b{i}-{n}{{0%,{pct(fire)}{{opacity:0;transform:translateY(0)}}{pct(fire + .01)}{{opacity:1;transform:translateY(0)}}"
                   f"{pct(h)}{{opacity:1;transform:{up}}}{pct(h + .01)},100%{{opacity:0;transform:{up}}}}}")
        art += f'<rect class="a o" style="animation-name:b{i}-{n}" x="{cx - 2:.1f}" y="{SHIP_Y - 12}" width="4" height="14" rx="2" fill="{CREAM}"/>'
    hurt = f' class="a" style="animation-name:c{i}"' if level > 1 else ""
    art += (f'<g class="a" style="animation-name:m{i}"><rect{hurt} x="{x:.1f}" y="{y:.1f}" width="{SIZE}" height="{SIZE}" rx="5" fill="{color}"/>'
            f'<path d="M{x + 4:.1f} {y + 5:.1f}h3v4h-3zM{x + 10:.1f} {y + 5:.1f}h3v4h-3zM{x + 5:.1f} {y + 12:.1f}h7v2h-7z" fill="{INK}"/></g>'
            f'<path class="a o" style="animation-name:x{i}" d="M{cx:.1f} {y - 3:.1f}v6m0 11v6M{cx - 11.5:.1f} {y + 8.5:.1f}h6m11 0h6M{cx - 8:.1f} {y + .5:.1f}l4 4m8 8l4 4m0-16l-4 4m-8 8l-4 4" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')

board = ""
for i, (start, value) in enumerate(scores):
    end = scores[i + 1][0] if i + 1 < len(scores) else total_time
    last = i == len(scores) - 1
    before = "" if start == 0 else f"0%,{pct(start)}{{opacity:0}}"
    after = "100%{opacity:1}" if last else f"{pct(end)}{{opacity:1}}{pct(end + .01)},100%{{opacity:0}}"
    css.append(f"@keyframes s{i}{{{before}{pct(start + .01) if start else '0%'}{{opacity:1}}{after}}}")
    board += f'<text class="a{"" if last else " o"}" style="animation-name:s{i}" x="36" y="84" font-size="44" fill="{LIME}" {BLACK}>{value:05d}</text>'
css.append(f"@keyframes end{{0%,{pct(won + .4)}{{opacity:0;transform:scale(.6)}}{pct(won + .7)},{pct(won + 3.3)}{{opacity:1;transform:scale(1)}}{pct(won + 3.5)},100%{{opacity:0;transform:scale(1)}}}}")

# Final boss
GREEN = "#1FA463"
shake = "".join(f"{pct(h)}{{opacity:1;transform:translate(0,0)}}{pct(h + .04)}{{opacity:1;transform:translate({6 if n % 2 else -6}px,-6px)}}{pct(h + .14)}{{opacity:1;transform:translate(0,0)}}"
                for n, h in enumerate(boss_hits[:-1]))
flash = "".join(f"{pct(h)}{{opacity:0}}{pct(h + .01)},{pct(h + .08)}{{opacity:.75}}{pct(h + .09)}{{opacity:0}}" for h in boss_hits)
life = "".join(f"{pct(h)}{{transform:scaleX({1 - n / 6:.3f})}}{pct(h + .1)}{{transform:scaleX({1 - (n + 1) / 6:.3f})}}" for n, h in enumerate(boss_hits))
css.append(f"@keyframes boss{{0%,{pct(clear + .3)}{{opacity:0;transform:translate(0,-90px)}}{pct(clear + 1)}{{opacity:1;transform:translate(0,0)}}{shake}"
           f"{pct(won)}{{opacity:1;transform:translate(0,0)}}{pct(won + .12)},100%{{opacity:0;transform:translate(0,0)}}}}"
           f"@keyframes flash{{0%{{opacity:0}}{flash}100%{{opacity:0}}}}@keyframes life{{0%{{transform:scaleX(1)}}{life}100%{{transform:scaleX(0)}}}}"
           f"@keyframes boom{{0%,{pct(won)}{{opacity:0;transform:scale(.3)}}{pct(won + .05)}{{opacity:1;transform:scale(.5)}}{pct(won + .6)},100%{{opacity:0;transform:scale(1.5)}}}}")
boss = (f'<g class="a o" style="animation-name:boss"><rect x="476" y="108" width="240" height="134" rx="12" fill="{CREAM}" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M479 148v-25a12 12 0 0 1 12-12h210a12 12 0 0 1 12 12v25z" fill="{GREEN}"/><text x="{MID}" y="138" text-anchor="middle" font-size="22" fill="#fff" {BLACK}>MANUAL EXCEL</text>'
        f'<path d="M539 148v91M596 148v91M653 148v91M479 178h234M479 208h234" stroke="#C9D8CC" stroke-width="3"/>'
        f'<path d="M544 166l36 12v16h-36zM648 166l-36 12v16h36z" fill="{INK}"/><path d="M548 226l12-12 12 12 12-12 12 12 12-12 12 12 12-12 12 12" fill="none" stroke="{INK}" stroke-width="6"/>'
        f'<rect class="a o" style="animation-name:flash" x="476" y="108" width="240" height="134" rx="12" fill="#fff"/>'
        f'<rect x="476" y="88" width="240" height="14" rx="4" fill="{EMPTY}"/><rect class="a" style="animation-name:life;transform-origin:left" x="479" y="91" width="234" height="8" rx="2" fill="#FF4D4D"/></g>'
        f'<path class="a o" style="animation-name:boom" d="M596 75v50m0 100v50M496 175h50m100 0h50M525 104l36 36m70 70l36 36m0-142l-36 36m-70 70l-36 36" stroke="{GREEN}" stroke-width="14" stroke-linecap="round"/>')
for n, h in enumerate(boss_hits):
    word, color = (("SQL", LIME), ("PYTHON", PINK))[n % 2]
    w = len(word) * 13 + 18
    css.append(f"@keyframes w{n}{{0%,{pct(h - .28)}{{opacity:0;transform:translateY(0)}}{pct(h - .27)}{{opacity:1;transform:translateY(0)}}{pct(h)}{{opacity:1;transform:translateY(-62px)}}{pct(h + .01)},100%{{opacity:0;transform:translateY(-62px)}}}}")
    boss += (f'<g class="a o" style="animation-name:w{n}"><rect x="{MID - w / 2}" y="278" width="{w}" height="26" rx="6" fill="{color}"/>'
             f'<text x="{MID}" y="297" text-anchor="middle" font-size="17" fill="{INK}" {BLACK}>{word}</text></g>')

rnd = random.Random(7)
stars = "".join(f'<circle class="t" style="animation-delay:-{rnd.random() * 3:.1f}s" cx="{rnd.randint(10, 1182)}" cy="{rnd.randint(10, 396)}" r="{rnd.choice([1, 1.5, 2])}"/>' for _ in range(60))
legend = "".join(f'<rect x="{1006 + i * 23}" y="372" width="{SIZE}" height="{SIZE}" rx="5" fill="{c}"/>' for i, c in enumerate(LEVELS[1:]))
sx = LEFT + SIZE / 2
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1192 408" role="img" aria-label="Arcade game: {score} contributions on {len(shots)} active days in the last year">
<style>.a{{animation:{total_time:.2f}s linear infinite;transform-box:fill-box;transform-origin:center}}.o{{opacity:0}}
.t{{fill:{CREAM};animation:t 3s ease-in-out infinite}}@keyframes t{{0%,100%{{opacity:.15}}50%{{opacity:.7}}}}
.f{{animation:f .25s steps(2) infinite}}@keyframes f{{50%{{opacity:.2}}}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{.a,.t,.f{{animation:none}}}}</style>
<rect width="1192" height="408" rx="28" fill="{INK}"/>{stars}
<text x="38" y="42" font-size="18" fill="{PINK}" {BLACK}>SCORE</text>{board}
<text x="1156" y="42" text-anchor="end" font-size="18" fill="{PINK}" {BLACK}>PLAYER 1: AVNISH</text>
<text x="1156" y="78" text-anchor="end" font-size="24" fill="{CREAM}" {SANS}>{score} contributions, {len(shots)} active din</text>
{months}<g fill="{EMPTY}">{grid}</g>{art}
{boss}
<g class="a" style="animation-name:ship"><g transform="translate({sx - 16:.1f} {SHIP_Y})"><path class="f" d="M12 32h8v10h-8z" fill="#FF6A3D"/><path d="M14 0h4v6h4v8h6v6h4v12h-8v-4H8v4H0V20h4v-6h6V6h4z" fill="{LIME}"/><path d="M14 12h4v8h-4z" fill="{INK}"/></g></g>
<g class="a o" style="animation-name:end"><rect x="316" y="134" width="560" height="140" rx="20" fill="{LIME}"/><text x="596" y="202" text-anchor="middle" font-size="50" fill="{INK}" {BLACK}>STAGE CLEAR!</text><text x="596" y="246" text-anchor="middle" font-size="27" fill="{INK}" {SANS}>30+ ghante bache, har hafte</text></g>
<text x="994" y="387" text-anchor="end" font-size="18" fill="{CREAM}" {SANS}>1 goli</text>{legend}<text x="1104" y="387" font-size="18" fill="{CREAM}" {SANS}>4 goli</text></svg>
'''
with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print(score, "contributions,", len(shots), "active days,", sum(len(f) for f, *_ in shots), "bullets,", f"{total_time:.1f}s loop,", len(svg) // 1024, "KB")
