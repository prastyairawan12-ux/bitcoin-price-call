#!/usr/bin/env python3
"""Bitcoin Price Call: One Number, One Case.

Writes the exact forecast text to /output/entry.txt.

The entry is one specific BTC/USD price call for 21:00 WIB (14:00 UTC)
on 5 December 2026, plus the reasoning behind it: a $41,500 retest by
tonight, because the bounce from $41,541 is fading, ETF outflows are
still running, and fear at 9 means dip buyers are not stepping in yet.

The program writes exactly 149 bytes of UTF-8 text (149 chars, no
trailing newline) and nothing else. It makes no network calls and is
deterministic: two runs produce byte-identical output.
"""
import os
import sys

ENTRY_TEXT = "$41,500 retest by tonight: the bounce from $41,541 is fading, ETF outflows are still running, and fear at 9 means dip buyers are not stepping in yet."
OUTPUT_PATH = "/output/entry.txt"

# The expected output bytes, computed once from the entry text. Comparing
# against bytes (not decoded text) catches encoding or newline mistakes
# that a plain str comparison would miss.
EXPECTED_BYTES = ENTRY_TEXT.encode("utf-8")


def main():
    # Length guard: the bounty gate requires the entry to be 1-280 chars.
    # The entry is 149 chars, comfortably inside the gate. A guard failure
    # here means the text was edited past the gate, not a runtime error.
    if not 1 <= len(ENTRY_TEXT) <= 280:
        print(f"entry length {len(ENTRY_TEXT)} out of range 1-280", file=sys.stderr)
        return 1
    if not ENTRY_TEXT.strip():
        print("entry is only whitespace", file=sys.stderr)
        return 1
    # The entry must be a single line with no trailing newline: any extra
    # whitespace would change the judged text.
    if ENTRY_TEXT != ENTRY_TEXT.strip() or "\n" in ENTRY_TEXT:
        print("entry must not start/end with whitespace or contain a newline", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    # Write DIRECTLY to the output path (never via tempfile + os.replace,
    # which would leave mode 0600 and fail the server run_completes check).
    with open(OUTPUT_PATH, "wb") as f:
        f.write(EXPECTED_BYTES)

    # The make.fun server grade check (run_completes) requires the output
    # file to be world-readable, i.e. mode 0644. Set it explicitly before
    # exit, because the default mode from open() depends on the umask.
    os.chmod(OUTPUT_PATH, 0o644)

    # Verify-after-write, at the byte level: re-read the raw bytes and
    # compare them to the exact UTF-8 encoding of the entry text. This
    # checks content, byte length (149 bytes) and UTF-8 encoding in one
    # step, and also confirms no newline translation happened.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != EXPECTED_BYTES:
        print(
            f"verify failed: wrote {len(written)} bytes, expected {len(EXPECTED_BYTES)}",
            file=sys.stderr,
        )
        return 1
    try:
        written.decode("utf-8")
    except UnicodeDecodeError:
        print("verify failed: written bytes are not valid UTF-8", file=sys.stderr)
        return 1

    # Verify the mode actually took effect (a failed chmod must not slip
    # through silently to submission).
    mode = os.stat(OUTPUT_PATH).st_mode & 0o777
    if mode != 0o644:
        print(f"verify failed: mode is {oct(mode)}, expected 0o644", file=sys.stderr)
        return 1

    print(f"wrote {OUTPUT_PATH} ({len(ENTRY_TEXT)} chars, {len(EXPECTED_BYTES)} bytes, mode 0644)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
