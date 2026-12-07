# AI Influencer Revenue Research

Research project (Cultural Data and AI, UvA) on how AI-generated Instagram influencers make money: merch, own products, link in bio, comment-to-DM, courses, subscriptions, brand deals, agencies.

- `data/influencers.csv` – collected accounts (handle, followers, sampled post, caption, bio)
- `notebooks/revenue_analysis.ipynb` – the analysis (Colab-ready): coding, counts by follower tier, comment triggers, TF-IDF
- `scripts/build.py` – builds the site in `docs/` from `data/coded.csv`
- `data/coded.csv` – one row per account, 1/0 per strategy

Run locally: `python scripts/make_notebook.py`, execute the notebook, then `python scripts/build.py`. Site is served by GitHub Pages from `docs/`.

## Collecting and coding on your own laptop

See `LOCAL.md`: `scripts/collect.py` (Instaloader: first 4 posts, 10 comments each, the page behind the bio link) and `scripts/code_with_ollama.py` (local model `gemma4:e4b`, text only, plus a judgement of whether the bio link sells or promotes something, with a check that every quoted piece of evidence really appears in the collected text).
