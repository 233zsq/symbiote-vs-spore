# SvS v6 全量 Boss 与探索核实档案

> **核实铁律**：所有维度、结构、召唤材料、免疫规则与战利品均来自仓库静态数据、OpenLoader 数据包与 KubeJS 脚本实证；凡本地无可靠证据的字段一律明确标注 **`待核实`**，严禁编造。

## 一、五处指定场地挑战点（同步 `kubejs/server_scripts/svs_challenges.js` & `tools/build_svs_arenas.py`）

| 场地 ID | Boss | 实体键 | 建筑 NBT | 自然生成 | 开放与重战规则 |
|---|---|---|---|---|---|
| `rhyza` | **锐爪兽**（M01） | `monsterexpansion:rhyza` | `config/openloader/data/svs/data/svs/structures/arenas/rhyza.nbt` | 保留原生备用途径 | 任务开放/完成后，主世界`/svs arena list`空手右击绑定磁石无限重复挑战 |
| `duneshockler` | **沙行雷虫**（M03） | `jerotesvillage:duneshockler` | `config/openloader/data/svs/data/svs/structures/arenas/duneshockler.nbt` | 保留原生备用途径 | 任务开放/完成后，主世界`/svs arena list`空手右击绑定磁石无限重复挑战（须位于 `#forge:is_desert` 且 5×5+8 净空） |
| `cornelia` | **船长科妮莉亚亡灵**（M08） | `aquamirae:captain_cornelia` | `config/openloader/data/svs/data/svs/structures/arenas/cornelia.nbt` | 禁用 | 任务开放/完成后，主世界`/svs arena list`空手右击绑定磁石无限重复挑战 |
| `melkor` | **Melkor·抹消时间者**（M16） | `souls_like_bosses:melkor` | `config/openloader/data/svs/data/svs/structures/arenas/melkor.nbt` | 禁用 | 任务开放/完成后，主世界`/svs arena list`空手右击绑定磁石无限重复挑战 |
| `nightlord` | **暗夜领主**（M22） | `souls_like_bosses:nightlord` | `config/openloader/data/svs/data/svs/structures/arenas/nightlord.nbt` | 禁用 | 任务开放/完成后，主世界`/svs arena list`空手右击绑定磁石无限重复挑战 |

## 一点五、可选场次试装（`tools/svs_fieldtest/svs_encounters.js` / `SvS-Encounters-FTB6.1.zip`）

- `E6_V4_S02`（加斯科因两阶段）：主仓暂为 `pending`，试装包验证同队击中人形后击败同场转化兽形可结算。
- `E6_B06`（地面斗兽场 `DailyBoss`）：主仓暂为 `pending`，试装包核对 `KeyEntity` 所持 `SummonedMobUUID` 清空并进入 `DISABLED` 冷却后结算。
- `E6_B08`（天空祭坛 `SkyArena`）：主仓暂为 `pending`，试装包核对本人起战、清怪并完成原生难度递增结算（含自动连战完结）。

## 二、全量 Boss 核实总表（60 席：主线 27 ＋ 圣龙 2 ＋ 悬赏 3 ＋ 经典断层 24 ＋ 模组九预留 4）

| 编号 | 角色 | 名称 | 实体 ID | 获取/挑战方式 | 地面远程免疫 | 核实状态 | 待核实字段 |
|---|---|---|---|---|---|---|---|
| `M01` | main | **锐爪兽** | `monsterexpansion:rhyza` | designated_arena_with_native_fallback | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status |
| `M02` | main | **岩壳巨兽** | `monsterexpansion:rakoth` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status |
| `M03` | main | **沙行雷虫** | `jerotesvillage:duneshockler` | designated_arena_with_native_fallback | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status |
| `ECOLOGY-1` | ecology | **蓑鲉龙** | `saintsdragons:volitans` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials、verified_drops |
| `ECOLOGY-2` | ecology | **噬焰龙** | `saintsdragons:ignivorus` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials、verified_drops |
| `M04` | main | **镇山大王** | `jerotesvillage:tyrant_of_the_mountain_realm` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `M05` | main | **蛇龙执战者** | `jerotesvillage:serpon_combat_executer` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `M06` | main | **云筑魔像** | `legendary_monsters:cloud_golem` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `M07` | main | **无名守卫者** | `eeeabsmobs:nameless_guardian` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、structure_ids、summon_materials |
| `M08` | main | **船长科妮莉亚亡灵** | `aquamirae:captain_cornelia` | designated_arena_repeatable | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、historical_static_stats |
| `M09` | main | **赤色猎手·布莱德** | `nightfall_invade:scarlet_hunter` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、summon_materials |
| `M10` | main | **下界骑士·赫尔瓦** | `block_factorys_bosses:underworld_knight` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `M11` | main | **炼狱飞龙·阿什洛德** | `block_factorys_bosses:infernal_dragon` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `M12` | main | **提洛斯回响·原初受火者** | `irons_spellbooks:fire_boss` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `M14` | main | **冥骸之主·卡玛斯** | `dungeons_and_combat:kamath` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `M15` | main | **永昼之翼·苏蕾娅** | `dungeons_and_combat:sunleia` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `M16` | main | **Melkor·抹消时间者** | `souls_like_bosses:melkor` | designated_arena_repeatable | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、historical_static_stats |
| `M17` | main | **咒翼灵骸** | `cataclysm:maledictus` | natural_structure | 免疫(×0) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `LB01` | main | **白瞳君王·Herobrine** | `legendarybosses:herobrine` | summon_ritual | 半伤(×0.5) | `pending_entry_or_install` | 无 |
| `M18` | main | **MechX-12** | `woc_remastered:mechx_12` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `M20` | main | **湮灭构造体** | `legendary_monsters:the_obliterator` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `LB02` | main | **赤码入侵者·实体 303** | `legendarybosses:entity_303` | summon_ritual | 半伤(×0.5) | `pending_entry_or_install` | 无 |
| `M22` | main | **暗夜领主** | `souls_like_bosses:nightlord` | designated_arena_repeatable | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、historical_static_stats |
| `M23` | main | **最后的守望者·亚尔特硫斯** | `nightfall_invade:arterius` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、structure_ids、summon_materials |
| `M24` | main | **界域戍卫** | `eeeabsmobs:realm_warden` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status、summon_materials |
| `LB03` | main | **虚无抹消者·Null** | `legendarybosses:null` | summon_ritual | 半伤(×0.5) | `pending_entry_or_install` | 无 |
| `M25` | main | **真菌母巢总攻战役** | `spore:proto` | controlled_event_pending | 免疫(×0) | `pending_entry_or_install` | ef_adaptation_status、exact_event_entry_and_arena |
| `LB04` | main | **造界者·Notch** | `legendarybosses:notch` | summon_ritual | 半伤(×0.5) | `pending_entry_or_install` | 无 |
| `M26` | main | **大圣残躯** | `mod_cf2f7f04:great_sage` | controlled_event_pending | 半伤(×0.5) | `pending_entry_or_install` | exact_event_entry_and_arena、historical_static_stats、verified_drops |
| `S25` | bounty | **堕落圣骑** | `legendary_monsters:posessed_paladin` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S26` | bounty | **湮灭猎影** | `legendary_monsters:annihilation_pursuer` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、structure_ids、summon_materials、verified_drops |
| `S27` | bounty | **泽尔塔** | `woc_remastered:zertar` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S01` | side_expedition | **沉降领主** | `jerotesvillage:sediment_lord` | dimension_expedition | 半伤(×0.5) | `partial_pending_runtime` | ef_adaptation_status |
| `S02` | side_hunt | **加斯科因神父 / 兽化** | `bloodandmadness:father_gascoigne` | controlled_event_pending | 免疫(×0) | `pending_entry_or_install` | ef_adaptation_status、exact_event_entry_and_arena |
| `S03` | side_hunt | **钢铁守护者** | `mowziesmobs:ferrous_wroughtnaut` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S04` | side_hunt | **霜冻巨兽** | `mowziesmobs:frostmaw` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S05` | side_hunt | **雕刻家·通臂大师** | `mowziesmobs:sculptor` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S06` | side_hunt | **太阳鸟·乌姆武提** | `mowziesmobs:umvuthi` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S07` | side_hunt | **荒古守卫者** | `legendary_monsters:ancient_guardian` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S08` | side_hunt | **海妖内拉基斯** | `block_factorys_bosses:kraken` | natural_structure | 半伤(×0.5) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S09` | side_hunt | **伊格尼斯 / 焰魔** | `cataclysm:ignis` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S10` | side_hunt | **斯库拉（头号主线替补）** | `cataclysm:scylla` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S11` | side_hunt | **利维坦** | `cataclysm:the_leviathan` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S12` | side_hunt | **先驱者** | `cataclysm:the_harbinger` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S13` | side_hunt | **远古遗魂** | `cataclysm:ancient_remnant` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S14` | side_hunt | **下界合金巨兽** | `cataclysm:netherite_monstrosity` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S15` | side_hunt | **末影守卫** | `cataclysm:ender_guardian` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S16` | side_hunt | **暗夜巫妖** | `bosses_of_mass_destruction:lich` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S17` | side_hunt | **下界铁掌** | `bosses_of_mass_destruction:gauntlet` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S18` | side_hunt | **黑曜巨石柱** | `bosses_of_mass_destruction:obsidilith` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S19` | side_hunt | **虚空之花** | `bosses_of_mass_destruction:void_blossom` | natural_structure | 免疫(×0) | `partial_pending_runtime` | biomes、ef_adaptation_status、phase_transitions、summon_materials |
| `S20` | side_soul | **审判者古达** | `slu:boss_gundyr` | dual_pool_summon_ticket | 免疫(×0) | `partial_pending_runtime` | biomes、phase_transitions、summon_materials |
| `S21` | side_soul | **狼骑亚尔特留斯** | `slu:boss_artorias` | dual_pool_summon_ticket | 免疫(×0) | `partial_pending_runtime` | biomes、phase_transitions、summon_materials |
| `S22` | side_soul | **奴隶骑士盖尔** | `slu:boss_gael` | dual_pool_summon_ticket | 免疫(×0) | `partial_pending_runtime` | biomes、phase_transitions、summon_materials |
| `S23` | side_soul | **远古战士** | `slu:boss_ancient_warrior` | dual_pool_summon_ticket | 免疫(×0) | `partial_pending_runtime` | biomes、phase_transitions、summon_materials |
| `S24` | side_soul | **猎龙铠甲** | `slu:boss_dragon_slayer_armour` | dual_pool_summon_ticket | 免疫(×0) | `partial_pending_runtime` | biomes、phase_transitions、summon_materials |
| `MOD9-HB` | mod9_reserved | **Hadean Breathe 三候选（Enforcer / Smasher / Blaster）** | `hadean_breathe:hadean_enforcer` | frozen_worldgen_pending_entry | 半伤(×0.5) | `pending_entry_or_install` | biomes、controlled_acquisition_chain、ef_adaptation_status、historical_static_stats、phase_transitions、summon_materials、verified_drops |
| `MOD9-BOD` | mod9_reserved | **龙之书（Book of Dragons）古翼龙巢** | `bookofdragons:multi_species_reserved` | frozen_worldgen_pending_entry | 半伤(×0.5) | `pending_entry_or_install` | biomes、controlled_acquisition_chain、ef_adaptation_status、historical_static_stats、phase_transitions、summon_materials、verified_drops |
| `MOD9-CS` | mod9_reserved | **Celestisynth（天神剑技）星陨名器断层** | `celestisynth:star_weapons_reserved` | frozen_worldgen_pending_entry | 半伤(×0.5) | `pending_entry_or_install` | biomes、controlled_acquisition_chain、ef_adaptation_status、historical_static_stats、phase_transitions、summon_materials、verified_drops |
| `MOD9-STM` | mod9_reserved | **Super-Tier Magic（越界秘术残章）** | `flametalisman:super_tier_reserved` | frozen_worldgen_pending_entry | 半伤(×0.5) | `pending_entry_or_install` | biomes、controlled_acquisition_chain、ef_adaptation_status、historical_static_stats、phase_transitions、summon_materials、verified_drops |