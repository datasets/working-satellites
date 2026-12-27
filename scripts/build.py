#!/usr/bin/env python3
"""Every satellite still working, from Jonathan McDowell's General Catalog of Artificial Space Objects (GCAT). Standard library only.

python3 scripts/build.py                      fetch the active list and the list of organisations, build data/
python3 scripts/build.py ACTIVE.tsv ORGS.tsv  use downloaded copies
"""
import collections, csv, datetime, re, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
BASE = "https://planet4589.org/space/gcat/tsv/"
HEAD = "JCAT Piece Name LaunchDate LState Owner OwnState UNState Manu ManuState LaunchMass DryMass Class Category TF MVR Perigee Apogee Inc GeoLong OpOrbit".split()
# plain names for the largest owners; the rest use the catalogue's own
OWNER = {"SPXS": "SpaceX", "ONEWEBE": "Eutelsat OneWeb", "KUIP": "Amazon", "SFSSC": "US Space Force", "AFSMC": "US Space Force", "SMC": "US Space Force", "NROC": "US National Reconnaissance Office", "ZXW": "China SatNet", "YUANX": "Shanghai Spacecom", "JHB": "Chinese military", "PLAN": "Planet", "SDA": "US Space Development Agency", "IRIDS": "Iridium"}
FLEET = {"ONEWEB": "Eutelsat OneWeb", "NRO": "US National Reconnaissance Office", "ZZB": "Chinese military"}  # one owner, several codes over time
COUNTRY = {"US": "United States", "UK": "United Kingdom", "RU": "Russia", "SU": "Soviet Union", "CN": "China", "TR": "Türkiye", "KR": "South Korea", "KP": "North Korea", "TW": "Taiwan", "HK": "Hong Kong", "I-EU": "European Union", "I-ESA": "European Space Agency", "CZ": "Czechia"}
TIDY = {"Phillipines": "Philippines", "Balaeric Is.": "Spain", "Solomon Is.": "Solomon Islands", "UAE": "United Arab Emirates", "ARABSAT": "Arabsat (several countries)", "EUMETSAT": "Eumetsat (several countries)", "INMARSAT": "Inmarsat (several countries)", "RASCOM": "Rascom (several countries)"}
PURPOSE = {"COM": "Communications", "IMG": "Taking pictures", "IMG-R": "Radar images", "TECH": "Testing technology", "NAV": "Navigation", "SIG": "Listening in", "MET": "Weather", "MET-RO": "Weather", "SCI": "Science", "EOSCI": "Earth science", "AST": "Astronomy", "PLAN": "Deep space", "SS": "Human spaceflight", "EW": "Missile warning", "WEAPON": "Weapon", "GEOD": "Measuring Earth's shape", "EDU": "Education", "CAL": "Calibration", "BIO": "Biology", "INF": "Infrastructure", "MGRAV": "Microgravity", "MISC": "Other", "TARG": "Target", "RV": "Re-entry craft"}
KIND = {"A": "university, amateur or non-profit", "B": "company", "C": "civil government", "D": "military or intelligence"}
MONTH = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}

def fetch(path):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": "DataHub (+https://datahub.io)"}), timeout=120) as r: return r.read()
        except OSError:
            if i == 4: raise
            time.sleep(15 * (i + 1))
given = sys.argv[1:]
act, org = ([Path(p).read_bytes() for p in given] if len(given) == 2 else [fetch("derived/active.tsv"), fetch("tables/orgs.tsv")])
def table(b):
    lines = b.decode("utf-8", "replace").split("\n"); head = lines[0].lstrip("#").split("\t")
    when = re.search(r"Updated (\d{4}) (\w{3}) +(\d+)", lines[1]); date = datetime.date(int(when[1]), MONTH[when[2]], int(when[3])).isoformat()
    return head, date, [dict(zip(head, (c.strip() for c in l.split("\t")))) for l in lines[2:] if l and l[0] != "#"]
head, date, rows = table(act); assert head == HEAD, ("columns changed", head)
orgs = {r["Code"]: r for r in table(org)[2]}
def name(code):
    o = orgs.get(code, {}); return OWNER.get(code) or FLEET.get(o.get("UCode")) or next((" ".join(o[k].split()) for k in ("EName", "Name", "ShortName") if o.get(k, "-") not in ("-", "")), code)
def country(code):
    o = orgs.get(code, {}); n = COUNTRY.get(code) or next((o[k] for k in ("ShortEName", "ShortName") if o.get(k, "-") not in ("-", "")), code); return TIDY.get(n, n)
num = lambda v: f"{float(v):g}" if re.fullmatch(r"-?\d+(\.\d+)?", v) else ""
out = []
for r in rows:
    d = re.match(r"(\d{4}) (\w{3})(?: +(\d+))?", r["LaunchDate"]); assert d, r
    first = r["Category"].split("/")[0].strip("?* "); assert r["Class"][0] in KIND, r
    out.append({"id": r["JCAT"], "name": r["Name"], "launch_date": f"{d[1]}-{MONTH[d[2]]:02}-{int(d[3]):02}" if d[3] else "", "launch_year": d[1], "owner": name(r["Owner"]), "owner_country": country(r["OwnState"]), "owner_kind": KIND[r["Class"][0]], "built_by": name(r["Manu"]), "purpose": PURPOSE.get(first, "Other") + (" (uncertain)" if "?" in r["Category"].split("/")[0] else ""),
                "status": "zombie" if r["TF"] == "Z" else "working beyond Earth orbit" if r["TF"] == "E" or r["OpOrbit"] in ("EEO", "CLO") else "working", "can_change_orbit": "yes" if r["MVR"] == "M" else "", "lowest_km": num(r["Perigee"]), "highest_km": num(r["Apogee"]), "tilt_degrees": num(r["Inc"]), "launch_mass_kg": num(r["LaunchMass"])})
assert len(out) > 10000 and len({r["id"] for r in out}) == len(out), len(out)
def write(file, rows):
    with open(ROOT / "data" / file, "w", newline="", encoding="utf-8") as h: w = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(file, len(rows))
write("satellites.csv", sorted(out, key=lambda r: r["id"]))
live = [r for r in out if r["status"] != "zombie"]
def tally(key, extra):
    c = collections.Counter(r[key] for r in live)
    return [{key: k, **extra(k), "satellites": n, "share_percent": f"{100 * n / len(live):.2f}"} for k, n in sorted(c.items(), key=lambda t: (-t[1], t[0]))]
own = {r["owner"]: r["owner_country"] for r in live}
write("owners.csv", tally("owner", lambda k: {"owner_country": own[k]}))
write("countries.csv", tally("owner_country", lambda k: {}))
f = ROOT / "data" / "history.csv"; hist = {r["date"]: r for r in csv.DictReader(open(f, encoding="utf-8"))} if f.exists() else {}
hist[date] = {"date": date, "working": len(live), "spacex": sum(r["owner"] == "SpaceX" for r in live), "zombies": len(out) - len(live)}
write("history.csv", [hist[d] for d in sorted(hist)])
