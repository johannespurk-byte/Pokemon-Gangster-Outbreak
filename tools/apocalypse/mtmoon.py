#!/usr/bin/env python3
"""Gangster Outbreak: a new floor plan for MT. MOON (1F, B1F, B2F).

1F:

All rock formations inside the cave are cleared and the cave is rebuilt from a list of plateaus (pillars and
ridges, drawn with the cave tileset's 9-slice rock: corners 288/28A/298/29A, edges 289/290/292/299, middle 291)
and boulder clusters. The outer wall, the ladder room at the top, the sign, sand and craters stay.

Checks before writing:
  - plateaus only cover plain cave floor (no sand, craters, ladders)
  - every warp (3 ladders, exit) can be reached from the cave exit
  - trainers, item balls and NPCs stand on reachable floor with a free tile next to them (else the nearest one)

Starts from the original map.bin (git ORIG_REF), so it can be run any number of times.
B1F: the four separate tunnels are redrawn as new zig-zag / L shapes (rectangles with a 2-row rock face on top:
2C4 wall, 299 face, 281 floor, 2F2 void). Every tunnel keeps its two ladders, so the route through the
mountain stays the same; the checker makes sure each pair is connected and the tunnels stay apart.
B2F: rooms, stairs, the fossil scene and the ROCKET posts stay; new pillars, ridges and boulder clusters
split up the big halls. Warp connectivity must stay exactly as before.

Usage: python3 tools/apocalypse/mtmoon.py
"""
import json
import os
import struct
import subprocess
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORIG_REF = 'be3b089f'
FLOOR = 0x281 | (3 << 12)          # plain dark cave floor, elevation 3, passable
ROCK = 1 << 10                     # collision bit for the rock metatiles
NINE = {('t', 'l'): 0x288, ('t', 'm'): 0x289, ('t', 'r'): 0x28A,
        ('m', 'l'): 0x290, ('m', 'm'): 0x291, ('m', 'r'): 0x292,
        ('b', 'l'): 0x298, ('b', 'm'): 0x299, ('b', 'r'): 0x29A}
BOULDERS = {(1, 0): 0x29F, (0, 1): 0x282, (1, 1): 0x2A7, (2, 1): 0x282, (3, 1): 0x282, (1, 2): 0x282, (2, 2): 0x283}

KEEP = [(10, 0, 20, 9)]            # the ladder room at the top (x0, y0, x1, y1)

# the new 1F: plateaus (x, y, width, height) and boulder clusters (x, y)
PLATEAUS = [
    (4, 9, 6, 3),     # NW ridge below the first ladder
    (21, 10, 3, 5),   # pillar east of the ladder room
    (25, 10, 9, 3),   # ridge across the top middle
    (37, 5, 3, 6),    # NE pillar
    (41, 12, 3, 9),   # long pillar on the east side
    (27, 15, 3, 8),   # pillar in the middle
    (14, 19, 3, 6),   # west pillar
    (6, 22, 8, 3),    # west ridge
    (18, 18, 8, 3),   # middle ridge
    (38, 24, 6, 3),   # east ridge
    (21, 25, 3, 8),   # south pillar
    (7, 28, 3, 6),    # SW pillar
    (26, 28, 6, 3),   # south ridge
    (34, 29, 3, 6),   # SE pillar
    (12, 32, 3, 4),   # pillar near the exit
]
CLUSTERS = [(40, 7), (6, 15), (30, 7), (40, 33), (15, 26)]


def load_layout(layout_id):
    layouts = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    lay = next(l for l in layouts if l and l['id'] == layout_id)
    path = lay['blockdata_filepath']
    raw = subprocess.run(['git', 'show', '%s:%s' % (ORIG_REF, path)], cwd=ROOT, capture_output=True).stdout
    w, h = lay['width'], lay['height']
    grid = [[struct.unpack_from('<H', raw, (y * w + x) * 2)[0] for x in range(w)] for y in range(h)]
    return lay, path, grid


def solid(v):
    return (v >> 10) & 3 != 0


def reachable(grid, start):
    """walkable tiles from start; a step needs the same elevation, or one of the two tiles at elevation 0/15"""
    h, w = len(grid), len(grid[0])
    seen = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        e1 = grid[y][x] >> 12
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and not solid(grid[ny][nx]):
                e2 = grid[ny][nx] >> 12
                if e1 == e2 or e1 in (0, 15) or e2 in (0, 15):
                    seen.add((nx, ny))
                    q.append((nx, ny))
    return seen


def rebuild_1f():
    lay, path, grid = load_layout('LAYOUT_MT_MOON_1F')
    h, w = len(grid), len(grid[0])
    mpath = os.path.join(ROOT, 'data/maps/MtMoon_1F_Frlg/map.json')
    mj = json.load(open(mpath))
    warps = [(wp['x'], wp['y']) for wp in mj['warp_events']]
    signs = [(b['x'], b['y']) for b in mj.get('bg_events', []) if b.get('type') == 'sign']
    exit_warp = next((wp['x'], wp['y']) for wp in mj['warp_events'] if 'ROUTE' in wp['dest_map'])
    reserved = set(signs)
    for x, y in warps:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                reserved.add((x + dx, y + dy))

    def kept(x, y):
        return x < 2 or y < 2 or x >= w - 2 or y >= h - 2 or any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in KEEP)

    # clear every rock inside the cave
    for y in range(h):
        for x in range(w):
            if solid(grid[y][x]) and not kept(x, y) and (x, y) not in set(warps) | set(signs):
                grid[y][x] = FLOOR

    def free(x, y):
        return 0 <= x < w and 0 <= y < h and grid[y][x] == FLOOR and not kept(x, y) and (x, y) not in reserved

    problems = []
    for (px, py, pw, ph) in PLATEAUS:
        cells = [(x, y) for y in range(py, py + ph) for x in range(px, px + pw)]
        bad = [c for c in cells if not free(*c)]
        if bad:
            problems.append(('plateau', (px, py, pw, ph), bad[:4]))
            continue
        for (x, y) in cells:
            row = 't' if y == py else ('b' if y == py + ph - 1 else 'm')
            col = 'l' if x == px else ('r' if x == px + pw - 1 else 'm')
            grid[y][x] = NINE[(row, col)] | ROCK
    for (cx, cy) in CLUSTERS:
        cells = [(cx + dx, cy + dy) for (dx, dy) in BOULDERS]
        bad = [c for c in cells if not free(*c)]
        if bad:
            problems.append(('cluster', (cx, cy), bad[:4]))
            continue
        for (dx, dy), mt in BOULDERS.items():
            grid[cy + dy][cx + dx] = mt | ROCK
    for p in problems:
        print('skipped', p)

    reach = reachable(grid, exit_warp)
    for wp in warps:
        if not any((wp[0] + a, wp[1] + b) in reach for a, b in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0))):
            raise SystemExit('warp %s not reachable' % (wp,))
    # unreachable pockets of floor are fine (decoration), but report big ones
    floor = {(x, y) for y in range(h) for x in range(w) if not solid(grid[y][x])}
    pocket = len(floor - reach)

    taken = set(warps) | set(signs)
    moved = 0
    for o in mj['object_events']:
        p = (o['x'], o['y'])
        nbrs = [(p[0] + a, p[1] + b) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))]
        if p in reach and p not in taken and any(n in reach for n in nbrs):
            taken.add(p)
            continue
        best = min((c for c in reach if c not in taken and grid[c[1]][c[0]] == FLOOR),
                   key=lambda c: abs(c[0] - p[0]) + abs(c[1] - p[1]))
        o['x'], o['y'] = best
        taken.add(best)
        moved += 1

    with open(os.path.join(ROOT, path), 'wb') as f:
        for row in grid:
            for v in row:
                f.write(struct.pack('<H', v))
    with open(mpath, 'w') as f:
        json.dump(mj, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print('MtMoon_1F: %d plateaus, %d boulder clusters, %d events moved, %d unreachable floor tiles'
          % (len(PLATEAUS), len(CLUSTERS), moved, pocket))




# ------------------------------------------------------------------ helpers shared by B1F and B2F

def write(path, grid, mpath, mj):
    with open(os.path.join(ROOT, path), 'wb') as f:
        for row in grid:
            for v in row:
                f.write(struct.pack('<H', v))
    with open(mpath, 'w') as f:
        json.dump(mj, f, indent=2, ensure_ascii=False)
        f.write('\n')


def place_events(grid, mj, reach_all, taken):
    """objects and hidden items onto reachable floor (nearest free tile when their spot is gone)"""
    moved = 0
    for o in mj['object_events']:
        p = (o['x'], o['y'])
        nbrs = [(p[0] + a, p[1] + b) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))]
        if p in reach_all and p not in taken and any(n in reach_all for n in nbrs):
            taken.add(p)
            continue
        best = min((c for c in reach_all if c not in taken and grid[c[1]][c[0]] == FLOOR),
                   key=lambda c: abs(c[0] - p[0]) + abs(c[1] - p[1]))
        o['x'], o['y'] = best
        taken.add(best)
        moved += 1
    for b in mj.get('bg_events', []):
        p = (b['x'], b['y'])
        if b.get('type') == 'hidden_item' and (p not in reach_all or grid[p[1]][p[0]] != FLOOR):
            best = min((c for c in reach_all if c not in taken and grid[c[1]][c[0]] == FLOOR),
                       key=lambda c: abs(c[0] - p[0]) + abs(c[1] - p[1]))
            b['x'], b['y'] = best
            taken.add(best)
            moved += 1
    return moved


# ------------------------------------------------------------------ B1F: new tunnels

VOID, WALL, FACE = 0x2F2 | ROCK, 0x2C4 | ROCK, 0x299 | ROCK
B1F_TUNNELS = [   # rectangles (x, y, w, h): the top 2 rows are rock face, the rest floor
    [(1, 1, 8, 8), (5, 6, 10, 10), (11, 13, 14, 7)],                  # 1F ladder (3,3) - B2F ladder (22,18)
    [(16, 0, 8, 8), (18, 1, 13, 10)],                                  # B2F ladder (17,5) - 1F ladder (25,4)
    [(33, 0, 9, 10), (40, 1, 8, 6)],                                   # B2F ladder (39,4) - exit to ROUTE 4 (45,4)
    [(40, 17, 8, 12), (30, 25, 15, 11), (22, 31, 13, 8)],              # 1F ladder (43,21) - B2F ladder (26,36)
]
B1F_BOULDERS = [(6, 11), (13, 17), (27, 7), (21, 4), (36, 6), (44, 24), (33, 30), (25, 36)]


def rebuild_b1f():
    lay, path, orig = load_layout('LAYOUT_MT_MOON_B1F')
    h, w = len(orig), len(orig[0])
    mpath = os.path.join(ROOT, 'data/maps/MtMoon_B1F_Frlg/map.json')
    mj = json.load(open(mpath))
    warps = [(wp['x'], wp['y']) for wp in mj['warp_events']]
    grid = [[VOID] * w for _ in range(h)]
    for rects in B1F_TUNNELS:
        for (x, y, rw, rh) in rects:
            for yy in range(y, min(y + 2, h)):
                for xx in range(x, min(x + rw, w)):
                    if grid[yy][xx] == VOID:
                        grid[yy][xx] = WALL if yy == y else FACE
    for rects in B1F_TUNNELS:
        for (x, y, rw, rh) in rects:
            for yy in range(y + 2, min(y + rh, h - 1)):
                for xx in range(x, min(x + rw, w)):
                    grid[yy][xx] = FLOOR
    for (x, y) in warps:              # the ladders themselves
        grid[y][x] = orig[y][x]
    for (x, y) in B1F_BOULDERS:
        if grid[y][x] == FLOOR:
            grid[y][x] = 0x282 | ROCK
    # every tunnel connects its own two ladders and nothing else
    pairs = [((3, 3), (22, 18)), ((17, 5), (25, 4)), ((39, 4), (45, 4)), ((43, 21), (26, 36))]
    reach_all = set()
    for a, b in pairs:
        r = reachable(grid, a)
        if b not in r:
            raise SystemExit('B1F: %s and %s are not connected' % (a, b))
        others = [p for pair in pairs if pair != (a, b) for p in pair]
        if any(p in r for p in others):
            raise SystemExit('B1F: tunnel %s-%s runs into another tunnel' % (a, b))
        reach_all |= r
    moved = place_events(grid, mj, reach_all, set(warps))
    write(path, grid, mpath, mj)
    print('MtMoon_B1F: %d tunnels redrawn, %d events moved' % (len(B1F_TUNNELS), moved))


# ------------------------------------------------------------------ B2F: new rocks in the halls

B2F_PLATEAUS = [(33, 9, 6, 3), (21, 28, 3, 4), (25, 30, 5, 2)]
B2F_CLUSTERS = [(39, 8), (31, 29), (12, 14)]


def rebuild_b2f():
    lay, path, grid = load_layout('LAYOUT_MT_MOON_B2F')
    h, w = len(grid), len(grid[0])
    mpath = os.path.join(ROOT, 'data/maps/MtMoon_B2F_Frlg/map.json')
    mj = json.load(open(mpath))
    warps = [(wp['x'], wp['y']) for wp in mj['warp_events']]
    before = [frozenset(i for i, q in enumerate(warps) if q in reachable(grid, p)) for p in warps]
    reserved = {(o['x'], o['y']) for o in mj['object_events']} | {(c['x'], c['y']) for c in mj.get('coord_events', [])}
    for x, y in warps:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                reserved.add((x + dx, y + dy))

    def free(x, y):
        return 0 <= x < w and 0 <= y < h and grid[y][x] == FLOOR and (x, y) not in reserved

    for (px, py, pw, ph) in B2F_PLATEAUS:
        cells = [(x, y) for y in range(py, py + ph) for x in range(px, px + pw)]
        if not all(free(*c) for c in cells):
            print('B2F: skipped plateau', (px, py, pw, ph))
            continue
        for (x, y) in cells:
            row = 't' if y == py else ('b' if y == py + ph - 1 else 'm')
            col = 'l' if x == px else ('r' if x == px + pw - 1 else 'm')
            grid[y][x] = NINE[(row, col)] | ROCK
    for (cx, cy) in B2F_CLUSTERS:
        cells = [(cx + dx, cy + dy) for (dx, dy) in BOULDERS]
        if not all(free(*c) for c in cells):
            print('B2F: skipped cluster', (cx, cy))
            continue
        for (dx, dy), mt in BOULDERS.items():
            grid[cy + dy][cx + dx] = mt | ROCK
    after = [frozenset(i for i, q in enumerate(warps) if q in reachable(grid, p)) for p in warps]
    if before != after:
        raise SystemExit('B2F: warp connections changed %s -> %s' % (before, after))
    reach_all = set()
    for p in warps:
        reach_all |= reachable(grid, p)
    for c in mj.get('coord_events', []):
        if (c['x'], c['y']) not in reach_all:
            raise SystemExit('B2F: trigger %s cut off' % ((c['x'], c['y']),))
    moved = place_events(grid, mj, reach_all, set(warps))
    write(path, grid, mpath, mj)
    print('MtMoon_B2F: %d plateaus, %d boulder clusters, %d events moved' % (len(B2F_PLATEAUS), len(B2F_CLUSTERS), moved))


if __name__ == '__main__':
    rebuild_1f()
    rebuild_b1f()
    rebuild_b2f()
