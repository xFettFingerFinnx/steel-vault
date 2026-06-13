from __future__ import annotations

import hashlib
import math
import re
import struct
import zlib
from pathlib import Path

from .config import FLAG_DIR, SPRITE_DIR
from .models import Vehicle


def asset_name(name: str) -> str:
    name = (
        name.lower()
        .replace("ä", "ae")
        .replace("ö", "oe")
        .replace("ü", "ue")
        .replace("ß", "ss")
    )
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", name).strip("_")
    return cleaned or "asset"


def vehicle_sprite_path(vehicle: Vehicle) -> Path:
    for filename in (
        f"{vehicle.name}.png",
        f"{asset_name(vehicle.name)}.png",
        f"{vehicle.name}.gif",
        f"{asset_name(vehicle.name)}.gif",
    ):
        path = SPRITE_DIR / filename
        if path.exists():
            return path
    return generated_vehicle_sprite_path(vehicle)


def generated_vehicle_sprite_path(vehicle: Vehicle) -> Path:
    return SPRITE_DIR / f"{asset_name(vehicle.name)}.ppm"


def flag_sprite_path(country: str) -> Path:
    compact_name = re.sub(r"[^A-Za-z0-9ÄÖÜäöüß]+", "", country)
    for filename in (
        f"{country}.png",
        f"{compact_name}.png",
        f"{asset_name(country)}.png",
    ):
        path = FLAG_DIR / filename
        if path.exists():
            return path
    return FLAG_DIR / f"{asset_name(country)}.png"


class PixelSurface:
    def __init__(self, width: int, height: int, bg: tuple[int, int, int] = (0, 0, 0)):
        self.width = width
        self.height = height
        self.pixels = [[bg for _ in range(width)] for _ in range(height)]

    def rect(self, x: int, y: int, w: int, h: int, color: tuple[int, int, int]) -> None:
        for py in range(max(0, y), min(self.height, y + h)):
            for px in range(max(0, x), min(self.width, x + w)):
                self.pixels[py][px] = color

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int], width: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - width // 2, y0 - width // 2, width, width, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, points: list[tuple[int, int]], color: tuple[int, int, int]) -> None:
        min_y = max(0, min(y for _, y in points))
        max_y = min(self.height - 1, max(y for _, y in points))
        for y in range(min_y, max_y + 1):
            nodes = []
            j = len(points) - 1
            for i, (xi, yi) in enumerate(points):
                xj, yj = points[j]
                if (yi < y <= yj) or (yj < y <= yi):
                    nodes.append(int(xi + (y - yi) / (yj - yi) * (xj - xi)))
                j = i
            nodes.sort()
            for i in range(0, len(nodes), 2):
                if i + 1 < len(nodes):
                    self.rect(nodes[i], y, nodes[i + 1] - nodes[i] + 1, 1, color)

    def write_ppm(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as handle:
            handle.write(f"P6\n{self.width} {self.height}\n255\n".encode("ascii"))
            for row in self.pixels:
                for r, g, b in row:
                    handle.write(bytes((r, g, b)))

    def write_png(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = b"".join(
            b"\x00" + b"".join(bytes((r, g, b)) for r, g, b in row)
            for row in self.pixels
        )

        def chunk(kind: bytes, data: bytes) -> bytes:
            crc = zlib.crc32(kind + data) & 0xFFFFFFFF
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc)

        header = struct.pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0)
        with path.open("wb") as handle:
            handle.write(b"\x89PNG\r\n\x1a\n")
            handle.write(chunk(b"IHDR", header))
            handle.write(chunk(b"IDAT", zlib.compress(raw, 9)))
            handle.write(chunk(b"IEND", b""))


def shade(color: tuple[int, int, int], amount: int) -> tuple[int, int, int]:
    return tuple(max(0, min(255, c + amount)) for c in color)


def palette_for(vehicle: Vehicle) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
    digest = hashlib.sha1(vehicle.name.encode("utf-8")).digest()
    if vehicle.country in {"USA", "Vereinigtes Königreich", "Europa"}:
        base = (68, 80, 72)
    elif vehicle.country in {"Deutschland", "Deutschland/Niederlande", "Schweden"}:
        base = (66, 78, 64)
    elif vehicle.country in {"Russland", "Sowjetunion", "China"}:
        base = (76, 86, 55)
    elif vehicle.country == "Israel":
        base = (118, 108, 82)
    else:
        base = (70 + digest[0] % 22, 78 + digest[1] % 18, 58 + digest[2] % 20)
    return shade(base, -36), shade(base, -12), base, shade(base, 44)


def generate_vehicle_sprite(vehicle: Vehicle, force: bool = False) -> Path:
    path = generated_vehicle_sprite_path(vehicle)
    if path.exists() and not force:
        return path

    dark, mid, base, light = palette_for(vehicle)
    s = PixelSurface(128, 80, (10, 14, 17))
    s.poly([(14, 68), (96, 68), (118, 57), (40, 56)], (3, 5, 6))

    cls = vehicle.vehicle_class
    if cls in {"Kampfjets", "Bomber"}:
        draw_aircraft(s, dark, mid, base, light, bomber=cls == "Bomber")
    elif cls == "Hubschrauber":
        draw_helicopter(s, dark, mid, base, light)
    elif cls in {"Kriegsschiffe", "U-Boote"}:
        draw_ship(s, dark, mid, base, light, submarine=cls == "U-Boote")
    else:
        draw_ground_vehicle(s, dark, mid, base, light, artillery=cls == "Artillerie", wheeled=cls == "Transportfahrzeuge")

    add_camouflage(s, vehicle)
    add_highlights(s, vehicle)
    s.write_ppm(path)
    return path


def add_camouflage(surface: PixelSurface, vehicle: Vehicle) -> None:
    digest = hashlib.sha1(vehicle.name.encode("utf-8")).digest()
    colors = [(38, 50, 38), (96, 83, 56), (31, 42, 45), (82, 93, 70)]
    for i in range(22):
        seed = digest[i % len(digest)]
        x = 16 + seed % 92
        y = 18 + digest[(i + 7) % len(digest)] % 38
        surface.rect(x, y, 5 + seed % 10, 2 + digest[(i + 3) % len(digest)] % 5, colors[i % len(colors)])


def add_highlights(surface: PixelSurface, vehicle: Vehicle) -> None:
    digest = hashlib.sha1((vehicle.name + "lights").encode("utf-8")).digest()
    for i in range(10):
        x = 18 + digest[i] % 88
        y = 18 + digest[i + 5] % 34
        surface.rect(x, y, 2, 1, (175, 190, 170))


def draw_ground_vehicle(s: PixelSurface, dark, mid, base, light, artillery=False, wheeled=False) -> None:
    s.poly([(16, 54), (94, 54), (113, 43), (36, 41)], dark)
    s.poly([(24, 42), (101, 42), (113, 30), (44, 28)], base)
    s.poly([(35, 28), (77, 28), (88, 18), (48, 16)], light)
    s.poly([(42, 32), (93, 33), (102, 27), (52, 24)], mid)
    s.rect(77, 21, 42 if artillery else 31, 5, (142, 157, 145))
    s.rect(113 if artillery else 103, 19, 9, 8, (92, 103, 96))
    s.rect(47, 18, 13, 5, (18, 27, 30))
    s.rect(65, 19, 9, 4, (200, 215, 190))
    s.line(27, 43, 103, 43, shade(base, 35), 1)
    if wheeled:
        for x in (25, 42, 59, 76, 93):
            s.rect(x, 50, 10, 10, (7, 9, 10))
            s.rect(x + 3, 53, 4, 4, (82, 92, 94))
    else:
        s.rect(20, 50, 86, 11, (10, 12, 13))
        for x in range(25, 101, 10):
            s.rect(x, 52, 6, 5, (78, 88, 88))
            s.rect(x + 1, 53, 4, 3, (24, 29, 30))
    s.rect(28, 34, 11, 4, (210, 205, 160))
    s.rect(99, 36, 9, 4, (210, 205, 160))


def draw_aircraft(s: PixelSurface, dark, mid, base, light, bomber=False) -> None:
    body_end = 116 if bomber else 105
    s.poly([(13, 43), (body_end, 32), (124, 38), (body_end, 44), (12, 49)], base)
    s.poly([(43, 37), (78, 9), (91, 35)], light)
    s.poly([(42, 49), (83, 71), (91, 43)], dark)
    s.poly([(22, 42), (6, 24), (40, 38)], mid)
    s.poly([(20, 48), (7, 63), (39, 49)], dark)
    s.rect(body_end - 5, 35, 13, 5, (185, 198, 203))
    s.rect(75, 34, 7, 3, (16, 25, 30))
    if bomber:
        s.rect(36, 33, 50, 6, light)
        s.rect(48, 51, 26, 6, (42, 53, 57))
        for x in (50, 64, 78):
            s.rect(x, 55, 5, 3, (15, 18, 20))


def draw_helicopter(s: PixelSurface, dark, mid, base, light) -> None:
    s.rect(27, 14, 70, 4, light)
    s.rect(59, 10, 5, 18, light)
    s.poly([(27, 42), (48, 29), (86, 32), (97, 45), (76, 56), (37, 53)], base)
    s.poly([(43, 31), (78, 34), (87, 42), (43, 42)], light)
    s.rect(84, 41, 34, 6, dark)
    s.rect(115, 31, 4, 25, light)
    s.rect(42, 36, 15, 7, (24, 36, 42))
    s.line(38, 62, 92, 62, (135, 145, 145), 2)
    s.line(47, 55, 39, 62, (135, 145, 145), 1)
    s.line(82, 55, 92, 62, (135, 145, 145), 1)


def draw_ship(s: PixelSurface, dark, mid, base, light, submarine=False) -> None:
    if submarine:
        s.poly([(12, 47), (28, 36), (99, 36), (118, 47), (99, 58), (30, 58)], base)
        s.rect(58, 24, 18, 13, light)
        s.rect(64, 17, 5, 9, light)
        s.line(20, 47, 111, 47, shade(light, 20), 1)
    else:
        s.poly([(10, 44), (120, 44), (102, 63), (28, 63)], dark)
        s.rect(48, 26, 34, 18, base)
        s.rect(61, 14, 12, 13, light)
        s.rect(82, 35, 30, 4, (150, 159, 150))
        s.rect(25, 37, 21, 5, light)
        s.line(18, 49, 110, 49, shade(base, 40), 1)
    s.line(8, 68, 120, 68, (52, 80, 85), 2)


def draw_disc(s: PixelSurface, cx: int, cy: int, rx: int, ry: int, color: tuple[int, int, int], top_half: bool | None = None) -> None:
    y_start = cy - ry if top_half is not False else cy
    y_end = cy + ry if top_half is not True else cy
    for y in range(y_start, y_end + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                s.rect(x, y, 1, 1, color)


def draw_star(s: PixelSurface, cx: int, cy: int, outer: int, color: tuple[int, int, int], points: int = 5, inner_ratio: float = 0.42, rotation: float = -math.pi / 2) -> None:
    vertices = []
    for i in range(points * 2):
        radius = outer if i % 2 == 0 else max(1, int(outer * inner_ratio))
        angle = rotation + i * math.pi / points
        vertices.append((cx + int(round(math.cos(angle) * radius)), cy + int(round(math.sin(angle) * radius))))
    s.poly(vertices, color)


def draw_rect_frame(s: PixelSurface, color: tuple[int, int, int]) -> None:
    s.rect(0, 0, s.width, 1, color)
    s.rect(0, s.height - 1, s.width, 1, color)
    s.rect(0, 0, 1, s.height, color)
    s.rect(s.width - 1, 0, 1, s.height, color)


def generate_flag(country: str, force: bool = False) -> Path:
    path = flag_sprite_path(country)
    if path.exists() and not force:
        return path
    s = PixelSurface(48, 30, (24, 28, 31))
    draw_flag(s, country)
    s.rect(0, 0, 48, 1, (230, 235, 238))
    s.rect(0, 29, 48, 1, (8, 10, 11))
    s.rect(0, 0, 1, 30, (190, 200, 205))
    s.rect(47, 0, 1, 30, (8, 10, 11))
    s.write_ppm(path)
    return path


def draw_flag(s: PixelSurface, country: str) -> None:
    if country == "USA":
        for i in range(13):
            s.rect(0, 1 + i * 2, 48, 2, (178, 36, 46) if i % 2 == 0 else (235, 235, 230))
        s.rect(1, 1, 21, 16, (38, 62, 118))
        for y in range(3, 16, 4):
            for x in range(4, 20, 5):
                s.rect(x, y, 1, 1, (245, 245, 220))
    elif country == "Deutschland":
        s.rect(1, 1, 46, 9, (15, 15, 15))
        s.rect(1, 10, 46, 10, (190, 35, 35))
        s.rect(1, 20, 46, 9, (225, 178, 45))
    elif country == "Vereinigtes Königreich":
        s.rect(1, 1, 46, 28, (35, 65, 125))
        s.line(1, 1, 47, 29, (235, 235, 235), 5)
        s.line(47, 1, 1, 29, (235, 235, 235), 5)
        s.line(1, 1, 47, 29, (180, 35, 45), 2)
        s.line(47, 1, 1, 29, (180, 35, 45), 2)
        s.rect(20, 1, 8, 28, (235, 235, 235))
        s.rect(1, 11, 46, 8, (235, 235, 235))
        s.rect(22, 1, 4, 28, (180, 35, 45))
        s.rect(1, 13, 46, 4, (180, 35, 45))
    elif country in {"Russland", "Sowjetunion"}:
        if country == "Russland":
            s.rect(1, 1, 46, 9, (235, 235, 235))
            s.rect(1, 10, 46, 10, (45, 85, 175))
            s.rect(1, 20, 46, 9, (190, 35, 45))
        else:
            s.rect(1, 1, 46, 28, (178, 24, 32))
            s.rect(8, 5, 7, 7, (230, 190, 45))
            s.line(8, 15, 19, 15, (230, 190, 45), 2)
    elif country == "China":
        s.rect(1, 1, 46, 28, (185, 25, 35))
        s.rect(7, 5, 6, 6, (230, 190, 45))
        for x, y in [(18, 5), (23, 9), (23, 16), (18, 20)]:
            s.rect(x, y, 2, 2, (230, 190, 45))
    elif country == "Israel":
        s.rect(1, 1, 46, 28, (235, 235, 235))
        s.rect(1, 5, 46, 4, (55, 90, 180))
        s.rect(1, 21, 46, 4, (55, 90, 180))
        s.line(24, 10, 18, 20, (55, 90, 180), 1)
        s.line(24, 10, 30, 20, (55, 90, 180), 1)
        s.line(18, 20, 30, 20, (55, 90, 180), 1)
        s.line(24, 20, 18, 10, (55, 90, 180), 1)
        s.line(24, 20, 30, 10, (55, 90, 180), 1)
        s.line(18, 10, 30, 10, (55, 90, 180), 1)
    elif country == "Schweden":
        s.rect(1, 1, 46, 28, (40, 90, 165))
        s.rect(14, 1, 6, 28, (220, 175, 45))
        s.rect(1, 12, 46, 6, (220, 175, 45))
    elif country == "Südkorea":
        s.rect(1, 1, 46, 28, (235, 235, 235))
        s.rect(21, 10, 8, 5, (190, 45, 55))
        s.rect(21, 15, 8, 5, (45, 70, 160))
        for x, y in [(8, 6), (36, 6), (8, 22), (36, 22)]:
            s.line(x, y, x + 5, y + 3, (18, 18, 18), 1)
    elif country == "Europa":
        s.rect(1, 1, 46, 28, (35, 65, 150))
        for i in range(12):
            x = 24 + int(13 * math.cos(i * 0.52))
            y = 15 + int(8 * math.sin(i * 0.52))
            s.rect(x, y, 2, 2, (220, 185, 45))
    elif country == "Deutschland/Niederlande":
        s.rect(1, 1, 23, 9, (15, 15, 15))
        s.rect(1, 10, 23, 10, (190, 35, 35))
        s.rect(1, 20, 23, 9, (225, 178, 45))
        s.rect(24, 1, 23, 9, (190, 35, 35))
        s.rect(24, 10, 23, 10, (235, 235, 235))
        s.rect(24, 20, 23, 9, (45, 85, 175))
    else:
        s.rect(1, 1, 46, 28, (65, 84, 95))
        s.rect(1, 10, 46, 10, (130, 142, 150))


def generate_flag(country: str, force: bool = False) -> Path:
    path = flag_sprite_path(country)
    if path.exists() and not force:
        return path
    surface = PixelSurface(96, 60, (255, 255, 255))
    draw_flag(surface, country)
    surface.write_png(path)
    return path


def draw_flag(s: PixelSurface, country: str) -> None:
    w, h = s.width, s.height
    if country == "USA":
        for i in range(13):
            y0 = round(i * h / 13)
            y1 = round((i + 1) * h / 13)
            s.rect(0, y0, w, max(1, y1 - y0), (178, 34, 52) if i % 2 == 0 else (255, 255, 255))
        canton_w = round(w * 0.44)
        canton_h = round(h * 7 / 13)
        s.rect(0, 0, canton_w, canton_h, (60, 59, 110))
        for row in range(9):
            star_count = 6 if row % 2 == 0 else 5
            for col in range(star_count):
                x = 5 + col * 6 + (3 if star_count == 5 else 0)
                y = 4 + row * 3
                draw_star(s, x, y, 2, (255, 255, 255))
    elif country == "Deutschland":
        s.rect(0, 0, w, h // 3, (0, 0, 0))
        s.rect(0, h // 3, w, h // 3, (221, 0, 0))
        s.rect(0, 2 * h // 3, w, h - 2 * h // 3, (255, 206, 0))
    elif country == "Vereinigtes Königreich":
        s.rect(0, 0, w, h, (1, 33, 105))
        s.line(0, 0, w, h, (255, 255, 255), 13)
        s.line(w, 0, 0, h, (255, 255, 255), 13)
        s.line(0, 0, w, h, (200, 16, 46), 5)
        s.line(w, 0, 0, h, (200, 16, 46), 5)
        s.rect(w // 2 - 8, 0, 16, h, (255, 255, 255))
        s.rect(0, h // 2 - 8, w, 16, (255, 255, 255))
        s.rect(w // 2 - 5, 0, 10, h, (200, 16, 46))
        s.rect(0, h // 2 - 5, w, 10, (200, 16, 46))
    elif country == "Russland":
        s.rect(0, 0, w, h // 3, (255, 255, 255))
        s.rect(0, h // 3, w, h // 3, (0, 57, 166))
        s.rect(0, 2 * h // 3, w, h - 2 * h // 3, (213, 43, 30))
    elif country == "Sowjetunion":
        s.rect(0, 0, w, h, (204, 0, 0))
        draw_star(s, 19, 15, 8, (255, 216, 0))
        s.line(10, 31, 34, 31, (255, 216, 0), 4)
        s.line(13, 27, 18, 36, (255, 216, 0), 3)
    elif country == "China":
        s.rect(0, 0, w, h, (222, 41, 16))
        draw_star(s, 17, 16, 9, (255, 222, 0))
        for x, y, rot in [(36, 8, -0.4), (45, 17, 0.0), (45, 31, 0.35), (36, 42, 0.75)]:
            draw_star(s, x, y, 4, (255, 222, 0), rotation=rot)
    elif country == "Israel":
        blue = (0, 56, 184)
        s.rect(0, 0, w, h, (255, 255, 255))
        s.rect(0, 7, w, 8, blue)
        s.rect(0, h - 15, w, 8, blue)
        cx, cy = w // 2, h // 2
        s.line(cx, cy - 13, cx - 14, cy + 10, blue, 2)
        s.line(cx, cy - 13, cx + 14, cy + 10, blue, 2)
        s.line(cx - 14, cy + 10, cx + 14, cy + 10, blue, 2)
        s.line(cx, cy + 13, cx - 14, cy - 10, blue, 2)
        s.line(cx, cy + 13, cx + 14, cy - 10, blue, 2)
        s.line(cx - 14, cy - 10, cx + 14, cy - 10, blue, 2)
    elif country == "Schweden":
        s.rect(0, 0, w, h, (0, 106, 167))
        s.rect(28, 0, 10, h, (254, 204, 0))
        s.rect(0, 25, w, 10, (254, 204, 0))
    elif country == "Südkorea":
        s.rect(0, 0, w, h, (255, 255, 255))
        draw_disc(s, w // 2, h // 2, 14, 14, (205, 46, 58), top_half=True)
        draw_disc(s, w // 2, h // 2, 14, 14, (0, 71, 160), top_half=False)
        draw_disc(s, w // 2 - 7, h // 2, 7, 7, (0, 71, 160), top_half=True)
        draw_disc(s, w // 2 + 7, h // 2, 7, 7, (205, 46, 58), top_half=False)
        for x, y, direction in [(19, 12, 1), (68, 12, -1), (19, 45, -1), (68, 45, 1)]:
            for offset in (0, 4, 8):
                s.line(x, y + offset, x + 10 * direction, y + offset - 5 * direction, (0, 0, 0), 2)
    elif country == "Europa":
        s.rect(0, 0, w, h, (0, 51, 153))
        for i in range(12):
            x = w // 2 + int(24 * math.cos(i * math.tau / 12))
            y = h // 2 + int(18 * math.sin(i * math.tau / 12))
            draw_star(s, x, y, 4, (255, 204, 0))
    elif country == "Deutschland/Niederlande":
        half = w // 2
        s.rect(0, 0, half, h // 3, (0, 0, 0))
        s.rect(0, h // 3, half, h // 3, (221, 0, 0))
        s.rect(0, 2 * h // 3, half, h - 2 * h // 3, (255, 206, 0))
        s.rect(half, 0, w - half, h // 3, (174, 28, 40))
        s.rect(half, h // 3, w - half, h // 3, (255, 255, 255))
        s.rect(half, 2 * h // 3, w - half, h - 2 * h // 3, (33, 70, 139))
    else:
        s.rect(0, 0, w, h, (65, 84, 95))
        s.rect(0, h // 3, w, h // 3, (130, 142, 150))


def ensure_assets(vehicles: list[Vehicle], force: bool = False) -> None:
    SPRITE_DIR.mkdir(parents=True, exist_ok=True)
    FLAG_DIR.mkdir(parents=True, exist_ok=True)
    countries = set()
    for vehicle in vehicles:
        generate_vehicle_sprite(vehicle, force=force)
        countries.add(vehicle.country)
    for country in countries:
        generate_flag(country, force=force)
