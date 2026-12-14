# Symbiote vs Spore v6 内容生产与设计交付库（`docs/content_v6/`）

> **基线世界观**：折叠废界与遗失版本（v6 方向 C 定稿）  
> **协作分工**：GPT 并行负责底层机制开发、Boss 挑战入口、胜利判定、KubeJS、Arc Quest 技术接入及兼容性测试；本目录承载全部**内容生产、剧情工程化、Boss/探索核实、NPC/专精/奖励矩阵与美术/玩家体验资产**。  
> **协作边界**：本目录内所有结构化 JSON、中间态对话 IR、美术贴图与文档均为独立交付物，**未修改** `kubejs/`、`svs_tweak/`、`mods/`、`config/`、`pack.toml`、`index.toml`、现有任务生成器与正式任务源，未修改地图、世界生成、EF 适配或用户存档，未执行 Git 提交或推送。

---

## 目录导航

| 路径 | 阶段 | 核心内容与用途 |
|---|---|---|
| [PROGRESS.md](PROGRESS.md) | 全阶段 | 分阶段执行状态、自动化校验实证与未核实项跟踪 |
| `schemas/` | Ⅰ–Ⅳ | 5 份 JSON Schema（任务 / Boss / NPC 对话 IR / 奖励矩阵 / 美术与布局清单） |
| `data/quests/` | 第一阶段 | `chapters.json`、`main_quests.json`、`side_quests.json`、`bounty_quests.json`、`catalog_index.json`、`ftb_v61_id_mapping.json`、`quest_graph_report.json` |
| `data/bosses/` | 第二阶段 | `boss_compendium_v6.json`、`arena_challenges_v6.json`、`exploration_regions_v6.json` |
| `data/npcs/` | 第三阶段 | `npcs_master_v6.json`、`dialogues_ir_v6.json`、`specializations_v6.json`、`reward_matrix_v6.json`、`progression_feedback_v6.json` |
| `data/ui_lore/` | 第四阶段 | `quest_ui_layout_v6.json`、`equipment_codex_v6.json`、`item_lore_v6.json`、`localization_audit_v6.json`、`localization_draft_zh_cn.json` |
| `art/` | 第四阶段 | `ART_MANIFEST.json`、原创封面（`covers/` + 21 张 256×48 FTB 横幅）、UI 底板（`backgrounds/`）、5 位 NPC 立绘与头像（`npcs/`）、35+ 像素徽记（`icons/`） |
| `guides/` | Ⅱ–Ⅳ | `BOSS_EXPLORATION_GUIDE_v6.md`、`NPC_SPECIALIZATION_REWARD_v6.md`、`PLAYER_GUIDE_v6_COMPLETE.md`、`CONTENT_ACCEPTANCE_CHECKLIST_v6.md` |
| `scripts/` | 全阶段 | 可复现构建脚本（`build_phase*.py`, `generate_pixel_icons_and_ui.py`）与 E0 自动化校验脚本（`validate_phase*.py`） |

---

## Arc Quest 中间数据契约说明

在 GPT 确认正式入包的 `Arc Quest` 发布版本及 JSON Schema 之前，`data/quests/` 与 `data/npcs/dialogues_ir_v6.json` 严格采用**框架无关的中间表示（IR, `svs-arc-ir-1.0`）**，同时完整保留 `docs/FTB任务v2_ID映射.json` 中全部 **2,491** 个任务的 `key`、`quest_id`（16 位十六进制）和 `task_ids`，可直接由下游转换器映射到 `Arc Quest` 外置数据包或 `FTB Quests v6.1` SNBT。
