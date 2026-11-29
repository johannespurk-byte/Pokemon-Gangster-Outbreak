#!/usr/bin/env python3
"""Gangster Outbreak: the big wreckage props for the towns whose tilesets were too full for deco.py.

GRAVE TOWN (Lavender), FLARE CITY (Saffron), CLASH CITY (Celadon) and the INDIGO PLATEAU got no bus, camp,
flipped car, scrap heap, crater or fallen pole: their secondary tilesets had no free tiles left. This tool
  1. frees tile slots: tiles that are only used by metatiles which no map uses and no script names
     (include/constants/metatile_labels.h); animated tiles stay untouched,
  2. copies the props from GALAXY ISLE's tileset (cinnabar_island_frlg, same deco palette in slot 7) with this
     town's ground under them, appending metatiles or reusing unused ones when the tileset is full,
  3. places them on the town map like beach_deco.py: only on free ground, away from events and edges, with a free
     ring around them, and the walkable areas must stay connected exactly as before.

Re-runnable: tools/apocalypse/tight_deco.json remembers the commit the tilesets and maps were taken from, and the
next run starts from those files again.
Usage: python3 tools/apocalypse/tight_deco.py
"""
import json, os, random, re, struct, subprocess, sys
from io import BytesIO
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place  # noqa: E402

STATE = os.path.join(ROOT, 'tools/apocalypse/tight_deco.json')
DONOR = 'data/tilesets/secondary/cinnabar_island_frlg'
NUM_PRIMARY = 640
MAX_TILES = 384
MAX_METATILES = 384
LAYER_TYPE_COVERED = 1
EVENT_DISTANCE = 2
EDGE_DISTANCE = 3
ANIM_TILES = {'celadon_city_frlg': range(744 - 640, 752 - 640)}
# props by priority (base name in the donor's deco ids)
PROPS = ['bus', 'car_flipped', 'camp', 'scrap_heap_a', 'crater', 'pole_fallen', 'scrap_heap_b']
ROAD_PROPS = {'bus', 'car_flipped', 'crater', 'pole_fallen'}

# tileset -> (layout, ground for road props, ground for the other props, how many props on the map)
TOWNS = {
    'lavender_town_frlg': ('LavenderTown_Frlg', 9, 9, 3),
    'saffron_city_frlg': ('SaffronCity_Frlg', 745, 745, 9),
    'celadon_city_frlg': ('CeladonCity_Frlg', 366, 9, 8),
    'indigo_plateau_frlg': ('IndigoPlateau_Exterior_Frlg', 9, 9, 1),
}
# a prop may stand on any variant of its ground (the towns mix dirt / pavement metatiles)
# small maps: no free ring around a prop (only the connectivity check), otherwise nothing fits
NO_RING = {'lavender_town_frlg', 'indigo_plateau_frlg'}
SAME_GROUND = {9: {8, 9, 16, 17}, 745: {745, 748, 756}, 366: {366, 367}}


def git_bytes(ref, path):
    return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (ref, path)], capture_output=True, check=True).stdout


def labeled_metatiles():
    src = open(os.path.join(ROOT, 'include/constants/metatile_labels.h')).read()
    return {int(v, 16) for v in re.findall(r'#define METATILE_\w+\s+0x([0-9A-Fa-f]+)', src)}


def layouts_using(tileset_dir):
    headers = open(os.path.join(ROOT, 'src/data/tilesets/headers.h')).read()
    gfx = open(os.path.join(ROOT, 'src/data/tilesets/graphics.h')).read()

    def path_of(sym):
        m = re.search(r'const struct Tileset %s =\s*\{(.*?)\};' % re.escape(sym), headers, re.S)
        if not m:
            return None
        tiles = re.search(r'\.tiles = (\w+)', m.group(1)).group(1)
        mm = re.search(r'%s\[\] = INCGFX_U32\("([^"]+)/tiles\.png"' % re.escape(tiles), gfx)
        return mm.group(1) if mm else None
    out = []
    for l in json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']:
        if l and path_of(l['secondary_tileset']) == tileset_dir:
            out.append(l)
    return out


def tile_pixels(img, t):
    w = img.width // 8
    tx, ty = (t % w) * 8, (t // w) * 8
    return [img.getpixel((tx + x, ty + y)) for y in range(8) for x in range(8)]


def set_tile(img, t, pixels):
    w = img.width // 8
    tx, ty = (t % w) * 8, (t // w) * 8
    for i, v in enumerate(pixels):
        img.putpixel((tx + i % 8, ty + i // 8), v)


def build_tileset(name, base_ref, all_ids):
    tdir = 'data/tilesets/secondary/' + name
    img = Image.open(BytesIO(git_bytes(base_ref, tdir + '/tiles.png')))
    meta = bytearray(git_bytes(base_ref, tdir + '/metatiles.bin'))
    attrs = bytearray(git_bytes(base_ref, tdir + '/metatile_attributes.bin'))
    n_tiles = (img.width // 8) * (img.height // 8)
    assert n_tiles == MAX_TILES, (name, n_tiles)

    # which metatiles are in use (maps of this tileset, script labels)
    used_mt = set()
    for l in layouts_using(tdir):
        raw = git_bytes(base_ref, l['blockdata_filepath'])
        used_mt |= {v & 0x3FF for v in struct.unpack('<%dH' % (len(raw) // 2), raw) if (v & 0x3FF) >= NUM_PRIMARY}
    used_mt |= {m for m in labeled_metatiles() if NUM_PRIMARY <= m < NUM_PRIMARY + len(meta) // 16}
    n_meta = len(meta) // 16
    free_mt = [NUM_PRIMARY + i for i in range(n_meta) if NUM_PRIMARY + i not in used_mt]

    def tiles_of(i):
        return {(e & 0x3FF) - NUM_PRIMARY for e in struct.unpack_from('<8H', meta, i * 16) if (e & 0x3FF) >= NUM_PRIMARY}
    needed = set(ANIM_TILES.get(name, ()))
    for i in range(n_meta):
        if NUM_PRIMARY + i in used_mt:
            needed |= tiles_of(i)
    free_tiles = [t for t in range(MAX_TILES) if t not in needed]
    lookup = {}
    for t in sorted(needed):
        lookup.setdefault(tuple(tile_pixels(img, t)), t)

    donor_meta = git_bytes(base_ref, DONOR + '/metatiles.bin')
    donor_img = Image.open(BytesIO(git_bytes(base_ref, DONOR + '/tiles.png')))
    prim_meta = git_bytes(base_ref, 'data/tilesets/primary/general_frlg/metatiles.bin')
    donor_ids = all_ids[DONOR]
    _, road_ground, other_ground, _ = TOWNS[name]
    out = {}
    for base in PROPS:
        key = next((k for k in sorted(donor_ids) if k.split('@')[0] == base and 'source' not in donor_ids[k]), None)
        if key is None:
            continue
        src = donor_ids[key]
        ground = road_ground if base in ROAD_PROPS else other_ground
        if ground < NUM_PRIMARY:
            bottom = struct.unpack_from('<4H', prim_meta, ground * 16)
        else:
            bottom = struct.unpack_from('<4H', meta, (ground - NUM_PRIMARY) * 16)
        # tiles this prop needs
        plan, new_tiles = [], {}
        for mid in src['metatiles']:
            top = list(struct.unpack_from('<4H', donor_meta, (mid - NUM_PRIMARY) * 16 + 8))
            for k, e in enumerate(top):
                t = e & 0x3FF
                if t >= NUM_PRIMARY:
                    px = tuple(tile_pixels(donor_img, t - NUM_PRIMARY))
                    if px not in lookup and px not in new_tiles:
                        new_tiles[px] = None
            plan.append(top)
        slots_needed = len(src['metatiles'])
        mt_room = MAX_METATILES - n_meta + len(free_mt)
        if len(new_tiles) > len(free_tiles) or slots_needed > mt_room:
            print('%s: no room for %s (%d tiles, %d free)' % (name, base, len(new_tiles), len(free_tiles)))
            continue
        for px in new_tiles:
            slot = free_tiles.pop(0)
            set_tile(img, slot, px)
            lookup[px] = slot
        mids = []
        for top in plan:
            entries = []
            for e in top:
                t = e & 0x3FF
                if t >= NUM_PRIMARY:
                    px = tuple(tile_pixels(donor_img, t - NUM_PRIMARY))
                    e = (e & ~0x3FF) | (NUM_PRIMARY + lookup[px])
                entries.append(e)
            data = struct.pack('<8H', *bottom, *entries)
            if n_meta < MAX_METATILES:
                mid = NUM_PRIMARY + n_meta
                meta += data
                attrs += struct.pack('<I', LAYER_TYPE_COVERED << 29)
                n_meta += 1
            else:
                mid = free_mt.pop(0)
                meta[(mid - NUM_PRIMARY) * 16:(mid - NUM_PRIMARY + 1) * 16] = data
                struct.pack_into('<I', attrs, (mid - NUM_PRIMARY) * 4, LAYER_TYPE_COVERED << 29)
            mids.append(mid)
        out[base] = {'metatiles': mids, 'cols': src['cols'], 'solid': src['solid'], 'ground': ground}
    img.save(os.path.join(ROOT, tdir, 'tiles.png'), bits=4)
    open(os.path.join(ROOT, tdir, 'metatiles.bin'), 'wb').write(bytes(meta))
    open(os.path.join(ROOT, tdir, 'metatile_attributes.bin'), 'wb').write(bytes(attrs))
    print('%s: %s; %d free tile slots, %d metatiles' % (name, ', '.join(out) or 'nothing', len(free_tiles), n_meta))
    return out


def decorate(name, props, base_ref):
    layout_dir, _, _, count = TOWNS[name]
    l = next(l for l in json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
             if l and os.path.basename(os.path.dirname(l['blockdata_filepath'])) == layout_dir)
    path = l['blockdata_filepath']
    raw = git_bytes(base_ref, path)
    grid = place.Grid(list(struct.unpack('<%dH' % (len(raw) // 2), raw)), l['width'])
    maps = [m for m in (os.path.join(ROOT, 'data/maps', d, 'map.json') for d in os.listdir(os.path.join(ROOT, 'data/maps')))
            if os.path.exists(m) and json.load(open(m)).get('layout') == l['id']]
    events = []
    for mj in maps:
        m = json.load(open(mj))
        events += [(e['x'], e['y']) for k in ('object_events', 'warp_events', 'coord_events', 'bg_events') for e in (m.get(k) or [])]
        for e in m.get('object_events') or []:
            if 0 <= e['x'] < grid.w and 0 <= e['y'] < grid.h:
                grid.set(e['x'], e['y'], grid.mid(e['x'], e['y']), 1)
    orig = grid.b[:]
    base_parts = grid.components()

    def free(x, y, ground):
        return (EDGE_DISTANCE <= x < grid.w - EDGE_DISTANCE and EDGE_DISTANCE <= y < grid.h - EDGE_DISTANCE
                and grid.mid(x, y) in SAME_GROUND.get(ground, {ground}) and grid.col(x, y) == 0
                and all(abs(x - ex) + abs(y - ey) > EVENT_DISTANCE for ex, ey in events))

    rng = random.Random(name)
    placed, done = [], []
    order = [p for p in PROPS if p in props]

    def try_place(base):
        info = props[base]
        spots = [(x, y) for y in range(grid.h) for x in range(grid.w) if free(x, y, info['ground'])]
        rng.shuffle(spots)
        for x, y in spots[:600]:
            cells = place.prop_cells(info, x, y)
            if not all(0 <= cx < grid.w and 0 <= cy < grid.h and free(cx, cy, info['ground']) for cx, cy, _ in cells):
                continue
            if any(abs(cx - px) + abs(cy - py) < 5 for cx, cy, _ in cells for px, py in placed):
                continue
            own = {(cx, cy) for cx, cy, _ in cells}
            if name not in NO_RING and not all(0 <= cx + dx < grid.w and 0 <= cy + dy < grid.h and
                       (grid.col(cx + dx, cy + dy) == 0 or (cx + dx, cy + dy) in own)
                       for cx, cy, _ in cells for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                continue
            saved = [grid.b[cy * grid.w + cx] for cx, cy, _ in cells]
            place.put(grid, info, x, y)
            if grid.components() != base_parts:
                for (cx, cy, _), v in zip(cells, saved):
                    grid.b[cy * grid.w + cx] = v
                continue
            placed.extend(own)
            done.append(base)
            return True
        return False

    # every prop once (in priority order), then random extra ones
    fitting = [b for b in order if len(done) < count and try_place(b)]
    for _ in range(count * 3):
        if len(done) >= count or not fitting:
            break
        base = rng.choice(fitting)
        if not try_place(base):
            fitting.remove(base)
    # write only the prop cells (the people's cells were only blocked for the checks)
    out = list(struct.unpack('<%dH' % (len(raw) // 2), raw))
    for cx, cy in placed:
        out[cy * grid.w + cx] = grid.b[cy * grid.w + cx]
    assert orig  # keep flake quiet
    open(os.path.join(ROOT, path), 'wb').write(struct.pack('<%dH' % len(out), *out))
    print('%s: %s' % (layout_dir, ', '.join(done) or 'nothing'))


def main():
    if os.path.exists(STATE):
        base_ref = json.load(open(STATE))['base_ref']
    else:
        base_ref = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()[:10]
    all_ids = json.load(open(os.path.join(ROOT, 'tools/apocalypse/deco_ids.json')))
    ids = {}
    for name in TOWNS:
        ids[name] = build_tileset(name, base_ref, all_ids)
        decorate(name, ids[name], base_ref)
    with open(STATE, 'w') as f:
        json.dump({'base_ref': base_ref, 'ids': ids}, f, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main()
