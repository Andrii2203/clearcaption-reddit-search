"""Offline test ($0): fake Apify API -> checks inputs, polling, paging, errors. Run: python test_offline.py"""
import clearcaption_reddit as cr


class R:
    def __init__(self, data):
        self._d = data

    def json(self):
        return self._d

    def raise_for_status(self):
        pass


calls = []
state = {"status": "SUCCEEDED", "polls": 0, "n": 2500}


def post(url, headers=None, json=None, timeout=None):
    calls.append(("POST", url, json))
    return R({"data": {"id": "RUN1"}})


def get(url, headers=None, params=None, timeout=None):
    calls.append(("GET", url, params))
    if url.endswith("/actor-runs/RUN1"):
        state["polls"] += 1
        st = "RUNNING" if state["polls"] < 2 else state["status"]
        return R({"data": {"status": st, "defaultDatasetId": "DS", "statusMessage": "copy unavailable"}})
    off = params["offset"]
    return R([{"id": str(i)} for i in range(off, min(off + params["limit"], state["n"]))])


cr.requests.post, cr.requests.get, cr.time.sleep = post, get, lambda s: None
ok = 0
rows = cr.search("looking for a crm", days=7, match="phrase", max_items=2500, token="T")
ok += calls[0][2] == {"searchQueries": ["looking for a crm"], "days": 7, "sort": "new", "maxItems": 2500, "match": "phrase", "includeNsfw": False}
ok += len(rows) == 2500 and len({r["id"] for r in rows}) == 2500          # 3 dataset pages, no loss
calls.clear(); state.update(polls=0, n=40)
cr.search(["n8n", "zapier"], subreddits=["r/SaaS", "startups"], days=30, sort="top", token="T")
ok += calls[0][2]["subreddits"] == ["SaaS", "startups"] and calls[0][2]["searchQueries"] == ["n8n", "zapier"] and calls[0][2]["sort"] == "top"
ok += "clearcaption~reddit-search" in calls[0][1]
calls.clear(); state.update(polls=0, n=7, status="FAILED")
try:
    cr.search("x", token="T"); err = None
except cr.ScrapeError as e:
    err = e
ok += err is not None and len(err.items) == 7 and "copy unavailable" in str(err)   # partial data kept
print(f"PASSED {ok} of 5")
