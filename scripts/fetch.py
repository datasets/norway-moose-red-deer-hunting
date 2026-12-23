"""Download Statistics Norway's (SSB) moose, red deer and wild reindeer hunting tables into archive/.
    python3 scripts/fetch.py        (standard library only)

Writes one JSON-stat 2 file per table, as SSB returns it, and sources.json (URLs, queries, bytes, sha256, date):
  moose-by-county.json     06036, felled moose by county since 1889
  red-deer-by-county.json  06037, felled red deer by county since 1892
  moose-age-sex.json       03432, felled moose by age and sex since 1986 (whole country only)
  red-deer-age-sex.json    03434, felled red deer by age and sex since 1986 (whole country only)
  reindeer-age-sex.json    08528, felled wild reindeer by age and sex since 1986 (whole country only)
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
API = "https://data.ssb.no/api/v0/en/table/"


def pick(code, *values):
    return {"code": code, "selection": {"filter": "item", "values": list(values)} if values else {"filter": "all", "values": ["*"]}}


QUERIES = {"moose-by-county.json": ("06036", [pick("Region"), pick("ContentsCode"), pick("Tid")]),
           "red-deer-by-county.json": ("06037", [pick("Region"), pick("ContentsCode"), pick("Tid")]),
           "moose-age-sex.json": ("03432", [pick("Region", "0"), pick("Dyr"), pick("Kjonn"), pick("ContentsCode"), pick("Tid")]),
           "red-deer-age-sex.json": ("03434", [pick("Region", "0"), pick("Dyr"), pick("Kjonn"), pick("ContentsCode"), pick("Tid")]),
           "reindeer-age-sex.json": ("08528", [pick("Region", "V00"), pick("Alder"), pick("Kjonn"), pick("ContentsCode"), pick("Tid")])}


def post(url, query):
    req = urllib.request.Request(url, data=json.dumps(query).encode(), headers={"User-Agent": UA, "Content-Type": "application/json"})
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


ARCHIVE.mkdir(exist_ok=True)
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": []}
for name, (table, q) in QUERIES.items():
    query = {"query": q, "response": {"format": "json-stat2"}}
    data = post(API + table, query)
    d = json.loads(data)
    if d.get("class") != "dataset" or not d["label"].startswith(table):
        raise SystemExit(f"fetch: {table} is not the table expected: {d.get('label')}")
    (ARCHIVE / name).write_bytes(data)
    meta["files"].append({"name": name, "url": API + table, "query": query, "table": d["label"], "updated": d["updated"],
                          "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    print(f"{name}: {len(data)} bytes, last changed by SSB {d['updated']}")
    time.sleep(1)
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
