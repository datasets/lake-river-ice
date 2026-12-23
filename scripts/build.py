#!/usr/bin/env python3
"""Build data/*.csv from NSIDC G01377 (Global Lake and River Ice Phenology Database, Version 1).

Frozen snapshot: reads the two source tables kept in archive/ and makes no network request.
Standard library only. Every row of the source is kept; see README.md for what is flagged.
"""
import csv
import hashlib
import re
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent.parent
SRC = {
    "liag_freeze_thaw_table.csv": "75bfd0fb1ad2f419e3487455c967d243d845cc4c14ef20836888b0869d4dae61",
    "liag_physical_character_table.csv": "0682de9103f35cb6f94e71ff495a45e2b1e68a1f884a42019916d1eb186b62ee",
}
MISSING = "-999"

SUWA = "ARAI1"
SUWA_CODES = {"ARAI1", "ARAK1", "WSTA1", "YATSU1"}
TORNE = "EK26"
CONSTANCE = "EK28"  # before 1963-64 the source lists only the winters in which the lake froze

# Records that overlap with another record (code: (main record, relation)). Checked below.
RELATED = {
    # second copy of the same series, under another spelling or station name
    "ARAK1": ("ARAI1", "duplicate"), "WSTA1": ("ARAI1", "duplicate"),
    "RB34": ("EK20", "duplicate"), "RB31": ("EK18", "duplicate"), "RB19": ("EK11", "duplicate"),
    "RB18": ("EK10", "duplicate"), "RB30": ("EK17", "duplicate"), "RB64": ("JK10", "duplicate"),
    "JK15": ("RB43", "duplicate"), "WRS394": ("RAA5", "duplicate"), "CS1": ("KMS16", "duplicate"),
    "JJM9": ("JD01", "duplicate"), "WRS207": ("MF23", "duplicate"),
    # same lake, but a separate series whose dates differ
    "YATSU1": ("ARAI1", "same_water_body"), "WPS03": ("JD01", "same_water_body"),
    "EK25": ("JK01", "same_water_body"), "VSV10": ("NG2", "same_water_body"),
    "JB1": ("GAH5", "same_water_body"), "JL2": ("MINN35", "same_water_body"),
    "MF203": ("WRS302", "same_water_body"), "ML01": ("ML02", "same_water_body"),
    "JJM29": ("RAA2", "same_water_body"), "JJM32": ("RAA2", "same_water_body"),
    "WPS01": ("JJM25", "same_water_body"), "WRS269": ("WRS296", "same_water_body"),
    # different names, nearly the same dates: probably one set of observations used twice
    "MF11": ("MF98", "same_dates"), "PJD12": ("PJD6", "same_dates"),
    "WRS74": ("WRS50", "same_dates"), "WRS83": ("WRS50", "same_dates"),
}


def read(name, header):
    raw = (ROOT / "archive" / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SRC[name], f"{name} is not the archived snapshot"
    rows = list(csv.DictReader(raw.decode("ascii").splitlines()))
    assert list(rows[0])[: len(header)] == header, list(rows[0])
    return rows


def nice(name):
    name = re.sub(r"\s+", " ", name).strip()
    small = {"AT", "OF", "THE", "NEAR", "ON", "AND", "BETWEEN", "DES", "DE", "DA", "DU", "KM"}
    first = True

    def word(m):
        nonlocal first
        w = m.group(0)
        keep = first
        first = False
        if w in ("DRC", "SE", "SW", "NE", "NW"):
            return w
        if w in small and not keep:
            return w.lower()
        if w.startswith("MC") and len(w) > 3:
            return "Mc" + w[2:].capitalize()
        return w.capitalize()

    return re.sub(r"[A-Z]+(?:'[A-Z]+)?", word, name)


def num(v, digits=2):
    if v in ("", MISSING):
        return ""
    x = round(float(v), digits)
    return str(int(x)) if x == int(x) else str(x)


def day(r, which):
    y, m, d = (r[f"{which}_{k}"] for k in ("year", "month", "day"))
    if MISSING in (y, m, d):
        return None, y != MISSING
    return date(int(y), int(m), int(d)), False


def write(name, fields, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="ascii") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"data/{name}: {len(rows):,} rows")


ft = read("liag_freeze_thaw_table.csv", ["lakecode", "lakename", "lakeorriver", "season", "iceon_year", "iceon_month", "iceon_day", "iceoff_year", "iceoff_month", "iceoff_day", "duration", "latitude", "longitude", "country", "froze", "comments"])
ph = read("liag_physical_character_table.csv", ["lakecode", "lakename", "lakeorriver", "continent", "country", "state"])
assert len(ft) == 37603 and len(ph) == 868
names = {p["lakecode"]: nice(p["lakename"]) for p in ph}
assert len(names) == 868 and set(names) == {r["lakecode"] for r in ft}

out, dates = [], defaultdict(dict)
for r in ft:
    code = r["lakecode"]
    start, end = r["season"].split("-")
    start = int(start)
    assert int(end) == (start + 1) % 10 ** len(end), r["season"]
    froze = {"Y": "yes", "N": "no", "U": "unknown"}[r["froze"]]
    on, on_part = day(r, "iceon")
    off, off_part = day(r, "iceoff")
    days = "" if r["duration"] == MISSING else int(r["duration"])
    if froze != "yes":
        assert not on and not off and days in ("", 0), r
        days = 0 if froze == "no" else ""  # no complete ice cover is 0 days; unknown stays blank
    flags = []
    if code in SUWA_CODES and 1682 <= start <= 1922 and (on or on_part):
        flags.append("unreliable_date")
    if code == CONSTANCE and start < 1963:
        assert froze == "yes"
        flags.append("only_frozen_winters_listed")
    if on_part or off_part:
        flags.append("day_unknown")
    if (on and not date(start, 8, 1) <= on <= date(start + 1, 7, 31)) or (on and off and off < on) or (off and not date(start, 8, 1) <= off <= date(start + 1, 8, 31)):
        flags.append("check_date")
    if on and off and off >= on and days != "" and (days > (off - on).days + 1 or (days == 0 and off > on)):
        flags.append("check_ice_days")
    for kind, d in (("on", on), ("off", off)):
        if d:
            dates[code][(start, kind)] = d
    out.append({
        "lake_code": code, "name": names[code], "type": {"L": "lake", "R": "river"}[r["lakeorriver"]],
        "country": nice(r["country"]), "latitude": num(r["latitude"]), "longitude": num(r["longitude"]),
        "season": f"{start}-{(start + 1) % 100:02d}", "winter_start": start, "froze": froze,
        "ice_on": on.isoformat() if on else "", "ice_off": off.isoformat() if off else "",
        "ice_off_day": (off - date(start, 12, 31)).days if off else "", "ice_days": days,
        "flag": ";".join(flags), "comment": "" if r["comments"] == MISSING else r["comments"].strip(),
    })
out.sort(key=lambda r: (r["lake_code"], r["winter_start"]))
assert len({(r["lake_code"], r["winter_start"]) for r in out}) == len(out)
assert Counter(r["froze"] for r in out) == {"yes": 37178, "no": 405, "unknown": 20}
by = defaultdict(list)
for r in out:
    by[r["lake_code"]].append(r)


# Which records repeat another one? Every pair with 20 or more shared dates, five in six of them identical, must be listed.
def same(a, b):
    shared = dates[a].keys() & dates[b].keys()
    return len(shared), sum(dates[a][k] == dates[b][k] for k in shared) / len(shared) if shared else 0


found = set()
for a, b in combinations(sorted(by), 2):
    n, share = same(a, b)
    if n >= 20 and share >= 5 / 6:
        found.add(frozenset((a, b)))
group = lambda c: RELATED[c][0] if c in RELATED else c
assert all(group(a) == group(b) for a, b in map(tuple, found)), [sorted(p) for p in found]
for code, (main, rel) in RELATED.items():
    n, share = same(code, main)
    assert (rel == "same_water_body") == (not (n >= 20 and share >= 5 / 6)), (code, main, n, share)
    assert main not in RELATED

write("freeze-thaw.csv", list(out[0]), out)

bodies = []
for p in sorted(ph, key=lambda p: p["lakecode"]):
    code, rows = p["lakecode"], by[p["lakecode"]]
    c = Counter(r["froze"] for r in rows)
    main, rel = RELATED.get(code, ("", ""))
    depth = "" if p["max_depth"].startswith("-") else num(p["max_depth"])  # one lake is given -578 m
    bodies.append({
        "lake_code": code, "name": names[code], "type": rows[0]["type"], "country": rows[0]["country"],
        "region": "" if p["state"] in (MISSING, "-") else p["state"].strip(),
        "latitude": num(p["lat_decimal"]), "longitude": num(p["lon_decimal"]), "elevation_m": num(p["elevation"]),
        "mean_depth_m": num(p["mean_depth"]), "max_depth_m": depth, "surface_area_km2": num(p["surface_area"], 3),
        "first_season": rows[0]["season"], "last_season": rows[-1]["season"], "winters_listed": len(rows),
        "winters_frozen": c["yes"], "winters_ice_free": c["no"], "winters_unknown": c["unknown"],
        "related_to": main, "relation": rel,
    })
write("water-bodies.csv", list(bodies[0]), bodies)

# Lake Suwa: share of winters with a reading in which it did not freeze. Unknown winters are left out of both counts.
suwa = by[SUWA]
assert [r["winter_start"] for r in suwa] == list(range(1443, 2020))
periods = [(1443, 1499)] + [(y, y + 49) for y in range(1500, 2000, 50)] + [(2000, 2019)]
rows = []
for a, b in periods:
    c = Counter(r["froze"] for r in suwa if a <= r["winter_start"] <= b)
    known = c["yes"] + c["no"]
    rows.append({"period": f"{a}-{b}", "first_winter": a, "last_winter": b, "winters_known": known, "winters_unknown": c["unknown"], "ice_free_winters": c["no"], "ice_free_percent": round(100 * c["no"] / known, 1)})
assert sum(r["ice_free_winters"] for r in rows) == 46 and (rows[-1]["ice_free_winters"], rows[-1]["winters_known"]) == (11, 20)
write("lake-suwa-ice-free.csv", list(rows[0]), rows)

# Torne river break-up with a 30-spring trailing average.
torne = by[TORNE]
assert [r["winter_start"] for r in torne] == list(range(1692, 2013)) and all(r["ice_off"] for r in torne)
rows = [{"year": r["winter_start"] + 1, "ice_off": r["ice_off"], "ice_off_day": r["ice_off_day"], "average_30_years": round(mean(x["ice_off_day"] for x in torne[i - 29: i + 1]), 1) if i >= 29 else ""} for i, r in enumerate(torne)]
write("torne-river-breakup.csv", list(rows[0]), rows)

# Long records: 100 or more winters from first to last, ice days known in 80% of them, last winter 2000-01 or later.
rows = []
for code, rs in by.items():
    k = [r for r in rs if r["ice_days"] != ""]
    if code in RELATED or not k:
        continue
    span = k[-1]["winter_start"] - k[0]["winter_start"] + 1
    if span < 100 or len(k) < 0.8 * span or k[-1]["winter_start"] < 2000:
        continue
    slope = median((b["ice_days"] - a["ice_days"]) / (b["winter_start"] - a["winter_start"]) for a, b in combinations(k, 2))
    f, l = mean(r["ice_days"] for r in k[:30]), mean(r["ice_days"] for r in k[-30:])
    rows.append({"lake_code": code, "name": names[code], "country": rs[0]["country"], "first_season": k[0]["season"], "last_season": k[-1]["season"], "winters_known": len(k), "first_30_ice_days": round(f, 1), "last_30_ice_days": round(l, 1), "change_days": round(l - f, 1), "trend_days_per_century": round(100 * slope, 1)})
write("long-records.csv", list(rows[0]), rows)
print("long records:", len(rows), "shorter:", sum(r["change_days"] < 0 and r["trend_days_per_century"] < 0 for r in rows), "median change:", median(r["change_days"] for r in rows))
print("flags:", Counter(f for r in out for f in r["flag"].split(";") if f), "relations:", Counter(r for _, r in RELATED.values()))
