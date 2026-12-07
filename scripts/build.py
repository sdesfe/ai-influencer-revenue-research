"""Code each influencer's revenue strategies from bio + caption and build docs/index.html.
Run: python scripts/build.py"""
import csv, json, html, os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rules = json.load(open(os.path.join(ROOT, "scripts", "strategies.json"), encoding="utf-8"))

rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "influencers.csv"), encoding="utf-8")))
rows.sort(key=lambda r: int(r["followers"] or 0), reverse=True)

counts = Counter()
coded = []
for r in rows:
    text = (" " + r["bio"] + " " + r["post_caption"] + " ").lower()
    found = [k for k, v in rules.items() if any(w.lower() in text for w in v["keywords"])]
    counts.update(found)
    coded.append({**r, "strategies": found})

# coded dataset for analysis in other tools
with open(os.path.join(ROOT, "data", "coded.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["handle", "followers"] + list(rules))
    for r in coded:
        w.writerow([r["handle"], r["followers"]] + [int(k in r["strategies"]) for k in rules])

def fmt(n):
    n = int(n or 0)
    return f"{n/1000:.1f}K" if n >= 1000 else str(n)

n = len(coded)
bars = "".join(
    f'<div class="bar"><span>{html.escape(rules[k]["label"])}</span>'
    f'<div class="track"><div class="fill" style="width:{100*c/n:.0f}%"></div></div><b>{c}/{n}</b></div>'
    for k, c in counts.most_common())
trs = "".join(
    f'<tr><td><a href="https://www.instagram.com/{html.escape(r["handle"])}/">@{html.escape(r["handle"])}</a></td>'
    f'<td class="num">{fmt(r["followers"])}</td>'
    f'<td>{"".join(f"<span class=tag>{html.escape(rules[k]["label"])}</span>" for k in r["strategies"]) or "<i>none detected</i>"}</td>'
    f'<td class="small">{html.escape(r["bio"])}</td>'
    f'<td class="small"><a href="{html.escape(r["post_link"])}">post</a>: {html.escape(r["post_caption"][:160])}</td></tr>'
    for r in coded)

page = open(os.path.join(ROOT, "scripts", "template.html"), encoding="utf-8").read()
page = page.replace("{{N}}", str(n)).replace("{{BARS}}", bars).replace("{{ROWS}}", trs)
open(os.path.join(ROOT, "docs", "index.html"), "w", encoding="utf-8").write(page)
print(f"Built site with {n} accounts")
