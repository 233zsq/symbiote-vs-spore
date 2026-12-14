"""Workstream 4 Packager: Build svs_item_lore_v6.js + deterministic opt-in v6 visual/lore and ArcQuest full draft ZIPs."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CV6 = ROOT / "docs" / "content_v6"
DATA = CV6 / "data"
ART = CV6 / "art"
PKG_OUT = CV6 / "packages"
LORE_JS_PATH = CV6 / "scripts" / "svs_item_lore_v6.js"
ARC_ROOT = CV6 / "arc_quest_v6" / "data" / "svs" / "arc_quest"


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def render_lore_js() -> str:
    lore_doc = json.loads((DATA / "ui_lore" / "item_lore_v6.json").read_text(encoding="utf-8"))
    real_entries = []
    skipped_concepts = []
    for item in lore_doc["items"]:
        if item.get("category") == "concept_item":
            skipped_concepts.append(item["item_id"])
            continue
        sec_text = re.sub(r"&([0-9a-fk-or])", r"§\1", item["lore"])
        real_entries.append({
            "id": item["item_id"],
            "name": item["display_name"],
            "lore": sec_text,
        })

    header = [
        "// Opt-in SvS v6 物品氛围 Lore 客户端 Tooltip 脚本（KubeJS client_scripts）。",
        "// 严格只附加 §7§o...§r 单行氛围文案，不修改任何物品数值或合成配方。",
        "// 跳过尚未在 startup 注册的概念位物品：" + ", ".join(skipped_concepts),
        "// Rhino 守则：不在控制流/try 块内部声明 const/let。",
        "const SVS_LORE_ENTRIES = " + json.dumps(real_entries, ensure_ascii=False, indent=2),
        "",
        "ItemEvents.tooltip(event => {",
        "  let entry = null",
        "  for (let i = 0; i < SVS_LORE_ENTRIES.length; i++) {",
        "    entry = SVS_LORE_ENTRIES[i]",
        "    try {",
        "      event.add(entry.id, Text.of(entry.lore))",
        "    } catch (e) {",
        "      // 可选模组（如尚未独立安装的 Legendary Bosses）未加载时静默跳过，不阻塞其余条目",
        "    }",
        "  }",
        "})",
        "",
    ]
    return "\n".join(header)


def build_visuals_and_lore_overlay(lore_js_bytes: bytes) -> tuple[dict[str, bytes], dict[str, bytes]]:
    res_base = "config/openloader/resources/svs_content_v6/"
    overlay: dict[str, bytes] = {}

    pack_mcmeta = {
        "pack": {
            "pack_format": 15,
            "description": "Symbiote vs Spore v6 原创美术、汉化与 Lore 可选资源包",
        }
    }
    overlay[res_base + "pack.mcmeta"] = (json.dumps(pack_mcmeta, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    loc_raw = (DATA / "ui_lore" / "localization_draft_zh_cn.json").read_text(encoding="utf-8")
    overlay[res_base + "assets/svs/lang/zh_cn.json"] = loc_raw.encode("utf-8")

    manifest = json.loads((ART / "ART_MANIFEST.json").read_text(encoding="utf-8"))
    for entry in manifest["assets"]:
        src = ROOT / entry["path"]
        cat = entry["category"]
        name = src.name
        if cat == "ftb_chapter_banner":
            dst = res_base + f"assets/svs/textures/quest/banners_v6/{name}"
        elif cat == "pixel_icon_16":
            dst = res_base + f"assets/svs/textures/quest/icons_v6/16x16/{name}"
        elif cat == "pixel_icon_32":
            dst = res_base + f"assets/svs/textures/quest/icons_v6/32x32/{name}"
        elif cat in ("npc_portrait_128", "npc_portrait_full"):
            dst = res_base + f"assets/svs/textures/arc_quest/portraits/{name}"
        elif cat == "chapter_cover":
            dst = res_base + f"assets/svs/textures/arc_quest/covers/{name}"
        elif cat == "ui_background":
            dst = res_base + f"assets/svs/textures/arc_quest/backgrounds/{name}"
        else:
            raise ValueError(f"Unknown art category: {cat}")
        overlay[dst] = src.read_bytes()

    overlay["kubejs/client_scripts/svs_item_lore_v6.js"] = lore_js_bytes

    # Bundle the 4 missing-translation mod overlays (382 verified keys)
    zh_overlay_dir = CV6 / "localization" / "zh_cn_overlays"
    for mod in ("souls_like_bosses", "silence_s_defense_tower", "aquamirae", "bookofdragons"):
        p = zh_overlay_dir / f"{mod}.zh_cn.json"
        overlay[res_base + f"assets/{mod}/lang/zh_cn.json"] = p.read_bytes()

    loc_dict = json.loads(loc_raw)
    tip_keys = sorted(k for k in loc_dict if k.startswith("svs.loading_tip."))
    tips_txt = "\n".join(loc_dict[k] for k in tip_keys) + "\n"
    readme = "\n".join([
        "# SvS v6 视觉、缺失汉化与物品 Lore 可选试装包说明",
        "",
        "- **覆盖内容**：`117` 张 v6 原创美术贴图、`187` 条 `svs` 汉化键值、**`382` 条四模组缺失汉化（`souls_like_bosses` 13 + `silence_s_defense_tower` 10 + `aquamirae` 66 + `bookofdragons` 293）**、`35` 条 KubeJS 客户端物品氛围 Lore Tooltip（`svs_item_lore_v6.js`），以及 `36` 条加载提示文案（`draft/drippyloadingscreen_tips_v6.txt`）。",
        "- **协作边界**：不包含任何模组 JAR、世界生成覆盖、KubeJS 服务端逻辑或 FTB 任务源替换。",
        "- **安装方式**：关闭游戏后，将 `overlay/` 内部目录解压到隔离测试实例根目录；重启客户端或 F3+T 重载资源即可查看贴图、汉化与 Tooltip。",
        "- **干净回退**：删除 `SHA256.json` 列出的新增文件（`config/openloader/resources/svs_content_v6/` 与 `kubejs/client_scripts/svs_item_lore_v6.js`）即可完整撤回。",
        "",
    ])
    extras = {
        "draft/drippyloadingscreen_tips_v6.txt": tips_txt.encode("utf-8"),
        "README_安装与回退.md": readme.encode("utf-8"),
    }
    return overlay, extras


def build_arc_quest_full_overlay() -> tuple[dict[str, bytes], dict[str, bytes]]:
    data_base = "config/openloader/data/svs/data/svs/arc_quest/"
    overlay: dict[str, bytes] = {}
    for sub in ("dialogues", "quests", "guides"):
        for fp in sorted((ARC_ROOT / sub).glob("*.json")):
            overlay[f"{data_base}{sub}/{fp.name}"] = fp.read_bytes()
    overlay["kubejs/server_scripts/svs_arcquest_v6_runtime.js"] = (CV6 / "scripts" / "svs_arcquest_v6_runtime.js").read_bytes()

    readme = "\n".join([
        "# Arc Quest 全量 v6 数据包与运行时桥接（AQ-3 交付包）使用说明",
        "",
        "- **依赖与前置**：**请先完成 `AQ-2`（`SvS-ArcQuest-Prologue.zip`）与 `SvS-Sites.zip` 的单人实机与 HUD 验收后再合入本全量数据包**；注意与 AQ-2 的 `svs_arcquest_trial.js` 二选一挂载（勿同时保留两份试装脚本）。",
        "- **模组许可声明**：`arc_quest-forge1.20.1-1.0.9-all.jar` 为 `All Rights Reserved (ARR)`，本包**绝不随包分发模组 JAR**；请由测试者自行安装官方 CurseForge 版本（File `9089261`）。",
        "- **包内规模（全部通过真实 `Arc Quest 1.0.9` Java 验证器 ＋ Rhino 回归实测）**：",
        "  - `dialogues/*.json`：`73` 个分支对话树（含 21 枢纽主线、3 悬赏正反、4 专精启闭、3 常驻赏格、11 幕 NPC 羁绊、3 阶共生触发 + 3 轮《同类的呼唤》高潮抉择、19 场其余主线/圣龙补完对白）。",
        "  - `quests/*.json`：`30` 个纯表现层追踪条目（27 主线＋3 悬赏，零额外发奖，5 处指定场地附带自定义磁石路标挂点，10 篇残界文献随对应首领推进解锁）。",
        "  - `guides/*.json`：`18` 份游戏内指南档案（`10` 篇 15 页残界文献 `DOC-01`..`DOC-10` ＋ `8` 份核心系统上手指南 `sys_01`..`sys_08`）。",
        "  - `kubejs/server_scripts/svs_arcquest_v6_runtime.js`：全量只读同步 FTB→Arc Quest 30 任务＋18 指南＋5 场地路标＋`/svs story` 指令＋潜行右击探险家指南针呼唤零号罗盘。",
        "- **回退方式**：删除 `SHA256.json` 列出的文件后运行 `/reload` 或重启测试服务端即可完全撤回。",
        "",
    ])
    extras = {
        "README_AQ3_全量草案说明.md": readme.encode("utf-8"),
    }
    return overlay, extras


def build_slu_tickets_overlay() -> tuple[dict[str, bytes], dict[str, bytes]]:
    overlay = {
        "kubejs/server_scripts/svs_slu_tickets.js": (CV6 / "scripts" / "svs_slu_tickets.js").read_bytes(),
        "config/openloader/data/svs/data/svs/structures/arenas/slu_arena.nbt": (CV6 / "structures" / "arenas" / "slu_arena.nbt").read_bytes(),
    }
    readme = "\n".join([
        "# SLU 双池 24h 首胜随机召唤券 + 古战场试装包说明",
        "",
        "- **前置依赖**：依赖主仓 `SvsDamageHelper`、`FTB Quests`、`FTB Teams`，以及（可选）`SvS-Encounters-FTB6.1.zip`（用于日课/天空竞技场可重复结算或使用 `svs_slu_tickets.js` 自带 `KeyEntity` 检测与 `/svs soul grant_daily`）。",
        "- **双池机制（Q09 裁决）**：日课池（地面/天空竞技场）与悬赏池（悬赏/支线首领或每 10 只精英孢子）**两池独立**，每队每池每滚动 24 小时首胜各奖 1 张【魂系随机召唤券】。",
        "- **古战场布场与使用**：",
        "  1. 在主世界空地运行 `/place template svs:arenas/slu_arena ~-22 ~-3 ~-34`（外框 45×18×45）；",
        "  2. 站在磁石上运行 `/svs soul bind north`（OP 权限 2）；",
        "  3. 玩家使用 `/svs soul list` 查看场地坐标与双池冷却；手持召唤券右击绑定磁石消耗 1 张并现身 1 位 SLU 英魂（优先从未完成 S20–S24 加权抽取）。",
        "- **回退**：删除 `SHA256.json` 列出的 2 个文件并重启服务端即可撤回。",
        "",
    ])
    return overlay, {"README_SLU双池召唤券试装.md": readme.encode("utf-8")}


def build_m25_hivemind_overlay() -> tuple[dict[str, bytes], dict[str, bytes]]:
    overlay = {
        "kubejs/server_scripts/svs_m25_hivemind.js": (CV6 / "scripts" / "svs_m25_hivemind.js").read_bytes(),
        "config/openloader/data/svs/data/svs/structures/arenas/m25_hivemind.nbt": (CV6 / "structures" / "arenas" / "m25_hivemind.nbt").read_bytes(),
    }
    readme = "\n".join([
        "# M25 腐败母巢有限波次攻坚试装包说明",
        "",
        "- **前置说明**：本试装包是**独立可选试验覆层**，绝不篡改主仓 `finale.snbt`、`svs_quests_v2_bindings.js` 或世界生成配置；直接对 FTB `E6_V4_M25` 任务槽位 `00061B9C1D531802` 在真实条件满足后写入完成进度。",
        "- **场地与防作弊机制**：",
        "  1. 在主世界空旷地带运行 `/place template svs:arenas/m25_hivemind ~-22 ~-3 ~-34`（含四角炮塔高台与中心 5×5+8 净空）；",
        "  2. 站上磁石执行 `/svs m25 bind north`（OP 权限 2）；",
        "  3. `E6_V4_M25` 开放后主手空手右击磁石启动：**必须先后清完第 1/2/3 波共计 14 只限定真菌增援（含炮塔击杀），第 4 阶段才召唤带唯一尝试标签的 `spore:proto` 母巢核心**；野外击杀 `spore:proto` 或未参战队伍均不结算胜利；超时 25 分钟或 `/svs m25 abort` 自动清场复位。",
        "- **回退**：删除 `SHA256.json` 列出的 2 个文件并重启服务端即可撤回。",
        "",
    ])
    return overlay, {"README_M25母巢总攻试装.md": readme.encode("utf-8")}


def write_or_check_zip(filename: str, overlay: dict[str, bytes], extras: dict[str, bytes], check: bool) -> str:
    manifest = {k: sha256_bytes(v) for k, v in sorted(overlay.items())}
    bundle: dict[str, bytes] = {"overlay/" + k: v for k, v in overlay.items()}
    bundle["SHA256.json"] = (json.dumps(manifest, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    for k, v in extras.items():
        bundle[k] = v

    target = PKG_OUT / filename
    if not check:
        PKG_OUT.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(target, "w") as z:
            for name, data in sorted(bundle.items()):
                z.writestr(zipfile.ZipInfo(name, (2026, 12, 14, 0, 0, 0)), data, compress_type=zipfile.ZIP_DEFLATED)

    if not target.is_file():
        raise FileNotFoundError(f"Missing package: {target}")
    with zipfile.ZipFile(target) as z:
        if z.testzip() is not None:
            raise AssertionError(f"ZIP CRC error in {filename}")
        if sorted(z.namelist()) != sorted(bundle):
            raise AssertionError(f"ZIP entry list mismatch in {filename}")
        for name, data in bundle.items():
            if z.read(name) != data:
                raise AssertionError(f"ZIP content mismatch for {name} in {filename}")
    digest = sha256_bytes(target.read_bytes())
    print(f"PASS {filename}  {len(overlay)} overlay files  SHA256 {digest}")
    return digest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify scripts and ZIPs without rewriting")
    args = parser.parse_args()

    lore_js_src = render_lore_js()
    lore_js_bytes = lore_js_src.encode("utf-8")
    if args.check:
        if not LORE_JS_PATH.is_file() or LORE_JS_PATH.read_bytes() != lore_js_bytes:
            raise AssertionError("svs_item_lore_v6.js is out of sync with item_lore_v6.json")
    else:
        LORE_JS_PATH.write_bytes(lore_js_bytes)
        print(f"Generated {LORE_JS_PATH.relative_to(ROOT)} ({len(lore_js_bytes)} bytes)")

    vis_overlay, vis_extras = build_visuals_and_lore_overlay(lore_js_bytes)
    aq_overlay, aq_extras = build_arc_quest_full_overlay()
    slu_overlay, slu_extras = build_slu_tickets_overlay()
    m25_overlay, m25_extras = build_m25_hivemind_overlay()

    write_or_check_zip("SvS-ContentV6-Visuals-And-Lore.zip", vis_overlay, vis_extras, args.check)
    write_or_check_zip("SvS-ArcQuest-FullV6-Draft.zip", aq_overlay, aq_extras, args.check)
    write_or_check_zip("SvS-SLU-Tickets.zip", slu_overlay, slu_extras, args.check)
    write_or_check_zip("SvS-M25-Hivemind-Trial.zip", m25_overlay, m25_extras, args.check)


if __name__ == "__main__":
    main()
