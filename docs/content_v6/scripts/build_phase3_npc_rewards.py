"""Phase 3 Builder: Build full NPC master profiles, framework-agnostic Dialogue IR, 4 specializations, reward matrix, and progression feedback."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "docs" / "content_v6" / "data" / "npcs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
QDIR = ROOT / "docs" / "content_v6" / "data" / "quests"
BDIR = ROOT / "docs" / "content_v6" / "data" / "bosses"
GUIDE_DIR = ROOT / "docs" / "content_v6" / "guides"
QB_PATH = ROOT / "docs" / "questbook_v2.json"


def build_npcs_master(boss_compendium: list[dict]) -> dict:
    # Build complete pre/post battle feedback across all 27 main + 3 bounty + ecology + key side bosses
    battle_reactions = {}
    for b in boss_compendium:
        slot = b["slot"]
        name = b["name_zh"]
        if slot.startswith("MOD9"):
            continue
        if b["role"] == "main":
            battle_reactions[slot] = {
                "boss_name": name,
                "pre_battle": {
                    "svs:npc_compass0": f"&b嘀——锁定主线高能目标【{name}】({slot})。请确认补给、武器姿态与对应场地规则后再接敌。&r",
                    "svs:sys_symbiote": f"&5闻到了吗？前方那个叫{name}的家伙，身上带着截然不同的旧时代血气。别把破绽留给它。&r",
                },
                "post_battle_field_instant": {
                    "speaker": "svs:sys_symbiote" if slot not in ("M08", "M17", "LB01", "M25", "LB04") else "svs:npc_compass0",
                    "line": (
                        f"&b嘀——【{name}】信号静默。追踪档案已自动刷新，无需专程回村点确认。&r"
                        if slot not in ("M08", "LB02", "M25", "M26")
                        else (
                            "&b嘀——冰海航志数据已完整回传据点！请随时返回火种处与沈默比对真相。&r" if slot == "M08" else
                            "&4ERR:// 信道短暂闪烁红光——已夺回主控密钥，红铁正在据点等你清点新火控！&r" if slot == "LB02" else
                            "&b腐败核心归零……警告！尘封归档程序启动，第一块草地正在重铺！&r" if slot == "M25" else
                            "&6金光落尽，定海归寂。界外残躯的武意已托付于你，回村看看大家吧。&r"
                        )
                    ),
                },
                "post_battle_village_followup": {
                    "svs:npc_shenmo": f"听说你已经跨过了{name}。旧时代又合上了一页，村里的火种今晚亮得更稳了。",
                    "svs:npc_hongtie": f"漂亮！{name}身上那点硬货可别浪费了，拿来工坊炉边或者防线炮塔上使唤使唤！",
                },
            }
        elif b["role"] == "bounty":
            issuer = {"S25": "svs:npc_compass0", "S26": "svs:npc_hongtie", "S27": "svs:npc_faceless"}[slot]
            battle_reactions[slot] = {
                "boss_name": name,
                "pre_battle": {issuer: f"悬赏目标【{name}】({slot}) 已标记，非主线必经，准备好随时可出手。"},
                "post_battle_field_instant": {
                    "speaker": "svs:npc_compass0",
                    "line": f"&b悬赏【{name}】核销完成，可回据点向发布者领取高回报军资。&r",
                },
                "post_battle_village_followup": {
                    issuer: f"这单【{name}】干得漂亮，承诺的赏格我已经拨到你的账上了。",
                },
            }
        else:
            battle_reactions[slot] = {
                "boss_name": name,
                "pre_battle": {
                    "svs:npc_compass0": f"&b独立断层目标【{name}】({slot}) 已建档，绝不卡主线进度。&r",
                },
                "post_battle_field_instant": {
                    "speaker": "svs:sys_symbiote",
                    "line": f"&5又啃下一块独立断层的硬骨头（{name}）。把战利品收进武库，继续往前吧。&r",
                },
            }

    core_npcs = [
        {
            "npc_id": "svs:npc_shenmo",
            "name": "司灯人·沈默",
            "title": "据点锚官 / 主线引路人",
            "presentation": "据点中心火种碑/篝火旁常驻无敌实体（严格隔离于文礼火种绑定村民；免疫炮塔索敌与围城伤害）",
            "placement": {
                "prebuilt_map": "借火村中心篝火与火种碑旁",
                "random_world": "首次绑定村庄火种或触发立旗时于据点锚点自动生成（带全局防重标记）",
            },
            "personality": "披深灰旧斗篷、提暖黄油灯的老人。语速平缓、温和中透着洞穿七个断裂纪元的冷冽通透；唯独不记得自己原本的名字。",
            "player_address_progression": {
                "prologue": "过客",
                "stage_1": "立旗人",
                "stage_2": "破局者",
                "stage_3": "执灯人",
                "stage_4": "执灯人",
                "post_finale": "新纪元的执笔人",
            },
            "daily_ambient_lines": [
                {"context": "daytime_peace", "line": "白日里路网看着太平，可别忘了脚下的石板或许正连着哪座早已沉没的古国。"},
                {"context": "nighttime", "line": "入夜了。火种照出去不到三十步，可只要这盏灯还在，明天就会接着今天亮起来。"},
                {"context": "rain_or_storm", "line": "雨声里总带着点发霉的甜味……趁潮气没把墙外菌丝泡胖，去查查炮塔的弹药箱吧。"},
                {"context": "low_player_hp", "line": "&7&o（沈默递来一小块烤肉）&r 骨头还没散架，就先坐下喘口气。死在荒野里可没法替任何人掌灯。"},
                {"context": "village_high_civ", "line": "这村子如今有了匠炉、有了货架、有了火种契约——像极了一个真正活在今天的地方。"},
                {"context": "village_low_civ", "line": "火种还很弱。多用火种契印锚定几名肯干活的村民，别让据点重新滑回时代缝隙里。"},
                {"context": "near_siege", "line": "&4菌潮的腥味压过墙头了。围城倒计时若逼近红线，务必先把防线和弹药理顺。&r"},
                {"context": "after_bonfire_rest", "line": "篝火能留住人的体温，却留不住过期的时间。好在你有那件护住生者的锐气。"},
                {"context": "general_1", "line": "我脑子里有时会闪过七场不同的雪、九种不同制式的甲胄……幸好这盏灯只认眼前这一刻。"},
                {"context": "general_2", "line": "别怪红铁嘴硬，她比任何人都怕村子再像以前那样一夜之间消失在褶皱里。"},
            ],
            "stage_evolution": {
                "prologue": "别盯着北边那条路发呆，上礼拜它还通着雪山矿镇。先点亮火种，活过今夜再说。",
                "stage_1": "那三只巨兽分明隔着数万年，如今却同抢一道林线。墙外的褶皱正在收紧。",
                "stage_2": "冰海航志我也读完了……原来我记得的七场大雪，真的分属七座早已沉没的城。",
                "stage_3": "赤色猎手说得没错，我们确实是异类。可若按旧名册办事，村里这几百口人早就该烂在土里了。",
                "stage_4": "红字、空白、母巢……所有的旧账都凑到一块儿了。执灯人，只要村里火还亮着，我们等你回来。",
                "post_finale": "今早村外的石板路，和昨天通向的是同一个地方。谢谢你，把明天还给了我们。",
            },
            "hidden_branches": [
                {
                    "branch_id": "shenmo_tone_curious_callback",
                    "condition": "svs_tone == 'curious' 且已进入阶段Ⅱ",
                    "trigger_summary": "序章曾追问地形拼接原因",
                    "dialogue": "还记得你刚进村时问过我，石板路为什么会自己接起来吗？现在冰海航志给了我们最残酷的答案——它们不是在走路，是死掉的日子压成了一摞。",
                },
                {
                    "branch_id": "shenmo_tone_pragmatic_callback",
                    "condition": "svs_tone == 'pragmatic' 且已进入阶段Ⅲ",
                    "trigger_summary": "序章曾选择不听怪谈只拿火种路标",
                    "dialogue": "你当初说对怪谈没兴趣，只算怎么活。没想到一路走下来，把怪谈砍得最碎的反而是你这种不废话的人。",
                },
                {
                    "branch_id": "shenmo_collector_crown",
                    "condition": "已领取【收藏家之记】(`artifacts:universal_attractor`)",
                    "trigger_summary": "万纪武库毕业隐藏祝贺",
                    "dialogue": "&6你连十几个时代的刃纹都替它们留了档。&r 等这片残界稳住以后，或许我也该试着回忆一下自己最早那把剑长什么样了。",
                },
                {
                    "branch_id": "shenmo_gascoigne_mirror",
                    "condition": "完成 S02 加斯科因完整场次",
                    "trigger_summary": "血源兽化猎人镜像分支感悟",
                    "dialogue": "那位从兽化夜里落下来的老猎人……他没有压住体内的狂躁。每次看见你走过灯旁还保持着清醒的眼神，我都替这村子庆幸一回。",
                },
                {
                    "branch_id": "shenmo_post_finale_sage",
                    "condition": "终章完成后重访",
                    "trigger_summary": "定海残躯散去后的深夜重访",
                    "dialogue": "Notch 撤走了归档令，那位界外前辈也卸下了担子。我这盏旧油灯终于不用再替七个时代守灵了——以后只照亮活人的晚饭桌就好。",
                },
            ],
            "special_events": {
                "fireseed_first_bind": "火种已经落进村民掌心。记住，他不再只是路人——他替你稳住了一小块真实的时间。",
                "fireseed_villager_death": "&4刚才一阵冷风掠过灯芯……绑定火种的村民倒下了。你账上的真菌残魂会被扣除作为失锚代价，快去补强防线吧。&r",
                "siege_warning": "&4[司灯人·沈默]&r 村外褶皱的霉味变重了！菌潮即将叩门——立刻检查火种、炮塔弹药与城防缺口！",
                "siege_victory": "&6[司灯人·沈默]&r 这一轮潮汐退去了。火种还在亮，村里明天照常开炉。",
                "siege_defeat": "&4[司灯人·沈默]&r 防线没能顶住……村里的文明印记黯淡了一分。稳住心神，先修补城防与炮塔，别让下一次更难熬。",
                "multiplayer_team": "多几位执灯人守在同一面墙下总是好事——但别全员同时撇下村庄，围城失守的账可是在场诸位一起分摊的。",
            },
        },
        {
            "npc_id": "svs:npc_hongtie",
            "name": "红铁",
            "title": "跨纪工匠 / 匠魂与炮塔军工负责人",
            "presentation": "据点工坊熔炉与军工台旁常驻无敌实体",
            "placement": {
                "prebuilt_map": "借火村工坊熔炉旁",
                "random_world": "随据点立旗一并入驻锚点旁",
            },
            "personality": "满手油污、脾气直爽火爆的天才女焊工。口头禅是“螺丝口径对不上”，信奉“奇遇得古兵，匠炉保下限”。",
            "player_address_progression": {
                "prologue": "外乡人",
                "stage_1": "新学徒",
                "stage_2": "搭档",
                "stage_3": "大金主",
                "stage_4": "总指挥",
                "post_finale": "头号合伙人",
            },
            "daily_ambient_lines": [
                {"context": "daytime_peace", "line": "锤子趁热抡，炮管趁亮擦！别等菌丝爬上墙头才想起找我要零件！"},
                {"context": "nighttime", "line": "黑灯瞎火的正好——看我这炉子里的融液亮不亮？手痒了就来浇两块部件！"},
                {"context": "rain_or_storm", "line": "下雨天焊接最烦人，水汽一进模具就滋啦响。好在自动炮塔的驱动核防水做得够厚实！"},
                {"context": "near_siege", "line": "&4围城要来了！把维修站拍到防线旁边，箭塔弹药填满，别指望老娘亲自提锤子下场给你堵口子！&r"},
                {"context": "after_forge_upgrade", "line": "工匠砧支起来就是不一样！玛玉灵跟赫尔帕提金这俩老家伙，融一块儿能把石头砸出火星子。"},
                {"context": "general_1", "line": "第一残页的骨头、第二残页的铜、第四残页的齿轮——全被我拧进同一张图纸里了，服不服？"},
                {"context": "general_2", "line": "听说你在外面捡了把花里胡哨的古剑？拿去武库建档领赏吧，真要保底还得看我这口炉子。"},
                {"context": "general_3", "line": "炮塔移位一定要用回收手套！谁要是直接拿镐子硬敲把核心敲碎了，别找我哭！"},
                {"context": "general_4", "line": "制图师那儿十五枚残魂就能换探险家指南针，找不着遗迹就去花钱买个方向，省得瞎转悠！"},
                {"context": "general_5", "line": "记得留点预算——军工研究台本身就得吃掉一枚三级驱动核心，别糊里糊涂花光了再瞪眼！"},
            ],
            "stage_evolution": {
                "prologue": "又来一个空手闯荒野的？拿好炉子，死在村外我可懒得替你收尸。",
                "stage_1": "岩壳甲片配雷虫电极居然真能点亮炮塔！管它哪朝哪代的废料，打得死蘑菇就是好铁！",
                "stage_2": "云筑魔像的动力炉、冰海舰队的旧钢材——来多少我焊多少，下一波围城让它们有来无回！",
                "stage_3": "你拎回来的这团劫火差点把我的铁砧融穿！好东西——留着烧那堆死霉菌正好。",
                "stage_4": "那群赤码疯子居然敢把炮口往村里瞄？！给我拆了他，把发射密钥原封不动拎回来！",
                "post_finale": "哈哈！新纪元第一批炮塔订单我可记你账上了——顺便，大圣留下的那股劲儿借我敲块铁？",
            },
            "hidden_branches": [
                {
                    "branch_id": "hongtie_golem_defense",
                    "condition": "svs_golem_choice == 'defense'",
                    "trigger_summary": "M06 战后曾选择先稳防线",
                    "dialogue": "上次魔像核心你选了先加固炮塔防线，眼光稳得像老焊工！现在把研究台也补齐，咱防线跟重工两头都不耽误。",
                },
                {
                    "branch_id": "hongtie_golem_research",
                    "condition": "svs_golem_choice == 'research'",
                    "trigger_summary": "M06 战后曾选择先开研究台",
                    "dialogue": "我就喜欢你这股先啃高阶图纸的狠劲儿！研究台吃的那枚三级核心没白花吧？接下来造出高阶炮塔让菌潮见识见识。",
                },
                {
                    "branch_id": "hongtie_303_taunt_callback",
                    "condition": "svs_303_taunt == true 且已击败 LB02 实体 303",
                    "trigger_summary": "DLG-16 曾冷笑挑衅实体 303",
                    "dialogue": "哈哈哈哈！听说你在频道里直接放话让那赤码疯子别关信道、等着被拆？干得解气！他的镰刀挂在 T0 架子最显眼那排了！",
                },
                {
                    "branch_id": "hongtie_smith_graduation",
                    "condition": "已领取【锻造师之记】(`artifacts:obsidian_skull`)",
                    "trigger_summary": "锻造师毕业隐藏对话",
                    "dialogue": "&6行了，从今天起这工坊的铁砧你也坐得稳稳的。&r 奇遇神兵算老天赏饭，咱俩这手炉火才是自己的底气！",
                },
            ],
            "special_events": {
                "siege_wave_start": "&4[红铁]&r 它们冲进射界了！炮塔全开，别让任何一只脏东西摸到火种村民！",
                "s26_after_m19": "漂亮！这台湮灭猎影的索敌芯片居然还没烧焦——拿去换补给吧，下回碰见湮灭构造体你心里肯定更有底！",
                "entity_303_hijack_urgent": "&4喂！那群赤码混蛋把校准点瞄到咱村口来了！别在炉子旁边发愣了，顺着罗盘信号立刻去拆了他！&r",
            },
        },
        {
            "npc_id": "svs:npc_compass0",
            "name": "零号罗盘",
            "title": "随身指路傀儡 / 测绘档案官",
            "presentation": "据点石台常驻 ＋ 随身【测绘敕牌】（概念位）临时召唤投射实体（无敌且交互后可收回，不堆积实体）",
            "placement": {
                "prebuilt_map": "借火村中心测绘石台 ＋ 随身敕牌召唤",
                "random_world": "据点锚点自动生成 ＋ 随身敕牌召唤",
            },
            "personality": "半截铜壳嵌着天青星盘指针的旧世测绘仪灵体。说话带老旧电报机报数风格，严谨精准中偶有年代串台冷幽默。",
            "player_address_progression": {
                "prologue": "未登记个体",
                "stage_1": "现场采样员",
                "stage_2": "特许测绘员",
                "stage_3": "高危权限操作员",
                "stage_4": "新纪元授权终端",
                "post_finale": "独立纪元主控人",
            },
            "daily_ambient_lines": [
                {"context": "tally_1", "line": "&b嘀——测绘链路已接通。当前地表年代冲突度：偏高。请问需要查询哪处断层？&r"},
                {"context": "tally_2", "line": "&b嘀——提示：本机刚才短暂收到一份来自三千年前的驿站天气预报，已自动过滤。&r"},
                {"context": "tally_3", "line": "&b嘀——未登记个体在线。主线目标与独立悬赏均已同步，请指示。&r"},
                {"context": "tally_4", "line": "&b嘀——温馨提醒：野外击败核心目标会自动刷新档案，无需每次专程回村打卡。&r"},
                {"context": "tally_5", "line": "&b嘀——检测到附近可能存在未收录武库名器，建议随时翻阅图鉴册核对赏格。&r"},
                {"context": "tally_6", "line": "&b嘀——防务提醒：若炮塔弹药不足或需转移阵地，请善用回收手套与携行维修站。&r"},
                {"context": "tally_7", "line": "&b嘀——警告：切勿将不死图腾带入虚无抹消者的安全圈范围。（已置顶备忘）&r"},
                {"context": "tally_8", "line": "&b嘀——所有过期时代终会翻篇。今日测绘仪运转正常，祝远征顺利。&r"},
                {"context": "ranged_reminder", "line": "&b嘀——弹道法度复核：玩家远程命中飞行/水中目标伤害×2，对地面指定Boss伤害归零。&r"},
                {"context": "arena_reminder", "line": "&b嘀——提示：冰海船长、Melkor 与暗夜领主可通过 `/svs arena list` 查询指定场地磁石坐标。&r"},
            ],
            "stage_evolution": {
                "prologue": "&b嘀——检测到未登记个体。坐标校准失败：当前大陆存在 14 处年代冲突。&r",
                "stage_1": "&b警告：荒野生物样本时间跨度超标。建议优先加固火种锚点。&r",
                "stage_2": "&b航志比对完成：主世界外缘无有效海域。结论——本区域处于归档挂起态。&r",
                "stage_3": "&b高能告警：检测到早期幽灵权限波动（白瞳特征）。常规测绘已失效。&r",
                "stage_4": "&4ERR:// 边界坐标缺失 17% // 检测到空白吞噬，请勿在未备图腾时直视虚无！&r",
                "post_finale": "&b校准成功。当前世界状态：独立存续纪元。未探索断层仍可随时测绘。&r",
            },
            "hidden_branches": [
                {
                    "branch_id": "compass_second_round",
                    "condition": "完成 S01 沉降领主并携战果返航 (`E6_C16`)",
                    "trigger_summary": "二轮天空异域返航汇报",
                    "dialogue": "&b嘀——欢迎回到主世界坐标。二轮天空重力与天体轨道完全独立于折叠残界，已将该异域归入高价值可选资源档案。&r",
                },
                {
                    "branch_id": "compass_dragon_graduation",
                    "condition": "已领取【狩龙人之记】(`relics:hunter_belt`)",
                    "trigger_summary": "狩龙人毕业隐藏测绘",
                    "dialogue": "&b嘀——高空巡航记录已归档。您的古翼契约使跨断层测绘效率提升了 412%，苍穹已记住您的航迹。&r",
                },
                {
                    "branch_id": "compass_arena_all_three",
                    "condition": "已击败全部三处指定场地 Boss (M08/M16/M22)",
                    "trigger_summary": "三座指定磁石场地全部通关",
                    "dialogue": "&b嘀——冰海沉船、碎裂铜盘与永夜黑石庭院三处受控空间均已留下胜利记录。您可随时空手右击磁石重演切磋。&r",
                },
            ],
            "special_events": {
                "arena_unlocked": "&b嘀——指定挑战场地权限已开放！输入 `/svs arena list` 获取主世界磁石坐标，空手右击即可迎战（可重复挑战）。&r",
                "dual_pool_ticket": "&b嘀——日课池与悬赏池保持独立结算：每队每池每滚动 24 小时首胜可领 1 张魂系随机召唤券。&r",
                "null_pre_warning": "&4紧急告警！！前方坐标丢失 17%——战前请将所有不死图腾留在后方安全箱，并空出背包格位！&r",
            },
        },
        {
            "npc_id": "svs:sys_symbiote",
            "name": "异物（体内共生体）",
            "title": "名册之外的异质伙伴",
            "presentation": "无实体意识对话框（暗紫金裂纹风格 `symbiote_crack`，事件/融合/升阶/击杀关键 Boss 时即时弹出，支持随身回看）",
            "placement": {
                "prebuilt_map": "无须实体站街（随宿主意识触发）",
                "random_world": "无须实体站街（野外击杀 Boss 即时弹出轻量化反馈）",
            },
            "personality": "冷静、敏锐、带着非人生物疏离感的毒舌搭档。与真菌（复数）截然不同，只用单数“它/异物”，绝不被腐败菌潮同化。",
            "player_address_progression": {
                "prologue": "宿主 / 这具脆骨头",
                "stage_1": "手里拿刀的",
                "stage_2": "还算能打的",
                "stage_3": "名册外的同行者",
                "stage_4": "搭档",
                "post_finale": "搭档（平等合契）",
            },
            "daily_ambient_lines": [
                {"context": "stage_attached", "line": "&5刚搭上线，别指望我替你挡致命刀。多猎点硬骨头喂过来。&r"},
                {"context": "stage_integrated", "line": "&5你的筋骨总算顺手了些。刚才那一刀挥得挺利落，继续保持。&r"},
                {"context": "stage_cooperative", "line": "&5左边有风声，右边是菌丝——不用开口，你出剑，我替你压稳架势。&r"},
                {"context": "stage_dominant", "line": "&5全界名册之外，只有你我并肩。想砍谁？直说便是。&r"},
                {"context": "stress_high_1", "line": "&5血味太浓了……快压住我，不然连旁边那座铁皮塔我都想咬碎！&r"},
                {"context": "stress_high_2", "line": "&5喂！别光顾着挨打——去撕碎一只真菌，给我泄火！&r"},
                {"context": "hunger_low", "line": "&5肚子响了。别拿面包敷衍我，找几只发霉的真菌开启狩猎状态塞过来。&r"},
                {"context": "near_spore_facility", "line": "&5呕……前头那座旧设施烂透了。记住，杀它们时开狩猎，吃得饱还涨默契。&r"},
                {"context": "near_dragon", "line": "&5天上飞的那些大家伙？挺稀奇，身上居然半点腐烂霉味都没有。&r"},
                {"context": "after_303", "line": "&5切，虚张声势的红字小丑。真要把存档删了，他自己住哪儿去？&r"},
            ],
            "stage_evolution": {
                "prologue": "&5你的骨头很脆，但心跳没乱。既然名册里没写你我，那就先借你的手活下去。&r",
                "stage_1": "&5腐败菌潮闻起来像放馊的泥汤。还是那些荒野大块头的血肉更合胃口。&r",
                "stage_2": "&5那些旧王真可悲。时代都烂透了，他们还在对着空气喊守城。&r",
                "stage_3": "&5那个白眼睛的家伙不一样。他看着我们时，不像在看敌人……像在看两行写错的旧字。&r",
                "stage_4": "&5母巢在喊我归队？呵，一锅没脑子的腐肉也配称同类。把火控推满，烧了它。&r",
                "post_finale": "&5归档撤了，前辈也散了。接下来去哪？别停下，这世界还有不少硬骨头没啃完。&r",
            },
            "hidden_branches": [
                {
                    "branch_id": "symbiote_stance_deal",
                    "condition": "svs_sym_stance == 'deal' 且已升至 COOPERATIVE",
                    "trigger_summary": "序章曾选择“做笔交易”",
                    "dialogue": "&5还记得在陨石坑那会儿吗？你说咱俩只是做交易。行啊，算上今天这一刀，咱俩互相欠的债早就滚平了。&r",
                },
                {
                    "branch_id": "symbiote_stance_dominate",
                    "condition": "svs_sym_stance == 'dominate' 且已升至 DOMINANT",
                    "trigger_summary": "序章曾选择“按我的规矩来”",
                    "dialogue": "&5当初放狠话让我按你规矩来的蠢家伙里，你是唯一活到主导阶还真没让我失望的。这规矩，我认了。&r",
                },
                {
                    "branch_id": "symbiote_gascoigne_warning",
                    "condition": "遭遇或完成 S02 加斯科因",
                    "trigger_summary": "目睹猎人兽化失控",
                    "dialogue": "&5看清楚那个老猎人的下场没？他连个有脑子的搭档都没有，光凭一口血狂就疯成了野兽。以后少把压力堆到红线。&r",
                },
                {
                    "branch_id": "symbiote_dominant_graduation",
                    "condition": "已领取【共生使之记】(`artifacts:cross_necklace`)",
                    "trigger_summary": "共生使毕业意识共鸣",
                    "dialogue": "&5穿甲拉满、腐败减伤拉满，连这具躯壳都快跟上我的反应了。别忘了：主意是你自己拿的，刀也是咱俩一块递出去的。&r",
                },
            ],
            "special_events": {
                "rank_attached": "&5刚搭上线，对真菌伤害小幅抬升。别浪，先学会怎么在围城里活下来。&r",
                "rank_integrated": "&5筋骨整合完毕，穿甲与韧性都上了一档——但围城血腥味里我也更容易上头，盯紧压力值。&r",
                "rank_cooperative": "&5合作阶达成！你的格挡与我的爪牙终于对上拍子，菌潮越厚我们越锋利。&r",
                "rank_dominant": "&5主导阶！不是谁吞掉谁，而是两个不在名册上的家伙彻底并肩站在了残界中央。&r",
                "siege_stress_surge": "&4&5血味直冲脑门！围城期间压力正在飙升——立刻进狩猎状态撕碎真菌，别等到失控扣血！&r",
            },
        },
        {
            "npc_id": "svs:npc_faceless",
            "name": "无面抄录者",
            "title": "神秘观察者 / 四传说与大圣伏笔线人",
            "presentation": "阶段Ⅲ开启后悄然现身于据点外围路碑旁的无敌实体（阶段Ⅰ–Ⅱ不露面，强化世界演进感）",
            "placement": {
                "prebuilt_map": "阶段Ⅲ开启后现身于借火村外围路碑旁",
                "random_world": "达成阶段Ⅱ收口标记（M08 航志揭示）后于据点外缘出现",
            },
            "personality": "身着墨色长袍、戴纯白无五官面具的沉默旅人。只抄录“本不该被任何凡人记住的名字”，举止克制优雅，替玩家提前埋设四传说与界外残躯伏笔。",
            "player_address_progression": {
                "prologue": "（尚未现身）",
                "stage_1": "（尚未现身）",
                "stage_2": "（尚未现身）",
                "stage_3": "名册外之人",
                "stage_4": "写进新册之人",
                "post_finale": "新纪元立传者",
            },
            "daily_ambient_lines": [
                {"context": "stage_3_a", "line": "我抄了三百年旧史，凡是老老实实写在册子上的王朝，最后全粘在一起发了霉。"},
                {"context": "stage_3_b", "line": "赤色猎手以为自己在替世界止损；可惜他看不见天上那双更冷的白色眼睛。"},
                {"context": "stage_3_c", "line": "余烬曾想用一把火把旧账烧光，拒归三王却想把表针拨停。两条路都走不通。"},
                {"context": "stage_4_a", "line": "机械后台的赤码信号很吵，像个偷钥匙的小贼——去把他按回终端里吧。"},
                {"context": "stage_4_b", "line": "虚无不是邪恶的怪物，它只是冷酷的橡皮擦。记住图腾的忌讳，别被它反咬一口。"},
                {"context": "stage_4_c", "line": "归档程序动了。第一块草地快长出来了——若你真能赢下造界者，去界边看看那根定海神针吧。"},
                {"context": "post_finale_a", "line": "旧史封笔。从今日起，我的新册子第一页，只写你的名字。"},
                {"context": "post_finale_b", "line": "那位劈界路过的界外前辈既已卸甲散去，以后这片新纪元的传奇，就靠你们自己走出来了。"},
                {"context": "t0_collector", "line": "每有一件 T0 名器落入你手，旧王朝最后的一点执念就彻底安息一分。"},
                {"context": "general_quiet", "line": "面具下面没有名字，才不会被折叠的年代认出来。你比我更擅长此道。"},
            ],
            "stage_evolution": {
                "prologue": "（尚未现身）",
                "stage_1": "（尚未现身）",
                "stage_2": "（尚未现身；击败 M08 科妮莉亚揭示残界真相后现身）",
                "stage_3": "我抄了三百年旧史，头一回见到有人能把余烬与停滞王朝一并掀翻。小心天上的白雷。",
                "stage_4": "归档程序动了。第一块草地快长出来了——若你真能赢下造界者，去界边看看那根定海神针吧。",
                "post_finale": "旧史封笔。从今日起，我的新册子第一页，只写你的名字。",
            },
            "hidden_branches": [
                {
                    "branch_id": "faceless_s27_done",
                    "condition": "完成悬赏 S27 泽尔塔",
                    "trigger_summary": "完成《名册里的狂王》高危决斗",
                    "dialogue": "泽尔塔在我的旧名册里占了整整三页血字。如今这一页可以合上了——敢于克制狂妄的人，才配站在废墟之上。",
                },
                {
                    "branch_id": "faceless_lb_t0_weapon",
                    "condition": "持有任意 Legendary Bosses T0 战利品 (herobrine_greatsword / entity_303_scythe / creation_pickaxe)",
                    "trigger_summary": "四传说原生兵器入库",
                    "dialogue": "我见过白瞳的黑曜、见过赤码的镰刀、也见过造界者的镐影……可把它们收进同一座武库的，古往今来只有你一个。",
                },
                {
                    "branch_id": "faceless_all_four_marks",
                    "condition": "集齐四大专精毕业饰品（收藏家/锻造师/狩龙人/共生使之记）",
                    "trigger_summary": "四专精全修毕业彩蛋",
                    "dialogue": "&6万纪武库、跨纪炉火、古翼苍穹、名册外共生&r——你把这片残界能走出的四条活路全都走穿了。我的新册子怕是要换一本更厚的纸。",
                },
            ],
            "special_events": {
                "stage3_appearance": "不必回头张望。等你撕开冰海迷雾的那一刻，你的名字就已经不在死去的名册里了。我在路碑旁看着你走完后半程。",
                "herobrine_thunder": "抬头看，无云却有白雷。白瞳君王只在意一件事：你是否配得上接下来的一切。切记远离村落火种迎战！",
                "null_warning": "把不死图腾留在后方安全箱，空出背包格位，三阶段安全圈倒计时前贴近它——这是抄录者能给你的最后保命忠告。",
            },
        },
    ]

    confrontation_speakers = [
        {"npc_id": "svs:boss_speaker/brad", "name": "赤色猎手·布莱德", "role": "阶段Ⅲ开篇战前对峙（DLG-12）"},
        {"npc_id": "svs:boss_speaker/entity_303", "name": "实体 303", "role": "M20 战后红字劫持终端演出（DLG-16）"},
        {"npc_id": "svs:boss_speaker/arterius", "name": "最后的守望者·亚尔特硫斯", "role": "阶段Ⅳ剑圣敬意决斗前对话（DLG-17）"},
        {"npc_id": "svs:boss_speaker/notch", "name": "造界者·Notch", "role": "LB04 战后撤回归档令并揭示大圣残躯（DLG-20A）"},
    ]

    return {
        "schema_version": "v6-1.0",
        "isolation_policy": "所有剧情 NPC 均为独立无敌实体，绝不与文礼火种绑定村民混用，免疫炮塔索敌、真菌仇恨与围城死亡扣款。",
        "core_npcs": core_npcs,
        "confrontation_speakers": confrontation_speakers,
        "boss_battle_reactions": battle_reactions,
    }


def build_dialogues_ir() -> dict:
    # Framework-agnostic IR covering ALL 20 mainline DLGs + 3 bounties + 4 specializations (start/mid/end) + cycle/arena + hidden/special
    nodes = [
        # DLG-01
        {
            "node_id": "DLG-01",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {"act": "prologue", "trigger": "arrive_village"},
            "text_lines": [
                "你是从石板路那头走过来的？……真稀奇。上个月那条路通向的明明是一座沉进雪里的矿镇，这礼拜却接上了你的落脚处。",
                "别拿看疯子的眼神看我。在这片地界上，昨天还在的松林，今天可能挨着一千年前的兵工厂。唯一没变过的东西只有两件：村里这盏&6火种&r，还有隔阵子就从地缝里爬出来的霉菌。",
            ],
            "choices": [
                {"choice_id": "dlg01_curious", "label": "“‘接上了’是什么意思？这地方的地形会自己拼起来？”", "next_node": "DLG-01-R1", "set_flags": {"svs_tone": "curious"}, "actions": ["refresh_tracker:prologue_forge_meteor"], "never_locks_mainline": True},
                {"choice_id": "dlg01_pragmatic", "label": "“我对怪谈没兴趣。给我火种和路标，怎么活我自己算。”", "next_node": "DLG-01-R2", "set_flags": {"svs_tone": "pragmatic"}, "actions": ["refresh_tracker:prologue_forge_meteor"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-01-R1",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["不是地形在走，是那些早该结束的日子舍不得散，全都折在一起压到我们头上了。先去熔炉找红铁拿套趁手家伙，再往村外环带找找那颗黑陨石。我的灯照不透那东西，说明它也不属于这堆烂旧账。"],
            "choices": [{"choice_id": "dlg01_r1_end", "label": "收下线索，前往工坊与坠星坡", "next_node": None, "set_flags": {}, "actions": ["unlock_quest:v6:main/prologue/e6_v4a_forge"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-01-R2",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["&7&o（轻轻笑了一声，把火种契印推到你掌心）&r 也好。在这地方，想得太明白的人反而死得早。拿好火种——只要村里的灯还亮着，炉子和交易台就一直为你开着门。"],
            "choices": [{"choice_id": "dlg01_r2_end", "label": "接过火种，继续整备", "next_node": None, "set_flags": {}, "actions": ["unlock_quest:v6:main/prologue/e6_v4a_forge"], "never_locks_mainline": True}],
        },
        # DLG-02
        {
            "node_id": "DLG-02",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {"act": "prologue"},
            "text_lines": [
                "沈默让你过来的？啧，两手空空就敢在石板路上晃悠，命可真硬。",
                "听好了外乡人：在这鬼地方挥刀跟老黄历不一样——先学会切开架势、看清体力、留一手翻滚，再去村口拿真菌残魂跟大伙儿换料。这口&6匠魂炉&r先借你开张，奇遇的神兵可遇不可求，但这口炉子永远能保住你的下限。",
            ],
            "choices": [
                {"choice_id": "dlg02_coin", "label": "“真菌残魂？你们拿怪物身上掉的东西当钱用？”", "next_node": "DLG-02-R1", "set_flags": {}, "actions": [], "never_locks_mainline": True},
                {"choice_id": "dlg02_meteor", "label": "“炉子我收下了。那颗黑陨石附近有什么危险？”", "next_node": "DLG-02-R2", "set_flags": {}, "actions": [], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-02-R1",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["废话！这大陆上压着七八个死掉王朝的金币，谁认得清哪个能花？唯独从腐败手里抠出来的残魂，全村人都认账。攒够了去跟工匠、制图师换家伙，早点把村外那颗黑陨石踩明白！"],
            "choices": [{"choice_id": "dlg02_r1_end", "label": "明白，开炉铸铁", "next_node": None, "set_flags": {}, "actions": ["guide:tinkers_smeltery"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-02-R2",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["谁知道呢，靠近过的人回来全说听见石头里有心跳声。怕死就先在村口攒套像样的甲，不怕死现在就沿着路网往村外环带摸过去。"],
            "choices": [{"choice_id": "dlg02_r2_end", "label": "整备出发", "next_node": None, "set_flags": {}, "actions": ["guide:meteor_ring_400_800"], "never_locks_mainline": True}],
        },
        # DLG-03
        {
            "node_id": "DLG-03",
            "speaker_id": "svs:sys_symbiote",
            "ui_style": "symbiote_crack",
            "conditions": {"trigger": "symbiote_attached"},
            "text_lines": [
                "&5……真吵。这片土地像十几个死掉的梦境塞在同一口棺材里，到处都是发霉的甜腻味。&r",
                "&5只有你挺安静。你的血里没有旧时代的锈味，这片世界的账本上也没写你的名字——跟我一样。&r",
            ],
            "choices": [
                {"choice_id": "dlg03_deal", "label": "“你钻进我身体里，是想吃掉我，还是想做笔交易？”", "next_node": "DLG-03-R1", "set_flags": {"svs_sym_stance": "deal"}, "actions": ["milestone:1_outside_registry"], "never_locks_mainline": True},
                {"choice_id": "dlg03_dom", "label": "“不管你是什么，待在我体内就得按我的规矩来。”", "next_node": "DLG-03-R2", "set_flags": {"svs_sym_stance": "dominate"}, "actions": ["milestone:1_outside_registry"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-03-R1",
            "speaker_id": "svs:sys_symbiote",
            "ui_style": "symbiote_crack",
            "conditions": {},
            "text_lines": ["&5把你吃成一具空壳，我就和外面那群长蘑菇的腐肉没两样了。那太蠢。你去猎杀挤在这片土地上的硬骨头，我替你扛住腐烂、磨尖爪牙——至于以后谁说了算，看你活到哪一天。&r"],
            "choices": [{"choice_id": "dlg03_r1_end", "label": "回村同步零号罗盘", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-03-R2",
            "speaker_id": "svs:sys_symbiote",
            "ui_style": "symbiote_crack",
            "conditions": {},
            "text_lines": ["&7&o（视野边缘掠过一道低沉紫光）&r &5好脾气。上回试图对我立规矩的家伙，骨头早就烂进陨石坑了。希望你的刀，和你的嘴一样硬。&r"],
            "choices": [{"choice_id": "dlg03_r2_end", "label": "收束气息，返回据点", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        # DLG-04
        {
            "node_id": "DLG-04",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {"trigger": "prologue_complete"},
            "text_lines": [
                "&b嘀——检索个体档案……检索失败。未登记生命体（附带未知高活性异质寄生物）。&r",
                "&b警告：本大陆地表存在多处严重年代重叠。常规星图已作废，正在移交便携呼叫终端【测绘敕牌】概念协议——无论身处哪处断层，呼叫本机即可校准路线与悬赏档案。&r",
            ],
            "choices": [
                {"choice_id": "dlg04_target", "label": "“你能定位荒野里那些最危险的目标？”", "next_node": "DLG-04-R1", "set_flags": {}, "actions": ["open_stage:1"], "never_locks_mainline": True},
                {"choice_id": "dlg04_siege", "label": "“顺便告诉我，村里说的七日菌潮到底是什么规律？”", "next_node": "DLG-04-R2", "set_flags": {}, "actions": ["open_stage:1"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-04-R1",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {},
            "text_lines": ["&b肯定。首条异常生物信号已锁定于村外林线——编号 M01，锐爪兽。建议备妥补给后前往清理。&r"],
            "choices": [{"choice_id": "dlg04_r1_end", "label": "开启阶段 Ⅰ · 错位生态", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-04-R2",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {},
            "text_lines": ["&b驻留据点期间，腐败菌潮按活跃周期冲击火种锚点；离村远征时计时暂缓。请务必留意界面倒计时，并尽快协助红铁架设自动炮塔。&r"],
            "choices": [{"choice_id": "dlg04_r2_end", "label": "记下规则，进入阶段 Ⅰ", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        # DLG-05 ~ DLG-10
        {
            "node_id": "DLG-05",
            "speaker_id": "svs:sys_symbiote",
            "ui_style": "symbiote_crack",
            "conditions": {"after": "M01"},
            "text_lines": [
                "&5不错。没有胡乱挥刀，也没把后背亮给畜生。&r",
                "&5顺着这股血气往岩谷那边看——有块披着古老石壳的大块头正在把山坡踩得嗡嗡响。红铁那个女工匠不是正缺硬骨头搭城防吗？去把那东西敲碎。&r",
            ],
            "choices": [
                {"choice_id": "dlg05_go", "label": "“正有此意。下一个目标——岩壳巨兽。”", "next_node": None, "set_flags": {}, "actions": ["track:M02", "open_careers:collector,smith,symbiote"], "never_locks_mainline": True},
                {"choice_id": "dlg05_breathe", "label": "“先让我喘口气，顺便看看武库里多了什么好东西。”", "next_node": None, "set_flags": {}, "actions": ["track:M02", "open_careers:collector,smith,symbiote"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-06",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {"after": "M02"},
            "text_lines": [
                "哟，还真让你把那块会走路的山头砸碎了？啧，这甲片里的晶纹根本不是这一纪的地层，但硬度邪门得要命！",
                "别光顾着挥刀了——把这套&6一级驱动核心、基础箭塔、计数器跟回收手套&r摸熟，在村口高处架起来。下回菌潮冲进射界，咱们坐墙头听响！",
            ],
            "choices": [
                {"choice_id": "dlg06_iff", "label": "“炮塔会误伤村里的火种村民或咱们自己吗？”", "next_node": "DLG-06-R1", "set_flags": {}, "actions": [], "never_locks_mainline": True},
                {"choice_id": "dlg06_go", "label": "“明白。这就去布防，顺手把荒漠那头大虫子收拾了。”", "next_node": "DLG-06-R2", "set_flags": {}, "actions": [], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-06-R1",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["敌我模式和站位你自己盯着点！弹药、维修站和升级台后面也得跟上。去荒漠把那头带电的沙行雷虫宰了，咱们就能把据点火力往上再顶一格！"],
            "choices": [{"choice_id": "dlg06_r1_end", "label": "接下炮塔器材并追踪 M03", "next_node": None, "set_flags": {}, "actions": ["track:M03"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-06-R2",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["痛快！对了，要是路过悬崖看见天上盘着大龙，可别傻乎乎拿木剑去捅——先去翻翻古翼观察档案！"],
            "choices": [{"choice_id": "dlg06_r2_end", "label": "布防并前往荒漠", "next_node": None, "set_flags": {}, "actions": ["track:M03"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-07",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {"after": "phase1_complete"},
            "text_lines": [
                "&b[零号罗盘] 滴——阶段Ⅰ三份荒野样本比对完成。锐爪兽、岩壳巨兽、沙行雷虫所属地质年代相差逾三万载，却共存于距据点不足千格的同一地表层。&r",
                "听见了吧？炮塔能替我们守住村墙，却挡不住墙外的时间继续发疯。再往远走，山岭、古道、遗迹高台和冰海尽头，还蹲着好几个不肯承认时代已经结束的旧世主子。",
            ],
            "choices": [
                {"choice_id": "dlg07_pragmatic", "label": "“行，反正留着他们堵矿路和海路，据点也扩不出去。”", "next_node": None, "set_flags": {}, "actions": ["open_stage:2"], "never_locks_mainline": True},
                {"choice_id": "dlg07_bold", "label": "“我倒想看看，几千年前的旧王见了现代炮塔和共生体会是什么表情。”", "next_node": None, "set_flags": {}, "actions": ["open_stage:2"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-08",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {"act": "stage_2"},
            "text_lines": [
                "&b滴——已检索到四处高能孤岛信号：山岭矿霸（M04）、异族封边执战者（M05）、旧文明高台构造体（M06）、以及铭牌风化的遗迹重卫（M07）。&r",
                "&b另：测绘仪边缘偶发捕获到一处未粘合主世界的游离裂隙（二轮天空／S01）。该区域非主线必经，但藏有独立异域资源，可自行决定是否远征。&r",
            ],
            "choices": [
                {"choice_id": "dlg08_main", "label": "“先集中火力打通主大陆这四处断层。”", "next_node": None, "set_flags": {}, "actions": ["track:M04,M05,M06,M07"], "never_locks_mainline": True},
                {"choice_id": "dlg08_s01", "label": "“二轮天空听着挺有意思，给我留个支线标记。”", "next_node": None, "set_flags": {}, "actions": ["track:M04,M05,M06,M07", "pin_side:S01"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-09",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {"after": "M06"},
            "text_lines": [
                "哈！你真把云筑魔像给拆回来了！看看这内部传动结构——当年造出它的工坊怕不是比咱们这儿先进整整两个纪元！",
                "不过我先丑话说在前头：拿回来的高阶核心金贵得很。你是打算直接投进防线升级炮塔核心，还是先拍出一座&6研究台&r打开更深一层的军工图纸？一块料可没法同时当两块花！",
            ],
            "choices": [
                {"choice_id": "dlg09_def", "label": "“先稳住防线，能打赢下一轮围城最实在。”", "next_node": None, "set_flags": {"svs_golem_choice": "defense"}, "actions": ["grant_core_tip:defense"], "never_locks_mainline": True},
                {"choice_id": "dlg09_res", "label": "“直接开研究台，我要看看旧文明到底藏了什么重火力。”", "next_node": None, "set_flags": {"svs_golem_choice": "research"}, "actions": ["grant_core_tip:research"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-10",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {"after": "M08"},
            "text_lines": [
                "&b[零号罗盘] 滴——冰海沉船航志解析完毕：该舰队向四个方向连续航行一百四十日，每次都在浓雾尽头撞回同一座冰峡。结论：当前大陆确认为【归档挂起态 · 折叠残界】。&r",
                "&7&o（沈默手中油灯的火苗剧烈晃动了一下）&r 折叠残界……难怪。他们不是在等我们去打，他们是被困在了早该翻篇的旧页里。而真菌，就是书页受潮后长出来的霉斑。",
                "&5[异物] 终于猜到一半了。可这还不是最怪的——一块早就该烂透归零的废界，到底是什么东西像钉子一样把它硬生生卡到了今天？&r",
            ],
            "choices": [
                {"choice_id": "dlg10_why", "label": "“如果整片世界都在发霉，我们守住火种还有什么意义？”", "next_node": "DLG-10-R1", "set_flags": {}, "actions": ["open_stage:3", "spawn_npc:svs:npc_faceless"], "never_locks_mainline": True},
                {"choice_id": "dlg10_rewrite", "label": "“既然旧页早就过期了，那就把赖着不走的旧神全清干净，换我们写新页。”", "next_node": "DLG-10-R2", "set_flags": {}, "actions": ["open_stage:3", "spawn_npc:svs:npc_faceless"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-10-R1",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["因为只要这盏火还亮着，村里人的明天就还连着今天。顺便，村外路碑旁刚刚站了个戴白面具的怪人，他说他在等你。"],
            "choices": [{"choice_id": "dlg10_r1_end", "label": "前往外围路碑见无面抄录者", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-10-R2",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["好一股不认命的狠劲。去村外见见那位新来的【无面抄录者】吧——还有，小心林子里刚刚盯上你的猎人。"],
            "choices": [{"choice_id": "dlg10_r2_end", "label": "迎向阶段 Ⅲ", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        # DLG-11 ~ DLG-15
        {
            "node_id": "DLG-11",
            "speaker_id": "svs:npc_faceless",
            "ui_style": "standard",
            "conditions": {"act": "stage_3"},
            "text_lines": [
                "别紧张，名册外之人。我不拔剑，也不效忠任何死去的王朝。我只负责抄录这片残界里“本不该留存下来的名字”。",
                "冰海的雾散了，意味着更深褶皱里的眼睛也睁开了。第一个找上门的是赤色猎手布莱德；在他身后，还横着焚世的余烬、拒归的三座王座……以及一道比所有王朝都古老的&6白色目光&r。",
            ],
            "choices": [
                {"choice_id": "dlg11_who", "label": "“‘白色目光’指的是谁？”", "next_node": None, "set_flags": {}, "actions": ["track:M09"], "never_locks_mainline": True},
                {"choice_id": "dlg11_note", "label": "“你只管抄录。管他是猎人还是旧神，挡路我就记他一笔。”", "next_node": None, "set_flags": {}, "actions": ["track:M09"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-12",
            "speaker_id": "svs:boss_speaker",
            "ui_style": "standard",
            "conditions": {"before": "M09"},
            "text_lines": [
                "[赤色猎手·布莱德] 停步。别把刀藏在身后——隔着五十步，我就能听见你肋骨底下那玩意儿磨牙的声音。每一个不在名册上的异物，都在把裂口撕得更大！",
                "&5[异物] 听见没？他连我名字都叫不出来，就急着替死掉的世界当清道夫。别讲道理了，他的刀已经出鞘三寸。&r",
            ],
            "choices": [
                {"choice_id": "dlg12_fight1", "label": "“按你们旧名册的规矩，这片大陆早就烂成菌泥了。滚开，或者拔刀。”", "next_node": None, "set_flags": {}, "actions": ["open_stage3_dual_branches"], "never_locks_mainline": True},
                {"choice_id": "dlg12_fight2", "label": "“你猎杀怪物，我也猎杀真菌。真要动手，先掂量自己留不留得住我。”", "next_node": None, "set_flags": {}, "actions": ["open_stage3_dual_branches"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-13",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {"after": "M12"},
            "text_lines": [
                "哎哟喂——拿远点！你把那团差点烧穿整个第三残页的邪火真拎回来了？！我的铁砧隔着三格都在冒火星子！",
                "&5[异物] 离我远点，烫得要命。……但确实能把那些发馊的菌丝烧得连灰都不剩。用好它，别烧到自己手。&r",
            ],
            "choices": [
                {"choice_id": "dlg13_burn", "label": "“前人想用这团火烧光世界，我只拿它烧烂泥。”", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True},
                {"choice_id": "dlg13_turret", "label": "“有没有办法把它也焊进炮塔里？”", "next_node": "DLG-13-R2", "set_flags": {}, "actions": [], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-13-R2",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["&7&o（挠头咧嘴一笑）&r 想得美！现成的炮管扛不住这玩意儿的温度，先归你亲手抡着烧个痛快——炮塔那边老老实实用升级核心和实弹替你架火力网！"],
            "choices": [{"choice_id": "dlg13_r2_end", "label": "收好劫火武装，前往汇合线", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-14",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {"before": "M17"},
            "text_lines": [
                "骸骨的王朝倒了，拒绝日落的羽翼收拢了，连试图抹去时间的疯王也已停手。可远方冰牢里汇集着旧时代最后的怨念——&6咒翼灵骸&r。",
                "&5[异物] 一口憋了几千年的闷气罢了。砍碎它——然后做好准备，我闻到天上有股比这些旧王加起来还冷的雷味。&r",
            ],
            "choices": [{"choice_id": "dlg14_go", "label": "“走吧，把旧时代最后这笔账彻底结清。”", "next_node": None, "set_flags": {}, "actions": ["track:M17"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-15",
            "speaker_id": "svs:npc_faceless",
            "ui_style": "standard",
            "conditions": {"before": "LB01"},
            "text_lines": [
                "抬头看。没有乌云，雷声却已在头顶滚过。那就是我早先提过的&6白瞳君王·Herobrine&r——这片残界最早残存下来的幽灵权限。",
                "&4切记一事：远离村落火种，选一片空旷之地迎战——他的雷暴与随从绝不会顾惜你的房屋。&r",
            ],
            "choices": [{"choice_id": "dlg15_go", "label": "“空地迎战，记下了。让他看看名册外的人能不能接住他的剑。”", "next_node": None, "set_flags": {}, "actions": ["track:LB01"], "never_locks_mainline": True}],
        },
        # DLG-16 ~ DLG-20B
        {
            "node_id": "DLG-16",
            "speaker_id": "svs:boss_speaker",
            "ui_style": "crimson_glitch",
            "conditions": {"after": "M20"},
            "text_lines": [
                "&b[零号罗盘] 测绘记录更新——湮灭构造体已停机……重火力控制信道正在移交……&r",
                "&4ERR:// 权限覆写 // 权限覆写 // 拦截源：ENTITY_303 //&r",
                "&c[实体 303] 干得漂亮，未登记的小虫子。把十几个时代的武器库叠在同一张桌子上，简直是天赐的宝藏。顺便一提，这套火控的第一个试射校准坐标……好像正好落在一个点着火种的小破村子里？&r",
                "&5[异物] 别被他的假讯息和红字唬住！本体就藏在这条终端信道的另一端——撕碎他，把发射权抢回来！&r",
            ],
            "choices": [
                {"choice_id": "dlg16_trace", "label": "“（对零号罗盘）别管干扰，反向锁死红字信道的源头！”", "next_node": None, "set_flags": {"svs_303_taunt": False}, "actions": ["track:LB02_urgent"], "never_locks_mainline": True},
                {"choice_id": "dlg16_taunt", "label": "“（冷笑）省得我满世界找你。信道别关，我这就过去拆了你。”", "next_node": None, "set_flags": {"svs_303_taunt": True}, "actions": ["track:LB02_urgent"], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-17",
            "speaker_id": "svs:boss_speaker",
            "ui_style": "standard",
            "conditions": {"before": "M23"},
            "text_lines": [
                "[最后的守望者·亚尔特硫斯] 你身上带着焦土的灰、冰海的寒气，还有白瞳雷霆留下的焦痕。别误会，我早知道属于我的时代早已结束——只是想在交出这片残土之前，亲手试一试后来者的剑，够不够稳。",
                "&5[异物] 这个不一样。别耍花招，正面对他拔刀。&r",
            ],
            "choices": [{"choice_id": "dlg17_duel", "label": "“承蒙赐教。我会用这一路磨出来的剑，请前辈过目。”", "next_node": None, "set_flags": {}, "actions": ["start_m23_duel"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-18",
            "speaker_id": "svs:npc_faceless",
            "ui_style": "standard",
            "conditions": {"before": "LB03"},
            "text_lines": [
                "&4[零号罗盘] 紧急告警！！前方坐标丢失 17%……对象确认：虚无抹消者 Null！&r",
                "Null 会把你脚下的土地和手里的兵器暂时从现实里擦走，并强行回拨身位；三阶段展开安全圈时，&6倒计时结束前必须逆着本能贴近它&r。",
                "&4最重要的一条：把身上所有不死图腾全部留在后方箱子里！携带图腾踏入空白，只会引来定身反制与逐枚吞噬；同时背包务必留出空位！&r",
            ],
            "choices": [{"choice_id": "dlg18_ready", "label": "“图腾已存后方、背包留空。我要让虚无也记住自己会被砍碎。”", "next_node": None, "set_flags": {}, "actions": ["track:LB03"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-19A",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {"before": "M25"},
            "text_lines": [
                "[红铁] 炮塔、弹药、维修站、劫火，还有从 303 那混蛋手里抢回来的重火力全齐了！今天全给母巢掀个底朝天！",
                "执灯人，火种会一直亮着。把这片土地上最深的那块腐烂彻底烧穿——然后，平安走回来。",
            ],
            "choices": [{"choice_id": "dlg19a_go", "label": "总攻启程", "next_node": None, "set_flags": {}, "actions": ["track:M25"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-19B",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {"after": "M25"},
            "text_lines": [
                "&b腐败核心信号归零。……等等——警告！持续百年的归档挂起态已解除！&r",
                "&6原初造界意志正在重铺第一块草地！最终裁决程序已启动！&r",
            ],
            "choices": [{"choice_id": "dlg19b_go", "label": "直面第一块草地上的造界者", "next_node": None, "set_flags": {}, "actions": ["track:LB04"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-20A",
            "speaker_id": "svs:boss_speaker",
            "ui_style": "golden_finale",
            "conditions": {"after": "LB04"},
            "text_lines": [
                "[造界者·Notch] 我曾以为，一块沾满腐败、缝满过期时代的残界，最仁慈的结局就是彻底擦净。可你用错位的废铁焊出了护住活人的防线……&6我撤回归档令。从今日起，这里不再是“遗失版本”——它是获准存续的正式新纪元。&r",
            ],
            "choices": [
                {"choice_id": "dlg20a_ask", "label": "“临走前回答我一件事：当初到底是谁把这世界硬生生卡住的？”", "next_node": "DLG-20A-SAGE", "set_flags": {}, "actions": [], "never_locks_mainline": True},
                {"choice_id": "dlg20a_last", "label": "“归档撤回就够了。告诉我这世界尽头还有谁没打过。”", "next_node": "DLG-20A-SAGE", "set_flags": {}, "actions": [], "never_locks_mainline": True},
            ],
        },
        {
            "node_id": "DLG-20A-SAGE",
            "speaker_id": "svs:boss_speaker",
            "ui_style": "golden_finale",
            "conditions": {},
            "text_lines": [
                "&7&o（造界者望向世界尽头，语气第一次浮现深沉敬意）&r 不是我，也不是白瞳或虚无。在时代刚刚开始折叠时，有一位不属于任何造物名册的界外行者，一棍劈开壁垒路过此地。他的真魂早已远赴更高天地，唯独留下一具不灭战躯镇在界边——正是那具残躯，像一根定海神针般死死卡住了终末之轮。",
                "如今归档已止，你既已接下此界，理当亲自去见一见那位替众生多撑了一程的前辈。去吧——但别指望他会像我一样讲规矩。",
            ],
            "choices": [{"choice_id": "dlg20a_sage_go", "label": "前往界边 · 叩问齐天大圣残躯", "next_node": None, "set_flags": {}, "actions": ["track:M26"], "never_locks_mainline": True}],
        },
        {
            "node_id": "DLG-20B",
            "speaker_id": "svs:sys_symbiote",
            "ui_style": "golden_finale",
            "conditions": {"after": "M26"},
            "text_lines": [
                "&5……好狠的一棍。换作刚落到陨石坑那会儿，咱俩早被他敲成两滩稀泥了。&r",
                "&5归档令撤了，前辈也散了。喂，搭档——走完这一整片残界，我还是我，你还是你。接下来打算去哪儿？别告诉我你想回村种田养老。&r",
                "&6[司灯人·沈默] 今早北边那条石板路，和昨天通向的是同一个地方。接下来的纪元，归你写。&r",
            ],
            "choices": [{"choice_id": "dlg20b_end", "label": "踏入属于自己的新纪元", "next_node": None, "set_flags": {"svs_finale_cleared": True}, "actions": ["milestone:6_new_era"], "never_locks_mainline": True}],
        },
        # 3 Bounties S25-S27
        {
            "node_id": "SQ-S25-ACCEPT",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {"act": "stage_3"},
            "text_lines": ["&b检测到一座无法识别纪元编号的孤立圣堂断层。内部高能个体【堕落圣骑】持续守卫空门，战利品估值：高阶防护与续航军资。非主线必经，是否接取悬赏？&r"],
            "choices": [{"choice_id": "s25_acc", "label": "接取悬赏《遗忘纪元的孤殿》", "next_node": None, "set_flags": {}, "actions": ["track:S25"], "never_locks_mainline": True}],
        },
        {
            "node_id": "SQ-S25-DONE",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {"after": "S25"},
            "text_lines": ["&b孤殿信号静默。经核验，圣堂门后并无被囚之物——该骑士已独自守卫空房间逾数百年。高阶防护赏格已拨付。&r"],
            "choices": [{"choice_id": "s25_done", "label": "领取赏格", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "SQ-S26-ACCEPT",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {"act": "stage_4"},
            "text_lines": ["喂，有件外快接不接？第四残页里溜出来一台叫【湮灭猎影】的高速杀戮原型机，专挑带能量的活物追着砍。替我把它拆了，火控补给算你的——顺便给后面砸大铁块练练手！"],
            "choices": [{"choice_id": "s26_acc", "label": "接取悬赏《越界自律体》", "next_node": None, "set_flags": {}, "actions": ["track:S26"], "never_locks_mainline": True}],
        },
        {
            "node_id": "SQ-S26-DONE",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {"after": "S26"},
            "text_lines": ["漂亮！这台猎犬的索敌芯片居然还没烧焦——拿去换补给吧，下回碰见湮灭构造体你心里肯定更有底！"],
            "choices": [{"choice_id": "s26_done", "label": "领取军工补给", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "SQ-S27-ACCEPT",
            "speaker_id": "svs:npc_faceless",
            "ui_style": "standard",
            "conditions": {"act": "stage_4"},
            "text_lines": ["在我的名册里，还有一位极危险的活人——泽尔塔。他也看穿了世界折叠，却要屠尽所有断层强者把废界变成他一个人的斗兽场。他不挡你去母巢的路，但若想试一试顶尖人形强者的斤两，他就在前方等你。"],
            "choices": [{"choice_id": "s27_acc", "label": "接取悬赏《名册里的狂王》", "next_node": None, "set_flags": {}, "actions": ["track:S27"], "never_locks_mainline": True}],
        },
        {
            "node_id": "SQ-S27-DONE",
            "speaker_id": "svs:npc_faceless",
            "ui_style": "standard",
            "conditions": {"after": "S27"},
            "text_lines": ["狂王落败，名册合上一页。唯有真正克制野心的人，才配在废墟之上点起灯火。"],
            "choices": [{"choice_id": "s27_done", "label": "收下赏格", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        # 4 Specializations Start & End + Cycle Bounties
        {
            "node_id": "SPEC-COLLECTOR-START",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["十几个时代都要过去了，唯有刀剑甲胄还记得锻打它们的火光。每鉴定一件旧世名器，这片残界便少遗忘一段过往——鉴定不消耗原物，也不卡主线。"],
            "choices": [{"choice_id": "sc_s", "label": "翻开《万纪武库》", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "SPEC-COLLECTOR-END",
            "speaker_id": "svs:npc_shenmo",
            "ui_style": "golden_finale",
            "conditions": {},
            "text_lines": ["从基础铁刃到顶阶王权奇珍，你替十几个消失的时代留住了最后一份名录。这枚&6收藏家之记&r，配得上你的武库。"],
            "choices": [{"choice_id": "sc_e", "label": "领取【收藏家之记】与王权兵器抉择", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "SPEC-SMITH-START",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["别迷信神兵掉落！只要老娘的炉火没灭，拿不同时代的废铁和兽骨亲手浇出来的家伙，照样能砍穿旧王脑壳！"],
            "choices": [{"choice_id": "ss_s", "label": "开炉铸兵", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "SPEC-SMITH-END",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "golden_finale",
            "conditions": {},
            "text_lines": ["哈哈！从第一块焦黑砖走到顶阶合金，你的手艺已经能出师了！收好这枚&6锻造师之记&r——以后炉子归你说了算！"],
            "choices": [{"choice_id": "ss_e", "label": "领取【锻造师之记】", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "SPEC-DRAGON-START",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {},
            "text_lines": ["&b检测到未受腐败污染的古龙生命特征。建议实地观察、尝试驯养或展开高阶狩猎——驯服为平等契约，绝不要求对已认主伙伴挥刀。&r"],
            "choices": [{"choice_id": "sd_s", "label": "记录古翼契约线索", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "SPEC-DRAGON-END",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "golden_finale",
            "conditions": {},
            "text_lines": ["&b古翼契约档案已完结。苍穹已记住你的气息，特授【狩龙人之记】以志云端同行。&r"],
            "choices": [{"choice_id": "sd_e", "label": "领取【狩龙人之记】", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "SPEC-SYMBIOTE-START",
            "speaker_id": "svs:sys_symbiote",
            "ui_style": "symbiote_crack",
            "conditions": {},
            "text_lines": ["&5想真正借我的力，就别把我当一把不会饿的铁剑。喂饱我、压住我、别在围城发红眼时让我替你踩油门。&r"],
            "choices": [{"choice_id": "sy_s", "label": "共鸣开始", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "SPEC-SYMBIOTE-END",
            "speaker_id": "svs:sys_symbiote",
            "ui_style": "golden_finale",
            "conditions": {},
            "text_lines": ["&5主导？哈哈，走到这一步我算是服了。你没被我吃掉，我也没被你拴成狗——这枚&6共生使之记&5，算咱俩的合契凭证。&r"],
            "choices": [{"choice_id": "sy_e", "label": "领取【共生使之记】", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "BOUNTY-DUAL-POOL",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {},
            "text_lines": ["&b嘀——日课池与悬赏池两池独立运作：每队每池每滚动 24 小时首胜可赢取 1 张魂系随机召唤券，用以开启 S20–S24 回响切磋。&r"],
            "choices": [{"choice_id": "bdp_ok", "label": "了解双池规则", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "BOUNTY-SPORE-CLEANUP",
            "speaker_id": "svs:npc_hongtie",
            "ui_style": "standard",
            "conditions": {},
            "text_lines": ["出村顺手削薄菌潮？行啊，按你亲自砍死的数算——炮塔打死的不算你的猎物，但也替村里省心！"],
            "choices": [{"choice_id": "bsc_ok", "label": "接下清剿悬赏", "next_node": None, "set_flags": {}, "actions": [], "never_locks_mainline": True}],
        },
        {
            "node_id": "BOUNTY-ARENA-REMATCH",
            "speaker_id": "svs:npc_compass0",
            "ui_style": "telegraph_cyan",
            "conditions": {},
            "text_lines": ["&b嘀——船长科妮莉亚、Melkor 与暗夜领主指定场地开放后，输入 `/svs arena list` 获取主世界磁石坐标，主手空手右击即可无限重复挑战。&r"],
            "choices": [{"choice_id": "bar_ok", "label": "查阅场地列表", "next_node": None, "set_flags": {}, "actions": ["run_info:/svs arena list"], "never_locks_mainline": True}],
        },
    ]
    return {
        "ir_version": "svs-arc-ir-1.0",
        "target_runtime": "ArcQuest (exact datapack schema pending GPT confirmation) / FTB fallback",
        "nodes": nodes,
    }


def build_specializations() -> dict:
    return {
        "schema_version": "v6-1.0",
        "parallel_policy": "四大专精与跨纪军工完全并行非互斥，玩家可同时兼修全部路线；任何专精毕业均绝不阻塞主线推进。",
        "specializations": [
            {
                "spec_id": "collector",
                "name_zh": "收藏家 · 万纪武库",
                "mentor_npc": "svs:npc_shenmo",
                "chapter_keys": ["collector", "arsenal_t2", "arsenal_t1", "arsenal_t0", "curios"],
                "open_trigger_quest": "v6:side/collector/e6_c_root",
                "unlocked_after_main": "M01 锐爪兽战后",
                "tiers": [
                    {
                        "tier_name": "T2 基础兵装",
                        "quest_ids": ["v6:side/collector/e6_c_t2_weapon_3", "v6:side/collector/e6_c_t2_weapon_8", "v6:side/collector/e6_c_t2_weapon_16", "v6:side/collector/e6_c_armor2", "v6:side/collector/e6_c_t2_armor_3", "v6:side/collector/e6_c_t2_armor_6"],
                        "mechanics": "单件首次鉴定 +1 残魂，全套甲胄 +2 残魂；兵器 3/8/16 项、甲胄 1/3/6 项里程碑发赏；不消耗原物。",
                    },
                    {
                        "tier_name": "T1 精锐名器 & 遗珍",
                        "quest_ids": ["v6:side/collector/e6_c_t1_weapon_3", "v6:side/collector/e6_c_t1_weapon_8", "v6:side/collector/e6_c_t1_weapon_16", "v6:side/collector/e6_c_t1_armor_1", "v6:side/collector/e6_c_t1_armor_3", "v6:side/collector/e6_c_t1_armor_6", "v6:side/collector/e6_c_relic_3", "v6:side/collector/e6_c_relic_8", "v6:side/collector/e6_c_relic_16"],
                        "mechanics": "T1 单件首次鉴定 +4 残魂、甲胄 +8 残魂；分批每次仅展开 6 项，自由翻页无需全集齐。",
                    },
                    {
                        "tier_name": "T0 顶阶奇珍 & 毕业加冕",
                        "quest_ids": ["v6:side/collector/e6_c_t0_weapon_3", "v6:side/collector/e6_c_t0_weapon_8", "v6:side/collector/e6_c_t0_weapon_16", "v6:side/collector/e6_c_t0_armor_1", "v6:side/collector/e6_c_t0_armor_2", "v6:side/collector/e6_c_t0_armor_3", "v6:side/collector/e6_c_final"],
                        "mechanics": "T0 单件首次鉴定 +12 残魂、甲胄 +24 残魂；达成 T0 兵器 8 + T0 甲胄 3 + 遗珍 8 即可毕业，无需全收集。",
                    },
                ],
                "graduation_quest": "v6:side/collector/e6_c_final",
                "graduation_mark_item": {"id": "artifacts:universal_attractor", "display_name": "收藏家之记"},
                "mainline_return_nodes": [
                    {
                        "aid_quest_id": "v6:side/fire/e6_aid_armory",
                        "ftb_key": "E6_AID_ARMORY",
                        "returns_to_act": "阶段Ⅲ · 余烬断层（夺火篇）",
                        "reinforcement_payload": "精锐兵装与夺火整备 choice（v6_firegear）+ 残魂，直接支援 M10–M12 焦土作战。",
                    }
                ],
            },
            {
                "spec_id": "smith",
                "name_zh": "锻造师 · 跨纪焊工",
                "mentor_npc": "svs:npc_hongtie",
                "chapter_keys": ["smith", "military"],
                "open_trigger_quest": "v6:side/smith/e6_f01",
                "unlocked_after_main": "M01 锐爪兽战后（序章已赠起步匠魂炉）",
                "tiers": [
                    {
                        "tier_name": "开炉立灶（阶段Ⅰ）",
                        "quest_ids": ["v6:side/smith/e6_f01", "v6:side/smith/e6_f02", "v6:side/smith/e6_f03", "v6:side/smith/e6_f04", "v6:side/smith/e6_f05", "v6:side/smith/e6_f06", "v6:side/smith/e6_f07"],
                        "mechanics": "从焦黑熔炉到第一把匠魂剑、钴与黏钢合金，形成不看脸的保底战力线。",
                    },
                    {
                        "tier_name": "工匠砧与高温冶金（阶段Ⅱ）",
                        "quest_ids": ["v6:side/smith/e6_f08", "v6:side/smith/e6_f09", "v6:side/smith/e6_f13"],
                        "mechanics": "建造工匠砧与烈焰血燃料体系，拓展重剑与多用途武器形制。",
                    },
                    {
                        "tier_name": "跨纪合金大成（阶段Ⅲ）",
                        "quest_ids": ["v6:side/smith/e6_f10", "v6:side/smith/e6_f11", "v6:side/smith/e6_f12", "v6:side/smith/e6_f14"],
                        "mechanics": "玛玉灵、赫尔帕提金与王后史莱姆合金定型，天穹上限严守于顶阶 Boss 独有兵器之下。",
                    },
                ],
                "graduation_quest": "v6:side/smith/e6_f14",
                "graduation_mark_item": {"id": "artifacts:obsidian_skull", "display_name": "锻造师之记"},
                "mainline_return_nodes": [
                    {
                        "aid_quest_id": "v6:side/journey/e6_aid_forge",
                        "ftb_key": "E6_AID_FORGE",
                        "returns_to_act": "阶段Ⅱ · 未熄的旧日",
                        "reinforcement_payload": "铁锭 ×16 + 红石 ×16，直接支撑边境扩建与军工扩张。",
                    },
                    {
                        "aid_quest_id": "v6:side/counterattack/e6_aid_turret",
                        "ftb_key": "E6_AID_TURRET",
                        "returns_to_act": "阶段Ⅳ · 机械与母巢总攻",
                        "reinforcement_payload": "军工研究台与 3 级核心成果回流前线防线（E6_G06 联动）。",
                    },
                ],
            },
            {
                "spec_id": "dragon",
                "name_zh": "狩龙人 · 古翼契约",
                "mentor_npc": "svs:npc_compass0",
                "chapter_keys": ["dragon"],
                "open_trigger_quest": "v6:side/dragon/e6_h01",
                "unlocked_after_main": "M03 沙行雷虫战后",
                "tiers": [
                    {
                        "tier_name": "仰望苍穹与习性研习（阶段Ⅰ）",
                        "quest_ids": ["v6:side/dragon/e6_h01", "v6:side/dragon/e6_h02", "v6:side/dragon/e6_h03", "v6:side/dragon/e6_h07", "v6:side/dragon/e6_h08"],
                        "mechanics": "研习 8 种 Saint's Dragons 生态（雷翼/烬羽/蚀影/甲背/巨鳄/噬焰/蓑鲉/虚颚）与龙蛋孵化。",
                    },
                    {
                        "tier_name": "平等契约与制空侦察（阶段Ⅰ–Ⅱ）",
                        "quest_ids": ["v6:side/dragon/e6_h04a", "v6:side/dragon/e6_h05", "v6:side/dragon/e6_h06", "v6:side/dragon/e6_h09", "v6:side/dragon/e6_h10"],
                        "mechanics": "任意驯服 8 龙之一即达 E6_H05（OR 依赖）；获得天空坐骑机动与龙鳞收集。",
                    },
                    {
                        "tier_name": "古翼试炼与龙主行装（阶段Ⅱ–Ⅲ）",
                        "quest_ids": ["v6:side/dragon/e6_h11", "v6:side/dragon/e6_h12", "v6:side/dragon/e6_h13", "v6:side/dragon/e6_h14"],
                        "mechanics": "正面迎击野生噬焰龙、铸造龙心合金与龙主护甲；绝不要求杀死已驯服伙伴。",
                    },
                ],
                "graduation_quest": "v6:side/dragon/e6_h14",
                "graduation_mark_item": {"id": "relics:hunter_belt", "display_name": "狩龙人之记"},
                "mainline_return_nodes": [
                    {
                        "aid_quest_id": "v6:side/front/e6_aid_dragon",
                        "ftb_key": "E6_AID_DRAGON",
                        "returns_to_act": "阶段Ⅲ · 褶皱里的神权",
                        "reinforcement_payload": "远征行装 choice（v6_fieldgear）+ 补给物资，支持跨断层高机动攻坚。",
                    }
                ],
            },
            {
                "spec_id": "symbiote",
                "name_zh": "共生使 · 异质共鸣",
                "mentor_npc": "svs:sys_symbiote",
                "chapter_keys": ["symbiote"],
                "open_trigger_quest": "v6:side/symbiote/e6_j01",
                "unlocked_after_main": "M01 锐爪兽战后（实际融合于序章 E6_A10）",
                "tiers": [
                    {
                        "tier_name": "附着 ATTACHED（阶段Ⅰ）",
                        "quest_ids": ["v6:side/symbiote/e6_j01", "v6:side/symbiote/e6_j02", "v6:side/symbiote/e6_j03"],
                        "mechanics": "真实属性（symbiote_stages.js + svs_damage.js）：穿甲 +2、护甲韧性 +1、5秒回血 0.5 HP；对真菌伤害 ×1.10、受真菌减伤 10%。",
                    },
                    {
                        "tier_name": "整合 INTEGRATED（阶段Ⅰ→Ⅱ）",
                        "quest_ids": ["v6:side/symbiote/e6_j04", "v6:side/symbiote/e6_j05", "v6:side/symbiote/e6_j06"],
                        "mechanics": "穿甲 +4、护甲韧性 +2、5秒回血 1.0 HP；对真菌伤害 ×1.20、受真菌减伤 15%；解锁狩猎击杀真菌红利与压力管理。",
                    },
                    {
                        "tier_name": "合作 COOPERATIVE（阶段Ⅱ→Ⅲ）",
                        "quest_ids": ["v6:side/symbiote/e6_j07", "v6:side/symbiote/e6_j08", "v6:side/symbiote/e6_j09"],
                        "mechanics": "穿甲 +7、护甲韧性 +4、5秒回血 1.5 HP；对真菌伤害 ×1.35、受真菌减伤 22%；适应围城高压与天敌仇恨。",
                    },
                    {
                        "tier_name": "主导 DOMINANT & 毕业（阶段Ⅲ→Ⅳ）",
                        "quest_ids": ["v6:side/symbiote/e6_j10", "v6:side/symbiote/e6_j11", "v6:side/symbiote/e6_j12"],
                        "mechanics": "穿甲 +10、护甲韧性 +6、5秒回血 2.0 HP；对真菌伤害 ×1.50、受真菌减伤 30%。与异物达成平等合契。",
                    },
                ],
                "graduation_quest": "v6:side/symbiote/e6_j12",
                "graduation_mark_item": {"id": "artifacts:cross_necklace", "display_name": "共生使之记"},
                "mainline_return_nodes": [
                    {
                        "aid_quest_id": "v6:side/counterattack/e6_aid_symbiote",
                        "ftb_key": "E6_AID_SYMBIOTE",
                        "returns_to_act": "阶段Ⅳ · 母巢总攻",
                        "reinforcement_payload": "王权技法 choice（v6_master）与战斗补给，直面腐败母巢总攻。",
                    }
                ],
            },
        ],
    }


def build_reward_matrix() -> dict:
    qb = json.loads(QB_PATH.read_text(encoding="utf-8"))
    all_q_files = ["main_quests.json", "side_quests.json", "bounty_quests.json"]
    entries = []
    for fn in all_q_files:
        data = json.loads((QDIR / fn).read_text(encoding="utf-8"))
        for q in data["quests"]:
            rew = q["rewards"]
            if not (rew["personal_items"] or rew["choice_tables"] or rew["xp"] or rew["gamestages"]):
                continue
            anti = "个人独立领奖 + 队伍共享任务完成防重；已学技能书可改领真菌残魂替代项"
            if any("v6_crownweapon" in c or "v6_master" in c for c in rew["choice_tables"]):
                anti += "；毕业 choice 必须由玩家实际选择并领取到账（遵循 Q10 裁决）"
            entries.append({
                "v6_quest_id": q["id"],
                "ftb_key": q["ftb_v61_mapping"]["ftb_keys"][0] if q["ftb_v61_mapping"]["ftb_keys"] else None,
                "title": q["title"],
                "category": q["category"],
                "recipient_scope": "personal_claim_with_team_progress",
                "repeatability": rew["repeatability"],
                "personal_items": rew["personal_items"],
                "choice_tables": rew["choice_tables"],
                "xp": rew["xp"],
                "gamestages": rew["gamestages"],
                "anti_arbitrage_rule": anti,
            })

    return {
        "schema_version": "v6-1.0",
        "principles": {
            "personal_vs_team": "任务进度与阶段解锁按 FTB Teams 队伍共享；物品、技能书、经验与 choice 赏格按玩家个人独立领取，不按队伍只发一份导致队友空手。",
            "first_vs_repeat": "主线里程碑、武库单件首次鉴定（T2=+1/T1=+4/T0=+12 残魂）与专精毕业仅限首次领取；日常清剿、双池召唤券（24h 首胜）与三指定场地 Boss 战利品可重复获取。",
            "native_drop_preservation": "原模组 Boss 独有武器/防具优先由战场拾取获取，不由任务界面重复复制；已学 Epic Fight 技能书提供等值真菌残魂替代选项。",
            "no_arbitrage": "武库鉴定不扣原物品且重复持有不累加种数；禁止把同一枚驱动核心同时折算为两次消耗；毕业 choice 以实际领取到账为准。",
        },
        "reward_tables": qb["reward_tables"],
        "quest_reward_entries": entries,
        "native_and_pool_channels": [
            {"channel_id": "channel:arsenal_first_id", "name": "武库全鉴单件首次鉴定赏格", "recipient_scope": "personal", "repeatability": "first_time_only", "details": "T2 单件 1/甲胄 2；T1 单件 4/甲胄 8；T0 单件 12/甲胄 24 真菌残魂，同名不叠加。"},
            {"channel_id": "channel:dual_pool_tickets", "name": "日课池 + 悬赏池随机召唤券", "recipient_scope": "team", "repeatability": "repeatable_cooldown_24h", "details": "两池独立，每队每池每滚动 24 小时首胜各奖 1 张魂系随机召唤券。"},
            {"channel_id": "channel:designated_arenas", "name": "三指定场地重战掉落（科妮莉亚/Melkor/暗夜领主）", "recipient_scope": "personal_pickup", "repeatability": "repeatable_unlimited_native", "details": "主线任务开放后可无限次空手右击绑定磁石重开挑战，享受原模组 Boss 战利品掉落。"},
            {"channel_id": "channel:slu_spore_kills", "name": "野外真菌 & SLU 敌对精确击杀", "recipient_scope": "personal", "repeatability": "repeatable_unlimited_native", "details": "精确致命击杀 SLU 敌对掉 1 真菌残魂；共生体狩猎状态击杀真菌享额外饥饿/耐力/信赖。"},
        ],
    }


def build_progression_feedback() -> dict:
    return {
        "schema_version": "v6-1.0",
        "milestones": [
            {
                "milestone_index": 1,
                "name": "名册之外",
                "trigger_quest": "v6:main/prologue/e6_a12",
                "what_player_sees": "点亮火种、开张匠魂炉、完成陨石共生并获取【测绘敕牌】唤醒零号罗盘。",
                "npc_shift": "沈默改称“立旗人”，异物开启意识吐槽与四阶提示，四大专精向你敞开。",
                "combat_feel_jump": "解锁 EF 战斗姿态/闪避/格挡与共生Ⅰ阶属性加成（穿甲+2、对真菌×1.1）。",
            },
            {
                "milestone_index": 2,
                "name": "现实锚点",
                "trigger_quest": "v6:main/stage_1/e6_v4_phase1",
                "what_player_sees": "村口亮起第一座自动炮塔射界，三头跨万年荒野巨兽标本完成比对。",
                "npc_shift": "红铁开始把异域甲片焊入防线；零号罗盘揭出第一层年代冲突异常。",
                "combat_feel_jump": "炮塔分担围城压力；锻造师开启合金与 T1 武库路线，共生可迈向Ⅱ阶整合（穿甲+4）。",
            },
            {
                "milestone_index": 3,
                "name": "折纸世界",
                "trigger_quest": "v6:main/stage_2/e6_v4_phase2",
                "what_player_sees": "M04–M07 四座孤岛并行破局，冰海航志最终揭破“折叠残界”真相；神秘旅人无面抄录者悄然现身据点路碑旁！",
                "npc_shift": "沈默的七场大雪记忆终于拼合；无面抄录者带来第三残页与白色目光预警。",
                "combat_feel_jump": "工坊进入工匠砧与 3 级军工核心/研究台抉择；T1 精锐名器与技能树大幅成型。",
            },
            {
                "milestone_index": 4,
                "name": "白瞳初审",
                "trigger_quest": "v6:main/stage_3/e6_v4_phase3",
                "what_player_sees": "掌控可控劫火武装，击溃拒归三王与咒翼灵骸，在无云白雷下通过 Herobrine 初审。",
                "npc_shift": "沈默称呼“执灯人”；无面抄录者正式将你记入新史；T0 武库全面放开。",
                "combat_feel_jump": "劫火与王权技法入库，共生可迈向主导（穿甲+10、韧性+6、真菌×1.5/减伤30%）。",
            },
            {
                "milestone_index": 5,
                "name": "归档撤销",
                "trigger_quest": "v6:main/finale/e6_lb_notch_after",
                "what_player_sees": "反杀红字 303 夺回火控、打散 Null 空白保住战场、焚毁母巢并在重生第一块草地上赢下造界者裁决。",
                "npc_shift": "Notch 收起创世之镐并首次揭露“界外大圣残躯卡住终末之轮”的惊天秘密。",
                "combat_feel_jump": "全面集结四专精增援回流与终极武装，踏向世界尽头最终试炼。",
            },
            {
                "milestone_index": 6,
                "name": "新纪元之主",
                "trigger_quest": "v6:main/finale/e6_v4_crown",
                "what_player_sees": "跨过两阶段大圣残躯终战，金光散入天地；北边石板路首次稳定通向同一座城。",
                "npc_shift": "沈默告别守灵时代、红铁预留新纪元炮塔订单、异物以平等“搭档”身份共鸣。",
                "combat_feel_jump": "保留全部自由探索（24 席独立断层、三指定场地重战、武库毕业、龙骑遨游）。",
            },
        ],
    }


def main() -> None:
    boss_comp = json.loads((BDIR / "boss_compendium_v6.json").read_text(encoding="utf-8"))["bosses"]
    npcs = build_npcs_master(boss_comp)
    dlgs = build_dialogues_ir()
    specs = build_specializations()
    rewards = build_reward_matrix()
    prog = build_progression_feedback()

    (OUT_DIR / "npcs_master_v6.json").write_text(json.dumps(npcs, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "dialogues_ir_v6.json").write_text(json.dumps(dlgs, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "specializations_v6.json").write_text(json.dumps(specs, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "reward_matrix_v6.json").write_text(json.dumps(rewards, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "progression_feedback_v6.json").write_text(json.dumps(prog, ensure_ascii=False, indent=2), encoding="utf-8")

    # Readable summary guide
    g_lines = [
        "# SvS v6 核心 NPC、四专精与奖励矩阵设计总稿",
        "",
        "## 一、5 位核心 NPC 与动态演进总览",
        "",
        "| 角色 ID | 名称 | 承载与隔离机制 | 现身时机 | 日常台词数 | 隐藏分支数 |",
        "|---|---|---|---|---:|---:|",
    ]
    for n in npcs["core_npcs"]:
        g_lines.append(
            f"| `{n['npc_id']}` | **{n['name']}** | {n['presentation'][:36]}… | "
            f"{'阶段Ⅲ起现身' if n['npc_id']=='svs:npc_faceless' else '序章起'} | "
            f"{len(n['daily_ambient_lines'])} | {len(n['hidden_branches'])} |"
        )
    g_lines.extend([
        "",
        "## 二、四大并行专精与主线回流矩阵",
        "",
        "| 专精 | 导师 NPC | 毕业标志饰品 | 回流主线节点（`E6_AID_*`） |",
        "|---|---|---|---|",
    ])
    for s in specs["specializations"]:
        aids = "、".join(f"{r['ftb_key']} → {r['returns_to_act']}" for r in s["mainline_return_nodes"])
        g_lines.append(f"| **{s['name_zh']}** | `{s['mentor_npc']}` | {s['graduation_mark_item']['display_name']} (`{s['graduation_mark_item']['id']}`) | {aids} |")

    g_lines.extend([
        "",
        "## 三、奖励分级与防套利规则",
        "",
        f"- 收录 **11** 张 `reward_tables`、**{len(rewards['quest_reward_entries'])}** 笔具名任务奖励记录及 **4** 条原生态/池化奖励通道。",
        "- **个人 vs 队伍**：任务完成记录与双池 24h 首胜权限按队伍共享；物品、技能书、残魂与 choice 赏格按个人独立领取。",
        "- **首次 vs 重复**：主线里程碑、武库首次鉴定、专精毕业限首次；日常真菌/SLU 击杀、双池 24h 召唤券、三指定场地原模组掉落支持重复获取。",
        "",
        "## 四、六大阶段性可感知成长反馈",
        "",
    ])
    for m in prog["milestones"]:
        g_lines.append(f"- **里程碑 {m['milestone_index']} · {m['name']}**：{m['what_player_sees']}（手感跃升：{m['combat_feel_jump']}）")

    (GUIDE_DIR / "NPC_SPECIALIZATION_REWARD_v6.md").write_text("\n".join(g_lines), encoding="utf-8")
    print(f"Built Phase 3: core_npcs={len(npcs['core_npcs'])}, battle_reactions={len(npcs['boss_battle_reactions'])}, dialogue_nodes={len(dlgs['nodes'])}, specs={len(specs['specializations'])}, reward_entries={len(rewards['quest_reward_entries'])}")


if __name__ == "__main__":
    main()
