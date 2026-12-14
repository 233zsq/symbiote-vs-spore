"""Build the manual-only 1.20.1 challenge sites. No world or seed input."""
from __future__ import annotations

import argparse
import gzip
import math
from pathlib import Path
import struct

TARGET = Path(__file__).resolve().parents[1] / 'config/openloader/data/svs/data/svs/structures/arenas'


# The structure format uses a small subset of NBT: int, string, list and compound.
def string(s):
    raw = s.encode('ascii')
    return struct.pack('>H', len(raw)) + raw


def encode(value):
    if isinstance(value, int):
        return 3, struct.pack('>i', value)
    if isinstance(value, str):
        return 8, string(value)
    if isinstance(value, dict):
        data = bytearray()
        for name, item in value.items():
            tag, payload = encode(item)
            data.extend(bytes([tag]) + string(name) + payload)
        return 10, bytes(data) + b'\x00'
    if isinstance(value, list):
        items = [encode(v) for v in value]
        tag = items[0][0] if items else 10
        if any(t != tag for t, _ in items):
            raise TypeError('Heterogeneous NBT list')
        return 9, struct.pack('>Bi', tag, len(items)) + b''.join(b for _, b in items)
    raise TypeError(type(value))


class Site:
    def __init__(self):
        self.blocks = {}

    def set(self, x, y, z, block):
        # Work in local coordinates: the central pad is at (0, 2, 0).
        if not (-22 <= x <= 22 and -22 <= z <= 22 and 0 <= y < 18):
            raise ValueError((x, y, z, block))
        self.blocks[x+22, y, z+22] = block

    def column(self, x, z, lo, hi, block):
        for y in range(lo, hi+1):
            self.set(x, y, z, block)

    def floor(self, x, z, foundation, tile):
        self.column(x, z, 0, 1, foundation)
        self.set(x, 2, z, tile)

    def finish(self):
        self.set(0, 2, 12, 'lodestone')
        palette, indices, blocks = [], {}, []
        for pos, state in sorted(self.blocks.items(), key=lambda item: item[0][::-1]):
            if state not in indices:
                indices[state] = len(palette)
                block, _, axis = state.partition('/')
                entry = {'Name': 'minecraft:' + block}
                if block.endswith('_leaves'):
                    entry['Properties'] = {'persistent': 'true'}
                elif axis:
                    entry['Properties'] = {'axis': axis}
                palette.append(entry)
            blocks.append({'pos': list(pos), 'state': indices[state]})
        root = {'DataVersion': 3465, 'size': [45, 18, 45], 'palette': palette, 'blocks': blocks, 'entities': []}
        return b'\x0a\x00\x00' + encode(root)[1]


def rhyza(site):
    """An old caravan track, split cart canopy, timber bridge and three claw marks."""
    for x in range(-22, 23):
        for z in range(-22, 23):
            r = math.hypot(x, z)
            if r > 23 and abs(x)+abs(z) > 31:
                continue
            seed = (x*31 + z*17 + x*z*3) % 23
            tile = 'grass_block' if seed > 6 else 'moss_block'
            if r <= 12 + seed % 3:
                tile = ('coarse_dirt', 'brown_terracotta', 'coarse_dirt', 'rooted_dirt')[seed % 4]
            if abs(x-round(math.sin(z/5))) <= 3:
                tile = 'cobblestone' if seed < 5 else 'stone_bricks'
            if abs(x) < 6 and abs(z) >= 17:
                tile = 'stripped_spruce_log/x' if z % 4 == 0 else 'spruce_planks'
            # Three parallel cuts in the old road, tapering toward the north.
            if -5 <= z <= 5 and x + z//2 in (-3, 0, 3) and abs(x) + abs(z) < 10:
                tile = 'orange_terracotta' if z % 3 else 'ochre_froglight'
            if abs(x) == 2 and z in (11, 13):
                tile = 'chiseled_stone_bricks'
            site.floor(x, z, 'stone', tile)
            if 18.5 <= r <= 19.5 and abs(x) > 5:
                site.column(x, z, 3, 3 + seed % 2, 'mossy_cobblestone' if seed % 3 else 'andesite')
    for side in (-1, 1):
        for z in (-20, -14, 15, 21):
            x = side * 5
            site.column(x, z, 3, 5, 'spruce_log')
            site.set(x, 6, z, 'lantern')
        for z in (-18, -17, 18, 19):
            site.set(side*5, 3, z, 'spruce_planks')
        for x, z, h in ((8, -19, 15), (14, -14, 12), (19, -9, 16), (19, 4, 13),
                        (16, 12, 14), (11, 17, 11), (8, 20, 13)):
            h += side
            x *= side
            site.column(x, z, 3, h-1, 'spruce_log')
            for y in range(h-7, h+1):
                radius = min(3, (h-y+1)//2) - (1 if (h-y) in (2, 4, 6) else 0)
                for dx in range(-radius, radius+1):
                    for dz in range(-radius, radius+1):
                        if abs(x+dx)>22 or abs(z+dz)>22 or (not dx and not dz and y<h):
                            continue
                        if abs(dx)+abs(dz) <= radius+radius//2:
                            site.set(x+dx, y, z+dz, 'spruce_leaves')
    # The abandoned cart is off the fighting floor, with no loot or containers.
    for x in range(-18, -13):
        for z in range(-5, 3):
            site.set(x, 4, z, 'oak_planks')
            if x in (-18, -14):
                site.set(x, 5, z, 'dark_oak_planks')
                if z in (-4, 1):
                    site.column(x, z, 3, 4, 'dark_oak_log/x')
                    site.column(x, z, 6, 7, 'oak_log')
            if z != 0 or x < -15:
                site.set(x, 7 + (1 if -18 < x < -14 else 0), z, 'red_wool' if z % 3 == 0 else 'white_wool')
            if x in (-17, -15) and z in (-4, 1):
                site.set(x, 7, z, 'oak_planks')
    for x in (-17, -15):
        for z in range(3, 6):
            site.set(x, 4, z, 'stripped_spruce_log/z')


def duneshockler(site):
    """Dry seabed, a glazed lightning scar, half-buried ribs and split sandstone mesas."""
    for z in range(-22, 23):
        for x in range(-22, 23):
            r = math.hypot(x, z)
            seed = (x*17 + z*7 + 3*x*z) % 13
            if abs(x) + abs(z) > 33 + seed % 2:
                continue
            tile = 'smooth_sandstone' if seed > 2 else 'sandstone'
            # Wind ripples at the edge and two guide stripes in the southern approach.
            if r > 12 and (x + z//3 + round(math.sin(z/4)*3)) % 7 < 3:
                tile = 'cut_sandstone'
            if 9.5 <= r < 10.5 or (abs(x) == 3 and z >= 10):
                tile = 'smooth_red_sandstone'
            if 11.8 <= r < 12.8 and (x-z) % 4:
                tile = 'orange_terracotta'
            if abs(x) == 2 and z in (12, 17, 21):
                tile = 'ochre_froglight'
            # A broad broken zigzag with a bright core, inlaid flush in the fighting floor.
            if -9 <= z <= 9:
                axis = (2-z if z < 0 else -2-z) // 2
                if -1 <= z <= 1:
                    axis = 0
                if abs(x-axis) <= (3 if abs(z) < 2 else 2 if abs(z) < 6 else 1):
                    tile = 'cyan_terracotta'
                    if x == axis or (z == 0 and abs(x) <= 2):
                        tile = 'sea_lantern' if z % 3 == 0 else 'light_blue_concrete'
            site.floor(x, z, 'sandstone', tile)
            if r > 18 and abs(x) > 5:
                height = min(5, int(r-17) // 2 + seed % 2)
                site.column(x, z, 3, 2+height, 'red_sandstone' if x < 0 else 'sandstone')
    # The exposed spine runs along the eastern side. Each rib curls inwards but leaves
    # the whole central floor and vertical space for the eight-block-tall mob unobstructed.
    for z in range(-13, 14):
        site.column(19, z, 3, 4, 'cut_sandstone')
        site.set(19, 5, z, 'calcite')
    for z, height in ((-12, 8), (-8, 11), (-4, 13), (0, 14), (4, 12), (8, 10), (12, 7)):
        site.column(19, z, 5, height-3, 'calcite')
        for offset in range(1, 6):
            y = height - (max(0, 4-offset) + 1)//2
            site.column(19-offset, z, y-1, y, 'calcite')
    # Layered, eroded columns and short spurs around the north and west rim.
    for cx, cz, width, top in ((-17,-9,3,12), (-19,-3,2,8), (-18,3,3,16),
                               (-16,10,2,10), (-11,-17,3,9), (-5,-18,3,16),
                               (3,-19,2,12), (9,-18,2,8)):
        for dx in range(-width, width+1):
            for dz in range(-width, width+1):
                x, z = cx+dx, cz+dz
                if abs(x) + abs(z) > 33 or math.hypot(x, z) < 14:
                    continue
                edge = abs(dx)+abs(dz)
                if edge > width+1:
                    continue
                height = top - max(0, edge-1)*2 - (dx*5+dz*7) % 3
                for y in range(3, height+1):
                    stone = ('terracotta', 'orange_terracotta', 'red_sandstone', 'smooth_red_sandstone',
                             'yellow_terracotta', 'red_sandstone')[y % 6]
                    site.set(x, y, z, 'cut_red_sandstone' if y == height else stone)
    for side in (-1, 1):
        for dx, z, h in ((5, 18, 7), (11, 14, 6), (13, -11, 8)):
            x = side*dx
            site.column(x, z, 3, h-1, 'chiseled_sandstone')
            site.set(x, h, z, 'cyan_terracotta')
            site.set(x, h+1, z, 'sea_lantern')
            site.set(x, h+2, z, 'cut_sandstone')


def cornelia(site):
    """A ship caught in floes. Compass rose in the deck, two torn sails and an aft gallery."""
    for z in range(-21, 23):
        half = 18 - round((abs(z) / 22) ** 2 * (15 if z > 0 else 9))
        for x in range(-half, half+1):
            a, b = abs(x), abs(z)
            r = math.hypot(x, z)
            plank = 'spruce_planks' if a % 4 else 'stripped_spruce_log/z'
            if a >= half-1 or z <= -19 or b in (10, 18):
                plank = 'dark_oak_planks'
            if a == half-2 or 7.5 < r < 8.5:
                plank = 'stripped_dark_oak_log/z'
            if max(a, b) + 4*min(a, b) <= 7 or a == b and a <= 4:
                plank = 'smooth_quartz' if x < 0 or (not x and z < 0) else 'dark_prismarine'
            if (a, b) in [(0, 0), (8, 0), (0, 8), (2, 12)] or (a == half-2 and z % 5 == 0):
                plank = 'sea_lantern'
            site.floor(x, z, 'dark_oak_planks', plank)
            if a == half:
                site.set(x, 3, z, 'dark_oak_log')
                if z % 4 == 0:
                    site.set(x, 4, z, 'stripped_spruce_log')
                    site.set(x, 5, z, 'soul_lantern')
        if -16 <= z <= 15:
            for side in (-1, 1):
                for dx in range(half+1, min(23, half+3+(z*z+5*z+side) % 4)):
                    height = 1 + (dx*3+z*7+side) % 3
                    if (z+side*3) % 11 < 3:
                        height += (3 - (z+side*3) % 11) * 2
                    site.column(side*dx, z, 0, height, 'packed_ice')
                    site.set(side*dx, height+1, z, 'snow_block')
    for side in (-1, 1):
        # Curving sails on the gunwales, with missing trailing pieces at the hem.
        x = side * 16
        site.column(x, 0, 3, 16, 'dark_oak_log')
        site.set(x, 17, 0, 'soul_lantern')
        for z in range(-8, 9):
            site.set(x, 14, z, 'spruce_log/z')
            if abs(z) > 7:
                site.set(x, 3, z, 'dark_oak_log')
                site.column(x, z, 5, 13, 'chain')
                site.set(x, 4, z, 'soul_lantern')
                continue
            for y in range(6+(z*side+13)**2 % 5, 14):
                sail = 'cyan_wool' if abs(z) == 6 or y == 11 else 'white_wool'
                if abs(z) + abs(y-10) <= 2:
                    sail = 'blue_wool'
                site.set(x+side*round((14-y)*(y-5)/10), y, z, sail)
                if y in (7, 12):
                    site.set(x+side*2, y, z, sail)
        for z in range(11, 14):
            site.set(side*2, 2, z, 'sea_lantern' if z == 12 else 'dark_prismarine')
    for x in range(-10, 11):
        a = abs(x)
        height = 9-min(3, a//3)
        if a <= 9:
            pillar = x % 3 == 0
            site.column(x, -19, 3, height-1, 'spruce_log' if pillar else 'light_blue_stained_glass')
            site.set(x, 3, -19, 'dark_oak_planks')
            if not pillar:
                site.set(x, 5, -20, 'sea_lantern')
        for z in range(-21, -16):
            site.set(x, height, z, 'dark_prismarine' if z < -17 else 'spruce_planks')
    for z in (-16, 17):
        for x in (-4, 4):
            site.column(x, z, 3, 4, 'dark_oak_log')
            site.set(x, 5, z, 'lantern')


def melkor(site):
    """Fractured dial, two hands, twelve piers and incomplete overhead copper rings."""
    for z in range(-21, 23):
        for x in range(-21, 22):
            r = math.hypot(x, z)
            if r > 21 and not (z > 0 and abs(x) <= 4):
                continue
            angle = math.atan2(x, -z) * 6/math.pi
            delta = abs(angle - round(angle))
            tile = 'polished_deepslate' if (abs(x)+abs(z)) % 3 else 'deepslate_bricks'
            if any(abs(r-radius) < 0.5 for radius in (3, 10, 15, 19)):
                tile = 'waxed_cut_copper'
            if 10 <= r <= 14 and delta*r < (2 if round(angle) % 3 == 0 else 1):
                tile = 'smooth_sandstone' if r < 14 else 'ochre_froglight'
            if abs(x-2*z) <= 1 and x <= 0 and r < 10 or x == -z and x >= 0 and r < 8:
                tile = 'waxed_weathered_cut_copper'
            if r < 1.5:
                tile = 'ochre_froglight' if not (x or z) else 'chiseled_polished_blackstone'
            if r > 4 and (x == z//2 + (z+2)//5 + (z*z+1)%3 or z == -x//3-7+(x*x)%4 and x > 3):
                tile = 'shroomlight' if (z-x) % 4 == 1 else 'orange_terracotta'
            if abs(x) == 3 and z >= 16:
                tile = 'waxed_cut_copper'
            site.floor(x, z, 'deepslate', tile)
            if 20 <= r <= 21 and (z < 0 or abs(x) > 4):
                site.set(x, 3, z, 'deepslate_tiles')
            if 17.2 <= r <= 18.8 and (round(angle*2) % 7 not in (0, 1)) and (z < 0 or abs(x) > 5):
                site.set(x, 12, z, 'waxed_weathered_cut_copper')
                if delta < .1:
                    site.set(x, 11, z, 'ochre_froglight')
    for hour in range(1, 13):
        if hour == 6:
            continue
        theta = hour * math.pi / 6
        x, z = round(18*math.sin(theta)), -round(18*math.cos(theta))
        height = (13, 9, 12, 15, 8, 12, 0, 8, 14, 15, 9, 12)[hour % 12]
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                site.column(x+dx, z+dz, 3, 4, 'chiseled_deepslate')
                site.set(x+dx, height, z+dz, 'waxed_cut_copper')
                if not dx or not dz:
                    site.column(x+dx, z+dz, 5, height-1, 'polished_basalt')
                    site.set(x+dx, height-1, z+dz, 'ochre_froglight')
        site.set(x, height+1, z, 'chiseled_polished_blackstone')
        site.set(x, height+2, z, 'lantern')
    for x in (-4, 4):
        site.column(x, 20, 3, 5, 'deepslate_bricks')
        site.set(x, 6, 20, 'ochre_froglight')


def nightlord(site):
    """Octagonal courtyard with flanking pointed arches, a silver moon and a raised throne."""
    for z in range(-22, 23):
        for x in range(-22, 23):
            a, b = abs(x), abs(z)
            if a+b > 34:
                continue
            tile = 'polished_blackstone_bricks' if (x//3 + z//3) % 2 else 'polished_blackstone'
            if a <= 3 and z >= -16:
                tile = 'purple_terracotta' if a < 3 else 'chiseled_polished_blackstone'
            if a+b in (7, 14) or (a == 4 and b >= 8):
                tile = 'smooth_basalt'
            if a+b <= 6 and ((x+1)**2+z*z <= 25 < (x-1)**2 + (z+1)**2):
                tile = 'smooth_quartz'
            if (a, b) in [(4, 12), (4, 18), (4, 6), (0, 0), (13, 0), (7, 7)]:
                tile = 'pearlescent_froglight'
            site.floor(x, z, 'blackstone', tile)
            if (a+b == 34 or max(a, b) == 22) and (z < 0 or a > 3):
                site.column(x, z, 3, 4, 'polished_blackstone_bricks')
                if (x+2*z) % 3 == 0:
                    site.set(x, 5, z, 'chiseled_polished_blackstone')
    for side in (-1, 1):
        for z in range(-14, 15, 7):
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    x = side * (17+dx)
                    site.column(x, z+dz, 3, 5, 'chiseled_polished_blackstone')
                    if not dx or not dz:
                        site.column(x, z+dz, 6, 13, 'polished_basalt')
                    site.set(x, 14, z+dz, 'deepslate_tiles')
            site.column(side*17, z, 15, 16, 'polished_blackstone_bricks')
            site.set(side*17, 17, z, 'soul_lantern')
            site.column(side*16, z, 6, 9, 'crying_obsidian')
            site.set(side*15, 3, z, 'chiseled_polished_blackstone')
            site.set(side*15, 4, z, 'soul_lantern')
            if z == 14:
                continue
            for offset in range(1, 7):
                h = 8 + min(offset, 7-offset)
                site.column(side*17, z+offset, h, 13, 'deepslate_tiles')
                site.set(side*16, h, z+offset, 'polished_blackstone_bricks')
                site.set(side*17, h+1, z+offset, 'purple_stained_glass')
        for dx in (5, 9):
            height = 14 if dx == 5 else 11
            site.column(side*dx, -19, 3, height, 'polished_basalt')
            site.set(side*dx, height+1, -19, 'pearlescent_froglight')
            site.set(side*dx, height+2, -19, 'chiseled_polished_blackstone')
        for x in (5, 10):
            site.column(side*x, 19, 3, 6, 'polished_blackstone_bricks')
            site.set(side*x, 7, 19, 'soul_lantern')
    for x in range(-8, 9):
        for y in range(3, 16-abs(x)//2):
            radius = math.hypot(x, y-10)
            window = 'polished_blackstone_bricks'
            if radius < 4.5:
                window = 'purple_stained_glass'
                if radius < 4 and math.hypot(x-1.7, y-11) >= 3.5:
                    window = 'pearlescent_froglight'
                site.set(x, y, -21, 'blue_terracotta')
            elif radius < 5.6:
                window = 'chiseled_polished_blackstone'
            site.set(x, y, -20, window)
    for step in range(3):
        for x in range(-6+step, 7-step):
            for z in range(-19, -14-step):
                site.set(x, step+3, z, 'deepslate_tiles')
    for x in range(-2, 3):
        site.column(x, -19, 6, 10-abs(x), 'crying_obsidian')
        site.set(x, 6, -18, 'polished_blackstone')
        if abs(x) == 2:
            site.set(x, 7, -18, 'pearlescent_froglight')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare the decompressed structures without writing')
    args = parser.parse_args()
    for build in (rhyza, duneshockler, cornelia, melkor, nightlord):
        site = Site()
        build(site)
        data = site.finish()
        path = TARGET / (build.__name__ + '.nbt')
        if args.check:
            if not path.is_file() or gzip.decompress(path.read_bytes()) != data:
                raise SystemExit(f'Missing or out of date: {path}')
        else:
            TARGET.mkdir(parents=True, exist_ok=True)
            path.write_bytes(gzip.compress(data, compresslevel=9, mtime=0))
        print(f'{path.name}  {len(site.blocks)} blocks  {path.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
