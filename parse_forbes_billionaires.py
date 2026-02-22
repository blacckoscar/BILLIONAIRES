#!/usr/bin/env python3
"""
Parse Forbes World's Billionaires 2025 table text into a single CSV.
Usage:
  python parse_forbes_billionaires.py                    # parse embedded sample (top 50)
  python parse_forbes_billionaires.py forbes_paste.txt  # parse your pasted file
Output: billionaires_2025.csv with columns Rank, Name, Net Worth, Age, Country/Territory, Source, Industry
"""

import csv
import re
import sys
from typing import Optional

# Sample from Forbes (first 50) so script runs standalone
SAMPLE = """1	Elon Musk	$342 B	53	United States	Tesla, SpaceX	Automotive
2	Mark Zuckerberg	$216 B	40	United States	Facebook	Technology
3	Jeff Bezos	$215 B	61	United States	Amazon	Technology
4	Larry Ellison	$192 B	80	United States	Oracle	Technology
5	Bernard Arnault & family	$178 B	76	France	LVMH	Fashion & Retail
6	Warren Buffett	$154 B	94	United States	Berkshire Hathaway	Finance & Investments
7	Larry Page	$144 B	52	United States	Google	Technology
8	Sergey Brin	$138 B	51	United States	Google	Technology
9	Amancio Ortega	$124 B	89	Spain	Zara	Fashion & Retail
10	Steve Ballmer	$118 B	69	United States	Microsoft	Technology
11	Rob Walton & family	$110 B	80	United States	Walmart	Fashion & Retail
12	Jim Walton & family	$109 B	76	United States	Walmart	Fashion & Retail
13	Bill Gates	$108 B	69	United States	Microsoft	Technology
14	Michael Bloomberg	$105 B	83	United States	Bloomberg LP	Finance & Investments
15	Alice Walton	$101 B	75	United States	Walmart	Fashion & Retail
16	Jensen Huang	$98.7 B	62	United States	Semiconductors	Technology
17	Michael Dell	$97.7 B	60	United States	Dell Technologies	Technology
18	Mukesh Ambani	$92.5 B	67	India	Diversified	Diversified
19	Carlos Slim Helu & family	$82.5 B	85	Mexico	Telecom	Telecom
20	Francoise Bettencourt Meyers & family	$81.6 B	71	France	L'Oréal	Fashion & Retail
21	Julia Koch & family	$74.2 B	62	United States	Koch, Inc.	Diversified
22	Charles Koch & family	$67.5 B	89	United States	Koch, Inc.	Diversified
23	Zhang Yiming	$65.5 B	41	China	TikTok	Technology
24	Changpeng Zhao	$62.9 B	48	Canada	Cryptocurrency exchange	Finance & Investments
25	Jeff Yass	$59 B	66	United States	Trading, investments	Finance & Investments
26	Zhong Shanshan	$57.7 B	70	China	Beverages, pharmaceuticals	Food & Beverage
27	Thomas Peterffy	$57.3 B	80	United States	Discount brokerage	Finance & Investments
28	Gautam Adani	$56.3 B	62	India	Infrastructure, commodities	Diversified
29	Ma Huateng	$56.2 B	53	China	Online games	Technology
30	Tadashi Yanai & family	$45.1 B	76	Japan	Fashion retail	Fashion & Retail
31	Stephen Schwarzman	$44.4 B	78	United States	Investments	Finance & Investments
32	Lei Jun	$43.5 B	55	China	Smartphones, automobiles	Technology
33	Jacqueline Mars	$42.6 B	85	United States	Candy, pet food	Food & Beverage
33	John Mars	$42.6 B	89	United States	Candy, pet food	Food & Beverage
35	Ken Griffin	$42.3 B	56	United States	Hedge funds	Finance & Investments
35	Colin Huang	$42.3 B	45	China	E-commerce	Technology
37	Dieter Schwarz	$41 B	85	Germany	Retail	Fashion & Retail
38	Mark Mateschitz	$40.6 B	32	Austria	Red Bull	Food & Beverage
39	Klaus-Michael Kuehne	$39.6 B	87	Germany	Shipping	Logistics
40	Li Ka-shing	$38.9 B	96	Hong Kong	Diversified	Diversified
41	Giovanni Ferrero	$38.2 B	60	Italy	Nutella, chocolates	Food & Beverage
42	Lukas Walton	$37.9 B	38	United States	Walmart	Fashion & Retail
42	Robin Zeng	$37.9 B	56	Hong Kong	Batteries	Automotive
44	Gianluigi Aponte	$37.7 B	84	Switzerland	Shipping	Logistics
44	Rafaela Aponte-Diamant	$37.7 B	80	Switzerland	Shipping	Logistics
46	Alain Wertheimer	$36 B	76	France	Chanel	Fashion & Retail
46	Gerard Wertheimer	$36 B	74	France	Chanel	Fashion & Retail
48	Savitri Jindal & family	$35.5 B	75	India	Steel	Metals & Mining
49	Phil Knight & family	$35.4 B	87	United States	Nike	Fashion & Retail
50	Reinhold Wuerth & family	$35.1 B	89	Germany	Fasteners	Manufacturing
"""


# Junk patterns to skip (page numbers, nav text, etc.)
JUNK_PATTERNS = (
    r"^Page\s+\d+\s+of\s+\d+",
    r"^View Profile\s*$",
    r"^Inquire\s*$",
    r"Billionaires Wealth History",
    r"^Rank\s+Name\s+Net Worth",  # header row
)
JUNK_RE = re.compile("|".join(f"({p})" for p in JUNK_PATTERNS), re.I)


def _is_junk_line(line: str) -> bool:
    s = line.strip()
    if not s:
        return True
    if JUNK_RE.search(s):
        return True
    if s in ("View Profile", "Inquire"):
        return True
    return False


def parse_line(line: str):
    # Forbes table: Rank \t Name \t Net Worth \t Age \t Country \t Source \t Industry
    # Net worth like "$342 B" or "$98.7 B"
    line = line.strip()
    if not line or line.startswith("Rank\tName") or "View Profile" in line or "Inquire" in line:
        return None
    # Try tab first, then 2+ spaces
    parts = line.split("\t")
    if len(parts) < 7:
        parts = re.split(r"\s{2,}", line)
    if len(parts) < 7:
        return None
    try:
        rank = int(parts[0].strip())
    except ValueError:
        return None
    name = parts[1].strip()
    net_worth = parts[2].strip()
    if not re.match(r"^\$[\d.]+ B$", net_worth):
        return None
    try:
        age = int(parts[3].strip()) if parts[3].strip().isdigit() else ""
    except (ValueError, IndexError):
        age = ""
    country = parts[4].strip() if len(parts) > 4 else ""
    source = parts[5].strip() if len(parts) > 5 else ""
    industry = parts[6].strip() if len(parts) > 6 else ""
    return {
        "Rank": rank,
        "Name": name,
        "Net Worth": net_worth,
        "Age": age,
        "Country/Territory": country,
        "Source": source,
        "Industry": industry,
    }


def _blocks_by_view_profile(text: str) -> list[str]:
    """Split text into blocks separated by 'View Profile' (common in pasted Forbes pages)."""
    raw_blocks = re.split(r"\s*View Profile\s*", text, flags=re.I)
    return [b.strip() for b in raw_blocks if b.strip()]


def _extract_record_line(block: str) -> Optional[str]:
    """From a multi-line block, find the single line that looks like: Rank Name $X B Age Country ..."""
    for line in block.splitlines():
        line = line.strip()
        if _is_junk_line(line):
            continue
        # Must start with digit (rank) and contain net worth pattern
        if re.match(r"^\d+\s", line) and re.search(r"\$[\d.]+ B", line):
            return line
    return None


def parse_text(text: str) -> list[dict]:
    rows = []
    seen_rank_name = set()

    # Try multi-line blocks first (split by View Profile)
    blocks = _blocks_by_view_profile(text)
    if len(blocks) > 1:
        for block in blocks:
            record_line = _extract_record_line(block)
            if record_line:
                row = parse_line(record_line)
                if row:
                    key = (row["Rank"], row["Name"])
                    if key not in seen_rank_name:
                        seen_rank_name.add(key)
                        rows.append(row)
        if rows:
            rows.sort(key=lambda r: (r["Rank"], r["Name"]))
            return rows

    # Fallback: line-by-line (original behavior)
    for line in text.splitlines():
        if _is_junk_line(line):
            continue
        row = parse_line(line)
        if row:
            key = (row["Rank"], row["Name"])
            if key not in seen_rank_name:
                seen_rank_name.add(key)
                rows.append(row)
    rows.sort(key=lambda r: (r["Rank"], r["Name"]))
    return rows


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    else:
        text = SAMPLE

    rows = parse_text(text)
    out_path = "billionaires_2025.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["Rank", "Name", "Net Worth", "Age", "Country/Territory", "Source", "Industry"],
        )
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} billionaires to {out_path}")


if __name__ == "__main__":
    main()
