#!/usr/bin/env python3
"""Count a post's length the way X does (twitter-text v3 weighting).

    python3 xcount.py "post one" "post two"
    echo "post" | python3 xcount.py

Most Latin text counts 1 per character; CJK, most emoji and other
characters outside X's light ranges count 2; every URL counts 23.
Emoji made of several code points can be over-counted slightly.
"""
import re
import sys
import unicodedata

LIMIT = 280
URL_WEIGHT = 23
# X counts these code-point ranges as weight 1; everything else is 2.
LIGHT_RANGES = ((0x0000, 0x10FF), (0x2000, 0x200D), (0x2010, 0x201F), (0x2032, 0x2037))
URL = re.compile(r"https?://\S+", re.IGNORECASE)


def weighted_length(text):
    text = unicodedata.normalize("NFC", text)
    total = 0
    position = 0
    for match in URL.finditer(text):
        total += _chars(text[position:match.start()]) + URL_WEIGHT
        position = match.end()
    return total + _chars(text[position:])


def _chars(text):
    return sum(1 if any(lo <= ord(ch) <= hi for lo, hi in LIGHT_RANGES) else 2 for ch in text)


def main(argv):
    posts = argv or [sys.stdin.read().rstrip("\n")]
    over = False
    for index, post in enumerate(posts, 1):
        length = weighted_length(post)
        over |= length > LIMIT
        print(f"{index}: {length}/{LIMIT} {'OVER' if length > LIMIT else 'ok'}")
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
