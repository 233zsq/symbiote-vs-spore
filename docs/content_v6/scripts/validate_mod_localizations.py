"""Workstream A Validator: Verify 100% key coverage and strict placeholder parity on all 4 mod zh_cn overlays."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LOC_DIR = ROOT / "docs" / "content_v6" / "localization"
SRC_PATH = LOC_DIR / "missing_en_source.json"
ZH_DIR = LOC_DIR / "zh_cn_overlays"

PLACEHOLDER_RE = re.compile(r"%(?:\d+\$)?(?:\.\d+)?[sdfx%]|\{[a-zA-Z0-9_]+\}")
FORBIDDEN_TERMS = [
    "先行者", "战地手册", "守夜人", "天外四客", "天外来客",
    "宣誓效忠", "终焉君王", "Mod 冲突", "删档重开", "真菌之王",
]


def main() -> None:
    en_all = json.loads(SRC_PATH.read_text(encoding="utf-8"))
    expected_counts = {
        "souls_like_bosses": 13,
        "silence_s_defense_tower": 10,
        "aquamirae": 66,
        "bookofdragons": 293,
    }
    errors = []
    total_keys = 0
    for mod, exp_count in expected_counts.items():
        en_map = en_all[mod]
        zh_path = ZH_DIR / f"{mod}.zh_cn.json"
        if not zh_path.is_file():
            errors.append(("missing_file", str(zh_path)))
            continue
        zh_map = json.loads(zh_path.read_text(encoding="utf-8"))
        if set(zh_map) != set(en_map):
            errors.append(("key_mismatch", mod, sorted(set(en_map) - set(zh_map)), sorted(set(zh_map) - set(en_map))))
        if len(zh_map) != exp_count:
            errors.append(("count_mismatch", mod, len(zh_map), exp_count))
        for k, zh_val in zh_map.items():
            if not isinstance(zh_val, str) or not zh_val.strip():
                errors.append(("empty_value", mod, k))
                continue
            en_ph = Counter(PLACEHOLDER_RE.findall(en_map[k]))
            zh_ph = Counter(PLACEHOLDER_RE.findall(zh_val))
            if en_ph != zh_ph:
                errors.append(("placeholder_mismatch", mod, k, dict(en_ph), dict(zh_ph)))
            for term in FORBIDDEN_TERMS:
                if term in zh_val:
                    errors.append(("redline_term", mod, k, term))
        total_keys += len(zh_map)

    passed = total_keys == 382 and not errors
    print("Mod Localization Validation Passed:", passed)
    print(f"Total keys verified: {total_keys} ({expected_counts})")
    print("Errors:", errors)
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
