"""Writes notebooks/revenue_analysis.ipynb. Run: python scripts/make_notebook.py"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md("""
# How do AI influencers make money? A first analysis

*Cultural Data Analysis, group miniproject, first attempt. Runs in Colab on a normal runtime (no GPU), except the optional model cell at the end.*

**Question.** Which revenue strategies are visible in the bios and post captions of AI influencers on Instagram, and do they change with audience size?

**Data.** 40 accounts collected by the group in the sheet *AI INFLUENCERS* (one recent post per account, its caption, the account bio), found through Instagram's "suggested for you" lists of known AI influencers. Follower counts were read from each profile on 7 December 2026. One phone number in a caption was removed.

**Method.** Five steps as in week 2 (open, inspect, clean, derive, analyze). Revenue strategies are coded with a keyword dictionary (week 4), counted and compared by follower tier (week 2), and the language of the accounts that sell AI education is compared with the rest using TF-IDF (week 4). An optional last cell tests a Hugging Face zero-shot model against the dictionary.

> **Methods note: what is a row, and as of when?** A row is an account as we saw it on one day, described by one post. A strategy that only lives in stories, highlights, the linked page, or in DMs is invisible here. The coding says what an account *shows* about earning money, not what it earns.
""")

code("""
import re
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

url = 'https://raw.githubusercontent.com/sdesfe/ai-influencer-revenue-research/main/data/influencers.csv'
df = pd.read_csv(url)
print(len(df), 'accounts')
df.head(3)
""")

md("## 1. Inspecting: how big are these accounts?")
code("""
df.info()
df['followers'].describe().round(0)
""")

md("""
Follower counts are heavily skewed (from 836 to 10.1 million), so, as with likes in week 6, we use the median and group the accounts in tiers instead of using the mean.
""")
code("""
bins = [0, 10_000, 100_000, 1_000_000, float('inf')]
labels = ['<10K', '10K-100K', '100K-1M', '>1M']
df['tier'] = pd.cut(df['followers'], bins=bins, labels=labels)

print('median followers:', int(df['followers'].median()))
df['tier'].value_counts().sort_index()
""")

code("""
df['followers'].plot(kind='hist', bins=[0, 1e4, 3e4, 1e5, 3e5, 1e6, 3e6, 1.1e7], logx=True, color='steelblue', edgecolor='white', figsize=(7, 3.5))
plt.title('Followers per account (logarithmic x-axis)')
plt.xlabel('followers')
plt.show()
""")

md("""
## 2. Coding revenue strategies with a dictionary

Each strategy is a list of words or patterns (regular expressions). An account gets a 1 for a strategy if a pattern appears in its bio or in its caption. `run_by_company` is not a revenue strategy but an organisational one: the account says who makes it (a studio, agency or brand).

The dictionary was first proposed by Claude (the AI assistant we used) and then changed by us after reading the 40 rows; every change is a decision and is listed in the decision log.
""")
code("""
strategies = {
    'comment_to_dm':    r"\\bcomment\\s+[“\\"']?[a-z]+|in the comments|comment below|i'?ll send you|we'?ll send you",
    'link_in_bio':      r"link in (?:my )?bio|🔗|in bio|linktr\\.ee|beacons|stan\\.store|systeme\\.io|instabio|ffm\\.to|amzlink|\\.site/link|👇|↓|explore below",
    'sells_ai_education': r"courses?|bootcamp|blueprint|tutorials?|prompts|learn to create|learn how|educator|skool\\.com|join the lab|how i was made|ai ofm|content closet",
    'products_or_apps': r"ebook|app store|application|font|bundle|\\$\\d+|island|lifetime access|compre comigo",
    'affiliate':        r"affiliate|commission|amzlink|referral",
    'brand_deals':      r"collabs?\\b|ambassador|powered by|work with me|helping brands|shark tank|as seen on|@chanel|@fortnite|@warnermusic|@steveaoki|@moetchandon|@fentybeauty|@trabzonspor|@imgmodels|caratlane|boat|realme",
    'music_media':      r"stream|music|listen|out now|cover|artist|musician|youtu|tiktok|host virtual|actor|kpop|\\bsing\\b",
    'chat_or_subscription': r"whatsapp|chat with me|\\bchat\\b|subscribe|fanvue",
    'run_by_company':   r"created by|birthed by|powered by|by @|meta ent|locus-x|@aww\\.tokyo|#magalu|agency|aigency|viatalents|houseofplayer|blurstudios|ceo of",
}

df['text'] = (df['bio'].fillna('') + ' ' + df['post_caption'].fillna('')).str.lower()
for name, pattern in strategies.items():
    df[name] = df['text'].str.contains(pattern, regex=True).astype(int)

revenue = [s for s in strategies if s != 'run_by_company']
df['n_strategies'] = df[revenue].sum(axis=1)
df['no_visible_revenue'] = (df['n_strategies'] == 0).astype(int)

df[['handle', 'followers'] + revenue + ['run_by_company']].sort_values('followers', ascending=False)
""")

md("""
### Checking the codes by hand

As with the sentiment labels in week 6, the codes are checked before they are counted. The cell prints the matched words for each account, so that a false positive (a word that matched for the wrong reason) can be seen.
""")
code("""
def matches(text):
    found = {}
    for name, pattern in strategies.items():
        hits = re.findall(pattern, text)
        if hits:
            found[name] = sorted(set(h if isinstance(h, str) else h[0] for h in hits))[:4]
    return found

for _, row in df.sort_values('followers', ascending=False).iterrows():
    print(f"{row['handle']:18s} {matches(row['text'])}")
""")

md("""
> **Methods note: what the dictionary gets wrong.** Reading the matches shows its limits: `👇` and `↓` count as "link in bio" even when the arrow points to highlights; `music_media` catches accounts that *are* music projects (lilmiquela, millasofiafin) as well as accounts that only mention a song; `brand_deals` needs a visible brand tag or the word "collab", so paid posts without a tag are missed. The codes are a lower bound of what each account shows.
""")

md("## 3. Counting: which strategies are most common?")
code("""
share = df[revenue + ['no_visible_revenue', 'run_by_company']].mean().sort_values() * 100
share.plot(kind='barh', color='steelblue', figsize=(7, 4))
plt.title('Share of accounts showing each strategy (%)')
plt.xlabel('% of 40 accounts')
plt.show()
share.round(1)
""")

md("## 4. Grouping: do strategies change with audience size?")
code("""
by_tier = df.groupby('tier', observed=True)[revenue + ['no_visible_revenue']].mean() * 100
by_tier['accounts'] = df['tier'].value_counts().sort_index()

plt.figure(figsize=(9, 3.5))
sns.heatmap(by_tier[revenue + ['no_visible_revenue']].round(0), annot=True, fmt='.0f', cmap='Purples', cbar=False)
plt.title('% of accounts in each follower tier showing a strategy')
plt.ylabel('')
plt.show()
by_tier.round(0)
""")

code("""
# median followers of the accounts that show each strategy, next to the number of accounts
rows = []
for s in revenue + ['no_visible_revenue']:
    part = df[df[s] == 1]
    rows.append({'strategy': s, 'accounts': len(part), 'median_followers': part['followers'].median()})
pd.DataFrame(rows).sort_values('median_followers', ascending=False)
""")

md("""
> **Methods note: small numbers.** With 40 accounts, a tier can hold only a few accounts, and one account moves a percentage by 10 or 20 points. These tables describe this sample; they do not estimate how common a strategy is among AI influencers in general. The sample is also shaped by how it was found: "suggested for you" lists recommend accounts similar to the ones we started from.
""")

md("""
## 5. Comment-to-DM: what do they ask people to write?

The comment-to-DM strategy leaves a trace in the caption: a trigger word. We extract it.
""")
code("""
trigger = r"(?:\\bcomment|\\bdrop)\\s+[“\\"']?([a-z]+)[”\\"']?"
found = df['post_caption'].str.lower().str.findall(trigger)
df['trigger_word'] = found.apply(lambda words: ', '.join(w for w in words if w != 'below'))   # "comment below" has no trigger word
df.loc[df['comment_to_dm'] == 1, ['handle', 'followers', 'trigger_word']].sort_values('followers', ascending=False)
""")

md("""
## 6. Text: how do the accounts that sell AI education speak?

A group of accounts does not sell a product *around* the AI influencer, but the method of *making* one (courses, prompt packs, bootcamps). We compare their language with the other accounts using TF-IDF (week 4): the words that are frequent in one group's texts and rare in the other's.
""")
code("""
from sklearn.feature_extraction.text import TfidfVectorizer

group = df.groupby('sells_ai_education')['text'].apply(' '.join)
vectorizer = TfidfVectorizer(stop_words='english', token_pattern=r'[a-z]{3,}')
tfidf = vectorizer.fit_transform(group)
words = vectorizer.get_feature_names_out()

for label, row in zip(['other accounts', 'sell AI education'], tfidf.toarray()):
    top = row.argsort()[::-1][:15]
    print(f'{label:18s}', ', '.join(words[i] for i in top))
""")

code("""
print(df.groupby('sells_ai_education')[['followers', 'n_strategies']].median())
""")

md("""
## 7. Which strategies appear together?

A co-occurrence matrix counts, for every pair of strategies, how many accounts show both (the same idea as the edges of a network in week 6).
""")
code("""
X = df[revenue]
co = X.T.dot(X)
plt.figure(figsize=(7, 6))
sns.heatmap(co, annot=True, fmt='d', cmap='Purples', cbar=False)
plt.title('Number of accounts showing both strategies')
plt.show()
""")

md("""
## 7b. Textual evidence: how each account says it makes money

The dictionary counts signals; this table is the close reading behind it. For each account we copied the exact words from the bio or caption that state *how* it earns (or tries to earn) money, and marked how direct the evidence is:

* `stated`: the account names what it sells or who it works for, and how to get it.
* `implied`: a tag, link or label points to a deal, but the text does not say it is paid.
* `none`: nothing in the collected bio and caption says how the account makes money.

None of the evidence shows that money is actually earned, only how the account presents its business.
""")
code("""
evidence = [
    # handle, mechanism, certainty, exact words from bio or caption
    ('sacredlysavage', 'own AI courses/tools, sold via comment-to-DM', 'stated', 'Comment STUDIO for AiMUSE Creative Director Studio. Comment MUSE for AiMUSE Alchemy. / AI Quickstart Bootcamp'),
    ('aiwithsaga', 'own AI tutorials/prompts, sold via comment-to-DM', 'stated', 'Inside GOLD AI, you’ll find tutorials, prompts… Comment SAGA and I’ll send you a FREE sneak peek'),
    ('shidah_ai', 'AI courses + paid work for brands', 'stated', 'Work with me or Explore courses below / comment LEARN / you can do this for your brand… and get paid for it'),
    ('anayainfluences', 'own prompt pack + recruits affiliates', 'stated', 'Meet BADDIE PROMPTS… Affiliate opportunity to earn commissions. One time. Lifetime access… comment below BADDIE'),
    ('yayadigitalai', 'own AI course + affiliate marketing', 'stated', 'Inside The AI Blueprint… Tap the link in my bio / Digital products + affiliate marketing'),
    ('theryderraine', 'own AI course/community via comment-to-DM', 'stated', 'Comment “START” to learn how to create content… / Turn attention into income. Join the Lab'),
    ('the.raealina', 'own ebooks with a price', 'stated', 'Get The Flirting Text Vault… and The Art of Texting Women together for just $20!'),
    ('kyleai_', 'online community on Skool (price not visible)', 'stated', 'I invented AI OFM. skool.com/startaiofm'),
    ('magazineluiza', 'sales mascot of the retailer Magalu', 'stated', 'Influenciadora Virtual #magalu / Compre comigo pelo WhatsApp'),
    ('iamxalara', 'chat and subscription', 'stated', 'You can chat with me… via WhatsApp… If you subscribe to my Instagram channel'),
    ('noonoouri', 'signed artist and model, brand campaign', 'stated', 'artist @imgmodels worldwide @warnermusic.de artist / powered by: @fortnite'),
    ('rina.8k', 'job for an airline', 'stated', 'I’ll be with you on the flight safety video (Korean Air Cabin Training Institute)'),
    ('albarenai', 'TV host', 'stated', 'Host virtual @supervivientestv'),
    ('katsukokoiso.ai', 'commissioned music video', 'stated', 'My visual for @steveaoki feat. Meryll - “Easy”'),
    ('kyraonig', 'brand collaborations', 'stated', 'As seen on Shark Tank India. collab - [email] / Highlights: CaratLane, Kyra x boAt, Kyra x realme'),
    ('fit_aitana', 'brand ambassador, run by an agency', 'stated', 'Powered by @theclueless.ai @hintsuite.ai Ambassador'),
    ('rozy.gram', 'font made with a design company, run by a company', 'stated', 'Special thanks to Yoon Design Group / contact@locus-x.com'),
    ('miazelu', 'music release, run by a studio', 'stated', 'Endless Summer - out now, by @zeluhouse'),
    ('nava_null', 'music release', 'stated', 'will be available on all streaming platforms soon'),
    ('imma.gram', 'beauty brand post, Amazon link', 'implied', 'Thank you @chanelofficial @chanel.beauty / amzlink.to'),
    ('natt.alia2007', 'promotes an app (relation not stated)', 'implied', 'AI virtual try-on app Perchia is out now… Link in bio.'),
    ('lilmiquela', 'music (streaming link)', 'implied', 'ffm.to/prototypelisten'),
    ('millasofiafin', 'music', 'implied', 'Virtual artist. AI-assisted music & cinematic visuals. Listen & explore below'),
    ('ruuui_li', 'music covers on YouTube', 'implied', 'Kpop master | sing | dance… YouTube | ruicovery'),
    ('leyalovenature', 'ambassador for an AI tool company', 'implied', 'Openart_ai ethics ambassador / Made with tools from @openart_ai'),
    ('eysanaksoytr', 'football club tag', 'implied', '@mosalah @trabzonspor'),
    ('aiemilyrae', 'open for collaborations', 'implied', 'Collabs - [email]'),
    ('ai.serenay', 'open for collaborations, run by an agency', 'implied', 'Collab: [email]. Created by @ai.furkansahin. medusaaigency.com'),
    ('grannyspills', 'run by a studio', 'implied', 'Birthed by @blurstudios.ai'),
    ('esther.olofsson', 'moved to a new account, run by a creator', 'implied', 'Follow my new travel account @estherolofssonexplores / linktr.ee'),
    ('plusticboy', 'run by a company', 'implied', '🧠:@aww.tokyo'),
    ('naina_avtr', 'actor (no deal named)', 'implied', 'Actor, Influencer, Fashionista'),
    ('troplanduniverse', 'nothing stated', 'none', ''),
    ('basedxlily', 'nothing stated', 'none', ''),
    ('here.me.lucy', 'contact email only', 'none', '[email]'),
    ('divas_a.i', 'nothing stated', 'none', ''),
    ('stylesiren_luna', 'nothing stated', 'none', ''),
    ('arielladurand', 'nothing stated', 'none', ''),
    ('phoenixmcewan', 'nothing stated', 'none', ''),
    ('luciamoreno.fit', 'nothing stated', 'none', ''),
]

df_evidence = pd.DataFrame(evidence, columns=['handle', 'mechanism', 'certainty', 'evidence'])
df_evidence = df_evidence.merge(df[['handle', 'followers']], on='handle')

pd.set_option('display.max_colwidth', 200)
print(df_evidence['certainty'].value_counts())
df_evidence['order'] = df_evidence['certainty'].map({'stated': 0, 'implied': 1, 'none': 2})
df_evidence.sort_values(['order', 'followers'], ascending=[True, False]).drop(columns='order')
""")

md("""
> **Methods note: reading against counting.** The table and the dictionary do not agree everywhere: the dictionary marks `link_in_bio` for any arrow, while the reading only accepts a link when the text says what is behind it. The table is slower to make and cannot scale to thousands of accounts, but it is the check that the counts above need.
""")

md("""
## 8. Optional: a Hugging Face model against the dictionary

*(needs a GPU runtime; set `RUN_MODEL = True`)*

A zero-shot classifier gets the same strategy names as plain-language labels and decides for each text whether they apply. We compare it with the dictionary per strategy. Disagreements are not errors of the model or of the dictionary by default: both have to be read against the texts.
""")
code("""
RUN_MODEL = False

if RUN_MODEL:
    from transformers import pipeline
    clf = pipeline('zero-shot-classification', model='MoritzLaurer/deberta-v3-large-zeroshot-v2.0', device=0)
    labels = {'comment_to_dm': 'asks people to comment a word to receive a link by message',
              'link_in_bio': 'sends people to a link in the bio',
              'sells_ai_education': 'sells a course, prompts or training on how to create with AI',
              'brand_deals': 'promotes a brand or sponsor'}
    out = clf(df['text'].tolist(), candidate_labels=list(labels.values()), multi_label=True)
    for name, label in labels.items():
        df['model_' + name] = [int(dict(zip(o['labels'], o['scores']))[label] > 0.5) for o in out]
        agree = (df['model_' + name] == df[name]).mean()
        print(f'{name:20s} agreement with dictionary: {agree:.0%}')
""")

md("""
## 9. Saving and documenting the chain

The coded table is saved for the report and the website. The decisions behind it are part of the method.
""")
code("""
df.drop(columns=['text']).to_csv('coded_influencers.csv', index=False)
""")

md("""
## 10. First findings (to be checked)

1. **The smallest accounts sell the method.** The 7 accounts that sell AI education (courses, prompt packs, bootcamps) have a median of about 11K followers, and none has more than 140K. They also use the most strategies at once (median 3 against 1). Their audience seems to be people who want to become AI creators themselves: the AI influencer is here the advertisement for the tool that made her.
2. **Comment-to-DM belongs to that same economy.** 5 of the 7 accounts with a comment trigger ("SAGA", "START", "LEARN", "STUDIO") sell AI education. The two large accounts that use it (fit_aitana, katsukokoiso.ai) promote a game link and a music video, not a product.
3. **Large accounts show brands and media, not shops.** Between 100K and 1M followers, 44% tag a brand or call themselves ambassador, and many present themselves as music or media projects. A third of all accounts name a studio, agency or company behind them.
4. **The largest accounts show the least.** Two of the four accounts above 1M show no revenue strategy at all in bio or caption. Their income (if any) is not on the page we collected, which is the main limit of this method.

**Decision log (first attempt).** (1) Sample: 40 accounts found by snowball sampling through "suggested for you", biased towards accounts similar to the starting ones. (2) One post per account; four rows have no post link but a profile link, so their "caption" is the latest post we saw. (3) Followers read on 7 Dec 2026. (4) Strategy dictionary proposed by an AI assistant and edited by us; matched on bio + caption, lowercased. (5) Tiers at 10K, 100K and 1M followers. (6) A phone number in one caption was removed before publishing the data.
""")

nb['cells'] = C
nb['metadata'] = {'kernelspec': {'name': 'python3', 'display_name': 'Python 3'}, 'language_info': {'name': 'python'},
                  'colab': {'provenance': []}}
nbf.write(nb, 'notebooks/revenue_analysis.ipynb')
print('written')
