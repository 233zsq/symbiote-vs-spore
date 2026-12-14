"""Validate endgame arena NBT structures (slu_arena.nbt and m25_hivemind.nbt) against 45x18x45 invariants."""
from __future__ import annotations

from collections import deque
import gzip
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from map_v1_world import NBT  # noqa: E402

STRUCTURES = ROOT / "docs" / "content_v6" / "structures" / "arenas"


class EndgameArenaTest(unittest.TestCase):
    def test_endgame_arenas(self) -> None:
        for key, clear_top in (("slu_arena", 10), ("m25_hivemind", 11)):
            with self.subTest(key=key):
                raw = gzip.decompress((STRUCTURES / f"{key}.nbt").read_bytes())
                reader = NBT(raw)
                template = reader.root()
                self.assertEqual(reader.stream.read(), b"")
                self.assertEqual(template["DataVersion"], 3465)
                self.assertEqual(template["entities"], [])
                self.assertEqual(template["size"], [45, 18, 45])
                palette = [state["Name"] for state in template["palette"]]
                forbidden = {"air", "lava", "water", "barrier", "spawner", "structure_block", "command_block", "chest"}
                for name in palette:
                    self.assertTrue(name.startswith("minecraft:"))
                    self.assertNotIn(name.split(":")[1], forbidden)
                blocks = {}
                for b in template["blocks"]:
                    self.assertEqual(set(b), {"state", "pos"})
                    pos = tuple(b["pos"])
                    self.assertNotIn(pos, blocks)
                    self.assertTrue(all(0 <= c < size for c, size in zip(pos, template["size"])))
                    blocks[pos] = palette[b["state"]]
                markers = [pos for pos, name in blocks.items() if name == "minecraft:lodestone"]
                self.assertEqual(markers, [(22, 2, 34)])
                # Zero floating blocks
                todo, floating = [markers[0]], set(blocks)
                while todo:
                    x, y, z = todo.pop()
                    if (x, y, z) not in floating:
                        continue
                    floating.remove((x, y, z))
                    todo.extend(((x - 1, y, z), (x + 1, y, z), (x, y - 1, z), (x, y + 1, z), (x, y, z - 1), (x, y, z + 1)))
                self.assertEqual(len(floating), 0, sorted(floating)[:8])
                for (x, y, z), name in blocks.items():
                    if name in ("minecraft:soul_lantern", "minecraft:lantern"):
                        self.assertIn((x, y - 1, z), blocks)
                for z in range(22, 45):
                    for x in range(20, 25):
                        self.assertIn((x, 2, z), blocks)
                        for y in range(3, 6):
                            self.assertNotIn((x, y, z), blocks)
                for x in range(9, 36):
                    for z in range(9, 36):
                        if (x - 22) ** 2 + (z - 22) ** 2 <= 13 ** 2:
                            self.assertIn((x, 2, z), blocks)
                            for y in range(3, clear_top):
                                self.assertNotIn((x, y, z), blocks)
                walkable = {(x, z) for x, y, z in blocks if y == 2 and (x, 3, z) not in blocks and (x, 4, z) not in blocks}
                todo_w, seen = deque([(22, 34)]), set()
                while todo_w:
                    x, z = todo_w.popleft()
                    if (x, z) in seen or (x, z) not in walkable:
                        continue
                    seen.add((x, z))
                    todo_w.extend(((x - 1, z), (x + 1, z), (x, z - 1), (x, z + 1)))
                self.assertIn((22, 22), seen)
                self.assertGreater(len(seen), 850)
                print(f"{key}: {len(blocks)} blocks / {len(palette)} states / {len(seen)} connected tiles")


if __name__ == "__main__":
    unittest.main()
