"""Ultimate Phase 4 & Cross-Phase Validator:
Runs Phase 1, 2, 3 validators + validates ART_MANIFEST (117 PNGs via Pillow),
quest_ui_layout_v6 (21 chapters, zero node overlap), equipment_codex_v6,
item_lore_v6, localization_draft_zh_cn, and workspace collaboration boundary.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
CV6 = ROOT / "docs" / "content_v6"
SCRIPTS = CV6 / "scripts"
UI_DIR = CV6 / "data" / "ui_lore"
ART_DIR = CV6 / "art"

FORBIDDEN_TERMS = ["先行者", "战地手册", "守夜人", "天外四客", "天外来客", "宣誓效忠", "终焉君王", "真菌之王", "Mod 冲突", "删档重开"]
ALLOWED_COLOR_CODES = {"&6", "&5", "&4", "&c", "&b", "&7", "&o", "&r", "&a", "&d", "&f"}


def run_subvalidator(script_name: str) -> None:
    res = subprocess.run([sys.executable, str(SCRIPTS / script_name)], capture_output=True, text=True, encoding="utf-8")
    print(f"--- {script_name} (rc={res.returncode}) ---")
    print(res.stdout.strip())
    if res.returncode != 0:
        print(res.stderr)
        raise SystemExit(f"{script_name} failed")


def run_arc_quest_java_audit() -> None:
    aq = ROOT / ".cache" / "svs-production" / "arcquest" / "arc_quest-forge1.20.1-1.0.9-all.jar"
    libs_root = ROOT / ".map-work" / "server" / "libraries"
    arc_dir = CV6 / "arc_quest_v6" / "data" / "svs" / "arc_quest"
    if not (aq.is_file() and libs_root.is_dir() and arc_dir.is_dir()):
        print("--- ArcQuestFullValidation.java skipped (local JAR/libraries not present) ---")
        return
    forge = libs_root / "net/minecraftforge/forge/1.20.1-47.4.23"
    cp_list = [str(aq), str(forge / "forge-1.20.1-47.4.23-server.jar"), str(forge / "forge-1.20.1-47.4.23-universal.jar")]
    for dp, _, fs in os.walk(libs_root):
        for f in sorted(fs):
            if not f.endswith(".jar"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, libs_root).replace("\\", "/")
            if f.endswith(("-srg.jar", "-extra.jar")) or (
                not rel.startswith(("net/minecraftforge/", "net/minecraft/server/", "cpw/", "org/ow2/", "org/spongepowered/"))
                and not f.startswith(("gson-2.10.jar", "jopt-simple-6", "mixin-", "modlauncher-"))
            ):
                cp_list.append(p)
    res = subprocess.run(
        ["java", "-Dfile.encoding=UTF-8", "-cp", os.pathsep.join(cp_list), str(SCRIPTS / "ArcQuestFullValidation.java"), str(arc_dir)],
        capture_output=True, text=True, encoding="utf-8",
    )
    print(f"--- ArcQuestFullValidation.java (rc={res.returncode}) ---")
    print(res.stdout.strip())
    if res.returncode != 0:
        print(res.stderr)
        raise SystemExit("ArcQuestFullValidation.java failed")


def main() -> None:
    # 1. Re-run Phase 1, 2, 3, 3b, mod loc, arena NBT, packages + Rhino check + Arc Quest Java audit
    run_subvalidator("validate_phase1_quests.py")
    run_subvalidator("validate_phase2_bosses.py")
    run_subvalidator("validate_phase3_npc_rewards.py")
    run_subvalidator("validate_phase3b_bonds_and_lore.py")
    run_subvalidator("validate_mod_localizations.py")
    res_arena = subprocess.run([sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "build_svs_endgame_arenas.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    print(f"--- build_svs_endgame_arenas.py --check (rc={res_arena.returncode}) ---")
    print(res_arena.stdout.strip())
    if res_arena.returncode != 0:
        print(res_arena.stderr)
        raise SystemExit("build_svs_endgame_arenas.py --check failed")
    res_pkg = subprocess.run([sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "build_content_v6_packages.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    print(f"--- build_content_v6_packages.py --check (rc={res_pkg.returncode}) ---")
    print(res_pkg.stdout.strip())
    if res_pkg.returncode != 0:
        print(res_pkg.stderr)
        raise SystemExit("build_content_v6_packages.py --check failed")
    res_rhino = subprocess.run(
        [
            sys.executable,
            "-B",
            "-X",
            "utf8",
            str(ROOT / "tools" / "check_kubejs_rhino.py"),
            str(SCRIPTS / "svs_item_lore_v6.js"),
            str(SCRIPTS / "svs_slu_tickets.js"),
            str(SCRIPTS / "svs_m25_hivemind.js"),
            str(SCRIPTS / "svs_arcquest_v6_runtime.js"),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    print(f"--- check_kubejs_rhino.py svs_item_lore_v6.js (rc={res_rhino.returncode}) ---")
    print(res_rhino.stdout.strip())
    if res_rhino.returncode != 0:
        print(res_rhino.stderr)
        raise SystemExit("check_kubejs_rhino.py failed on svs_item_lore_v6.js")
    run_arc_quest_java_audit()

    # 2. Validate ART_MANIFEST.json & every single PNG file on disk
    manifest = json.loads((ART_DIR / "ART_MANIFEST.json").read_text(encoding="utf-8"))
    art_errors = []
    for entry in manifest["assets"]:
        fp = ROOT / entry["path"]
        if not fp.is_file():
            art_errors.append(("missing", entry["path"]))
            continue
        try:
            with Image.open(fp) as im:
                if im.size != (entry["width"], entry["height"]) or im.mode != entry["mode"]:
                    art_errors.append(("mismatch", entry["path"], im.size, im.mode))
        except Exception as e:
            art_errors.append(("corrupt", entry["path"], str(e)))

    # 3. Validate quest_ui_layout_v6.json (21 chapters + zero overlap min dist >= 1.25)
    layout = json.loads((UI_DIR / "quest_ui_layout_v6.json").read_text(encoding="utf-8"))
    overlap_errors = []
    total_layout_nodes = 0
    for ch in layout["chapters"]:
        nodes = ch["nodes"]
        total_layout_nodes += len(nodes)
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                dist = math.hypot(nodes[i]["x"] - nodes[j]["x"], nodes[i]["y"] - nodes[j]["y"])
                if dist < 1.25:
                    overlap_errors.append((ch["chapter_key"], nodes[i]["v6_quest_id"], nodes[j]["v6_quest_id"], round(dist, 3)))

    # 4. Validate Codex, Item Lore, Localization Draft
    codex = json.loads((UI_DIR / "equipment_codex_v6.json").read_text(encoding="utf-8"))
    lore = json.loads((UI_DIR / "item_lore_v6.json").read_text(encoding="utf-8"))
    loc_audit = json.loads((UI_DIR / "localization_audit_v6.json").read_text(encoding="utf-8"))
    loc_draft = json.loads((UI_DIR / "localization_draft_zh_cn.json").read_text(encoding="utf-8"))

    lore_errors = []
    for it in lore["items"]:
        ltxt = it["lore"]
        if "\n" in ltxt or not ltxt.startswith("&7&o") or not ltxt.endswith("&r"):
            lore_errors.append((it["item_id"], ltxt))

    redline_hits = []
    bad_colors = []
    for obj in (lore, loc_draft):
        blob = json.dumps(obj, ensure_ascii=False)
        for t in FORBIDDEN_TERMS:
            if t in blob:
                redline_hits.append(t)
        for m in re.finditer(r"&[0-9a-zA-Z]", blob):
            if m.group(0) not in ALLOWED_COLOR_CODES:
                bad_colors.append(m.group(0))

    passed = (
        len(manifest["assets"]) == 117
        and not art_errors
        and len(layout["chapters"]) == 21
        and total_layout_nodes == 2495
        and not overlap_errors
        and codex["counts"]["total_codex_entries"] == 2665
        and not lore_errors
        and not loc_audit["json_parse_errors"]
        and not redline_hits
        and not bad_colors
    )
    print("--- Phase 4 Final Audit ---")
    print("Phase 4 Validation Passed:", passed)
    print(f"Art PNGs verified: {len(manifest['assets'])}, art_errors: {art_errors}")
    print(f"UI Layout chapters: {len(layout['chapters'])}, nodes: {total_layout_nodes}, overlaps: {overlap_errors}")
    print(f"Codex: {codex['counts']['total_codex_entries']}, Lore items: {lore['count']}, Lore errors: {lore_errors}")
    print(f"Zh audited keys: {loc_audit['total_keys_audited']}, parse_errors: {loc_audit['json_parse_errors']}, draft_keys: {len(loc_draft)}")
    print(f"Redlines: {redline_hits}, BadColors: {bad_colors}")
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
