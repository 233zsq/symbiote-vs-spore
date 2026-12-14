"""Generate an opt-in Arc Quest prologue using only the four reviewed dialogue slots."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import tomllib
import zipfile

from build_svs_fieldtest import ROOT, content, make_package, require, sha


SOURCE = ROOT / 'docs/RPG对话剧本库_v6_全阶段与支线.md'
BASE = 'config/openloader/data/svs/data/svs/arc_quest/'
ROLES = ('shenmo', 'hongtie', 'symbiote', 'compass')
VARIABLES = {'shenmo': ('svs_tone', 'curious', 'pragmatic'),
             'symbiote': ('svs_sym_stance', 'deal', 'dominate')}
JAR = 'arc_quest-forge1.20.1-1.0.9-all.jar'
SHA256 = 'e6db0e25c142c82f55b899e78a883f1ec2d79e14482f5ec08283fab6a5eb2667'
SHA512 = ('9dd646639ac74f5c73fb30cb7ddb4a90956fc7a6bdf23f5252d9538d3599b2f2'
          '382a3e7bf9b1514f13f1baeececd159c414b42888b1531d042c0aa9a6b45aa8f')


def verify_release(path):
    data = path.read_bytes()
    require(sha(data) == SHA256 and hashlib.sha512(data).hexdigest() == SHA512,
            '请核对 Arc Quest 文件，样章只验证了 CurseForge 9089261')
    with zipfile.ZipFile(path) as jar:
        require(jar.testzip() is None, 'Arc Quest JAR CRC')
        meta = tomllib.loads(jar.read('META-INF/mods.toml').decode())
        mod = meta['mods'][0]
        require((mod['modId'], mod['version'], meta['license']) == ('arc_quest', '1.0.9', 'All Rights Reserved'), JAR)
        deps = meta['dependencies']['arc_quest']
        require({d['modId']: d['versionRange'] for d in deps if d['mandatory']} ==
                {'forge': '[47,)', 'minecraft': '[1.20.1,1.21)'}, '硬前置有变化')
        for name in ('dialogue/spec/io/DialogueSpecJsonReader', 'dialogue/spec/validate/DialogueSpecValidator',
                     'quest/spec/io/QuestSpecJsonReader', 'quest/spec/validate/QuestSpecValidator',
                     'dialogue/runtime/DialogueSessionManager', 'dialogue/registry/DialogueRegistry',
                     'questplayer/ArcQuestPlayerManager', 'quest/tracking/QuestEventManager',
                     'api/ArcQuestAPI', 'questmarker/api/ResolvedMarkTarget', 'quest/logic/QuestProgressHandler'):
            jar.getinfo('org/arcadia/arc_quest/' + name + '.class')
    print('PASS Arc Quest 1.0.9  SHA256 + SHA512, CRC, metadata, sample classes')


def draft():
    return f'''name = "Arc Quest"
filename = "{JAR}"
side = "both"

[download]
url = "https://mediafilez.forgecdn.net/files/9089/261/{JAR}"
hash-format = "sha512"
hash = "{SHA512}"

[update]
[update.curseforge]
file-id = 9089261
project-id = 1657980
'''


def literal(value):
    return {'mode': 'literal', 'value': re.sub(r'&([0-9a-fk-or])', r'§\1', value.strip())}


def dialogues(source):
    # Bind only the four known scenes. Unknown Markdown is an error, never a silent
    # fallback to stale dialogue. No action text from a .md file becomes game code.
    headers = list(re.finditer(r'^#### \x60DLG-(\d\d)\x60.*$', source, re.M))
    require([m[1] for m in headers[:5]] == ['01','02','03','04','05'], '找不到连续的序章 DLG-01 至 DLG-04')
    result = {}
    for i, key in enumerate(ROLES):
        body = source[headers[i].end():headers[i+1].start()]
        speakers = re.findall(r'^\*\*【([^】]+)】\*\*\s*$', body, re.M)
        lines = re.findall(r'^> (.+)$', body, re.M)
        choices = re.findall(r'^(\d+)\. \*\*“(.+)”\*\*\s*$', body, re.M)
        answers = re.findall(r'^ +\- \*\*【[^】]+】\*\*(?: \*([^*]+)\*)?：\*(.+)\*\s*$', body, re.M)
        actions = re.findall(r'^ +\- \*动作\*：(.+)$', body, re.M)
        require(len(speakers) == 2 and speakers[1] == '玩家选项' and len(lines) == 2
                and [q[0] for q in choices] == ['1','2'] and len(answers) == len(actions) == 2,
                f'DLG-{i+1:02} 的发言或分支格式已变化，先核对脚本')
        speaker = literal(speakers[0])
        fork = []
        nodes = [
            {'nodeId': 'intro', 'speaker': speaker, 'text': literal(lines[0]),
             'choices': [{'choiceId': 'next', 'text': literal('继续'), 'nextNodeId': 'fork'}]},
            {'nodeId': 'fork', 'speaker': speaker, 'text': literal(lines[1]), 'choices': fork}
        ]
        for j, option in choices:
            idx = int(j)
            dest = 'answer_' + j
            fork.append({'choiceId': 'choose_' + j, 'text': literal(option), 'nextNodeId': dest})
            aside, answer = answers[idx-1]
            answer = re.sub('^((?:&.)*)“(.+)”((?:&.)*)$', r'\1\2\3', answer)
            if aside:
                answer = aside + '\n' + answer
            effects = []
            if key in VARIABLES:
                var = VARIABLES[key]
                require(var[0] + ' = ' + var[idx] in actions[idx-1], f'{key} 倾向变量发生变化')
                effects.append({'type': 'set_variable', 'key': var[0], 'value': idx})
            effects += [{'type': 'set_flag', 'flagName': 'svs_prologue_' + key}, {'type': 'close'}]
            nodes.append({'nodeId': dest, 'speaker': speaker, 'text': literal(answer),
                          'choices': [{'choiceId': 'finish_' + j, 'text': literal('结束对话'), 'actions': effects}]})
        result[key] = {'id': 'svs:prologue_' + key, 'defaultNpc': speaker, 'startNodeId': 'intro',
                       'repeatable': True, 'nodes': nodes}
    return result


def quest():
    # A presentation-only tracker. The team fact comes exclusively from FTB.
    return {
        'id': 'svs:trail_rhyza', 'category': 'arc_quest:archon', 'mode': 'PROGRESSION',
        'displayName': literal('M01 · 锐爪兽'),
        'description': literal('零号罗盘已锁定村外林线。输入 /svs arena list 核对主世界的磁石坐标。'),
        'repeatable': False, 'abandonable': False, 'canBeAutoTrack': True, 'initialPhaseId': 'hunt',
        'phases': [{
            'phaseId': 'hunt', 'displayName': literal('林线商路'),
            'description': literal('主手空手右击磁石开始挑战。由 FTB 记录队伍击杀。'),
            'autoAdvanceOnComplete': True,
            'objectives': [{'id': 'team_clear', 'type': 'arc_quest:custom', 'targetId': 'svs:m01_team_clear',
                            'displayText': literal('击败锐爪兽'), 'requiredCount': 1}],
            'trackingMarks': [{'id': 'rhyza_site', 'target': {'type': 'custom', 'resolverId': 'svs:rhyza_site'},
                               'markerType': 'QUEST_OBJECTIVE', 'refreshTicks': 40, 'maxDistance': 30000}]
        }]
    }


def overlay():
    book = dialogues(SOURCE.read_text(encoding='utf8'))
    resources = {'dialogues/prologue_' + k + '.json': v for k, v in book.items()}
    resources['quests/trail_rhyza.json'] = quest()
    files = {BASE + n: (json.dumps(v, ensure_ascii=False, indent=2) + '\n').encode() for n, v in resources.items()}
    files['kubejs/server_scripts/svs_arcquest_trial.js'] = content(ROOT / 'tools/svs_fieldtest/svs_arcquest_trial.js')
    return files


def validate(files, jar, libraries):
    # Use the patched Forge classes before the vanilla SRG classes (ResourceLocation).
    forge = libraries / 'net/minecraftforge/forge/1.20.1-47.4.23'
    parents = [jar, forge / 'forge-1.20.1-47.4.23-server.jar', forge / 'forge-1.20.1-47.4.23-universal.jar']
    libs = [p for p in sorted(libraries.rglob('*.jar'))
            if p.name.endswith(('-srg.jar', '-extra.jar')) or
            (not p.relative_to(libraries).as_posix().startswith(('net/minecraftforge/', 'net/minecraft/server/',
                                                                  'cpw/', 'org/ow2/', 'org/spongepowered/'))
             and not p.name.startswith(('gson-2.10.jar', 'jopt-simple-6', 'mixin-', 'modlauncher-')))]
    require(all(p.is_file() for p in parents), '需要 Forge 1.20.1-47.4.23 服务端的 libraries 目录')
    classpath = os.pathsep.join(str(p.resolve()) for p in parents + libs)
    with TemporaryDirectory(prefix='svs-arcquest-') as folder:
        docs = []
        for name, data in files.items():
            if name.endswith('.json'):
                local = Path(folder) / Path(name).name
                local.write_bytes(data)
                docs.append(local)
        subprocess.run(['java', '-Dfile.encoding=UTF-8', '-cp', classpath, ROOT / 'tools/ArcQuestValidation.java',
                        *docs], check=True, cwd=folder)


def build(check=False, jar=None, libraries=None):
    files = overlay()
    if jar:
        verify_release(jar)
    if libraries:
        require(jar, '--libraries requires --jar')
        validate(files, jar, libraries)
    required = 'kubejs/server_scripts/svs_challenges.js'
    make_package('SvS-ArcQuest-Prologue.zip', files, {required: sha(content(ROOT / required))}, check,
                 guide='ArcQuest_序章试装_2026-12-14.md', extras={'draft/arc-quest.pw.toml': draft().encode()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='read and compare the existing prologue ZIP')
    parser.add_argument('--jar', type=Path, help='verify an official 9089261 JAR, never copy it')
    parser.add_argument('--libraries', type=Path, help='use the original public validators with Forge server libraries')
    args = parser.parse_args()
    build(args.check, args.jar, args.libraries)
