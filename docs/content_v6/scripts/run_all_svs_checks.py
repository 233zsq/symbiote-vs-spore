"""Master Offline Verification Runner: Execute all GPT tools/ checks and all docs/content_v6 checks."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "docs" / "content_v6" / "scripts"
RHINO_JAR = Path(r"D:\wj\mc\.minecraft\versions\Elemental Awakening\mods\rhino-forge-2001.2.3-build.10.jar")
GSON_JAR = ROOT / ".map-work" / "server" / "libraries" / "com" / "google" / "code" / "gson" / "gson" / "2.10.1" / "gson-2.10.1.jar"
AQ_JAR = ROOT / ".cache" / "svs-production" / "arcquest" / "arc_quest-forge1.20.1-1.0.9-all.jar"
FORGE_LIBS = ROOT / ".map-work" / "server" / "libraries"


def run_step(label: str, cmd: list[str]) -> None:
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    status = "PASS" if res.returncode == 0 else "FAIL"
    print(f"[{status}] {label} (rc={res.returncode})")
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr)
        raise SystemExit(f"Verification failed at: {label}")


def main() -> None:
    py = [sys.executable, "-B", "-X", "utf8"]
    checks: list[tuple[str, list[str]]] = [
        ("KubeJS/Rhino static scanner (all scripts)", [*py, "tools/check_kubejs_rhino.py", "kubejs", "tools/svs_fieldtest",
                                                       "docs/content_v6/scripts/svs_item_lore_v6.js",
                                                       "docs/content_v6/scripts/svs_slu_tickets.js",
                                                       "docs/content_v6/scripts/svs_m25_hivemind.js",
                                                       "docs/content_v6/scripts/svs_arcquest_v6_runtime.js"]),
        ("Repository JSON integrity (1181 files)", [*py, "tools/check_json.py"]),
        ("Main 5 arena NBTs --check", [*py, "tools/build_svs_arenas.py", "--check"]),
        ("Main 5 arena NBT geometry tests", [*py, "tools/test_svs_arenas.py"]),
        ("Endgame 2 arena NBTs --check", [*py, "docs/content_v6/scripts/build_svs_endgame_arenas.py", "--check"]),
        ("Endgame 2 arena NBT geometry tests", [*py, "docs/content_v6/scripts/test_endgame_arenas.py"]),
        ("Fieldtest chapter & bindings tests", [*py, "tools/test_svs_fieldtest.py"]),
        ("GPT fieldtest ZIPs --check", [*py, "tools/build_svs_fieldtest.py", "--check"]),
        ("ArcQuest AQ-2 prologue unit tests", [*py, "tools/test_svs_arcquest.py"]),
    ]
    if AQ_JAR.is_file() and FORGE_LIBS.is_dir():
        checks.append(("ArcQuest AQ-2 ZIP + Java validator", [*py, "tools/build_svs_arcquest.py", "--check", "--jar", str(AQ_JAR), "--libraries", str(FORGE_LIBS)]))
    else:
        checks.append(("ArcQuest AQ-2 ZIP --check", [*py, "tools/build_svs_arcquest.py", "--check"]))

    if RHINO_JAR.is_file() and GSON_JAR.is_file():
        cp = f"{RHINO_JAR};{GSON_JAR}"
        checks.extend([
            ("Pinned Rhino runtime (12 GPT + AQ-2 fixtures)", [*py, "tools/test_svs_runtime.py", "--rhino", str(RHINO_JAR), "--gson", str(GSON_JAR)]),
            ("Pinned Rhino: svs_item_lore_v6.js", ["java", "-Dfile.encoding=UTF-8", "-cp", cp, "tools/RhinoRegression.java",
                                                   "docs/content_v6/scripts/test_lore_rhino_fixture.js",
                                                   "docs/content_v6/scripts/svs_item_lore_v6.js",
                                                   "docs/content_v6/scripts/test_lore_assert_fixture.js"]),
            ("Pinned Rhino: svs_slu_tickets.js", ["java", "-Dfile.encoding=UTF-8", "-cp", cp, "tools/RhinoRegression.java",
                                                  "docs/content_v6/scripts/test_slu_server_fixture.js",
                                                  "docs/content_v6/scripts/svs_slu_tickets.js",
                                                  "docs/content_v6/scripts/test_slu_tickets_fixture.js"]),
            ("Pinned Rhino: svs_m25_hivemind.js", ["java", "-Dfile.encoding=UTF-8", "-cp", cp, "tools/RhinoRegression.java",
                                                   "docs/content_v6/scripts/test_m25_server_fixture.js",
                                                   "docs/content_v6/scripts/svs_m25_hivemind.js",
                                                   "docs/content_v6/scripts/test_m25_hivemind_fixture.js"]),
            ("Pinned Rhino: svs_arcquest_v6_runtime.js", ["java", "-Dfile.encoding=UTF-8", "-cp", cp, "tools/RhinoRegression.java",
                                                          "docs/content_v6/scripts/test_arcquest_v6_server_fixture.js",
                                                          "docs/content_v6/scripts/svs_arcquest_v6_runtime.js",
                                                          "docs/content_v6/scripts/test_arcquest_v6_runtime_fixture.js"]),
        ])

    checks.extend([
        ("Node quest bridge v6 tests", ["node", "tools/test_quest_bridge_v6.cjs"]),
        ("4-Mod Localization parity (382 keys)", [*py, "docs/content_v6/scripts/validate_mod_localizations.py"]),
        ("Full Phase 1-4 + Packages + ArcQuest Java audit", [*py, "docs/content_v6/scripts/validate_phase4_all.py"]),
    ])

    for label, cmd in checks:
        run_step(label, cmd)
    print(f"\nALL {len(checks)}/{len(checks)} CHECKS PASSED.")


if __name__ == "__main__":
    main()
