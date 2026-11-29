import argparse
import csv
import random
from pathlib import Path
from statistics import mean, quantiles

POLICIES = ("buy_now_retries", "split")
BLOCK_MS = 5 * 60 * 1000


def read_completion_gaps(path, size):
    windows = {}

    with path.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            if int(row["size"]) != size or row["policy"] not in POLICIES:
                continue

            time = int(row["arrival_ms"])
            policy = row["policy"]
            outcomes = windows.setdefault(time, {})
            if policy in outcomes:
                raise ValueError(f"{path}: duplicate {policy} at {time}")

            outcomes[policy] = int(row["filled"]) == size

    if not windows or any(len(outcomes) != 2 for outcomes in windows.values()):
        raise ValueError(f"{path}: expected both policies in each {size}-share window")

    return {
        time: 100 * (outcomes["buy_now_retries"] - outcomes["split"])
        for time, outcomes in windows.items()
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("full_depth", type=Path)
    parser.add_argument("half_depth", type=Path)
    parser.add_argument("--size", type=int, default=1000)
    args = parser.parse_args()

    try:
        full = read_completion_gaps(args.full_depth, args.size)
        half = read_completion_gaps(args.half_depth, args.size)

        if full.keys() != half.keys():
            raise ValueError("The two files do not contain the same order windows.")
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))

    changes = {time: half[time] - full[time] for time in sorted(full)}
    print(f"Matched order windows: {len(changes):,}")
    print(f"Retries' advantage at full depth: {mean(full.values()):+.2f} pp")
    print(f"Retries' advantage at half depth: {mean(half.values()):+.2f} pp")
    print(f"Change in advantage: {mean(changes.values()):+.2f} pp")

    blocks = {}
    for time, change in changes.items():
        blocks.setdefault(time // BLOCK_MS, []).append(change)

    if len(blocks) < 10:
        print("95% interval unavailable: fewer than 10 five-minute blocks.")
        return

    totals = [(sum(values), len(values)) for values in blocks.values()]
    rng = random.Random(42)
    estimates = []
    for _ in range(5_000):
        sample = rng.choices(totals, k=len(totals))
        estimates.append(
            sum(total for total, _ in sample) / sum(count for _, count in sample)
        )

    percentiles = quantiles(estimates, n=1000, method="inclusive")
    print(f"95% interval for the change: [{percentiles[24]:+.2f}, "
          f"{percentiles[974]:+.2f}] pp")


if __name__ == "__main__":
    main()