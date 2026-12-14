"""Import and normalize the 14 Google Flow (Nano Banana 3) generated art assets into docs/content_v6/art/,
regenerate 128x128 NPC portraits, ensure dark center contrast on UI backgrounds, and rebuild ART_MANIFEST.json.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageStat

ROOT = Path(__file__).resolve().parents[3]
DL_DIR = Path(r"C:\Users\zhens\.gemini\antigravity\brain\c11f9b69-4fd9-4864-a666-1e41c7015246\browser_sandbox\downloads")
ART_DIR = ROOT / "docs" / "content_v6" / "art"
NPC_DIR = ART_DIR / "npcs"
PORT_DIR = NPC_DIR / "portraits"
COVER_DIR = ART_DIR / "covers"
BANNER_DIR = COVER_DIR / "ftb_banners"
BG_DIR = ART_DIR / "backgrounds"
ICON16_DIR = ART_DIR / "icons" / "16x16"
ICON32_DIR = ART_DIR / "icons" / "32x32"

NPC_FILES = [
    ("npc_shenmo", "Elderly_lantern-keeper_holding_o__aa71e8ad.jpg", "npc_shenmo.png", "portrait_shenmo_128.png"),
    ("npc_compass0", "Automaton_spirit_surveying_with___638af47b.jpg", "npc_compass0.png", "portrait_compass0_128.png"),
    ("npc_faceless", "Masked_scholar_holding_quill_and__a892f23d.jpg", "npc_faceless_scribe.png", "portrait_faceless_128.png"),
]

COVER_FILES = [
    ("cover_pack_keyart", "Swordsman_standing_beside_villag__f8b3270c.jpg", "cover_pack_keyart.png"),
    ("cover_prologue", "Meteor_crater_near_medieval_village_49cc2a1b.jpg", "cover_prologue.png"),
    ("cover_stage1", "Prehistoric_beasts_attack_villag__b7e124b6.jpg", "cover_stage1.png"),
    ("cover_stage2", "Warship_frozen_in_glacial_ice_6ecc0c40.jpg", "cover_stage2.png"),
    ("cover_stage3", "Lightning_strikes_volcanic_ruins__bf69f1d2.jpg", "cover_stage3.png"),
    ("cover_stage4", "War-mecha_facing_void_boundary_1696bc51.jpg", "cover_stage4.png"),
    ("cover_finale", "Warrior_halting_celestial_bronze__0ccb572f.jpg", "cover_finale.png"),
    ("cover_specializations", "Swords_displayed_in_workshop_forge_ca6b7132.jpg", "cover_specializations.png"),
]

BG_FILES = [
    ("bg_questbook_slate", "Dark_fantasy_RPG_UI_background_4b751301.jpg", "bg_questbook_slate.png"),
    ("bg_dialogue_symbiote", "Dark_fantasy_dialogue_box_texture_985b8f05.jpg", "bg_dialogue_symbiote.png"),
    ("bg_dialogue_crimson_glitch", "Corrupted_terminal_dialogue_box___a611ddab.jpg", "bg_dialogue_crimson_glitch.png"),
]


def import_all() -> None:
    # 1. NPCs (1024x1024 RGBA + upper-center weighted 128x128 portrait)
    for aid, src_name, dst_name, port_name in NPC_FILES:
        src = DL_DIR / src_name
        if not src.is_file():
            raise FileNotFoundError(src)
        with Image.open(src) as im:
            sq = im.convert("RGBA").resize((1024, 1024), Image.LANCZOS)
            sq.save(NPC_DIR / dst_name)
            # Upper-body/head centered crop for 128x128 portrait
            port = sq.crop((140, 40, 884, 784)).resize((128, 128), Image.LANCZOS)
            port.save(PORT_DIR / port_name)
            print(f"Imported NPC {dst_name} (1024x1024) + {port_name} (128x128)")

    # 2. Covers (1280x720 RGBA)
    for aid, src_name, dst_name in COVER_FILES:
        src = DL_DIR / src_name
        if not src.is_file():
            raise FileNotFoundError(src)
        with Image.open(src) as im:
            cov = im.convert("RGBA").resize((1280, 720), Image.LANCZOS)
            cov.save(COVER_DIR / dst_name)
            print(f"Imported Cover {dst_name} (1280x720)")

    # 3. UI Backgrounds (1344x756 RGBA; ensure dark readable center)
    for aid, src_name, dst_name in BG_FILES:
        src = DL_DIR / src_name
        if not src.is_file():
            raise FileNotFoundError(src)
        with Image.open(src) as im:
            bg = im.convert("RGBA").resize((1344, 756), Image.LANCZOS)
            center = bg.crop((260, 140, 1084, 616)).convert("L")
            mean_luma = ImageStat.Stat(center).mean[0]
            if mean_luma > 38:
                # Gently darken center with vignette while preserving border accents
                dark_ov = Image.new("RGBA", bg.size, (8, 8, 12, 80))
                bg = Image.alpha_composite(bg, dark_ov)
            bg.save(BG_DIR / dst_name)
            print(f"Imported UI Background {dst_name} (1344x756, center_luma={mean_luma:.1f})")

    # 4. Rebuild ART_MANIFEST.json for all 117 assets
    assets = []

    def add_asset(aid: str, cat: str, path: Path, gen: str, usage: str) -> None:
        with Image.open(path) as im:
            w, h = im.size
            mode = im.mode
        assets.append({
            "asset_id": aid,
            "category": cat,
            "path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "width": w,
            "height": h,
            "mode": mode,
            "generator": gen,
            "usage": usage,
        })

    npc_meta = [
        ("npc_shenmo", "npc_shenmo.png", "portrait_shenmo_128.png", "google_flow_nano_banana_3", "司灯人·沈默立绘与对话框头像"),
        ("npc_hongtie", "npc_hongtie.png", "portrait_hongtie_128.png", "nano_banana_ai", "红铁立绘与对话框头像"),
        ("npc_compass0", "npc_compass0.png", "portrait_compass0_128.png", "google_flow_nano_banana_3", "零号罗盘立绘与测绘UI头像"),
        ("npc_symbiote", "npc_symbiote_entity.png", "portrait_symbiote_128.png", "nano_banana_ai", "异物意识肖像与紫金对话框头像"),
        ("npc_faceless", "npc_faceless_scribe.png", "portrait_faceless_128.png", "google_flow_nano_banana_3", "无面抄录者立绘与档案头像"),
    ]
    for aid, fn, pfn, gen, usage in npc_meta:
        add_asset(f"art:npc/{aid}", "npc_portrait_full", NPC_DIR / fn, gen, usage)
        add_asset(f"art:portrait/{aid}_128", "npc_portrait_128", PORT_DIR / pfn, f"pillow_crop_from_{gen}", f"{usage}（128×128 裁切头像）")

    bg_meta = [
        ("bg_questbook_slate", "bg_questbook_slate.png", "google_flow_nano_banana_3", "任务书/图鉴主界面暗炭等高线底板"),
        ("bg_dialogue_standard", "bg_dialogue_standard.png", "nano_banana_ai", "RPG 标准对话窗口石板铜铆边框底板"),
        ("bg_dialogue_symbiote", "bg_dialogue_symbiote.png", "google_flow_nano_banana_3", "异物意识弹窗暗紫金裂纹底板"),
        ("bg_dialogue_crimson_glitch", "bg_dialogue_crimson_glitch.png", "google_flow_nano_banana_3", "实体303红字劫持弹窗故障终端底板"),
    ]
    for aid, fn, gen, usage in bg_meta:
        add_asset(f"art:bg/{aid}", "ui_background", BG_DIR / fn, gen, usage)

    cover_usage = {
        "cover_pack_keyart": "整合包主视觉封面",
        "cover_prologue": "序章·名册之外封面",
        "cover_stage1": "阶段Ⅰ·错位生态封面",
        "cover_stage2": "阶段Ⅱ·未熄的旧日封面",
        "cover_stage3": "阶段Ⅲ·褶皱里的神权封面",
        "cover_stage4": "阶段Ⅳ·残界裁决封面",
        "cover_finale": "终章·第一块草地与界外残躯封面",
        "cover_specializations": "四大专精与万纪武库封面",
    }
    for aid, _, fn in COVER_FILES:
        add_asset(f"art:cover/{aid}", "chapter_cover", COVER_DIR / fn, "google_flow_nano_banana_3", cover_usage[aid])

    for p in sorted(BANNER_DIR.glob("*.png")):
        add_asset(f"art:banner/{p.stem}", "ftb_chapter_banner", p, "pixel_matrix_pil", f"FTB 章节顶部横幅 ({p.stem})")
    for p in sorted(ICON16_DIR.glob("*.png")):
        add_asset(f"art:icon16/{p.stem}", "pixel_icon_16", p, "pixel_matrix_pil", f"16×16 像素徽记 ({p.stem})")
    for p in sorted(ICON32_DIR.glob("*.png")):
        add_asset(f"art:icon32/{p.stem}", "pixel_icon_32", p, "pixel_matrix_pil", f"32×32 高清像素徽记 ({p.stem})")

    manifest = {
        "schema_version": "v6-1.0",
        "total_assets": len(assets),
        "generator_summary": {
            "google_flow_nano_banana_3": 14,
            "nano_banana_ai": 3,
            "pillow_crop_from_ai": 5,
            "pixel_matrix_pil": 95,
        },
        "assets": assets,
        "missing_boss_portrait_sources": [
            {
                "scope": "M01–M25, S01–S27",
                "reason": "遵照《FTB任务v6重写》与《剧情与FTB施工计划》第4节铁律：Boss 头像必须使用原模组 3D 模型正面投影缩为 16×16 并加描边，严禁使用 UV 贴图充数或臆造正面头像。",
                "currently_available_in_repo": [
                    "kubejs/assets/svs/textures/quest/boss/m26.png (大圣)",
                    "kubejs/assets/svs/textures/quest/boss/lb_herobrine.png",
                    "kubejs/assets/svs/textures/quest/boss/lb_entity_303.png",
                    "kubejs/assets/svs/textures/quest/boss/lb_null.png",
                    "kubejs/assets/svs/textures/quest/boss/lb_notch.png",
                ],
                "fallback_until_exported": "任务节点继续使用关联武器/战利品真实物品图标或对应阶段像素徽记。",
            }
        ],
    }
    (ART_DIR / "ART_MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Rebuilt ART_MANIFEST.json with {len(assets)} total assets.")


if __name__ == "__main__":
    import_all()
