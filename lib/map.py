"""Walk a light along each addressable header to find where each fan begins."""
import sys
import termios
import tty

import layout
from play import BOARD

HELP = """One LED is white. Walk it along the header and mark where each fan begins.

  right or space  next LED          left   back one
  n    the white LED is the first one on a NEW fan
  enter  the white LED is the last one on this header
  s    nothing lights up on this header     q  quit, saving nothing

If the white LED vanishes you are past the end: go left until it is back.
"""


def key():
    c = sys.stdin.read(1)
    if c == "\x1b":
        return {"[C": "next", "[D": "back"}.get(sys.stdin.read(2), "")
    return {" ": "next", "n": "new", "\r": "done", "\n": "done",
            "s": "skip", "q": "quit", "\x03": "quit"}.get(c, "")


def walk(name, count, show):
    at, starts = 0, [0]
    while True:
        px = [(0, 0, 0)] * count
        for i in range(at):
            fan = sum(s <= i for s in starts)
            px[i] = (0, 0, 50) if fan % 2 else (40, 0, 30)
        px[at] = (255, 255, 255)
        show(px)
        print(f"\r\x1b[K{name}: LED {at + 1}, fan {len(starts)}", end="", flush=True)
        k = key()
        if k == "next":
            at = min(at + 1, count - 1)
        elif k == "back":
            at = max(at - 1, 0)
            starts = [s for s in starts if s <= at]
        elif k == "new" and at not in starts:
            starts.append(at)
        elif k == "done":
            return [b - a for a, b in zip(starts, starts[1:] + [at + 1])]
        elif k == "skip":
            return []
        elif k == "quit":
            return None


def main():
    if not sys.stdin.isatty():
        sys.exit("lights map: run this in a terminal")
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    from openrgb import OpenRGBClient
    from openrgb.utils import RGBColor

    board = next((d for d in OpenRGBClient(name="lights").devices if BOARD in d.name), None)
    if board is None:
        sys.exit("lights: OpenRGB does not show the board")
    headers = [z for z in board.zones if z.name.startswith(f"Addressable Header {only}")]
    if not headers:
        sys.exit(f"lights map: no addressable header {only}")
    board.set_mode("direct")
    print(HELP)
    found, old = (layout.load() or {}) if only else {}, termios.tcgetattr(sys.stdin)
    # Unbuffered, or an arrow key's later bytes would be lost to the next read.
    sys.stdin = open(sys.stdin.fileno(), "r", buffering=1, newline="", closefd=False)
    try:
        tty.setraw(sys.stdin, termios.TCSADRAIN)
        for z in headers:
            first = sum(len(o.leds) for o in board.zones if o.id < z.id)

            def show(px):
                all_ = [RGBColor(0, 0, 0)] * len(board.leds)
                all_[first:first + len(px)] = [RGBColor(*p) for p in px]
                board.set_colors(all_, fast=True)

            fans = walk(z.name, len(z.leds), show)
            if fans is None:
                print("\r\nnothing saved\r")
                return
            found[z.name] = fans
            print(f"\r\x1b[K{z.name}: {fans or 'nothing'}\r")
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)
    layout.save(found)
    print(f"saved to {layout.PATH}\nnow try: lights fans relay")


if __name__ == "__main__":
    main()
