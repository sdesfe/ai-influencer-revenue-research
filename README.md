# AI Influencer Revenue Research

Research project (Cultural Data and AI, UvA) on how AI-generated Instagram influencers make money: merch, own products, link in bio, comment-to-DM, courses, subscriptions, brand deals, agencies.

- `data/influencers.csv` – collected accounts (handle, followers, sampled post, caption, bio)
- `scripts/strategies.json` – revenue strategy categories and keywords
- `scripts/build.py` – codes each account and builds the site in `docs/`
- `data/coded.csv` – one row per account, 1/0 per strategy

Run locally: `python scripts/build.py`. Site is served by GitHub Pages from `docs/`.
