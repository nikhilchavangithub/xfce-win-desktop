#!/usr/bin/env python3
"""
Generate authentic Windows XP Luna, Windows 7 Aero, and Windows Vista Aero
XFWM4 window decorator themes using pure Python (stdlib struct + zlib).
"""

import math
import os
import struct
import sys
import zlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else (REPO_ROOT / "themes")


def write_png(path: Path, width: int, height: int, pixels: bytearray) -> None:
    """Write RGBA bytearray (length width*height*4) as PNG."""
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(pixels[y * stride : (y + 1) * stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * max(0.0, min(1.0, t))


def lerp_rgba(c1, c2, t: float):
    return (
        int(round(lerp(c1[0], c2[0], t))),
        int(round(lerp(c1[1], c2[1], t))),
        int(round(lerp(c1[2], c2[2], t))),
        int(round(lerp(c1[3], c2[3], t))),
    )


def blend(dst, src):
    sa = src[3] / 255.0
    da = dst[3] / 255.0
    out_a = sa + da * (1.0 - sa)
    if out_a <= 0:
        return (0, 0, 0, 0)
    r = int(round((src[0] * sa + dst[0] * da * (1.0 - sa)) / out_a))
    g = int(round((src[1] * sa + dst[1] * da * (1.0 - sa)) / out_a))
    b = int(round((src[2] * sa + dst[2] * da * (1.0 - sa)) / out_a))
    return (r, g, b, int(round(out_a * 255)))


def sample_stops(stops, t: float):
    t = max(0.0, min(1.0, t))
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        if p0 <= t <= p1:
            local = (t - p0) / (p1 - p0) if p1 > p0 else 0.0
            return lerp_rgba(c0, c1, local)
    return stops[-1][1]


def new_canvas(w: int, h: int, bg=(0, 0, 0, 0)) -> bytearray:
    buf = bytearray(w * h * 4)
    for i in range(0, len(buf), 4):
        buf[i : i + 4] = bytes(bg)
    return buf


def set_px(buf: bytearray, w: int, h: int, x: int, y: int, col) -> None:
    if 0 <= x < w and 0 <= y < h:
        idx = (y * w + x) * 4
        dst = (buf[idx], buf[idx + 1], buf[idx + 2], buf[idx + 3])
        out = blend(dst, col)
        buf[idx : idx + 4] = bytes(out)


def fill_grad(buf: bytearray, w: int, h: int, stops, top_border=None, bottom_border=None):
    for y in range(h):
        t = y / max(1, h - 1)
        col = sample_stops(stops, t)
        if y == 0 and top_border:
            col = top_border
        elif y == h - 1 and bottom_border:
            col = bottom_border
        for x in range(w):
            set_px(buf, w, h, x, y, col)


def draw_rounded_box(buf: bytearray, w: int, h: int, x0: int, y0: int, x1: int, y1: int, radius: int, stops, border_col):
    bw = max(1, x1 - x0)
    bh = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, bh)
        fill_col = sample_stops(stops, t)
        for x in range(x0, x1 + 1):
            # Signed distance to rounded rect
            dx = max(x0 + radius - x, 0, x - (x1 - radius))
            dy = max(y0 + radius - y, 0, y - (y1 - radius))
            dist = math.hypot(dx, dy)
            if dist <= radius + 0.4:
                if dist >= radius - 0.8 or x in (x0, x1) or y in (y0, y1):
                    set_px(buf, w, h, x, y, border_col)
                else:
                    set_px(buf, w, h, x, y, fill_col)


def draw_glyph(buf: bytearray, w: int, h: int, kind: str, cx: int, cy: int, col):
    if kind == "hide":
        for y in (cy + 3, cy + 4):
            for x in range(cx - 4, cx + 5):
                set_px(buf, w, h, x, y, col)
    elif kind == "maximize":
        for x in range(cx - 4, cx + 5):
            set_px(buf, w, h, x, cy - 4, col)
            set_px(buf, w, h, x, cy - 3, col)
            set_px(buf, w, h, x, cy + 4, col)
        for y in range(cy - 4, cy + 5):
            set_px(buf, w, h, cx - 4, y, col)
            set_px(buf, w, h, cx + 4, y, col)
    elif kind == "maximize-toggled":
        # Back square
        for x in range(cx - 2, cx + 5):
            set_px(buf, w, h, x, cy - 5, col)
        for y in range(cy - 5, cy + 2):
            set_px(buf, w, h, cx + 4, y, col)
        # Front square
        for x in range(cx - 4, cx + 3):
            set_px(buf, w, h, x, cy - 2, col)
            set_px(buf, w, h, x, cy - 1, col)
            set_px(buf, w, h, x, cy + 4, col)
        for y in range(cy - 2, cy + 5):
            set_px(buf, w, h, cx - 4, y, col)
            set_px(buf, w, h, cx + 2, y, col)
    elif kind == "close":
        for d in range(-4, 5):
            for ox, oy in ((0, 0), (1, 0), (0, 1)):
                set_px(buf, w, h, cx + d + ox, cy + d + oy, col)
                set_px(buf, w, h, cx + d + ox, cy - d + oy, col)


THEMES = {
    "Win11-Fluent-Light": {
        "height": 32,
        "border_w": 1,
        "title_active": [(0.00, (243, 246, 250, 255)), (1.00, (243, 246, 250, 255))],
        "title_inactive": [(0.00, (246, 247, 249, 255)), (1.00, (246, 247, 249, 255))],
        "frame_active": (212, 218, 226, 255),
        "frame_inactive": (224, 228, 234, 255),
        "top_hi": (243, 246, 250, 255),
        "btn_w": 42,
        "btn_pad": 0,
        "btn_radius": 0,
        "btn_normal": [(0.0, (243, 246, 250, 0)), (1.0, (243, 246, 250, 0))],
        "btn_prelight": [(0.0, (226, 232, 240, 255)), (1.0, (226, 232, 240, 255))],
        "btn_pressed": [(0.0, (210, 218, 228, 255)), (1.0, (210, 218, 228, 255))],
        "btn_inactive": [(0.0, (246, 247, 249, 0)), (1.0, (246, 247, 249, 0))],
        "close_normal": [(0.0, (243, 246, 250, 0)), (1.0, (243, 246, 250, 0))],
        "close_prelight": [(0.0, (196, 43, 28, 255)), (1.0, (196, 43, 28, 255))],
        "close_pressed": [(0.0, (168, 32, 20, 255)), (1.0, (168, 32, 20, 255))],
        "btn_border": (0, 0, 0, 0),
        "glyph_active": (26, 29, 33, 255),
        "glyph_inactive": (130, 138, 148, 255),
        "close_glyph": (26, 29, 33, 255),
        "close_glyph_hover": (255, 255, 255, 255),
        "active_text": "#1A1D21",
        "inactive_text": "#7A828E",
        "title_shadow": "false",
        "shadow_col": "#FFFFFF",
    },
    "Win11-Fluent-Dark": {
        "height": 32,
        "border_w": 1,
        "title_active": [(0.00, (32, 34, 38, 255)), (1.00, (32, 34, 38, 255))],
        "title_inactive": [(0.00, (38, 40, 44, 255)), (1.00, (38, 40, 44, 255))],
        "frame_active": (58, 62, 70, 255),
        "frame_inactive": (48, 51, 58, 255),
        "top_hi": (44, 47, 52, 255),
        "btn_w": 42,
        "btn_pad": 0,
        "btn_radius": 0,
        "btn_normal": [(0.0, (32, 34, 38, 0)), (1.0, (32, 34, 38, 0))],
        "btn_prelight": [(0.0, (52, 56, 62, 255)), (1.0, (52, 56, 62, 255))],
        "btn_pressed": [(0.0, (66, 70, 78, 255)), (1.0, (66, 70, 78, 255))],
        "btn_inactive": [(0.0, (38, 40, 44, 0)), (1.0, (38, 40, 44, 0))],
        "close_normal": [(0.0, (32, 34, 38, 0)), (1.0, (32, 34, 38, 0))],
        "close_prelight": [(0.0, (196, 43, 28, 255)), (1.0, (196, 43, 28, 255))],
        "close_pressed": [(0.0, (168, 32, 20, 255)), (1.0, (168, 32, 20, 255))],
        "btn_border": (0, 0, 0, 0),
        "glyph_active": (243, 244, 246, 255),
        "glyph_inactive": (132, 138, 148, 255),
        "close_glyph": (243, 244, 246, 255),
        "close_glyph_hover": (255, 255, 255, 255),
        "active_text": "#F3F4F6",
        "inactive_text": "#8B939F",
        "title_shadow": "false",
        "shadow_col": "#000000",
    },
    "WinXP-Luna": {
        "height": 30,
        "border_w": 3,
        "title_active": [
            (0.00, (58, 134, 245, 255)),
            (0.14, (45, 118, 240, 255)),
            (0.45, (0, 84, 227, 255)),
            (0.88, (0, 72, 212, 255)),
            (1.00, (0, 52, 178, 255)),
        ],
        "title_inactive": [
            (0.00, (146, 173, 218, 255)),
            (0.25, (124, 152, 204, 255)),
            (1.00, (112, 140, 194, 255)),
        ],
        "frame_active": (0, 72, 204, 255),
        "frame_inactive": (118, 144, 192, 255),
        "top_hi": (122, 180, 255, 255),
        "btn_w": 28,
        "btn_pad": 3,
        "btn_radius": 4,
        "btn_normal": [(0.0, (96, 162, 255, 255)), (0.5, (28, 102, 232, 255)), (1.0, (12, 72, 198, 255))],
        "btn_prelight": [(0.0, (130, 190, 255, 255)), (0.5, (56, 134, 250, 255)), (1.0, (24, 96, 226, 255))],
        "btn_pressed": [(0.0, (10, 62, 180, 255)), (1.0, (28, 96, 214, 255))],
        "btn_inactive": [(0.0, (150, 176, 220, 255)), (1.0, (118, 146, 198, 255))],
        "close_normal": [(0.0, (244, 128, 108, 255)), (0.45, (224, 68, 46, 255)), (1.0, (186, 30, 16, 255))],
        "close_prelight": [(0.0, (255, 152, 132, 255)), (0.45, (242, 86, 62, 255)), (1.0, (206, 42, 24, 255))],
        "close_pressed": [(0.0, (162, 24, 14, 255)), (1.0, (196, 46, 32, 255))],
        "btn_border": (255, 255, 255, 220),
        "glyph_active": (255, 255, 255, 255),
        "glyph_inactive": (235, 242, 255, 210),
        "close_glyph": (255, 255, 255, 255),
        "active_text": "#FFFFFF",
        "inactive_text": "#E3ECFA",
        "title_shadow": "true",
        "shadow_col": "#002B8A",
    },
    "Win7-Aero": {
        "height": 30,
        "border_w": 2,
        "title_active": [
            (0.00, (242, 249, 255, 255)),
            (0.42, (214, 235, 252, 255)),
            (0.50, (196, 224, 249, 255)),
            (1.00, (210, 233, 252, 255)),
        ],
        "title_inactive": [
            (0.00, (238, 244, 250, 255)),
            (1.00, (226, 234, 242, 255)),
        ],
        "frame_active": (118, 174, 224, 255),
        "frame_inactive": (182, 198, 214, 255),
        "top_hi": (255, 255, 255, 255),
        "btn_w": 32,
        "btn_pad": 3,
        "btn_radius": 4,
        "btn_normal": [(0.0, (248, 252, 255, 210)), (0.5, (220, 238, 252, 190)), (1.0, (200, 225, 246, 200))],
        "btn_prelight": [(0.0, (225, 246, 255, 255)), (0.5, (148, 214, 255, 255)), (1.0, (108, 192, 248, 255))],
        "btn_pressed": [(0.0, (110, 184, 240, 255)), (1.0, (82, 160, 224, 255))],
        "btn_inactive": [(0.0, (238, 244, 250, 160)), (1.0, (224, 232, 240, 160))],
        "close_normal": [(0.0, (238, 148, 142, 255)), (0.48, (214, 78, 70, 255)), (1.0, (186, 48, 42, 255))],
        "close_prelight": [(0.0, (252, 152, 142, 255)), (0.48, (236, 72, 60, 255)), (1.0, (204, 34, 26, 255))],
        "close_pressed": [(0.0, (168, 30, 24, 255)), (1.0, (192, 46, 38, 255))],
        "btn_border": (110, 162, 212, 185),
        "glyph_active": (24, 48, 74, 255),
        "glyph_inactive": (96, 114, 134, 220),
        "close_glyph": (255, 255, 255, 255),
        "active_text": "#12263A",
        "inactive_text": "#5D7084",
        "title_shadow": "false",
        "shadow_col": "#FFFFFF",
    },
    "WinXP-Royale-Noir": {
        "height": 30,
        "border_w": 3,
        "title_active": [
            (0.00, (54, 72, 108, 255)),
            (0.18, (32, 46, 76, 255)),
            (0.50, (20, 30, 52, 255)),
            (1.00, (15, 23, 40, 255)),
        ],
        "title_inactive": [(0.00, (44, 52, 68, 255)), (1.00, (32, 38, 52, 255))],
        "frame_active": (44, 96, 196, 255),
        "frame_inactive": (56, 66, 86, 255),
        "top_hi": (98, 142, 226, 255),
        "btn_w": 28,
        "btn_pad": 3,
        "btn_radius": 4,
        "btn_normal": [(0.0, (70, 98, 148, 255)), (0.5, (34, 52, 86, 255)), (1.0, (22, 34, 60, 255))],
        "btn_prelight": [(0.0, (92, 146, 236, 255)), (0.5, (44, 102, 214, 255)), (1.0, (28, 76, 184, 255))],
        "btn_pressed": [(0.0, (20, 58, 148, 255)), (1.0, (34, 82, 184, 255))],
        "btn_inactive": [(0.0, (54, 64, 82, 255)), (1.0, (38, 46, 62, 255))],
        "close_normal": [(0.0, (230, 108, 96, 255)), (0.48, (198, 48, 38, 255)), (1.0, (156, 24, 18, 255))],
        "close_prelight": [(0.0, (250, 132, 118, 255)), (0.48, (228, 62, 48, 255)), (1.0, (186, 32, 22, 255))],
        "close_pressed": [(0.0, (142, 20, 16, 255)), (1.0, (176, 36, 28, 255))],
        "btn_border": (150, 185, 240, 175),
        "glyph_active": (240, 246, 255, 255),
        "glyph_inactive": (162, 176, 198, 210),
        "close_glyph": (255, 255, 255, 255),
        "active_text": "#EDF3FF",
        "inactive_text": "#9BA8BE",
        "title_shadow": "true",
        "shadow_col": "#08101E",
    },
    "Win7-Aero-Dark": {
        "height": 30,
        "border_w": 2,
        "title_active": [
            (0.00, (44, 78, 120, 255)),
            (0.45, (22, 44, 74, 255)),
            (0.50, (14, 28, 48, 255)),
            (1.00, (18, 36, 62, 255)),
        ],
        "title_inactive": [(0.00, (34, 48, 68, 255)), (1.00, (22, 32, 46, 255))],
        "frame_active": (74, 152, 224, 255),
        "frame_inactive": (56, 74, 96, 255),
        "top_hi": (124, 196, 255, 210),
        "btn_w": 32,
        "btn_pad": 3,
        "btn_radius": 4,
        "btn_normal": [(0.0, (60, 98, 142, 220)), (0.5, (26, 48, 78, 220)), (1.0, (18, 34, 58, 220))],
        "btn_prelight": [(0.0, (98, 184, 252, 240)), (0.5, (42, 134, 222, 240)), (1.0, (24, 98, 184, 240))],
        "btn_pressed": [(0.0, (22, 84, 158, 255)), (1.0, (36, 112, 194, 255))],
        "btn_inactive": [(0.0, (44, 58, 78, 180)), (1.0, (28, 38, 54, 180))],
        "close_normal": [(0.0, (230, 118, 114, 255)), (0.48, (198, 52, 48, 255)), (1.0, (156, 26, 24, 255))],
        "close_prelight": [(0.0, (252, 134, 126, 255)), (0.48, (232, 58, 48, 255)), (1.0, (188, 28, 22, 255))],
        "close_pressed": [(0.0, (142, 20, 18, 255)), (1.0, (176, 36, 32, 255))],
        "btn_border": (118, 186, 246, 155),
        "glyph_active": (236, 246, 255, 255),
        "glyph_inactive": (156, 176, 198, 210),
        "close_glyph": (255, 255, 255, 255),
        "active_text": "#ECF4FC",
        "inactive_text": "#96ACC4",
        "title_shadow": "true",
        "shadow_col": "#07101C",
    },
    "WinVista-Aero-Light": {
        "height": 30,
        "border_w": 2,
        "title_active": [
            (0.00, (240, 250, 252, 255)),
            (0.42, (214, 238, 244, 255)),
            (0.50, (196, 228, 236, 255)),
            (1.00, (212, 236, 242, 255)),
        ],
        "title_inactive": [(0.00, (236, 244, 246, 255)), (1.00, (224, 234, 238, 255))],
        "frame_active": (96, 172, 188, 255),
        "frame_inactive": (176, 196, 202, 255),
        "top_hi": (255, 255, 255, 255),
        "btn_w": 32,
        "btn_pad": 3,
        "btn_radius": 4,
        "btn_normal": [(0.0, (248, 254, 255, 210)), (0.5, (218, 240, 246, 190)), (1.0, (198, 228, 236, 200))],
        "btn_prelight": [(0.0, (214, 248, 246, 255)), (0.5, (124, 216, 218, 255)), (1.0, (82, 192, 198, 255))],
        "btn_pressed": [(0.0, (86, 182, 190, 255)), (1.0, (62, 158, 170, 255))],
        "btn_inactive": [(0.0, (236, 244, 246, 160)), (1.0, (222, 232, 236, 160))],
        "close_normal": [(0.0, (238, 148, 142, 255)), (0.48, (214, 78, 70, 255)), (1.0, (186, 48, 42, 255))],
        "close_prelight": [(0.0, (252, 152, 142, 255)), (0.48, (236, 72, 60, 255)), (1.0, (204, 34, 26, 255))],
        "close_pressed": [(0.0, (168, 30, 24, 255)), (1.0, (192, 46, 38, 255))],
        "btn_border": (96, 164, 178, 185),
        "glyph_active": (18, 44, 52, 255),
        "glyph_inactive": (94, 116, 122, 220),
        "close_glyph": (255, 255, 255, 255),
        "active_text": "#11242B",
        "inactive_text": "#5E747B",
        "title_shadow": "false",
        "shadow_col": "#FFFFFF",
    },
    "WinVista-Aero": {
        "height": 30,
        "border_w": 2,
        "title_active": [
            (0.00, (56, 82, 94, 255)),
            (0.45, (28, 46, 56, 255)),
            (0.50, (14, 24, 30, 255)),
            (1.00, (18, 34, 42, 255)),
        ],
        "title_inactive": [
            (0.00, (44, 58, 66, 255)),
            (1.00, (26, 36, 42, 255)),
        ],
        "frame_active": (38, 128, 136, 255),
        "frame_inactive": (56, 72, 80, 255),
        "top_hi": (124, 210, 216, 210),
        "btn_w": 32,
        "btn_pad": 3,
        "btn_radius": 4,
        "btn_normal": [(0.0, (72, 104, 118, 220)), (0.5, (30, 48, 58, 220)), (1.0, (20, 36, 44, 220))],
        "btn_prelight": [(0.0, (82, 198, 196, 240)), (0.5, (28, 146, 148, 240)), (1.0, (18, 106, 112, 240))],
        "btn_pressed": [(0.0, (16, 86, 92, 255)), (1.0, (24, 124, 128, 255))],
        "btn_inactive": [(0.0, (52, 68, 76, 180)), (1.0, (32, 44, 52, 180))],
        "close_normal": [(0.0, (226, 116, 114, 255)), (0.48, (192, 48, 48, 255)), (1.0, (148, 22, 26, 255))],
        "close_prelight": [(0.0, (250, 132, 126, 255)), (0.48, (228, 54, 48, 255)), (1.0, (182, 24, 24, 255))],
        "close_pressed": [(0.0, (132, 18, 20, 255)), (1.0, (166, 32, 32, 255))],
        "btn_border": (118, 196, 204, 150),
        "glyph_active": (236, 248, 250, 255),
        "glyph_inactive": (162, 182, 188, 210),
        "close_glyph": (255, 255, 255, 255),
        "active_text": "#EAF7F9",
        "inactive_text": "#98B0B6",
        "title_shadow": "true",
        "shadow_col": "#061014",
    },
}


def build_theme(name: str, spec: dict) -> None:
    out = THEMES_DIR / name / "xfwm4"
    out.mkdir(parents=True, exist_ok=True)
    h = spec["height"]
    bw = spec["border_w"]

    # 1. Title strips (1..5 active & inactive)
    for state, stops, frame_col in (
        ("active", spec["title_active"], spec["frame_active"]),
        ("inactive", spec["title_inactive"], spec["frame_inactive"]),
    ):
        for i in range(1, 6):
            buf = new_canvas(8, h)
            fill_grad(buf, 8, h, stops, top_border=spec["top_hi"] if state == "active" else frame_col, bottom_border=frame_col)
            write_png(out / f"title-{i}-{state}.png", 8, h, buf)

        # Top-left & top-right corners (6px wide, h tall)
        for side in ("top-left", "top-right"):
            buf = new_canvas(6, h)
            fill_grad(buf, 6, h, stops, top_border=spec["top_hi"] if state == "active" else frame_col, bottom_border=frame_col)
            # Crisp 1px outer frame edge
            edge_x = 0 if side == "top-left" else 5
            for y in range(h):
                set_px(buf, 6, h, edge_x, y, frame_col)
            write_png(out / f"{side}-{state}.png", 6, h, buf)

        # Left & right borders
        for side in ("left", "right"):
            buf = new_canvas(bw, 16, frame_col)
            write_png(out / f"{side}-{state}.png", bw, 16, buf)

        # Bottom & bottom corners
        write_png(out / f"bottom-{state}.png", 16, bw, new_canvas(16, bw, frame_col))
        write_png(out / f"bottom-left-{state}.png", bw + 4, bw, new_canvas(bw + 4, bw, frame_col))
        write_png(out / f"bottom-right-{state}.png", bw + 4, bw, new_canvas(bw + 4, bw, frame_col))

    # 2. Window Buttons (close, hide, maximize, maximize-toggled, menu)
    btn_w = spec["btn_w"]
    pad = spec["btn_pad"]
    rad = spec["btn_radius"]

    for bkind in ("close", "hide", "maximize", "maximize-toggled", "menu"):
        for state in ("active", "inactive", "prelight", "pressed"):
            title_stops = spec["title_inactive"] if state == "inactive" else spec["title_active"]
            frame_col = spec["frame_inactive"] if state == "inactive" else spec["frame_active"]
            buf = new_canvas(btn_w, h)
            fill_grad(buf, btn_w, h, title_stops, top_border=spec["top_hi"] if state != "inactive" else frame_col, bottom_border=frame_col)

            if bkind != "menu":
                if bkind == "close":
                    if state == "inactive":
                        bstops = spec["btn_inactive"]
                    elif state == "prelight":
                        bstops = spec["close_prelight"]
                    elif state == "pressed":
                        bstops = spec["close_pressed"]
                    else:
                        bstops = spec["close_normal"]
                    if state in ("prelight", "pressed") and "close_glyph_hover" in spec:
                        gcol = spec["close_glyph_hover"]
                    else:
                        gcol = spec["glyph_inactive"] if state == "inactive" else spec["close_glyph"]
                else:
                    if state == "inactive":
                        bstops = spec["btn_inactive"]
                    elif state == "prelight":
                        bstops = spec["btn_prelight"]
                    elif state == "pressed":
                        bstops = spec["btn_pressed"]
                    else:
                        bstops = spec["btn_normal"]
                    gcol = spec["glyph_inactive"] if state == "inactive" else spec["glyph_active"]

                draw_rounded_box(buf, btn_w, h, 2, pad + 1, btn_w - 3, h - pad - 2, rad, bstops, spec["btn_border"])
                draw_glyph(buf, btn_w, h, bkind, btn_w // 2, h // 2, gcol)

            write_png(out / f"{bkind}-{state}.png", btn_w, h, buf)

    # 3. themerc
    themerc = f"""# {name} XFWM4 Theme (generated by xfce-win-desktop)
button_offset=4
button_spacing=1
show_app_icon=true
full_width_title=true
title_horizontal_offset=4
title_shadow_active={spec['title_shadow']}
title_shadow_inactive=false
active_text_color={spec['active_text']}
active_text_shadow_color={spec['shadow_col']}
inactive_text_color={spec['inactive_text']}
inactive_text_shadow_color={spec['shadow_col']}
shadow_delta_height=3
shadow_delta_width=0
shadow_delta_x=0
shadow_delta_y=-3
shadow_opacity=42
"""
    (out / "themerc").write_text(themerc, encoding="utf-8")
    print(f"Built XFWM4 theme: {out}")


def main():
    for name, spec in THEMES.items():
        build_theme(name, spec)


if __name__ == "__main__":
    main()
