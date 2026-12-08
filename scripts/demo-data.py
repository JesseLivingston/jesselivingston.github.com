#!/usr/bin/env python3
"""Generate deterministic demo market data for the site.

The JSON files under src/data are placeholders so the layout can be
reviewed end-to-end. The real publishing pipeline will overwrite them
with exported snapshots.
"""

from __future__ import annotations

import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "data"
CHARTS = DATA / "charts"
DATA.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)


def trading_days(start: date, end: date) -> list[date]:
    days: list[date] = []
    cursor = start
    while cursor <= end:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor += timedelta(days=1)
    return days


def walk(
    seed: int,
    start: float,
    drift: float,
    vol: float,
    decimals: int,
    days: list[date],
    volume: int,
) -> list[dict]:
    rng = random.Random(seed)
    bars: list[dict] = []
    close = start
    for day in days:
        change = rng.gauss(drift, vol)
        open_ = round(close * (1 + rng.gauss(0, vol * 0.35)), decimals)
        close = round(open_ * (1 + change), decimals)
        high = round(max(open_, close) * (1 + abs(rng.gauss(0, vol * 0.4))), decimals)
        low = round(min(open_, close) * (1 - abs(rng.gauss(0, vol * 0.4))), decimals)
        bars.append(
            {
                "d": day.isoformat(),
                "o": open_,
                "h": high,
                "l": low,
                "c": close,
                "v": int(volume * (0.55 + rng.random() * 0.9)),
            }
        )
    return bars


def write(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


days = trading_days(date(2026, 10, 12), date(2026, 12, 8))

instruments = {
    "au-main": {
        "name": "沪金主连",
        "code": "AU2602",
        "unit": "元/克",
        "seed": 17,
        "start": 742.6,
        "drift": 0.0016,
        "vol": 0.009,
        "decimals": 2,
        "volume": 182_000,
    },
    "rb-main": {
        "name": "螺纹钢主连",
        "code": "RB2605",
        "unit": "元/吨",
        "seed": 23,
        "start": 3408,
        "drift": -0.0011,
        "vol": 0.008,
        "decimals": 0,
        "volume": 1_420_000,
    },
    "if-main": {
        "name": "沪深300主连",
        "code": "IF2603",
        "unit": "点",
        "seed": 41,
        "start": 4518.4,
        "drift": -0.0015,
        "vol": 0.007,
        "decimals": 1,
        "volume": 96_000,
    },
    "m-main": {
        "name": "豆粕主连",
        "code": "M2605",
        "unit": "元/吨",
        "seed": 67,
        "start": 2952,
        "drift": 0.0008,
        "vol": 0.007,
        "decimals": 0,
        "volume": 980_000,
    },
}

bars_by_id: dict[str, list[dict]] = {}
for key, cfg in instruments.items():
    bars = walk(
        cfg["seed"],
        cfg["start"],
        cfg["drift"],
        cfg["vol"],
        cfg["decimals"],
        days,
        cfg["volume"],
    )
    bars_by_id[key] = bars
    write(
        CHARTS / f"{key}.json",
        {"name": cfg["name"], "code": cfg["code"], "unit": cfg["unit"], "bars": bars},
    )

# 基差：现货 - 期货，走动在正值区间，见顶后收敛
basis_values = []
basis_labels = []
for i, day in enumerate(days[-24:]):
    value = 92 * math.exp(-((i - 7) ** 2) / 120) + 38 + math.sin(i / 2.4) * 6
    basis_values.append(round(value, 0))
    basis_labels.append(day.strftime("%m.%d"))
write(
    CHARTS / "rebar-basis.json",
    {"name": "螺纹钢基差（现货 - 主力）", "unit": "元/吨", "labels": basis_labels, "values": basis_values},
)

markets = []
for key in ["au-main", "rb-main", "m-main", "if-main"]:
    bars = bars_by_id[key]
    last, prev = bars[-1], bars[-2]
    change = last["c"] - prev["c"]
    markets.append(
        {
            "name": instruments[key]["name"],
            "code": instruments[key]["code"],
            "unit": instruments[key]["unit"],
            "price": last["c"],
            "change": round(change, instruments[key]["decimals"]),
            "changePct": round(change / prev["c"] * 100, 2),
            "series": [b["c"] for b in bars[-22:]],
        }
    )
write(DATA / "markets.json", {"asOf": days[-1].isoformat(), "instruments": markets})

print(f"wrote {len(bars_by_id)} chart series and markets.json")
