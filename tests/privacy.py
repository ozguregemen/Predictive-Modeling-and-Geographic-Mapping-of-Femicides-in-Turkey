"""Inspect the entire public tree; never print personal values."""
import csv
import json
import re
from pathlib import Path
from unicodedata import normalize

root = Path(__file__).resolve().parents[1]
docs = root / "docs"
assert __debug__, "Run without -O"
text = []
for path in docs.rglob("*"):
    assert not path.is_symlink()
    if not path.is_file():
        continue
    assert path.suffix in (".html", ".css", ".js", ".woff2", ".txt", ".svg", ".json") or path.name == ".nojekyll"
    if path.suffix != ".woff2":
        text.append(path.read_text(encoding="utf8"))
public = normalize("NFC", "\n".join(text)).casefold()
assert not re.search(r"\b(?:full_name|victim_list|ssc301|ödev|co-authored-by)\b", public)
assert '"surname":' not in public and 'name,surname,' not in public
assert not re.search(r"\b\d{2}/\d{2}/\d{4}\b", public)
assert not re.search(r"(?:localstorage|sessionstorage|document\.cookie|google-analytics|<iframe)", public)
for source in ("merged_femicide_df_fixed_turkish.csv", "updated_anitsayac.csv", "updated_kadincinayetleriorg.csv"):
    with (root / source).open(encoding="utf-8-sig", newline="") as stream:
        names = {normalize("NFC", row["Name"].strip()+" "+row["Surname"].strip()).casefold()
                 for row in csv.DictReader(stream) if row["Name"].strip() and row["Surname"].strip()}
    terms = {v for v in names if len(v) >= 5 and "unknown" not in v and v != "None None".casefold()}
    # Match exact words rather than scanning partial substrings of city names.
    matches = re.findall(r"(?<!\w)(?:"+"|".join(map(re.escape, terms))+r")(?!\w)", public)
    assert not matches, f"Kimlik olasılığı taşıyan {len(matches)} eşleşme, yayını durdurun."
data = docs / "data"
assert {p.name for p in data.iterdir()} == {"city-statistics.json","statistics.json","turkey-map.json"}
cities = json.loads((data/"city-statistics.json").read_text("utf8"))
geo = json.loads((data/"turkey-map.json").read_text("utf8"))
assert set(cities) == {f["properties"]["name"] for f in geo["features"]} | {"TR"}
for city in cities.values():
    assert set(city) <= {"counts","population","adult"}
    for values in city.values():
        assert all(v is None or type(v) is int and v >= 0 for v in values)
stats = json.loads((data/"statistics.json").read_text("utf8"))
assert set(stats) == {"years","unknown","categories","ageStarts","ageCounts"}
def aggregate(obj):
    if isinstance(obj, dict):
        return all(aggregate(v) for v in obj.values())
    if isinstance(obj, list):
        return all(aggregate(v) for v in obj)
    return obj is None or type(obj) is int and obj >= 0
assert aggregate(stats)
print("PASS public assets, identity scan and aggregate schema")
