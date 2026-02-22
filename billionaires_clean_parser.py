import csv
import re
from pathlib import Path

INPUT_FILE = "paste.txt"
OUTPUT_FILE = "billionaires_clean.csv"

# Multiline regex: one record = 3 lines (Rank\tName, $X B, Age\tCountry\tSource\tIndustry)
ROW_PATTERN = re.compile(
    r"(?m)^(\d+)\t([^\n]*?)\t*\s*\n\s*\$([\d.]+)\s*B\s*\n\s*(\d+)\t([^\n]+)\t([^\n]+)\t([^\n]+)\s*$",
)


def main():
    text = Path(INPUT_FILE).read_text(encoding="utf-8", errors="ignore")

    rows = []
    seen = set()

    for match in ROW_PATTERN.finditer(text):
        rank = match.group(1).strip()
        name = match.group(2).strip()
        net_worth = "$" + match.group(3).strip() + " B"
        age = match.group(4).strip()
        country = match.group(5).strip()
        source = match.group(6).strip()
        industry = match.group(7).strip()

        key = (rank, name, net_worth, age, country, source, industry)
        if key in seen:
            continue
        seen.add(key)

        rows.append({
            "rank": rank,
            "name": name,
            "net_worth": net_worth,
            "age": age,
            "country": country,
            "source": source,
            "industry": industry,
        })

    rows.sort(key=lambda r: int(r["rank"]))

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["rank", "name", "net_worth", "age", "country", "source", "industry"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} unique rows to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
