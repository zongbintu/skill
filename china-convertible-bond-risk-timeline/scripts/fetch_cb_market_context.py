#!/usr/bin/env python3
"""
Fetch convertible-bond daily market data from Tushare and map it to risk events.

Usage examples:
  python scripts/fetch_cb_market_context.py --bond-code 123044 --dates 2023-07-14 2024-04-03
  python scripts/fetch_cb_market_context.py --bond-code 123044 --events-file output/events.json --format markdown

The script prefers the exact event date. If the event date is not a trading day,
it falls back to the latest prior trading day within the fetched range.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable


def get_bond_suffix(bond_code: str) -> str:
    """
    Return exchange suffix from convertible bond code.
    11xxxx -> .SH
    12xxxx -> .SZ
    """
    if bond_code.startswith("11"):
        return ".SH"
    if bond_code.startswith("12"):
        return ".SZ"
    raise ValueError(f"Unsupported convertible bond code prefix: {bond_code}")


def normalize_bond_code(bond_code: str) -> str:
    code = bond_code.strip().upper()
    if "." in code:
        return code
    return f"{code}{get_bond_suffix(code)}"


def normalize_date(value: str) -> str:
    raw = value.strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d"):
        try:
            return datetime.strptime(raw, fmt).strftime("%Y%m%d")
        except ValueError:
            continue
    raise ValueError(f"Unsupported date format: {value}")


def display_date(value: str) -> str:
    return datetime.strptime(value, "%Y%m%d").strftime("%Y-%m-%d")


def infer_range(event_dates: list[str]) -> tuple[str, str]:
    parsed = [datetime.strptime(item, "%Y%m%d") for item in event_dates]
    start = min(parsed) - timedelta(days=15)
    end = max(parsed) + timedelta(days=5)
    return start.strftime("%Y%m%d"), end.strftime("%Y%m%d")


@dataclass
class EventRecord:
    event_date: str
    event_type: str
    description: str


def load_events(args: argparse.Namespace) -> list[EventRecord]:
    events: list[EventRecord] = []

    if args.dates:
        for item in args.dates:
            events.append(
                EventRecord(
                    event_date=normalize_date(item),
                    event_type="未命名事件",
                    description="",
                )
            )

    if args.events_file:
        path = Path(args.events_file)
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, list):
            raise ValueError("events file must be a JSON array")
        for row in payload:
            if not isinstance(row, dict) or "event_date" not in row:
                raise ValueError("each event item must contain event_date")
            events.append(
                EventRecord(
                    event_date=normalize_date(str(row["event_date"])),
                    event_type=str(row.get("event_type", "未命名事件")),
                    description=str(row.get("description", "")),
                )
            )

    if not events:
        raise ValueError("provide --dates or --events-file")

    deduped: list[EventRecord] = []
    seen: set[tuple[str, str, str]] = set()
    for item in events:
        key = (item.event_date, item.event_type, item.description)
        if key not in seen:
            seen.add(key)
            deduped.append(item)
    return sorted(deduped, key=lambda item: item.event_date)


def get_token(cli_token: str | None) -> str:
    token = cli_token or os.getenv("TUSHARE_TOKEN")
    if token:
        return token
    raise ValueError("missing Tushare token; use --token or set TUSHARE_TOKEN")


def fetch_daily(ts_code: str, start_date: str, end_date: str, token: str):
    import tushare as ts

    pro = ts.pro_api(token)
    return pro.cb_daily(
        ts_code=ts_code,
        start_date=start_date,
        end_date=end_date,
        fields=[
            "ts_code",
            "trade_date",
            "pre_close",
            "open",
            "high",
            "low",
            "close",
            "change",
            "pct_chg",
            "vol",
            "amount",
        ],
    )


def choose_trade_row(event_date: str, rows_by_date: dict[str, dict]) -> tuple[dict | None, str]:
    if event_date in rows_by_date:
        return rows_by_date[event_date], "exact"

    candidates = [date for date in rows_by_date if date <= event_date]
    if not candidates:
        return None, "missing"

    nearest = max(candidates)
    return rows_by_date[nearest], "previous_trading_day"


def enrich_events(events: Iterable[EventRecord], daily_df) -> list[dict]:
    rows = daily_df.to_dict(orient="records")
    rows_by_date = {str(row["trade_date"]): row for row in rows}
    enriched: list[dict] = []

    for event in events:
        row, match_type = choose_trade_row(event.event_date, rows_by_date)
        base = {
            "event_date": display_date(event.event_date),
            "event_type": event.event_type,
            "description": event.description,
            "market_match_type": match_type,
        }
        if row is None:
            enriched.append(base | {"market_date": None, "close": None, "pct_chg": None})
            continue
        enriched.append(
            base
            | {
                "market_date": display_date(str(row["trade_date"])),
                "close": row.get("close"),
                "pct_chg": row.get("pct_chg"),
                "change": row.get("change"),
            }
        )
    return enriched


def render_json(items: list[dict]) -> str:
    return json.dumps(items, ensure_ascii=False, indent=2)


def render_markdown(items: list[dict]) -> str:
    lines: list[str] = []
    for item in items:
        if item["market_date"] is None:
            market = "收盘价/涨跌幅：未查询到"
        elif item["market_match_type"] == "exact":
            market = f"收盘价/涨跌幅：{item['close']} / {item['pct_chg']}%（当日）"
        else:
            market = (
                f"收盘价/涨跌幅：{item['close']} / {item['pct_chg']}%"
                f"（最近交易日 {item['market_date']}）"
            )

        label = item["event_type"]
        desc = item["description"] or "待补充事件描述"
        lines.append(
            f"`{item['event_date']} | {label} | {desc}`\n"
            f"{market}"
        )
    return "\n\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fetch cb_daily market context for risk events.")
    parser.add_argument("--bond-code", required=True, help="Convertible bond code, e.g. 123044")
    parser.add_argument("--token", help="Tushare token; defaults to TUSHARE_TOKEN env var")
    parser.add_argument("--dates", nargs="*", help="Event dates such as 2023-07-14 20240403")
    parser.add_argument("--events-file", help="UTF-8 JSON file containing event_date/event_type/description")
    parser.add_argument("--start-date", help="Override fetch start date")
    parser.add_argument("--end-date", help="Override fetch end date")
    parser.add_argument("--format", choices=["json", "markdown"], default="json")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        events = load_events(args)
        token = get_token(args.token)
        ts_code = normalize_bond_code(args.bond_code)
        event_dates = [item.event_date for item in events]
        start_date, end_date = infer_range(event_dates)
        if args.start_date:
            start_date = normalize_date(args.start_date)
        if args.end_date:
            end_date = normalize_date(args.end_date)
        daily_df = fetch_daily(ts_code, start_date, end_date, token)
        enriched = enrich_events(events, daily_df)
        if args.format == "markdown":
            print(render_markdown(enriched))
        else:
            print(render_json(enriched))
        return 0
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
