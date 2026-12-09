#!/usr/bin/env python3
"""The Funniest Thing Your Phone Would Say.

Writes one line -- the funniest thing a phone would say if it could
talk -- to /output/entry.txt (or argv[1]).

The line: the phone has watched its owner rehearse "I'm fine" in the
front camera 47 times, and the camera believes the owner even less
than the phone does. One clear idea, in the phone's own voice, with a
turn the reader does not see coming but believes at once.

Deterministic and offline: no randomness, no time, no network, no
input files. The program checks its own line against the bounty gate
(1-200 UTF-8 characters, not only whitespace) plus on-task guards,
writes it exactly, reads it back and prints its sha256.
"""

import hashlib
import os
import sys

LINE = (
    "I've watched you rehearse 'I'm fine' in my front camera 47 times, "
    "and honestly, the camera believes you even less than I do."
)

# Angles already crowded in the field, or recycled from earlier entries:
# battery percentages, drops, snoozes, storage/screenshots, autocorrect,
# screen-time counts, unsent drafts, and every previous excuse/one-liner.
FORBIDDEN = (
    "battery",
    "1%",
    "snooze",
    "alarm",
    "dropped",
    "toilet",
    "storage",
    "screenshot",
    "autocorrect",
    "recalculating",
    "traffic light",
    "bugs don't work weekends",
    "rename a column",
    "photo of my lunch",
    "11:59",
    "bus",
    "takeout",
    "leftovers",
    "meal prep",
    "unsent",
    "tab",
    "screen time",
    "charger",
)


def check(line: str) -> None:
    """Raise ValueError if the line fails the bounty gate or the guards."""
    if not 1 <= len(line) <= 200:
        raise ValueError(f"length {len(line)} outside 1-200 characters")
    if not line.strip():
        raise ValueError("line is only whitespace")
    if line != line.strip():
        raise ValueError("leading or trailing space")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if any(ord(c) < 32 or ord(c) == 127 for c in line):
        raise ValueError("control character in line")
    if line.count(".") != 1 or not line.endswith("."):
        raise ValueError("line must be exactly one sentence ending with '.'")
    if any(c in line for c in "!;?"):
        raise ValueError("line must not contain '!', ';' or '?'")
    if ":" in line:
        raise ValueError("line must not contain ':'")
    if "  " in line:
        raise ValueError("double space in line")
    # On-task: the voice must belong to a phone, speaking about itself.
    if "front camera" not in line:
        raise ValueError("line must mention the front camera")
    if "I'm fine" not in line:
        raise ValueError("line must contain the rehearsed 'I'm fine'")
    lowered = line.lower()
    for phrase in FORBIDDEN:
        if phrase in lowered:
            raise ValueError(f"forbidden crowded/recycled angle: {phrase!r}")


def main(argv) -> int:
    check(LINE)
    out = argv[1] if len(argv) > 1 else "/output/entry.txt"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    data = LINE.encode("utf-8")
    with open(out, "wb") as f:
        f.write(data)
    with open(out, "rb") as f:
        back = f.read()
    if back != data:
        raise ValueError("read-back differs from what was written")
    print(hashlib.sha256(data).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
