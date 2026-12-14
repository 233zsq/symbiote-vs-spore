# SvS v6 内容生产验收清单与 GPT 并行集成接口契约

> **生成依据**：第一至第四阶段全部结构化 JSON、美术资产及离线校验实测结果。  
> **协作边界声明**：本清单内 `E0` 项均已在本地通过脚本实测验证；`E1–E3` 需在客户端/服务端启动与联机环境下由 GPT 或测试者执行。

---

## 一、E0 静态自动化验收记录（本轮已全部实测通过）

| 检查编号 | 验收项目 | 执行脚本 | 实测指标与结论 |
|---|---|---|---|
| `E0-01` | 剧情任务 Schema 与 2,491 FTB v6.1 映射 | `validate_phase1_quests.py` | **PASSED**：2,495 节点（2,491 FTB 1:1 映射 + 4 v6 新节点），缺失字段=0 |
| `E0-02` | 任务依赖拓扑（死循环 / 断链 / 可达性 / 支线隔离） | `validate_phase1_quests.py` | **PASSED**：Cycles=0、Broken=0、Unreachable=0、支线卡主线=0 |
| `E0-03` | v6 世界观禁写红线与 5 色码纪律 | `validate_phase1~4` | **PASSED**：禁写旧词=0、违规色码=0 |
| `E0-04` | 全量 Boss 档案、五指定场地与禁刷证据核对 | `validate_phase2_bosses.py` | **PASSED**：60 席全覆盖、实体 ID 合法 100%、5 场地（`rhyza`/`duneshockler`/`cornelia`/`melkor`/`nightlord`）与 `svs_challenges.js`/NBT 同步 100%、禁编造=0 |
| `E0-05` | NPC 档案、对话 IR 闭环、四专精、奖励矩阵与羁绊/文献档案 | `validate_phase3_npc_rewards.py` + `validate_phase3b_bonds_and_lore.py` | **PASSED**：5 NPC + 56 战前战后反应、53 对话节点无悬空、5 条羁绊线 + 10 篇 15 页残界文献、4 专精回流完整、11 张 reward_tables 与技能书 NBT 无误 |
| `E0-06` | 原创美术清单、尺寸通道与 UI 无重叠布局 | `validate_phase4_all.py` | **PASSED**：117 份 PNG 全部存在可读（21 横幅 256×48 RGBA、37×2 像素徽记、5 NPC + 5 头像、4 背景、8 封面）；21 章节点最小间距 ≥ 1.25 格 |
| `E0-07` | 装备图鉴、物品 Lore、客户端 Tooltip 与 95 份汉化审计 | `validate_phase4_all.py` + `check_kubejs_rhino.py` + `RhinoRegression` | **PASSED**：2,665 项图鉴 + 16 失效剔除记录、37 条单行 Lore（35 条已编译 KubeJS 客户端 Tooltip 且通过 Rhino 实跑校验）、9,926 汉化键 0 解析错误 + 187 条 v6 中文草稿 |
| `E0-08` | `Arc Quest 1.0.9` 序章试装、全量数据包及运行时桥接校验 | `test_svs_arcquest.py` + `build_svs_arcquest.py` + `ArcQuestFullValidation.java` + `RhinoRegression` | **PASSED**：`SvS-ArcQuest-Prologue.zip` 过原模组 `DialogueSpecValidator`/`QuestSpecValidator` 与 12/12 Rhino 回归；全量 v6 数据包 **73 对话 + 30 任务 + 18 指南**过 `ArcQuestFullValidation` 与 BFS 可达性检验；`svs_arcquest_v6_runtime.js` 通过 Rhino 静态扫描与全链路 Mock 实跑回归 |
| `E0-09` | 4 模组 382 键简中缺漏补全 | `validate_mod_localizations.py` | **PASSED**：基于真实模组 JAR 提取的 `missing_en_source.json` 生成 4 份 `zh_cn` 覆盖（`souls_like_bosses` 13 / `silence_s_defense_tower` 10 / `aquamirae` 66 / `bookofdragons` 293），占位符匹配与格式校验 382/382 通过 |
| `E0-10` | SLU 双池 24h 首胜券与 M25 有限波次母巢总攻试装 | `build_svs_endgame_arenas.py --check` + `test_endgame_arenas.py` + `RhinoRegression` + `build_content_v6_packages.py --check` | **PASSED**：`slu_arena.nbt`（6,166 方块 / 1,161 连通地块）与 `m25_hivemind.nbt`（6,739 方块 / 1,221 连通地块）过几何校验；`svs_slu_tickets.js` 与 `svs_m25_hivemind.js` 过 Rhino 静态扫描及真实 Rhino 回归；全部 4 份 Opt-in ZIP（含 `SvS-SLU-Tickets.zip`、`SvS-M25-Hivemind-Trial.zip`）通过 `--check` |
| `E0-11` | 仓库协作边界与全量总控检查（`run_all_svs_checks.py`） | `run_all_svs_checks.py` + `git status --short` | **PASSED**：未触碰任何禁用核心配置/正式任务源/存档/地图工程，未执行 Git 提交或推送；全量自动化离线检查入口已统一收口至 `docs/content_v6/scripts/run_all_svs_checks.py` |

---

## 二、E1 客户端 / 服务端加载预检清单（待游戏启动后验收）

1. **资源与美术加载**：
   - 将 `docs/content_v6/art/covers/ftb_banners/*.png` 与 `icons/16x16/*.png` 同步进正式资源包路径后，验证 FTB Quests 21 章顶部横幅无透明破边、16×16 徽记清晰描边。
   - 若 `Arc Quest` 入包通过 E1，验证 `bg_dialogue_*.png`、`portrait_*_128.png` 与 `localization_draft_zh_cn.json` 在中文环境下无乱码、无超框。
2. **HUD 分区无遮挡**：
   - 在 1920×1080（GUI Scale 2/3）与 2560×1440 下实测 `arc_quest:quest_tracker`（右上角）与 KubeJS 围城倒计时 HUD（顶中偏左/小地图下方）无重叠。
3. **待安装模组（Legendary Bosses）预检**：
   - 按 `docs/Legendary_Bosses_审查与入包_2026-10-18.md` 独立安装 0.6.1-beta 后，验证 `legendarybosses:herobrine_slayer` 等 4 项原生进度、MODDED 档数值、4 件 T0 战利品与简中文件正确加载。

---

## 三、E2 单人实机内容验收清单（待进入独立测试世界验收）

1. **序章 → M01 样章闭环**：
   - 难度三选（`E6_S01`）→ 沈默初遇（`DLG-01`）→ 红铁匠魂炉（`DLG-02`）→ 坠星坡共生融合（`DLG-03`）→ 零号罗盘与测绘敕牌同步（`DLG-04`）→ M01 锐爪兽讨伐与即时意识反馈（`DLG-05`）。
2. **阶段Ⅱ／Ⅲ 并行解锁体验**：
   - 验证阶段Ⅱ `M04–M07` 可按任意顺序攻克并最终汇聚开启 `M08`；
   - 验证阶段Ⅲ `M09` 后余烬断层（`M10–M12`）与拒归断层（`M14–M16`）可并行推进，且 `S25–S27` 悬赏不阻塞主线。
3. **五指定场地重复挑战验收（对接 `svs_challenges.js`）**：
   - 任务开放前点击绑定磁石应被正确拒绝；开放/完成后 `/svs arena list` 显示准确坐标；主手空手右击成功召唤 `rhyza` / `duneshockler`（须沙漠 + 5×5 + 8 净空） / `cornelia` / `melkor` / `nightlord`；击败带有唯一尝试标签的实体后释放占用状态，可再次无限重复挑战。
   - 若同时挂载 `SvS-ArcQuest-Prologue.zip`，额外验证 `/svs aq status`、`/svs aq talk <role>`、`/svs aq track`、共生首次融合自动弹窗，以及 `svs:rhyza_site` 自定义路标在未解锁/未绑定/已完成时不泄露坐标。
4. **四专精主线回流与防套利**：
   - 验证 `E6_AID_FORGE` / `E6_AID_ARMORY` / `E6_AID_DRAGON` / `E6_AID_TURRET` / `E6_AID_SYMBIOTE` 按各自条件触发发赏；验证武库鉴定不扣原物品、重复持有同名不计数。
5. **待定（Pending）机制专题复验（待 GPT 胜利判定实装后逐项解锁）**：
   - `E6_V4_FIRE`（劫火实战）、`E6_V4_STRIKE`（重火力打击）、`E6_V4_M25`（有限波次母巢总攻，确认野外 `proto` 不计）、`E6_V4_M26`（大圣两阶段连战，确认一阶段不通关）、`E6_V4_CROWN`、`E6_V4_S02`（加斯科因二阶段兽化）、`E6_B06`（DailyBoss 有效胜场）、`E6_B08`（SkyArena 终波）。

---

## 四、E3 多人联机验收清单

1. **FTB Teams 进度共享 + 个人独立领奖**：2 名以上队员测试主线击杀共享推进与每位队员独立领取物品/choice 奖励。
2. **对话倾向变量个人隔离**：两名玩家分别在 `DLG-01`、`DLG-03`、`DLG-16` 选择不同对话分支，确认变量仅影响各自 NPC 后续回味，互不串扰且不锁任何一方主线。
3. **双池 24h 首胜**：验证同队日课池与悬赏池各自每滚动 24 小时发放 1 张随机召唤券，不重复多发也不跨池挤压。
4. **火种与围城多人共担**：验证火种绑定村民死亡扣款与围城失守在场队员均摊规则在多人下结算正确，剧情 NPC（沈默/红铁/零号罗盘/无面抄录者）全程免疫误伤。

---

## 五、GPT 并行技术接入接口契约

| GPT 接入模块 | 读取的 `docs/content_v6/` 文件 | 核心消费字段 |
|---|---|---|
| **Arc Quest 数据包转换器** | `data/quests/main_quests.json`、`bounty_quests.json`、`data/npcs/dialogues_ir_v6.json` | `id`, `prerequisites`, `prerequisite_mode`, `objectives`, `npc_dialogues`, `branch_options`, `arc_quest_ir`, `nodes[].choices` |
| **FTB v6.1 文案/布局回填** | `data/quests/chapters.json`、`ftb_v61_id_mapping.json`、`data/ui_lore/quest_ui_layout_v6.json` | `ftb_keys`, `ftb_quest_ids`（16位Hex）, `x`, `y`, `shape`, `size`, `title_v6`, `intro_v6` |
| **三指定场地入口联动** | `data/bosses/arena_challenges_v6.json` | `arena_id`, `entity_id`, `structure_nbt`, `unlock_condition`, `shared_rules` |
| **奖励/KubeJS Tooltip 接入** | `data/npcs/reward_matrix_v6.json`、`data/ui_lore/item_lore_v6.json` | `reward_tables`, `recipient_scope`, `repeatability`, `anti_arbitrage_rule`, `items[].lore` |
| **汉化与加载提示合入** | `data/ui_lore/localization_draft_zh_cn.json`、`localization_audit_v6.json` | 标准 `zh_cn` 键值对与 36 条 `svs.loading_tip.*` |
