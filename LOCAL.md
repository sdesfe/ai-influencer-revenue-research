# Running the collection and coding on your own laptop

Two scripts: `scripts/collect.py` collects, `scripts/code_with_ollama.py` codes with a local model. Nothing is sent to an online AI service.

## 1. Install (once)

1. Python 3.10 or newer.
2. In a terminal, in the repository folder:
   ```
   pip install instaloader requests beautifulsoup4 ollama
   ```
3. Install Ollama from https://ollama.com, then:
   ```
   ollama pull qwen2.5:7b
   ```
   (about 4.7 GB; fits a 6 GB graphics card such as an RTX 2060)

## 2. Log in to Instagram (once)

Use a spare account, not your personal one: Instagram can block accounts that collect.
```
instaloader --login YOUR_SPARE_ACCOUNT
```
You type the password in the terminal; it is stored as a session file on your laptop only.

## 3. Collect

Pilot on the first 10 accounts:
```
python scripts/collect.py --user YOUR_SPARE_ACCOUNT --limit 10
```
For each account: bio, bio link, the first 4 posts on the grid (pinned posts first), the first 10 comments of each post, and the pages behind the bio link. From the bio link the script follows only links that look like selling or joining (shop, course, price, checkout, Skool, Gumroad, Fanvue...), up to 3 clicks deep and 6 pages per account.

It waits 30-60 seconds between accounts on purpose. 40 accounts take about an hour. If it stops, run it again: finished accounts are skipped.

The result is `data/local/collected.jsonl`. This folder is in `.gitignore` and never goes to GitHub, because it holds other people's comments (usernames are already replaced by a hash).

## 4. Code with Ollama

```
python scripts/code_with_ollama.py
```
Writes `data/ollama_coded.csv`: one row per mechanism, with certainty (stated / implied), the exact quote, and where it came from (bio, post1-4, comments, link_page).

`quote_found` is `True` when the quote appears word for word in the collected material. `False` means the model changed or invented the evidence: check those rows first.

## 5. Check by hand

Code about 10 accounts yourselves (or use the evidence table in the notebook) and compare with the model, as with the sentiment labels in week 6. Report the agreement and read the disagreements.

## Limits to report

- Instaloader breaks when Instagram changes its site; logged-in collecting is slow.
- "First 4 posts" includes pinned posts, which are often the sales posts.
- Pages behind the bio link that need JavaScript may come back almost empty.
- A 7B local model is much weaker than large online models; the quote check and the hand check are what make its codes usable.
