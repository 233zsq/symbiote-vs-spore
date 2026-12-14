"""Phase 3 Validator: Verify NPC completeness, Dialogue IR integrity, specialization returns, reward matrix, and zero missing quest dialogue refs."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
NDIR = ROOT / "docs" / "content_v6" / "data" / "npcs"
QDIR = ROOT / "docs" / "content_v6" / "data" / "quests"

FORBIDDEN_TERMS = ["先行者", "战地手册", "守夜人", "天外四客", "天外来客", "宣誓效忠", "终焉君王", "真菌之王", "Mod 冲突", "删档重开"]
ALLOWED_COLOR_CODES = {"&6", "&5", "&4", "&c", "&b", "&7", "&o", "&r", "&a", "&d", "&f"}


def main() -> None:
    npcs = json.loads((NDIR / "npcs_master_v6.json").read_text(encoding="utf-8"))
    dlgs = json.loads((NDIR / "dialogues_ir_v6.json").read_text(encoding="utf-8"))
    specs = json.loads((NDIR / "specializations_v6.json").read_text(encoding="utf-8"))
    rewards = json.loads((NDIR / "reward_matrix_v6.json").read_text(encoding="utf-8"))
    prog = json.loads((NDIR / "progression_feedback_v6.json").read_text(encoding="utf-8"))
    rankings = json.loads((ROOT / "docs" / "data" / "questbook_v6_rankings.json").read_text(encoding="utf-8"))
    excluded_ids = set(rankings.get("excluded_runtime_missing", []))

    speaker_ids = {n["npc_id"] for n in npcs["core_npcs"]} | {"svs:boss_speaker"}
    dlg_nodes = {n["node_id"]: n for n in dlgs["nodes"]}

    # Check Dialogue IR internal integrity
    broken_next = []
    unknown_speakers = []
    locking_choices = []
    for nid, n in dlg_nodes.items():
        if n["speaker_id"] not in speaker_ids:
            unknown_speakers.append((nid, n["speaker_id"]))
        for c in n["choices"]:
            if not c.get("never_locks_mainline"):
                locking_choices.append((nid, c["choice_id"]))
            nxt = c.get("next_node")
            if nxt is not None and nxt not in dlg_nodes:
                broken_next.append((nid, nxt))

    # Check all dialogue IDs referenced in quests exist in dialogues_ir_v6.json
    missing_quest_dlgs = []
    all_qids = set()
    for fn in ("main_quests.json", "side_quests.json", "bounty_quests.json"):
        qs = json.loads((QDIR / fn).read_text(encoding="utf-8"))["quests"]
        for q in qs:
            all_qids.add(q["id"])
            for d in q.get("npc_dialogues", []):
                if d["dialogue_id"] not in dlg_nodes:
                    missing_quest_dlgs.append((q["id"], d["dialogue_id"]))

    # Check 5 core NPCs completeness
    incomplete_npcs = []
    for n in npcs["core_npcs"]:
        if len(n["daily_ambient_lines"]) < 8 or len(n["stage_evolution"]) < 6 or len(n["hidden_branches"]) < 3 or not n["special_events"]:
            incomplete_npcs.append(n["npc_id"])

    # Check 4 specializations
    invalid_specs = []
    for s in specs["specializations"]:
        if not s["tiers"] or not s["mainline_return_nodes"] or s["graduation_quest"] not in all_qids:
            invalid_specs.append(s["spec_id"])
        for r in s["mainline_return_nodes"]:
            if r["aid_quest_id"] not in all_qids:
                invalid_specs.append((s["spec_id"], r["aid_quest_id"]))

    # Check reward matrix: 11 tables, skillbook tag.skill, no excluded IDs
    bad_skillbooks = []
    excluded_hits = []
    for tname, tbl in rewards["reward_tables"].items():
        for ent in tbl.get("entries", []):
            it = ent.get("item")
            if isinstance(it, dict):
                if it.get("id") == "epicfight:skillbook" and not it.get("tag", {}).get("skill"):
                    bad_skillbooks.append((tname, it))
                if it.get("id") in excluded_ids:
                    excluded_hits.append((tname, it.get("id")))
            elif isinstance(it, str) and it in excluded_ids:
                excluded_hits.append((tname, it))

    # Redline & color scan
    redline_hits = []
    bad_colors = []
    for obj in (npcs, dlgs, specs, prog):
        blob = json.dumps(obj, ensure_ascii=False)
        for t in FORBIDDEN_TERMS:
            if t in blob:
                redline_hits.append(t)
        for m in re.finditer(r"&[0-9a-zA-Z]", blob):
            if m.group(0) not in ALLOWED_COLOR_CODES:
                bad_colors.append(m.group(0))

    passed = (
        len(npcs["core_npcs"]) == 5
        and not broken_next
        and not unknown_speakers
        and not locking_choices
        and not missing_quest_dlgs
        and not incomplete_npcs
        and len(specs["specializations"]) == 4
        and not invalid_specs
        and len(rewards["reward_tables"]) == 11
        and not bad_skillbooks
        and not excluded_hits
        and len(prog["milestones"]) == 6
        and not redline_hits
        and not bad_colors
    )
    print("Phase 3 Validation Passed:", passed)
    print(f"NPCs: {len(npcs['core_npcs'])}, BattleReactions: {len(npcs['boss_battle_reactions'])}, DialogueNodes: {len(dlg_nodes)}, MissingQuestDlgs: {missing_quest_dlgs}")
    print(f"Specs: {len(specs['specializations'])}, InvalidSpecs: {invalid_specs}, RewardTables: {len(rewards['reward_tables'])}, RewardEntries: {len(rewards['quest_reward_entries'])}")
    print(f"Redlines: {redline_hits}, BadColors: {bad_colors}")
    if not passed:
        print("Details:", broken_next, unknown_speakers, locking_choices, incomplete_npcs, bad_skillbooks, excluded_hits)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
