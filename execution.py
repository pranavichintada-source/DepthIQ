"""Compare buy-order schedules against historical displayed liquidity."""

import argparse
import csv
import json
import random
from bisect import bisect_right
from dataclasses import dataclass
from itertools import zip_longest
from math import ceil, isfinite
from pathlib import Path
from statistics import mean
from time import perf_counter
from decimal import InvalidOperation
from market_depth import read_mbp10
from zipfile import BadZipFile, ZipFile


@dataclass(frozen=True, slots=True)
class Quote:
    time_ms: int
    bid: int
    asks: tuple
    valid: bool = True


def load_quotes(path):
    with ZipFile(path) as archive:
        messages, = [name for name in archive.namelist() if "_message_" in name and name.endswith(".csv")]
        book, = [name for name in archive.namelist() if "_orderbook_" in name and name.endswith(".csv")]
        with archive.open(messages) as events, archive.open(book) as levels:
            rows = zip_longest(csv.reader(line.decode() for line in events),
                               csv.reader(line.decode() for line in levels))
            quotes = []
            for event, row in rows:
                if event is None or row is None:
                    raise ValueError("Message and order-book row counts differ.")
                if len(row) < 4 or len(row) % 4:
                    raise ValueError("Expected four columns per order-book level.")
                ask_levels = zip(map(int, row[::4]), map(int, row[1::4]))
                asks = tuple((price, size) for price, size in ask_levels
                             if 0 < price < 9999999999 and size > 0)
                bid = int(row[2])
                # Round event times upward so a fractional-ms quote cannot appear early.
                seconds, _, fraction = event[0].partition(".")
                millis = int((fraction + "000")[:3])
                millis += any(digit != "0" for digit in fraction[3:])
                valid = bool(asks and 0 < bid < asks[0][0] and int(row[3]) > 0
                             and event[1] != "7")
                quotes.append(Quote(int(seconds) * 1000 + millis, bid, asks, valid))
    if len(quotes) < 2 or any(b.time_ms < a.time_ms for a, b in zip(quotes, quotes[1:])):
        raise ValueError("Expected at least two chronological quote rows.")
    return quotes


def fill_order(quotes, times, schedule, size, midpoint, depth_pct=100, fee_per_share=0):
    remaining = size
    spent = 0
    completion = None
    consumed = {}
    # Different tested policies are independent hypothetical orders.
    for time, requested in schedule:
        book = quotes[bisect_right(times, time) - 1]
        quantity = min(requested, remaining)
        for price, displayed in book.asks:
            used = consumed.get(price, 0)
            filled = min(quantity, max(0, displayed * depth_pct // 100 - used))
            consumed[price] = used + filled
            quantity -= filled
            remaining -= filled
            spent += filled * price
            if quantity == 0:
                break
        if remaining == 0:
            completion = time
            break
    filled = size - remaining
    cost = ((spent / filled + fee_per_share * 10000) / midpoint - 1) * 10000 if filled else None
    return filled, cost, completion


def replay(quotes, sizes, deadline_ms, latency_ms, cutoff_cents, depth_pct=100, fee_per_share=0):
    times = [quote.time_ms for quote in quotes]
    first = ceil(times[0] / deadline_ms) * deadline_ms
    for arrival in range(first, times[-1] - deadline_ms + 1, deadline_ms):
        deadline = arrival + deadline_ms
        start = bisect_right(times, arrival) - 1
        stop = bisect_right(times, deadline)
        states = quotes[start:stop]
        if any(not quote.valid for quote in states):
            continue
        midpoint = (states[0].bid + states[0].asks[0][0]) / 2
        visible_depth = sum(displayed * depth_pct // 100 for _, displayed in states[0].asks)
        trigger = deadline
        for index, quote in enumerate(states):
            if index + 1 < len(states) and quote.time_ms == states[index + 1].time_ms:
                continue
            execution = max(arrival, quote.time_ms) + latency_ms
            if execution > deadline:
                break
            if quote.asks[0][0] - quote.bid <= cutoff_cents * 100:
                trigger = execution
                break
        for size in sizes:
            now = arrival + latency_ms
            halfway = now + (deadline - now) // 2
            slice_size = (size + 2) // 3
            policies = {
                "buy_now": [(now, size)],
                "buy_now_retries": [(now, size), (halfway, size), (deadline, size)],
                "split": [(now, slice_size), (halfway, slice_size), (deadline, size)],
                "wait_for_spread": [(trigger, size)],
                "depth_first": [(now, min(size, visible_depth)), (halfway, size), (deadline, size)],
            }
            for policy, schedule in policies.items():
                filled, cost, completed = fill_order(quotes, times, schedule, size, midpoint,
                                                     depth_pct, fee_per_share)
                yield {
                    "arrival_ms": arrival, "size": size, "policy": policy,
                    "filled": filled, "cost_bps": cost,
                    "unfilled": size - filled,
                    "marked_cost_bps": ((cost or 0) * filled + (size - filled)
                                        * ((states[-1].asks[0][0] + fee_per_share * 10000)
                                           / midpoint - 1) * 10000) / size,
                    "completion_ms": None if completed is None else completed - arrival,
                }


def percentile(values, fraction):
    return sorted(values)[ceil(len(values) * fraction) - 1] if values else None


def block_interval(blocks, draws=2000):
    """Return percentile bounds for a ratio of sums over resampled time blocks."""
    if sum(count > 0 for _, count in blocks) < 10:
        return None
    rng = random.Random(2027)
    estimates = []
    for _ in range(draws):
        sample = rng.choices(blocks, k=len(blocks))
        count = sum(count for _, count in sample)
        if count:
            estimates.append(sum(total for total, _ in sample) / count)
    estimates.sort()
    return [estimates[int(.025 * (len(estimates) - 1))],
            estimates[int(.975 * (len(estimates) - 1))]]


def summarize(rows, block_minutes=5, baseline_policy="buy_now"):
    baseline = {(row["size"], row["arrival_ms"]): row for row in rows
                if row["policy"] == baseline_policy}
    groups = {}
    for row in rows:
        groups.setdefault((row["size"], row["policy"]), []).append(row)
    for (size, policy), group in groups.items():
        complete = [row for row in group if row["filled"] == size]
        paired = []
        blocks = {}
        for row in group:
            reference = baseline[size, row["arrival_ms"]]
            block = row["arrival_ms"] // (block_minutes * 60000)
            cost_total, cost_count, completion_total, trial_count = blocks.get(block, (0, 0, 0, 0))
            both_complete = row["filled"] == reference["filled"] == size
            if both_complete:
                delta = row["cost_bps"] - reference["cost_bps"]
                paired.append(delta)
                cost_total += delta
                cost_count += 1
            completion_delta = int(row["filled"] == size) - int(reference["filled"] == size)
            blocks[block] = (cost_total, cost_count, completion_total + 100 * completion_delta,
                             trial_count + 1)
        full_costs = [row["cost_bps"] for row in complete]
        yield {
            "size": size, "policy": policy, "trials": len(group),
            "complete": len(complete),
            "fill_pct": 100 * sum(row["filled"] for row in group) / (len(group) * size),
            "mean_unfilled_shares": mean(size - row["filled"] for row in group),
            "mean_penalized_cost_bps": mean(row["penalized_cost_bps"] for row in group)
            if "penalized_cost_bps" in group[0] else None,
            "mean_bps_full": mean(full_costs) if full_costs else None,
            "p95_bps_full": percentile(full_costs, .95),
            "paired_trials": len(paired),
            "paired_delta_bps": mean(paired) if paired else None,
            "cost_delta_95_ci_bps": block_interval([(a, b) for a, b, _, _ in blocks.values()]),
            "completion_delta_pp": sum(c for _, _, c, _ in blocks.values()) / len(group),
            "completion_delta_95_ci_pp": block_interval([(c, d) for _, _, c, d in blocks.values()]),
            "time_blocks": len(blocks),
            "p95_completion_ms": percentile([row["completion_ms"] for row in complete], .95),
        }


def demo_quotes():
    return [
        Quote(ms, bid, asks)
        for ms, bid, asks in [
            (0, 100000, ((100600, 2), (101000, 3))),
            (1000, 100100, ((100400, 3), (100900, 3))),
            (5000, 100000, ((100300, 4), (100900, 4))),
            (10000, 100000, ((100800, 4), (101100, 4))),
        ]
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="*", type=Path, help="LOBSTER ZIPs or Databento MBP-10 CSVs (one symbol and session per file)")
    parser.add_argument("--demo", action="store_true", help="run a small example with known quotes")
    parser.add_argument("--sizes", nargs="+", type=int, default=[1, 100, 1000])
    parser.add_argument("--deadline-ms", type=int, default=10000)
    parser.add_argument("--latency-ms", type=int, default=50)
    parser.add_argument("--cutoff-cents", type=int, default=5)
    parser.add_argument("--depth-pct", type=int, default=100, help="percent of displayed shares assumed executable")
    parser.add_argument("--fee-per-share", type=float, default=0, help="fee in dollars per filled share")
    parser.add_argument("--block-minutes", type=int, default=5, help="time block length for 95%% intervals")
    parser.add_argument("--miss-penalty-bps", type=float, default=5, help="extra basis points per unfilled share")
    parser.add_argument("--output", type=Path, help="directory for per-order CSV and summary JSON")
    args = parser.parse_args()
    if args.demo == bool(args.archives):
        parser.error("choose --demo or provide one or more ZIP archives")
    if min(args.sizes) < 1 or not 0 <= args.latency_ms < args.deadline_ms or args.cutoff_cents < 1:
        parser.error("sizes and cutoff must be positive and latency must be in [0, deadline)")
    if not 1 <= args.depth_pct <= 100 or not isfinite(args.fee_per_share) or args.fee_per_share < 0:
        parser.error("depth percentage must be 1–100 and fees must be finite and nonnegative")
    if not isfinite(args.miss_penalty_bps) or args.miss_penalty_bps < 0:
        parser.error("miss penalty must be finite and nonnegative")
    if args.block_minutes < 1:
        parser.error("block length must be positive")
    if args.demo and args.sizes == [1, 100, 1000]:
        args.sizes = [1, 5, 10]
    summaries = []
    all_rows = []
    for path in args.archives or [None]:
        started = perf_counter()
        try:
            if path and path.suffix.lower() == ".csv":
                quotes = list(read_mbp10(path, Quote))
                if len(quotes) < 2 or any(b.time_ms < a.time_ms for a, b in zip(quotes, quotes[1:])):
                    raise ValueError("Expected at least two chronological quote rows.")
            else:
                quotes = load_quotes(path) if path else demo_quotes()
        except (BadZipFile, OSError, ValueError, IndexError, InvalidOperation) as error:
            parser.error(f"{path}: {error}")
        loaded = perf_counter()
        rows = list(replay(quotes, sorted(set(args.sizes)), args.deadline_ms,
                           args.latency_ms, args.cutoff_cents, args.depth_pct, args.fee_per_share))
        replay_seconds = perf_counter() - loaded
        if not rows:
            parser.error(f"{path}: no usable windows for this deadline")
        for row in rows:
            row["penalized_cost_bps"] = (row["marked_cost_bps"]
                                         + args.miss_penalty_bps * row["unfilled"] / row["size"])
        name = path.name if path else "synthetic demo"
        stats = list(summarize(rows, args.block_minutes))
        summaries.append(dict(dataset=name, quotes=len(quotes), load_seconds=loaded - started,
                              replay_seconds=replay_seconds, trials_per_second=len(rows) / replay_seconds,
                              results=stats,
                              depth_first_vs_equal_retries=[
                                  row for row in summarize(rows, args.block_minutes, "buy_now_retries")
                                  if row["policy"] == "depth_first"
                              ]))
        if args.output:
            all_rows.extend(dict(dataset=name, **row) for row in rows)
        print(f"\n{name}: {len(quotes):,} quotes | {len(rows):,} policy trials | "
              f"load {loaded - started:.3f}s | replay {replay_seconds:.3f}s")
        print(" Shares  Policy            Complete   Filled %   Mean bps   P95 bps   Paired Δ   P95 time ms   Unfilled   All-order bps")
        for row in stats:
            values = [
                row[key]
                for key in (
                    "fill_pct", "mean_bps_full", "p95_bps_full",
                    "paired_delta_bps", "p95_completion_ms",
                    "mean_unfilled_shares", "mean_penalized_cost_bps",
                )
            ]
            formatted = ["—" if value is None else f"{value:.3f}" for value in values]
            complete = f'{row["complete"]}/{row["trials"]}'
            print(f'{row["size"]:>7}  {row["policy"]:<17} {complete:>9}'
                  + "".join(f"{value:>11}" for value in formatted))
            if row["policy"] != "buy_now":
                cost_ci = row["cost_delta_95_ci_bps"]
                fill_ci = row["completion_delta_95_ci_pp"]
                cost_label = f"[{cost_ci[0]:+.3f}, {cost_ci[1]:+.3f}] bps" if cost_ci else "unavailable"
                fill_label = f"[{fill_ci[0]:+.2f}, {fill_ci[1]:+.2f}] pp" if fill_ci else "unavailable"
                print(f"         95% intervals vs buy-now | cost {cost_label} | completion {fill_label}")

        for size in sorted(set(args.sizes)):
            retries = [
                row for row in rows
                if row["size"] == size and row["policy"] == "buy_now_retries"
            ]
            split = [
                row for row in rows
                if row["size"] == size and row["policy"] == "split"
            ]

            retries_completed = sum(row["unfilled"] == 0 for row in retries)
            split_completed = sum(row["unfilled"] == 0 for row in split)
            completion_delta = 100 * (retries_completed - split_completed) / len(retries)

            print(f"\n{size:,} shares | Retries vs. fixed split")
            print(f"Completion difference: {completion_delta:+.1f} percentage points")

            for penalty in (0, 5, 20, 35):
                retries_cost = mean(
                    row["marked_cost_bps"] + penalty * row["unfilled"] / size
                    for row in retries
                )
                split_cost = mean(
                    row["marked_cost_bps"] + penalty * row["unfilled"] / size
                    for row in split
                )
                print(
                    f"Penalty {penalty:>2} bps | Retries {retries_cost:.3f} | "
                    f"Split {split_cost:.3f} | Difference {retries_cost - split_cost:+.3f} bps"
                )

    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        with (args.output / "orders.csv").open("w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=all_rows[0])
            writer.writeheader()
            writer.writerows(all_rows)

        config = {
            key: getattr(args, key)
            for key in (
                "sizes", "deadline_ms", "latency_ms", "cutoff_cents",
                "depth_pct", "fee_per_share", "block_minutes", "miss_penalty_bps",
            )
        }
        (args.output / "summary.json").write_text(
            json.dumps(dict(config=config, datasets=summaries), indent=2) + "\n"
        )


if __name__ == "__main__":
    main() 