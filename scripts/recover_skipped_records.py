"""One-off repair: add the second-source records that the first scrape skipped.

The scraping notebook required a numeric age, so list entries without an age were dropped.
Their text is still in the stored output of that notebook (commit 0eeeed6). This script reads
those entries with a rule that treats the age as optional and appends the missing ones to
kadincinayetleriorg_revised.csv. Running it again adds nothing new.
"""
import csv
import json
import re
import subprocess
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_AT = "0eeeed6:kadincinayetleriorg_web_scraping.ipynb"
TABLE = ROOT / "kadincinayetleriorg_revised.csv"

# name[, age] date district, province Fail: perpetrator Bahane: stated reason
RECORD = re.compile(
    r"^(?P<name>.*?)(?:,\s*(?P<age>\d+))?\s*(?P<date>\d{2}/\d{2}/\d{4})(?P<district>.*?),\s*(?P<city>[^,]+?)"
    r"\s*Fail:\s*(?P<killer>.*?)\s*Bahane:\s*(?P<reason>.*)$")
# Each logged pair: first line, second line, then the result of the old rule.
LOGGED = re.compile(r"Birinci Sat.r: (.*)\n.kinci Sat.r: (.*)\n(.*)")


def fold(text):
    text = unicodedata.normalize("NFKD", str(text).strip().casefold())
    return "".join(ch for ch in text if not unicodedata.combining(ch)).replace("\u0131", "i")


def skipped_entries():
    raw = subprocess.run(["git", "show", NOTEBOOK_AT], cwd=ROOT, capture_output=True, check=True).stdout
    notebook = json.loads(raw.decode("utf-8"))
    log = "".join("".join(output.get("text", "")) for cell in notebook["cells"]
                  for output in cell.get("outputs", []) if output.get("output_type") == "stream")
    for _, second, result in LOGGED.findall(log):
        if "regex ile" in result:          # the old rule did not match this entry
            match = RECORD.match(second.strip())
            if match is None:
                raise ValueError("An entry could not be read; nothing was written.")
            yield {key: (value or "").strip() for key, value in match.groupdict().items()}


def main():
    with TABLE.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    present = {(fold(row[1]), row[3]) for row in rows[1:]}
    number = int(rows[-1][0])
    added = 0
    for entry in skipped_entries():
        key = (fold(entry["name"]), entry["date"])
        if key in present:
            continue
        present.add(key)
        number += 1
        added += 1
        rows.append([str(number), entry["name"], entry["age"], entry["date"], entry["district"],
                     entry["city"], entry["killer"], entry["reason"]])
    with TABLE.open("w", encoding="utf-8", newline="") as stream:
        csv.writer(stream).writerows(rows)
    print(f"{added} records added, {len(rows) - 1} in the table.")


if __name__ == "__main__":
    main()