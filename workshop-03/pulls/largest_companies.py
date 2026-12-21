"""Turn the saved Firecrawl scrape into largest_companies.csv.

Reads the first table on the page. Removes link, image and line-break
markup only; the text of each value is kept as the page shows it.
Run: python workshop-03/pulls/largest_companies.py
"""
import csv
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
URL = r'(?:[^()\s]|\([^()]*\))*(?:\s+"[^"]*")?'


def clean(cell):
    cell = re.sub(r"!\[[^\]]*\]\(" + URL + r"\)", "", cell)    # images
    cell = re.sub(r"\[([^\]]*)\]\(" + URL + r"\)", r"\1", cell)  # links
    cell = re.sub(r"<br\s*/?>", " ", cell)
    cell = " ".join(cell.split())
    if re.search(r"https?://|[\[\]<>\\]", cell):
        raise ValueError(f"Markup left in cell: {cell!r}")
    return cell


page = json.loads((DATA / "largest_companies_scrape.json").read_text(encoding="utf-8"))
table = []
for line in page["markdown"].splitlines():
    if line.startswith("|"):
        table.append([clean(c) for c in line.strip().strip("|").split("|")])
    elif table:
        break  # end of the first table

header, rows = table[0], table[2:]  # table[1] is the --- separator
if header[:2] != ["Rank", "Name"] or any(len(r) != len(header) for r in rows):
    raise ValueError("The first table doesn't have the expected shape")

with open(DATA / "largest_companies.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows([header, *rows])
print(f"{len(rows)} rows, {len(header)} columns")
