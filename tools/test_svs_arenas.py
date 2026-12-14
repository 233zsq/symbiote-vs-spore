"""Read the shipped structures back from disk, independently of the builder."""
from collections import deque
import gzip
from pathlib import Path
import unittest

from map_v1_world import NBT


ROOT = Path(__file__).resolve().parents[1]
STRUCTURES = ROOT / 'config/openloader/data/svs/data/svs/structures/arenas'


class ArenaTest(unittest.TestCase):
    def test_placement(self):
        for key in ('rhyza', 'duneshockler', 'cornelia', 'melkor', 'nightlord'):
            with self.subTest(key=key):
                raw = gzip.decompress((STRUCTURES / (key + '.nbt')).read_bytes())
                reader = NBT(raw)
                template = reader.root()
                self.assertEqual(reader.stream.read(), b'')
                self.assertEqual(template['DataVersion'], 3465)
                self.assertEqual(template['entities'], [])
                self.assertEqual(template['size'], [45, 18, 45])
                palette = [state['Name'] for state in template['palette']]
                forbidden = {'air', 'lava', 'water', 'barrier', 'spawner', 'structure_block', 'command_block', 'chest'}
                for name in palette:
                    self.assertTrue(name.startswith('minecraft:'))
                    self.assertNotIn(name.split(':')[1], forbidden)
                blocks = {}
                for b in template['blocks']:
                    self.assertEqual(set(b), {'state', 'pos'})
                    pos = tuple(b['pos'])
                    self.assertNotIn(pos, blocks)
                    self.assertTrue(all(0 <= c < size for c, size in zip(pos, template['size'])))
                    blocks[pos] = palette[b['state']]
                markers = [pos for pos, name in blocks.items() if name == 'minecraft:lodestone']
                self.assertEqual(markers, [(22, 2, 34)])
                # The sailcloth, roofs, and broken clock arches must all have a physical support.
                todo, floating = [markers[0]], set(blocks)
                while todo:
                    x, y, z = todo.pop()
                    if (x, y, z) not in floating:
                        continue
                    floating.remove((x, y, z))
                    todo.extend(((x-1,y,z), (x+1,y,z), (x,y-1,z), (x,y+1,z), (x,y,z-1), (x,y,z+1)))
                self.assertEqual(len(floating), 0, sorted(floating)[:8])
                for (x, y, z), name in blocks.items():
                    if name in ('minecraft:soul_lantern', 'minecraft:lantern'):
                        self.assertIn((x, y-1, z), blocks)
                # Clear from the south approach to the trigger and to the boss.
                for z in range(22, 45):
                    for x in range(20, 25):
                        self.assertIn((x, 2, z), blocks)
                        for y in range(3, 6):
                            self.assertNotIn((x, y, z), blocks)
                for x in range(9, 36):
                    for z in range(9, 36):
                        if (x - 22)**2 + (z - 22)**2 <= 13**2:
                            self.assertIn((x, 2, z), blocks)
                            for y in range(3, 11 if key == 'duneshockler' else 10):
                                self.assertNotIn((x, y, z), blocks)
                walkable = {(x, z) for x, y, z in blocks if y == 2 and
                            (x, 3, z) not in blocks and (x, 4, z) not in blocks}
                todo, seen = deque([(22, 34)]), set()
                while todo:
                    x, z = todo.popleft()
                    if (x, z) in seen or (x, z) not in walkable:
                        continue
                    seen.add((x, z))
                    todo.extend(((x-1, z), (x+1, z), (x, z-1), (x, z+1)))
                self.assertIn((22, 22), seen)
                self.assertGreater(len(seen), 850)
                print(f'{key}: {len(blocks)} blocks / {len(palette)} states / {len(seen)} connected tiles')


if __name__ == '__main__':
    unittest.main()
