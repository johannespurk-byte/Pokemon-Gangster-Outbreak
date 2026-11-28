#!/usr/bin/env python3
"""Gangster Outbreak: make a BPS patch from an original Pokémon FireRed ROM to the hack.

The patch only holds the differences, so it can be shared without the ROM. Players apply it to their own
FireRed (USA) 1.0 ROM, e.g. with Rom Patcher JS (https://www.marcrobledo.com/RomPatcher.js/) or Flips.

Usage:
  python3 tools/make_patch.py ORIGINAL.gba [HACK.gba] [OUT.bps]
      HACK defaults to pokefirered.gba, OUT to "Pokemon Gangster Outbreak.bps"
  python3 tools/make_patch.py --apply ORIGINAL.gba PATCH.bps OUT.gba     (check a patch)

Pure Python, no extra programs needed. The original ROM is only read, never changed.
"""
import os, sys, zlib

FIRERED_USA_10_CRC = 0xDD88761C
FIRERED_USA_11_CRC = 0x84EE4776
KEY = 32          # bytes per match key
STRIDE = 8        # the source is indexed every STRIDE bytes (GBA data is 4-byte aligned, the scan steps by 4)
MIN_MATCH = 32
MIN_RUN = 32


def varint(n):
    out = bytearray()
    while True:
        x = n & 0x7F
        n >>= 7
        if n == 0:
            out.append(0x80 | x)
            return out
        out.append(x)
        n -= 1


def signed(n):
    return varint((abs(n) << 1) | (1 if n < 0 else 0))


def create(src, tgt):
    out = bytearray(b'BPS1')
    out += varint(len(src)) + varint(len(tgt)) + varint(0)
    index = {}
    for s in range(0, len(src) - KEY + 1, STRIDE):
        index.setdefault(src[s:s + KEY], s)
    state = {'lit': 0, 'src_rel': 0, 'tgt_rel': 0}
    n = len(tgt)

    def flush(upto):
        if upto > state['lit']:
            out.extend(varint(((upto - state['lit']) - 1) << 2 | 1))
            out.extend(tgt[state['lit']:upto])
        state['lit'] = upto

    def match_len(a, ap, b, bp, limit):
        """length of the common run a[ap:] / b[bp:], at most limit"""
        step, length = 4096, 0
        while length < limit:
            k = min(step, limit - length)
            if a[ap + length:ap + length + k] == b[bp + length:bp + length + k]:
                length += k
            elif k > 1:
                step = max(1, k // 8)
            else:
                break
        return length

    p = 0
    while p < n:
        best = None
        # 1. same place in the source (unchanged data)
        if p < len(src) and tgt[p:p + MIN_MATCH] == src[p:p + MIN_MATCH]:
            best = ('read', p, match_len(src, p, tgt, p, min(len(src), n) - p))
        # 2. a run of one byte (padding)
        elif p + MIN_RUN <= n and tgt[p:p + MIN_RUN] == tgt[p:p + 1] * MIN_RUN:
            length = MIN_RUN
            b = tgt[p:p + 1]
            chunk = b * 4096
            while p + length < n:
                k = min(4096, n - p - length)
                if tgt[p + length:p + length + k] == chunk[:k]:
                    length += k
                else:
                    while p + length < n and tgt[p + length] == b[0]:
                        length += 1
                    break
            best = ('run', p, length)
        # 3. the same data somewhere else in the source
        else:
            s = index.get(tgt[p:p + KEY])
            if s is not None:
                best = ('copy', s, KEY + match_len(src, s + KEY, tgt, p + KEY, min(len(src) - s, n - p) - KEY))
        if best is None:
            p += 4 if p % 4 == 0 else 4 - p % 4
            p = min(p, n)
            continue
        kind, s, length = best
        # grow the match backwards over pending literals
        if kind in ('read', 'copy'):
            back = 0
            while back < p - state['lit'] and s - back > 0 and src[s - back - 1] == tgt[p - back - 1]:
                back += 1
            p, s, length = p - back, s - back, length + back
        flush(p)
        if kind == 'read':
            out.extend(varint((length - 1) << 2 | 0))
        elif kind == 'copy':
            out.extend(varint((length - 1) << 2 | 2))
            out.extend(signed(s - state['src_rel']))
            state['src_rel'] = s + length
        else:   # one literal byte, then copy it forwards from itself
            out.extend(varint(0 << 2 | 1))
            out.append(tgt[p])
            if length > 1:
                out.extend(varint((length - 2) << 2 | 3))
                out.extend(signed(p - state['tgt_rel']))
                state['tgt_rel'] = p + length - 1
        p += length
        state['lit'] = p
    flush(n)
    out += zlib.crc32(src).to_bytes(4, 'little') + zlib.crc32(tgt).to_bytes(4, 'little')
    out += zlib.crc32(out).to_bytes(4, 'little')
    return bytes(out)


def apply(src, patch):
    assert patch[:4] == b'BPS1', 'not a BPS patch'
    pos = 4

    def num():
        nonlocal pos
        data, shift = 0, 1
        while True:
            x = patch[pos]
            pos += 1
            data += (x & 0x7F) * shift
            if x & 0x80:
                return data
            shift <<= 7
            data += shift

    src_size, tgt_size, meta = num(), num(), num()
    pos += meta
    assert len(src) == src_size, 'the original ROM has the wrong size'
    assert zlib.crc32(src) == int.from_bytes(patch[-12:-8], 'little'), 'this patch is for another ROM'
    out = bytearray(tgt_size)
    o, src_rel, tgt_rel = 0, 0, 0
    end = len(patch) - 12
    while pos < end:
        d = num()
        action, length = d & 3, (d >> 2) + 1
        if action == 0:
            out[o:o + length] = src[o:o + length]
        elif action == 1:
            out[o:o + length] = patch[pos:pos + length]
            pos += length
        else:
            off = num()
            off = -(off >> 1) if off & 1 else off >> 1
            if action == 2:
                src_rel += off
                out[o:o + length] = src[src_rel:src_rel + length]
                src_rel += length
            else:
                tgt_rel += off
                for i in range(length):   # may overlap itself (runs)
                    out[o + i] = out[tgt_rel + i]
                tgt_rel += length
        o += length
    assert zlib.crc32(out) == int.from_bytes(patch[-8:-4], 'little'), 'result is broken'
    return bytes(out)


def main(argv):
    if argv[:1] == ['--apply'] and len(argv) == 4:
        src, patch = open(argv[1], 'rb').read(), open(argv[2], 'rb').read()
        open(argv[3], 'wb').write(apply(src, patch))
        print('patched ->', argv[3])
        return
    if not 1 <= len(argv) <= 3:
        print(__doc__)
        sys.exit(1)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    orig_path = argv[0]
    hack_path = argv[1] if len(argv) > 1 else os.path.join(root, 'pokefirered.gba')
    out_path = argv[2] if len(argv) > 2 else os.path.join(root, 'Pokemon Gangster Outbreak.bps')
    src, tgt = open(orig_path, 'rb').read(), open(hack_path, 'rb').read()
    crc = zlib.crc32(src)
    if crc == FIRERED_USA_11_CRC:
        print('Warning: this is FireRed (USA) 1.1; the usual base for patches is 1.0.')
    elif crc != FIRERED_USA_10_CRC:
        print('Warning: %s is not an unmodified Pokémon FireRed (USA) 1.0 ROM (CRC32 %08X, expected %08X).'
              % (orig_path, crc, FIRERED_USA_10_CRC))
    patch = create(src, tgt)
    assert apply(src, patch) == tgt, 'self-check failed'
    open(out_path, 'wb').write(patch)
    print('%s: %.1f MB (checked: applying it gives the hack again)' % (out_path, len(patch) / 1e6))


if __name__ == '__main__':
    main(sys.argv[1:])
