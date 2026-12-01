"""clearcaption-reddit: search all of Reddit by keyword from Python, without a Reddit account or API key.

Runs on Apify (Reddit Search by ClearCaption), which answers from its own continuously updated copy of Reddit:
no cookies, no OAuth app, no blocked cloud IPs. A post matching several queries is returned (and billed) once.

    pip install clearcaption-reddit       # or just: pip install requests  + copy this file
    export APIFY_TOKEN=...                # free account: https://console.apify.com/sign-up
    from clearcaption_reddit import search
    search("looking for a crm", days=7, match="phrase")
    search(["n8n", "zapier"], subreddits=["SaaS", "startups"], days=30, sort="top")

Pricing: $1.50 per 1,000 unique posts on the Apify Free plan ($1.00 on Gold), plus $0.002 per run.
"""
import json
import os
import sys
import time

import requests

ACTOR = os.environ.get("CLEARCAPTION_REDDIT_ACTOR", "clearcaption~reddit-search")
API = "https://api.apify.com/v2"


class ScrapeError(Exception):
    """The run failed; the message says why. Posts saved before the failure are kept in .items."""

    def __init__(self, msg, items=None):
        super().__init__(msg)
        self.items = items or []


def run(actor_input, token=None, poll=5, timeout=3600):
    """Low level: any input of the actor (README) -> list of post dicts."""
    token = token or os.environ["APIFY_TOKEN"]
    h = {"Authorization": f"Bearer {token}"}
    r = requests.post(f"{API}/acts/{ACTOR}/runs", headers=h, json=actor_input, timeout=60)
    r.raise_for_status()
    rid, t0 = r.json()["data"]["id"], time.time()
    while True:
        st = requests.get(f"{API}/actor-runs/{rid}", headers=h, timeout=60).json()["data"]
        if st["status"] not in ("READY", "RUNNING"):
            break
        if time.time() - t0 > timeout:
            raise ScrapeError(f"run {rid} still running after {timeout}s")
        time.sleep(poll)
    items, off = [], 0
    while True:
        page = requests.get(f"{API}/datasets/{st['defaultDatasetId']}/items", headers=h,
                            params={"offset": off, "limit": 1000, "clean": "true"}, timeout=120).json()
        items += page
        if len(page) < 1000:
            break
        off += 1000
    if st["status"] != "SUCCEEDED":
        raise ScrapeError(f"{st['status']}: {st.get('statusMessage') or ''}".strip(), items)
    return items


def search(queries, subreddits=None, days=7, sort="new", max_items=100, match="all", include_nsfw=False, token=None):
    """Reddit posts matching keyword(s). sort: new | top | comments. match: all (all words) | phrase (exact).
    days: 1-30. Each post has matchedQueries listing every query it matched."""
    qs = [queries] if isinstance(queries, str) else list(queries)
    inp = {"searchQueries": qs, "days": int(days), "sort": sort, "maxItems": int(max_items), "match": match,
           "includeNsfw": bool(include_nsfw)}
    if subreddits:
        subs = [subreddits] if isinstance(subreddits, str) else list(subreddits)
        inp["subreddits"] = [s.removeprefix("r/") if hasattr(s, "removeprefix") else s for s in subs]
    return run(inp, token)


def main(argv=None):
    """CLI: clearcaption-reddit "looking for a crm" --phrase -d 7 | -r SaaS -r startups (JSON lines)"""
    import argparse
    p = argparse.ArgumentParser(prog="clearcaption-reddit", description=__doc__.split("\n")[0])
    p.add_argument("queries", nargs="+")
    p.add_argument("-r", "--subreddit", action="append")
    p.add_argument("-d", "--days", type=int, default=7)
    p.add_argument("-s", "--sort", choices=["new", "top", "comments"], default="new")
    p.add_argument("-n", "--max-items", type=int, default=100)
    p.add_argument("--phrase", action="store_true", help="exact phrase instead of all words")
    a = p.parse_args(argv)
    try:
        rows = search(a.queries, subreddits=a.subreddit, days=a.days, sort=a.sort, max_items=a.max_items,
                      match="phrase" if a.phrase else "all")
    except ScrapeError as e:
        rows = e.items
        print(f"error: {e}", file=sys.stderr)
    for t in rows:
        print(json.dumps(t, ensure_ascii=False))
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
