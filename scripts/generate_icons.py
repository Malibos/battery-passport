#!/usr/bin/env python3
"""Write simple PNG icons without third-party libraries."""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
ICONS = PUBLIC / "icons"
ICONS.mkdir(parents=True, exist_ok=True)


def png(width: int, height: int, pixels: bytes) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(pixels[y * stride : (y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"".join(
        [
            b"\x89PNG\r\n\x1a\n",
            chunk(b"IHDR", ihdr),
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)),
            chunk(b"IEND", b""),
        ]
    )


def lerp(a, b, t):
    return int(a + (b - a) * t)


def draw_icon(size: int, *, maskable: bool = False) -> bytes:
    pixels = bytearray(size * size * 4)
    pad = int(size * (0.18 if maskable else 0.10))
    cx = cy = size / 2

    bg0 = (7, 11, 16)
    bg1 = (16, 32, 28)
    lime = (200, 245, 66)
    ink = (7, 11, 16)
    teal = (62, 224, 194)

    def setp(x, y, r, g, b, a=255):
        if 0 <= x < size and 0 <= y < size:
            i = (y * size + x) * 4
            pixels[i : i + 4] = bytes((r, g, b, a))

    for y in range(size):
        ty = y / (size - 1)
        for x in range(size):
            tx = x / (size - 1)
            # radial-ish dark field
            d = ((tx - 0.5) ** 2 + (ty - 0.55) ** 2) ** 0.5
            t = min(1.0, d * 1.4)
            r = lerp(bg1[0], bg0[0], t)
            g = lerp(bg1[1], bg0[1], t)
            b = lerp(bg1[2], bg0[2], t)
            # faint grid
            if x % max(8, size // 24) == 0 or y % max(8, size // 24) == 0:
                r, g, b = lerp(r, 30, 0.18), lerp(g, 48, 0.18), lerp(b, 38, 0.18)
            setp(x, y, r, g, b)

    # rounded battery body
    bw = int(size * 0.42)
    bh = int(size * 0.58)
    x0 = int(cx - bw / 2)
    y0 = int(cy - bh / 2 + size * 0.04)
    x1 = x0 + bw
    y1 = y0 + bh
    rad = max(8, size // 14)
    cap_h = int(size * 0.07)
    cap_w = int(size * 0.18)
    cap_x0 = int(cx - cap_w / 2)
    cap_y0 = y0 - cap_h + 2
    fill_top = y1 - int(bh * 0.62)

    def inside_round_rect(x, y, l, t, r, b, radius):
        if x < l or x > r or y < t or y > b:
            return False
        if l + radius < x < r - radius or t + radius < y < b - radius:
            return True
        corners = [
            (l + radius, t + radius),
            (r - radius, t + radius),
            (l + radius, b - radius),
            (r - radius, b - radius),
        ]
        for i, (cx_, cy_) in enumerate(corners):
            if (i == 0 and x < l + radius and y < t + radius) or (
                i == 1 and x > r - radius and y < t + radius
            ) or (i == 2 and x < l + radius and y > b - radius) or (
                i == 3 and x > r - radius and y > b - radius
            ):
                return (x - cx_) ** 2 + (y - cy_) ** 2 <= radius ** 2
        return True

    # terminal
    for y in range(cap_y0, y0 + 2):
        for x in range(cap_x0, cap_x0 + cap_w):
            if inside_round_rect(x, y, cap_x0, cap_y0, cap_x0 + cap_w - 1, y0 + 4, size // 28):
                setp(x, y, *lime)

    # body fill (charge)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if not inside_round_rect(x, y, x0, y0, x1 - 1, y1 - 1, rad):
                continue
            if y >= fill_top:
                gy = (y - fill_top) / max(1, y1 - fill_top)
                setp(x, y, lerp(lime[0], teal[0], gy), lerp(lime[1], teal[1], gy), lerp(lime[2], teal[2], gy))
            else:
                setp(x, y, 22, 34, 30)

    # bolt
    bolt = [
        (0.52, 0.34),
        (0.40, 0.52),
        (0.48, 0.52),
        (0.44, 0.70),
        (0.62, 0.48),
        (0.53, 0.48),
        (0.58, 0.34),
    ]
    xs = [p[0] * size for p in bolt]
    ys = [p[1] * size for p in bolt]

    def point_in_poly(px, py):
        n = len(bolt)
        inside = False
        j = n - 1
        for i in range(n):
            xi, yi = xs[i], ys[i]
            xj, yj = xs[j], ys[j]
            intersect = ((yi > py) != (yj > py)) and (
                px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi
            )
            if intersect:
                inside = not inside
            j = i
        return inside

    minx, maxx = int(min(xs)) - 1, int(max(xs)) + 1
    miny, maxy = int(min(ys)) - 1, int(max(ys)) + 1
    for y in range(miny, maxy):
        for x in range(minx, maxx):
            if point_in_poly(x + 0.5, y + 0.5):
                setp(x, y, *ink)

    # safe padding ring for maskable
    if maskable:
        for y in range(size):
            for x in range(size):
                if x < pad * 0.15 or y < pad * 0.15 or x > size - pad * 0.15 or y > size - pad * 0.15:
                    pass

    return png(size, size, bytes(pixels))


def main():
    (PUBLIC / "favicon.png").write_bytes(draw_icon(32))
    (PUBLIC / "apple-touch-icon.png").write_bytes(draw_icon(180))
    (ICONS / "icon-192.png").write_bytes(draw_icon(192))
    (ICONS / "icon-512.png").write_bytes(draw_icon(512))
    (ICONS / "maskable-512.png").write_bytes(draw_icon(512, maskable=True))
    print("icons written")


if __name__ == "__main__":
    main()
