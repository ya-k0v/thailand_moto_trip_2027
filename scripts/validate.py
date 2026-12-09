#!/usr/bin/env python3
"""Validate the trip data without third-party dependencies."""
import json
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REQUIRED = ["trip_state.json", "route.json", "hotels.json", "places.json", "budget.json", "transport.json", "sources.json"]

def load_json(name):
    path = DATA / name
    if not path.is_file():
        raise SystemExit(f"ERROR: missing {path.relative_to(ROOT)}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"ERROR: invalid JSON in {name}: {exc}") from exc

def main():
    docs = {name: load_json(name) for name in REQUIRED}
    state = docs["trip_state.json"]
    start = date.fromisoformat(state["trip_dates"]["start"])
    end = date.fromisoformat(state["trip_dates"]["end"])
    if end <= start:
        raise SystemExit("ERROR: trip end must be after start")
    nights = (end - start).days
    stays = state.get("accommodation", [])
    if len(stays) != nights:
        raise SystemExit(f"ERROR: expected {nights} accommodation entries, found {len(stays)}")
    dates = [item["date"] for item in stays]
    if len(set(dates)) != len(dates):
        raise SystemExit("ERROR: duplicate accommodation dates")
    if any(item.get("status") not in {"confirmed", "researched", "estimate", "proposed", "cancelled"} for item in stays):
        raise SystemExit("ERROR: invalid accommodation status")
    rental = state["motorcycle"]
    if rental["rental_subtotal_thb"] != rental["daily_rate_thb"] * rental["rental_days"]:
        raise SystemExit("ERROR: motorcycle rental subtotal mismatch")
    if rental["total_with_vat_thb"] < rental["rental_subtotal_thb"] + rental["delivery_and_collection_thb"]:
        raise SystemExit("ERROR: rental total is lower than its components")
    if len(docs["route.json"].get("days", [])) != nights + 1:
        raise SystemExit("ERROR: route should contain 8 travel days plus return day")
    if not (ROOT / "index.html").is_file():
        raise SystemExit("ERROR: index.html missing")
    print("OK: JSON valid; dates, 8 overnight stays, rental arithmetic and route day count checked.")

if __name__ == "__main__":
    main()
