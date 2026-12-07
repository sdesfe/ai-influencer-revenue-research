"""Builds docs/index.html from data/coded.csv (the output of notebooks/revenue_analysis.ipynb).
Run: python scripts/build.py"""
import csv, html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABELS = {
    'link_in_bio': 'Link in bio', 'music_media': 'Music / media work', 'brand_deals': 'Brand deals / ambassador',
    'comment_to_dm': 'Comment to get a DM', 'sells_ai_education': 'Sells AI education (courses, prompts)',
    'products_or_apps': 'Products or apps', 'affiliate': 'Affiliate links', 'chat_or_subscription': 'Chat / subscription',
    'no_visible_revenue': 'No visible revenue strategy', 'run_by_company': 'Names a company or studio behind it',
}

rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'coded.csv'), encoding='utf-8')))
rows.sort(key=lambda r: int(r['followers']), reverse=True)
n = len(rows)

def fmt(x):
    x = int(x)
    return f'{x/1e6:.1f}M' if x >= 1e6 else f'{x/1e3:.0f}K' if x >= 1e3 else str(x)

counts = {k: sum(int(r[k]) for r in rows) for k in LABELS}
bars = ''.join(
    f'<div class="bar"><span>{LABELS[k]}</span><div class="track"><div class="fill" style="width:{100*c/n:.0f}%"></div></div><b>{c}/{n}</b></div>'
    for k, c in sorted(counts.items(), key=lambda kv: -kv[1]))

trs = ''.join(
    f'<tr><td><a href="https://www.instagram.com/{html.escape(r["handle"])}/">@{html.escape(r["handle"])}</a></td>'
    f'<td class="num">{fmt(r["followers"])}</td><td>{r["tier"]}</td>'
    f'<td>{"".join(f"<span class=tag>{LABELS[k]}</span>" for k in LABELS if k != "no_visible_revenue" and r[k] == "1") or "<i>none visible</i>"}</td>'
    f'<td class="small">{html.escape(r["bio"])}</td>'
    f'<td class="small"><a href="{html.escape(r["post_link"])}">post</a>: {html.escape(r["post_caption"][:180])}</td></tr>'
    for r in rows)

page = open(os.path.join(ROOT, 'scripts', 'template.html'), encoding='utf-8').read()
page = page.replace('{{N}}', str(n)).replace('{{BARS}}', bars).replace('{{ROWS}}', trs)
os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
open(os.path.join(ROOT, 'docs', 'index.html'), 'w', encoding='utf-8').write(page)
print(f'Built site with {n} accounts')
