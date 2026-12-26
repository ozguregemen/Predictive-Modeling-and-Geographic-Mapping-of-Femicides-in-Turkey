"""Build anonymous public tables from the existing Turkish merge. Python 3.10+."""
import csv
from bisect import bisect_right
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs" / "data"
SOURCE = "merged_femicide_df_fixed_turkish.csv"
POPULATION = "population_data_2008-2023_cleaned.csv"
MIN_CELL = 5
MIN_CITY = 100
# Nested within the published age groups. No provincial or annual detail.
AGE_STARTS = [0, 6, 12, 18, 22, 26, 31, 36, 41, 46, 51, 56, 61, 66, 71, 76, 81]
BINS = {"age": 8, "adult": 3, "relation": 6, "protection": 3,
        "status": 6, "reason": 6, "month": 12, "season": 4}


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        for num, row in enumerate(csv.DictReader(stream, strict=True), 2):
            if None in row or None in row.values():
                raise ValueError(f"{name} / {num} sütun sayısı hatalı")
            yield row


def key(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s.strip().casefold())
                   if not unicodedata.combining(ch)).replace("ı", "i")


def age_group(value):
    age = key(value)
    if age in ("resit degil", "<18"):
        return 0
    if age in ("resit", "resi", r"re\x13sit", ">18"):
        return 6  # adult, exact age unavailable
    if not age.isdecimal() or int(age) > 120:
        return 7
    return sum(int(age) >= edge for edge in (18, 26, 36, 46, 56))


def protection(value):
    label = key(value)
    if label == "yok":
        return 1
    if re.match(r"^(var\b|korunma talebi var\b|taleb var\b)", label):
        return 0
    return 2


def category(value, groups):
    text = key(value).replace(r"\xa0", " ")
    if not text or text.startswith(("tespit", "tesbit", "bilinm", "unknown", "belirtil", "none", "http")):
        return 5
    return next((i for i, group in enumerate(groups) if text in group.split("|")), 4)


RELATION = [
    "kocasi|esi|dini nikahli kocasi|dini nikahli esi|sevgilisi|erkek arkadasi|nisanlisi",
    "eski kocasi|eski esi|eski sevgilisi|eski erkek arkadasi|eski nisanlisi",
    "babasi|oglu|akrabasi|akraba|damadi|erkek kardesi|abisi|kardesi|kayinpederi|enistesi|torunu|amcasi|uvey oglu|kayinbiraderi",
    "tanidigi birisi|tanidigi birileri|tanidigi biri|tanidigi bir erkek|arkadasi|komsusu"]
STATUS = ["tutuklu|tutuklandi|tutuku", "araniyor|kacak|yakalanamadi|yakalama karari",
          "sorusturma suruyor|sorusturma suruyo|sorusturma|dava suruyor|yargilaniyor",
          "intihar|intihar etti"]
REASON = ["tartisma", "bosanma talebi|ayrilma talebi|kadinin ayrilma/ bosanma istegi|bosanma|ayrilik",
          "kiskanclik|aldatilma suphesi|aldatma suphesi",
          "reddedilme|reddetme|erkegin reddedilmesi|erkegin barisma isteginin reddedilmesi"]


def classify(row, month):
    age = age_group(row["Age"])
    return dict(age=age, adult=0 if age == 0 else 2 if age == 7 else 1,
                relation=category(row["Relation with murderer"], RELATION),
                protection=protection(row["Request for protection"]),
                status=category(row["Murderer status"], STATUS),
                reason=category(row["Reason"], REASON), month=month-1, season=(month % 12)//3)


def safe(vector):
    return all(x == 0 or x >= MIN_CELL for x in vector)


def release(vectors):
    """Withhold whole distributions. Check residuals against published margins."""
    total = list(map(sum, zip(*vectors)))
    if not safe(total):
        raise ValueError("Ulusal toplamda küçük hücre var. Grupları genişletin.")
    visible = [safe(v) for v in vectors]
    # A total minus every released year must also be safe.
    while True:
        residual = [n - sum(v[i] for v, ok in zip(vectors, visible) if ok)
                    for i, n in enumerate(total)]
        small = [i for i, n in enumerate(residual) if 0 < n < MIN_CELL]
        if not small:
            break
        idx = max((j for j, ok in enumerate(visible) if ok),
                  key=lambda j: sum(vectors[j][i] for i in small))
        visible[idx] = False
    return dict(total=total, annual=[v if ok else None for v, ok in zip(vectors, visible)])


def read_map():
    geo = json.loads((ROOT / "tr-cities-utf8.json").read_text(encoding="utf8"))
    names = {key(f["properties"]["name"]): f["properties"]["name"] for f in geo["features"]}
    if not all(re.fullmatch(r"[A-Za-zİıÇçÖöŞşÜüĞğ]+", name) for name in names.values()):
        raise ValueError("İl adlarını kontrol edin")
    if len(names) != 81 or len(geo["features"]) != 81:
        raise ValueError("81 farklı il bekleniyor")
    def rounded(arr):
        if isinstance(arr[0], list):
            return [rounded(a) for a in arr]
        x, y = arr
        if not (25 < x < 46 and 35 < y < 43):
            raise ValueError("Koordinat sınır dışında")
        return [round(x, 5), round(y, 5)]
    return names, {"type": "FeatureCollection",
                    "attribution": "© OpenStreetMap contributors via cihadturhan/tr-geojson",
                    "license": "https://opendatacommons.org/licenses/odbl/1-0/",
                    "features": [
        {"type": "Feature", "properties": {"name": f["properties"]["name"]},
         "geometry": {"type": f["geometry"]["type"],
                      "coordinates": rounded(f["geometry"]["coordinates"])}} for f in geo["features"]]}


def population(names):
    result = {}
    for row in rows(POPULATION):
        y, name, raw = int(row["Year"]), row["City"], row["Nufus"].strip()
        city = "TR" if name == "Toplam-Total" else names[key(name)]
        if not re.fullmatch(r"\d{1,3}(?:\s\d{3})+|\d+", raw) or (city, y) in result:
            raise ValueError(f"Nüfus biçimi veya yinelenen satır / {city} {y}")
        result[city, y] = int("".join(raw.split()))
        if result[city, y] <= 0:
            raise ValueError("Nüfus pozitif olmalı")
    for y in {y for _, y in result}:
        if sum(result[c, y] for c in names.values()) != result["TR", y]:
            raise ValueError(f"İl nüfusları toplamı tutmuyor / {y}")
    return result


def build():
    names, geo = read_map()
    pop = population(names)
    events = Counter()
    histogram = [0] * len(AGE_STARTS)
    tables = defaultdict(lambda: {k: [0]*n for k, n in BINS.items()})
    city_age = defaultdict(lambda: [0]*3)
    for i, row in enumerate(rows(SOURCE), 2):
        try:
            dt = datetime.strptime(row["Date"], "%d/%m/%Y")
        except ValueError:
            raise ValueError(f"Geçersiz tarih / satır {i}") from None
        name = key(row["City"])
        if name not in names and name not in ("unknown", "", "bilinmiyor"):
            raise ValueError(f"Eşleşmeyen il / satır {i}")
        city = names.get(name)
        events[city, dt.year] += 1
        values = classify(row, dt.month)
        if row["Age"].strip().isdecimal() and int(row["Age"]) <= 120:
            histogram[bisect_right(AGE_STARTS, int(row["Age"])) - 1] += 1
        for k, v in values.items():
            tables[dt.year][k][v] += 1
        city_age[city][values["adult"]] += 1

    years = sorted(tables)
    if years != list(range(min(years), max(years)+1)):
        raise ValueError("Eksik yıl var")
    # Protect linked age and seasonal margins with the same annual mask.
    demo = {k: release([tables[y][k] for y in years]) for k in BINS}
    for broad, fine in (("adult", "age"), ("season", "month")):
        for i, v in enumerate(demo[fine]["annual"]):
            if v is None:
                demo[broad]["annual"][i] = None

    residual_minors = demo["age"]["total"][0] - sum(histogram[:3])
    if not safe(histogram + [residual_minors]):
        raise ValueError("Sayısal yaş dağılımında küçük hücre var")
    cities = {}
    for c in [*names.values(), "TR"]:
        counts = [sum(tables[y]["age"]) if c == "TR" else events[c, y] for y in years]
        entry = {"counts": counts, "population": [pop.get((c, y)) for y in years]}
        if c != "TR" and sum(counts) >= MIN_CITY and min(city_age[c]) >= MIN_CELL:
            entry["adult"] = city_age[c]
        cities[c] = entry
    residual = [n-sum(d["adult"][i] for d in cities.values() if "adult" in d)
                for i, n in enumerate(demo["adult"]["total"])]
    if not safe(residual):
        raise ValueError("İl yaş toplamlarından küçük hücre hesaplanabiliyor")
    return {"statistics": {"years": years, "unknown": [events[None, y] for y in years],
                           "categories": demo, "ageStarts": AGE_STARTS, "ageCounts": histogram}, "city-statistics": cities, "turkey-map": geo}


if __name__ == "__main__":
    data = build()
    DATA.mkdir(parents=True, exist_ok=True)
    for name, obj in data.items():
        (DATA / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":"),
                                                       allow_nan=False), encoding="utf8")
    print("JSON hazır.", sum(data["city-statistics"]["TR"]["counts"]), "kayıt")
