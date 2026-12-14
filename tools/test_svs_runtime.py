"""Run the pack's pinned Rhino on event fixtures without a client, server or world."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import tomllib

import build_questbook_v2 as b
import build_svs_fieldtest as trial


ROOT = b.ROOT
JS = ROOT / 'kubejs/server_scripts'
FIXTURES = ROOT / 'tools/fixtures'


def run(rhino, gson):
    expected = tomllib.loads((ROOT / 'mods/rhino.pw.toml').read_text(encoding='utf8'))['download']
    digest = hashlib.new(expected['hash-format'], rhino.read_bytes()).hexdigest()
    if expected['hash'] != digest:
        raise ValueError('Rhino does not match mods/rhino.pw.toml')
    if not gson.is_file():
        raise FileNotFoundError(gson)
    with TemporaryDirectory(prefix='svs-') as temp:
        merged = Path(temp) / 'fieldtest.js'
        merged.write_text(trial.patch_bindings((ROOT / trial.BINDINGS).read_text(encoding='utf8')), encoding='utf8')
        cases = []

        def group(name, scripts, scenarios):
            for s in scenarios:
                if cases:
                    cases.append('--next')
                cases.extend([FIXTURES / (name + '_server_fixture.js'), *scripts, FIXTURES / f'{name}_{s}_fixture.js'])

        group('quest', [ROOT / trial.BINDINGS, JS / 'svs_quests_bridge.js'], ['poll'])
        route = []
        for chapter in ('start', 'departure'):
            raw = (b.OUT / 'chapters' / f'{chapter}.snbt').read_text(encoding='utf8')
            route.extend(b.parse_generated(raw)['quests'])
        inputs = Path(temp) / 'route.js'
        inputs.write_text('var route = ' + json.dumps(route, ensure_ascii=False), encoding='utf8')
        group('quest', [inputs, ROOT / trial.BINDINGS, JS / 'svs_quests_bridge.js'], ['route'])
        group('siege', [JS / 'siege.js'], ['clock','wave','defeat'])
        group('arena', [JS / 'svs_challenges.js'], ['access','safety','desert'])
        # Use the same generated bindings and event script that the optional ZIP ships.
        for s in ['gas', 'daily', 'sky']:
            cases.extend(['--next', FIXTURES / 'quest_server_fixture.js', FIXTURES / 'encounter_server_fixture.js',
                          merged, JS / 'svs_quests_bridge.js', ROOT / 'tools/svs_fieldtest/svs_encounters.js',
                          FIXTURES / f'encounter_{s}_fixture.js'])
        cases.extend(['--next', FIXTURES / 'arena_server_fixture.js', FIXTURES / 'arcquest_server_fixture.js',
                      JS / 'svs_challenges.js', ROOT / 'tools/svs_fieldtest/svs_arcquest_trial.js',
                      FIXTURES / 'arcquest_prologue_fixture.js'])
        subprocess.run(['java', '-Dfile.encoding=UTF-8', '-cp', os.pathsep.join([str(rhino),str(gson)]),
                        ROOT / 'tools/RhinoRegression.java', *cases], check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rhino', type=Path, required=True, help='exact jar from mods/rhino.pw.toml')
    parser.add_argument('--gson', type=Path, required=True, help='gson-2.10.1.jar from the game libraries')
    args = parser.parse_args()
    run(args.rhino, args.gson)
