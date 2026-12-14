"""Phase 3b Validator: Verify NPC bond arcs and 10 Remnant Archives completeness, quest links, redlines, and colors."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BONDS_PATH = ROOT / "docs" / "content_v6" / "data" / "npcs" / "npc_bond_arcs_v6.json"
LORE_PATH = ROOT / "docs" / "content_v6" / "data" / "lore" / "remnant_archives_v6.json"
QDIR = ROOT / "docs" / "content_v6" / "data" / "quests"

FORBIDDEN_TERMS = [
    "先行者", "战地手册", "守夜人", "天外四客", "天外来客",
    "宣誓效忠", "终焉君王", "Mod 冲突", "删档重开", "真菌之王",
]
ALLOWED_COLOR_CODES = {"&6", "&5", "&4", "&c", "&b", "&7", "&o", "&r", "&a", "&d", "&f"}


def main() -> None:
    bonds = json.loads(BONDS_PATH.read_text(encoding="utf-8"))
    lore = json.loads(LORE_PATH.read_text(encoding="utf-8"))

    v6_qids = set()
    for fn in ("main_quests.json", "side_quests.json", "bounty_quests.json"):
        data = json.loads((QDIR / fn).read_text(encoding="utf-8"))
        for q in data["quests"]:
            v6_qids.add(q["id"])

    errors = []
    if bonds["arc_count"] != 5 or len(bonds["arcs"]) != 5:
        errors.append(("arc_count", bonds["arc_count"]))

    for arc in bonds["arcs"]:
        for qid in arc["quest_hooks"]:
            if qid not in v6_qids:
                errors.append(("missing_arc_qid", arc["arc_id"], qid))
        if arc["arc_id"] == "bond_symbiote":
            if len(arc["stage_triggers"]) != 3:
                errors.append(("symbiote_stage_triggers", len(arc["stage_triggers"])))
            rounds = arc["climax_event"]["rounds"]
            if len(rounds) != 3 or len(rounds[1]["choices"]) != 3:
                errors.append(("symbiote_climax_rounds", len(rounds)))
        else:
            for act in arc["acts"]:
                if not act["lines"]:
                    errors.append(("empty_act_lines", act["act_id"]))

    if lore["document_count"] != 10 or len(lore["documents"]) != 10:
        errors.append(("doc_count", lore["document_count"]))

    by_doc = {d["doc_id"]: d for d in lore["documents"]}
    if by_doc.get("DOC-03", {}).get("page_count") != 5:
        errors.append(("doc03_pages", by_doc.get("DOC-03", {}).get("page_count")))
    if by_doc.get("DOC-10", {}).get("page_count") != 2:
        errors.append(("doc10_pages", by_doc.get("DOC-10", {}).get("page_count")))

    for doc in lore["documents"]:
        if doc["unlock_quest_id"] not in v6_qids:
            errors.append(("missing_doc_qid", doc["doc_id"], doc["unlock_quest_id"]))
        for p in doc["pages"]:
            if not p["content"].strip():
                errors.append(("empty_doc_page", doc["doc_id"], p["page_index"]))

    redlines = []
    bad_colors = []
    for label, obj in [("bonds", bonds), ("lore", lore)]:
        blob = json.dumps(obj, ensure_ascii=False)
        for term in FORBIDDEN_TERMS:
            if term in blob:
                redlines.append((label, term))
        for cm in re.findall(r"&[0-9a-zA-Z]", blob):
            if cm not in ALLOWED_COLOR_CODES:
                bad_colors.append((label, cm))

    passed = not errors and not redlines and not bad_colors
    print("Phase 3b Validation Passed:", passed)
    print("Bond arcs:", len(bonds["arcs"]), "| Documents:", len(lore["documents"]), "| Total pages:", sum(d["page_count"] for d in lore["documents"]))
    print("Errors:", errors, "| Redlines:", redlines, "| BadColors:", bad_colors)
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
