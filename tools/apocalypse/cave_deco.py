#!/usr/bin/env python3
"""Gangster Outbreak: gang props for the cave tilesets (every cave becomes a gang's mine, camp or hideout).

Draws the props as pixel art, appends them as new metatiles to each cave tileset (standing on the plain cave
floor 0x281) and writes their own palette into a free secondary slot: wood, rust and stone plus the colours of
the gang(s) of that cave. Every gang gets its own crate mark, tent stripes and floor logo
(YELL: pink Y, ROCKET: red R, SKULL: white skull, PLASMA: blue shield, FLARE: orange flame).

All caves: crate, barrel, fire_barrel, lantern, rubble, beam, minecart, rails_h, rails_v,
           crate_<gang>, tent_<gang> (2 wide), logo_<gang> (2x2 floor graffiti)
MT. MOON:  fossil_crate, stage, stage_edge, speaker (2 tall), mic, merch (2 wide); the YELL names without the
           suffix (crate_yell, tent, logo) are kept for mtmoon.py.

Like deco.py it starts from the tileset files of a fixed ref, so it can be run any number of times.
Writes tools/apocalypse/cave_deco_ids.json (tileset -> name -> metatile ids, solid, cols).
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
NUM_TILES_IN_PRIMARY = 640
NUM_METATILES_IN_PRIMARY = 640
MAX_TILES = 1024 - 640
MAX_METATILES = 1024 - 640
GROUND = 0x281
LAYER_TYPE_COVERED = 1

BASE_PAL = [
    (0, 0, 0),        # 0 transparent
    (24, 16, 24),     # 1 outline
    (48, 40, 52),     # 2 black-purple
    (88, 80, 88),     # 3 stone grey
    (140, 132, 136),  # 4 light grey / metal
    (72, 44, 28),     # 5 dark wood
    (120, 76, 44),    # 6 wood
    (168, 116, 68),   # 7 light wood
    (128, 60, 32),    # 8 rust
    (216, 176, 40),   # 9 yellow / lamp
    None, None, None,  # 10-12: gang colours of the tileset
    (236, 232, 224),  # 13 white
    (40, 30, 26),     # 14 soot / shadow
    (240, 128, 40),   # 15 fire orange
]
O, BLK, ST, MET, DWD, WD, LWD, RU, YEL, G1, G2, G3, WHT, SOOT, FIRE = range(1, 16)
PNK, DPNK = G1, G2   # Mt. Moon (TEAM YELL) art

GANG_RGB = {
    'yell': ((232, 72, 152), (152, 32, 96)),
    'rocket': ((208, 40, 40), (120, 20, 24)),
    'skull': ((212, 212, 224), (64, 96, 200)),
    'plasma': ((72, 120, 208), (208, 208, 224)),
    'flare': ((232, 96, 40), (240, 184, 48)),
}

# tileset -> base ref (original files), gangs (first one uses palette 10/11, a second one 12/2), free palette slot
TILESETS = {
    'data/tilesets/secondary/cave_frlg': ('b6c4da2c', ['yell', 'rocket'], 7),
    'data/tilesets/secondary/rock_tunnel_frlg': ('79cb2c2a', ['skull', 'rocket'], 7),
    'data/tilesets/secondary/cerulean_cave_frlg': ('79cb2c2a', ['skull'], 7),
    'data/tilesets/secondary/digletts_cave_frlg': ('79cb2c2a', ['rocket'], 7),
    'data/tilesets/secondary/seafoam_islands_frlg': ('79cb2c2a', ['plasma', 'rocket'], 7),
    # no free palette: the props are drawn with the closest existing palette (slot None)
    'data/tilesets/secondary/mt_ember_frlg': ('79cb2c2a', ['rocket'], None),
    'data/tilesets/secondary/navel_rock_frlg': ('79cb2c2a', ['rocket'], None),
    'data/tilesets/secondary/underground_path_frlg': ('aa7cd7f7', ['flare'], 9),
}
GROUNDS = {'data/tilesets/secondary/underground_path_frlg': 0x289}   # floor the props stand on (default 0x281)
# tiles that tileset animations overwrite at runtime: never merged or reused (secondary tile numbers)
ANIM_TILES = {'data/tilesets/secondary/mt_ember_frlg': range(256, 264)}


# ------------------------------------------------------------------ props

def shadow(c, cx=8, cy=13, rx=7, ry=2.5):
    c.ellipse(cx, cy, rx, ry, SOOT)


def mark(c, gang, main, dark, x, y):
    """small gang sign around (x, y) (used on crates)"""
    if gang == 'yell':
        c.line(x - 3, y - 3, x, y, main)
        c.line(x + 3, y - 3, x, y, main)
        c.line(x, y, x, y + 4, main)
    elif gang == 'rocket':
        c.line(x - 2, y - 3, x - 2, y + 4, main)
        c.line(x - 2, y - 3, x + 1, y - 3, main)
        c.line(x + 2, y - 2, x + 2, y - 1, main)
        c.line(x - 1, y, x + 1, y, main)
        c.line(x, y + 1, x + 2, y + 4, main)
    elif gang == 'skull':
        c.ellipse(x, y - 1, 3, 2.6, main)
        c.set(x - 1, y - 1, BLK)
        c.set(x + 1, y - 1, BLK)
        c.rect(x - 1, y + 1, x + 1, y + 2, main)
    elif gang == 'plasma':
        c.rect(x - 3, y - 3, x + 3, y + 1, main)
        c.ellipse(x, y + 1, 3, 2.5, main)
        c.line(x, y - 2, x, y + 2, dark)
    elif gang == 'flare':
        c.ellipse(x, y + 1, 2.5, 2.5, main)
        c.line(x, y - 4, x, y, main)
        c.line(x - 2, y - 2, x - 1, y, dark)
        c.line(x + 2, y - 2, x + 1, y, dark)


def crate(seed, gang=None, main=G1, dark=G2):
    c = Canvas(16, 16, seed)
    shadow(c)
    c.rect(2, 3, 13, 13, WD)
    c.rect(2, 3, 13, 4, LWD)
    for x in (2, 13):
        c.line(x, 3, x, 13, DWD)
    c.line(2, 8, 13, 8, DWD)
    c.line(3, 5, 12, 12, DWD)
    if gang:
        mark(c, gang, main, dark, 8, 8)
    c.speckle([DWD], (WD,), 0.06)
    c.outline()
    return c


def fossil_crate(seed):
    c = crate(seed)
    c.rect(4, 2, 11, 4, LWD)
    c.ellipse(6, 3, 2, 1.4, ST)
    c.set(6, 3, MET)
    c.ellipse(10, 2.8, 1.6, 1.3, YEL)
    c.outline()
    return c


def minecart(seed):
    c = Canvas(16, 16, seed)
    shadow(c, ry=2)
    c.rect(1, 13, 14, 13, MET)
    c.rect(2, 5, 13, 11, RU)
    c.rect(2, 5, 13, 6, ST)
    c.line(2, 11, 13, 11, BLK)
    for x in (4, 11):
        c.ellipse(x, 12, 1.6, 1.6, BLK)
    c.ellipse(6, 4.6, 2.5, 1.5, ST)
    c.ellipse(10, 4.4, 2.4, 1.6, MET)
    c.set(8, 4, WHT)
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
    c.line(4, 9, 6, 4, WD)
    c.line(5, 4, 8, 3, MET)
    c.outline()
    return c


def tent(seed, main=G1, dark=G2):
    c = Canvas(32, 16, seed)
    c.ellipse(16, 13.5, 15, 2.5, SOOT)
    for y in range(2, 14):
        half = (y - 1) * 14 // 12
        c.line(16 - half, y, 16 + half, y, main if (y // 3) % 2 == 0 else BLK)
    c.line(16, 2, 16, 13, dark)
    c.rect(13, 8, 19, 13, BLK)
    c.line(16, 8, 16, 13, dark)
    c.line(16, 0, 16, 2, MET)
    c.outline()
    return c


def barrel(seed, fire=False, main=G1):
    c = Canvas(16, 16, seed)
    shadow(c, ry=2)
    c.rect(4, 4, 11, 13, BLK if not fire else RU)
    c.ellipse(8, 4, 4, 1.5, BLK if fire else ST)
    for y in (6, 11):
        c.line(4, y, 11, y, ST if not fire else BLK)
    if fire:
        for (x, y, col) in [(6, 2, FIRE), (8, 1, YEL), (10, 2, FIRE), (7, 3, YEL), (9, 3, FIRE), (8, 0, FIRE)]:
            c.set(x, y, col)
            c.set(x, y - 1, col if y > 1 else 0)
    else:
        c.line(6, 8, 9, 8, main)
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
            c.rect(x + 1, 13, x + 2, 14, PNK)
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
    c.line(9, 6, 12, 9, PNK)
    c.outline(skip=(SOOT,))
    return c


def merch(seed):
    c = Canvas(32, 16, seed)
    c.ellipse(16, 13.5, 15, 2, SOOT)
    c.rect(1, 6, 30, 12, DWD)
    c.rect(1, 6, 30, 7, LWD)
    for i, x in enumerate((4, 12, 20)):
        col = PNK if i % 2 == 0 else BLK
        c.rect(x, 3, x + 5, 7, col)
        c.rect(x - 1, 3, x + 6, 4, col)
        c.set(x + 2, 5, WHT if col == BLK else BLK)
    c.rect(27, 2, 29, 6, YEL)
    c.outline(skip=(SOOT,))
    return c


def logo(seed, gang='yell', main=G1, dark=G2):
    c = Canvas(32, 32, seed)
    c.ellipse(16, 16, 14, 14, BLK)
    c.ellipse(16, 16, 12, 12, dark if gang != 'skull' else BLK)
    if gang == 'yell':
        for d in range(-1, 2):
            c.line(8 + d, 7, 16 + d, 16, main)
            c.line(24 + d, 7, 16 + d, 16, main)
            c.line(16 + d, 16, 16 + d, 26, main)
    elif gang == 'rocket':
        c.rect(10, 7, 13, 25, main)
        c.rect(10, 7, 20, 10, main)
        c.rect(19, 9, 22, 15, main)
        c.rect(12, 14, 20, 17, main)
        for i in range(9):
            c.rect(15 + i, 17 + i, 17 + i, 17 + i, main)
    elif gang == 'skull':
        c.ellipse(16, 13, 8, 7, main)
        c.rect(12, 18, 20, 22, main)
        c.ellipse(13, 13, 2.2, 2.5, BLK)
        c.ellipse(19, 13, 2.2, 2.5, BLK)
        c.line(16, 16, 16, 17, BLK)
        for x in (13, 15, 17, 19):
            c.line(x, 20, x, 22, BLK)
        c.line(6, 24, 26, 8, dark)
        c.line(6, 8, 26, 24, dark)
    elif gang == 'plasma':
        c.rect(9, 7, 23, 17, main)
        c.ellipse(16, 17, 7, 8, main)
        c.rect(14, 9, 18, 24, dark)
        c.rect(10, 12, 22, 14, dark)
    elif gang == 'flare':
        c.ellipse(16, 20, 7, 6, main)
        for (x0, y0, x1, y1) in ((16, 5, 16, 16), (11, 9, 13, 17), (21, 9, 19, 17)):
            for d in range(-1, 2):
                c.line(x0 + d, y0, x1 + d, y1, main)
        c.ellipse(16, 21, 3, 3, dark)
    c.speckle([BLK], (main,), 0.05)
    return c


def gang_props(gang, main, dark, seed):
    return [('crate_' + gang, crate(seed, gang, main, dark), True),
            ('tent_' + gang, tent(seed + 1, main, dark), True),
            ('logo_' + gang, logo(seed + 2, gang, main, dark), False),
            ('barrel_' + gang, barrel(seed + 3, main=main), True)]


def props_for(tileset, gangs):
    props = []
    if tileset == 'data/tilesets/secondary/cave_frlg':   # MT. MOON keeps its names and order
        props += [
            ('crate', crate(1), True), ('crate_yell', crate(2, 'yell'), True), ('fossil_crate', fossil_crate(3), True),
            ('minecart', minecart(4), True), ('rails_h', rails(5), False), ('rails_v', rails(6, True), False),
            ('beam', beam(7), True), ('rubble', rubble(8), True), ('tent', tent(9), True),
            ('barrel', barrel(10), True), ('fire_barrel', barrel(11, fire=True), True), ('lantern', lantern(12), True),
            ('stage', stage(13), False), ('stage_edge', stage(14, edge=True), False), ('speaker', speaker(15), True),
            ('mic', mic(16), True), ('merch', merch(17), True), ('logo', logo(18), False)]
        props += gang_props('rocket', G3, BLK, 40)
        return props
    props += [('crate', crate(1), True), ('minecart', minecart(4), True), ('rails_h', rails(5), False),
              ('rails_v', rails(6, True), False), ('beam', beam(7), True), ('rubble', rubble(8), True),
              ('fire_barrel', barrel(11, fire=True), True), ('lantern', lantern(12), True)]
    for i, g in enumerate(gangs):
        props += gang_props(g, (G1, G3)[i], (G2, BLK)[i], 20 + 10 * i)
    return props


def build(tileset, ref, gangs, slot, ids_out, preview):
    def git_bytes(path):
        return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (ref, path)], capture_output=True, check=True).stdout

    pal = list(BASE_PAL)
    pal[10], pal[11] = GANG_RGB[gangs[0]]
    pal[12] = GANG_RGB[gangs[1]][0] if len(gangs) > 1 else (96, 48, 136)
    tiles_img = Image.open(BytesIO(git_bytes(tileset + '/tiles.png')))
    metatiles = bytearray(git_bytes(tileset + '/metatiles.bin'))
    attrs = bytearray(git_bytes(tileset + '/metatile_attributes.bin'))
    w_tiles = tiles_img.width // 8
    px = list(tiles_img.get_flattened_data() if hasattr(tiles_img, 'get_flattened_data') else tiles_img.getdata())
    n_tiles = w_tiles * (tiles_img.height // 8)
    tile_data = [tuple(px[((t // w_tiles) * 8 + y) * tiles_img.width + (t % w_tiles) * 8 + x]
                       for y in range(8) for x in range(8)) for t in range(n_tiles)]
    while len(tile_data) > 1 and not any(tile_data[-1]) and not any(tile_data[-2]):
        tile_data.pop()
    # duplicate tiles of the original tileset: point the metatiles at the first copy and reuse the slots
    protected = set(ANIM_TILES.get(tileset, ()))
    first, remap, free = {}, {}, []
    for i, t in enumerate(tile_data):
        if i in protected:
            continue
        if t in first:
            remap[i] = first[t]
            free.append(i)
        else:
            first[t] = i
    for k in range(0, len(metatiles), 2):
        e = struct.unpack_from('<H', metatiles, k)[0]
        t = (e & 0x3FF) - NUM_TILES_IN_PRIMARY
        if t in remap:
            struct.pack_into('<H', metatiles, k, (e & ~0x3FF) | (remap[t] + NUM_TILES_IN_PRIMARY))
    lookup = {}

    if slot is None:   # pick the existing palette that fits the props best and remap the colours onto it
        def read_pal(path):
            return [tuple(int(v) for v in l.split()) for l in open(os.path.join(ROOT, path)).read().split('\n')[3:19]]
        cands = [(n, read_pal('%s/palettes/%02d.pal' % (tileset, n))) for n in range(7, 13)] + \
                [(n, read_pal('data/tilesets/primary/general_frlg/palettes/%02d.pal' % n)) for n in range(0, 7)]

        def nearest(cpal, rgb):
            return min(range(1, 16), key=lambda i: sum((a - b) ** 2 for a, b in zip(cpal[i], rgb)))

        def err(cpal):
            return sum(min(sum((a - b) ** 2 for a, b in zip(cpal[i], rgb)) for i in range(1, 16)) for rgb in pal[1:])
        slot, cpal = min(cands, key=lambda c: err(c[1]))
        cmap = [0] + [nearest(cpal, rgb) for rgb in pal[1:]]
        pal = None
    else:
        cmap = list(range(16))

    def tile_id(pixels):
        pixels = tuple(cmap[v] for v in pixels)
        if pixels not in lookup:
            if free:
                lookup[pixels] = free.pop(0)
                tile_data[lookup[pixels]] = pixels
            else:
                lookup[pixels] = len(tile_data)
                tile_data.append(pixels)
        return NUM_TILES_IN_PRIMARY + lookup[pixels]

    gmid = GROUNDS.get(tileset, GROUND)
    ground = struct.unpack_from('<4H', metatiles, (gmid - NUM_METATILES_IN_PRIMARY) * 16)
    ground_attr = struct.unpack_from('<I', attrs, (gmid - NUM_METATILES_IN_PRIMARY) * 4)[0]
    ids = {}
    props = props_for(tileset, gangs)
    for name, c, solid in props:
        mids = []
        for quads in canvas_tiles(c):
            top = [tile_id(q) | (slot << 12) for q in quads]
            mid = NUM_METATILES_IN_PRIMARY + len(metatiles) // 16
            metatiles += struct.pack('<8H', *ground, *top)
            attrs += struct.pack('<I', (ground_attr & ~(0x7 << 29)) | (LAYER_TYPE_COVERED << 29))
            mids.append(mid)
        ids[name] = {'metatiles': mids, 'solid': solid, 'cols': c.w // 16}
    assert len(tile_data) <= MAX_TILES, '%s: too many tiles: %d' % (tileset, len(tile_data))
    assert len(metatiles) // 16 <= MAX_METATILES, '%s: too many metatiles' % tileset

    rows = (len(tile_data) + w_tiles - 1) // w_tiles
    out = Image.new('P', (tiles_img.width, rows * 8))
    out.putpalette(tiles_img.getpalette())
    flat = [0] * (out.width * out.height)
    for i, t in enumerate(tile_data):
        tx, ty = (i % w_tiles) * 8, (i // w_tiles) * 8
        for k, v in enumerate(t):
            flat[(ty + k // 8) * out.width + tx + k % 8] = v
    out.putdata(flat)
    out.save(os.path.join(ROOT, tileset, 'tiles.png'), bits=4)
    open(os.path.join(ROOT, tileset, 'metatiles.bin'), 'wb').write(metatiles)
    open(os.path.join(ROOT, tileset, 'metatile_attributes.bin'), 'wb').write(attrs)
    if pal is not None:
        with open(os.path.join(ROOT, tileset, 'palettes', '%02d.pal' % slot), 'w', newline='\r\n') as f:
            f.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in pal))
    ids['_ground'] = gmid
    if cmap != list(range(16)):
        ids['_palette_fallback'] = True   # borrowed palette: small details (logos) get lost
    ids_out[tileset] = ids
    print('%s: %d/%d tiles (%d duplicates merged), %d/%d metatiles, %d props, palette %d' % (
        os.path.basename(tileset), len(tile_data) - len(free), MAX_TILES, len(remap), len(metatiles) // 16,
        MAX_METATILES, len(props), slot))
    if preview is not None and pal is not None:
        preview.append((props, pal))


def main():
    ids, preview = {}, ([] if '--preview' in sys.argv else None)
    for tileset, (ref, gangs, slot) in TILESETS.items():
        build(tileset, ref, gangs, slot, ids, preview)
    with open(os.path.join(ROOT, 'tools/apocalypse/cave_deco_ids.json'), 'w') as f:
        json.dump(ids, f, indent=1)
    if preview:
        out_path = sys.argv[sys.argv.index('--preview') + 1]
        width = max(sum(c.w + 8 for _, c, _ in props) for props, _ in preview)
        sheet = Image.new('RGB', (width, 40 * len(preview)), (60, 52, 48))
        for row, (props, pal) in enumerate(preview):
            x = 0
            for _, c, _ in props:
                for yy in range(c.h):
                    for xx in range(c.w):
                        if c.p[yy][xx]:
                            sheet.putpixel((x + xx, row * 40 + 4 + yy), pal[c.p[yy][xx]])
                x += c.w + 8
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out_path)


if __name__ == '__main__':
    main()
