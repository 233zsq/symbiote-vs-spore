# SvS v6 发布交接与试装矩阵（`RELEASE_HANDOFF_MATRIX_v6.md`）

> **定位**：本文件汇总全部 7 份 Opt-in 可选试装/内容交付 ZIP（3 份位于 `artifacts/svs-playtest/`，4 份位于 `docs/content_v6/packages/`）、命令速查表、离线实测边界与剩余外部阻塞项，供 GPT 与集成测试者按需叠加到独立整合包副本中，**未擅自改写正式发行包源配置**。

---

## 一、7 份 Opt-in 交付包总览与推荐叠加顺序

| 叠加顺序 | ZIP 路径 | 归属方 | 文件数（ZIP 项） | 核心内容 | 与谁冲突 / 注意事项 |
|---|---|---|---|---|---|
| 1 | `artifacts/svs-playtest/SvS-Sites.zip` | GPT 底座 | 11 | 5 处主支线指定场地 NBT（`rhyza`/`duneshockler`/`cornelia`/`melkor`/`nightlord`）、`siege.js`、`svs_challenges.js`、`svs_quests_bridge.js` | **前置底座**：与正式主分支叠加时注意比对 `before.json` |
| 2 | `artifacts/svs-playtest/SvS-Encounters-FTB6.1.zip` | GPT 底座 | 19 | FTB v6.1 六章 `.snbt`、5 场地 NBT、遭遇与推进脚本（与 `SvS-Sites.zip` 重合的 `overlay` 文件以最新为准） | 包含 `config/ftbquests/quests/chapters/*.snbt` 试装覆盖 |
| 3 | `docs/content_v6/packages/SvS-ContentV6-Visuals-And-Lore.zip` | Content v6 | 127（124 overlay） | 117 张原创 PNG（横幅/徽记/背景/NPC 头像/立绘）、4 个未汉化模组 382 键简中补全、`svs` 加载提示词、`svs_item_lore_v6.js`（35 客户端 Tooltip） | 纯资源包 + 客户端 Tooltip，可安全与其它试装包共存 |
| 4 | `artifacts/svs-playtest/SvS-ArcQuest-Prologue.zip` | AQ-2 序章试装 | 10（6 overlay） | 序章 4 对话（沈默/红铁/共生异物/零号罗盘）、`trail_rhyza` 追踪、`svs_arcquest_trial.js`、独立安装说明 | 与第 5 项 **二选一** 或先试序章再切全量 |
| 5 | `docs/content_v6/packages/SvS-ArcQuest-FullV6-Draft.zip` | Content v6（Workstream D） | 124（122 overlay） | **73 对话 + 30 任务 + 18 指南**全量 `arc_quest` 数据包 + `svs_arcquest_v6_runtime.js`（统一桥接 5 主支线场地与 4 共生阶段） | 若与 `SvS-ArcQuest-Prologue.zip` 同装，全量包覆盖同 ID 序章资产；未装 `Arc Quest` 模组时 `svs_arcquest_v6_runtime.js` 自动空转降级、不报错 |
| 6 | `docs/content_v6/packages/SvS-SLU-Tickets.zip` | Content v6（Workstream B） | 4（2 overlay） | `slu_arena.nbt`（45×18×45）+ `svs_slu_tickets.js`（SLU 双池滚动 24h 首胜随机魂魄召唤券 + 场内挑战状态机） | 当前将 `spawn_control` 黑名单里 SLU 敌对实体聚合为日课/悬赏两池；待装模组或实体未安装时跳过对应条目 |
| 7 | `docs/content_v6/packages/SvS-M25-Hivemind-Trial.zip` | Content v6（Workstream C） | 4（2 overlay） | `m25_hivemind.nbt`（45×18×45）+ `svs_m25_hivemind.js`（有限 3 波围剿 + `spore:proto` Core 总攻，野外无试炼 Tag 不计） | 与正式 `E6_V4_M25` 胜利触发钩子串联前，暂用独立试装命令与场地绑定触发 |

> 若仅需单模块试装，可只解压对应 ZIP 的 `overlay/` 到独立测试副本根目录，并依据压缩包内 `README_*.md` / `使用与回退.md` 与 `SHA256.json` 执行校验与回退。

---

## 二、游戏内命令速查表（玩家 / 管理员）

### 1. 基础指定场地与 AQ-2 序章试装（`svs_challenges.js` / `svs_arcquest_trial.js`）
- `/svs arena list`：查看 `rhyza`、`duneshockler`、`cornelia`、`melkor`、`nightlord` 场地解锁与绑定状态
- `/svs aq status`：查看序章试点触发记录与共生融合进度
- `/svs aq talk <role>`：手动打开序章试装 NPC 对话
- `/svs aq track`：刷新/检查 `trail_rhyza` 追踪状态

### 2. 全量 Arc Quest v6 运行时桥接（`svs_arcquest_v6_runtime.js`）
- `/svs story status`：玩家查看当前已同步的 `arc_quest` 对话、追踪任务、指南与共生阶段进度
- `/svs story sync`：手动强制执行一次 `svs_arcquest_v6_runtime.js` 全量进度重算与补充同步
- `/svs story talk <role>`：按角色名触发当前阶段对应的故事/节点对话
- `/svs story bond <role>`：按角色名触发当前可用的羁绊弧光剧情（覆盖沈默/红铁/零号罗盘/无面抄录者/共生异物 5 线）
- **快捷交互**：潜行右击探索罗盘（Explorer's Compass）可快捷唤醒 `/svs story` 同步与指引面板

### 3. SLU 双池随机魂魄召唤券（`svs_slu_tickets.js`）
- `/svs soul list`：玩家查看个人日课/悬赏双池 24 小时冷却与已绑定挑战场地列表
- `/svs soul status` *(OP Lv2)*：查看当前服务器/维度 SLU 挑战占用态、实体追踪与双池状态
- `/svs soul bind <north|south|east|west>` *(OP Lv2)*：在当前位置按指定朝向放置并绑定 `slu_arena.nbt`
- `/svs soul unbind` *(OP Lv2)*：解除已绑定的 SLU 召唤点
- `/svs soul recover` *(OP Lv2)*：故障恢复占用锁并清理残余试炼标记
- `/svs soul grant_daily` *(OP Lv2)*：测试发放 1 张日课池随机魂魄召唤券

### 4. M25 有限波次母巢总攻（`svs_m25_hivemind.js`）
- `/svs m25 list`：玩家查看 M25 场地解锁与绑定位置
- `/svs m25 status` *(OP Lv2)*：查看当前波次（Wave 1–3 / Core `spore:proto`）、剩余存活数与锁场状态
- `/svs m25 bind <north|south|east|west>` *(OP Lv2)*：在当前位置按指定朝向放置并绑定 `m25_hivemind.nbt`
- `/svs m25 unbind` *(OP Lv2)*：解除 M25 召唤点绑定
- `/svs m25 recover` *(OP Lv2)*：重置异常占用锁
- `/svs m25 abort` *(OP Lv2)*：强制中止进行中的波次试炼并清场

---

## 三、离线自动化校验总控（Zero-Regression Gate）

一键执行 GPT 原有工具链 + Content v6 全链路静态与真实引擎回归：

```powershell
python -B -X utf8 docs/content_v6/scripts/run_all_svs_checks.py
```

覆盖范围：
1. **Rhino 静态扫描**：`tools/check_kubejs_rhino.py` 全扫 `kubejs/`、`tools/svs_fieldtest/` 及 4 份新脚本（`svs_item_lore_v6.js`、`svs_slu_tickets.js`、`svs_m25_hivemind.js`、`svs_arcquest_v6_runtime.js`）。
2. **真 Rhino 引擎回归**：基于固定版本 `rhino-forge-2001.2.3-build.10.jar` + `gson-2.10.1.jar` 执行 `test_svs_runtime.py`（12 项）及 Content v6 4 组 Mock 实跑回归（`test_lore_assert_fixture.js`、`test_slu_tickets_fixture.js`、`test_m25_hivemind_fixture.js`、`test_arcquest_v6_runtime_fixture.js`）。
3. **JSON 与 Java 原模组校验**：`tools/check_json.py`、Node `test_quest_bridge_v6.cjs`、`ArcQuestValidation` 与 `ArcQuestFullValidation`（真实 `arc_quest-forge1.20.1-1.0.9-all.jar` Schema + BFS 可达性检验）。
4. **NBT 结构校验**：`build_svs_arenas.py --check` + `test_svs_arenas.py`（5 场地）与 `build_svs_endgame_arenas.py --check` + `test_endgame_arenas.py`（`slu_arena.nbt`、`m25_hivemind.nbt`）。
5. **Phase 1–4 内容、4 模组 382 键简中补全与 ZIP 完整性**：`validate_mod_localizations.py`、`validate_phase4_all.py` 及 `build_content_v6_packages.py --check`。

---

## 四、明确标注：仍依赖游戏实机或外部决策的阻塞项

以下 5 类事项**无法在无 Minecraft 实机进程的离线环境下替代验收**，保留原文状态供 GPT 与后续实测跟进：
1. **`Legendary Bosses 0.6.1-beta` 未安装进正式整合包**：`mods/` 尚未合入该模组前，涉及其 4 项原生进度/实体与 60 席中依赖该模组的图鉴/任务节点仍标记为待安装。
2. **待实装原生胜利判定机制（`pending` 项）**：`E6_V4_FIRE`（劫火实战）、`E6_V4_STRIKE`（重火力打击）、`E6_V4_M26`（大圣两阶段连战）、`E6_V4_CROWN`（圣龙王冠加冕）等内部具体判定公式未见完整源码，严禁编造细节，待 GPT 实装后填入实测。
3. **实机 HUD 排版与中文文本宽度**：`arc_quest:quest_tracker` 与 KubeJS 围城倒计时 HUD 在 1080p / 1440p（GUI Scale 2/3）下的真实重叠与换行截断情况。
4. **真人与 AI 美术二选一审美定稿**：`docs/content_v6/art/nano_banana_comparison/` 17 张样图供与 GPT Image 生成结果横向对比后拍板正式入包画风。
5. **实机 Forge 服务端事件耦合与多人压力**：多人 FTB Teams 队伍奖励拆分、SLU/M25 实机实体生成寻路、粒子/音效同步与长流程存档迁移回归。
