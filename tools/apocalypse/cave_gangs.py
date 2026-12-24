#!/usr/bin/env python3
"""Gangster Outbreak: gang camps in the Kanto caves (automatic placement of the props from cave_deco.py).

For every cave map the open cave floor is searched for free spots, and small scenes are placed there (seeded per
map, so every run gives the same result):
  camp   tent + fire barrel            stash  crate, gang crate, gang barrel
  logo   2x2 floor graffiti            light  lantern            mine  minecart + rubble
Never on ladders, people, items or triggers (and not right next to them). After every prop the map is checked:
the warps must stay connected exactly as before, every person / item must still be reachable, no floor may be
cut off (not even a dead end), and no walk between two warps / people / boulders may get more than 2 steps longer
(so a prop never blocks a corridor, e.g. a boulder's way in VICTORY ROAD).

MT. MOON has its own hand-made layout (mtmoon.py). Starts from the original map.bin (ORIG_REF), so it can be
run any number of times. Run cave_deco.py first.
Usage: python3 tools/apocalypse/cave_gangs.py
"""
import json
import os
import random
import struct
import subprocess
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mtmoon import reachable, solid, FLOOR, ROCK  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORIG_REF = 'be3b089f'
IDS = json.load(open(os.path.join(ROOT, 'tools/apocalypse/cave_deco_ids.json')))

MAPS = {   # map: gang
    'RockTunnel_1F': 'skull', 'RockTunnel_B1F': 'skull',
    'CeruleanCave_1F': 'skull', 'CeruleanCave_2F': 'skull', 'CeruleanCave_B1F': 'skull',
    'DiglettsCave_B1F': 'rocket', 'DiglettsCave_NorthEntrance': 'rocket', 'DiglettsCave_SouthEntrance': 'rocket',
    'SeafoamIslands_1F': 'plasma', 'SeafoamIslands_B1F': 'plasma', 'SeafoamIslands_B2F': 'plasma',
    'SeafoamIslands_B3F': 'plasma', 'SeafoamIslands_B4F': 'plasma',
    'VictoryRoad_1F': 'rocket', 'VictoryRoad_2F': 'rocket', 'VictoryRoad_3F': 'rocket',
    # SEVII ISLANDS: the TEAM ROCKET remnants hide out in the caves
    'ThreeIsland_DunsparceTunnel': 'rocket', 'FiveIsland_LostCave_Entrance': 'rocket',
    'FourIsland_IcefallCave_Entrance': 'rocket', 'FourIsland_IcefallCave_1F': 'rocket',
    'FourIsland_IcefallCave_B1F': 'rocket', 'FourIsland_IcefallCave_Back': 'rocket',
    'MtEmber_RubyPath_1F': 'rocket', 'MtEmber_RubyPath_B1F': 'rocket', 'MtEmber_RubyPath_B2F': 'rocket',
    'MtEmber_RubyPath_B3F': 'rocket', 'MtEmber_RubyPath_B4F': 'rocket', 'MtEmber_RubyPath_B5F': 'rocket',
    'MtEmber_SummitPath_1F': 'rocket', 'MtEmber_SummitPath_2F': 'rocket', 'MtEmber_SummitPath_3F': 'rocket',
    'SixIsland_AlteringCave': 'rocket',
    'SixIsland_DottedHole_1F': 'rocket', 'SixIsland_DottedHole_B1F': 'rocket', 'SixIsland_DottedHole_B2F': 'rocket',
    'SixIsland_DottedHole_B3F': 'rocket', 'SixIsland_DottedHole_B4F': 'rocket',
    # the UNDERGROUND PATH under SAFFRON belongs to TEAM FLARE
    'UndergroundPath_NorthSouthTunnel': 'flare', 'UndergroundPath_EastWestTunnel': 'flare',
}
# the LOST CAVE rooms (a ghost maze) get only a few traces of the ROCKETS
for _i in range(1, 15):
    MAPS['FiveIsland_LostCave_Room%d' % _i] = 'rocket'


def scenes(g):
    """scene name -> [(prop, dx, dy)]"""
    return {
        'camp': [('tent_' + g, 0, 0), ('fire_barrel', 2, 0)],
        'stash': [('crate', 0, 0), ('crate_' + g, 1, 0), ('barrel_' + g, 0, 1)],
        'logo': [('logo_' + g, 0, 0)],
        'light': [('lantern', 0, 0)],
        'mine': [('minecart', 0, 0), ('rubble', 1, 0)],
    }


ORDER = ['camp', 'logo', 'stash', 'light', 'camp', 'mine', 'stash', 'light', 'logo', 'stash', 'light', 'camp']


def tileset_dir(layout):
    import re
    headers = open(os.path.join(ROOT, 'src/data/tilesets/headers.h')).read()
    gfx = open(os.path.join(ROOT, 'src/data/tilesets/graphics.h')).read()
    m = re.search(r'const struct Tileset %s =\s*\{(.*?)\};' % re.escape(layout['secondary_tileset']), headers, re.S)
    tiles = re.search(r'\.tiles = (\w+)', m.group(1)).group(1)
    return re.search(r'%s\[\] = INCGFX_U32\("([^"]+)/tiles\.png"' % re.escape(tiles), gfx).group(1)


def decorate(mapname, gang):
    layouts = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    mpath = os.path.join(ROOT, 'data/maps/%s_Frlg/map.json' % mapname)
    mj = json.load(open(mpath))
    lay = next(l for l in layouts if l and l['id'] == mj['layout'])
    ids = IDS.get(tileset_dir(lay))
    if not ids or 'logo_' + gang not in ids:
        print('%s: no %s props in its tileset' % (mapname, gang))
        return
    path = lay['blockdata_filepath']
    raw = subprocess.run(['git', 'show', '%s:%s' % (ORIG_REF, path)], cwd=ROOT, capture_output=True).stdout
    w, h = lay['width'], lay['height']
    grid = [[struct.unpack_from('<H', raw, (y * w + x) * 2)[0] for x in range(w)] for y in range(h)]

    warps = [(e['x'], e['y']) for e in mj['warp_events']]
    people = [(e['x'], e['y']) for e in mj['object_events']]
    spots = people + [(e['x'], e['y']) for e in mj.get('coord_events', [])] + \
        [(e['x'], e['y']) for e in mj.get('bg_events', [])]
    reserved = set()
    for (x, y) in warps + spots:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                reserved.add((x + dx, y + dy))

    def partition(g):
        return [frozenset(i for i, q in enumerate(warps) if q in reachable(g, p)) for p in warps]

    def reach_all(g):
        r = set()
        for p in warps:
            r |= reachable(g, p)
        return r

    def near(r, p):
        return any((p[0] + a, p[1] + b) in r for a, b in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)))

    before = partition(grid)
    r0 = reach_all(grid)
    must_reach = [p for p in spots if near(r0, p)]
    # every warp and every person (boulders too) is a waypoint: the walk between two of them may not get longer
    waypoints = warps + [p for p in must_reach if p not in warps]

    def dists(g, cells):
        """steps from every waypoint to every tile (the waypoint itself may stand on a solid tile)"""
        out = []
        for s in waypoints:
            d = {s: 0}
            q = deque([s])
            while q:
                x, y = q.popleft()
                e1 = g[y][x] >> 12
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in d and (nx, ny) in cells \
                            and not solid(g[ny][nx]):
                        e2 = g[ny][nx] >> 12
                        if e1 == e2 or e1 in (0, 15) or e2 in (0, 15):
                            d[(nx, ny)] = d[(x, y)] + 1
                            q.append((nx, ny))
            out.append(d)
        return out

    def path_len(d, p):
        return min((d[q] for q in ((p[0] + a, p[1] + b) for a, b in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)))
                    if q in d), default=None)

    def detours(g):
        ds = dists(g, r0)
        return [[path_len(d, p) for p in waypoints] for d in ds]

    d0 = detours(grid)
    taken = set()   # tiles of the scenes placed so far

    def ok(g, cells):
        if partition(g) != before:
            return False
        r = reach_all(g)
        if not all(near(r, p) for p in must_reach):
            return False
        # no floor tile may be cut off (dead ends included), apart from the scene's own tiles
        if any(t not in r for t in r0 - cells - taken):
            return False
        # no corridor blocked: the walk between two waypoints grows by at most 2 steps
        for row0, row1 in zip(d0, detours(g)):
            for a, b in zip(row0, row1):
                if a is not None and (b is None or b > a + 2):
                    return False
        return True

    ground = ids.get('_ground', FLOOR & 0x3FF)

    def is_floor(v):
        return (v & 0x3FF) == ground and not solid(v)

    def cells_of(scene, x, y):
        out = []
        for prop, dx, dy in scene:
            info = ids[prop]
            cols = info['cols']
            for i, mid in enumerate(info['metatiles']):
                out.append((x + dx + i % cols, y + dy + i // cols, mid, info['solid']))
        return out

    def fits(cells):
        """the scene stands on plain cave floor of one elevation; nothing reserved in a 1-tile ring around it"""
        if not all(0 <= cx < w and 0 <= cy < h and is_floor(grid[cy][cx]) for cx, cy, _, _ in cells):
            return False
        if len({grid[cy][cx] >> 12 for cx, cy, _, _ in cells}) != 1:
            return False
        xs = [c[0] for c in cells]
        ys = [c[1] for c in cells]
        return not any((xx, yy) in reserved for yy in range(min(ys) - 1, max(ys) + 2) for xx in range(min(xs) - 1, max(xs) + 2))

    floor = sum(1 for row in grid for v in row if is_floor(v))
    target = max(2, min(12, floor // 70))
    rng = random.Random(mapname)
    sc = scenes(gang)
    placed, centers = [], []
    order = ORDER + ['light', 'stash', 'light']
    if ids.get('_palette_fallback'):
        order = [n for n in order if n != 'logo']
    for name in order:
        if len(placed) >= target:
            break
        cands = [(x, y) for y in range(1, h - 1) for x in range(1, w - 1) if is_floor(grid[y][x])]
        rng.shuffle(cands)
        for (x, y) in cands:
            if any(abs(x - cx) + abs(y - cy) < 7 for cx, cy in centers):
                continue
            cells = cells_of(sc[name], x, y)
            if not fits(cells):
                continue
            old = [(cx, cy, grid[cy][cx]) for cx, cy, _, _ in cells]
            for cx, cy, mid, is_solid in cells:
                grid[cy][cx] = mid | (ROCK if is_solid else (grid[cy][cx] & 0xF000))
            here = {(cx, cy) for cx, cy, _, _ in cells}
            if ok(grid, here):
                taken |= here
                placed.append(name)
                centers.append((x, y))
                break
            for cx, cy, v in old:
                grid[cy][cx] = v
    with open(os.path.join(ROOT, path), 'wb') as f:
        for row in grid:
            for v in row:
                f.write(struct.pack('<H', v))
    print('%s (%s): %s' % (mapname, gang, ', '.join(placed) or 'nothing'))


if __name__ == '__main__':
    only = sys.argv[1:]
    for m, g in MAPS.items():
        if not only or m in only:
            decorate(m, g)
