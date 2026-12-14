"""Verify the field-test patch against the real generated questbook, including idempotent safeguards."""
import copy
import json
import unittest

import build_questbook_v2 as b
import build_svs_fieldtest as trial


def stable(quest):
    row = copy.deepcopy(quest)
    row.pop('description')
    row.pop('subtitle')
    for task in row['tasks']:
        if task['type'] == 'custom':
            task.pop('title')
    return row


class TrialTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths = trial.chapters(b.ROOT)
        cls.bindings = (b.ROOT / trial.BINDINGS).read_text(encoding='utf8')

    def test_chapters(self):
        changed = set()
        for name, content in self.paths.items():
            patched = trial.patch_chapter(name, content)
            before, after = map(b.parse_generated, (content, patched))
            self.assertEqual(len(before['quests']), len(after['quests']))
            for a, z in zip(before['quests'], after['quests']):
                self.assertEqual(stable(a), stable(z))
                if a != z:
                    changed.add(a['id'])
                    self.assertNotIn('未开放', str(z))
                    self.assertNotIn('待开放', str(z))
            self.assertEqual(trial.long_values(content), trial.long_values(patched))
        keys = ['E6_' + prefix + s for s in ['M08','M16','M22'] for prefix in ['V4_', 'V6_ORDER_']]
        keys += ['E6_V4_M01', 'E6_V4_M02', 'E6_V4_M03', 'E6_V4_S02', 'E6_B06', 'E6_B08']
        self.assertEqual(changed, {b.uid('quest/' + k) for k in keys})

    def test_early_access(self):
        name = next(n for n in self.paths if n.endswith('departure.snbt'))
        raw = self.paths[name]
        chapter = b.parse_generated(trial.patch_chapter(name, raw))
        guides = {q['tasks'][0].get('entity'): '\n'.join(q['description'])
                  for q in chapter['quests'] if len(q['tasks']) == 1}
        self.assertIn('末地', guides['monsterexpansion:rhyza'])
        self.assertIn('/svs arena list', guides['monsterexpansion:rhyza'])
        self.assertIn('疏林恶地', guides['monsterexpansion:rakoth'])
        m03 = guides['jerotesvillage:duneshockler']
        for part in ('/svs arena list', '荒漠', '坚冰之炬', '3 朵粉红仙人掌花', '二轮世界', '本体'):
            self.assertIn(part, m03)
        with self.assertRaises(ValueError):
            trial.patch_chapter(name, raw.replace('jerotesvillage:duneshockler', 'jerotesvillage:duneshockler_part'))

    def test_bindings(self):
        patched = trial.patch_bindings(self.bindings)
        load = lambda text: json.JSONDecoder().raw_decode(text.split('global.svsQuestV2Bindings = ')[1])[0]
        before, after = load(self.bindings), load(patched)
        self.assertEqual(len(before), len(after))
        for old, new in zip(before, after):
            if old != new:
                self.assertEqual(old['kind'], 'pending')
                self.assertEqual(new['kind'], 'bridge')
                self.assertEqual({**old, 'target': new['target'], 'kind': 'bridge'}, new)
        self.assertEqual({r['key'] for r in after if r['kind'] == 'pending'},
                         {'E6_V4_FIRE','E6_V4_STRIKE','E6_V4_M25','E6_V4_M26','E6_V4_CROWN'})
        self.assertEqual(self.bindings.split('global.svsQuestV2Stages = ')[1],
                         patched.split('global.svsQuestV2Stages = ')[1])
        with self.assertRaises(ValueError):
            trial.patch_bindings(patched)
        with self.assertRaises(ValueError):
            trial.patch_bindings(self.bindings.replace('"E6_B06"', '"wrong"'))

    def test_foreign_changes(self):
        name = next(n for n in self.paths if n.endswith('journey.snbt'))
        original = self.paths[name]
        with self.assertRaises(ValueError):
            trial.patch_chapter(name, original.replace('aquamirae:captain_cornelia','minecraft:creeper'))
        # Unrelated local edits and long suffixes must survive.
        extra = original.replace('冰海军火库易主', '本地自定义标题')
        self.assertNotEqual(extra, original)
        self.assertIn('本地自定义标题', trial.patch_chapter(name, extra))


if __name__ == '__main__':
    unittest.main()
