"""Code each collected account with a local language model (Ollama), text only.

Before the first run:
    ollama pull qwen2.5:7b
Then:
    python scripts/code_with_ollama.py

Reads data/local/collected.jsonl (made by collect.py) and writes data/ollama_coded.csv:
one row per mechanism the model finds, with the exact quote and where it was found.
The column quote_found checks that the quote really appears in the collected text,
so invented evidence is caught. The CSV holds no commenter names and can be shared.
"""
import csv, json, os

import ollama

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN = os.path.join(ROOT, 'data', 'local', 'collected.jsonl')
OUT = os.path.join(ROOT, 'data', 'ollama_coded.csv')
MODEL = 'qwen2.5:7b'

MECHANISMS = ['own_digital_products', 'comment_to_dm', 'link_in_bio_sales', 'affiliate', 'brand_deals',
              'paid_work_for_company', 'music_or_media', 'subscription_or_chat', 'physical_products',
              'run_by_company', 'none']

INSTRUCTIONS = f"""You code Instagram accounts of AI influencers for a research project on how they make money.
Read the material below (bio, posts, comments, and pages behind the bio link).
List every way the account makes or tries to make money that the material shows.
Use only these mechanism names: {', '.join(MECHANISMS)}.
For each one give:
- certainty: "stated" if the text names what is sold or who pays and how, "implied" if a tag, link or label only points to it
- quote: the exact words from the material that show it (copy them, max 30 words)
- source: bio, post1, post2, post3, post4, comments, or link_page
If nothing shows how the account makes money, return one item with mechanism "none".
Do not guess beyond the material. Answer only with JSON: {{"items": [{{"mechanism": "", "certainty": "", "quote": "", "source": ""}}]}}"""


def material(rec):
    parts = [f"BIO: {rec.get('bio', '')}", f"BIO LINK: {rec.get('bio_link') or 'none'}"]
    for i, p in enumerate(rec.get('posts', []), 1):
        parts.append(f"POST{i} CAPTION: {p['caption'][:1500]}")
        if p['comments']:
            parts.append(f"POST{i} COMMENTS: " + ' | '.join(c['text'] for c in p['comments']))
    for page in rec.get('link_pages', []):
        if 'text' in page:
            parts.append(f"LINK PAGE (depth {page['depth']}) {page['url']}: {page['text']}")
    return '\n'.join(parts)


def main():
    records = [json.loads(line) for line in open(IN, encoding='utf-8')]
    rows = []
    for rec in records:
        if 'error' in rec:
            rows.append({'handle': rec['handle'], 'mechanism': 'not collected', 'certainty': '', 'quote': rec['error'], 'source': '', 'quote_found': ''})
            continue
        text = material(rec)
        print('coding', rec['handle'])
        reply = ollama.chat(model=MODEL, format='json', options={'temperature': 0},
                            messages=[{'role': 'system', 'content': INSTRUCTIONS},
                                      {'role': 'user', 'content': text}])
        try:
            items = json.loads(reply['message']['content']).get('items', [])
        except json.JSONDecodeError:
            items = [{'mechanism': 'model gave no valid JSON', 'certainty': '', 'quote': reply['message']['content'][:200], 'source': ''}]
        for item in items:
            quote = str(item.get('quote', ''))
            rows.append({'handle': rec['handle'], 'followers': rec.get('followers'),
                         'mechanism': item.get('mechanism', ''), 'certainty': item.get('certainty', ''),
                         'quote': quote, 'source': item.get('source', ''),
                         'quote_found': quote.lower()[:60] in text.lower() if quote else ''})

    with open(OUT, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['handle', 'followers', 'mechanism', 'certainty', 'quote', 'source', 'quote_found'])
        writer.writeheader()
        writer.writerows(rows)
    found = sum(1 for r in rows if r['quote_found'] is True)
    print(f'{len(rows)} codes written to {OUT}; {found} quotes found word for word in the material')


if __name__ == '__main__':
    main()
