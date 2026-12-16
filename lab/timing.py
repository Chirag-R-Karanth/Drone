"""Inspect timestamp spacing in a dashboard recording."""
import argparse
from collections import Counter
import json
import math
from .twin import demo, replay


def summarize(rows):
    previous = None
    histogram = Counter()
    gaps = []
    for index, row in enumerate(rows, 1):
        t = row[0]
        if t is None or not math.isfinite(t) or t < 0:
            raise ValueError(f"invalid timestamp at sample {index}")
        if previous is not None:
            if t <= previous:
                raise ValueError(f"time did not advance at sample {index}")
            ms = round((t - previous) * 1000, 6)
            histogram[ms] += 1
            if ms > 30:
                gaps.append(index)
        previous = t
    if not histogram:
        raise ValueError("need at least two samples")
    return dict(samples=histogram.total() + 1, interval_ms=dict(sorted(histogram.items())),
                gaps_over_30_ms=len(gaps), first_gap_ends_at=gaps[0] if gaps else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true")
    source.add_argument("--csv")
    args = parser.parse_args()
    try:
        result = summarize(demo() if args.demo else replay(args.csv))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(dict(source="synthetic demo" if args.demo else args.csv, **result), indent=2))


if __name__ == "__main__":
    main()
