import json
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

from .config import DOCS, INDICATORS, RAW, UA

IEG_URL = "https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice"
PROJECTS_URL = "https://search.worldbank.org/api/v3/projects"
WDS_URL = "https://search.worldbank.org/api/v3/wds"
REVIEW_TYPES = ["Implementation Completion Report Review", "Implementation Completion and Results Report"]


def get(url, params=None, tries=4, **kw):
    for i in range(tries):
        try:
            r = requests.get(url, params=params, timeout=180, **kw)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def ieg_ratings():
    f = RAW / "ieg_ratings.json"
    if not f.exists():
        params = {"datasetId": "DS00053", "resourceId": "RS00049", "top": 20000, "type": "json"}
        f.write_text(json.dumps(get(IEG_URL, params).json()["data"]))
    return pd.read_json(f, dtype=False)


def projects(ids, batch=20):
    f = RAW / "projects_full.json"
    cache = json.loads(f.read_text()) if f.exists() else {}
    todo = [i for i in ids if i not in cache]
    for n, i in enumerate(range(0, len(todo), batch)):
        chunk = todo[i:i + batch]
        found = get(PROJECTS_URL, {"format": "json", "id": ",".join(chunk), "fl": "*", "rows": batch}).json()["projects"]
        cache.update({p: found.get(p) for p in chunk})
        if n % 10 == 9 or i + batch >= len(todo):
            f.write_text(json.dumps(cache))
    return cache


def doc_lists(ids, workers=4):
    f = RAW / "doc_lists.json"
    cache = json.loads(f.read_text()) if f.exists() else {}
    todo = [i for i in ids if i not in cache]

    def one(pid):
        r = get(WDS_URL, {"format": "json", "proid": pid, "rows": 100, "fl": "docty,txturl,docdt"}).json()
        return pid, [d for d in r.get("documents", {}).values() if isinstance(d, dict) and "docty" in d]

    for i in range(0, len(todo), 200):
        with ThreadPoolExecutor(workers) as ex:
            cache.update(dict(ex.map(one, todo[i:i + 200])))
        f.write_text(json.dumps(cache))
    return cache


def pick_reviews(lists):
    pick = {}
    for pid, docs in lists.items():
        for kind in REVIEW_TYPES:
            found = sorted((d for d in docs if d["docty"] == kind and d.get("txturl")), key=lambda d: d.get("docdt", ""))
            if found:
                pick[pid] = (kind, found[-1]["txturl"])
                break
    return pick


def review_texts(pick, workers=3):
    DOCS.mkdir(parents=True, exist_ok=True)

    def one(item):
        pid, (kind, url) = item
        out = DOCS / f"{pid}.txt"
        if not out.exists():
            r = requests.get(url.replace("http://", "https://"), headers=UA, timeout=180)
            out.write_text(r.text if r.ok else "")
            time.sleep(0.3)
        return pid, kind, out.stat().st_size

    with ThreadPoolExecutor(workers) as ex:
        return pd.DataFrame(ex.map(one, pick.items()), columns=["project_id", "doc_type", "chars"])


def indicators(start=1985, end=2025):
    f = RAW / "indicators.csv"
    if not f.exists():
        rows = []
        for code in INDICATORS:
            params = {"format": "json", "per_page": 30000, "date": f"{start}:{end}"}
            if code.startswith("GOV_WGI"):
                params["source"] = 3
            data = get(f"https://api.worldbank.org/v2/country/all/indicator/{code}", params).json()
            rows += [{"iso3": r["countryiso3code"], "year": int(r["date"]), "indicator": code, "value": r["value"]}
                     for r in data[1] if r["countryiso3code"]]
        pd.DataFrame(rows).to_csv(f, index=False)
    return pd.read_csv(f)


def countries():
    f = RAW / "countries.csv"
    if not f.exists():
        data = get("https://api.worldbank.org/v2/country", {"format": "json", "per_page": 400}).json()[1]
        pd.DataFrame([{"iso3": c["id"], "iso2": c["iso2Code"], "name": c["name"], "income": c["incomeLevel"]["value"],
                       "lending": c["lendingType"]["value"]} for c in data]).to_csv(f, index=False)
    return pd.read_csv(f, keep_default_na=False)
