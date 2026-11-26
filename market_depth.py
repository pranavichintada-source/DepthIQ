"""Read a single-symbol, single-session Databento MBP-10 CSV export."""

import csv
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def received_ms(value):
    if value.isdigit():
        return (int(value) + 999999) // 1000000
    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if timestamp.utcoffset() is None:
        raise ValueError("MBP-10 timestamps must include a UTC offset.")
    delta = timestamp - EPOCH
    # ISO strings can carry more than six fractional digits.
    fractional = value.partition(".")[2]
    extra_digit = bool(len(fractional) > 6 and fractional[6].isdigit()
                       and any(d != "0" for d in fractional[6:].split("+")[0].split("-")[0].rstrip("Z")))
    micros = (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds
    return (micros + int(extra_digit) + 999) // 1000


def price_units(value):
    if not value:
        return 0
    number = Decimal(value)
    return int((number * 10000).to_integral_value(rounding=ROUND_HALF_UP)) if number.is_finite() else 0


def read_mbp10(path, quote_type):
    with path.open(newline="") as file:
        reader = csv.DictReader(file)
        columns = {"ts_recv", "instrument_id", "bid_px_00", "bid_sz_00"}
        columns.update(f"ask_{field}_{level:02}" for level in range(10) for field in ("px", "sz"))
        if not columns.issubset(reader.fieldnames or ()):
            raise ValueError("Expected a Databento MBP-10 CSV with ten ask levels and receive timestamps.")
        instrument = None
        date = None
        for row in reader:
            time_ms = received_ms(row["ts_recv"])
            row_date = time_ms // 86400000
            if instrument is None:
                instrument, date = row["instrument_id"], row_date
            if row["instrument_id"] != instrument or row_date != date:
                raise ValueError("Use one instrument and one session per CSV.")
            asks = []
            for level in range(10):
                size = int(row[f"ask_sz_{level:02}"] or 0)
                if size > 0:
                    price = price_units(row[f"ask_px_{level:02}"])
                    if price > 0:
                        asks.append((price, size))
            bid = price_units(row["bid_px_00"])
            valid = bool(asks and 0 < bid < asks[0][0] and int(row["bid_sz_00"] or 0) > 0)
            yield quote_type(time_ms, bid, tuple(asks), valid)
