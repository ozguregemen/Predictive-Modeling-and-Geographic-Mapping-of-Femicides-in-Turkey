from bs4 import BeautifulSoup
import requests
import csv
import sys
import time

BASE_URL = "https://anitsayac.com/"

# Label on the record page -> column in the CSV.
FIELDS = {
    "Ad Soyad": "Name",
    "Maktülün yaşı": "Age",
    "İl/ilçe": "City",
    "Tarih": "Date",
    "Neden öldürüldü": "Reason",
    "Kim tarafından öldürüldü": "Relation with murderer",
    "Korunma talebi": "Request for protection",
    "Öldürülme şekli": "Method of killing",
    "Failin durumu": "Murderer status",
}
COLUMNS = list(FIELDS.values())


def fetch(url):
    # Download a page and stop with a clear error if the site does not answer properly.
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return BeautifulSoup(response.content, "html.parser")


def person(href):
    # Read the labelled fields (a bold label followed by its value) from one record page.
    soup = fetch(BASE_URL + href)
    record = dict.fromkeys(COLUMNS, "")
    for tag in soup.find_all("b"):
        label = tag.get_text().strip().rstrip(":").strip()
        value = tag.next_sibling
        if label in FIELDS and isinstance(value, str):
            record[FIELDS[label]] = value.strip()
    return record


def record_links():
    # Every record is a "details.aspx?id=..." link inside a span of a form on the front page.
    # Other links in the same place (for example a pop-up page) are not records.
    soup = fetch(BASE_URL)
    for form in soup.body.find_all("form"):
        for span in form.find_all("span"):
            link = span.find("a")
            href = link.get("href") if link else None
            if href and href.startswith("details.aspx"):
                yield href


def main():
    # Optional argument: how many records to fetch, for a quick trial run.
    # A trial run writes to its own file so that the full table is not replaced by a few rows.
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    output_file = "anitsayac.csv" if limit is None else "anitsayac_sample.csv"
    links = list(record_links())[:limit]
    failed = 0

    # "w" starts a fresh file, so running the script twice does not duplicate the records.
    with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=COLUMNS)
        writer.writeheader()
        for number, href in enumerate(links, 1):
            try:
                writer.writerow(person(href))
            except requests.RequestException as error:
                failed += 1
                print(f"Skipped {href}: {error}")
            if number % 100 == 0:
                print(f"{number} / {len(links)}")
            time.sleep(0.5)  # Be gentle with the archive's server.

    print(f"{len(links) - failed} records written to {output_file}, {failed} skipped.")


if __name__ == "__main__":
    main()
