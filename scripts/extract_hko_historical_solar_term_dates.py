#!/usr/bin/env python3
"""Extract date-only solar-term references from official HKO annual calendars."""
from __future__ import annotations

import argparse
import csv
from datetime import date
from io import BytesIO
from pathlib import Path
import re
import time
from urllib.request import Request, urlopen

from pypdf import PdfReader

TERM_MONTHS = {
    "小寒": 1, "大寒": 1, "立春": 2, "雨水": 2,
    "驚蟄": 3, "春分": 3, "清明": 4, "穀雨": 4,
    "立夏": 5, "小滿": 5, "芒種": 6, "夏至": 6,
    "小暑": 7, "大暑": 7, "立秋": 8, "處暑": 8,
    "白露": 9, "秋分": 9, "寒露": 10, "霜降": 10,
    "立冬": 11, "小雪": 11, "大雪": 12, "冬至": 12,
}
TERM_PATTERN = {
    name: re.compile(re.escape(name) + r"\s*[:：]\s*([0-9]{1,2})\s*日?")
    for name in TERM_MONTHS
}


def download_pdf(year: int) -> tuple[bytes, str]:
    url = f"https://www.weather.gov.hk/tc/gts/time/calendar/pdf/files/{year}.pdf"
    last_error = None
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": "Global-Divination-Research-Validation/1.0"})
            with urlopen(request, timeout=30) as response:
                data = response.read()
            if not data.startswith(b"%PDF"):
                raise ValueError(f"HKO response for {year} is not a PDF")
            return data, url
        except Exception as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(1.0 + attempt)
    raise RuntimeError(f"Unable to retrieve HKO {year} calendar: {last_error}")


def parse_hko_dates(pdf_bytes: bytes, year: int) -> dict[str, date]:
    reader = PdfReader(BytesIO(pdf_bytes), strict=False)
    if len(reader.pages) != 1:
        raise ValueError(f"HKO {year} calendar expected one page, got {len(reader.pages)}")
    text = (reader.pages[0].extract_text() or "").translate(
        str.maketrans("０１２３４５６７８９", "0123456789")
    )
    if str(year) not in text:
        raise ValueError(f"HKO PDF title does not identify year {year}")
    parsed: dict[str, date] = {}
    if year == 2011:
        # The 2011 PDF uses a two-column layout and prints its title at page end.
        term_pairs = (
            ("小寒", "大寒"), ("立春", "雨水"), ("驚蟄", "春分"),
            ("清明", "穀雨"), ("立夏", "小滿"), ("芒種", "夏至"),
            ("小暑", "大暑"), ("立秋", "處暑"), ("白露", "秋分"),
            ("寒露", "霜降"), ("立冬", "小雪"), ("大雪", "冬至"),
        )
        for first, second in term_pairs:
            pattern = re.compile(
                re.escape(first) + r"\s*[:：]\s*" + re.escape(second)
                + r"\s*[:：]\s*([0-9]{1,2})\s*日\s*([0-9]{1,2})\s*日?"
            )
            matches = pattern.findall(text)
            if len(matches) != 1:
                raise ValueError(f"HKO 2011: expected one {first}/{second} date pair, found {matches!r}")
            parsed[first] = date(year, TERM_MONTHS[first], int(matches[0][0]))
            parsed[second] = date(year, TERM_MONTHS[second], int(matches[0][1]))
    else:
        for name, pattern in TERM_PATTERN.items():
            matches = pattern.findall(text)
            if len(matches) != 1:
                raise ValueError(f"HKO {year}: expected one {name} date, found {matches!r}")
            parsed[name] = date(year, TERM_MONTHS[name], int(matches[0]))
    if len(parsed) != 24:
        raise ValueError(f"HKO {year}: expected 24 unique terms, got {len(parsed)}")
    return parsed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-year", type=int, default=1970)
    parser.add_argument("--end-year", type=int, default=2011)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.start_year > args.end_year:
        parser.error("--start-year must be <= --end-year")
    rows = []
    for year in range(args.start_year, args.end_year + 1):
        pdf_bytes, source_url = download_pdf(year)
        references = parse_hko_dates(pdf_bytes, year)
        for name, local_date in references.items():
            rows.append({
                "year": year,
                "term_name": name,
                "hko_standard_date": local_date.isoformat(),
                "source_url": source_url,
                "pdf_page": 1,
                "precision": "date_only",
                "timezone": "UTC+08:00",
            })
        print(f"Extracted HKO {year}: 24 term dates", flush=True)
        time.sleep(0.1)
    expected = (args.end_year - args.start_year + 1) * 24
    if len(rows) != expected:
        raise RuntimeError(f"Expected {expected} references, extracted {len(rows)}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"EXTRACTED: {len(rows)} official HKO date-only references to {args.output}")


if __name__ == "__main__":
    main()
