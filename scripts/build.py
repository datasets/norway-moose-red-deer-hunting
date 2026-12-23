"""Build data/*.csv from Statistics Norway's (SSB) hunting tables in archive/.
    python3 scripts/build.py        (standard library only)

national.csv    animals shot in Norway by species and hunting season: moose since 1889, red deer since 1892, wild
                reindeer since 1986
by-age-sex.csv  the same by age and sex since 1986, without totals, so rows can be added up
by-county.csv   moose and red deer by county, for the counties that existed at the time, each with the larger area
                (the counties of 2020-2023) it belongs to, so that seasons can be compared

A hunting season runs from 1 April to 31 March. SSB labels reindeer by the year of the autumn hunt; here 2026 becomes
2026-2027, like the other two. SSB publishes moose and red deer figures in March and final ones about ten weeks later
without marking them in the table, so the newest season counts as preliminary while the table was last changed before mid-May.

Stops if SSB's codes, labels or list of counties change, a season is missing, history gets shorter, a county that did
not exist has a figure, parts don't add up to totals, or the counties stop adding up to the country in a new season.
"""
import csv, itertools, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
# SSB code: (SSB label, name used here, area, first season's start year, last season's start year)
COUNTIES = {
    "01": ("Østfold (-2019)", "Østfold", "Viken", 0, 2019), "02": ("Akershus (-2019)", "Akershus", "Viken", 0, 2019),
    "03": ("Oslo - Oslove", "Oslo", "Oslo", 0, 9999), "04": ("Hedmark (-2019)", "Hedmark", "Innlandet", 0, 2019),
    "05": ("Oppland (-2019)", "Oppland", "Innlandet", 0, 2019), "06": ("Buskerud (-2019)", "Buskerud", "Viken", 0, 2019),
    "07": ("Vestfold (-2019)", "Vestfold", "Vestfold og Telemark", 0, 2019), "08": ("Telemark (-2019)", "Telemark", "Vestfold og Telemark", 0, 2019),
    "09": ("Aust-Agder (-2019)", "Aust-Agder", "Agder", 0, 2019), "10": ("Vest-Agder (-2019)", "Vest-Agder", "Agder", 0, 2019),
    "11": ("Rogaland", "Rogaland", "Rogaland", 0, 9999), "12": ("Hordaland (-2019)", "Hordaland", "Vestland", 0, 2019),
    "14": ("Sogn og Fjordane (-2019)", "Sogn og Fjordane", "Vestland", 0, 2019), "15": ("Møre og Romsdal", "Møre og Romsdal", "Møre og Romsdal", 0, 9999),
    "16": ("Sør-Trøndelag (-2017)", "Sør-Trøndelag", "Trøndelag", 0, 2017), "17": ("Nord-Trøndelag (-2017)", "Nord-Trøndelag", "Trøndelag", 0, 2017),
    "18": ("Nordland - Nordlánnda", "Nordland", "Nordland", 0, 9999), "19": ("Troms - Romsa (-2019)", "Troms", "Troms og Finnmark", 0, 2019),
    "20": ("Finnmark - Finnmárku (-2019)", "Finnmark", "Troms og Finnmark", 0, 2019),
    "30": ("Viken (2020-2023)", "Viken", "Viken", 2020, 2023), "31": ("Østfold", "Østfold", "Viken", 2024, 9999),
    "32": ("Akershus", "Akershus", "Viken", 2024, 9999), "33": ("Buskerud", "Buskerud", "Viken", 2024, 9999),
    "34": ("Innlandet", "Innlandet", "Innlandet", 2020, 9999), "38": ("Vestfold og Telemark (2020-2023)", "Vestfold og Telemark", "Vestfold og Telemark", 2020, 2023),
    "39": ("Vestfold", "Vestfold", "Vestfold og Telemark", 2024, 9999), "40": ("Telemark", "Telemark", "Vestfold og Telemark", 2024, 9999),
    "42": ("Agder", "Agder", "Agder", 2020, 9999), "46": ("Vestland", "Vestland", "Vestland", 2020, 9999),
    "50": ("Trøndelag - Trööndelage", "Trøndelag", "Trøndelag", 2018, 9999),
    "54": ("Troms og Finnmark - Romsa ja Finnmárku (2020-2023)", "Troms og Finnmark", "Troms og Finnmark", 2020, 2023),
    "55": ("Troms - Romsa - Tromssa", "Troms", "Troms og Finnmark", 2024, 9999), "56": ("Finnmark - Finnmárku - Finmarkku", "Finnmark", "Troms og Finnmark", 2024, 9999)}
NEVER = {"13": "Bergen (-1971)", "21": "Svalbard", "22": "Jan Mayen", "23": "The Continental Shelf", "25": "Abroad", "26": "Ocean areas",
         "88": "Not resident in Norway", "99": "County not stated"}  # always zero in both tables
AGES = {"01a": ("Calf", "Calf"), "02a": ("Yearlings", "Yearling"), "03a": ("Older", "Older")}
SEXES = {"1a": ("Males", "Male"), "2a": ("Females", "Female")}
# Counties minus country in SSB's own tables, checked by hand. 1974-1975: the county figures repeat those of 1975-1976, so they are left out.
KNOWN_GAPS = {("Moose", 1895): 59, ("Moose", 1896): -92, ("Moose", 1974): 1637}
# Subtotals by age or sex in SSB's tables that differ from their own parts. The six groups used here always add up to the total.
SUBTOTALS_OFF = {("Moose", 1995): {"1a": 1, "2a": -1, "03a": -2}, ("Moose", 1997): {"03a": -1}, ("Moose", 1998): {"02a": -1},
                 ("Wild reindeer", 1996): {"1a": 30, "2a": -30}}
COPIED = {("Moose", 1974)}
MOOSE, DEER, REINDEER = "Moose", "Red deer", "Wild reindeer"
SINCE = {MOOSE: 1889, DEER: 1892, REINDEER: 1986}


def stop(msg):
    raise SystemExit(f"build: {msg}")


def load(name, dims):
    d = json.loads((ROOT / "archive" / name).read_text(encoding="utf-8"))
    if d["id"] != dims:
        stop(f"{name}: dimensions changed: {d['id']}")
    codes = [sorted(d["dimension"][k]["category"]["index"], key=d["dimension"][k]["category"]["index"].get) for k in dims]
    keys = list(itertools.product(*codes))
    if len(keys) != len(d["value"]):
        stop(f"{name}: {len(d['value'])} values for {len(keys)} cells")
    v = {}
    for i, (k, x) in enumerate(zip(keys, d["value"])):
        mark = d.get("status", {}).get(str(i))
        if x is None and mark == "-":  # SSB's sign for nil
            x = 0
        elif mark or not isinstance(x, int) or x < 0:
            stop(f"{name}: blank, flagged or impossible figure at {k}: {x} {mark}")
        v[k] = x
    return v, codes, {k: d["dimension"][k]["category"]["label"] for k in dims}, d["updated"]


def seasons(name, codes, first, newest):
    """Start year of each season label, checked to run without gaps from first to at least newest."""
    out = {}
    for t in codes:
        y = int(t[:4])
        if t not in (f"{y}-{y + 1}", str(y)):
            stop(f"{name}: unexpected season {t}")
        out[t] = y
    if list(out.values()) != list(range(first, max(out.values()) + 1)) or max(out.values()) < newest:
        stop(f"{name}: seasons missing: {codes[0]} to {codes[-1]}")
    return out


season = lambda y: f"{y}-{y + 1}"
national, county, agesex = [], [], []
for species, name, measure in ((MOOSE, "moose-by-county.json", "Elg"), (DEER, "red-deer-by-county.json", "Hjort")):
    v, (regions, measures, times), lab, updated = load(name, ["Region", "ContentsCode", "Tid"])
    want = {"0": "The whole country", **{c: x[0] for c, x in COUNTIES.items()}, **NEVER}
    if lab["Region"] != want or measures != [measure]:
        stop(f"{name}: counties or measure changed: {set(lab['Region'].items()) ^ set(want.items())} {measures}")
    T = seasons(name, times, SINCE[species], 2025)
    last = max(T.values())
    for t, y in T.items():
        total = v["0", measure, t]
        status = "preliminary" if y == last and updated[:10] < f"{y + 1}-05-15" else "final"
        national.append([species, season(y), y, total, status, "all known deaths" if y < 1952 else "legal hunting"])
        there = {c for c, x in COUNTIES.items() if x[3] <= y <= x[4]}
        for c in regions:
            if c != "0" and c not in there and v[c, measure, t]:
                stop(f"{name}: {lab['Region'][c]} has a figure in {t}, when it did not exist")
        gap = sum(v[c, measure, t] for c in there) - total
        if gap != KNOWN_GAPS.get((species, y), 0):
            stop(f"{name}: counties minus country is {gap} in {t}")
        for c in sorted(there, key=lambda c: (COUNTIES[c][2], COUNTIES[c][1])):
            county.append([species, season(y), y, c, COUNTIES[c][1], COUNTIES[c][2], "" if (species, y) in COPIED else v[c, measure, t], status])

totals = {(r[0], r[2]): r[3] for r in national}
for species, name, region, age, gaps in ((MOOSE, "moose-age-sex.json", "0", "Dyr", {}), (DEER, "red-deer-age-sex.json", "0", "Dyr", {2010: 73}),
                                         (REINDEER, "reindeer-age-sex.json", "V00", "Alder", {})):
    v, (_, _, _, measures, times), lab, updated = load(name, ["Region", age, "Kjonn", "ContentsCode", "Tid"])
    if lab[age] != {"00a": "Total", **{k: x[0] for k, x in AGES.items()}} or lab["Kjonn"] != {"0": "Both sexes", **{k: x[0] for k, x in SEXES.items()}} or measures != ["Feltedyr"]:
        stop(f"{name}: age, sex or measure changed: {lab[age]} {lab['Kjonn']} {measures}")
    for t, y in seasons(name, times, 1986, 2026 if species == REINDEER else 2025).items():
        g = lambda a, s: v[region, a, s, "Feltedyr", t]
        off = {s: g("00a", s) - sum(g(a, s) for a in AGES) for s in SEXES} | {a: g(a, "0") - sum(g(a, s) for s in SEXES) for a in AGES}
        off = {k: n for k, n in off.items() if n}
        if g("00a", "0") != sum(g(a, s) for a in AGES for s in SEXES) or off != SUBTOTALS_OFF.get((species, y), {}):
            stop(f"{name}: ages and sexes don't add up in {t}: {off}")
        if species == REINDEER:
            national.append([species, season(y), y, g("00a", "0"), "final", "legal hunting"])
        elif g("00a", "0") - totals[species, y] != gaps.get(y, 0):
            stop(f"{name}: total for {t} is {g('00a', '0')}, but {totals[species, y]} in the county table")
        agesex += [[species, season(y), y, AGES[a][1], SEXES[s][1], g(a, s)] for a in AGES for s in SEXES]


def write(name, header, rows):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"data/{name}: {len(rows)} rows")


write("national.csv", ["species", "season", "start_year", "animals_shot", "status", "coverage"], national)
write("by-age-sex.csv", ["species", "season", "start_year", "age", "sex", "animals_shot"], agesex)
write("by-county.csv", ["species", "season", "start_year", "county_code", "county", "area", "animals_shot", "status"], county)
for s in SINCE:
    r = [x for x in national if x[0] == s][-1]
    print(f"{s}: {r[3]} in {r[1]} ({r[4]})")
