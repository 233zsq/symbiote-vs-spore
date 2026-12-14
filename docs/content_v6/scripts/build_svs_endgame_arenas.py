"""Build 45x18x45 manual-only endgame arena NBT templates: slu_arena and m25_hivemind."""
from __future__ import annotations

import argparse
import gzip
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from build_svs_arenas import Site  # noqa: E402

TARGET = ROOT / "docs" / "content_v6" / "structures" / "arenas"


def slu_arena(site: Site) -> None:
    """Ancient Soul Arena: weathered stone-and-deepslate dueling amphitheater with 8 ruined arches."""
    for z in range(-22, 23):
        for x in range(-22, 23):
            r = math.hypot(x, z)
            if r > 22.8 and abs(x) + abs(z) > 31:
                continue
            seed = (x * 19 + z * 23 + x * z * 5) % 17
            tile = "polished_deepslate" if (x + z) % 2 == 0 else "deepslate_bricks"
            if 13.5 <= r <= 18.0:
                tile = "stone_bricks" if seed > 4 else "cracked_stone_bricks"
            elif r > 18.0:
                tile = "cobblestone" if seed % 3 else "mossy_stone_bricks"
            if abs(r - 7.0) < 0.7 or abs(r - 13.0) < 0.65:
                tile = "chiseled_deepslate"
            if abs(x) <= 2 and z >= 10:
                tile = "polished_andesite" if abs(x) < 2 else "chiseled_stone_bricks"
            if (abs(x), abs(z)) in [(0, 0), (7, 0), (0, 7), (5, 5), (2, 12), (2, 17)]:
                tile = "sea_lantern" if abs(z) >= 10 else "pearlescent_froglight"
            site.floor(x, z, "deepslate", tile)
            if r > 19.2 and (z < 0 or abs(x) > 4):
                site.column(x, z, 3, 4, "stone_bricks" if seed % 2 else "mossy_stone_bricks")

    # 8 ruined Gothic arches evenly spaced around r=17 (skipping south entrance corridor at angle ~pi/2)
    for k in range(8):
        theta = k * math.pi / 4.0
        if abs(math.sin(theta) - 1.0) < 0.05 and math.cos(theta) < 0.2:
            continue
        ax = round(17.0 * math.cos(theta))
        az = round(17.0 * math.sin(theta))
        if az >= 14 and abs(ax) <= 4:
            continue
        if abs(ax) <= 20 and abs(az) <= 20:
            site.column(ax, az, 3, 9, "deepslate_tiles")
            site.set(ax, 10, az, "chiseled_deepslate")
            site.set(ax, 11, az, "soul_lantern")
            tx = -round(math.sin(theta))
            tz = round(math.cos(theta))
            for s in (-1, 1):
                px, pz = ax + tx * s, az + tz * s
                if abs(px) <= 21 and abs(pz) <= 21 and math.hypot(px, pz) > 13.8:
                    site.floor(px, pz, "deepslate", "stone_bricks")
                    site.column(px, pz, 3, 7, "stone_bricks")
                    site.set(px, 8, pz, "chiseled_stone_bricks")
            # Connect arch top cleanly
            for dx in (-1, 0, 1):
                px = ax + tx * dx
                pz = az + tz * dx
                if abs(px) <= 21 and abs(pz) <= 21:
                    site.set(px, 8, pz, "deepslate_tiles")
                    site.set(px, 9, pz, "deepslate_bricks")

    for sx in (-4, 4):
        site.floor(sx, 20, "deepslate", "stone_bricks")
        site.column(sx, 20, 3, 5, "chiseled_stone_bricks")
        site.set(sx, 6, 20, "soul_lantern")


def m25_hivemind(site: Site) -> None:
    """Fungal Citadel Assault Ground: scorched blackstone court, crimson spore veins & 4 turret bastions."""
    for z in range(-22, 23):
        for x in range(-22, 23):
            r = math.hypot(x, z)
            if abs(x) + abs(z) > 33:
                continue
            seed = (x * 29 + z * 13 + x * z * 7) % 19
            tile = "polished_blackstone_bricks" if (abs(x) + abs(z)) % 3 else "blackstone"
            # Fungal veins radiating outward from central ossuary dais
            angle = math.atan2(z, x)
            if r <= 12.5 and (abs(math.sin(angle * 3.0)) > 0.88 or (r < 4.5 and seed % 2 == 0)):
                tile = "crimson_nylium" if seed % 4 else "nether_wart_block"
            if r <= 3.2:
                tile = "calcite" if (x * x + z * z) % 2 == 0 else "bone_block"
            if abs(x) <= 2 and z >= 11:
                tile = "polished_deepslate" if abs(x) < 2 else "chiseled_polished_blackstone"
            if (abs(x), abs(z)) in [(0, 0), (6, 0), (0, 6), (2, 12), (2, 18)]:
                tile = "shroomlight" if r < 10 else "ochre_froglight"
            site.floor(x, z, "blackstone", tile)
            if r >= 19.5 and (z < 0 or abs(x) > 4):
                site.column(x, z, 3, 4 + (seed % 2), "polished_blackstone_bricks" if seed % 3 else "crimson_hyphae")

    # 4 Corner Turret Fortification Bastions outside the r<=13 clear fighting floor (at |x|=15..18, |z|=15..18)
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * 16, sz * 16
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    px, pz = cx + dx, cz + dz
                    if abs(px) > 22 or abs(pz) > 22 or math.hypot(px, pz) <= 13.6:
                        continue
                    site.floor(px, pz, "blackstone", "stone_bricks")
                    if abs(dx) <= 1 and abs(dz) <= 1:
                        site.column(px, pz, 3, 4, "polished_andesite")
                    elif dx == 0 or dz == 0:
                        site.set(px, 3, pz, "stone_bricks")
            # Bastion beacon post strictly on outer corner of platform so turret placement on center 3x3 is clear
            bx, bz = cx + sx * 2, cz + sz * 2
            if abs(bx) <= 22 and abs(bz) <= 22:
                site.floor(bx, bz, "blackstone", "chiseled_polished_blackstone")
                site.column(bx, bz, 3, 5, "chiseled_polished_blackstone")
                site.set(bx, 6, bz, "soul_lantern")

    # Perimeter fungal bone ribs (strictly outside r > 14, height <= 12)
    for px, pz, h in ((-18, 0, 10), (18, 0, 10), (0, -18, 12), (-13, -14, 9), (13, -14, 9)):
        site.column(px, pz, 3, h - 1, "bone_block")
        site.set(px, h, pz, "shroomlight")

    for sx in (-4, 4):
        site.floor(sx, 20, "blackstone", "polished_blackstone_bricks")
        site.column(sx, 20, 3, 5, "chiseled_polished_blackstone")
        site.set(sx, 6, 20, "ochre_froglight")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare decompressed NBT structures without writing")
    args = parser.parse_args()
    for build in (slu_arena, m25_hivemind):
        site = Site()
        build(site)
        data = site.finish()
        path = TARGET / f"{build.__name__}.nbt"
        if args.check:
            if not path.is_file() or gzip.decompress(path.read_bytes()) != data:
                raise SystemExit(f"Missing or out of date: {path}")
        else:
            TARGET.mkdir(parents=True, exist_ok=True)
            path.write_bytes(gzip.compress(data, compresslevel=9, mtime=0))
        print(f"{path.name}  {len(site.blocks)} blocks  {path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
