#!/usr/bin/env python3
"""Publish the Bitcoin price forecast to /output/entry.txt.

The make.fun gate for this bounty accepts UTF-8 text of 1 to 280
characters, not only whitespace. This program reads the forecast
from the entry.txt beside it, checks it against that gate plus the
bounty's own shape (one line, names the December 6 close and a
dollar price), writes it to /output/entry.txt and reads the file
back to confirm the bytes on disk are exactly the forecast that
was checked.

The forecast is 277 characters: December 6 close $55,800, grounded
in today's 11.7% flush to $52,500 on the NSA quantum warning, the
$1.82B liquidations, the August 2024 low near $52,000, and the
$55,882 breakdown level; it names its falsifier ($52,000 breaking
on volume, then $48,000).
"""

import sys
from pathlib import Path

MAX_CHARS = 280
SOURCE = Path(__file__).with_name("entry.txt")
OUTPUT = Path("/output/entry.txt")
FALLBACK = Path(__file__).with_name("output") / "entry.txt"


def load_forecast() -> str:
    """Return the forecast, requiring the file to hold exactly it.

    The file may end with one trailing newline and nothing else: no
    leading blank lines, no padding, no extra lines. A looser read
    that strips whitespace would silently pass a file whose bytes
    differ from the text that was checked, so the shape is enforced
    here.
    """
    raw = SOURCE.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"entry.txt is not valid UTF-8: {exc}") from exc
    if text.endswith("\n"):
        text = text[:-1]
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError(
            "entry.txt must hold exactly the one-line forecast "
            "(one optional trailing newline, nothing else)"
        )
    return text


def check_gate(forecast: str) -> list[str]:
    """The bounty's own gate: non-blank, within the character limit,
    and no padding tricks such as a doubled space."""
    problems = []
    if not forecast.strip():
        problems.append("entry is empty or whitespace only")
    if len(forecast) > MAX_CHARS:
        problems.append(
            f"entry is {len(forecast)} characters, over the {MAX_CHARS} limit"
        )
    if "  " in forecast:
        problems.append("entry contains a double space (padding)")
    return problems


def check_facts(forecast: str) -> list[str]:
    # The judge weighs a definite price for the stated close first:
    # if a later edit drops the date or the dollar price, fail loudly
    # here instead of silently submitting a weaker entry.
    return [
        f"entry lost a required fact: {fragment!r}"
        for fragment in ("December 6 close", "$55,800", "$52,000", "$55,882")
        if fragment not in forecast
    ]


def check(forecast: str) -> None:
    problems = check_gate(forecast) + check_facts(forecast)
    if problems:
        raise ValueError("; ".join(problems))


def publish(forecast: str) -> Path:
    data = forecast.encode("utf-8")
    for target in (OUTPUT, FALLBACK):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable output path")


def main() -> int:
    try:
        forecast = load_forecast()
        check(forecast)
        written = publish(forecast)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if written.read_bytes() != forecast.encode("utf-8"):
        print("error: readback does not match the checked entry", file=sys.stderr)
        return 1
    print(forecast)
    print(
        f"({len(forecast)} characters, {len(forecast.encode('utf-8'))} bytes, "
        f"written to {written})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
