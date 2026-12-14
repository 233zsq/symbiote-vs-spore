"""Phase 4 Data Builder:
Generates quest_ui_layout_v6.json, equipment_codex_v6.json, item_lore_v6.json,
localization_audit_v6.json, and localization_draft_zh_cn.json inside docs/content_v6/data/ui_lore/.
"""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "docs" / "content_v6" / "data" / "ui_lore"
OUT_DIR.mkdir(parents=True, exist_ok=True)

QDIR = ROOT / "docs" / "content_v6" / "data" / "quests"
BDIR = ROOT / "docs" / "content_v6" / "data" / "bosses"
RANKINGS_PATH = ROOT / "docs" / "data" / "questbook_v6_rankings.json"
LB_PATH = ROOT / "docs" / "data" / "legendary_bosses_20261018.json"
ZH_DIR = ROOT / "config" / "openloader" / "resources" / "svs_zh_cn" / "assets"


def build_ui_layout() -> dict:
    chapters = json.loads((QDIR / "chapters.json").read_text(encoding="utf-8"))["chapters"]
    all_qs = []
    for fn in ("main_quests.json", "side_quests.json", "bounty_quests.json", "catalog_index.json"):
        all_qs.extend(json.loads((QDIR / fn).read_text(encoding="utf-8"))["quests"])

    by_ch = defaultdict(list)
    by_id = {}
    for q in all_qs:
        by_ch[q["chapter"]].append(q)
        by_id[q["id"]] = q

    chapter_layouts = []
    for ch in chapters:
        ck = ch["chapter_key"]
        qs = by_ch[ck]
        nodes = []

        if ck in ("arsenal_t2", "arsenal_t1", "arsenal_t0", "curios"):
            # Paginated 6-item grid rows below header milestones (y >= 2.0, min spacing 1.8)
            cols = 6
            for idx, q in enumerate(qs):
                row = idx // cols
                col = idx % cols
                batch = row
                x = round(col * 2.2, 2)
                y = round(batch * 2.0, 2)
                nodes.append({
                    "v6_quest_id": q["id"],
                    "ftb_key": q["ftb_v61_mapping"]["ftb_keys"][0] if q["ftb_v61_mapping"]["ftb_keys"] else None,
                    "x": x,
                    "y": y,
                    "shape": "rsquare" if "GEAR" in q["id"].upper() else "square",
                    "size": 1.0,
                    "visual_tier": "catalog_item",
                })
        else:
            # Topological layered DAG layout within chapter (guaranteed zero overlap, min dist >= 1.5)
            local_ids = {q["id"] for q in qs}
            depth: dict[str, int] = {}

            def get_depth(qid: str, seen: set[str]) -> int:
                if qid in depth:
                    return depth[qid]
                if qid in seen:
                    return 0
                seen.add(qid)
                local_preds = [p for p in by_id[qid]["prerequisites"] if p in local_ids]
                d = 0 if not local_preds else (max(get_depth(p, seen) for p in local_preds) + 1)
                depth[qid] = d
                return d

            for q in qs:
                get_depth(q["id"], set())

            layers = defaultdict(list)
            for q in qs:
                layers[depth[q["id"]]].append(q)

            for d_idx in sorted(layers):
                row_qs = layers[d_idx]
                # Keep deterministic order; put optional AID nodes on outer lane
                row_qs.sort(key=lambda x: (1 if "AID" in x["id"].upper() else 0, x["id"]))
                n = len(row_qs)
                for i, q in enumerate(row_qs):
                    # Center vertically around y = 3.5 so banner at y = -3.4 never overlaps
                    y_offset = (i - (n - 1) / 2.0) * 2.1
                    x = round(d_idx * 2.3, 2)
                    y = round(3.5 + y_offset, 2)
                    # Determine visual hierarchy shape & size
                    ftb_k = q["ftb_v61_mapping"]["ftb_keys"][0] if q["ftb_v61_mapping"]["ftb_keys"] else ""
                    if "PHASE" in ftb_k or ftb_k in ("E6_A12", "E6_V4_CROWN", "E6_C_FINAL", "E6_F14", "E6_H14", "E6_J12"):
                        shape, size, tier = "octagon", 1.65, "milestone_or_graduation"
                    elif q.get("boss_slot") or "VICTORY" in ftb_k:
                        shape, size, tier = "gear", 1.45, "boss_encounter"
                    elif "AID" in ftb_k:
                        shape, size, tier = "diamond", 1.25, "specialization_aid"
                    else:
                        shape, size, tier = "circle", 1.0, "standard_node"
                    nodes.append({
                        "v6_quest_id": q["id"],
                        "ftb_key": ftb_k or None,
                        "x": x,
                        "y": y,
                        "shape": shape,
                        "size": size,
                        "visual_tier": tier,
                    })

        chapter_layouts.append({
            "chapter_key": ck,
            "title_v6": ch["title_v6"],
            "banner": {
                "image": ch["banner_image"],
                "x": 6.8,
                "y": -3.4,
                "width": 17.6,
                "height": 3.0,
            },
            "node_count": len(nodes),
            "nodes": nodes,
        })

    hud_zones = {
        "resolutions_tested_for_spec": ["1920x1080 (GUI Scale 2/3)", "2560x1440 (GUI Scale 3/4)"],
        "zones": [
            {"element": "xaero_minimap", "anchor": "top_left", "safe_margin_px": [8, 8, 160, 160]},
            {"element": "kubejs_siege_countdown_hud", "anchor": "top_center_left", "safe_rule": "避让右上角 Arc Quest tracker，推荐顶中偏左或小地图正下方 12px"},
            {"element": "arc_quest_tracker", "anchor": "top_right", "styles": ["classic", "focused", "overview"], "safe_margin_px": [12, 12, 280, 240]},
            {"element": "arc_quest_toast_notifications", "anchor": "center_left", "safe_rule": "小地图下方左对齐弹出，不覆盖准星"},
            {"element": "arc_quest_dialogue_box", "anchor": "bottom_center", "backgrounds": ["bg_dialogue_standard.png", "bg_dialogue_symbiote.png", "bg_dialogue_crimson_glitch.png"]},
        ],
    }

    return {
        "schema_version": "v6-1.0",
        "hierarchy_legend": {
            "milestone_or_graduation": {"shape": "octagon", "size": 1.65, "color_accent": "&6金"},
            "boss_encounter": {"shape": "gear", "size": 1.45, "color_accent": "章节主题色"},
            "specialization_aid": {"shape": "diamond", "size": 1.25, "color_accent": "&b天青"},
            "standard_node": {"shape": "circle", "size": 1.0, "color_accent": "&7灰白"},
            "catalog_item": {"shape": "square / rsquare", "size": 1.0, "pagination": "6 items/row"},
        },
        "hud_screen_zones": hud_zones,
        "chapters": chapter_layouts,
    }


def build_equipment_codex() -> dict:
    rk = json.loads(RANKINGS_PATH.read_text(encoding="utf-8"))
    lb = json.loads(LB_PATH.read_text(encoding="utf-8"))

    tier_counts = Counter()
    kind_counts = Counter()
    ns_counts = Counter()
    codex_entries = []

    for e in rk["entries"]:
        ns = e["id"].split(":")[0]
        tier_counts[e["tier"]] += 1
        kind_counts[e["kind"]] += 1
        ns_counts[ns] += 1
        codex_entries.append({
            "item_id": e["id"],
            "name": e["name"],
            "namespace": ns,
            "tier": e["tier"],
            "kind": e["kind"],
            "rationale": e.get("reason", ""),
            "recipes": e.get("recipes", []),
            "loot_sources": e.get("loot", []),
            "status": "wired_v61",
        })

    # Add 4 Legendary Bosses T0 items (pending mod install)
    lb_t0 = [
        ("legendarybosses:herobrine_greatsword", "Herobrine 之刃", "weapon", "T0", "LB01 战利品；已配置 EF epicfight:greatsword 类型"),
        ("legendarybosses:entity_303_scythe", "实体 303 之镰", "weapon", "T0", "LB02 战利品；已配置 EF epicfight:scythe_x 类型"),
        ("legendarybosses:entity_303_hood", "实体 303 兜帽", "armor", "T0", "LB02 战利品；特色单件甲胄"),
        ("legendarybosses:creation_pickaxe", "创世之镐", "tool", "T0", "LB04 战利品；T0 工程工具位（非最高DPS）"),
    ]
    for iid, name, kind, tier, note in lb_t0:
        codex_entries.append({
            "item_id": iid,
            "name": name,
            "namespace": "legendarybosses",
            "tier": tier,
            "kind": kind,
            "rationale": note,
            "recipes": [],
            "loot_sources": ["legendarybosses (待独立安装验收)"],
            "status": "pending_mod_install",
        })
        tier_counts[tier] += 1
        kind_counts[kind] += 1
        ns_counts["legendarybosses"] += 1

    # Mod 9 reserved placeholders
    mod9_reserved = [
        {"namespace": "celestisynth", "role": "星陨名器断层候选（E0 已装 JAR，待 EF 1.3.4 适配清单交付后定档入库）", "status": "E0_pending_ef_and_acquisition"},
        {"namespace": "hadean_breathe", "role": "灼裂下界断层军械候选（自然生成冻结）", "status": "E0_pending_acquisition"},
        {"namespace": "bookofdragons", "role": "古翼驯育装备/材料候选（自然生成冻结）", "status": "E0_pending_acquisition"},
    ]

    return {
        "schema_version": "v6-1.0",
        "method_note": "实用战备分档（T0顶阶 / T1精锐 / T2基础），依据取得链、首领地位、独有战技与人工例外；严禁将历史面板伪装成当前DPS强度榜。",
        "counts": {
            "total_codex_entries": len(codex_entries),
            "by_tier": dict(tier_counts),
            "by_kind": dict(kind_counts),
            "top_namespaces": dict(ns_counts.most_common(20)),
            "excluded_runtime_missing_count": len(rk.get("excluded_runtime_missing", [])),
        },
        "excluded_runtime_missing": rk.get("excluded_runtime_missing", []),
        "mod9_reserved_candidates": mod9_reserved,
        "entries": codex_entries,
    }


def build_item_lore() -> dict:
    # Strictly single-line atmospheric &7&o...&r Lore, zero stats/steps/fake passives
    entries = [
        # 6 KubeJS custom items
        {"item_id": "kubejs:spore_coin", "display_name": "真菌残魂", "category": "currency", "lore": "&7&o从腐败手里抠出来的残余质能——残界里唯一不会过期的硬通货。&r"},
        {"item_id": "kubejs:fireseed_token", "display_name": "火种契印", "category": "anchor", "lore": "&7&o一小撮不肯熄灭的现实微光，把今天与明天牢牢钉在同一座村落里。&r"},
        {"item_id": "kubejs:refined_iron_ingot", "display_name": "精制铁锭", "category": "material", "lore": "&7&o经跨纪炉火反复锤去杂质的冷铁，勉强撑得起你在荒野挥出的第一刀。&r"},
        {"item_id": "kubejs:tempered_steel_billet", "display_name": "淬魔钢坯", "category": "material", "lore": "&7&o浸过旧世余烬与强敌骨灰的粗坯，只等铁砧赋予它名字。&r"},
        {"item_id": "kubejs:abyss_ingot", "display_name": "深渊合金锭", "category": "material", "lore": "&7&o把数个断裂纪元的重压锻进同一块金属里，连寒意都显得沉甸甸。&r"},
        {"item_id": "kubejs:broken_hero_blade", "display_name": "破损的英雄之刃", "category": "narrative_relic", "lore": "&7&o前一个已死时代的断锋；它记不住主人的名字，却还记得怎么向前挥砍。&r"},
        # 2 Concept items
        {"item_id": "svs:concept_survey_tally", "display_name": "测绘敕牌（概念位）", "category": "concept_item", "lore": "&7&o刻着零号频段的旧铜牌；无论身处哪层褶皱，一唤便能听见测绘仪的嘀嗒声。&r"},
        {"item_id": "svs:concept_sage_seal", "display_name": "齐天金身印（概念位）", "category": "concept_item", "lore": "&7&o那具卡住终末之轮的残躯散入天地前，留给新纪元执灯人的一缕不灭锋芒。&r"},
        # 4 Specialization graduation marks
        {"item_id": "artifacts:universal_attractor", "display_name": "收藏家之记", "category": "spec_mark", "lore": "&7&o十几个时代终会合页，唯有刀架上的每一件，主人都叫得出来历。&r"},
        {"item_id": "artifacts:obsidian_skull", "display_name": "锻造师之记", "category": "spec_mark", "lore": "&7&o炉子不问零件来自哪一纪，只认你落下去的每一锤。&r"},
        {"item_id": "relics:hunter_belt", "display_name": "狩龙人之记", "category": "spec_mark", "lore": "&7&o它认下的是与你并肩乘风的契约，不是一张冷冰冰的收集表。&r"},
        {"item_id": "artifacts:cross_necklace", "display_name": "共生使之记", "category": "spec_mark", "lore": "&7&o走完这片折叠残界，两个不在名册上的家伙依然认得出彼此。&r"},
        # 3 Crown graduation weapons
        {"item_id": "wom:ruine", "display_name": "废灭（毕业王权赏）", "category": "crown_weapon", "lore": "&7&o归档令已撤回——接下来的纪元，由这把刃替你开篇。&r"},
        {"item_id": "cataclysm:the_incinerator", "display_name": "焚世炎刃（毕业王权赏）", "category": "crown_weapon", "lore": "&7&o昔日用来焚尽天地的余火，如今只听新纪元执灯人调遣。&r"},
        {"item_id": "slu:moonlight_sword", "display_name": "暗月大剑（毕业王权赏）", "category": "crown_weapon", "lore": "&7&o冰冷的月光越过消散的古战场，落在依然活着的掌心里。&r"},
        # 4 Legendary Bosses T0 drops
        {"item_id": "legendarybosses:herobrine_greatsword", "display_name": "Herobrine 之刃", "category": "lb_t0", "lore": "&7&o白瞳在无云雷暴中留下的黑曜重刃——它审判过无数过期王朝，如今向名册之外低头。&r"},
        {"item_id": "legendarybosses:entity_303_scythe", "display_name": "实体 303 之镰", "category": "lb_t0", "lore": "&7&o浸透暗红篡改信号的异质长镰；再锋利的伪造指令，也切不断握刀之人的实感。&r"},
        {"item_id": "legendarybosses:entity_303_hood", "display_name": "实体 303 兜帽", "category": "lb_t0", "lore": "&7&o残存着微弱红字杂音的旧织物，戴上它仿佛能听见机械底层仍在低鸣的余波。&r"},
        {"item_id": "legendarybosses:creation_pickaxe", "display_name": "创世之镐", "category": "lb_t0", "lore": "&7&o造界者收起归档令后留下的第一块草地之证——不是为了称霸输出，而是为了亲手重塑新纪元。&r"},
        # Boss trophy/emblem items across main/bounty
        {"item_id": "monsterexpansion:rhyza_claw", "display_name": "锐爪兽利爪", "category": "boss_lore", "lore": "&7&o属于第一残页林线的凶悍撕裂爪；它教会了你不在名册里的第一课。&r"},
        {"item_id": "monsterexpansion:rakoth_carapace", "display_name": "岩壳巨兽甲片", "category": "boss_lore", "lore": "&7&o带着三万年前沉积岩纹的厚甲，最终成了村口炮塔最硬的底座。&r"},
        {"item_id": "jerotesvillage:tyrant_of_the_mountain_realm_helmet_plume", "display_name": "镇山大王羽冠", "category": "boss_lore", "lore": "&7&o一位早已亡国的山岭军阀，至死以为外面的世界还在向他交税。&r"},
        {"item_id": "jerotesvillage:serpon_credential", "display_name": "蛇龙执战凭证", "category": "boss_lore", "lore": "&7&o盖着数千年前封边印章的冷铁牌；戒严令随着执战者一同折断。&r"},
        {"item_id": "legendary_monsters:atmospheric_boots", "display_name": "大气之靴", "category": "boss_lore", "lore": "&7&o云端巨像停机前最后余温里剥出的机关战靴。&r"},
        {"item_id": "eeeabsmobs:guardian_axe", "display_name": "无名守卫者战斧", "category": "boss_lore", "lore": "&7&o连王朝国号都风化了，这柄巨斧却依然记得站哨的姿势。&r"},
        {"item_id": "aquamirae:frozen_key", "display_name": "冰海沉船残钥", "category": "boss_lore", "lore": "&7&o向四个方向航行一百四十日也驶不出浓雾——这把钥匙打开的是残界的真相。&r"},
        {"item_id": "block_factorys_bosses:knight_sword", "display_name": "下界骑士大剑", "category": "boss_lore", "lore": "&7&o焦土边境第一道死守火线的沉重钢刃，至今仍发着微烫。&r"},
        {"item_id": "irons_spellbooks:cinder_essence", "display_name": "原初余烬", "category": "boss_lore", "lore": "&7&o曾试图烧穿大地以绝腐败的疯狂余火，如今老实留在你的刃锋里。&r"},
        {"item_id": "dungeons_and_combat:oath_sword", "display_name": "冥骸誓剑", "category": "boss_lore", "lore": "&7&o以枯骨抗拒归档的亡王之誓——活人不必变成骸骨来逃避明天。&r"},
        {"item_id": "dungeons_and_combat:sunrise_sword", "display_name": "破晓之剑", "category": "boss_lore", "lore": "&7&o再耀眼的正午，也没有资格把今天锁死在昨天。&r"},
        {"item_id": "souls_like_bosses:spear_of_melkor", "display_name": "Melkor 之矛", "category": "boss_lore", "lore": "&7&o试图切碎时间逃避归档的狂徒遗物，枪尖尚带一丝时隙冷光。&r"},
        {"item_id": "cataclysm:cursium_ingot", "display_name": "咒翼灵锭", "category": "boss_lore", "lore": "&7&o凝结了无数过期时代不甘战魂的寒铁。&r"},
        {"item_id": "legendary_monsters:portal_shard", "display_name": "构造体传送碎片", "category": "boss_lore", "lore": "&7&o拆毁自律战争主脑时迸落的晶体，背面隐约闪着一丝赤红杂讯。&r"},
        {"item_id": "souls_like_bosses:dark_moon_greatsword", "display_name": "暗夜大剑", "category": "boss_lore", "lore": "&7&o永夜囚笼崩裂后坠落的冷冽大剑，剑身映出母巢边界的第一缕微光。&r"},
        {"item_id": "eeeabsmobs:ancient_drive_crystal", "display_name": "界域驱动晶", "category": "boss_lore", "lore": "&7&o边界巨门倒塌时震落的古代核心，往前一步便是绝对空白。&r"},
        {"item_id": "legendary_monsters:soul_great_sword", "display_name": "魂铸大剑（S25）", "category": "boss_lore", "lore": "&7&o守了数百年空门的圣骑留下的佩剑，门后早已没有敌人。&r"},
        {"item_id": "woc_remastered:zweiender", "display_name": "终末双手剑（S27）", "category": "boss_lore", "lore": "&7&o妄图屠尽所有断层独霸废界的狂王之剑，如今合进了抄录者的旧史。&r"},
    ]
    return {"schema_version": "v6-1.0", "lore_rules": "单行氛围短句，严禁写数值、攻略步骤或虚假被动", "count": len(entries), "items": entries}


def build_localization() -> tuple[dict, dict]:
    # Audit all 95 zh_cn files in openloader + kubejs lang files
    lang_files = sorted(ZH_DIR.rglob("zh_cn.json"))
    extra_langs = [
        ROOT / "kubejs" / "assets" / "legendarybosses" / "lang" / "zh_cn.json",
        ROOT / "kubejs" / "assets" / "ftbquests" / "lang" / "zh_cn.json",
    ]
    total_keys = 0
    parse_errors = []
    legacy_term_hits = defaultdict(list)
    slu_boss_souls = []

    check_terms = ["冒险者", "真菌币", "真菌之魂", "天外四客", "守夜人"]
    for fp in [*lang_files, *[p for p in extra_langs if p.is_file()]]:
        try:
            data = json.loads(fp.read_text(encoding="utf-8"))
        except Exception as e:
            parse_errors.append({"file": str(fp.relative_to(ROOT)), "error": str(e)})
            continue
        total_keys += len(data)
        rel = str(fp.relative_to(ROOT)).replace("\\", "/")
        for k, v in data.items():
            if not isinstance(v, str):
                continue
            for term in check_terms:
                if term in v:
                    if len(legacy_term_hits[term]) < 25:
                        legacy_term_hits[term].append({"file": rel, "key": k, "val": v[:60]})
            if "slu" in rel and "soul" in k and ("boss" in k or len(slu_boss_souls) < 50):
                if "boss" in k or "lord" in k or "king" in k or "knight" in k:
                    slu_boss_souls.append({"key": k, "current_zh": v})

    audit = {
        "schema_version": "v6-1.0",
        "openloader_zh_cn_files": len(lang_files),
        "extra_kubejs_zh_cn_files": len([p for p in extra_langs if p.is_file()]),
        "total_keys_audited": total_keys,
        "json_parse_errors": parse_errors,
        "legacy_term_hits_sample": dict(legacy_term_hits),
        "pending_localization_work": [
            {"mod": "bookofdragons (1.31)", "pending_keys": 293, "status": "待模组 9 获取链与术语确认后统一补全"},
            {"mod": "celestisynth (1.3.4)", "pending_keys": "待核对 en_us 与 zh_cn 差集", "status": "待 EF 适配交付"},
            {"mod": "hadean_breathe (0.25.7)", "pending_keys": "待核对 en_us 与 zh_cn 差集", "status": "自然生成冻结中"},
            {"mod": "super-tier-magic (3.6.3)", "pending_keys": "待核对 en_us 与 zh_cn 差集", "status": "保守配置未开放"},
            {"mod": "slu", "pending_keys": "40 枚 Boss Soul 专有名词待用户评审", "sample_keys_found": slu_boss_souls[:40]},
        ],
    }

    # Build localization_draft_zh_cn.json for v6 additions
    chapters = json.loads((QDIR / "chapters.json").read_text(encoding="utf-8"))["chapters"]
    npcs = json.loads((ROOT / "docs" / "content_v6" / "data" / "npcs" / "npcs_master_v6.json").read_text(encoding="utf-8"))["core_npcs"]
    prog = json.loads((ROOT / "docs" / "content_v6" / "data" / "npcs" / "progression_feedback_v6.json").read_text(encoding="utf-8"))["milestones"]
    lore_data = build_item_lore()

    draft = {
        "_comment": "SvS v6 新增叙事、UI、道具 Lore 与加载提示简体中文草稿（供 GPT / Arc Quest / KubeJS / drippyloadingscreen 合入）",
        "pack.svs.title": "共生体 vs 真菌 · 遗失版本",
        "pack.svs.subtitle": "折叠废界动作冒险整合包",
        "svs.difficulty.easy.name": "微灯缓行",
        "svs.difficulty.easy.desc": "敌对攻击 ×0.6、生命 ×0.8，适合熟悉史诗战斗与剧情探索。",
        "svs.difficulty.normal.name": "残界本相",
        "svs.difficulty.normal.desc": "敌对攻击 ×1.0、生命 ×1.0，整合包默认推荐基准。",
        "svs.difficulty.hard.name": "深褶死斗",
        "svs.difficulty.hard.desc": "敌对攻击 ×2.0、生命 ×1.5，Boss 掉落更丰厚。",
    }
    for ch in chapters:
        draft[f"svs.chapter.{ch['chapter_key']}.title"] = ch["title_v6"]
        draft[f"svs.chapter.{ch['chapter_key']}.intro"] = ch["intro_v6"]
    for n in npcs:
        key_id = n["npc_id"].split(":")[-1]
        draft[f"entity.svs.{key_id}"] = n["name"]
        draft[f"svs.npc.{key_id}.title"] = n["title"]
    for m in prog:
        draft[f"svs.milestone.{m['milestone_index']}.title"] = m["name"]
        draft[f"svs.milestone.{m['milestone_index']}.desc"] = m["what_player_sees"]
    for it in lore_data["items"]:
        safe_k = it["item_id"].replace(":", ".")
        draft[f"svs.lore.{safe_k}.name"] = it["display_name"]
        draft[f"svs.lore.{safe_k}.text"] = it["lore"]

    # Arena messages aligned with svs_challenges.js
    draft["svs.arena.cornelia.name"] = "指定挑战点 · 冰海沉船（船长科妮莉亚）"
    draft["svs.arena.melkor.name"] = "指定挑战点 · 碎裂时盘（Melkor）"
    draft["svs.arena.nightlord.name"] = "指定挑战点 · 永夜黑石庭院（暗夜领主）"
    draft["svs.arena.hint"] = "任务开放后输入 /svs arena list 查看主世界磁石坐标，主手空手右击可无限重复挑战。"

    # 36 drippyloadingscreen tips from v6 player guide
    loading_tips = [
        "司灯人常说：路还在，只是路两头接上的，早已不是同一个纪元。",
        "过期却不肯归档的世界会长出霉斑——在这片大陆上，人们叫它们真菌。",
        "许多旧王至死都不知道，自己拼命守卫的帝国早在数千年前就已翻篇。",
        "冰海尽头没有新大陆；向外航行一百四十日，只会再次撞回同一座冰峡。",
        "你和体内的那位，是整片大陆上唯二没被写进任何旧纪元名册的生命。",
        "火种照亮的地方不大，却足以把“今天”和“明天”牢牢钉在同一座村庄里。",
        "残界里几乎所有血肉都在畏惧腐败，唯独古老的龙类似乎从未登上菌潮的食谱。",
        "旧世亡国的金币在这里一文不值，唯有从腐败手里抠出的真菌残魂人人认账。",
        "没有云层的天空如果骤然响起白雷，说明比王朝更古老的目光落在了你身上。",
        "不要轻信战斗中突然弹出的暗红系统警告——那多半是某位赤码窃贼的把戏。",
        "连虚无都擦不掉、连造界者也无法归档的，只有世界尽头那具不灭金身残躯。",
        "归档令尚未落下之前，每一锤落下的铁火，都是写给新纪元的草稿。",
        "提示：切换 Epic Fight 战斗姿态后方可施展连段与闪避，耐力见底时切忌贪刀。",
        "提示：玩家远程攻击飞行或水中怪物伤害翻倍（×2），但对指定地面 Boss 伤害归零。",
        "提示：敌人射向你的弹射物伤害减半（×0.5）——别光躲在墙后，找准时机突进近身！",
        "提示：围城倒计时仅在你停留在村庄附近时走动，出门远征或跨维度时会自动暂缓。",
        "提示：离开村庄过久返回时，若围城倒计时不足 5 分钟，系统会自动回拨至 5 分钟红警。",
        "提示：融合共生体后，在狩猎状态下击杀真菌可获得极高的饥饿、耐力与信赖回报。",
        "提示：真菌会优先仇恨共生体宿主，且围城日压力上涨更快，请及时通过狩猎泄压。",
        "提示：用火种契印绑定村民可直接解锁其当前最高价交易，并提升村庄文明强度。",
        "提示：找不到目标建筑？攒 15 枚真菌残魂找制图师换一只探险家指南针。",
        "提示：手气不好摸不到神兵？开局赠送的匠魂炉就是你永远可靠的保底战力线。",
        "提示：强力武器剑技已接入魔力消耗与加长冷却，平 A 立回与关键战技请交替使用。",
        "提示：想研究卡利亚追忆附魔的互斥与代价？游戏内按下 K 键即可查阅内置百科。",
        "提示：搬迁炮塔防线请务必使用回收手套，并在据点旁备妥维修站与弹药补给。",
        "提示：建造军工研究台本身需消耗一枚 3 级驱动核心，升级防线前请先算好核心预算。",
        "提示：武库全鉴鉴定不消耗原物品，重复持有同名武器不叠加种数，且绝不强制全收集。",
        "警告：未来若直面虚无抹消者 Null，战前务必将身上所有不死图腾留在后方安全箱内！",
        "红铁：“这鬼地方的螺丝口径全对不上——但焊在一起居然真能轰烂蘑菇！”",
        "红铁：“奇遇靠脸，匠炉靠手。炉火没熄之前，谁也别说自己打不过！”",
        "零号罗盘：“嘀——刚才误收到三千年前驿站的天气预报，已自动帮您过滤。”",
        "零号罗盘：“测绘提示：活人记规则，死人靠运气。随时翻阅残界手册不丢人。”",
        "异物：“把你吃成空壳就和外面的霉菌没两样了——那太蠢。快去砍点硬骨头！”",
        "异物：“围城日血味太冲了……快撕碎几只真菌给我泄火，别怪没提醒你！”",
        "司灯人·沈默：“不必急着证明自己能拯救世界；先让村里的灯安稳亮过今夜。”",
        "无面抄录者：“旧史终会合页。把刀擦亮，名册外之人。”",
    ]
    for i, tip in enumerate(loading_tips, 1):
        draft[f"svs.loading_tip.{i:02d}"] = tip

    return audit, draft


def main() -> None:
    ui_layout = build_ui_layout()
    codex = build_equipment_codex()
    lore = build_item_lore()
    loc_audit, loc_draft = build_localization()

    (OUT_DIR / "quest_ui_layout_v6.json").write_text(json.dumps(ui_layout, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "equipment_codex_v6.json").write_text(json.dumps(codex, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "item_lore_v6.json").write_text(json.dumps(lore, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "localization_audit_v6.json").write_text(json.dumps(loc_audit, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "localization_draft_zh_cn.json").write_text(json.dumps(loc_draft, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"Built Phase 4 data: layout_chapters={len(ui_layout['chapters'])}, "
        f"codex={codex['counts']['total_codex_entries']}, lore={lore['count']}, "
        f"zh_audited_keys={loc_audit['total_keys_audited']}, draft_keys={len(loc_draft)}"
    )


if __name__ == "__main__":
    main()
