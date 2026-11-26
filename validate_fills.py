"""Compare replay output to recorded executions from the same order schedules."""

import argparse
import csv
import json
from math import isfinite
from pathlib import Path
from statistics import mean

KEY_FIELDS = ("dataset", "arrival_ms", "size", "policy")


def read_orders(path):
    orders = {}
    with path.open(newline="") as file:
        reader = csv.DictReader(file)
        required = {*KEY_FIELDS, "filled", "cost_bps"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: required columns are {', '.join(sorted(required))}")
        for row in reader:
            size = int(row["size"])
            filled = int(row["filled"])
            cost = float(row["cost_bps"]) if row["cost_bps"] else None
            key = (row["dataset"], int(row["arrival_ms"]), size, row["policy"])
            if key in orders:
                raise ValueError(f"{path}: duplicate order key {key}")
            if size < 1 or not 0 <= filled <= size or (
                filled == size and (cost is None or not isfinite(cost))
            ):
                raise ValueError(f"{path}: invalid fill or missing completed-order cost for {key}")
            orders[key] = (filled, cost)
    return orders


def compare(simulated, recorded):
    matches = simulated.keys() & recorded.keys()
    if not matches:
        raise ValueError("No matching order keys.")
    price_errors = []
    completion_agreements = 0
    share_errors = []
    for key in sorted(matches):
        size = key[2]
        modeled_filled, modeled_cost = simulated[key]
        actual_filled, actual_cost = recorded[key]
        modeled_complete = modeled_filled == size
        actual_complete = actual_filled == size
        completion_agreements += modeled_complete == actual_complete
        share_errors.append(abs(modeled_filled - actual_filled))
        if modeled_complete and actual_complete:
            price_errors.append(modeled_cost - actual_cost)
    return {
        "matched_orders": len(matches),
        "unmatched_recorded": len(recorded) - len(matches),
        "unmatched_simulated": len(simulated) - len(matches),
        "completion_agreement_pct": completion_agreements / len(matches) * 100,
        "mean_absolute_fill_error_shares": mean(share_errors),
        "both_completed": len(price_errors),
        "cost_bias_bps": mean(price_errors) if price_errors else None,
        "mean_absolute_cost_error_bps": mean(map(abs, price_errors)) if price_errors else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("simulated", type=Path, help="orders.csv from execution.py")
    parser.add_argument("recorded", type=Path, help="actual fills normalized to the same CSV format")
    args = parser.parse_args()
    try:
        result = compare(read_orders(args.simulated), read_orders(args.recorded))
    except (OSError, ValueError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
