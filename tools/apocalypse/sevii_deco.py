#!/usr/bin/env python3
"""Gangster Outbreak: apocalypse deco and extra loot bags on the SEVII ISLANDS (held by the TEAM ROCKET remnants).

deco.py only covered the Kanto tilesets. The three Sevii tilesets have room and a free palette slot 7, so this tool
  1. writes the deco palette into slot 7 and copies the props from GALAXY ISLE's tileset (cinnabar_island_frlg):
     every prop once on dirt and once on sand (the two plain grounds of the islands),
  2. scatters them over all outdoor Sevii maps of these tilesets: only on free ground, away from events, warps and
     edges, with a free ring around solid props, and the map must stay connected exactly as before (counting all
     free cells and counting the land alone, so no path along a beach gets cut off),
  3. adds loot bags (GangLoot_EventScript_Bag, random contents) with the same checks, flags FLAG_0x103 and up.

Re-runnable: tools/apocalypse/sevii_deco.json remembers the commit everything was taken from; each run starts from
those files again and removes the bags it added before.
Usage: python3 tools/apocalypse/sevii_deco.py
"""
import json, os, random, struct, subprocess, sys
from io import BytesIO
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place  # noqa: E402
from beach_deco import water_behaviors, write_json  # noqa: E402
from loot import behaviors  # noqa: E402
from tight_deco import git_bytes, layouts_using, tile_pixels, set_tile  # noqa: E402

STATE = os.path.join(ROOT, 'tools/apocalypse/sevii_deco.json')
DONOR = 'data/tilesets/secondary/cinnabar_island_frlg'
TILESETS = ['sevii_islands_123_frlg', 'sevii_islands_45_frlg', 'sevii_islands_67_frlg']
NUM_PRIMARY = 640
MAX_TILES = 384
MAX_METATILES = 384
LAYER_TYPE_COVERED = 1
DECO_PAL_SLOT = 7
DIRT, SAND = 9, 277
GROUNDS = {DIRT: {8, 9, 16, 17}, SAND: {277}}
SOLID = ['barrel', 'fire_barrel', 'tires', 'trash_bags', 'rubble_a', 'rubble_b', 'sandbags', 'car_flipped', 'camp',
         'scrap_heap_a', 'dead_tree', 'bus']
DECOR = ['burnt_patch', 'toxic_puddle', 'weeds']
NOT_ON_SAND = {'bus', 'dead_tree', 'weeds'}
SOLID_PER_CELLS = 30
DECOR_PER_CELLS = 45
MAX_SOLID = 10
EVENT_DISTANCE = 2
EDGE_DISTANCE = 3
BAG_SCRIPT = 'GangLoot_EventScript_Bag'
FIRST_FLAG, LAST_FLAG = 0x103, 0x13F
BAG_CELLS = 1000         # one bag per this many map cells, at most two per map
# legendary islands and the summit stay untouched
SKIP = {'NavelRock_Exterior_Frlg', 'BirthIsland_Exterior_Frlg', 'MtEmber_Summit_Frlg'}
WATER = water_behaviors()


def build_tileset(name, base_ref, donor_ids):
    tdir = 'data/tilesets/secondary/' + name
    img = Image.open(BytesIO(git_bytes(base_ref, tdir + '/tiles.png')))
    meta = bytearray(git_bytes(base_ref, tdir + '/metatiles.bin'))
    attrs = bytearray(git_bytes(base_ref, tdir + '/metatile_attributes.bin'))
    assert all((e >> 12) != DECO_PAL_SLOT for e in struct.unpack('<%dH' % (len(meta) // 2), meta)), 'palette 7 in use'
    used = set()
    for e in struct.unpack('<%dH' % (len(meta) // 2), meta):
        if (e & 0x3FF) >= NUM_PRIMARY:
            used.add((e & 0x3FF) - NUM_PRIMARY)
    free_tiles = [t for t in range(MAX_TILES) if t not in used]
    lookup = {}
    for t in sorted(used):
        lookup.setdefault(tuple(tile_pixels(img, t)), t)
    donor_meta = git_bytes(base_ref, DONOR + '/metatiles.bin')
    donor_img = Image.open(BytesIO(git_bytes(base_ref, DONOR + '/tiles.png')))
    prim_meta = git_bytes(base_ref, 'data/tilesets/primary/general_frlg/metatiles.bin')
    out = {}
    for base in SOLID + DECOR:
        key = next((k for k in sorted(donor_ids) if k.split('@')[0] == base and 'source' not in donor_ids[k]), None)
        if key is None:
            continue
        src = donor_ids[key]
        tops = [list(struct.unpack_from('<4H', donor_meta, (mid - NUM_PRIMARY) * 16 + 8)) for mid in src['metatiles']]
        need = {tuple(tile_pixels(donor_img, (e & 0x3FF) - NUM_PRIMARY)) for top in tops for e in top if (e & 0x3FF) >= NUM_PRIMARY}
        need = [px for px in need if px not in lookup]
        if len(need) > len(free_tiles):
            print('%s: no room for %s' % (name, base))
            continue
        for px in need:
            slot = free_tiles.pop(0)
            set_tile(img, slot, px)
            lookup[px] = slot
        for ground in (DIRT, SAND):
            if ground == SAND and base in NOT_ON_SAND:
                continue
            if len(meta) // 16 + len(tops) > MAX_METATILES:
                print('%s: no metatiles left for %s' % (name, base))
                continue
            bottom = struct.unpack_from('<4H', prim_meta, ground * 16)
            mids = []
            for top in tops:
                entries = [((e & ~0x3FF) | (NUM_PRIMARY + lookup[tuple(tile_pixels(donor_img, (e & 0x3FF) - NUM_PRIMARY))]))
                           if (e & 0x3FF) >= NUM_PRIMARY else e for e in top]
                mids.append(NUM_PRIMARY + len(meta) // 16)
                meta += struct.pack('<8H', *bottom, *entries)
                attrs += struct.pack('<I', LAYER_TYPE_COVERED << 29)
            out['%s@%d' % (base, ground)] = {'metatiles': mids, 'cols': src['cols'], 'solid': src['solid'], 'ground': ground}
    img.save(os.path.join(ROOT, tdir, 'tiles.png'), bits=4)
    open(os.path.join(ROOT, tdir, 'metatiles.bin'), 'wb').write(bytes(meta))
    open(os.path.join(ROOT, tdir, 'metatile_attributes.bin'), 'wb').write(bytes(attrs))
    pal = git_bytes(base_ref, DONOR + '/palettes/%02d.pal' % DECO_PAL_SLOT)
    open(os.path.join(ROOT, tdir, 'palettes', '%02d.pal' % DECO_PAL_SLOT), 'wb').write(pal)
    print('%s: %d props, %d free tile slots, %d metatiles' % (name, len(out), len(free_tiles), len(meta) // 16))
    return out


def is_ours(o):
    f = o.get('flag', '')
    return o.get('script') == BAG_SCRIPT and f.startswith('FLAG_0x') and FIRST_FLAG <= int(f[7:], 16) <= LAST_FLAG


def decorate(layout, props, base_ref, next_flag):
    lay_dir = os.path.dirname(layout['blockdata_filepath'])
    raw = git_bytes(base_ref, layout['blockdata_filepath'])
    grid = place.Grid(list(struct.unpack('<%dH' % (len(raw) // 2), raw)), layout['width'])
    beh = behaviors(layout)
    maps = [os.path.join(ROOT, 'data/maps', d, 'map.json') for d in sorted(os.listdir(os.path.join(ROOT, 'data/maps')))]
    maps = [m for m in maps if os.path.exists(m) and json.load(open(m)).get('layout') == layout['id']]
    if not maps:
        return next_flag
    mj = maps[0]
    m = json.load(open(mj))
    m['object_events'] = [o for o in (m.get('object_events') or []) if not is_ours(o)]
    events = [(e['x'], e['y']) for k in ('object_events', 'warp_events', 'coord_events', 'bg_events') for e in (m.get(k) or [])]
    for e in m['object_events']:
        if 0 <= e['x'] < grid.w and 0 <= e['y'] < grid.h:
            grid.set(e['x'], e['y'], grid.mid(e['x'], e['y']), 1)

    def land_parts():
        saved = grid.b[:]
        for i, v in enumerate(grid.b):
            if beh.get(v & 0x3FF, 0) in WATER:
                grid.b[i] = v | (1 << 10)
        n = grid.components()
        grid.b[:] = saved
        return n
    base_all, base_land = grid.components(), land_parts()

    def connected():
        return grid.components() == base_all and land_parts() == base_land

    def free(x, y, ground):
        return (EDGE_DISTANCE <= x < grid.w - EDGE_DISTANCE and EDGE_DISTANCE <= y < grid.h - EDGE_DISTANCE
                and grid.mid(x, y) in GROUNDS[ground] and grid.col(x, y) == 0
                and all(abs(x - ex) + abs(y - ey) > EVENT_DISTANCE for ex, ey in events))

    cells = {g: [(x, y) for y in range(grid.h) for x in range(grid.w) if free(x, y, g)] for g in GROUNDS}
    n_free = sum(len(v) for v in cells.values())
    rng = random.Random(layout['id'])
    placed, done = [], []
    for solid, count in ((True, min(MAX_SOLID, n_free // SOLID_PER_CELLS)), (False, n_free // DECOR_PER_CELLS)):
        names = [k for k, v in props.items() if v['solid'] == solid and cells[v['ground']]]
        n = 0
        for _ in range(count * 40):
            if n >= count or not names:
                break
            name = rng.choice(names)
            info = props[name]
            x, y = rng.choice(cells[info['ground']])
            pc = place.prop_cells(info, x, y)
            if not all(0 <= cx < grid.w and 0 <= cy < grid.h and free(cx, cy, info['ground']) for cx, cy, _ in pc):
                continue
            if any(abs(cx - px) + abs(cy - py) < 5 for cx, cy, _ in pc for px, py in placed):
                continue
            own = {(cx, cy) for cx, cy, _ in pc}
            if solid and not all(0 <= cx + dx < grid.w and 0 <= cy + dy < grid.h and
                                 (grid.col(cx + dx, cy + dy) == 0 or (cx + dx, cy + dy) in own)
                                 for cx, cy, _ in pc for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                continue
            saved = [grid.b[cy * grid.w + cx] for cx, cy, _ in pc]
            place.put(grid, info, x, y)
            if solid and not connected():
                for (cx, cy, _), v in zip(pc, saved):
                    grid.b[cy * grid.w + cx] = v
                continue
            placed += list(own)
            done.append(name.split('@')[0])
            n += 1

    bags = []
    want = min(2, grid.w * grid.h // BAG_CELLS)
    spots = cells[DIRT] + cells[SAND]
    rng.shuffle(spots)
    for x, y in spots:
        if len(bags) >= want or next_flag > LAST_FLAG:
            break
        if not free(x, y, DIRT) and not free(x, y, SAND):
            continue
        if any(abs(x - px) + abs(y - py) < 3 for px, py in placed) or any(abs(x - bx) + abs(y - by) < 10 for bx, by in bags):
            continue
        v = grid.b[y * grid.w + x]
        grid.set(x, y, grid.mid(x, y), 1)
        ok = connected()
        grid.b[y * grid.w + x] = v
        if not ok:
            continue
        bags.append((x, y))
        m['object_events'].append({
            'type': 'object', 'graphics_id': 'OBJ_EVENT_GFX_ITEM_BALL', 'x': x, 'y': y,
            'elevation': (v >> 12) & 0xF, 'movement_type': 'MOVEMENT_TYPE_FACE_DOWN',
            'movement_range_x': 1, 'movement_range_y': 1, 'trainer_type': 'TRAINER_TYPE_NONE',
            'trainer_sight_or_berry_tree_id': '0', 'script': BAG_SCRIPT, 'flag': 'FLAG_0x%03X' % next_flag,
        })
        next_flag += 1
    assert len(m['object_events']) <= 64, mj
    write_json(mj, m)

    out = list(struct.unpack('<%dH' % (len(raw) // 2), raw))
    for cx, cy in placed:
        out[cy * grid.w + cx] = grid.b[cy * grid.w + cx]
    open(os.path.join(ROOT, layout['blockdata_filepath']), 'wb').write(struct.pack('<%dH' % len(out), *out))
    print('%s: %d props (%s), %d bags' % (os.path.basename(lay_dir), len(done), ', '.join(sorted(set(done))), len(bags)))
    return next_flag


def main():
    if os.path.exists(STATE):
        base_ref = json.load(open(STATE))['base_ref']
    else:
        base_ref = subprocess.run(['git', '-C', ROOT, 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()[:10]
    donor_ids = json.load(open(os.path.join(ROOT, 'tools/apocalypse/deco_ids.json')))[DONOR]
    next_flag = FIRST_FLAG
    ids = {}
    for name in TILESETS:
        ids[name] = build_tileset(name, base_ref, donor_ids)
        for l in layouts_using('data/tilesets/secondary/' + name):
            if l.get('layout_version') == 'frlg' and os.path.basename(os.path.dirname(l['blockdata_filepath'])) not in SKIP:
                next_flag = decorate(l, ids[name], base_ref, next_flag)
    print('bags: flags 0x%03X..0x%03X' % (FIRST_FLAG, next_flag - 1))
    with open(STATE, 'w') as f:
        json.dump({'base_ref': base_ref, 'ids': ids}, f, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main()
