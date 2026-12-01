# clearcaption-reddit — search all of Reddit by keyword, no Reddit account

Python client and CLI for [Reddit Search by ClearCaption](https://apify.com/clearcaption/reddit-search) on Apify.
It answers from its own continuously updated copy of Reddit, so you need **no Reddit login, no cookies, no OAuth app, no proxies**.

- Global keyword search across all subreddits (posts since 29 Nov 2026, growing every minute).
- Subreddit search up to 30 days back.
- A post that matches several of your queries is returned **once**, with `matchedQueries` — and billed once.
- Sort by newest, most upvoted or most comments.

## Install
```bash
pip install requests          # then copy clearcaption_reddit.py, or: pip install clearcaption-reddit (PyPI, coming)
export APIFY_TOKEN=...        # free account: https://console.apify.com/sign-up
```

## Python
```python
from clearcaption_reddit import search

leads = search("looking for a crm", days=7, match="phrase")
top = search(["n8n", "zapier"], subreddits=["SaaS", "startups"], days=30, sort="top", max_items=300)
for p in leads:
    print(p["createdAt"], p["subreddit"], p["title"], p["permalink"])
```

## CLI (JSON lines)
```bash
python clearcaption_reddit.py "looking for a crm" --phrase -d 7 > leads.jsonl
python clearcaption_reddit.py pricing -r SaaS -r startups -d 30 -s top
```

## Output fields
`id, title, body, author, subreddit, createdAt, score, numComments, url, permalink, flair, nsfw, matchedQueries, scoreUpdatedAt`.
Scores are captured about an hour after a post appears and are not refreshed later.

## AI agents (MCP)
Use the Actor as an MCP tool: `https://mcp.apify.com?tools=clearcaption/reddit-search`

## Price
$1.50 per 1,000 unique posts on the Apify Free plan ($1.25 Bronze, $1.10 Silver, $1.00 Gold+), plus $0.002 per run. Billed by Apify; no subscription.

## Test
`python test_offline.py` — fake Apify API, no token, no cost.

MIT license.
