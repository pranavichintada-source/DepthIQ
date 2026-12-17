"""Independent Nasdaq MBP-10 snapshot audit. Run beside the original CSVs.
python analyze_liquidity.py 20261123  or  python analyze_liquidity.py --all
Uses UTC receive times, 10-second arrivals and 50 ms first attempts.
Only paired, valid snapshots with updates within one second are retained.
This diagnostic does not reproduce the replay's whole-window validity filter.
"""
import argparse
import csv
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean, median

DATES = "20261123 20261124 20261125 20261127 20261130 20261201 20261202 20261203 20261204".split()
SYMBOLS = ("GOOG", "MSFT")


def grid(day):
    start = datetime.strptime(day, "%Y%m%d").replace(hour=14, minute=30)
    close = start.replace(hour=18 if day == "20261127" else 21, minute=0)
    t = start + timedelta(seconds=10)
    while t + timedelta(seconds=10) < close:
        for ms in (0, 50):
            yield (t + timedelta(milliseconds=ms)).strftime("%Y-%m-%dT%H:%M:%S.%f") + "000"
        t += timedelta(seconds=10)


def snapshot(row):
    bid = float(row["bid_px_00"] or 0)
    ask = float(row["ask_px_00"] or 0)
    if not 0 < bid < ask or int(row["bid_sz_00"] or 0) <= 0:
        return None
    sizes = []
    last = 0
    for i in range(10):
        n = int(row[f"ask_sz_{i:02}"] or 0)
        if n == 0:
            break
        px = float(row[f"ask_px_{i:02}"] or 0)
        if n < 0 or not last < px < float("inf"):
            return None
        sizes.append(n)
        last = px
    if not sizes:
        return None
    return sizes[0], sum(sizes), sum(n // 2 for n in sizes), 20000 * (ask-bid)/(ask+bid)


def scan(path, symbol, targets):
    print("Reading", path, flush=True)
    out = {}
    previous = None
    stamp = ""
    idx = 0
    instrument = None
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        fields = next(reader)
        col = {name: fields.index(name) for name in ("symbol", "ts_recv", "instrument_id")}
        for line, row in enumerate(reader, 2):
            if len(row) != len(fields) or row[col["symbol"]] != symbol:
                raise ValueError(f"{path}:{line} unexpected symbol or row length")
            ident = row[col["instrument_id"]]
            if instrument is None:
                instrument = ident
            raw = row[col["ts_recv"]]
            if ident != instrument or not raw.endswith("Z") or raw[:10] != targets[0][:10]:
                raise ValueError(f"{path}:{line} check instrument, date or UTC format")
            now = raw[:-1]
            if len(now) == 19:
                now += "."
            now = now.ljust(29, "0")
            if now < stamp:
                raise ValueError(f"{path}:{line} timestamps out of order")
            # Last update at or before each target, including ties.
            while idx < len(targets) and targets[idx] < now:
                t = targets[idx]
                if previous is not None:
                    age = datetime.fromisoformat(t[:26]) - datetime.fromisoformat(stamp[:26])
                    if age < timedelta(seconds=1):
                        book = snapshot(dict(zip(fields, previous)))
                        if book:
                            out[t] = book
                idx += 1
            previous, stamp = row, now
    return out


def summarize(books):
    best, full, half, spread = zip(*books)
    def pct(values):
        return round(100 * sum(x >= 1000 for x in values) / len(values), 3)
    return dict(samples=len(full), median_best_ask_shares=median(best),
                mean_depth=round(fmean(full), 2), median_depth=median(full),
                median_order_to_depth=round(median(1000/x for x in full), 4),
                median_spread_bps=round(median(spread), 4),
                full_fits_pct=pct(full), half_fits_pct=pct(half))


def run(day):
    targets = list(grid(day))
    data = {}
    for sym in SYMBOLS:
        prefix = "MSFT " if sym == "MSFT" else ""
        data[sym] = scan(Path(f"{prefix}xnas-itch-{day}.mbp-10.csv"), sym, targets)
    pairs = [(a,b) for a,b in zip(targets[::2], targets[1::2])
             if all(a in d and b in d for d in data.values())]
    if not pairs:
        raise ValueError(f"{day}: no matched snapshots")
    print(f"{day} matched windows: {len(pairs)}/{len(targets)//2}")
    rows = []
    for period in ["session"] + sorted({a[11:16][:3] + ("00" if a[14:16] < "30" else "30") for a,b in pairs}):
        group = [p for p in pairs if period == "session" or
                 (p[0][11:13] == period[:2] and int(p[0][14:16])//30 == int(period[3:])//30)]
        for sym, books in data.items():
            for i, ms in enumerate((0,50)):
                stats = summarize([books[p[i]] for p in group])
                rows.append(dict(day=day, period_utc=period, symbol=sym, delay_ms=ms, **stats))
                if period == "session":
                    print(f"{sym} +{ms} ms  median depth {stats['median_depth']:,} shares  "
                          f"1,000 shares fit at full depth {stats['full_fits_pct']}%  "
                          f"half depth {stats['half_fits_pct']}%")
    folder = Path("results/liquidity")
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / f"{day}.csv"
    with dest.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("Saved", dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", nargs="?", default=DATES[0], choices=DATES)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    for day in DATES if args.all else [args.day]:
        run(day)
