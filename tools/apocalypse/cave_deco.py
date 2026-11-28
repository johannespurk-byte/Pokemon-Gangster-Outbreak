#!/usr/bin/env python3
"""Gangster Outbreak: TEAM YELL props for the cave tileset (MT. MOON as Team Yell's mine and hideout).

Draws the props as pixel art, appends them as new metatiles to data/tilesets/secondary/cave_frlg (standing on
the plain cave floor 0x281) and writes their own palette into the free secondary slot 7 (black / pink / purple
like TEAM YELL, plus wood, rust and stone).

Mine:     crate, crate_yell, minecart, rails_h, rails_v, beam, rubble
Camp:     tent (2 wide), barrel, fire_barrel, fossil_crate, lantern
Club:     stage (floor), stage_edge (floor), speaker (2 tall), mic, merch (2 wide), logo (2x2 floor graffiti)

Like deco.py it starts from the tileset files of CAVE_REF, so it can be run any number of times.
Writes tools/apocalypse/cave_deco_ids.json (name -> metatile ids, solid, cols) for mtmoon.py.
Usage: python3 tools/apocalypse/cave_deco.py [--preview out.png]
"""
import json
import os
import struct
import subprocess
import sys
from io import BytesIO

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deco import Canvas, canvas_tiles  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CAVE_REF = 'b6c4da2c'
TILESET = 'data/tilesets/secondary/cave_frlg'
PAL_SLOT = 7
NUM_TILES_IN_PRIMARY = 640
NUM_METATILES_IN_PRIMARY = 640
MAX_TILES = 1024 - 640
MAX_METATILES = 1024 - 640
GROUND = 0x281
LAYER_TYPE_COVERED = 1

PAL = [
    (0, 0, 0),        # 0 transparent
    (24, 16, 24),     # 1 outline
    (48, 40, 52),     # 2 black-purple (Yell black)
    (88, 80, 88),     # 3 stone grey
    (140, 132, 136),  # 4 light grey / metal
    (72, 44, 28),     # 5 dark wood
    (120, 76, 44),    # 6 wood
    (168, 116, 68),   # 7 light wood
    (128, 60, 32),    # 8 rust
    (216, 176, 40),   # 9 yellow / lamp
    (232, 72, 152),   # 10 Yell pink
    (152, 32, 96),    # 11 dark pink
    (96, 48, 136),    # 12 purple
    (236, 232, 224),  # 13 white
    (40, 30, 26),     # 14 soot / shadow
    (240, 128, 40),   # 15 fire orange
]
O, BLK, ST, MET, DWD, WD, LWD, RU, YEL, PNK, DPNK, PUR, WHT, SOOT, FIRE = range(1, 16)


# ------------------------------------------------------------------ props

def shadow(c, cx=8, cy=13, rx=7, ry=2.5):
    c.ellipse(cx, cy, rx, ry, SOOT)


def crate(seed, mark=False):
    c = Canvas(16, 16, seed)
    shadow(c)
    c.rect(2, 3, 13, 13, WD)
    c.rect(2, 3, 13, 4, LWD)
    for x in (2, 13):
        c.line(x, 3, x, 13, DWD)
    c.line(2, 8, 13, 8, DWD)
    c.line(3, 5, 12, 12, DWD)
    if mark:   # Team Yell spray: a pink "Y"
        c.line(5, 5, 8, 8, PNK)
        c.line(11, 5, 8, 8, PNK)
        c.line(8, 8, 8, 12, PNK)
        c.line(6, 5, 8, 7, DPNK)
    c.speckle([DWD], (WD,), 0.06)
    c.outline()
    return c


def fossil_crate(seed):
    c = crate(seed)
    c.rect(4, 2, 11, 4, LWD)
    c.ellipse(6, 3, 2, 1.4, ST)        # a helix shell
    c.set(6, 3, MET)
    c.ellipse(10, 2.8, 1.6, 1.3, YEL)  # amber
    c.outline()
    return c


def minecart(seed):
    c = Canvas(16, 16, seed)
    shadow(c, ry=2)
    c.rect(1, 13, 14, 13, MET)          # rails
    c.rect(2, 5, 13, 11, RU)
    c.rect(2, 5, 13, 6, ST)
    c.line(2, 11, 13, 11, BLK)
    for x in (4, 11):
        c.ellipse(x, 12, 1.6, 1.6, BLK)
    c.ellipse(6, 4.6, 2.5, 1.5, ST)     # ore heap
    c.ellipse(10, 4.4, 2.4, 1.6, MET)
    c.set(8, 4, WHT)                    # moon stone glint
    c.speckle([DWD, RU], (RU,), 0.1)
    c.outline(skip=(SOOT, MET))
    return c


def rails(seed, vertical=False):
    c = Canvas(16, 16, seed)
    if vertical:
        for y in (1, 5, 9, 13):
            c.rect(3, y, 12, y + 1, DWD)
        for x in (5, 10):
            c.line(x, 0, x, 15, MET)
    else:
        for x in (1, 5, 9, 13):
            c.rect(x, 3, x + 1, 12, DWD)
        for y in (5, 10):
            c.line(0, y, 15, y, MET)
    return c


def beam(seed):
    c = Canvas(16, 16, seed)
    shadow(c, ry=2)
    c.rect(2, 1, 4, 13, WD)
    c.rect(11, 1, 13, 13, WD)
    c.rect(1, 1, 14, 3, LWD)
    c.line(4, 4, 11, 9, DWD)
    c.set(3, 1, DWD)
    c.set(12, 1, DWD)
    c.outline()
    return c


def rubble(seed):
    c = Canvas(16, 16, seed)
    shadow(c, cy=12.5)
    for (cx, cy, rx, ry) in [(5, 10, 4, 3), (10, 10, 4, 3), (8, 7, 4, 3), (12, 12, 3, 2)]:
        c.ellipse(cx, cy, rx, ry, ST)
        c.ellipse(cx - 0.6, cy - 0.8, rx * 0.6, ry * 0.5, MET)
    c.line(4, 9, 6, 4, WD)              # broken pick handle
    c.line(5, 4, 8, 3, MET)
    c.outline()
    return c


def tent(seed):
    c = Canvas(32, 16, seed)
    c.ellipse(16, 13.5, 15, 2.5, SOOT)
    for y in range(2, 14):
        half = (y - 1) * 14 // 12
        c.line(16 - half, y, 16 + half, y, PNK if (y // 3) % 2 == 0 else BLK)
    c.line(16, 2, 16, 13, DPNK)
    c.rect(13, 8, 19, 13, BLK)          # entrance
    c.line(16, 8, 16, 13, PUR)
    c.line(16, 0, 16, 2, MET)           # pole
    c.outline()
    return c


def barrel(seed, fire=False):
    c = Canvas(16, 16, seed)
    shadow(c, ry=2)
    c.rect(4, 4, 11, 13, PUR if not fire else RU)
    c.ellipse(8, 4, 4, 1.5, BLK if fire else DPNK)
    for y in (6, 11):
        c.line(4, y, 11, y, BLK)
    if fire:
        for (x, y, col) in [(6, 2, FIRE), (8, 1, YEL), (10, 2, FIRE), (7, 3, YEL), (9, 3, FIRE), (8, 0, FIRE)]:
            c.set(x, y, col)
            c.set(x, y - 1, col if y > 1 else 0)
    else:
        c.line(6, 8, 9, 8, PNK)         # Yell sticker
    c.outline(skip=(SOOT, FIRE, YEL))
    return c


def lantern(seed):
    c = Canvas(16, 16, seed)
    shadow(c, rx=4, ry=1.5)
    c.line(8, 4, 8, 13, MET)
    c.rect(6, 12, 10, 13, ST)
    c.rect(6, 1, 10, 5, YEL)
    c.rect(7, 2, 9, 4, WHT)
    c.line(6, 1, 10, 1, BLK)
    c.outline(skip=(SOOT,))
    return c


def stage(seed, edge=False):
    c = Canvas(16, 16, seed)
    c.rect(0, 0, 15, 15, WD)
    for y in (0, 4, 8, 12):
        c.line(0, y, 15, y, DWD)
    for (x, y) in ((5, 1), (12, 5), (3, 9), (10, 13)):
        c.line(x, y, x, y + 2, DWD)
    c.speckle([LWD], (WD,), 0.05)
    if edge:
        c.rect(0, 12, 15, 15, BLK)
        for x in range(0, 16, 4):
            c.rect(x + 1, 13, x + 2, 14, PNK)   # stage lights
    return c


def speaker(seed):
    c = Canvas(16, 32, seed)
    c.ellipse(8, 29.5, 7, 2, SOOT)
    c.rect(2, 3, 13, 28, BLK)
    c.rect(2, 3, 13, 4, ST)
    for cy, r in ((9, 4), (20, 4.5)):
        c.ellipse(8, cy, r, r, ST)
        c.ellipse(8, cy, r - 1.5, r - 1.5, BLK)
        c.ellipse(8, cy, 1.2, 1.2, MET)
    c.line(4, 26, 11, 26, PNK)
    c.outline(skip=(SOOT,))
    return c


def mic(seed):
    c = Canvas(16, 16, seed)
    shadow(c, rx=4, ry=1.5)
    c.line(8, 5, 8, 13, MET)
    c.line(5, 13, 11, 13, ST)
    c.ellipse(8, 3.5, 1.8, 2.2, BLK)
    c.set(8, 2, MET)
    c.line(9, 6, 12, 9, PNK)            # cable
    c.outline(skip=(SOOT,))
    return c


def merch(seed):
    c = Canvas(32, 16, seed)
    c.ellipse(16, 13.5, 15, 2, SOOT)
    c.rect(1, 6, 30, 12, DWD)
    c.rect(1, 6, 30, 7, LWD)
    for i, x in enumerate((4, 12, 20)):   # T-shirts
        col = PNK if i % 2 == 0 else BLK
        c.rect(x, 3, x + 5, 7, col)
        c.rect(x - 1, 3, x + 6, 4, col)
        c.set(x + 2, 5, WHT if col == BLK else BLK)
    c.rect(27, 2, 29, 6, YEL)             # cash box
    c.outline(skip=(SOOT,))
    return c


def logo(seed):
    c = Canvas(32, 32, seed)
    c.ellipse(16, 16, 14, 14, BLK)
    c.ellipse(16, 16, 12, 12, PUR)
    for d in range(-1, 2):
        c.line(8 + d, 7, 16 + d, 16, PNK)
        c.line(24 + d, 7, 16 + d, 16, PNK)
        c.line(16 + d, 16, 16 + d, 26, PNK)
    c.speckle([DPNK], (PNK,), 0.15)
    return c


PROPS = [   # name, canvas, solid
    ('crate', crate(1), True),
    ('crate_yell', crate(2, mark=True), True),
    ('fossil_crate', fossil_crate(3), True),
    ('minecart', minecart(4), True),
    ('rails_h', rails(5), False),
    ('rails_v', rails(6, vertical=True), False),
    ('beam', beam(7), True),
    ('rubble', rubble(8), True),
    ('tent', tent(9), True),
    ('barrel', barrel(10), True),
    ('fire_barrel', barrel(11, fire=True), True),
    ('lantern', lantern(12), True),
    ('stage', stage(13), False),
    ('stage_edge', stage(14, edge=True), False),
    ('speaker', speaker(15), True),
    ('mic', mic(16), True),
    ('merch', merch(17), True),
    ('logo', logo(18), False),
]


def git_bytes(path):
    return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (CAVE_REF, path)], capture_output=True, check=True).stdout


def main():
    tiles_img = Image.open(BytesIO(git_bytes(TILESET + '/tiles.png')))
    metatiles = bytearray(git_bytes(TILESET + '/metatiles.bin'))
    attrs = bytearray(git_bytes(TILESET + '/metatile_attributes.bin'))
    w_tiles = tiles_img.width // 8
    px = list(tiles_img.getdata())
    n_tiles = w_tiles * (tiles_img.height // 8)
    tile_data = [tuple(px[((t // w_tiles) * 8 + y) * tiles_img.width + (t % w_tiles) * 8 + x]
                       for y in range(8) for x in range(8)) for t in range(n_tiles)]
    # trailing all-empty tiles of the image are free slots
    while len(tile_data) > 1 and not any(tile_data[-1]) and not any(tile_data[-2]):
        tile_data.pop()
    lookup = {}
    for i, t in enumerate(tile_data):
        lookup.setdefault((t, 'orig'), i)

    def tile_id(pixels):
        key = (pixels, 'deco')
        if key not in lookup:
            lookup[key] = len(tile_data)
            tile_data.append(pixels)
        return NUM_TILES_IN_PRIMARY + lookup[key]

    ground = struct.unpack_from('<4H', metatiles, (GROUND - NUM_METATILES_IN_PRIMARY) * 16)
    ground_attr = struct.unpack_from('<I', attrs, (GROUND - NUM_METATILES_IN_PRIMARY) * 4)[0]
    ids = {}
    for name, c, solid in PROPS:
        mids = []
        for quads in canvas_tiles(c):
            top = [tile_id(q) | (PAL_SLOT << 12) for q in quads]
            mid = NUM_METATILES_IN_PRIMARY + len(metatiles) // 16
            metatiles += struct.pack('<8H', *ground, *top)
            attrs += struct.pack('<I', (ground_attr & ~(0x7 << 29)) | (LAYER_TYPE_COVERED << 29))
            mids.append(mid)
        ids[name] = {'metatiles': mids, 'solid': solid, 'cols': c.w // 16}
    assert len(tile_data) <= MAX_TILES, 'too many tiles: %d' % len(tile_data)
    assert len(metatiles) // 16 <= MAX_METATILES, 'too many metatiles'

    rows = (len(tile_data) + w_tiles - 1) // w_tiles
    out = Image.new('P', (tiles_img.width, rows * 8))
    out.putpalette(tiles_img.getpalette())
    flat = [0] * (out.width * out.height)
    for i, t in enumerate(tile_data):
        tx, ty = (i % w_tiles) * 8, (i // w_tiles) * 8
        for k, v in enumerate(t):
            flat[(ty + k // 8) * out.width + tx + k % 8] = v
    out.putdata(flat)
    out.save(os.path.join(ROOT, TILESET, 'tiles.png'), bits=4)
    open(os.path.join(ROOT, TILESET, 'metatiles.bin'), 'wb').write(metatiles)
    open(os.path.join(ROOT, TILESET, 'metatile_attributes.bin'), 'wb').write(attrs)
    with open(os.path.join(ROOT, TILESET, 'palettes', '%02d.pal' % PAL_SLOT), 'w', newline='\r\n') as f:
        f.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in PAL))
    with open(os.path.join(ROOT, 'tools/apocalypse/cave_deco_ids.json'), 'w') as f:
        json.dump(ids, f, indent=1)
    print('cave_frlg: %d/%d tiles, %d/%d metatiles, %d props' % (len(tile_data), MAX_TILES, len(metatiles) // 16,
                                                                MAX_METATILES, len(PROPS)))

    if '--preview' in sys.argv:
        out_path = sys.argv[sys.argv.index('--preview') + 1]
        x = 0
        sheet = Image.new('RGB', (sum(c.w + 8 for _, c, _ in PROPS), 40), (60, 52, 48))
        for _, c, _ in PROPS:
            for yy in range(c.h):
                for xx in range(c.w):
                    if c.p[yy][xx]:
                        sheet.putpixel((x + xx, 4 + yy), PAL[c.p[yy][xx]])
            x += c.w + 8
        sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(out_path)


if __name__ == '__main__':
    main()
