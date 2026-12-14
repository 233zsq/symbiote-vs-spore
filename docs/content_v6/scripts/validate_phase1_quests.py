"""Phase 1 Validator: Audit quest schema, FTB v6.1 100% mapping, DAG cycles, broken links, reachability, and v6 redlines."""
from __future__ import annotations

import json
import re
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
QDIR = ROOT / "docs" / "content_v6" / "data" / "quests"
IDMAP_PATH = ROOT / "docs" / "FTB任务v2_ID映射.json"

REQUIRED_FIELDS = [
    "id", "category", "chapter", "act", "title", "subtitle", "summary",
    "narrative_lines", "prerequisites", "prerequisite_mode", "unlock_conditions",
    "objectives", "npc_dialogues", "branch_options", "completion_conditions",
    "rewards", "next_quests", "ftb_v61_mapping", "arc_quest_ir",
]

FORBIDDEN_TERMS = [
    "先行者", "战地手册", "守夜人", "天外四客", "天外来客",
    "宣誓效忠", "终焉君王", "Mod 冲突", "删档重开", "真菌之王",
]

ALLOWED_COLOR_CODES = {"&6", "&5", "&4", "&c", "&b", "&7", "&o", "&r", "&a", "&d", "&f"}


def main() -> None:
    files = ["main_quests.json", "side_quests.json", "bounty_quests.json", "catalog_index.json"]
    all_quests: list[dict] = []
    bucket_counts = {}
    for fn in files:
        data = json.loads((QDIR / fn).read_text(encoding="utf-8"))
        qs = data["quests"]
        bucket_counts[fn] = len(qs)
        all_quests.extend(qs)

    by_id: dict[str, dict] = {}
    duplicate_ids = []
    missing_fields = []
    for q in all_quests:
        qid = q.get("id")
        if qid in by_id:
            duplicate_ids.append(qid)
        by_id[qid] = q
        miss = [f for f in REQUIRED_FIELDS if f not in q]
        if miss:
            missing_fields.append({"id": qid, "missing": miss})

    # FTB v6.1 mapping completeness check
    orig_idmap = json.loads(IDMAP_PATH.read_text(encoding="utf-8"))
    orig_keys = {e["key"]: e["quest_id"] for e in orig_idmap}
    mapped_keys: dict[str, str] = {}
    for q in all_quests:
        m = q["ftb_v61_mapping"]
        for k, qhex in zip(m["ftb_keys"], m["ftb_quest_ids"]):
            mapped_keys[k] = qhex

    missing_ftb_keys = sorted(set(orig_keys) - set(mapped_keys))
    extra_ftb_keys = sorted(set(mapped_keys) - set(orig_keys))
    mismatched_hex = [
        k for k in set(orig_keys) & set(mapped_keys) if orig_keys[k] != mapped_keys[k]
    ]

    # Graph integrity: broken links, symmetry, cycles (Kahn), reachability
    broken_prereqs = []
    broken_nexts = []
    asymmetric_edges = []
    optional_gating_main = []

    adj: dict[str, list[str]] = {qid: [] for qid in by_id}
    indeg: dict[str, int] = {qid: 0 for qid in by_id}

    for qid, q in by_id.items():
        for p in q["prerequisites"]:
            if p not in by_id:
                broken_prereqs.append((qid, p))
                continue
            adj[p].append(qid)
            indeg[qid] += 1
            if qid not in by_id[p]["next_quests"]:
                asymmetric_edges.append(("missing_in_next", p, qid))
            if not q.get("optional", False) and by_id[p].get("optional", False):
                optional_gating_main.append((qid, p))
        for n in q["next_quests"]:
            if n not in by_id:
                broken_nexts.append((qid, n))
            elif qid not in by_id[n]["prerequisites"]:
                asymmetric_edges.append(("missing_in_prereq", qid, n))

    # Kahn's topological sort for cycle detection
    q_kahn = deque([qid for qid, d in indeg.items() if d == 0])
    visited_kahn = 0
    indeg_work = dict(indeg)
    while q_kahn:
        u = q_kahn.popleft()
        visited_kahn += 1
        for v in adj[u]:
            indeg_work[v] -= 1
            if indeg_work[v] == 0:
                q_kahn.append(v)

    cycle_nodes = [qid for qid, d in indeg_work.items() if d > 0]

    # Reachability from roots (and specifically from v6:main/prologue/e6_s00)
    roots = [qid for qid, d in indeg.items() if d == 0]
    reachable = set()
    bfs = deque(["v6:main/prologue/e6_s00"])
    if "v6:main/prologue/e6_s00" in by_id:
        reachable.add("v6:main/prologue/e6_s00")
        while bfs:
            u = bfs.popleft()
            for v in adj[u]:
                if v not in reachable:
                    reachable.add(v)
                    bfs.append(v)
    unreachable_from_s00 = sorted(set(by_id) - reachable)

    # Wired-only reachability (respecting 'any' vs 'all' prereq mode)
    wired_reachable = set()
    changed = True
    while changed:
        changed = False
        for qid, q in by_id.items():
            if qid in wired_reachable:
                continue
            av = q["unlock_conditions"]["availability"]
            if av in ("pending_mod_install", "pending_mechanic"):
                continue
            prereqs = q["prerequisites"]
            if not prereqs:
                ok = True
            elif q["prerequisite_mode"] == "any":
                ok = any(p in wired_reachable for p in prereqs)
            else:
                ok = all(p in wired_reachable for p in prereqs)
            if ok:
                wired_reachable.add(qid)
                changed = True

    blocked_by_pending = sorted(set(by_id) - wired_reachable)
    avail_counts = Counter(q["unlock_conditions"]["availability"] for q in by_id.values())

    # Redline & color-code scan on non-catalog quests
    redline_hits = []
    bad_color_hits = []
    for q in all_quests:
        if q["category"] == "catalog":
            continue
        blob = " ".join([q["title"], q["subtitle"], q["summary"], *q["narrative_lines"]])
        for term in FORBIDDEN_TERMS:
            if term in blob:
                redline_hits.append({"id": q["id"], "term": term})
        for m in re.finditer(r"&[0-9a-zA-Z]", blob):
            code = m.group(0)
            if code not in ALLOWED_COLOR_CODES:
                bad_color_hits.append({"id": q["id"], "code": code})

    report = {
        "schema_version": "v6-1.0",
        "counts": {
            "by_file": bucket_counts,
            "total_quests": len(all_quests),
            "ftb_v61_expected": len(orig_keys),
            "ftb_v61_mapped": len(mapped_keys),
            "availability_breakdown": dict(avail_counts),
        },
        "graph_audit": {
            "roots": roots,
            "duplicate_ids": duplicate_ids,
            "missing_required_fields": missing_fields,
            "missing_ftb_keys": missing_ftb_keys,
            "extra_ftb_keys": extra_ftb_keys,
            "mismatched_ftb_hex_ids": mismatched_hex,
            "broken_prerequisites": broken_prereqs,
            "broken_next_quests": broken_nexts,
            "asymmetric_edges": asymmetric_edges,
            "cycle_nodes": cycle_nodes,
            "unreachable_from_prologue_root": unreachable_from_s00,
            "optional_gating_mandatory_mainline": optional_gating_main,
            "wired_reachable_count": len(wired_reachable),
            "blocked_by_pending_count": len(blocked_by_pending),
            "blocked_by_pending_ids": blocked_by_pending,
        },
        "content_redlines": {
            "forbidden_term_hits": redline_hits,
            "disallowed_color_code_hits": bad_color_hits,
        },
        "passed": (
            not duplicate_ids
            and not missing_fields
            and not missing_ftb_keys
            and not extra_ftb_keys
            and not mismatched_hex
            and not broken_prereqs
            and not broken_nexts
            and not asymmetric_edges
            and not cycle_nodes
            and not unreachable_from_s00
            and not optional_gating_main
            and not redline_hits
            and not bad_color_hits
        ),
    }

    (QDIR / "quest_graph_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Phase 1 Validation Passed:", report["passed"])
    print("Counts:", json.dumps(report["counts"], ensure_ascii=False))
    print("Cycles:", len(cycle_nodes), "| Broken:", len(broken_prereqs)+len(broken_nexts), "| Unreachable:", len(unreachable_from_s00), "| Optional gating main:", len(optional_gating_main))
    print("Wired reachable:", len(wired_reachable), "| Blocked by pending/uninstalled LB:", len(blocked_by_pending))
    print("Redline hits:", len(redline_hits), "| Bad color codes:", len(bad_color_hits))
    if not report["passed"]:
        print(json.dumps(report, ensure_ascii=False, indent=2)[:2000])
        raise SystemExit(1)


if __name__ == "__main__":
    main()
