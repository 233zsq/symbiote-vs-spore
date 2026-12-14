"""Contract for the isolated Arc Quest sample. Use the live script draft as the fixture."""
import json
import tomllib
import unittest
from pathlib import Path

import build_svs_arcquest as aq


class PrologueTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = aq.SOURCE.read_text(encoding='utf8')
        cls.book = aq.dialogues(cls.source)

    def test_four_forks(self):
        self.assertEqual(set(self.book), {'shenmo', 'hongtie', 'symbiote', 'compass'})
        for key, tree in self.book.items():
            self.assertEqual(tree['id'], 'svs:prologue_' + key)
            nodes = {n['nodeId']: n for n in tree['nodes']}
            self.assertEqual(len(nodes), len(tree['nodes']))
            paths = []

            def walk(node_id, visited, actions):
                self.assertNotIn(node_id, visited)
                node = nodes[node_id]
                self.assertEqual(node['text']['mode'], 'literal')
                self.assertTrue(node['text']['value'].strip())
                self.assertTrue(node['choices'])
                for choice in node['choices']:
                    route = actions + choice.get('actions', [])
                    if choice.get('nextNodeId'):
                        walk(choice['nextNodeId'], visited + [node_id], route)
                    else:
                        self.assertEqual(route[-1]['type'], 'close')
                        paths.append((visited + [node_id], route))

            walk(tree['startNodeId'], [], [])
            self.assertEqual(len(paths), 2)
            self.assertEqual({n for path, _ in paths for n in path}, set(nodes))
            for _, actions in paths:
                self.assertEqual([a['flagName'] for a in actions if a['type'] == 'set_flag'],
                                 ['svs_prologue_' + key])
                self.assertLessEqual({a['type'] for a in actions}, {'set_flag', 'set_variable', 'close'})
            if key in ('shenmo', 'symbiote'):
                var = 'svs_tone' if key == 'shenmo' else 'svs_sym_stance'
                self.assertEqual({a['value'] for _, route in paths for a in route if a.get('key') == var}, {1, 2})

    def test_editors_text_and_drift(self):
        tree = json.dumps(self.book, ensure_ascii=False)
        for phrase in ('接上了', '炉子我收下了', '§5只有你挺安静', '轻轻笑了一声', '建议备妥补给', '七日菌潮'):
            self.assertIn(phrase, tree)
        changed = self.source.replace('七日菌潮', '测试改词')
        self.assertIn('测试改词', json.dumps(aq.dialogues(changed), ensure_ascii=False))
        self.assertNotIn('DLG-05', tree)
        for broken in [self.source.replace('DLG-02', 'DLG-00', 1),
                       self.source.replace('svs_tone = curious', 'svs_tone = test'),
                       self.source.replace('2. **“', '3. **“', 1)]:
            with self.assertRaises(ValueError):
                aq.dialogues(broken)

    def test_track_and_package(self):
        q = aq.quest()
        self.assertEqual(q['category'], 'arc_quest:archon')
        self.assertFalse(q['repeatable'])
        self.assertEqual(q.get('completionRewards', []), [])
        self.assertEqual(len(q['phases']), 1)
        phase = q['phases'][0]
        self.assertEqual(phase['phaseId'], q['initialPhaseId'])
        self.assertEqual(len(phase['objectives']), 1)
        objective = phase['objectives'][0]
        self.assertEqual(objective['type'], 'arc_quest:custom')
        self.assertEqual(objective['targetId'], 'svs:m01_team_clear')
        self.assertEqual(objective['requiredCount'], 1)
        self.assertEqual(phase['trackingMarks'][0]['target'],
                         {'type': 'custom', 'resolverId': 'svs:rhyza_site'})
        files = aq.overlay()
        self.assertEqual(len(files), 6)
        for path in files:
            self.assertTrue(path.startswith('config/openloader/data/svs/data/svs/arc_quest/')
                            or path == 'kubejs/server_scripts/svs_arcquest_trial.js')
        self.assertFalse(any(name.endswith('.jar') or name.startswith('mods/') for name in files))
        draft = tomllib.loads(aq.draft())
        self.assertEqual(draft['download']['hash'], aq.SHA512)
        self.assertEqual(draft['update']['curseforge'], {'file-id': 9089261, 'project-id': 1657980})
        with self.assertRaises(ValueError):
            aq.verify_release(Path(__file__))


if __name__ == '__main__':
    unittest.main()
