"""Phase 4 Pixel Art & FTB Banner Generator:
Generates 35+ crisp 16x16 & 32x32 deep-outlined pixel icons and 21 256x48 RGBA FTB chapter banners
strictly inside docs/content_v6/art/.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
ART_DIR = ROOT / "docs" / "content_v6" / "art"
ICON16_DIR = ART_DIR / "icons" / "16x16"
ICON32_DIR = ART_DIR / "icons" / "32x32"
BANNER_DIR = ART_DIR / "covers" / "ftb_banners"

for d in (ICON16_DIR, ICON32_DIR, BANNER_DIR):
    d.mkdir(parents=True, exist_ok=True)

# 16x16 pixel matrices with semantic palette keys; '.' = transparent, 'K' = dark outline
PALETTE = {
    ".": (0, 0, 0, 0),
    "K": (18, 16, 22, 255),
    "G": (235, 185, 58, 255),   # Gold
    "g": (168, 118, 28, 255),   # Dark Gold
    "Y": (255, 232, 130, 255),  # Bright Gold/Light
    "S": (196, 206, 218, 255),  # Steel
    "s": (110, 122, 138, 255),  # Dark Steel
    "W": (244, 246, 250, 255),  # White
    "C": (72, 218, 235, 255),   # Cyan
    "c": (36, 132, 158, 255),   # Dark Cyan
    "P": (176, 86, 235, 255),   # Symbiote Purple
    "p": (102, 36, 152, 255),   # Dark Purple
    "R": (228, 62, 62, 255),    # Crimson
    "r": (142, 28, 34, 255),    # Dark Crimson
    "O": (245, 132, 42, 255),   # Flame Orange
    "o": (175, 68, 20, 255),    # Dark Orange
    "E": (76, 206, 118, 255),   # Emerald Green
    "e": (36, 128, 68, 255),    # Dark Green
    "B": (186, 132, 74, 255),   # Bronze / Wood
    "b": (112, 72, 38, 255),    # Dark Bronze
    "D": (56, 54, 68, 255),     # Dark Slate
    "M": (212, 178, 128, 255),  # Bone / Ivory
}

ICONS_16 = {
    "emblem_crown": [
        "................",
        ".......KK.......",
        "..K...KYYK...K..",
        ".KYK..KGGK..KYK.",
        ".KGYK.KGGK.KYGK.",
        ".KGGKKGYYGKKGGK.",
        ".KGGGGGGGGGGGGK.",
        ".KGGCRGGGGCRGGK.",
        ".KGGGGGGGGGGGGK.",
        ".KggggggggggggK.",
        "..KKKKKKKKKKKK..",
        "..KGGGGYYGGGGK..",
        "..KggggggggggK..",
        "...KKKKKKKKKK...",
        "................",
        "................",
    ],
    "emblem_claw": [
        "................",
        ".....KK...KK....",
        "....KWWK.KWWK...",
        "...KWSK..KWSK...",
        "..KWssK.KWssK.K.",
        "..KssK..KssKKWK.",
        "..KsK...KsKKWSK.",
        "...K.KK.KKKWssK.",
        "....KRRKKssKssK.",
        "...KRRRRKssKsK..",
        "..KRRooRRKKsK...",
        "..KRoKKoRK......",
        "..KRK..KRK......",
        "...K....K.......",
        "................",
        "................",
    ],
    "emblem_fortress": [
        "................",
        ".KKK..KKKK..KKK.",
        ".KSDK.KSSK.KDSK.",
        ".KSSKKSSSSKKSSK.",
        ".KSSSSSSSSSSSSK.",
        ".KssDDssssDDssK.",
        ".KssKKKKKKKKssK.",
        ".KssKDDDDDDKssK.",
        ".KssKDGGGGDKssK.",
        ".KssKDGYYGDKssK.",
        ".KssKDGYYGDKssK.",
        ".KssKDGGGGDKssK.",
        ".KssKDDDDDDKssK.",
        ".KKKKKKKKKKKKKK.",
        "................",
        "................",
    ],
    "emblem_flame": [
        "................",
        ".......KK.......",
        "......KOOK......",
        ".....KOOYYK.....",
        "....KOOYYGYK....",
        "...KooOYYYYOK...",
        "..KooOOYYYYOOK..",
        "..KoOOYYWWYYOK..",
        "..KoOOYYWWYYOK..",
        "..KooOYYYYYYoK..",
        "...KooOOOOOorK..",
        "....KrrrrrrrK...",
        ".....KrrrrrK....",
        "......KKKKK.....",
        "................",
        "................",
    ],
    "emblem_throne": [
        "................",
        "......KKKK......",
        ".....KGGGGK.....",
        "....KGYYYYGK....",
        "....KGGGGGGK....",
        "....KggKKggK....",
        "...KKDDDDDDKK...",
        "..KDDDDDDDDDDK..",
        "..KDDGGGGGGDDK..",
        "..KDDGDDDDGDDK..",
        "..KDDDDDDDDDDK..",
        "..KDDKDDDDKDDK..",
        "..KDDK....KDDK..",
        "..KKKK....KKKK..",
        "................",
        "................",
    ],
    "emblem_orbital": [
        "................",
        "......KKKK......",
        "....KKCCCCKK....",
        "...KCCKKKKCCK...",
        "..KCKKGGGGKKCK..",
        "..KCKGYYYYGKCK..",
        ".KCKKGWWWWGKKCK.",
        ".KCKGYWWWWYGKCk.".replace("k", "K"),
        ".KCKKGWWWWGKKCK.",
        "..KCKGYYYYGKCK..",
        "..KCKKGGGGKKCK..",
        "...KCCKKKKCCK...",
        "....KKCCCCKK....",
        "......KKKK......",
        "................",
        "................",
    ],
    "emblem_arsenal": [
        "................",
        "..KK........KK..",
        ".KWWK......KWWK.",
        ".KWSWK....KWSWK.",
        "..KWSWK..KWSWK..",
        "...KWSWKKWSWK...",
        "....KWSWWSWK....",
        "....KKSSSSKK....",
        "...KGGKKKKGGK...",
        "..KGGK.KK.KGGK..",
        "..KbK.KBBK.KbK..",
        "...K..KBBK..K...",
        "......KGGK......",
        ".......KK.......",
        "................",
        "................",
    ],
    "emblem_forge": [
        "................",
        "................",
        "..KKKKKKKKKKKK..",
        ".KSSSSSSSSSSSSK.",
        ".KSSYYYYYYYYSSK.",
        "..KKKssssssKKK..",
        ".....KssssK.....",
        "....KssssssK....",
        "...KDDDDDDDDK...",
        "...KDOOOOOODK...",
        "...KDOYYYYODK...",
        "...KDDDDDDDDK...",
        "..KKKKKKKKKKKK..",
        "................",
        "................",
        "................",
    ],
    "emblem_turret": [
        "................",
        "................",
        "......KKKKKK....",
        "....KKBBBBBBKK..",
        "...KBBSSSSSSBBK.",
        "...KBSCCCCCCSBK.",
        "...KBBSSSSSSBBK.",
        "....KKBBBBBBKK..",
        "......KDDDDK....",
        ".....KDDDDDDK...",
        "....KDDKDDKDDK..",
        "...KDDK.KK.KDDK.",
        "..KKKK......KKKK",
        "................",
        "................",
        "................",
    ],
    "emblem_dragon": [
        "................",
        "..KK........KK..",
        ".KRRK......KRRK.",
        ".KRORK....KRORK.",
        "..KRORKKKKRORK..",
        "..KRRRRRRRRRRK..",
        "...KRRYYRRYYK...",
        "....KRRRRRRK....",
        "....Kroooork....".replace("k", "K"),
        "...KrrWWWWrrK...",
        "..KrrKWWWWKrrK..",
        "..KrK..KK..KrK..",
        "...K........K...",
        "................",
        "................",
        "................",
    ],
    "emblem_symbiote": [
        "................",
        ".....KKKKKK.....",
        "...KKppppppKK...",
        "..KppPPPPPPppK..",
        ".KpPPKKKKKKPPpK.",
        ".KpPKPPPPPPKPpK.",
        ".KpPKPYYYYPKPpK.",
        ".KpPKPYWWYPKPpK.",
        ".KpPKPYYYYPKPpK.",
        ".KpPKPPPPPPKPpK.",
        "..KpPPsKKsPPpK..",
        "...KKpPPPPpKK...",
        "....KpK..KpK....",
        ".....K....K.....",
        "................",
        "................",
    ],
    "emblem_t2": [
        "................",
        "...KKKKKKKKKK...",
        "..KSSSSSSSSSSK..",
        "..KSWWWWWWWWsK..",
        "..KSsSSSSSSSsK..",
        "..KSsSSWWSSSsK..",
        "..KSsSSWWSSSsK..",
        "..KSsSSWWSSSsK..",
        "..KSsSSWWSSSsK..",
        "...KSsSSSSSsK...",
        "....KSsSSSsK....",
        ".....KSsSsK.....",
        "......KssK......",
        ".......KK.......",
        "................",
        "................",
    ],
    "emblem_t1": [
        "................",
        "...KKKKKKKKKK...",
        "..KCCCCCCCCCCK..",
        "..KCWWWWWWWWcK..",
        "..KCcCCCCCCcCK..",
        "..KCcCCWWCCCcK..",
        "..KCcCCWWCCCcK..",
        "..KCcCCWWCCCcK..",
        "..KCcCCWWCCCcK..",
        "...KCcCCCCCcK...",
        "....KCcCCCcK....",
        ".....KCcCcK.....",
        "......KccK......",
        ".......KK.......",
        "................",
        "................",
    ],
    "emblem_t0": [
        "................",
        "...KKKKKKKKKK...",
        "..KGGGGGGGGGGK..",
        "..KGYWWWWWWYGk..".replace("k", "K"),
        "..KGgGGGGGGgGK..",
        "..KGgGGYYGGGgK..",
        "..KGgGGYYGGGgK..",
        "..KGgGGYYGGGgK..",
        "..KGgGGYYGGGgK..",
        "...KGgGGGGgGK...",
        "....KGgGGgGK....",
        ".....KGggGK.....",
        "......KggK......",
        ".......KK.......",
        "................",
        "................",
    ],
    "emblem_relic": [
        "................",
        "......KKKK......",
        ".....KGGGGK.....",
        "....KGYKKYGK....",
        "...KGYK..KYGK...",
        "...KGK....KGK...",
        "...KGYK..KYGK...",
        "....KGGGGGGK....",
        ".....KEEEEK.....",
        "....KEWWWWEEK...",
        "....KEEEEEEEK...",
        ".....KeeeeeK....",
        "......KKKKK.....",
        "................",
        "................",
        "................",
    ],
    "emblem_hunt": [
        "................",
        "......KKKK......",
        "....KKRRRRKK....",
        "...KRKKKKKKRK...",
        "..KRK..KK..KRK..",
        "..KRK.KWWK.KRK..",
        ".KRKK.KWWK.KKRK.",
        ".KRWWWWWWWWWWKR.".replace("K.", "KK").replace("R.", "K."),
        "..KRK.KWWK.KRK..",
        "..KRK..KK..KRK..",
        "...KRKKKKKKRK...",
        "....KKRRRRKK....",
        "......KKKK......",
        "................",
        "................",
        "................",
    ],
    "emblem_compass": [
        "................",
        ".....KKKKKK.....",
        "...KKBBBBBBKK...",
        "..KBBCCCCCCBBK..",
        "..KBCWWWWWWCBK..",
        ".KBCWWKCCKWWCBK.",
        ".KBCWKRKKRCWCBK.",
        ".KBCWKRRRRKWCBK.",
        ".KBCWWKCCKWWCBK.",
        "..KBCWWWWWWCBK..",
        "..KBBCCCCCCBBK..",
        "...KKBBBBBBKK...",
        ".....KKKKKK.....",
        "................",
        "................",
        "................",
    ],
    "emblem_command": [
        "................",
        "..KKKKKKKKKKKK..",
        ".KBBBBBBBBBBBBK.",
        ".KBMMMMMMMMMMBK.",
        ".KBMGGGGGGGGMBK.",
        ".KBMMMMMMMMMMBK.",
        ".KBMDDDDDDDDMBK.",
        ".KBMMMMMMMMMMBK.",
        ".KBMDDDDDDDDMBK.",
        ".KBMMMMMMMMMMBK.",
        ".KBMGGGGGGGGMBK.",
        ".KBMMMMMMMMMMBK.",
        ".KBBBBBBBBBBBBK.",
        "..KKKKKKKKKKKK..",
        "................",
        "................",
    ],
    "arena_cornelia": [
        "................",
        "......KKKK......",
        ".....KCCCCK.....",
        "....KCWWWWCK....",
        "...KCCWWWWCCK...",
        "..KBBBBBBBBBBK..",
        ".KBBBBCCCCBBBBK.",
        ".KBCCCCCCCCCCBK.",
        "..KBBBBBBBBBBK..",
        "...KbbbbbbbbK...",
        "..KCCKKCCKKCCK..",
        ".KCCCCKKKKCCCCK.",
        "................",
        "................",
        "................",
        "................",
    ],
    "arena_melkor": [
        "................",
        ".....KKKKKK.....",
        "...KKBBBBBBKK...",
        "..KBBGGGGGGbBK..",
        ".KBBGDDDDDDGBBK.",
        ".KBGDDYYYYDDGBK.",
        ".KBGDYYKKYYDGBK.",
        ".KBGDDYKKYDDGBK.",
        ".KBGDDDKYYDDGBK.",
        ".KBBGDDDDDDGBBK.",
        "..KBBGGGGGGbBK..",
        "...KKBBBBBBKK...",
        ".....KKKKKK.....",
        "................",
        "................",
        "................",
    ],
    "arena_nightlord": [
        "................",
        "....KKKKKKKK....",
        "..KKDDDDDDDDKK..",
        ".KDDPPPPPPPPDDK.",
        ".KDPPPWWWWPPPDK.",
        ".KDPPWWDDDDWWPK.",
        ".KDPPWDDDDDDWPK.",
        ".KDPPWDDDDDDWPK.",
        ".KDPPWWDDDDWWPK.",
        ".KDPPPWWWWPPPDK.",
        ".KDDPPPPPPPPDDK.",
        "..KKDDDDDDDDKK..",
        "....KKKKKKKK....",
        "................",
        "................",
        "................",
    ],
    "item_survey_tally": [
        "................",
        "......KKKK......",
        ".....KGGGGK.....",
        "....KBBBBBBK....",
        "...KBBCCCCBBK...",
        "...KBCWWWWCBK...",
        "...KBCWCCWCBK...",
        "...KBCWWWWCBK...",
        "...KBBCCCCBBK...",
        "...KBBGGGGbBK...",
        "...KBBBBBBBBK...",
        "....KbbbbbbK....",
        ".....KKKKKK.....",
        "................",
        "................",
        "................",
    ],
    "item_sage_seal": [
        "................",
        "......KKKK......",
        "....KKYYYYKK....",
        "...KYYGGGGYYK...",
        "..KYGGWWWWGGYK..",
        "..KGGWYYYYWGGK..",
        "..KGGWYKKYWGGK..",
        "..KGGWYYYYWGGK..",
        "..KYGGWWWWGGYK..",
        "...KYYGGGGYYK...",
        "....KKYYYYKK....",
        "......KGGK......",
        "......KGGK......",
        ".......KK.......",
        "................",
        "................",
    ],
    "milestone_badge": [
        "................",
        ".......KK.......",
        "......KYYK......",
        ".....KYGGYK.....",
        "...KKGGGGGGKK...",
        "..KGGYYYYYYGGK..",
        ".KGYWWWWWWWWYGK.",
        "..KGGYYYYYYGGK..",
        "...KKGGGGGGKK...",
        ".....KYGGYK.....",
        "......KYYK......",
        ".......KK.......",
        "......KRRK......",
        ".....KRKKRK.....",
        "................",
        "................",
    ],
}

# Generate 16x16 & 32x32 icons
def render_icon(matrix: list[str]) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(matrix[:16]):
        row = row.ljust(16, ".")[:16]
        for x, ch in enumerate(row):
            px[x, y] = PALETTE.get(ch, (255, 0, 255, 255))
    return im


def make_banner(emblem_img: Image.Image, accent_rgb: tuple[int, int, int], sec_rgb: tuple[int, int, int]) -> Image.Image:
    w, h = 256, 48
    im = Image.new("RGBA", (w, h), (18, 17, 23, 245))
    draw = ImageDraw.Draw(im)
    # Subtle horizontal gradient
    for x in range(w):
        t = x / (w - 1)
        r = int(22 * (1 - t) + accent_rgb[0] * 0.22 * t)
        g = int(20 * (1 - t) + accent_rgb[1] * 0.22 * t)
        b = int(28 * (1 - t) + accent_rgb[2] * 0.22 * t)
        draw.line([(x, 2), (x, h - 3)], fill=(r, g, b, 240))
    # Top/bottom metallic borders
    draw.rectangle([0, 0, w - 1, h - 1], outline=(*accent_rgb, 255), width=2)
    draw.rectangle([3, 3, w - 4, h - 4], outline=(*sec_rgb, 180), width=1)
    # Decorative contour lines on right
    for k in range(4):
        x0 = 140 + k * 24
        draw.line([(x0, 6), (x0 + 18, h - 7)], fill=(*sec_rgb, 75), width=1)
    # Paste 32x32 crisp pixel emblem on left medallion
    draw.rectangle([10, 6, 45, 41], fill=(14, 13, 18, 255), outline=(*accent_rgb, 255), width=1)
    emb32 = emblem_img.resize((32, 32), Image.NEAREST)
    im.alpha_composite(emb32, (12, 8))
    return im


def main() -> None:
    generated_icons = []
    for name, mat in ICONS_16.items():
        im16 = render_icon(mat)
        p16 = ICON16_DIR / f"{name}.png"
        im16.save(p16)
        im32 = im16.resize((32, 32), Image.NEAREST)
        p32 = ICON32_DIR / f"{name}.png"
        im32.save(p32)
        generated_icons.append((name, p16, p32))

    # Also build 6 numbered milestone badges (m1..m6) & 4 specialization marks
    extra_variants = [
        ("milestone_1_registry", "milestone_badge", (235, 185, 58)),
        ("milestone_2_anchor", "emblem_turret", (72, 218, 235)),
        ("milestone_3_folded", "emblem_compass", (186, 132, 74)),
        ("milestone_4_herobrine", "emblem_orbital", (244, 246, 250)),
        ("milestone_5_archive", "emblem_crown", (76, 206, 118)),
        ("milestone_6_sage", "item_sage_seal", (255, 232, 130)),
        ("spec_collector", "emblem_arsenal", (72, 218, 235)),
        ("spec_smith", "emblem_forge", (245, 132, 42)),
        ("spec_dragon", "emblem_dragon", (228, 62, 62)),
        ("spec_symbiote", "emblem_symbiote", (176, 86, 235)),
        ("bounty_s25", "emblem_t1", (72, 218, 235)),
        ("bounty_s26", "emblem_turret", (245, 132, 42)),
        ("bounty_s27", "emblem_hunt", (228, 62, 62)),
    ]
    for name, base_name, tint in extra_variants:
        im16 = render_icon(ICONS_16[base_name]).copy()
        # Add subtle corner indicator dot
        px = im16.load()
        px[1, 1] = (*tint, 255)
        px[2, 1] = (*tint, 255)
        px[1, 2] = (*tint, 255)
        p16 = ICON16_DIR / f"{name}.png"
        p32 = ICON32_DIR / f"{name}.png"
        im16.save(p16)
        im16.resize((32, 32), Image.NEAREST).save(p32)
        generated_icons.append((name, p16, p32))

    # Build 21 FTB 256x48 RGBA banners
    chapters = json.loads((ROOT / "docs" / "content_v6" / "data" / "quests" / "chapters.json").read_text(encoding="utf-8"))["chapters"]
    group_colors = {
        "main": ((225, 175, 58), (140, 102, 34)),
        "career": ((72, 204, 224), (42, 118, 145)),
        "arsenal": ((78, 198, 118), (44, 118, 72)),
        "optional": ((178, 92, 228), (105, 52, 145)),
        "reference": ((168, 174, 188), (88, 94, 108)),
    }
    generated_banners = []
    for ch in chapters:
        ck = ch["chapter_key"]
        emblem_path = ROOT / ch["emblem_icon"]
        with Image.open(emblem_path) as emb:
            accent, sec = group_colors.get(ch["group"], ((200, 160, 60), (110, 90, 40)))
            if ck == "fire":
                accent, sec = (238, 112, 38), (155, 54, 24)
            elif ck == "counterattack":
                accent, sec = (212, 52, 58), (124, 30, 36)
            elif ck == "finale":
                accent, sec = (248, 206, 86), (176, 128, 38)
            banner = make_banner(emb.convert("RGBA"), accent, sec)
            out_p = BANNER_DIR / f"banner_{ck}.png"
            banner.save(out_p)
            generated_banners.append(out_p.name)

    print(f"Generated {len(generated_icons)} pixel icon pairs (16x16 & 32x32) and {len(generated_banners)} FTB banners (256x48 RGBA).")


if __name__ == "__main__":
    main()
