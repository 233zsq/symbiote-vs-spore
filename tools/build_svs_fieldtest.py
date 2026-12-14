"""Make scoped, reversible overlays. Never write an instance or regenerate the shared storyline."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile

import build_questbook_v2 as b


ROOT = b.ROOT
OUT = ROOT / 'artifacts/svs-playtest'
BINDINGS = 'kubejs/server_scripts/svs_quests_v2_bindings.js'
TRIAL_SCRIPT = 'kubejs/server_scripts/svs_encounters.js'
SITES = {
    'M01': ('departure', 'monsterexpansion:rhyza', 'rhyza'),
    'M03': ('departure', 'jerotesvillage:duneshockler', 'duneshockler'),
    'M08': ('journey', 'aquamirae:captain_cornelia', 'cornelia'),
    'M16': ('front', 'souls_like_bosses:melkor', 'melkor'),
    'M22': ('counterattack', 'souls_like_bosses:nightlord', 'nightlord'),
}
ORDERS = {chapter: slot for slot, (chapter, _, _) in SITES.items() if chapter != 'departure'}
FIGHTS = {
    'E6_V4_S02': ('hunts', 'gascoigne_full_encounter', '同队完成两阶段',
                  '任务开放后，由队伍成员击中人形，再由同队成员击败本次变身的兽形。单独出现的兽形不计。'),
    'E6_B06': ('cycles', 'daily_boss_victory', '地面场次结算',
               '在斗兽场内击败本场钥匙召出的监守者或凋灵，等钥匙进入冷却。场外同种击杀不计。'),
    'E6_B08': ('cycles', 'sky_arena_final_wave', '天空祭坛结算',
               '亲自在天空祭坛开场，清掉本轮敌人，再与祭坛交互结算。自动连战需从首波打到末波。钴锭只补给一次。'),
}
TOKENS = re.compile(r'("(?:[^"\\]|\\.)*")|(-?\d+)L')


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def long_values(raw):
    return [m[2] for m in TOKENS.finditer(raw) if m[2]]


def chapters(base):
    names = ['config/ftbquests/quests/chapters/' + key + '.snbt' for key in ('departure', *ORDERS, 'hunts', 'cycles')]
    return {n: (base / n).read_text(encoding='utf8') for n in names}


def patch_chapter(path, raw):
    # Preserve NBT longs exactly, including XP/reward IDs and quoted text ending in L.
    text = TOKENS.sub(lambda m: m[1] or '{"__svs_long":' + m[2] + '}', raw)
    chapter = json.loads(text, object_hook=lambda x: b.Long(x['__svs_long']) if set(x) == {'__svs_long'} else x)
    require(b.snbt(chapter) + '\n' == raw, f'{path} 格式不是本包生成的 SNBT，请核对来源')
    section = Path(path).stem
    nodes = {q['id']: q for q in chapter['quests']}
    require(len(nodes) == len(chapter['quests']) and section == chapter['filename'], f'{path} 章节不匹配')

    def get(key):
        node = nodes.get(b.uid('quest/' + key))
        require(node and len(node['tasks']) == 1 and node['tasks'][0]['id'] == b.uid(f'task/{key}/0'),
                f'{key} 的任务 ID 或数量有变化，停止打包')
        return node

    if section == 'departure':
        for slot, entity, title, hint in (
                ('M01', SITES['M01'][1], '村外首猎 · /svs arena list',
                 '在主世界输入 /svs arena list，按坐标前往林线商路，主手空手右击磁石。末地原生栖地仍保留。'),
                ('M02', 'monsterexpansion:rakoth', '沙漠与恶地',
                 '去沙漠、恶地、风蚀恶地或疏林恶地寻找岩壳巨兽栖地。只计本体，击破部位不算。'),
                ('M03', SITES['M03'][1], '荒漠雷场 · /svs arena list',
                 '输入 /svs arena list，前往主世界荒漠雷场。主手空手右击磁石，可重复挑战。只计本体。')):
            quest = get('E6_V4_' + slot)
            task = quest['tasks'][0]
            require(task.get('type') == 'kill' and task.get('entity') == entity and task.get('value') == 1,
                    f'{slot} 的击杀目标已变化')
            entrance = quest['description'].index('&6远征入口&r') + 1
            quest['subtitle'] = title
            quest['description'][entrance] = hint
            if slot == 'M03':
                quest['description'].insert(entrance + 1, '也可用坚冰之炬选择沙行雷虫，投入 3 朵粉红仙人掌花。花可在二轮世界的紫色沙漠寻找，主线无需先去那里。')
    elif section in ORDERS:
        slot = ORDERS[section]
        entity = SITES[slot][1]
        quest = get('E6_V4_' + slot)
        order = get('E6_V6_ORDER_' + slot)
        task = quest['tasks'][0]
        require(task.get('type') == 'kill' and task.get('entity') == entity and task.get('value') == 1,
                f'{slot} 的击杀目标已变化')
        require('受控入口尚未开放' in quest['subtitle'], f'{slot} 的入口说明已变化')
        quest['subtitle'] = '指定场地 · /svs arena list'
        for row in (order, quest):
            row['description'] = [
                line.replace('；受控挑战入口当前未开放。', '。')
                    .replace('·受控入口待开放。', ' · 任务开放后输入 /svs arena list 查看坐标。')
                    .replace('受控挑战入口当前未开放。', '在指定场地主手空手右击磁石。击败后可重开，任务只结算一次。')
                for line in row['description']
            ]
    else:
        for key, (owner, _, subtitle, hint) in FIGHTS.items():
            if section != owner:
                continue
            quest = get(key)
            task = quest['tasks'][0]
            require(task['type'] == 'custom' and task.get('title', '').startswith('尚未开放·'), f'{key} 并非原待接目标')
            quest['subtitle'] = subtitle
            task['title'] = task['title'].removeprefix('尚未开放·')
            require(any('未开放' in s for s in quest['description']), f'{key} 的场次说明已经变化')
            quest['description'] = [
                (('【情报与机制】' if line.startswith('【情报与机制】') else '') + hint)
                if '未开放' in line else line for line in quest['description']
            ]
    new = b.snbt(chapter) + '\n'
    require(long_values(new) == long_values(raw) and b.parse_generated(new) == chapter, path)
    return new


def patch_bindings(raw):
    prefix = 'global.svsQuestV2Bindings = '
    start = raw.index(prefix) + len(prefix)
    rows, end = json.JSONDecoder().raw_decode(raw, start)
    for key, (_, target, _, _) in FIGHTS.items():
        hits = [row for row in rows if row.get('key') == key]
        require(len(hits) == 1, f'{key} 绑定缺失或重复')
        row = hits[0]
        require(row.get('kind') == 'pending' and row.get('count') == 1
                and row.get('quest_id') == b.uid('quest/' + key) and row.get('task_id') == b.uid(f'task/{key}/0'),
                f'{key} 绑定已变化，不能覆盖')
        row.update(kind='bridge', target=target)
    return raw[:start] + json.dumps(rows, ensure_ascii=False, indent=2) + raw[end:]


def content(path):
    return path.read_bytes() if path.suffix == '.nbt' else path.read_text(encoding='utf8').encode('utf8')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def make_package(filename, overlay, required, check, *, guide='挑战点与场次验收_2026-12-14.md', extras=None):
    manifest = {k: sha(v) for k, v in sorted(overlay.items())}
    bundle = {'overlay/' + k: v for k, v in overlay.items()}
    for name, info in [('SHA256.json', manifest), ('before.json', required)]:
        bundle[name] = (json.dumps(info, sort_keys=True, ensure_ascii=False, indent=2) + '\n').encode()
    bundle['使用与回退.md'] = content(ROOT / 'docs' / guide)
    for name, data in (extras or {}).items():
        require(name not in bundle and name.startswith('draft/'), name)
        bundle[name] = data
    target = OUT / filename
    if not check:
        OUT.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(target, 'w') as z:
            for name, data in sorted(bundle.items()):
                z.writestr(zipfile.ZipInfo(name, (2026, 12, 14, 0, 0, 0)), data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(target) as z:
        require(z.testzip() is None and sorted(z.namelist()) == sorted(bundle), filename)
        for name, data in bundle.items():
            require(z.read(name) == data, name)
    print(f'PASS {filename}  {len(overlay)} files  SHA256 {sha(target.read_bytes())}')


def build(base, check=False):
    # No mods, seeds, save data, user settings, or spawn-control files enter either overlay.
    paths = ['kubejs/server_scripts/' + name for name in ('svs_challenges.js', 'siege.js', 'svs_quests_bridge.js')]
    paths += [f'config/openloader/data/svs/data/svs/structures/arenas/{slug}.nbt' for _, _, slug in SITES.values()]
    overlay = {path: content(ROOT / path) for path in paths}
    if base == ROOT:
        make_package('SvS-Sites.zip', overlay, {}, check)
    originals = chapters(base)
    originals[BINDINGS] = (base / BINDINGS).read_text(encoding='utf8')
    required = {k: sha(v.encode()) for k, v in originals.items()}
    for name, raw in originals.items():
        overlay[name] = (patch_bindings(raw) if name == BINDINGS else patch_chapter(name, raw)).encode()
    overlay[TRIAL_SCRIPT] = content(ROOT / 'tools/svs_fieldtest/svs_encounters.js')
    label = 'FTB6.1' if base == ROOT else 'local-' + sha(json.dumps(required, sort_keys=True).encode())[:12]
    make_package(f'SvS-Encounters-{label}.zip', overlay, required, check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='only verify existing ZIPs against sources')
    parser.add_argument('--base', type=Path, default=ROOT, help='read the matching generated E6 chapters from a game copy')
    opts = parser.parse_args()
    build(opts.base.resolve(), opts.check)
