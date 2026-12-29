"""Summarize a local Apache Common Log Format file without printing client details."""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

# Accept Common Log Format and the extra fields in a combined access log.
RECORD = re.compile(
    r'^\S+ \S+ \S+ \[[^\]]+\] "[^"]*" ([1-5]\d\d) (\d+|-)(?:\s.*)?$'
)


def summarize(lines):
    codes = Counter()
    skipped = 0
    for line in lines:
        match = RECORD.fullmatch(line.strip())
        if match:
            codes[int(match.group(1))] += 1
        else:
            skipped += 1
    return codes, skipped


def report(lines, limit):
    codes, skipped = summarize(lines)
    total = sum(codes.values())
    if not total:
        return f"No valid requests. Skipped rows: {skipped}", 2
    failures = sum(count for code, count in codes.items() if code >= 500)
    rate = 100 * failures / total
    warning = rate > limit
    summary = [
        f"Requests: {total} | Skipped rows: {skipped}",
        "HTTP counts: " + ", ".join(f"{k}={codes[k]}" for k in sorted(codes)),
        f"5xx rate: {rate:.2f}% ({failures}/{total}) | Limit: {limit:g}%",
        "ALERT: 5xx rate above limit" if warning else "OK: 5xx rate within limit",
    ]
    return "\n".join(summary), int(warning)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?",
                        default=Path(__file__).with_name("sample.txt"))
    parser.add_argument("--limit", type=float, default=20, help="5xx limit in percent")
    args = parser.parse_args()
    if not 0 <= args.limit <= 100:
        parser.error("--limit must be between 0 and 100")
    try:
        with args.file.open(encoding="utf-8", errors="replace") as source:
            message, result = report(source, args.limit)
    except OSError as err:
        print(f"Cannot open input: {err.strerror}", file=sys.stderr)
        return 2
    print(message)
    return result


if __name__ == "__main__":
    sys.exit(main())
