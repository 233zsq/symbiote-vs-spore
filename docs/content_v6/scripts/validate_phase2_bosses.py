"""Phase 2 Validator: Verify Boss compendium completeness, arena sync with svs_challenges.js, entity IDs, and zero fabricated claims."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BDIR = ROOT / "docs" / "content_v6" / "data" / "bosses"
QDIR = ROOT / "docs" / "content_v6" / "data" / "quests"

FORBIDDEN_FABRICATIONS = [
    "云筑魔像飞行", "高空飞行阶段", "苏蕾娅修改世界时间", "卡玛斯复活技能",
    "封印石召唤", "全局炮塔倍伤", "龙血解毒",
]


def main() -> None:
    comp = json.loads((BDIR / "boss_compendium_v6.json").read_text(encoding="utf-8"))
    arenas = json.loads((BDIR / "arena_challenges_v6.json").read_text(encoding="utf-8"))
    explore = json.loads((BDIR / "exploration_regions_v6.json").read_text(encoding="utf-8"))
    summary = json.loads((ROOT / "docs" / "data" / "制作资料汇总.json").read_text(encoding="utf-8"))
    qb = json.loads((ROOT / "docs" / "questbook_v2.json").read_text(encoding="utf-8"))
    svs_challenges_js = (ROOT / "kubejs" / "server_scripts" / "svs_challenges.js").read_text(encoding="utf-8")

    known_entities = {e["id"] for e in summary["entities"]}
    for q in qb["quests"]:
        if q.get("boss_entity"):
            known_entities.add(q["boss_entity"])
        for t in q.get("tasks", []):
            if t.get("kind") == "kill" and t.get("target"):
                known_entities.add(t["target"])
    # Add LB & mod9 known entities
    known_entities.update({
        "legendarybosses:herobrine", "legendarybosses:entity_303",
        "legendarybosses:null", "legendarybosses:notch",
        "hadean_breathe:hadean_enforcer", "bookofdragons:multi_species_reserved",
        "celestisynth:star_weapons_reserved", "flametalisman:super_tier_reserved",
    })

    # Load all v6 quest IDs
    v6_qids = set()
    for fn in ("main_quests.json", "side_quests.json", "bounty_quests.json"):
        data = json.loads((QDIR / fn).read_text(encoding="utf-8"))
        for q in data["quests"]:
            v6_qids.add(q["id"])

    bosses = comp["bosses"]
    role_counts = Counter(b["role"] for b in bosses)
    status_counts = Counter(b["verification_status"] for b in bosses)

    invalid_entities = []
    invalid_qids = []
    fabrication_hits = []
    arena_mismatch = []

    for b in bosses:
        if b["entity_id"] not in known_entities:
            invalid_entities.append((b["slot"], b["entity_id"]))
        if b["v6_quest_id"] and b["v6_quest_id"] not in v6_qids:
            invalid_qids.append((b["slot"], b["v6_quest_id"]))
        blob = json.dumps(b, ensure_ascii=False)
        for term in FORBIDDEN_FABRICATIONS:
            if term in blob:
                fabrication_hits.append((b["slot"], term))

    # Verify all 5 designated arenas match svs_challenges.js & NBT files exist
    if len(arenas["arenas"]) != 5:
        arena_mismatch.append(("count", len(arenas["arenas"])))
    for ar in arenas["arenas"]:
        aid = ar["arena_id"]
        eid = ar["entity_id"]
        nbt = ROOT / ar["structure_nbt"]
        if eid not in svs_challenges_js or aid not in svs_challenges_js or not nbt.is_file():
            arena_mismatch.append((aid, eid, nbt.is_file()))
        comp_match = [b for b in bosses if b["entity_id"] == eid]
        if not comp_match:
            arena_mismatch.append((aid, "missing_compendium"))
            continue
        acq = comp_match[0]["acquisition_and_entry"]
        expected_mode = "designated_arena_with_native_fallback" if ar["natural_spawn_enabled"] else "designated_arena_repeatable"
        if acq["mode"] != expected_mode or acq["natural_spawn_enabled"] != ar["natural_spawn_enabled"]:
            arena_mismatch.append((aid, "compendium_mismatch", acq["mode"], acq["natural_spawn_enabled"]))

    passed = (
        len(bosses) == 60
        and role_counts["main"] == 27
        and role_counts["ecology"] == 2
        and role_counts["bounty"] == 3
        and (role_counts["side_hunt"] + role_counts["side_soul"] + role_counts["side_expedition"]) == 24
        and role_counts["mod9_reserved"] == 4
        and not invalid_entities
        and not invalid_qids
        and not fabrication_hits
        and not arena_mismatch
        and len(explore["dimensions"]) == 4
    )

    print("Phase 2 Validation Passed:", passed)
    print("Roles:", dict(role_counts))
    print("Verification Statuses:", dict(status_counts))
    print("Invalid entities:", invalid_entities, "| Invalid qids:", invalid_qids, "| Fabrications:", fabrication_hits, "| Arena mismatch:", arena_mismatch)
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
