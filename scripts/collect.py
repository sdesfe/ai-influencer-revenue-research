"""Collect posts, comments and the bio-link page for every account in data/influencers.csv.

Runs on your own laptop. Before the first run, log in once with a spare Instagram account:
    instaloader --login YOUR_SPARE_ACCOUNT
Then:
    python scripts/collect.py --user YOUR_SPARE_ACCOUNT            # all accounts
    python scripts/collect.py --user YOUR_SPARE_ACCOUNT --limit 10 # first 10 only (pilot)

Output: data/local/collected.jsonl, one line per account. This folder is NOT uploaded to GitHub,
because it contains other people's comments. Commenter usernames are replaced by a short hash.
Accounts already in the file are skipped, so you can stop and restart.
"""
import argparse, csv, hashlib, json, os, random, re, time
from urllib.parse import urljoin, urlparse

import instaloader
import requests
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'local', 'collected.jsonl')

N_POSTS = 4          # first posts on the profile grid (pinned posts come first)
N_COMMENTS = 10      # first comments per post
LINK_DEPTH = 1       # only the page the bio link opens, no further clicks
MAX_PAGES = 1        # one page per account
PAGE_CHARS = 3000    # text kept per page

# a link is followed only if its address or its text looks like selling or joining something
SALES = re.compile(r'shop|store|buy|price|pricing|checkout|course|academy|bootcamp|program|join|member|'
                   r'subscribe|ebook|prompt|product|offer|book|collab|work with|stan\.store|gumroad|'
                   r'patreon|fanvue|whop|skool|beacons|linktr|systeme|payhip|kajabi|teachable|amazon|amzn', re.I)
HEADERS = {'User-Agent': 'Mozilla/5.0 (research project, University of Amsterdam)'}


def pseudonym(username):
    return hashlib.sha1(username.encode()).hexdigest()[:10]


def read_page(url):
    """Visible text of a page and its links."""
    r = requests.get(url, headers=HEADERS, timeout=20)
    soup = BeautifulSoup(r.text, 'html.parser')
    for tag in soup(['script', 'style', 'noscript']):
        tag.decompose()
    text = ' '.join(soup.get_text(' ').split())[:PAGE_CHARS]
    links = [(a.get_text(' ', strip=True), urljoin(r.url, a['href'])) for a in soup.find_all('a', href=True)]
    return r.url, text, links


def follow_bio_link(start_url):
    """Open the bio link and follow sales-related links, up to LINK_DEPTH clicks deep."""
    pages, seen, queue = [], set(), [(start_url, 1)]
    while queue and len(pages) < MAX_PAGES:
        url, depth = queue.pop(0)
        if url in seen or 'instagram.com' in url:
            continue
        seen.add(url)
        try:
            final_url, text, links = read_page(url)
        except Exception as e:
            pages.append({'url': url, 'depth': depth, 'error': str(e)[:200]})
            continue
        pages.append({'url': final_url, 'depth': depth, 'text': text})
        if depth < LINK_DEPTH:
            for label, link in links:
                if urlparse(link).scheme in ('http', 'https') and SALES.search(label + ' ' + link):
                    queue.append((link, depth + 1))
        time.sleep(2)
    return pages


def collect_account(L, handle):
    profile = instaloader.Profile.from_username(L.context, handle)
    record = {'handle': handle, 'followers': profile.followers, 'bio': profile.biography,
              'bio_link': profile.external_url, 'posts': [], 'link_pages': []}

    for i, post in enumerate(profile.get_posts()):
        if i >= N_POSTS:
            break
        comments = []
        for j, c in enumerate(post.get_comments()):
            if j >= N_COMMENTS:
                break
            comments.append({'user': pseudonym(c.owner.username), 'text': c.text})
        record['posts'].append({'url': f'https://www.instagram.com/p/{post.shortcode}/',
                                'date': str(post.date_utc.date()), 'likes': post.likes,
                                'n_comments': post.comments, 'caption': post.caption or '',
                                'comments': comments})
        time.sleep(random.uniform(4, 8))

    if record['bio_link']:
        record['link_pages'] = follow_bio_link(record['bio_link'])
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--user', required=True, help='the spare Instagram account you logged in with')
    parser.add_argument('--limit', type=int, default=None, help='only the first N accounts')
    args = parser.parse_args()

    handles = [row['handle'] for row in csv.DictReader(open(os.path.join(ROOT, 'data', 'influencers.csv'), encoding='utf-8'))]
    if args.limit:
        handles = handles[:args.limit]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    done = set()
    if os.path.exists(OUT):
        done = {json.loads(line)['handle'] for line in open(OUT, encoding='utf-8')}

    L = instaloader.Instaloader(download_pictures=False, download_videos=False, save_metadata=False, quiet=True)
    L.load_session_from_file(args.user)

    for handle in handles:
        if handle in done:
            continue
        print('collecting', handle)
        try:
            record = collect_account(L, handle)
        except Exception as e:
            print('  failed:', str(e)[:200])
            record = {'handle': handle, 'error': str(e)[:300]}
        with open(OUT, 'a', encoding='utf-8') as f:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')
        time.sleep(random.uniform(30, 60))   # slow on purpose: fast collecting gets the account blocked


if __name__ == '__main__':
    main()
