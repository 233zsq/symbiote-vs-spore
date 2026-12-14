"""Phase 2 Builder: Build evidence-verified Boss compendium, 5 designated arenas, and exploration regions."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "docs" / "content_v6" / "data" / "bosses"
OUT_DIR.mkdir(parents=True, exist_ok=True)
GUIDE_DIR = ROOT / "docs" / "content_v6" / "guides"
GUIDE_DIR.mkdir(parents=True, exist_ok=True)

SUMMARY_PATH = ROOT / "docs" / "data" / "制作资料汇总.json"
RANKINGS_PATH = ROOT / "docs" / "data" / "questbook_v6_rankings.json"
STRUCT_CSV_PATH = ROOT / "docs" / "data" / "结构资源索引.csv"
V5_DOSSIERS_PATH = ROOT / "docs" / "archive" / "2026-12-14_旧版与历史文档" / "questbook_v5_boss_dossiers.json"
LB_PATH = ROOT / "docs" / "data" / "legendary_bosses_20261018.json"
QB_PATH = ROOT / "docs" / "questbook_v2.json"

# Authoritative roster covering 27 Main + 2 Ecology + 3 Bounty + 24 Classic Side + 4 Mod9 Reserved = 60 entries
BOSS_ROSTER = [
    # Stage I Main (3) + Ecology (2)
    ("M01", "main", "锐爪兽", "monsterexpansion:rhyza", "E6_V4_M01", "v6:main/stage_1/e6_v4_m01", "overworld", "monsterexpansion:rhyza_structure"),
    ("M02", "main", "岩壳巨兽", "monsterexpansion:rakoth", "E6_V4_M02", "v6:main/stage_1/e6_v4_m02", "overworld", "monsterexpansion:rakoth_structure"),
    ("M03", "main", "沙行雷虫", "jerotesvillage:duneshockler", "E6_V4_M03", "v6:main/stage_1/e6_v4_m03", "overworld", "待核实"),
    ("ECOLOGY-1", "ecology", "蓑鲉龙", "saintsdragons:volitans", None, "v6:main/stage1/saints_dragon_ecology", "overworld", "saintsdragons:draconian_nucleus"),
    ("ECOLOGY-2", "ecology", "噬焰龙", "saintsdragons:ignivorus", "E6_H11", "v6:side/dragon/e6_h11", "overworld", "saintsdragons:ignivorus_roost"),
    # Stage II Main (5)
    ("M04", "main", "镇山大王", "jerotesvillage:tyrant_of_the_mountain_realm", "E6_V4_M04", "v6:main/stage_2/e6_v4_m04", "overworld", "jerotesvillage:the_mountain_realm_kirmess"),
    ("M05", "main", "蛇龙执战者", "jerotesvillage:serpon_combat_executer", "E6_V4_M05", "v6:main/stage_2/e6_v4_m05", "overworld", "jerotesvillage:serpon_watchtower / serpon_training_ground"),
    ("M06", "main", "云筑魔像", "legendary_monsters:cloud_golem", "E6_V4_M06", "v6:main/stage_2/e6_v4_m06", "overworld", "legendary_monsters:cloudy_temple"),
    ("M07", "main", "无名守卫者", "eeeabsmobs:nameless_guardian", "E6_V4_M07", "v6:main/stage_2/e6_v4_m07", "overworld", "待核实（eeeabsmobs:bloody_altar 等为本包已有结构）"),
    ("M08", "main", "船长科妮莉亚亡灵", "aquamirae:captain_cornelia", "E6_V4_M08", "v6:main/stage_2/e6_v4_m08", "overworld", "svs:arenas/cornelia (指定挑战场地)"),
    # Stage III Main (9)
    ("M09", "main", "赤色猎手·布莱德", "nightfall_invade:scarlet_hunter", "E6_V4_M09", "v6:main/stage_3/e6_v4_m09", "overworld", "nightfall_invade:gate_of_disaster / ancient_church"),
    ("M10", "main", "下界骑士·赫尔瓦", "block_factorys_bosses:underworld_knight", "E6_V4_M10", "v6:main/stage_3/e6_v4_m10", "overworld / nether_fault", "block_factorys_bosses:underworld_arena"),
    ("M11", "main", "炼狱飞龙·阿什洛德", "block_factorys_bosses:infernal_dragon", "E6_V4_M11", "v6:main/stage_3/e6_v4_m11", "overworld / nether_fault", "block_factorys_bosses:dragon_tower"),
    ("M12", "main", "提洛斯回响·原初受火者", "irons_spellbooks:fire_boss", "E6_V4_M12", "v6:main/stage_3/e6_v4_m12", "nether / overworld_fault", "irons_spellbooks:citadel"),
    ("M14", "main", "冥骸之主·卡玛斯", "dungeons_and_combat:kamath", "E6_V4_M14", "v6:main/stage_3/e6_v4_m14", "overworld", "dungeons_and_combat:the_ruins_of_kamath"),
    ("M15", "main", "永昼之翼·苏蕾娅", "dungeons_and_combat:sunleia", "E6_V4_M15", "v6:main/stage_3/e6_v4_m15", "overworld", "dungeons_and_combat:the_pantheon_of_sunleia"),
    ("M16", "main", "Melkor·抹消时间者", "souls_like_bosses:melkor", "E6_V4_M16", "v6:main/stage_3/e6_v4_m16", "overworld", "svs:arenas/melkor (指定挑战场地)"),
    ("M17", "main", "咒翼灵骸", "cataclysm:maledictus", "E6_V4_M17", "v6:main/stage_3/e6_v4_m17", "overworld", "cataclysm:frosted_prison"),
    ("LB01", "main", "白瞳君王·Herobrine", "legendarybosses:herobrine", "E6_LB_HEROBRINE_VICTORY", "v6:main/stage_3/e6_lb_herobrine_victory", "overworld", "原生召唤仪式（无结构）"),
    # Stage IV Main (10)
    ("M18", "main", "MechX-12", "woc_remastered:mechx_12", "E6_V4_M18", "v6:main/stage_4/e6_v4_m18", "overworld", "woc_remastered:mechanic_arena"),
    ("M20", "main", "湮灭构造体", "legendary_monsters:the_obliterator", "E6_V4_M20", "v6:main/stage_4/e6_v4_m20", "overworld", "legendary_monsters:space_station"),
    ("LB02", "main", "赤码入侵者·实体 303", "legendarybosses:entity_303", "E6_LB_ENTITY_303_VICTORY", "v6:main/stage_4/e6_lb_entity_303_victory", "overworld", "原生召唤仪式（无结构）"),
    ("M22", "main", "暗夜领主", "souls_like_bosses:nightlord", "E6_V4_M22", "v6:main/stage_4/e6_v4_m22", "overworld", "svs:arenas/nightlord (指定挑战场地)"),
    ("M23", "main", "最后的守望者·亚尔特硫斯", "nightfall_invade:arterius", "E6_V4_M23", "v6:main/stage_4/e6_v4_m23", "overworld", "待核实（nightfall_invade 结构）"),
    ("M24", "main", "界域戍卫", "eeeabsmobs:realm_warden", "E6_V4_M24", "v6:main/stage_4/e6_v4_m24", "overworld", "eeeabsmobs:coreforge_ruins"),
    ("LB03", "main", "虚无抹消者·Null", "legendarybosses:null", "E6_LB_NULL_VICTORY", "v6:main/stage_4/e6_lb_null_victory", "overworld", "原生召唤仪式（无结构）"),
    ("M25", "main", "真菌母巢总攻战役", "spore:proto", "E6_V4_M25", "v6:main/finale/e6_v4_m25", "overworld", "受控有限波次事件（非结构）"),
    ("LB04", "main", "造界者·Notch", "legendarybosses:notch", "E6_LB_NOTCH_VICTORY", "v6:main/finale/e6_lb_notch_victory", "overworld", "原生召唤仪式（无结构）"),
    ("M26", "main", "大圣残躯", "mod_cf2f7f04:great_sage", "E6_V4_M26", "v6:main/finale/e6_v4_m26", "overworld", "界边专属双阶段试炼（待正式工程）"),
    # Repositioned Bounties (3)
    ("S25", "bounty", "堕落圣骑", "legendary_monsters:posessed_paladin", "E6_V4_M13", "v6:bounty/repositioned_bounty/e6_v4_m13", "overworld", "legendary_monsters:soul_fortress_remains"),
    ("S26", "bounty", "湮灭猎影", "legendary_monsters:annihilation_pursuer", "E6_V4_M19", "v6:bounty/repositioned_bounty/e6_v4_m19", "overworld", "待核实"),
    ("S27", "bounty", "泽尔塔", "woc_remastered:zertar", "E6_V4_M21", "v6:bounty/repositioned_bounty/e6_v4_m21", "overworld", "woc_remastered:altar_of_endless_star"),
    # Classic Independent Side Faults (24)
    ("S01", "side_expedition", "沉降领主", "jerotesvillage:sediment_lord", "E6_C15", "v6:side/expedition/e6_c15", "jerotesvillage:second_round_world", "jerotesvillage:sediment_catacombs"),
    ("S02", "side_hunt", "加斯科因神父 / 兽化", "bloodandmadness:father_gascoigne", "E6_V4_S02", "v6:side/hunts/e6_v4_s02", "overworld", "血源完整遭遇入口（待核）"),
    ("S03", "side_hunt", "钢铁守护者", "mowziesmobs:ferrous_wroughtnaut", "E6_V4_S03", "v6:side/hunts/e6_v4_s03", "overworld", "mowziesmobs:wrought_chamber"),
    ("S04", "side_hunt", "霜冻巨兽", "mowziesmobs:frostmaw", "E6_V4_S04", "v6:side/hunts/e6_v4_s04", "overworld", "mowziesmobs:frostmaw_spawn"),
    ("S05", "side_hunt", "雕刻家·通臂大师", "mowziesmobs:sculptor", "E6_V4_S05", "v6:side/hunts/e6_v4_s05", "overworld", "mowziesmobs:monastery"),
    ("S06", "side_hunt", "太阳鸟·乌姆武提", "mowziesmobs:umvuthi", "E6_V4_S06", "v6:side/hunts/e6_v4_s06", "overworld", "mowziesmobs:umvuthana_grove"),
    ("S07", "side_hunt", "荒古守卫者", "legendary_monsters:ancient_guardian", "E6_V4_S07", "v6:side/hunts/e6_v4_s07", "overworld", "legendary_monsters:ancient_stronghold"),
    ("S08", "side_hunt", "海妖内拉基斯", "block_factorys_bosses:kraken", "E6_V4_S08", "v6:side/hunts/e6_v4_s08", "overworld", "block_factorys_bosses:kraken_ship"),
    ("S09", "side_hunt", "伊格尼斯 / 焰魔", "cataclysm:ignis", "E6_HUNT_ignis", "v6:side/hunts/e6_hunt_ignis", "minecraft:the_nether", "cataclysm:burning_arena"),
    ("S10", "side_hunt", "斯库拉（头号主线替补）", "cataclysm:scylla", "E6_HUNT_scylla", "v6:side/hunts/e6_hunt_scylla", "overworld", "cataclysm:acropolis"),
    ("S11", "side_hunt", "利维坦", "cataclysm:the_leviathan", "E6_HUNT_leviathan", "v6:side/hunts/e6_hunt_leviathan", "overworld", "cataclysm:sunken_city"),
    ("S12", "side_hunt", "先驱者", "cataclysm:the_harbinger", "E6_HUNT_harbinger", "v6:side/hunts/e6_hunt_harbinger", "overworld", "cataclysm:ancient_factory"),
    ("S13", "side_hunt", "远古遗魂", "cataclysm:ancient_remnant", "E6_HUNT_remnant", "v6:side/hunts/e6_hunt_remnant", "overworld", "cataclysm:cursed_pyramid"),
    ("S14", "side_hunt", "下界合金巨兽", "cataclysm:netherite_monstrosity", "E6_HUNT_monstrosity", "v6:side/hunts/e6_hunt_monstrosity", "minecraft:the_nether", "cataclysm:soul_black_smith"),
    ("S15", "side_hunt", "末影守卫", "cataclysm:ender_guardian", "E6_HUNT_ender_guardian", "v6:side/hunts/e6_hunt_ender_guardian", "minecraft:the_end", "cataclysm:ruined_citadel"),
    ("S16", "side_hunt", "暗夜巫妖", "bosses_of_mass_destruction:lich", "E6_V4_S16", "v6:side/hunts/e6_v4_s16", "overworld", "bosses_of_mass_destruction:lich_tower"),
    ("S17", "side_hunt", "下界铁掌", "bosses_of_mass_destruction:gauntlet", "E6_V4_S17", "v6:side/hunts/e6_v4_s17", "minecraft:the_nether", "bosses_of_mass_destruction:gauntlet_arena"),
    ("S18", "side_hunt", "黑曜巨石柱", "bosses_of_mass_destruction:obsidilith", "E6_V4_S18", "v6:side/hunts/e6_v4_s18", "minecraft:the_end", "bosses_of_mass_destruction:obsidilith_arena"),
    ("S19", "side_hunt", "虚空之花", "bosses_of_mass_destruction:void_blossom", "E6_V4_S19", "v6:side/hunts/e6_v4_s19", "overworld", "bosses_of_mass_destruction:void_blossom"),
    ("S20", "side_soul", "审判者古达", "slu:boss_gundyr", "E6_SOUL_boss_gundyr", "v6:side/souls/e6_soul_boss_gundyr", "overworld (arena)", "随机召唤券双池（野刷/封印石禁用）"),
    ("S21", "side_soul", "狼骑亚尔特留斯", "slu:boss_artorias", "E6_SOUL_boss_artorias", "v6:side/souls/e6_soul_boss_artorias", "overworld (arena)", "随机召唤券双池（野刷/封印石禁用）"),
    ("S22", "side_soul", "奴隶骑士盖尔", "slu:boss_gael", "E6_SOUL_boss_gael", "v6:side/souls/e6_soul_boss_gael", "overworld (arena)", "随机召唤券双池（野刷/封印石禁用）"),
    ("S23", "side_soul", "远古战士", "slu:boss_ancient_warrior", "E6_V4_S23", "v6:side/souls/e6_v4_s23", "overworld (arena)", "随机召唤券双池（野刷/封印石禁用）"),
    ("S24", "side_soul", "猎龙铠甲", "slu:boss_dragon_slayer_armour", "E6_V4_S24", "v6:side/souls/e6_v4_s24", "overworld (arena)", "随机召唤券双池（野刷/封印石禁用）"),
    # Mod 9 Reserved (4 groups)
    ("MOD9-HB", "mod9_reserved", "Hadean Breathe 三候选（Enforcer / Smasher / Blaster）", "hadean_breathe:hadean_enforcer", None, None, "minecraft:the_nether", "hadean_breathe:enforcer_arena / blackstone_temple (自然生成冻结)"),
    ("MOD9-BOD", "mod9_reserved", "龙之书（Book of Dragons）古翼龙巢", "bookofdragons:multi_species_reserved", None, None, "overworld", "bookofdragons:roost_barrens/cave/cliff/glade/wetland (自然生成冻结)"),
    ("MOD9-CS", "mod9_reserved", "Celestisynth（天神剑技）星陨名器断层", "celestisynth:star_weapons_reserved", None, None, "overworld / nether / end", "celestisynth biome modifiers (自然生成冻结)"),
    ("MOD9-STM", "mod9_reserved", "Super-Tier Magic（越界秘术残章）", "flametalisman:super_tier_reserved", None, None, "待核实", "无自然结构（保守配置已装，未开放任务获取）"),
]

# Known verified combat/summon details strictly from local docs/scripts
KNOWN_DETAILS = {
    "M01": {
        "traits": "高机动高频扑击与追击，适合作为 EF 闪避与短连段教学首猎（适用性仍待 E2 实机确认）。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "usage": "解锁收集家、锻造师、共生使三大专精起步指引；掉落爪材用于初阶猎装。",
        "biomes": "主世界指定林线商路磁石场地 svs:arenas/rhyza；末地原生栖地 monsterexpansion:rhyza_placement 保留",
        "summon": "主世界指定场地：开放 E6_V4_M01 后 /svs arena list 主手空手右击绑定磁石；末地原生栖地亦保留",
    },
    "M02": {
        "traits": "披覆古老沉积岩甲的重型荒野霸主，正面对撞极易吃亏，需绕侧输出。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "excluded": ["monsterexpansion:rakoth 附属部位实体"],
        "usage": "推动据点【一级驱动核心、基础箭塔、计数器、回收手套】初次部署。",
        "biomes": "主世界沙漠、恶地、风蚀恶地或疏林恶地（monsterexpansion:rakoth_placement）",
        "summon": "自然结构遭遇（无需额外召唤材料）",
    },
    "M03": {
        "traits": "荒漠雷电巨虫（碰撞箱 4×8），避免狭小地形作战。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "excluded": ["jerotesvillage:duneshockler_part"],
        "usage": "推进炮塔弹药/维修循环与匠魂进阶；解锁狩龙人、独立断层与日课线索。",
        "biomes": "主世界 #forge:is_desert 指定荒漠雷场 svs:arenas/duneshockler（5×5 实心地面 + 8 格净空）",
        "summon": "主世界指定场地：开放 E6_V4_M03 后主手空手右击绑定磁石（可重战）；备选原生方案为坚冰之炬选择沙行雷虫 + 3 朵粉红仙人掌花",
    },
    "M04": {
        "traits": "力量型重武器山岭军阀，忌连按贪刀耗空耐力。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "excluded": ["jerotesvillage:boss_show_entity"],
        "usage": "打通陆路矿区，开启 T1 精锐武库与匠魂高阶材料。",
        "biomes": "待核实（山地/山岭集市结构）",
        "summon": "结构遭遇（jerotesvillage:the_mountain_realm_kirmess，待核实内部触发块）",
    },
    "M05": {
        "traits": "高速武技立回战，与 M04 形成节奏反差。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "excluded": ["jerotesvillage:boss_show_entity"],
        "usage": "击溃古族封锁线，奖精锐技法选择书（v6_veteran）。",
        "biomes": "待核实（蛇龙训练场/瞭望塔）",
        "summon": "结构遭遇（具体召唤物如有待核实）",
    },
    "M06": {
        "traits": "巨型工程构造体，范围重砸与能量倾泻（严禁臆测飞行阶段）。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "usage": "拆解动力框架，拨付 3 级驱动核心并面临“升级防线 vs 先建研究台”战略抉择。",
        "biomes": "待核实（legendary_monsters:cloudy_temple，密度默认淡化）",
        "summon": "结构内唤醒（具体激活物品待核实）",
    },
    "M07": {
        "traits": "厚重类魂立回重卫，讲究格挡与闪避节奏。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "usage": "回收古迹武装与守军军备，推进中层真菌设施调查。",
        "biomes": "待核实",
        "summon": "结构遭遇（具体召唤/唤醒材料待核实）",
    },
    "M08": {
        "traits": "【阶段Ⅱ真相转折】冰海亡灵舰长；本包禁用 aquamirae 自然生成，通过主世界指定磁石场地挑战，可重复挑战。",
        "phases": "未记录强制二阶段切实体（具体血量阶段技能待实机确认）",
        "usage": "夺回航志揭破“折叠残界”真相，正式开启阶段Ⅲ与【无面抄录者】据点现身。",
        "biomes": "自然生成已禁用（#aquamirae:ice_maze=[]）；限定主世界指定场地 svs:arenas/cornelia",
        "summon": "无消耗召唤材料：开放 E6_V4_M08 后，主手空手右击绑定磁石触发（非和平、3×3 实心地面+7格净空）",
    },
    "M09": {
        "traits": "高规格 Epic Fight 人形拼刀战，节奏紧凑。",
        "phases": "人形快节奏对决（具体阶段切换待实机确认）",
        "usage": "正式引出“名册外异物”的身份冲突，并行开放余烬断层（M10–M12）与拒归断层（M14–M16）。",
        "biomes": "待核实",
        "summon": "结构/挑战入口（具体召唤材料待核实）",
    },
    "M10": {
        "traits": "焦土边境重甲炽焰骑士。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "usage": "撬开余烬断层第一道门栓，备齐防火整备。",
        "biomes": "待核实（block_factorys_bosses:underworld_arena）",
        "summon": "结构遭遇（具体激活物品待核实）",
    },
    "M11": {
        "traits": "大型空地烈焰巨龙，可利用远程打飞行目标 ×2 规则压制。",
        "phases": "空地切换（具体血量阶段待实机确认）",
        "usage": "夺火前哨核心战备来源。",
        "biomes": "待核实（block_factorys_bosses:dragon_tower）",
        "summon": "结构遭遇（具体激活物品待核实）",
    },
    "M12": {
        "traits": "兼具大范围烈焰法术与迅猛近战斩击；本包禁用强控/强回复铁魔法，靠近战与允许的增益破局。",
        "phases": "法术+近战混合阶段（具体阈值待实机确认）",
        "usage": "取得第一种真实可控劫火武装与王权材料；劫火军工实战判定仍待后续事件接入。",
        "biomes": "待核实（irons_spellbooks:citadel）",
        "summon": "铁魔法堡垒原生遭遇（具体唤醒条件待核实）",
    },
    "M14": {
        "traits": "死灵君王战，强调持续压迫与走位（不虚构复活机制）。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "usage": "收获高阶生存与共生养成补给。",
        "biomes": "待核实（dungeons_and_combat:the_ruins_of_kamath）",
        "summon": "结构遭遇（具体召唤物待核实）",
    },
    "M15": {
        "traits": "高机动光翼空地战（不虚构强制白昼机制）。",
        "phases": "空地机动切换（具体血量阈值待实机确认）",
        "usage": "折断虚妄永昼，获取高阶输出战备。",
        "biomes": "待核实（dungeons_and_combat:the_pantheon_of_sunleia）",
        "summon": "结构遭遇（具体召唤物待核实）",
    },
    "M16": {
        "traits": "【拒归断层·三】高强度魂系压迫战，名号合一仅计一场；碰撞箱 1.2×6.4；禁用自然生成，指定场地可重复挑战。",
        "phases": "具体技能阶段待实机确认（禁止编造时间操控按钮）",
        "usage": "打破时空狭缝，汇合至 M17 咒翼灵骸。",
        "biomes": "自然生成已禁用（melkors_keep biomes=[]）；限定主世界指定场地 svs:arenas/melkor",
        "summon": "无消耗召唤材料：开放 E6_V4_M16 后，主手空手右击绑定磁石触发（3×3 实心地面+7格净空）",
    },
    "M17": {
        "traits": "高机动灾变重型战，招式连贯抓翻滚极狠，受地面远程免疫保护。",
        "phases": "多段武器/灵骸连招（具体阈值待实机确认）",
        "usage": "旧世怨念总收束，击败后引出白瞳君王 Herobrine 初审。",
        "biomes": "待核实（cataclysm:frosted_prison 位于白名单）",
        "summon": "冰牢结构内原生激活（具体消耗物待核实）",
    },
    "LB01": {
        "traits": "【阶段Ⅲ压轴】地面剑士、瞬身反击、66% 符文形态、33% 狂暴与黑曜雷暴，限制附近飞行；二阶段凋灵骷髅可破坏地形。",
        "phases": "100%→66% 符文形态→33% 狂暴形态；终场动画结束授予原生胜利进度",
        "usage": "产出 Herobrine 之刃（已配置 EF greatsword）入 T0 武库，开启阶段Ⅳ。",
        "biomes": "无自然结构（任意开阔地表仪式触发；务必远离基地）",
        "summon": "gold_block ×9 + netherrack ×1 + redstone_torch ×4（原生祭坛仪式）",
        "warnings": ["限制附近飞行", "二阶段召唤物在 mobGriefing 下可能破坏地形，必须远离据点开战", "JAR 尚未独立安装验收"],
    },
    "M18": {
        "traits": "旧文明防卫前锋机甲，兼顾重火力弹幕与刚猛近战。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "usage": "获取旧文明战争主脑接入线索。",
        "biomes": "待核实（woc_remastered:mechanic_arena）",
        "summon": "结构/挑战入口（具体召唤材料待核实）",
    },
    "M20": {
        "traits": "超大型自律战争主脑，攻击判定宽广、破防迅猛。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "usage": "击毁瞬间触发《DLG-16》突发转折——实体 303 红字劫持终端信道。",
        "biomes": "待核实（legendary_monsters:space_station）",
        "summon": "空间站内原生唤醒（具体激活物待核实）",
    },
    "LB02": {
        "traits": "【机械篇神转折】悬浮镰手、分身与微型 303、追踪光束、可反弹火球、可打断“删除引导”，限制附近飞行；假聊天/删除台词属演出。",
        "phases": "多阶段分身/删除引导；终场动画结束授予原生胜利进度",
        "usage": "产出实体 303 之镰（已配置 EF scythe_x）与实体 303 兜帽入 T0 武库，夺回重火力控制权。",
        "biomes": "无自然结构（原生仪式触发）",
        "summon": "obsidian ×9 + redstone_block ×1 + soul_torch ×4 + writable_book ×1",
        "warnings": ["限制附近飞行", "假聊天与删除世界台词属原生演出，不删磁盘存档", "JAR 尚未独立安装验收"],
    },
    "M22": {
        "traits": "顶尖魂系王座决斗；碰撞箱 1.2×6.4；禁用自然生成，指定场地可重复挑战。",
        "phases": "具体技能阶段待实机确认",
        "usage": "撕开永夜封锁，打通前往剑圣亚尔特硫斯与母巢外围的最后走廊。",
        "biomes": "自然生成已禁用（tree_of_light biomes=[]）；限定主世界指定场地 svs:arenas/nightlord",
        "summon": "无消耗召唤材料：开放 E6_V4_M22 后，主手空手右击绑定磁石触发（3×3 实心地面+7格净空）",
    },
    "M23": {
        "traits": "纯粹 Epic Fight 剑戟对决（取普通正式版，排除 WIP/hard）。",
        "phases": "剑戟对决阶段（具体细节待实机确认）",
        "usage": "旧纪元最后清醒者的见证，送你迈向界域戍卫与边界。",
        "biomes": "待核实",
        "summon": "正式挑战入口（具体召唤材料待核实）",
    },
    "M24": {
        "traits": "重压终盘守门战（不设维度硬门禁）。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "usage": "击溃后边界地形骤现漆黑空白，引出 LB03 虚无抹消者 Null。",
        "biomes": "待核实（eeeabsmobs:coreforge_ruins）",
        "summon": "核心熔铸遗迹原生触发（具体激活物待核实）",
    },
    "LB03": {
        "traits": "【母巢前最终门槛】暂时移除玩家物品与地表方块（有返还路径）、撤销位置、复制地面、黑雾与三阶段反向贴近安全圈、限制附近飞行。",
        "phases": "三阶段含安全圈倒计时贴近与图腾反制；终场动画结束授予原生胜利进度",
        "usage": "打散空白抢回现实战场，开启 M25 腐败母巢总攻整备。",
        "biomes": "无自然结构（原生仪式触发）",
        "summon": "name_tag ×1 + anvil ×1（原生仪式触发）",
        "warnings": ["三阶段首次检测到携带不死图腾会触发定身与逐枚吞噬反制，战前必须把图腾存入后方安全箱", "空出背包格以防物品返还溢出掉落", "限制附近飞行", "JAR 尚未独立安装验收"],
    },
    "M25": {
        "traits": "受控有限波次总攻战役（含 spore:proto），地面阶段受地面远程免疫保护。",
        "phases": "有限波次攻坚 + 终段核心摧毁（具体波次参数待正式事件实装）",
        "excluded": ["普通野外击杀 spore:proto"],
        "usage": "彻底截断大陆腐败源头，触发尘封的终末归档程序与第一块草地。",
        "biomes": "受控攻坚事件场地（非自然结构）",
        "summon": "待正式受控攻坚事件实装（禁止普通野外 proto 替代）",
    },
    "LB04": {
        "traits": "【残界合法性终审】创造者/建筑师/创造形态三重考验，地柱机关、铁巨像、悬空火力与 /fill 安全格，限制附近飞行。",
        "phases": "三形态完整终场；终场动画结束授予原生胜利进度",
        "usage": "产出创世之镐（T0 工程工具位），造界者正式撤回归档令并揭晓大圣残躯真相。",
        "biomes": "无自然结构（原生仪式触发）",
        "summon": "gold_block ×8 + grass_block ×1 + enchanted_golden_apple ×1",
        "warnings": ["限制附近飞行", "创世之镐定位为 T0 工程工具位，非最高 DPS 武器", "JAR 尚未独立安装验收"],
    },
    "M26": {
        "traits": "【全作终章】自研 Epic Fight 20.14.17 专属双阶段连战终极试炼。",
        "phases": "两阶段连战判胜（一阶段倒地或形态移除均不算通关）",
        "excluded": ["一阶段倒地或形态移除"],
        "usage": "大圣残躯战意得偿化散，托付齐天武意与金身本源，残界正式迈入新纪元。",
        "biomes": "待核实（界边正式工程入口尚未开放）",
        "summon": "待正式双阶段工程实装",
    },
    "S01": {
        "traits": "【另一轮天空】位于独立二轮维度的沉降墓穴领主，绝不卡主线。",
        "phases": "未见官方多阶段记录（待实机确认）",
        "usage": "带回异域袍布与高阶材料；须实际返回主世界方算返航。",
        "biomes": "jerotesvillage:second_round_world 维度内的沉降墓穴",
        "summon": "backpack + second_round_world_key 入二轮 → 寻获地图定位沉降墓穴 → 领主棺原生交互",
    },
    "S02": {
        "traits": "血源老猎人两阶段堕落战（人形 → 兽化，同一遭遇仅计一场），受地面远程免疫保护。",
        "phases": "一阶段人形 father_gascoigne → 二阶段兽化 gascoigne_beast",
        "excluded": ["一阶段人形退场/变身移除不算胜利", "未由同队击中人形的孤立兽形不计", "其他队收尾不计"],
        "usage": "高阶血源兵器收藏与共生镜像剧情体验。",
        "biomes": "主世界（具体生成条件随模组原生）",
        "summon": "主仓维持 pending；可选场次试装包（tools/svs_fieldtest/svs_encounters.js + SvS-Encounters-FTB6.1.zip）已实现两阶段归属判胜",
    },
}


def main() -> None:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    rankings = json.loads(RANKINGS_PATH.read_text(encoding="utf-8"))
    v5_dossiers = json.loads(V5_DOSSIERS_PATH.read_text(encoding="utf-8"))
    lb_data = json.loads(LB_PATH.read_text(encoding="utf-8"))
    qb = json.loads(QB_PATH.read_text(encoding="utf-8"))

    ent_by_id = {e["id"]: e for e in summary["entities"]}
    bc_by_id = {b["id"]: b for b in summary["boss_candidates"]}
    qb_by_key = {q["key"]: q for q in qb["quests"]}

    # Index structures from 结构资源索引.csv
    struct_by_id = {}
    with STRUCT_CSV_PATH.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            struct_by_id[row["id"]] = row

    # Index loot items by loot key & namespace
    loot_by_table = {}
    for e in rankings["entries"]:
        for lt in e.get("loot", []):
            loot_by_table.setdefault(lt, []).append({
                "item_id": e["id"],
                "name": e["name"],
                "tier": e["tier"],
                "kind": e["kind"],
            })

    # Legendary Bosses stats lookup
    lb_by_key = {b["key"]: b for b in lb_data["bosses"]}

    # Helper for ranged ground immunity matching svs_damage.js
    def check_ranged_ground_immunity(entity_id: str) -> dict:
        if entity_id.startswith(("cataclysm:", "bosses_of_mass_destruction:", "slu:boss_")) or entity_id in (
            "spore:proto", "bloodandmadness:cleric_beast", "bloodandmadness:father_gascoigne",
            "bloodandmadness:gascoigne_beast", "bloodandmadness:micolash",
        ):
            return {
                "immune_when_grounded": True,
                "airborne_or_water_mult": 2.0,
                "rule_source": "kubejs/startup_scripts/svs_damage.js (RP_IMMUNE_PREFIX / RP_IMMUNE_EXACT)",
            }
        return {
            "immune_when_grounded": False,
            "ground_ranged_mult": 0.5,
            "airborne_or_water_mult": 2.0,
            "rule_source": "kubejs/startup_scripts/svs_damage.js (通用远程方向结算)",
        }

    compendium = []
    for slot, role, name_zh, eid, ftb_key, v6_qid, dim, struct_hint in BOSS_ROSTER:
        ns = eid.split(":")[0]
        ent = ent_by_id.get(eid, {})
        bc = bc_by_id.get(eid, {})
        q = qb_by_key.get(ftb_key, {}) if ftb_key else {}
        kd = KNOWN_DETAILS.get(slot, {})
        v5_d = v5_dossiers.get(slot, {})

        unverified = []
        evidence = {}

        # Historical static stats
        if eid.startswith("legendarybosses:"):
            lb_k = {"LB01": "herobrine", "LB02": "entity_303", "LB03": "null", "LB04": "notch"}[slot]
            lb_obj = lb_by_key[lb_k]
            hist_stats = {
                "hp": lb_obj["hp"],
                "armor": lb_obj["armor"],
                "attack": lb_obj["damage"],
                "basis": "Legendary Bosses 0.6.1 JAR 构造初值 + MODDED 档配置（非本包运行时实测）",
            }
            evidence["historical_static_stats"] = "docs/data/legendary_bosses_20261018.json"
            if lb_obj.get("phases"):
                kd = {**kd, "phases": " | ".join(lb_obj["phases"])}
            if lb_obj.get("ritual"):
                kd = {**kd, "summon": " | ".join(lb_obj["ritual"])}
        elif ent:
            hist_stats = {
                "hp": ent.get("hp"),
                "armor": ent.get("armor"),
                "attack": ent.get("attack"),
                "basis": "2026-10-16 历史静态表快照（仅作参考，非当前运行态平衡实测）",
            }
            evidence["historical_static_stats"] = "docs/data/制作资料汇总.json"
        else:
            hist_stats = {"hp": "待核实", "armor": "待核实", "attack": "待核实", "basis": "本地采样表暂无该实体静态数值"}
            unverified.append("historical_static_stats")

        # Acquisition mode
        if slot in ("M08", "M16", "M22"):
            mode = "designated_arena_repeatable"
            nat_spawn = False
            repeatable = True
            locator = "/svs arena list 查询主世界绑定磁石坐标（自然生成禁用）"
            evidence["arena_mechanics"] = "kubejs/server_scripts/svs_challenges.js & tools/build_svs_arenas.py"
        elif slot in ("M01", "M03"):
            mode = "designated_arena_with_native_fallback"
            nat_spawn = True
            repeatable = True
            locator = "/svs arena list 查询主世界指定磁石场地（同时保留原生途径）"
            evidence["arena_mechanics"] = "kubejs/server_scripts/svs_challenges.js & tools/build_svs_arenas.py"
        elif slot in ("LB01", "LB02", "LB03", "LB04"):
            mode = "summon_ritual"
            nat_spawn = False
            repeatable = True
            locator = "无结构（原生仪式方块召唤）"
            evidence["summon_materials"] = "docs/data/legendary_bosses_20261018.json & docs/questbook_v2.json"
        elif role == "side_soul":
            mode = "dual_pool_summon_ticket"
            nat_spawn = False
            repeatable = True
            locator = "日课池与悬赏池每队每池 24h 首胜随机召唤券（封印石已禁用）"
            evidence["dual_pool"] = "docs/HANDOVER.md (2026-10-04/10-11 裁决) & kubejs/server_scripts/svs_spawn_control.js"
        elif slot in ("M25", "M26", "S02"):
            mode = "controlled_event_pending"
            nat_spawn = False
            repeatable = False if slot == "M26" else True
            locator = "待正式受控事件/工程实装"
            unverified.append("exact_event_entry_and_arena")
        elif role == "mod9_reserved":
            mode = "frozen_worldgen_pending_entry"
            nat_spawn = False
            repeatable = False
            locator = "待地图/EF 交付受控取得链（自然生成已由 svs_mods9_freeze 冻结）"
            evidence["worldgen_freeze"] = "docs/data/模组9入包清单_2026-10-31.json"
            unverified.append("controlled_acquisition_chain")
        elif slot == "S01":
            mode = "dimension_expedition"
            nat_spawn = True
            repeatable = True
            locator = "二轮钥匙入 jerotesvillage:second_round_world → 沉降墓穴地图"
            evidence["acquisition"] = "docs/questbook_v2.json (E6_C09..E6_C15)"
        else:
            mode = "natural_structure"
            nat_spawn = True
            repeatable = True
            locator = "探险家指南针（制图师 15 残魂）或沿路网探索对应结构"
            evidence["locator"] = "kubejs/server_scripts/trade_guarantee.js"

        # Structure verification
        struct_ids = []
        for token in [s.strip() for s in struct_hint.split("/")]:
            clean_tok = token.split(" ")[0]
            if ":" in clean_tok and clean_tok in struct_by_id:
                struct_ids.append(clean_tok)
        if not struct_ids and v5_d.get("structure") and v5_d["structure"] in struct_by_id:
            struct_ids.append(v5_d["structure"])
        if struct_ids:
            evidence["structure_ids"] = "docs/data/结构资源索引.csv"
        elif mode == "natural_structure":
            unverified.append("structure_ids")

        # Biomes
        biomes = kd.get("biomes", "待核实")
        if biomes == "待核实":
            unverified.append("biomes")
        else:
            evidence["biomes"] = "config/openloader/data/svs/ 或 既有世界观/结构记录"

        # Summon materials
        summon_mat = kd.get("summon", "待核实（若该模组结构内需专属祭坛/唤醒物，待实机核验）")
        if "待核实" in summon_mat:
            unverified.append("summon_materials")

        # Verified drops lookup
        verified_drops = []
        if slot in ("LB01", "LB02", "LB03", "LB04"):
            lb_item_meta = {
                "herobrine_greatsword": ("legendarybosses:herobrine_greatsword", "Herobrine 之刃", "T0", "weapon"),
                "entity_303_scythe": ("legendarybosses:entity_303_scythe", "实体 303 之镰", "T0", "weapon"),
                "entity_303_hood": ("legendarybosses:entity_303_hood", "实体 303 兜帽", "T0", "armor"),
                "creation_pickaxe": ("legendarybosses:creation_pickaxe", "创世之镐", "T0", "tool"),
            }
            for it_key in lb_data["obtained_items"]:
                if (slot == "LB01" and "herobrine" in it_key) or (slot == "LB02" and "303" in it_key) or (slot == "LB04" and "creation" in it_key):
                    iid, iname, itier, ikind = lb_item_meta[it_key]
                    verified_drops.append({"item_id": iid, "name": iname, "tier": itier, "kind": ikind, "source": "legendary_bosses_20261018.json"})
            if slot == "LB03":
                verified_drops.append({"item_id": "none_in_t0_arsenal", "name": "无入库T0独有兵装（战场返还与母巢入口解锁）", "tier": "N/A", "kind": "progression", "source": "Legendary_Bosses_审查与入包_2026-10-18.md"})
        else:
            ent_short = eid.split(":")[1]
            for lt_key, items in loot_by_table.items():
                if lt_key.startswith(f"{ns}:entities/{ent_short}"):
                    for it in items:
                        verified_drops.append({**it, "source": f"questbook_v6_rankings.json ({lt_key})"})
        if not verified_drops:
            if v5_d.get("icon_candidate") and v5_d["icon_candidate"] != "minecraft:nether_star":
                verified_drops.append({"item_id": v5_d["icon_candidate"], "name": "关联线索物/战利品图标候选（具体掉率待实测）", "tier": "待核实", "kind": "candidate", "source": "questbook_v5_boss_dossiers.json"})
            else:
                unverified.append("verified_drops")
        else:
            evidence["verified_drops"] = "docs/data/questbook_v6_rankings.json / legendary_bosses_20261018.json"

        # EF adaptation status
        if slot == "M26":
            ef_status = "自研 Epic Fight 20.14.17 专属双阶段设计（正式工程待验收）"
        elif eid.startswith("legendarybosses:"):
            ef_status = "Geo 实体原生 AI 与动作控制器（无 EF MobPatch，支持基础 EF 攻击，格挡/处决待 E1-E2 实测）"
        elif bc and bc.get("patch_refs"):
            ef_status = f"存在包内资源参考：{bc['patch_refs'][:2]}（实际格挡/处决仍待实机验收）"
        else:
            ef_status = "待核实（无假定全适配承诺，遵照 docs/EF适配现状与动画管线.md）"
            unverified.append("ef_adaptation_status")

        # Victory criterion
        if q.get("tasks"):
            t0 = q["tasks"][0]
            if t0["kind"] == "advancement":
                vic = f"原生进度触发：{t0['target']}"
            elif t0["kind"] == "kill":
                vic = f"FTB KillTask：{t0['target']} ×{t0['count']}"
            elif t0["kind"] == "pending":
                vic = f"Pending 事件：{t0['target']}（尚待实装，禁手动跳过）"
            else:
                vic = str(t0)
        else:
            vic = "待接入任务后定型"

        # Verification status
        if mode in ("controlled_event_pending", "frozen_worldgen_pending_entry") or eid.startswith("legendarybosses:"):
            v_status = "pending_entry_or_install"
        elif unverified:
            v_status = "partial_pending_runtime"
        else:
            v_status = "verified_static"

        phases_txt = kd.get("phases", "待核实（本地资料未记录详细阶段血量阈值）")
        if "待核实" in phases_txt:
            unverified.append("phase_transitions")

        entry = {
            "boss_id": f"svs:boss/{slot.lower().replace('-', '_')}",
            "slot": slot,
            "role": role,
            "name_zh": name_zh,
            "entity_id": eid,
            "mod_namespace": ns,
            "excluded_entities": kd.get("excluded", []),
            "ftb_v61_quest_key": ftb_key,
            "v6_quest_id": v6_qid,
            "victory_criterion": vic,
            "acquisition_and_entry": {
                "mode": mode,
                "natural_spawn_enabled": nat_spawn,
                "dimension": dim,
                "structure_ids": struct_ids if struct_ids else ([struct_hint] if "待核实" not in struct_hint else ["待核实"]),
                "biomes": biomes,
                "summon_materials": summon_mat,
                "repeatable": repeatable,
                "locator_method": locator,
            },
            "combat_profile": {
                "historical_static_stats": hist_stats,
                "ranged_ground_immunity": check_ranged_ground_immunity(eid),
                "phase_transitions": phases_txt,
                "combat_traits": kd.get("traits", q.get("text", ["待实机看样补充"])[2] if len(q.get("text", [])) > 2 else "待实机看样补充"),
                "ef_adaptation_status": ef_status,
                "hazards_and_warnings": kd.get("warnings", []),
            },
            "loot_and_usage": {
                "verified_drops": verified_drops,
                "downstream_usage": kd.get("usage", "计入对应武库全鉴/支线军资或战利品收集，绝不卡主线。"),
            },
            "verification_status": v_status,
            "unverified_fields": sorted(set(unverified)),
            "field_evidence": evidence,
        }
        compendium.append(entry)

    # Write boss_compendium_v6.json
    (OUT_DIR / "boss_compendium_v6.json").write_text(
        json.dumps({"schema_version": "v6-1.0", "count": len(compendium), "bosses": compendium}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Write arena_challenges_v6.json (exact sync with GPT's svs_challenges.js & build_svs_arenas.py)
    arenas_doc = {
        "schema_version": "v6-1.0",
        "controller_script": "kubejs/server_scripts/svs_challenges.js",
        "arena_builder_script": "tools/build_svs_arenas.py",
        "shared_rules": {
            "natural_spawn_policy": "cornelia / melkor / nightlord 维持禁用自然生成；rhyza（保留末地原生）与 duneshockler（保留坚冰之炬）亦纳入主世界指定场地重战",
            "dimension": "minecraft:overworld",
            "trigger_block": "minecraft:lodestone",
            "trigger_action": "主手空手右键已绑定的磁石",
            "unlock_condition": "对应 Boss 的 FTB KillTask 已开放（canStartTasks）或已完成（isCompleted）",
            "repeatable": True,
            "peaceful_forbidden": True,
            "collision_clearance": "出生点（磁石偏移 ±12 格）常规 3×3 实心可支撑地面 + 7 格净空（rhyza/cornelia/melkor/nightlord）；沙行雷虫（duneshockler）须 5×5 地面 + 8 格净空 + #forge:is_desert",
            "victory_and_cooldown_unlock": "execute summon 保留原模组 finalizeSpawn 并加唯一标签 svs_arena_<id>_<attempt>；仅该实体死亡后释放 active 占用（支持 /svs arena recover 恢复异常）",
            "player_commands": ["/svs arena list"],
            "op_commands": [
                "/svs arena bind <rhyza|duneshockler|cornelia|melkor|nightlord> <north|east|south|west>",
                "/svs arena status",
                "/svs arena unbind <boss_id>",
                "/svs arena recover <boss_id>",
            ],
        },
        "arenas": [
            {
                "arena_id": "rhyza",
                "slot": "M01",
                "name_zh": "锐爪兽",
                "entity_id": "monsterexpansion:rhyza",
                "structure_nbt": "config/openloader/data/svs/data/svs/structures/arenas/rhyza.nbt",
                "footprint": "45×18×45",
                "natural_spawn_enabled": True,
                "spawn_radius": 1,
                "spawn_height": 7,
                "desert_required": False,
                "worldgen_disable_evidence": "未禁用；保留末地原生栖地，同时提供主世界林线商路指定场地",
                "architecture_theme": "林线商路与三道爪痕：旧马车道、云杉木桥、三道镶嵌荧光格爪痕与路旁残损篷车。",
                "narrative_role": "阶段Ⅰ村外首猎：为新档提供不依赖末地传送门的主世界稳定首猎场地。",
            },
            {
                "arena_id": "duneshockler",
                "slot": "M03",
                "name_zh": "沙行雷虫",
                "entity_id": "jerotesvillage:duneshockler",
                "structure_nbt": "config/openloader/data/svs/data/svs/structures/arenas/duneshockler.nbt",
                "footprint": "45×18×45",
                "natural_spawn_enabled": True,
                "spawn_radius": 2,
                "spawn_height": 8,
                "desert_required": True,
                "worldgen_disable_evidence": "未禁用；保留坚冰之炬 + 3 朵粉红仙人掌花原生途径，主世界荒漠指定场地须在 #forge:is_desert 内",
                "architecture_theme": "干涸古沙海与琉璃雷痕：沙石平地、青蓝折线雷印、半埋白石巨骨肋拱与红砂岩风蚀石柱。",
                "narrative_role": "阶段Ⅰ终战：使玩家无需先去二轮世界紫色沙漠即可在主世界完成 M03 并重复刷取战利品。",
            },
            {
                "arena_id": "cornelia",
                "slot": "M08",
                "name_zh": "船长科妮莉亚亡灵",
                "entity_id": "aquamirae:captain_cornelia",
                "structure_nbt": "config/openloader/data/svs/data/svs/structures/arenas/cornelia.nbt",
                "footprint": "45×18×45",
                "natural_spawn_enabled": False,
                "spawn_radius": 1,
                "spawn_height": 7,
                "desert_required": False,
                "worldgen_disable_evidence": "config/openloader/data/svs/data/aquamirae/tags/worldgen/biome/ice_maze.json (replace=true, values=[])",
                "architecture_theme": "冰封困航沉船甲板：云杉与深色橡木船壳、中央平滑石英与暗海晶石罗盘玫瑰、撕裂蓝白双帆、浮冰与船尾魂灯长廊。",
                "narrative_role": "阶段Ⅱ真相收口战：击败后解析冰海航志，首次揭破折叠残界真相。",
            },
            {
                "arena_id": "melkor",
                "slot": "M16",
                "name_zh": "Melkor·抹消时间者",
                "entity_id": "souls_like_bosses:melkor",
                "structure_nbt": "config/openloader/data/svs/data/svs/structures/arenas/melkor.nbt",
                "footprint": "45×18×45",
                "natural_spawn_enabled": False,
                "spawn_radius": 1,
                "spawn_height": 7,
                "desert_required": False,
                "worldgen_disable_evidence": "config/openloader/data/svs/data/souls_like_bosses/worldgen/structure/melkors_keep.json (biomes=[])",
                "architecture_theme": "碎裂时盘竞技场：深板岩同心圆地面、涂蜡切制铜圈与两道断折指针、十二座高低残缺的玄武岩与蛙明灯计时石柱。",
                "narrative_role": "阶段Ⅲ拒归断层压轴：击碎试图抹消时间以逃避归档的古老存在。",
            },
            {
                "arena_id": "nightlord",
                "slot": "M22",
                "name_zh": "暗夜领主",
                "entity_id": "souls_like_bosses:nightlord",
                "structure_nbt": "config/openloader/data/svs/data/svs/structures/arenas/nightlord.nbt",
                "footprint": "45×18×45",
                "natural_spawn_enabled": False,
                "spawn_radius": 1,
                "spawn_height": 7,
                "desert_required": False,
                "worldgen_disable_evidence": "config/openloader/data/svs/data/souls_like_bosses/worldgen/structure/tree_of_light.json (biomes=[])",
                "architecture_theme": "永夜八角黑石庭院：磨制黑石棋盘与紫陶长廊、地面新月徽记、两侧哭泣黑曜石尖拱窗与北端高台黑曜石王座。",
                "narrative_role": "阶段Ⅳ破夜决斗：撕开永恒暗幕，打通前往剑圣亚尔特硫斯与母巢边界的最后走廊。",
            },
        ],
    }
    (OUT_DIR / "arena_challenges_v6.json").write_text(json.dumps(arenas_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    # Write exploration_regions_v6.json
    exploration_doc = {
        "schema_version": "v6-1.0",
        "worldgen_policy": "冻结既有 worldgen；非白名单探索结构维持 StructureDensityRules 默认淡化（切比雪夫 5 区块 ≈80 格最多 1 座）。",
        "dimensions": [
            {
                "dimension_id": "minecraft:overworld",
                "name_zh": "主世界（折叠残界本体）",
                "role": "承载全部主线（M01–M26）、四传说仪式、三座指定场地、大部分独立断层与据点围城。",
                "density_whitelist_structures": [
                    "symbiote:meteor_crash (400-800 环带)",
                    "cataclysm:soul_black_smith / burning_arena / ruined_citadel / ancient_factory / sunken_city / cursed_pyramid / frosted_prison / acropolis",
                    "pladailyboss:colosseum_arena / skyarena:sky_arena / skyarena:ice_arena",
                    "spore:cathedral / hospital / prison / lab / military_camp",
                    "inqui:tower / underground / entrance / arena",
                ],
                "blacklisted_structures": [
                    "minecraft:shipwreck / shipwreck_beached / mineshaft / mineshaft_mesa",
                    "bettermineshafts 全部 13 个矿井变体",
                ],
            },
            {
                "dimension_id": "minecraft:the_nether",
                "name_zh": "下界断层",
                "role": "承载部分余烬与灾变/BOMD 挑战（如 S09 焰魔、S14 下界合金巨兽、S17 下界铁掌、M12 关联线索）；不设强制维度门禁。",
            },
            {
                "dimension_id": "minecraft:the_end",
                "name_zh": "末地断层",
                "role": "承载末地独立断层（S15 末影守卫、S18 黑曜巨石柱）；不设强制维度门禁。",
            },
            {
                "dimension_id": "jerotesvillage:second_round_world",
                "name_zh": "二轮天空（独立异域）",
                "role": "悬在主世界缝隙外的独立支线维度，仅承载 S01 沉降领主远征，绝不卡主线。",
            },
        ],
        "disabled_natural_spawns_and_worldgen": [
            {"target": "aquamirae", "scope": "ice_maze 生物群系标签为空", "replacement": "svs:arenas/cornelia 指定场地"},
            {"target": "souls_like_bosses", "scope": "melkors_keep / tree_of_light biomes=[]", "replacement": "svs:arenas/melkor 与 svs:arenas/nightlord 指定场地"},
            {"target": "slu", "scope": "36 个 biome_modifier 全禁野刷；封印石禁用", "replacement": "日课+悬赏双池 24h 首胜随机召唤券"},
            {"target": "silence_s_defense_tower", "scope": "3 个野外敌对炮塔 biome_modifier 禁刷", "replacement": "玩家亲手制造友方据点炮塔"},
            {"target": "iss_elden_ring", "scope": "add_glintstone_cave type=forge:none 禁用", "replacement": "保留法术/附魔研习"},
            {"target": "mod9 (bookofdragons / celestisynth / hadean_breathe)", "scope": "svs_mods9_freeze 冻结 8 结构与 6 矿物/地表 biome_modifier", "replacement": "待地图与 EF 交付后按受控入口接入"},
        ],
    }
    (OUT_DIR / "exploration_regions_v6.json").write_text(json.dumps(exploration_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    # Write readable Markdown guide
    lines = [
        "# SvS v6 全量 Boss 与探索核实档案",
        "",
        "> **核实铁律**：所有维度、结构、召唤材料、免疫规则与战利品均来自仓库静态数据、OpenLoader 数据包与 KubeJS 脚本实证；凡本地无可靠证据的字段一律明确标注 **`待核实`**，严禁编造。",
        "",
        "## 一、五处指定场地挑战点（同步 `kubejs/server_scripts/svs_challenges.js` & `tools/build_svs_arenas.py`）",
        "",
        "| 场地 ID | Boss | 实体键 | 建筑 NBT | 自然生成 | 开放与重战规则 |",
        "|---|---|---|---|---|---|",
    ]
    for ar in arenas_doc["arenas"]:
        nat_txt = "保留原生备用途径" if ar["natural_spawn_enabled"] else "禁用"
        extra = "（须位于 `#forge:is_desert` 且 5×5+8 净空）" if ar["desert_required"] else ""
        lines.append(f"| `{ar['arena_id']}` | **{ar['name_zh']}**（{ar['slot']}） | `{ar['entity_id']}` | `{ar['structure_nbt']}` | {nat_txt} | 任务开放/完成后，主世界`/svs arena list`空手右击绑定磁石无限重复挑战{extra} |")

    lines.extend([
        "",
        "## 一点五、可选场次试装（`tools/svs_fieldtest/svs_encounters.js` / `SvS-Encounters-FTB6.1.zip`）",
        "",
        "- `E6_V4_S02`（加斯科因两阶段）：主仓暂为 `pending`，试装包验证同队击中人形后击败同场转化兽形可结算。",
        "- `E6_B06`（地面斗兽场 `DailyBoss`）：主仓暂为 `pending`，试装包核对 `KeyEntity` 所持 `SummonedMobUUID` 清空并进入 `DISABLED` 冷却后结算。",
        "- `E6_B08`（天空祭坛 `SkyArena`）：主仓暂为 `pending`，试装包核对本人起战、清怪并完成原生难度递增结算（含自动连战完结）。",
    ])

    lines.extend([
        "",
        "## 二、全量 Boss 核实总表（60 席：主线 27 ＋ 圣龙 2 ＋ 悬赏 3 ＋ 经典断层 24 ＋ 模组九预留 4）",
        "",
        "| 编号 | 角色 | 名称 | 实体 ID | 获取/挑战方式 | 地面远程免疫 | 核实状态 | 待核实字段 |",
        "|---|---|---|---|---|---|---|---|",
    ])
    for b in compendium:
        imm = "免疫(×0)" if b["combat_profile"]["ranged_ground_immunity"]["immune_when_grounded"] else "半伤(×0.5)"
        unv = "、".join(b["unverified_fields"]) if b["unverified_fields"] else "无"
        lines.append(
            f"| `{b['slot']}` | {b['role']} | **{b['name_zh']}** | `{b['entity_id']}` | "
            f"{b['acquisition_and_entry']['mode']} | {imm} | `{b['verification_status']}` | {unv} |"
        )
    (GUIDE_DIR / "BOSS_EXPLORATION_GUIDE_v6.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Built Phase 2 Boss Compendium: total={len(compendium)}, arenas={len(arenas_doc['arenas'])}, dimensions=4")


if __name__ == "__main__":
    main()
