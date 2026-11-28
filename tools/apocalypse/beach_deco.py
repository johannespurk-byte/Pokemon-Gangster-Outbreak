#!/usr/bin/env python3
"""Gangster Outbreak: wreckage on the beaches of the sea routes 19, 20 and 21, plus loot bags on Routes 19 and 20.

place.py only knows the dirt and road grounds of the towns, so the sea routes stayed clean. This tool clones
some of the props deco.py drew (barrels, tires, trash, rubble, sandbags, wrecks, a camp; scorch marks and toxic
puddles as flat decor) onto the sand metatile and scatters them over the beaches:
  - only on free sand, away from events, warps and the map edges,
  - a solid prop keeps a free ring around it, and the map must stay connected exactly as before, both
    counting all free cells (land and water) and counting the land alone, so no beach path gets cut off.
Then it puts loot bags (GangLoot_EventScript_Bag, random contents) on Routes 19 and 20 with the same checks.

Re-runnable: tools/apocalypse/beach_deco.json remembers the original tileset size, the changed map cells and
the bags (flags FLAG_0x100..), and the next run restores them first.
Usage: python3 tools/apocalypse/beach_deco.py
"""
import json, os, random, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place  # noqa: E402
from loot import behaviors  # noqa: E402

STATE = os.path.join(ROOT, 'tools/apocalypse/beach_deco.json')
SAND = 277                      # primary sand metatile
NUM_PRIMARY = 640
LAYER_TYPE_COVERED = 1
MAX_SECONDARY_METATILES = 384
MB_SAND = 33
EVENT_DISTANCE = 2
EDGE_DISTANCE = 3
SOLID_PER_SAND = 12             # one solid prop per this many free sand cells
DECOR_PER_SAND = 16
SOLID = ['barrel', 'fire_barrel', 'tires', 'trash_bags', 'rubble_a', 'rubble_b', 'sandbags', 'car_flipped', 'camp']
DECOR = ['burnt_patch', 'toxic_puddle']
FIRST_FLAG = 0x100
BAG_SCRIPT = 'GangLoot_EventScript_Bag'

# layout dir -> (map dir, tileset, loot bags)
ROUTES = {
    'Route19_Frlg': ('Route19_Frlg', 'fuchsia_city_frlg', 1),
    'Route20_Frlg': ('Route20_Frlg', 'cinnabar_island_frlg', 2),
    'Route21_North_Frlg': ('Route21_North_Frlg', 'pallet_town_frlg', 0),
    'Route21_South_Frlg': ('Route21_South_Frlg', 'cinnabar_island_frlg', 0),
}


def water_behaviors():
    """behaviors you can only surf on (shallow water and puddles are walkable)"""
    import re
    names = re.findall(r'^\s*(MB_\w+)', open(os.path.join(ROOT, 'include/constants/metatile_behaviors.h')).read(), re.M)
    return {i for i, n in enumerate(names) if re.search(r'WATER|WATERFALL|DIVE|CURRENT', n)
            and not re.search(r'SHALLOW|PUDDLE|CYCLING|SOOTOPOLIS', n)}


WATER = water_behaviors()


def ts_path(t, f):
    return os.path.join(ROOT, 'data/tilesets/secondary', t, f)


def restore(state):
    for t, info in state.get('tilesets', {}).items():
        for f, size in (('metatiles.bin', 16), ('metatile_attributes.bin', 4)):
            p = ts_path(t, f)
            data = open(p, 'rb').read()
            open(p, 'wb').write(data[:info['base'] * size])
    for layout, cells in state.get('maps', {}).items():
        p = os.path.join(ROOT, 'data/layouts', layout, 'map.bin')
        data = bytearray(open(p, 'rb').read())
        for i, v in cells:
            struct.pack_into('<H', data, i * 2, v)
        open(p, 'wb').write(bytes(data))
    for map_dir in state.get('bags', {}):
        p = os.path.join(ROOT, 'data/maps', map_dir, 'map.json')
        m = json.load(open(p))
        m['object_events'] = [o for o in m['object_events'] if not is_ours(o)]
        write_json(p, m)


def is_ours(o):
    return o.get('script') == BAG_SCRIPT and o.get('flag', '').startswith('FLAG_0x1')


def write_json(p, m):
    with open(p, 'w') as f:
        json.dump(m, f, indent=2, ensure_ascii=False)
        f.write('\n')


def clone_props(tileset, all_ids):
    """sand copies of the props -> {name: {'metatiles', 'cols', 'solid'}}"""
    prim = open(os.path.join(ROOT, 'data/tilesets/primary/general_frlg/metatiles.bin'), 'rb').read()
    sand_bottom = struct.unpack_from('<4H', prim, SAND * 16)
    meta = bytearray(open(ts_path(tileset, 'metatiles.bin'), 'rb').read())
    attrs = bytearray(open(ts_path(tileset, 'metatile_attributes.bin'), 'rb').read())
    ids = all_ids['data/tilesets/secondary/' + tileset]
    out = {}
    for base in SOLID + DECOR:
        src = next((v for k, v in sorted(ids.items()) if k.split('@')[0] == base and 'source' not in v), None)
        if src is None or len(meta) // 16 + len(src['metatiles']) > MAX_SECONDARY_METATILES:
            continue
        mids = []
        for mid in src['metatiles']:
            top = struct.unpack_from('<4H', meta, (mid - NUM_PRIMARY) * 16 + 8)
            mids.append(NUM_PRIMARY + len(meta) // 16)
            meta += struct.pack('<8H', *sand_bottom, *top)
            attrs += struct.pack('<I', LAYER_TYPE_COVERED << 29)
        out[base] = {'metatiles': mids, 'cols': src['cols'], 'solid': src['solid']}
    open(ts_path(tileset, 'metatiles.bin'), 'wb').write(bytes(meta))
    open(ts_path(tileset, 'metatile_attributes.bin'), 'wb').write(bytes(attrs))
    return out


def land_components(grid, beh):
    """connected areas of free land cells (water does not connect)"""
    saved = grid.b[:]
    for i, v in enumerate(grid.b):
        if beh.get(v & 0x3FF, 0) in WATER:
            grid.b[i] = v | (1 << 10)
    n = grid.components()
    grid.b[:] = saved
    return n


def main():
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    restore(state)
    all_ids = json.load(open(os.path.join(ROOT, 'tools/apocalypse/deco_ids.json')))
    layouts = {os.path.basename(os.path.dirname(l['blockdata_filepath'])): l
               for l in json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'] if l}
    new_state = {'tilesets': {}, 'maps': {}, 'bags': {}}
    props = {}
    for _, tileset, _ in ROUTES.values():
        if tileset not in props:
            base = os.path.getsize(ts_path(tileset, 'metatiles.bin')) // 16
            props[tileset] = clone_props(tileset, all_ids)
            new_state['tilesets'][tileset] = {'base': base}
            print('%s: %d sand props, %d metatiles' % (tileset, len(props[tileset]),
                  os.path.getsize(ts_path(tileset, 'metatiles.bin')) // 16))

    next_flag = FIRST_FLAG
    for layout, (map_dir, tileset, n_bags) in ROUTES.items():
        l = layouts[layout]
        p = os.path.join(ROOT, 'data/layouts', layout, 'map.bin')
        raw = open(p, 'rb').read()
        orig = list(struct.unpack('<%dH' % (len(raw) // 2), raw))
        grid = place.Grid(orig[:], l['width'])
        beh = behaviors(l)
        mj = os.path.join(ROOT, 'data/maps', map_dir, 'map.json')
        m = json.load(open(mj))
        events = [(e['x'], e['y']) for k in ('object_events', 'warp_events', 'coord_events', 'bg_events')
                  for e in (m.get(k) or [])]
        for e in m.get('object_events') or []:   # people block their cell
            if 0 <= e['x'] < grid.w and 0 <= e['y'] < grid.h:
                grid.set(e['x'], e['y'], grid.mid(e['x'], e['y']), 1)
        base_all, base_land = grid.components(), land_components(grid, beh)

        def free_sand(x, y):
            return (EDGE_DISTANCE <= x < grid.w - EDGE_DISTANCE and EDGE_DISTANCE <= y < grid.h - EDGE_DISTANCE
                    and grid.mid(x, y) == SAND and grid.col(x, y) == 0
                    and all(abs(x - ex) + abs(y - ey) > EVENT_DISTANCE for ex, ey in events))

        def still_connected():
            return grid.components() == base_all and land_components(grid, beh) == base_land

        sand = [(x, y) for y in range(grid.h) for x in range(grid.w) if free_sand(x, y)]
        rng = random.Random(layout)
        placed = []
        avail = props[tileset]
        for names, count, solid in (([n for n in SOLID if n in avail], max(1, len(sand) // SOLID_PER_SAND), True),
                                    ([n for n in DECOR if n in avail], len(sand) // DECOR_PER_SAND, False)):
            done = 0
            for _ in range(3000):
                if done >= count or not names:
                    break
                name = rng.choice(names)
                info = avail[name]
                x, y = rng.choice(sand)
                cells = place.prop_cells(info, x, y)
                if not all(0 <= cx < grid.w and 0 <= cy < grid.h and free_sand(cx, cy) for cx, cy, _ in cells):
                    continue
                if any(abs(cx - px) + abs(cy - py) < 4 for cx, cy, _ in cells for px, py in placed):
                    continue
                if solid:
                    own = {(cx, cy) for cx, cy, _ in cells}
                    ring = [(cx + dx, cy + dy) for cx, cy, _ in cells for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
                    if not all(0 <= rx < grid.w and 0 <= ry < grid.h and (grid.col(rx, ry) == 0 or (rx, ry) in own)
                               for rx, ry in ring):
                        continue
                saved = [grid.b[cy * grid.w + cx] for cx, cy, _ in cells]
                place.put(grid, info, x, y)
                if solid and not still_connected():
                    for (cx, cy, _), v in zip(cells, saved):
                        grid.b[cy * grid.w + cx] = v
                    continue
                placed += [(cx, cy) for cx, cy, _ in cells]
                done += 1
            print('%s: %d %s props' % (layout, done, 'solid' if solid else 'decor'))

        # loot bags on the remaining free sand
        bags = []
        rng.shuffle(sand)
        for x, y in sand:
            if len(bags) >= n_bags:
                break
            if not free_sand(x, y) or any(abs(x - px) + abs(y - py) < 3 for px, py in placed) or \
                    any(abs(x - bx) + abs(y - by) < 8 for bx, by in bags):
                continue
            v = grid.b[y * grid.w + x]
            grid.set(x, y, grid.mid(x, y), 1)
            ok = still_connected()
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
        if bags:
            assert len(m['object_events']) <= 64, mj
            write_json(mj, m)
            new_state['bags'][map_dir] = bags
        print('%s: %d bags' % (layout, len(bags)))

        # object cells were only blocked for the checks: write the props, keep the people's cells as they were
        out = orig[:]
        for x, y in placed:
            out[y * grid.w + x] = grid.b[y * grid.w + x]
        open(p, 'wb').write(struct.pack('<%dH' % len(out), *out))
        new_state['maps'][layout] = [[i, orig[i]] for i in range(len(out)) if out[i] != orig[i]]

    with open(STATE, 'w') as f:
        json.dump(new_state, f, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main()
