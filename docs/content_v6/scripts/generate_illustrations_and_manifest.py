"""Phase 4 Procedural Layered Art & Manifest Generator:
Composes high-resolution 2x-supersampled dark-fantasy illustrations for the remaining
3 UI backgrounds, 3 NPC portraits (+128x128 crops), and 8 widescreen chapter covers,
and emits docs/content_v6/art/ART_MANIFEST.json covering all 117 art assets.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
ART_DIR = ROOT / "docs" / "content_v6" / "art"
BG_DIR = ART_DIR / "backgrounds"
NPC_DIR = ART_DIR / "npcs"
PORT_DIR = NPC_DIR / "portraits"
COVER_DIR = ART_DIR / "covers"
BANNER_DIR = COVER_DIR / "ftb_banners"
ICON16_DIR = ART_DIR / "icons" / "16x16"
ICON32_DIR = ART_DIR / "icons" / "32x32"

for d in (BG_DIR, NPC_DIR, PORT_DIR, COVER_DIR):
    d.mkdir(parents=True, exist_ok=True)


def radial_glow(size: tuple[int, int], center: tuple[int, int], radius: int, color: tuple[int, int, int], peak_alpha: int) -> Image.Image:
    w, h = size
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    steps = 36
    for i in range(steps, 0, -1):
        t = i / steps
        r = int(radius * t)
        a = int(peak_alpha * ((1 - t) ** 2.1))
        if a <= 0 or r <= 0:
            continue
        cx, cy = center
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*color, a))
    return layer.filter(ImageFilter.GaussianBlur(radius=max(4, radius // 18)))


def gradient_sky(size: tuple[int, int], top_rgb: tuple[int, int, int], mid_rgb: tuple[int, int, int], bot_rgb: tuple[int, int, int]) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", size)
    draw = ImageDraw.Draw(im)
    mid_y = int(h * 0.58)
    for y in range(h):
        if y <= mid_y:
            t = y / max(1, mid_y)
            c = tuple(int(top_rgb[i] * (1 - t) + mid_rgb[i] * t) for i in range(3))
        else:
            t = (y - mid_y) / max(1, h - mid_y)
            c = tuple(int(mid_rgb[i] * (1 - t) + bot_rgb[i] * t) for i in range(3))
        draw.line([(0, y), (w, y)], fill=(*c, 255))
    return im


def add_particles(im: Image.Image, seed: int, count: int, color: tuple[int, int, int], size_range=(2, 6), alpha_range=(80, 210), y_band=(0.15, 0.9)) -> None:
    rng = random.Random(seed)
    w, h = im.size
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    for _ in range(count):
        x = rng.randint(0, w - 1)
        y = rng.randint(int(h * y_band[0]), int(h * y_band[1]))
        r = rng.randint(*size_range)
        a = rng.randint(*alpha_range)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(*color, a))
    ov = ov.filter(ImageFilter.GaussianBlur(radius=1.2))
    im.alpha_composite(ov)


def draw_cracks(draw: ImageDraw.ImageDraw, seed: int, start: tuple[int, int], angle_deg: float, length: int, steps: int, color: tuple[int, int, int, int], width: int = 3) -> None:
    rng = random.Random(seed)
    x, y = float(start[0]), float(start[1])
    ang = math.radians(angle_deg)
    step_len = length / max(1, steps)
    pts = [(x, y)]
    for i in range(steps):
        ang += rng.uniform(-0.38, 0.38)
        nx = x + math.cos(ang) * step_len
        ny = y + math.sin(ang) * step_len
        pts.append((nx, ny))
        if rng.random() < 0.35 and steps > 3:
            draw_cracks(draw, seed + i * 17 + 3, (int(nx), int(ny)), math.degrees(ang) + rng.choice([-42, 42]), int(length * 0.45), max(2, steps // 2), color, max(1, width - 1))
        x, y = nx, ny
    draw.line(pts, fill=color, width=width, joint="curve")


def draw_mountain_horizon(im: Image.Image, base_y: int, amp: int, seed: int, color: tuple[int, int, int, int]) -> None:
    rng = random.Random(seed)
    w, h = im.size
    pts = [(0, h), (0, base_y)]
    segs = 28
    for i in range(1, segs):
        x = int(w * i / segs)
        y = base_y + int(math.sin(i * 0.7 + seed) * amp * 0.55) + rng.randint(-amp // 2, amp // 2)
        pts.append((x, y))
    pts.extend([(w, base_y), (w, h)])
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).polygon(pts, fill=color)
    im.alpha_composite(layer)


def generate_ui_backgrounds() -> None:
    base_std = Image.open(BG_DIR / "bg_dialogue_standard.png").convert("RGBA")
    w, h = base_std.size  # 1344x756

    # 1. bg_questbook_slate.png: Dark slate + subtle folded-map contour rings + gold corner filigree
    slate = base_std.copy()
    ov = Image.new("RGBA", (w, h), (10, 12, 16, 70))
    draw = ImageDraw.Draw(ov)
    # Subtle topographical contour ellipses
    for k in range(1, 9):
        r_x = 120 + k * 72
        r_y = 65 + k * 40
        draw.arc([w // 2 - r_x, h // 2 - r_y, w // 2 + r_x, h // 2 + r_y], 0, 360, fill=(185, 152, 82, 22), width=2)
    # Crosshair astrolabe ticks
    draw.line([(60, h // 2), (w - 60, h // 2)], fill=(140, 165, 190, 18), width=1)
    draw.line([(w // 2, 48), (w // 2, h - 48)], fill=(140, 165, 190, 18), width=1)
    # Tarnished gold corner brackets
    gold = (204, 162, 68, 190)
    for cx, cy, sx, sy in [(28, 28, 1, 1), (w - 28, 28, -1, 1), (28, h - 28, 1, -1), (w - 28, h - 28, -1, -1)]:
        draw.line([(cx, cy), (cx + sx * 68, cy)], fill=gold, width=3)
        draw.line([(cx, cy), (cx, cy + sy * 68)], fill=gold, width=3)
        draw.rectangle([cx + sx * 8 - 4, cy + sy * 8 - 4, cx + sx * 8 + 4, cy + sy * 8 + 4], fill=gold)
    slate.alpha_composite(ov)
    slate.save(BG_DIR / "bg_questbook_slate.png")

    # 2. bg_dialogue_symbiote.png: Obsidian center + dark-violet tendrils + gold-purple border cracks
    sym = Image.new("RGBA", (w, h), (11, 9, 16, 255))
    # Subtle stone texture from base_std darkened
    tex = ImageChops.multiply(base_std, Image.new("RGBA", (w, h), (85, 72, 110, 255)))
    sym = Image.blend(sym, tex, 0.55)
    sym.alpha_composite(radial_glow((w, h), (w // 2, h // 2), 620, (58, 22, 86), 55))
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    draw.rectangle([10, 10, w - 11, h - 11], outline=(136, 62, 196, 220), width=4)
    draw.rectangle([18, 18, w - 19, h - 19], outline=(212, 168, 72, 140), width=1)
    # Cracks only around corners/edges so center stays calm for text
    for seed, pt, ang in [(11, (22, 22), 28), (22, (w - 22, 22), 152), (33, (22, h - 22), -28), (44, (w - 22, h - 22), -152)]:
        draw_cracks(draw, seed, pt, ang, 190, 7, (176, 86, 235, 145), 3)
        draw_cracks(draw, seed + 1, pt, ang + 6, 140, 6, (235, 185, 80, 110), 1)
    sym.alpha_composite(ov)
    sym.save(BG_DIR / "bg_dialogue_symbiote.png")

    # 3. bg_dialogue_crimson_glitch.png: Pitch-black terminal + crimson scanlines + glitch edge bars
    gl = Image.new("RGBA", (w, h), (10, 6, 8, 255))
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    for y in range(0, h, 4):
        draw.line([(0, y), (w, y)], fill=(120, 14, 22, 26), width=1)
    rng = random.Random(303)
    for _ in range(36):
        gy = rng.randint(12, h - 20)
        if 120 < gy < h - 120 and rng.random() < 0.7:
            # keep center text area calmer
            gx = rng.choice([rng.randint(14, 180), rng.randint(w - 260, w - 20)])
            gw = rng.randint(40, 130)
        else:
            gx = rng.randint(14, w - 180)
            gw = rng.randint(50, 170)
        gh = rng.randint(2, 6)
        draw.rectangle([gx, gy, gx + gw, gy + gh], fill=(224, 42, 52, rng.randint(70, 165)))
    # Terminal frame & red warning corner brackets
    draw.rectangle([10, 10, w - 11, h - 11], outline=(210, 38, 46, 235), width=3)
    for cx, cy, sx, sy in [(20, 20, 1, 1), (w - 20, 20, -1, 1), (20, h - 20, 1, -1), (w - 20, h - 20, -1, -1)]:
        draw.line([(cx, cy), (cx + sx * 55, cy)], fill=(255, 76, 76, 240), width=5)
        draw.line([(cx, cy), (cx, cy + sy * 55)], fill=(255, 76, 76, 240), width=5)
    gl.alpha_composite(ov)
    gl.save(BG_DIR / "bg_dialogue_crimson_glitch.png")


def generate_remaining_npcs() -> None:
    S = 2048  # 2x supersampling -> 1024x1024

    # 1. Lantern-Keeper Shenmo (司灯人·沈默)
    im = gradient_sky((S, S), (22, 24, 34), (38, 34, 42), (18, 16, 20))
    draw_mountain_horizon(im, int(S * 0.68), 110, 101, (26, 26, 34, 255))
    # Faint fractured cobblestone arch in background
    bg_draw = ImageDraw.Draw(im)
    for x in range(180, S - 180, 130):
        bg_draw.rectangle([x, int(S * 0.72), x + 90, int(S * 0.76)], fill=(46, 44, 52, 160))
    im.alpha_composite(radial_glow((S, S), (int(S * 0.52), int(S * 0.64)), 680, (245, 168, 56), 145))
    # Hooded cloak silhouette (layered dark-fantasy folds)
    ch = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(ch)
    # Outer cloak & flowing folds
    cd.polygon([(int(S * 0.14), S), (int(S * 0.25), int(S * 0.50)), (int(S * 0.50), int(S * 0.35)), (int(S * 0.75), int(S * 0.50)), (int(S * 0.86), S)], fill=(28, 30, 38, 255))
    cd.polygon([(int(S * 0.22), S), (int(S * 0.32), int(S * 0.48)), (int(S * 0.50), int(S * 0.42)), (int(S * 0.68), int(S * 0.48)), (int(S * 0.78), S)], fill=(38, 39, 48, 255))
    cd.polygon([(int(S * 0.36), S), (int(S * 0.40), int(S * 0.50)), (int(S * 0.50), int(S * 0.46)), (int(S * 0.60), int(S * 0.50)), (int(S * 0.64), S)], fill=(48, 46, 54, 255))
    # Pointed traveler hood
    cd.polygon([(int(S * 0.31), int(S * 0.45)), (int(S * 0.36), int(S * 0.20)), (int(S * 0.50), int(S * 0.12)), (int(S * 0.64), int(S * 0.20)), (int(S * 0.69), int(S * 0.45))], fill=(30, 32, 42, 255))
    cd.ellipse([int(S * 0.38), int(S * 0.21), int(S * 0.62), int(S * 0.44)], fill=(14, 14, 18, 255))
    # Elder beard silhouette & subtle eye-level lantern glint (no smiley arc)
    cd.polygon([(int(S * 0.43), int(S * 0.36)), (int(S * 0.57), int(S * 0.36)), (int(S * 0.54), int(S * 0.49)), (int(S * 0.50), int(S * 0.52)), (int(S * 0.46), int(S * 0.49))], fill=(112, 108, 104, 210))
    cd.ellipse([int(S * 0.44), int(S * 0.29), int(S * 0.47), int(S * 0.31)], fill=(235, 192, 110, 175))
    cd.ellipse([int(S * 0.53), int(S * 0.29), int(S * 0.56), int(S * 0.31)], fill=(235, 192, 110, 175))
    # Oil lantern with warm rim & hanging chain
    lx, ly = int(S * 0.50), int(S * 0.66)
    cd.line([(lx, ly - 175), (lx, ly - 105)], fill=(168, 134, 72, 255), width=12)
    cd.polygon([(lx - 84, ly - 105), (lx + 84, ly - 105), (lx + 68, ly - 135), (lx - 68, ly - 135)], fill=(86, 68, 42, 255))
    cd.rectangle([lx - 66, ly - 105, lx + 66, ly + 85], fill=(255, 202, 88, 242), outline=(64, 50, 32, 255), width=10)
    cd.line([(lx - 66, ly - 10), (lx + 66, ly - 10)], fill=(64, 50, 32, 220), width=8)
    cd.rectangle([lx - 86, ly + 85, lx + 86, ly + 115], fill=(78, 62, 38, 255))
    cd.ellipse([lx - 26, ly - 40, lx + 26, ly + 36], fill=(255, 248, 214, 255))
    im.alpha_composite(ch)
    im.alpha_composite(radial_glow((S, S), (lx, ly), 340, (255, 212, 110), 120))
    add_particles(im, 7, 75, (255, 210, 120), (3, 8), (80, 220), (0.2, 0.85))
    out = im.resize((1024, 1024), Image.LANCZOS)
    out.save(NPC_DIR / "npc_shenmo.png")
    out.crop((160, 100, 864, 804)).resize((128, 128), Image.LANCZOS).save(PORT_DIR / "portrait_shenmo_128.png")

    # 2. Compass Zero (零号罗盘)
    im = gradient_sky((S, S), (14, 22, 34), (20, 36, 52), (12, 16, 24))
    cx, cy = S // 2, int(S * 0.46)
    im.alpha_composite(radial_glow((S, S), (cx, cy), 720, (56, 208, 232), 125))
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    # Stone pedestal below
    od.polygon([(cx - 320, S), (cx - 220, int(S * 0.78)), (cx + 220, int(S * 0.78)), (cx + 320, S)], fill=(44, 48, 58, 255), outline=(88, 112, 132, 220), width=6)
    # Outer brass & cyan concentric astrolabe rings
    for r, w_ring, col in [
        (560, 26, (164, 122, 62, 255)),
        (520, 8, (72, 218, 235, 210)),
        (430, 18, (124, 90, 46, 255)),
        (360, 6, (140, 238, 250, 190)),
        (230, 16, (186, 142, 74, 255)),
    ]:
        od.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w_ring)
    # Degree ticks
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        r1 = 485 if deg % 30 == 0 else 505
        r2 = 535
        od.line([(cx + math.cos(rad) * r1, cy + math.sin(rad) * r1), (cx + math.cos(rad) * r2, cy + math.sin(rad) * r2)], fill=(96, 228, 245, 220), width=6 if deg % 30 == 0 else 3)
    # 4-point cyan compass star needles
    od.polygon([(cx, cy - 410), (cx + 58, cy - 58), (cx + 410, cy), (cx + 58, cy + 58), (cx, cy + 410), (cx - 58, cy + 58), (cx - 410, cy), (cx - 58, cy - 58)], fill=(68, 214, 235, 215), outline=(220, 250, 255, 255), width=6)
    od.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], fill=(22, 34, 46, 255), outline=(228, 184, 84, 255), width=10)
    od.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(168, 248, 255, 255))
    im.alpha_composite(ov)
    add_particles(im, 42, 70, (96, 232, 248), (3, 7), (90, 220), (0.15, 0.85))
    out = im.resize((1024, 1024), Image.LANCZOS)
    out.save(NPC_DIR / "npc_compass0.png")
    out.crop((160, 110, 864, 814)).resize((128, 128), Image.LANCZOS).save(PORT_DIR / "portrait_compass0_128.png")

    # 3. Faceless Scribe (无面抄录者)
    im = gradient_sky((S, S), (14, 14, 18), (28, 26, 32), (12, 12, 15))
    im.alpha_composite(radial_glow((S, S), (S // 2, int(S * 0.34)), 540, (220, 215, 200), 65))
    ch = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(ch)
    # Ink-black scholar robe
    cd.polygon([(int(S * 0.16), S), (int(S * 0.30), int(S * 0.45)), (int(S * 0.50), int(S * 0.39)), (int(S * 0.70), int(S * 0.45)), (int(S * 0.84), S)], fill=(18, 18, 22, 255), outline=(66, 62, 72, 180), width=4)
    # Gold trim collar
    cd.polygon([(int(S * 0.36), int(S * 0.44)), (int(S * 0.50), int(S * 0.58)), (int(S * 0.64), int(S * 0.44)), (int(S * 0.50), int(S * 0.41))], fill=(26, 24, 30, 255), outline=(196, 158, 72, 210), width=5)
    # Pure matte-white featureless porcelain oval mask
    cd.ellipse([int(S * 0.39), int(S * 0.14), int(S * 0.61), int(S * 0.43)], fill=(238, 238, 242, 255), outline=(150, 148, 158, 255), width=6)
    # Subtle shading arc on mask right side
    cd.arc([int(S * 0.41), int(S * 0.16), int(S * 0.60), int(S * 0.41)], -60, 75, fill=(195, 195, 204, 190), width=18)
    # Open glowing ledger & quill at bottom-center
    cd.polygon([(int(S * 0.30), int(S * 0.70)), (int(S * 0.50), int(S * 0.75)), (int(S * 0.50), int(S * 0.94)), (int(S * 0.26), int(S * 0.88))], fill=(62, 46, 34, 255), outline=(204, 162, 68, 220), width=5)
    cd.polygon([(int(S * 0.50), int(S * 0.75)), (int(S * 0.70), int(S * 0.70)), (int(S * 0.74), int(S * 0.88)), (int(S * 0.50), int(S * 0.94))], fill=(72, 54, 40, 255), outline=(204, 162, 68, 220), width=5)
    # Faint gold script lines on ledger
    for ly in range(int(S * 0.76), int(S * 0.87), 24):
        cd.line([(int(S * 0.33), ly), (int(S * 0.46), ly + 8)], fill=(242, 206, 110, 170), width=4)
        cd.line([(int(S * 0.54), ly + 8), (int(S * 0.67), ly)], fill=(242, 206, 110, 170), width=4)
    im.alpha_composite(ch)
    add_particles(im, 99, 60, (215, 195, 155), (2, 6), (70, 180), (0.1, 0.9))
    out = im.resize((1024, 1024), Image.LANCZOS)
    out.save(NPC_DIR / "npc_faceless_scribe.png")
    out.crop((220, 70, 780, 630)).resize((128, 128), Image.LANCZOS).save(PORT_DIR / "portrait_faceless_128.png")


def generate_covers() -> None:
    W, H = 2560, 1440  # 2x supersampled 1280x720

    def finish_cover(im: Image.Image, filename: str, accent: tuple[int, int, int]) -> None:
        # Subtle dark vignette & clean border frame
        d = ImageDraw.Draw(im)
        d.rectangle([16, 16, W - 17, H - 17], outline=(*accent, 190), width=5)
        d.rectangle([28, 28, W - 29, H - 29], outline=(*accent, 85), width=2)
        im.resize((1280, 720), Image.LANCZOS).save(COVER_DIR / filename)

    # 1. cover_pack_keyart.png
    im = gradient_sky((W, H), (14, 14, 24), (36, 26, 48), (18, 15, 22))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.74), int(H * 0.26)), 640, (240, 246, 255), 115))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.20), int(H * 0.66)), 580, (242, 168, 56), 145))
    draw_mountain_horizon(im, int(H * 0.56), 150, 11, (32, 28, 42, 255))
    draw_mountain_horizon(im, int(H * 0.68), 110, 1, (22, 20, 30, 255))
    d = ImageDraw.Draw(im)
    # Jagged branching cloudless white lightning bolt
    draw_cracks(d, 108, (int(W * 0.74), 20), 96, 680, 9, (246, 250, 255, 235), 12)
    # Village wall & detailed turret silhouette on left
    d.polygon([(0, H), (0, int(H * 0.62)), (int(W * 0.34), int(H * 0.68)), (int(W * 0.37), H)], fill=(18, 16, 22, 255))
    for bx in range(40, int(W * 0.32), 90):
        d.rectangle([bx, int(H * 0.59), bx + 52, int(H * 0.64)], fill=(26, 24, 30, 255))
    d.polygon([(int(W * 0.16), int(H * 0.64)), (int(W * 0.19), int(H * 0.53)), (int(W * 0.24), int(H * 0.53)), (int(W * 0.27), int(H * 0.65))], fill=(38, 36, 46, 255))
    d.rectangle([int(W * 0.19), int(H * 0.49), int(W * 0.30), int(H * 0.53)], fill=(176, 134, 62, 255))
    d.ellipse([int(W * 0.20), int(H * 0.50), int(W * 0.225), int(H * 0.525)], fill=(96, 232, 248, 255))
    # Lone swordsman silhouette with flowing cape, crossguard & symbiote tendrils
    im.alpha_composite(radial_glow((W, H), (int(W * 0.50), int(H * 0.66)), 380, (164, 72, 228), 115))
    d = ImageDraw.Draw(im)
    d.polygon([(int(W * 0.41), H), (int(W * 0.46), int(H * 0.54)), (int(W * 0.53), int(H * 0.55)), (int(W * 0.56), H)], fill=(12, 10, 16, 255))
    d.polygon([(int(W * 0.46), int(H * 0.54)), (int(W * 0.38), int(H * 0.86)), (int(W * 0.46), int(H * 0.88))], fill=(22, 16, 32, 255))
    d.ellipse([int(W * 0.475), int(H * 0.45), int(W * 0.515), int(H * 0.53)], fill=(12, 10, 16, 255))
    # Greatsword with crossguard
    d.line([(int(W * 0.51), int(H * 0.62)), (int(W * 0.64), int(H * 0.40))], fill=(214, 224, 238, 255), width=14)
    d.line([(int(W * 0.50), int(H * 0.58)), (int(W * 0.55), int(H * 0.63))], fill=(225, 175, 58, 255), width=10)
    draw_cracks(d, 77, (int(W * 0.48), int(H * 0.56)), -140, 190, 6, (176, 86, 235, 200), 5)
    add_particles(im, 10, 110, (186, 108, 245), (3, 7), (70, 195), (0.2, 0.9))
    finish_cover(im, "cover_pack_keyart.png", (225, 175, 58))

    # 2. cover_prologue.png (Village fireseed + cobble path + black meteor crater)
    im = gradient_sky((W, H), (16, 20, 30), (34, 30, 42), (18, 16, 20))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.26), int(H * 0.60)), 520, (248, 178, 62), 145))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.76), int(H * 0.70)), 440, (158, 64, 224), 130))
    draw_mountain_horizon(im, int(H * 0.58), 95, 2, (26, 26, 36, 255))
    d = ImageDraw.Draw(im)
    # Winding cobblestone road
    d.polygon([(int(W * 0.22), H), (int(W * 0.36), int(H * 0.64)), (int(W * 0.46), int(H * 0.64)), (int(W * 0.54), H)], fill=(48, 46, 54, 255))
    # Black meteor in right crater
    d.ellipse([int(W * 0.66), int(H * 0.66), int(W * 0.86), int(H * 0.88)], fill=(12, 10, 16, 255), outline=(176, 86, 235, 220), width=6)
    add_particles(im, 20, 80, (248, 192, 88), (3, 7), (80, 200), (0.3, 0.9))
    finish_cover(im, "cover_prologue.png", (235, 185, 58))

    # 3. cover_stage1.png (Displaced Ecology: beasts & first turret)
    im = gradient_sky((W, H), (24, 18, 22), (64, 36, 26), (22, 16, 16))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.68), int(H * 0.48)), 620, (235, 112, 46), 120))
    draw_mountain_horizon(im, int(H * 0.64), 120, 3, (30, 22, 24, 255))
    d = ImageDraw.Draw(im)
    # Towering stone behemoth silhouette
    d.polygon([(int(W * 0.55), int(H * 0.76)), (int(W * 0.60), int(H * 0.34)), (int(W * 0.78), int(H * 0.30)), (int(W * 0.88), int(H * 0.52)), (int(W * 0.84), int(H * 0.78))], fill=(24, 18, 22, 255))
    # Glowing cyan turret tracer bolt
    d.line([(int(W * 0.18), int(H * 0.66)), (int(W * 0.60), int(H * 0.44))], fill=(96, 228, 245, 220), width=8)
    add_particles(im, 30, 90, (245, 140, 56), (3, 7), (80, 200), (0.2, 0.9))
    finish_cover(im, "cover_stage1.png", (228, 128, 54))

    # 4. cover_stage2.png (Unextinguished Past: Frozen ghost ship in ice mist)
    im = gradient_sky((W, H), (14, 24, 36), (34, 58, 76), (18, 28, 40))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.50), int(H * 0.44)), 700, (96, 206, 228), 105))
    draw_mountain_horizon(im, int(H * 0.70), 80, 4, (24, 40, 56, 255))
    d = ImageDraw.Draw(im)
    # Ghost warship hull & tattered sails
    d.polygon([(int(W * 0.28), int(H * 0.74)), (int(W * 0.72), int(H * 0.74)), (int(W * 0.64), int(H * 0.86)), (int(W * 0.34), int(H * 0.86))], fill=(22, 30, 42, 255))
    d.line([(int(W * 0.44), int(H * 0.74)), (int(W * 0.44), int(H * 0.24))], fill=(26, 34, 46, 255), width=16)
    d.line([(int(W * 0.58), int(H * 0.74)), (int(W * 0.58), int(H * 0.32))], fill=(26, 34, 46, 255), width=14)
    d.polygon([(int(W * 0.45), int(H * 0.28)), (int(W * 0.56), int(H * 0.38)), (int(W * 0.45), int(H * 0.62))], fill=(140, 204, 224, 150))
    add_particles(im, 40, 100, (190, 238, 250), (2, 6), (70, 180), (0.1, 0.9))
    finish_cover(im, "cover_stage2.png", (72, 204, 224))

    # 5. cover_stage3.png (Deities in the Folds: Embers, thrones, white thunder)
    im = gradient_sky((W, H), (18, 14, 24), (48, 26, 36), (18, 12, 16))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.50), int(H * 0.30)), 680, (244, 248, 255), 140))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.20), int(H * 0.72)), 480, (240, 96, 32), 125))
    draw_mountain_horizon(im, int(H * 0.66), 115, 5, (24, 16, 22, 255))
    d = ImageDraw.Draw(im)
    # Central white lightning pillar
    d.line([(W // 2, 0), (W // 2 - 40, 420), (W // 2 + 30, 460), (W // 2 - 20, int(H * 0.75))], fill=(250, 252, 255, 245), width=22)
    add_particles(im, 50, 100, (245, 130, 52), (3, 7), (80, 210), (0.25, 0.95))
    finish_cover(im, "cover_stage3.png", (238, 112, 38))

    # 6. cover_stage4.png (Crimson 303 fissures & Void Null boundary)
    im = gradient_sky((W, H), (10, 6, 10), (32, 10, 16), (8, 6, 10))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.30), int(H * 0.45)), 580, (220, 38, 48), 130))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.75), int(H * 0.55)), 560, (120, 46, 180), 95))
    d = ImageDraw.Draw(im)
    # Red glitch blocks & black void bite
    rng = random.Random(304)
    for _ in range(28):
        gx, gy = rng.randint(60, W // 2), rng.randint(80, H - 140)
        d.rectangle([gx, gy, gx + rng.randint(80, 260), gy + rng.randint(6, 18)], fill=(228, 46, 56, 190))
    d.polygon([(int(W * 0.64), int(H * 0.24)), (int(W * 0.92), int(H * 0.16)), (int(W * 0.96), int(H * 0.86)), (int(W * 0.68), int(H * 0.80))], fill=(0, 0, 0, 255), outline=(235, 235, 245, 200), width=4)
    finish_cover(im, "cover_stage4.png", (212, 52, 58))

    # 7. cover_finale.png (First Grass Block + Golden Sage Silhouette halting great gear)
    im = gradient_sky((W, H), (22, 28, 36), (62, 52, 38), (28, 24, 22))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.68), int(H * 0.42)), 740, (255, 212, 86), 150))
    im.alpha_composite(radial_glow((W, H), (int(W * 0.28), int(H * 0.76)), 460, (76, 206, 118), 125))
    draw_mountain_horizon(im, int(H * 0.70), 70, 7, (32, 28, 26, 255))
    d = ImageDraw.Draw(im)
    # Emerald patch of first grass with layered blades & stone edge
    d.polygon([(int(W * 0.14), int(H * 0.82)), (int(W * 0.42), int(H * 0.78)), (int(W * 0.46), int(H * 0.88)), (int(W * 0.10), int(H * 0.90))], fill=(46, 152, 80, 255), outline=(92, 214, 126, 220), width=4)
    for gx_b in range(int(W * 0.14), int(W * 0.43), 24):
        d.line([(gx_b, int(H * 0.81)), (gx_b - 6, int(H * 0.76))], fill=(104, 228, 138, 220), width=4)
    # Colossal celestial gear wheel with teeth, spokes, and Sage staff halting it
    gx, gy, gr = int(W * 0.72), int(H * 0.44), 360
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        tx1, ty1 = gx + math.cos(rad) * (gr - 10), gy + math.sin(rad) * (gr - 10)
        tx2, ty2 = gx + math.cos(rad) * (gr + 42), gy + math.sin(rad) * (gr + 42)
        d.line([(tx1, ty1), (tx2, ty2)], fill=(218, 172, 66, 225), width=28)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        d.line([(gx, gy), (gx + math.cos(rad) * gr, gy + math.sin(rad) * gr)], fill=(186, 142, 52, 165), width=14)
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=(228, 182, 74, 230), width=28)
    d.ellipse([gx - 210, gy - 210, gx + 210, gy + 210], outline=(228, 182, 74, 190), width=16)
    # Great Sage silhouette & radiant iron staff halting the wheel
    d.polygon([(int(W * 0.54), int(H * 0.90)), (int(W * 0.57), int(H * 0.56)), (int(W * 0.62), int(H * 0.56)), (int(W * 0.65), int(H * 0.90))], fill=(24, 20, 18, 255))
    d.ellipse([int(W * 0.575), int(H * 0.48), int(W * 0.615), int(H * 0.56)], fill=(24, 20, 18, 255))
    d.arc([int(W * 0.55), int(H * 0.44), int(W * 0.64), int(H * 0.53)], 190, 350, fill=(255, 224, 108, 230), width=8)
    d.line([(int(W * 0.56), int(H * 0.88)), (int(W * 0.68), int(H * 0.16))], fill=(255, 232, 130, 255), width=18)
    add_particles(im, 70, 120, (255, 224, 118), (3, 8), (90, 220), (0.15, 0.9))
    finish_cover(im, "cover_finale.png", (248, 206, 86))

    # 8. cover_specializations.png (Four parallel specializations)
    im = gradient_sky((W, H), (14, 18, 26), (26, 30, 44), (16, 14, 20))
    quads = [
        (int(W * 0.20), int(H * 0.50), (72, 218, 235), "spec_collector.png"),
        (int(W * 0.40), int(H * 0.50), (245, 132, 42), "spec_smith.png"),
        (int(W * 0.60), int(H * 0.50), (228, 62, 62), "spec_dragon.png"),
        (int(W * 0.80), int(H * 0.50), (176, 86, 235), "spec_symbiote.png"),
    ]
    for qx, qy, col, icon_fn in quads:
        im.alpha_composite(radial_glow((W, H), (qx, qy), 380, col, 105))
    d = ImageDraw.Draw(im)
    for qx, qy, col, icon_fn in quads:
        d.ellipse([qx - 180, qy - 180, qx + 180, qy + 180], outline=(*col, 210), width=8)
        with Image.open(ICON32_DIR / icon_fn) as ic:
            big = ic.convert("RGBA").resize((224, 224), Image.NEAREST)
            im.alpha_composite(big, (qx - 112, qy - 112))
    finish_cover(im, "cover_specializations.png", (72, 204, 224))


def build_manifest() -> None:
    assets = []

    def add_asset(aid: str, cat: str, path: Path, gen: str, usage: str, prompt: str | None = None) -> None:
        with Image.open(path) as im:
            w, h = im.size
            mode = im.mode
        rec = {
            "asset_id": aid,
            "category": cat,
            "path": str(path.relative_to(ROOT)).replace("\\", "/"),
            "width": w,
            "height": h,
            "mode": mode,
            "generator": gen,
            "usage": usage,
        }
        if prompt:
            rec["ai_upgrade_prompt"] = prompt
        assets.append(rec)

    # 5 NPC full illustrations + 5 portraits
    npc_meta = [
        ("npc_shenmo", "npc_shenmo.png", "portrait_shenmo_128.png", "procedural_layered_pil", "司灯人·沈默立绘与对话框头像", "Dark-fantasy elderly lantern keeper in charcoal cloak holding warm amber oil lantern"),
        ("npc_hongtie", "npc_hongtie.png", "portrait_hongtie_128.png", "nano_banana_ai", "红铁立绘与对话框头像", None),
        ("npc_compass0", "npc_compass0.png", "portrait_compass0_128.png", "procedural_layered_pil", "零号罗盘立绘与测绘UI头像", "Floating ancient bronze astrolabe spirit with glowing cyan needles"),
        ("npc_symbiote", "npc_symbiote_entity.png", "portrait_symbiote_128.png", "nano_banana_ai", "异物意识肖像与紫金对话框头像", None),
        ("npc_faceless", "npc_faceless_scribe.png", "portrait_faceless_128.png", "procedural_layered_pil", "无面抄录者立绘与档案头像", "Dark-robed chronicler wearing pure matte white featureless porcelain mask"),
    ]
    for aid, fn, pfn, gen, usage, prompt in npc_meta:
        add_asset(f"art:npc/{aid}", "npc_portrait_full", NPC_DIR / fn, gen, usage, prompt)
        add_asset(f"art:portrait/{aid}_128", "npc_portrait_128", PORT_DIR / pfn, "pillow_crop_from_" + gen, f"{usage}（128×128 裁切头像）")

    # 4 UI Backgrounds
    bg_meta = [
        ("bg_questbook_slate", "bg_questbook_slate.png", "procedural_layered_pil", "任务书/图鉴主界面暗炭等高线底板"),
        ("bg_dialogue_standard", "bg_dialogue_standard.png", "nano_banana_ai", "RPG 标准对话窗口石板铜铆边框底板"),
        ("bg_dialogue_symbiote", "bg_dialogue_symbiote.png", "procedural_layered_pil", "异物意识弹窗暗紫金裂纹底板"),
        ("bg_dialogue_crimson_glitch", "bg_dialogue_crimson_glitch.png", "procedural_layered_pil", "实体303红字劫持弹窗故障终端底板"),
    ]
    for aid, fn, gen, usage in bg_meta:
        add_asset(f"art:bg/{aid}", "ui_background", BG_DIR / fn, gen, usage)

    # 8 Covers
    cover_meta = [
        ("cover_pack_keyart", "cover_pack_keyart.png", "整合包主视觉封面"),
        ("cover_prologue", "cover_prologue.png", "序章·名册之外封面"),
        ("cover_stage1", "cover_stage1.png", "阶段Ⅰ·错位生态封面"),
        ("cover_stage2", "cover_stage2.png", "阶段Ⅱ·未熄的旧日封面"),
        ("cover_stage3", "cover_stage3.png", "阶段Ⅲ·褶皱里的神权封面"),
        ("cover_stage4", "cover_stage4.png", "阶段Ⅳ·残界裁决封面"),
        ("cover_finale", "cover_finale.png", "终章·第一块草地与界外残躯封面"),
        ("cover_specializations", "cover_specializations.png", "四大专精与万纪武库封面"),
    ]
    for aid, fn, usage in cover_meta:
        add_asset(f"art:cover/{aid}", "chapter_cover", COVER_DIR / fn, "procedural_layered_pil", usage)

    # 21 FTB 256x48 banners
    for p in sorted(BANNER_DIR.glob("*.png")):
        add_asset(f"art:banner/{p.stem}", "ftb_chapter_banner", p, "pixel_matrix_pil", f"FTB 章节顶部横幅 ({p.stem})")

    # 37x2 Pixel Icons
    for p in sorted(ICON16_DIR.glob("*.png")):
        add_asset(f"art:icon16/{p.stem}", "pixel_icon_16", p, "pixel_matrix_pil", f"16×16 像素徽记 ({p.stem})")
    for p in sorted(ICON32_DIR.glob("*.png")):
        add_asset(f"art:icon32/{p.stem}", "pixel_icon_32", p, "pixel_matrix_pil", f"32×32 高清像素徽记 ({p.stem})")

    manifest = {
        "schema_version": "v6-1.0",
        "total_assets": len(assets),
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
    print(f"Generated illustrations & built ART_MANIFEST.json with {len(assets)} verified PNG assets.")


if __name__ == "__main__":
    generate_ui_backgrounds()
    generate_remaining_npcs()
    generate_covers()
    build_manifest()
