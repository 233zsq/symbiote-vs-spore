"""Phase 1 Builder: Engineer SvS v6 structured quest JSONs with 100% FTB v6.1 mapping."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "docs" / "content_v6" / "data" / "quests"
OUT_DIR.mkdir(parents=True, exist_ok=True)

QB_PATH = ROOT / "docs" / "questbook_v2.json"
IDMAP_PATH = ROOT / "docs" / "FTB任务v2_ID映射.json"
RANKINGS_PATH = ROOT / "docs" / "data" / "questbook_v6_rankings.json"

# v6 chapter definitions (21 FTB chapters)
CHAPTER_V6_META = {
    "start": {
        "title_v6": "&6序章 · 名册之外&r",
        "act": "prologue",
        "track": "arc_quest_primary",
        "emblem": "crown",
        "banner": "crown",
        "intro": (
            "你醒在一条不知通向哪一纪的石板路旁。昨天还在的森林明天可能紧挨着千年之前的废垒；"
            "唯一还把“今天”与“明天”连在一起的，是村口那盏不肯熄灭的火种。"
            "先定下这一程的烈度，握紧第一把武器，然后去村外找那颗不在任何图册上的黑陨石。"
        ),
    },
    "departure": {
        "title_v6": "&6阶段 Ⅰ · 错位生态&r",
        "act": "stage_1",
        "track": "arc_quest_primary",
        "emblem": "claw",
        "banner": "claw",
        "intro": (
            "荒野不再遵循单一时代的秩序。隔着数万年地质史的巨兽挤在村外林线争食，而腐败菌潮正按周期拍打据点围墙。"
            "狩猎三头错位霸主，把甲片与生物电能交给红铁——当第一座自动炮塔点亮射界时，你才算真正站稳脚跟。"
        ),
    },
    "journey": {
        "title_v6": "&6阶段 Ⅱ · 未熄的旧日&r",
        "act": "stage_2",
        "track": "arc_quest_primary",
        "emblem": "fortress",
        "banner": "fortress",
        "intro": (
            "走出村外荒野后，挡路的是五个仍活在过期时间里的旧世孤岛。"
            "砸开这些死循环，把沉睡的动力核心与远洋补给拉回“现在”；冰海尽头的航志，会替你揭开这片折叠废界的真相。"
        ),
    },
    "fire": {
        "title_v6": "&6阶段 Ⅲ甲 · 余烬断层&r",
        "act": "stage_3",
        "track": "arc_quest_primary",
        "emblem": "flame",
        "banner": "flame",
        "intro": (
            "深入腐败菌潮占据的旧军营后，普通钢刃已难以压住疯长的菌毯。"
            "穿过下界骑士的防线与炼狱飞龙的火幕，从原初受火者掌中夺下可控的劫火武装——我们要的是烧穿霉菌的刀。"
        ),
    },
    "front": {
        "title_v6": "&6阶段 Ⅲ乙 · 褶皱神权&r",
        "act": "stage_3",
        "track": "arc_quest_primary",
        "emblem": "throne",
        "banner": "throne",
        "intro": (
            "亡骸、永昼与抹消时间的旧王死守棺材盖不肯退场；汇集无数时代怨念的咒翼灵骸正在深处苏醒。"
            "越过他们吧——天边那道没有云层的白色雷鸣，正等着审判你是否配得上接下来的一切。"
        ),
    },
    "counterattack": {
        "title_v6": "&6阶段 Ⅳ · 赤码与空白&r",
        "act": "stage_4",
        "track": "arc_quest_primary",
        "emblem": "orbital",
        "banner": "orbital",
        "intro": (
            "你以为拆掉失控机甲就能直接结束战争？权限刚一松动，潜伏在旧文明后台的赤码入侵者便反手锁定了火种据点；"
            "世界边缘渗入的绝对空白也试图把整片战场抹除。夺回火控，击散虚无，把炮火倾泻向腐败母巢。"
        ),
    },
    "finale": {
        "title_v6": "&6终章 · 草地与界外残躯&r",
        "act": "finale",
        "track": "arc_quest_primary",
        "emblem": "crown",
        "banner": "crown",
        "intro": (
            "母巢化为焦炭的那一刻，终末归档程序随之启动。重生的第一块草地上，造界者等待着你的回答；"
            "赢下存续裁决后，去世界尽头叩问那具单凭不灭金身卡住终末之轮的界外大圣残躯。"
        ),
    },
    "collector": {
        "title_v6": "&b收藏家 · 万纪武库&r",
        "act": "career",
        "track": "ftb_primary",
        "emblem": "arsenal",
        "banner": "arsenal",
        "intro": (
            "十几个折叠时代终会远去，但锻打出来的神兵甲胄记得它们来过的痕迹。"
            "本页与 T2／T1／T0 分级武库及跨纪遗珍合为一册，按不同装备鉴定种数累计赏格，绝不强制卡住主线。"
        ),
    },
    "smith": {
        "title_v6": "&b锻造师 · 跨纪焊工&r",
        "act": "career",
        "track": "ftb_primary",
        "emblem": "forge",
        "banner": "forge",
        "intro": (
            "奇遇得古兵，匠炉保下限。只要熔炉里的火没熄，把不同时代的金属、兽骨与矿料亲手浇铸成刃，"
            "就能一步步把底气握在自己掌心。"
        ),
    },
    "military": {
        "title_v6": "&b跨纪军工 · 自动防线&r",
        "act": "career",
        "track": "dual_track",
        "emblem": "turret",
        "banner": "turret",
        "intro": (
            "从一级驱动核心与基础箭塔起步，学会部署、计数、维修、回收，再借魔像动力炉推开核心升级台与研究台的大门。"
            "据点是你架在残界褶皱上的现实火力锚点。"
        ),
    },
    "dragon": {
        "title_v6": "&b狩龙人 · 古翼契约&r",
        "act": "career",
        "track": "ftb_primary",
        "emblem": "dragon",
        "banner": "dragon",
        "intro": (
            "残界里几乎所有血肉都在畏惧腐败，唯独古老的龙类似乎从未登上菌潮的食谱。"
            "驯服是平等契约，不是填满格子的收集单，绝不强迫对已认主的伙伴挥刀。"
        ),
    },
    "symbiote": {
        "title_v6": "&b共生使 · 异质共鸣&r",
        "act": "career",
        "track": "dual_track",
        "emblem": "symbiote",
        "banner": "symbiote",
        "intro": (
            "附着、整合、合作、主导——喂养它、压住它的饥饿与压力、在围城高压下别让它替你做决定。"
            "走到最后，主导从来不是谁吞掉谁，而是你们还认得出彼此。"
        ),
    },
    "arsenal_t2": {
        "title_v6": "&aT2 · 基础兵装鉴定&r",
        "act": "arsenal",
        "track": "ftb_primary",
        "emblem": "t2",
        "banner": "t2",
        "intro": "荒野起手、村炉锻打与早期据点搜刮而来的实用兵甲。首次持有即计入鉴定种数，不消耗物品。",
    },
    "arsenal_t1": {
        "title_v6": "&aT1 · 精锐名器鉴定&r",
        "act": "arsenal",
        "track": "ftb_primary",
        "emblem": "t1",
        "banner": "t1",
        "intro": "取自地方霸主、古族执战者、沉船舰队与精锐工坊的进阶神兵与重甲。分批展开，无需先全数集齐。",
    },
    "arsenal_t0": {
        "title_v6": "&aT0 · 顶阶奇珍鉴定&r",
        "act": "arsenal",
        "track": "ftb_primary",
        "emblem": "t0",
        "banner": "t0",
        "intro": "诸王王座、灾变古国、魂系回响与旧世四传说留下的至高武装。达到毕业里程碑即可领取王权赏格。",
    },
    "curios": {
        "title_v6": "&a跨纪遗珍 · 饰品全鉴&r",
        "act": "arsenal",
        "track": "ftb_primary",
        "emblem": "relic",
        "banner": "relic",
        "intro": "散落在宝箱、古迹与强敌怀中的奇异器物——在绝境里决定你是倒在菌潮下，还是站着走出断层。",
    },
    "hunts": {
        "title_v6": "&d断层 · 荒野与古国&r",
        "act": "optional",
        "track": "ftb_primary",
        "emblem": "hunt",
        "banner": "hunt",
        "intro": "散落在主大陆褶皱边缘的灾变七古国、血源猎场、荒野奇观与高能秘境。绝不卡主线。",
    },
    "souls": {
        "title_v6": "&d断层 · 魂系回响残页&r",
        "act": "optional",
        "track": "ftb_primary",
        "emblem": "throne",
        "banner": "throne",
        "intro": "昔日封印石已失效禁用；如今唯有凭日课与悬赏双池赢取的随机召唤券，方能请回这些不肯安息的剑影切磋。",
    },
    "expedition": {
        "title_v6": "&d远征 · 高危悬赏与二轮&r",
        "act": "optional",
        "track": "dual_track",
        "emblem": "compass",
        "banner": "compass",
        "intro": "主线之外的深水区与高危悬赏：遗忘孤殿圣骑、机械猎影、狂王泽尔塔、感染设施侦察及另一轮天空下的沉降领主。",
    },
    "manual": {
        "title_v6": "&7残界手册 · 技艺与法则&r",
        "act": "reference",
        "track": "dual_track",
        "emblem": "command",
        "banner": "command",
        "intro": "这里没有必须打勾的作业，只放着救命的规矩：史诗战斗姿态与技能树、剑术耗蓝、远程方向结算、火种与围城周期、多人联机细则。",
    },
    "cycles": {
        "title_v6": "&7循环委托 · 日课与双池&r",
        "act": "reference",
        "track": "dual_track",
        "emblem": "hunt",
        "banner": "hunt",
        "intro": "地面日课、天空波次、真菌清剿与双池首胜随机券皆汇于此——缺补给、缺残魂、缺实战手感时随时挑一单。",
    },
}

# Rewritten v6 titles/summaries for nodes whose v4/v5 titles/texts had forbidden legacy phrases or changed roles
V6_TEXT_OVERRIDES = {
    "E6_S00": {
        "title": "名册之外 · 遗失版本",
        "subtitle": "折叠残界的起点",
        "summary": "你醒在一条不知通向哪一纪的石板路旁；腐败菌潮在吞噬过期时代，而你将点亮火种、找寻名册之外的变数。",
        "narrative_lines": [
            "正常的世界走到尽头应当安静归档，但这片大陆卡在了半途，十几个废弃时代折压在同一张地图上。",
            "先收下开局补给，确定这一程的烈度；沿着石板路找到火种据点与坠落村外的黑陨石。",
        ],
    },
    "E6_A10": {
        "title": "坠星坡 · 名册外的回响",
        "subtitle": "共生体初次融合",
        "summary": "前往村外 400–800 格环带探寻那颗不在任何旧图册上的黑陨石，与体内“异物”完成初次融合。",
        "narrative_lines": [
            "司灯人的灯照不透那颗黑石头，说明它也不属于这堆烂旧账。",
            "触发《DLG-03》意识对话，正式确立“附着（ATTACHED）”共生契约。",
        ],
    },
    "E6_A11": {
        "title": "与异物共生 · 饥饿与克制",
        "subtitle": "理解名册之外的双刃剑",
        "summary": "认清体内“异物”的四阶演进（附着→整合→合作→主导）、真菌天敌克制与压力失控风险。",
        "narrative_lines": [
            "腐败菌潮会优先仇恨共生体宿主，但狩猎真菌也能带给你与它远超常人的回报。",
            "喂饱它、压住它，别让它替你做决定。",
        ],
    },
    "E6_A12": {
        "title": "序章收束 · 火种与测绘敕牌",
        "subtitle": "阶段里程碑 1 · 名册之外",
        "summary": "已立火种、初识匠炉、完成融合并唤醒零号罗盘——你正式在折叠废界钉下了第一块现实锚点。",
        "narrative_lines": [
            "零号罗盘完成个体建档并移交便携呼叫协议（测绘敕牌概念位）。",
            "阶段Ⅰ·错位生态与四大并行专精线索正式展开。",
        ],
    },
    "E6_V6_BRIEF5": {
        "title": "把准星移向第四残页",
        "subtitle": "铁穹自律纪 · 机械断层启程",
        "summary": "白瞳雷暴散去后，零号罗盘检测到第四残页“铁穹自律纪”的失控战争主脑信号——且底层信道存在红字异常波动。",
        "narrative_lines": [
            "旧文明的无人重火力设施本是焚毁腐败母巢的利器，但必须先撬开MechX-12与湮灭构造体的封锁。",
        ],
    },
    "E6_V6_ORDER_M18": {
        "title": "军令 · 拆解铁穹前锋",
        "subtitle": "M18 战前侦察",
        "summary": "锁定第四残页防卫阵列的前锋机甲 MechX-12，夺取旧文明战争主脑的接入线索。",
        "narrative_lines": [
            "MechX-12 仍在把所有折叠后的活物视作待清除异常，留意其重火力与近身连段。",
        ],
    },
    "E6_V4_M18": {
        "title": "M18 · 铁穹前锋 · MechX-12",
        "subtitle": "拆解前锋机甲",
        "summary": "击败 MechX-12，打通通往旧文明自律主脑湮灭构造体的接入信道。",
        "narrative_lines": [
            "来自第四残页的钢铁前锋只认冰冷指令；在开阔地避开弹幕后近身拆解。",
        ],
    },
    "E6_V6_ORDER_M20": {
        "title": "军令 · 关闭自律战争主脑",
        "subtitle": "M20 决战前令",
        "summary": "直面封锁旧文明最后一套重火力/打击权限的巨型主脑——湮灭构造体。",
        "narrative_lines": [
            "拆毁它本应让发射权落入你手，但终端深处正潜伏着更危险的赤码窃贼。",
        ],
    },
    "E6_V4_M20": {
        "title": "M20 · 自律主脑 · 湮灭构造体",
        "subtitle": "空间站 / 重装机甲决战",
        "summary": "击毁湮灭构造体，触发全作突发转折《DLG-16》：实体 303 红字劫持终端信道！",
        "narrative_lines": [
            "击毁瞬间，零号罗盘屏面将被暗红乱码撕裂，火种据点遭到反向瞄准威胁。",
        ],
    },
    "E6_V6_AFTER_M20": {
        "title": "终端异变 · 红字覆写告警",
        "subtitle": "重火力信道遭劫持",
        "summary": "湮灭构造体停机瞬间，潜伏在机械后台的实体 303 篡夺了控制权限，立刻反击夺回控制权！",
        "narrative_lines": [
            "红铁的熔炉正被赤码锁定。顺着“异物”嗅到的铁锈味反向追杀实体 303。",
        ],
    },
    "E6_V4_PHASE3": {
        "title": "里程碑 4 · 白瞳初审通过",
        "subtitle": "诸王篇章合上，机械底层苏醒",
        "summary": "白瞳雷暴退去，你以战果证明自己不是又一个发霉的旧王朝，通往第四残页武库的大门敞开。",
        "narrative_lines": [
            "无面抄录者留下新纪录：除了白瞳之外，机械底层的红字与世界边缘的空白都在苏醒。",
        ],
    },
    "E6_V6_MUSTER": {
        "title": "总攻整备 · 粮、铁与火力",
        "subtitle": "母巢总攻前战备盘点",
        "summary": "在从 Null 手中夺回现实战场后，备齐口粮与 3 级驱动核心，向腐败母巢发起最后动员。",
        "narrative_lines": [
            "沈默与红铁在据点完成最后点验（《DLG-19》），火种会一直亮着等你归来。",
        ],
    },
    "E6_V4_STRIKE": {
        "title": "军工 · 重火力打击演练",
        "subtitle": "待实装载体确认 [pending]",
        "summary": "将从实体 303 手中夺回的旧世重火力权限转为真实可用打击能力（具体载体待正式模块实装验收）。",
        "narrative_lines": [
            "严守 E0 边界：本目标保持 pending 状态，绝不以手动勾选代替真实打击演练。",
        ],
    },
    "E6_V4_M25": {
        "title": "M25 · 腐败母巢总攻战役",
        "subtitle": "有限波次受控攻坚 [pending]",
        "summary": "在炮塔防线、劫火武装、重火力与共生体巅峰配合下，于受控攻坚事件中彻底焚毁腐败母巢。",
        "narrative_lines": [
            "普通野外击杀 spore:proto 不计本战胜利。母巢化为焦炭时，尘封的终末归档程序将随之启动。",
        ],
    },
    "E6_LB_HEROBRINE_ORDER": {
        "title": "无云之雷 · 白瞳君王审问",
        "subtitle": "LB01 终审前令 [待装模组]",
        "summary": "第三残页所有旧王静默后，最早纪元残留的幽灵权限 Herobrine 现身审查你是否配得上后续一切。",
        "narrative_lines": [
            "切记远离火种村庄与建筑，在开阔地迎战，谨防二阶段凋灵骷髅破坏地形。",
        ],
    },
    "E6_LB_HEROBRINE_VICTORY": {
        "title": "LB01 · 幽灵权限 · Herobrine",
        "subtitle": "白瞳审判战 [待独立安装验收]",
        "summary": "跨过瞬身反击、66% 符文形态与 33% 狂暴雷暴，通过白瞳君王的底层初审。",
        "narrative_lines": [
            "使用原生最终胜利进度 legendarybosses:herobrine_slayer 判定，不计转阶段。",
        ],
    },
    "E6_LB_HEROBRINE_AFTER": {
        "title": "白瞳散去 · 底层信标开启",
        "subtitle": "阶段Ⅲ压轴结算",
        "summary": "Herobrine 隐入散去的雷光，留下的 Herobrine 之刃纳入 T0 武库，第四残页大门开启。",
        "narrative_lines": [
            "零号罗盘同步截获旧文明战争主脑信号与暗红干扰杂音。",
        ],
    },
    "E6_LB_NULL_VICTORY": {
        "title": "LB03 · 空白擦除 · 虚无抹消者 Null",
        "subtitle": "母巢前最终门槛 [待独立安装验收]",
        "summary": "应对位置撤销、地面抹除与三阶段安全圈，打散世界边缘渗入的绝对空白，把母巢战场抢回现实。",
        "narrative_lines": [
            "战前务必把所有不死图腾存入后方安全箱！携带图腾入场将触发定身与逐枚吞噬反制。",
        ],
    },
    "E6_LB_NULL_AFTER": {
        "title": "空白退散 · 核对行装归返",
        "subtitle": "重夺现实战场",
        "summary": "虚无碎裂，确认暂离物品与地表恢复完毕后，集结炮塔与军资准备总攻母巢。",
        "narrative_lines": [
            "腐败母巢的真正入口已经敞开，回据点与沈默、红铁作总攻前最后动员。",
        ],
    },
    "E6_LB_NOTCH_ORDER": {
        "title": "第一块草地 · 造界者归档令",
        "subtitle": "LB04 存续终审 [待装模组]",
        "summary": "母巢停止腐烂的瞬间，终末归档程序重启。造界者 Notch 在重生的第一块草地上现身，裁定这块遗失版本的存废。",
        "narrative_lines": [
            "并非恶意反派，而是原初归档法则本身。赢下三重考验，替所有活人留住明天。",
        ],
    },
    "E6_V4_M09": {
        "title": "M09 · 异端清剿 · 赤色猎手·布莱德",
        "subtitle": "名册之外的冲突",
        "summary": "猎杀一切“不在名册上之物”的旧世王牌猎人找上了门；赢下这场高规格人形拼刀，证明你与异物有资格改变残界。",
        "narrative_lines": [
            "触发《DLG-12》战前对峙；击败后并行开启余烬断层（M10–M12）与拒归断层（M14–M16）。",
        ],
    },
    "E6_V4_M13": {
        "title": "S25 · 遗忘孤殿 · 堕落圣骑",
        "subtitle": "高回报悬赏支线（零号罗盘发布）",
        "summary": "一座连纪元编号都被彻底磨灭的折叠古圣堂，里面的圣骑死死守着空无一物的殿门。",
        "narrative_lines": [
            "自原主线微调为高回报防护悬赏，绝不阻塞阶段Ⅲ主线推进。",
        ],
    },
    "E6_V6_ORDER_M13": {
        "title": "悬赏 · 遗忘纪元的孤殿",
        "subtitle": "S25 悬赏接取（零号罗盘）",
        "summary": "零号罗盘检测到孤立圣堂断层，击败其中的堕落圣骑可回收高阶防护与续航军资。",
        "narrative_lines": [
            "接取《SQ-S25》悬赏，前往圣堂清理这座仍在死守空门的旧日残影。",
        ],
    },
    "E6_V6_AFTER_M13": {
        "title": "孤殿静默 · 圣堂防护赏格",
        "subtitle": "S25 悬赏结算",
        "summary": "圣堂门后并无被囚之物——骑士只守了数百年空房间。领取防护军资与残魂赏格。",
        "narrative_lines": [
            "回村向零号罗盘交单，战利品反哺阶段Ⅲ攻坚。",
        ],
    },
    "E6_V4_M19": {
        "title": "S26 · 越界自律体 · 湮灭猎影",
        "subtitle": "高回报悬赏支线（红铁发布）",
        "summary": "脱离第四残页机甲编制、漫无目的追杀高能反应体的高速杀戮原型机。",
        "narrative_lines": [
            "自原主线微调为红铁拆解悬赏，替主脑决战预热手感并补强军资。",
        ],
    },
    "E6_V6_ORDER_M19": {
        "title": "悬赏 · 越界自律体",
        "subtitle": "S26 悬赏接取（红铁）",
        "summary": "红铁发布外快悬赏：拆毁四处流窜的湮灭猎影原型机，回收未烧焦的索敌核心。",
        "narrative_lines": [
            "接取《SQ-S26》悬赏，高速机械战注意保持闪避余量。",
        ],
    },
    "E6_V6_AFTER_M19": {
        "title": "猎影停机 · 火控补给回流",
        "subtitle": "S26 悬赏结算",
        "summary": "索敌芯片顺利拆回，红铁拨付军工补给与残魂赏格。",
        "narrative_lines": [
            "为正面拆解湮灭构造体备足经验与器材。",
        ],
    },
    "E6_V4_M21": {
        "title": "S27 · 名册里的狂王 · 泽尔塔",
        "subtitle": "高危人形悬赏（无面抄录者发布）",
        "summary": "同样察觉到世界折叠、却企图屠尽其他断层来独霸废界的顶尖人形狂徒。",
        "narrative_lines": [
            "自原主线微调为无面抄录者发布的高危决斗悬赏，不打断终局气口。",
        ],
    },
    "E6_V6_ORDER_M21": {
        "title": "悬赏 · 名册里的狂王",
        "subtitle": "S27 悬赏接取（无面抄录者）",
        "summary": "无面抄录者揭露名册中一位极危险的活人强者，专供渴望纯粹人形巅峰对决者迎战。",
        "narrative_lines": [
            "接取《SQ-S27》悬赏，切勿小视泽尔塔的连段压迫。",
        ],
    },
    "E6_V6_AFTER_M21": {
        "title": "狂王落败 · 名册合页",
        "subtitle": "S27 悬赏结算",
        "summary": "唯有真正克制野心的人，才配在废墟之上点起灯火。领取高阶赏格。",
        "narrative_lines": [
            "无面抄录者将这一战记入新史档案。",
        ],
    },
    "E6_V4_M08": {
        "title": "M08 · 冰海死循环 · 船长科妮莉亚",
        "subtitle": "阶段Ⅱ真相核心 · 指定场地挑战点",
        "summary": "击败被困在冰海迷雾中反复绕圈的亡灵舰长，夺回记载着一百四十日诡异航线的船长航志！",
        "narrative_lines": [
            "本包禁用 aquamirae 自然生成，开放任务后通过 `/svs arena list` 前往主世界指定磁石场地挑战（可重复挑战）。",
            "战后触发《DLG-10》大反转：折叠残界真相首次揭晓。",
        ],
    },
    "E6_V4_M16": {
        "title": "M16 · 抹消时间者 · Melkor",
        "subtitle": "拒归断层·三 · 指定场地挑战点",
        "summary": "击败切碎时间线以逃避归档的古老存在 Melkor（名号合一仅计一场），打碎时空狭缝。",
        "narrative_lines": [
            "本包禁用 souls_like_bosses 自然生成，开放任务后通过主世界指定磁石场地挑战（可重复挑战）。",
        ],
    },
    "E6_V4_M22": {
        "title": "M22 · 永夜囚笼 · 暗夜领主",
        "subtitle": "魂系王座决斗 · 指定场地挑战点",
        "summary": "撕开封死母巢前走廊的永恒暗幕，在指定场地击败暗夜领主，迎向最后清醒的旧世剑圣。",
        "narrative_lines": [
            "本包禁用 souls_like_bosses 自然生成，开放任务后通过主世界指定磁石场地挑战（可重复挑战）。",
        ],
    },
    "E6_V4_M26": {
        "title": "M26 · 界外定海神针 · 大圣残躯",
        "subtitle": "终极武道请战 · 两阶段连战 [pending]",
        "summary": "向这位真魂远去、唯留不灭金身卡住终末之轮的界外前辈递上堂堂正正的双阶段终极一战。",
        "narrative_lines": [
            "一阶段倒地绝不算通关；须完成两阶段连战最终胜利方算正式达成。",
        ],
    },
    "E6_V4_CROWN": {
        "title": "终章 · 归档止息，新纪元启笔",
        "subtitle": "里程碑 6 · 新纪元之主 [pending]",
        "summary": "金光落尽，定海归寂。残界不再腐烂归零，从今天起，这块遗失版本成为属于你的正式新纪元。",
        "narrative_lines": [
            "触发《DLG-20B》体内异物共鸣与司灯人·沈默终章告别，外围路网与独立断层仍随时可探。",
        ],
    },
}

# Dialogue attachment map: FTB key -> list of dialogue bindings
DIALOGUE_BINDINGS = {
    "E6_S00": [{"dialogue_id": "DLG-01", "speaker_id": "svs:npc_shenmo", "trigger": "on_accept"}],
    "E6_A07": [{"dialogue_id": "DLG-01", "speaker_id": "svs:npc_shenmo", "trigger": "on_unlock"}],
    "E6_V4A_FORGE": [{"dialogue_id": "DLG-02", "speaker_id": "svs:npc_hongtie", "trigger": "on_unlock"}],
    "E6_A10": [{"dialogue_id": "DLG-03", "speaker_id": "svs:sys_symbiote", "trigger": "on_complete"}],
    "E6_A12": [{"dialogue_id": "DLG-04", "speaker_id": "svs:npc_compass0", "trigger": "on_complete"}],
    "E6_V6_AFTER_M01": [{"dialogue_id": "DLG-05", "speaker_id": "svs:sys_symbiote", "trigger": "on_unlock"}],
    "E6_V6_AFTER_M02": [{"dialogue_id": "DLG-06", "speaker_id": "svs:npc_hongtie", "trigger": "on_unlock"}],
    "E6_V4_PHASE1": [{"dialogue_id": "DLG-07", "speaker_id": "svs:npc_shenmo", "trigger": "on_complete"}],
    "E6_V6_BRIEF2": [{"dialogue_id": "DLG-08", "speaker_id": "svs:npc_compass0", "trigger": "on_unlock"}],
    "E6_V6_AFTER_M06": [{"dialogue_id": "DLG-09", "speaker_id": "svs:npc_hongtie", "trigger": "on_unlock"}],
    "E6_V6_AFTER_M08": [{"dialogue_id": "DLG-10", "speaker_id": "svs:npc_shenmo", "trigger": "on_complete"}],
    "E6_V6_BRIEF3": [{"dialogue_id": "DLG-11", "speaker_id": "svs:npc_faceless", "trigger": "on_unlock"}],
    "E6_V4_M09": [{"dialogue_id": "DLG-12", "speaker_id": "svs:boss_speaker", "trigger": "pre_battle"}],
    "E6_V6_AFTER_M12": [{"dialogue_id": "DLG-13", "speaker_id": "svs:npc_hongtie", "trigger": "on_unlock"}],
    "E6_V6_ORDER_M17": [{"dialogue_id": "DLG-14", "speaker_id": "svs:npc_shenmo", "trigger": "on_unlock"}],
    "E6_LB_HEROBRINE_ORDER": [{"dialogue_id": "DLG-15", "speaker_id": "svs:npc_faceless", "trigger": "on_unlock"}],
    "E6_V6_AFTER_M20": [{"dialogue_id": "DLG-16", "speaker_id": "svs:boss_speaker", "trigger": "on_unlock"}],
    "E6_V4_M23": [{"dialogue_id": "DLG-17", "speaker_id": "svs:boss_speaker", "trigger": "pre_battle"}],
    "E6_LB_NULL_ORDER": [{"dialogue_id": "DLG-18", "speaker_id": "svs:npc_faceless", "trigger": "on_unlock"}],
    "E6_V6_MUSTER": [{"dialogue_id": "DLG-19A", "speaker_id": "svs:npc_shenmo", "trigger": "on_accept"}],
    "E6_V4_M25": [{"dialogue_id": "DLG-19B", "speaker_id": "svs:npc_compass0", "trigger": "post_battle"}],
    "E6_LB_NOTCH_AFTER": [{"dialogue_id": "DLG-20A", "speaker_id": "svs:boss_speaker", "trigger": "on_complete"}],
    "E6_V4_CROWN": [{"dialogue_id": "DLG-20B", "speaker_id": "svs:sys_symbiote", "trigger": "on_complete"}],
    "E6_V6_ORDER_M13": [{"dialogue_id": "SQ-S25-ACCEPT", "speaker_id": "svs:npc_compass0", "trigger": "on_accept"}],
    "E6_V6_AFTER_M13": [{"dialogue_id": "SQ-S25-DONE", "speaker_id": "svs:npc_compass0", "trigger": "on_complete"}],
    "E6_V6_ORDER_M19": [{"dialogue_id": "SQ-S26-ACCEPT", "speaker_id": "svs:npc_hongtie", "trigger": "on_accept"}],
    "E6_V6_AFTER_M19": [{"dialogue_id": "SQ-S26-DONE", "speaker_id": "svs:npc_hongtie", "trigger": "on_complete"}],
    "E6_V6_ORDER_M21": [{"dialogue_id": "SQ-S27-ACCEPT", "speaker_id": "svs:npc_faceless", "trigger": "on_accept"}],
    "E6_V6_AFTER_M21": [{"dialogue_id": "SQ-S27-DONE", "speaker_id": "svs:npc_faceless", "trigger": "on_complete"}],
    "E6_C_ROOT": [{"dialogue_id": "SPEC-COLLECTOR-START", "speaker_id": "svs:npc_shenmo", "trigger": "on_accept"}],
    "E6_C_FINAL": [{"dialogue_id": "SPEC-COLLECTOR-END", "speaker_id": "svs:npc_shenmo", "trigger": "on_complete"}],
    "E6_F01": [{"dialogue_id": "SPEC-SMITH-START", "speaker_id": "svs:npc_hongtie", "trigger": "on_accept"}],
    "E6_F14": [{"dialogue_id": "SPEC-SMITH-END", "speaker_id": "svs:npc_hongtie", "trigger": "on_complete"}],
    "E6_H01": [{"dialogue_id": "SPEC-DRAGON-START", "speaker_id": "svs:npc_compass0", "trigger": "on_accept"}],
    "E6_H14": [{"dialogue_id": "SPEC-DRAGON-END", "speaker_id": "svs:npc_compass0", "trigger": "on_complete"}],
    "E6_J01": [{"dialogue_id": "SPEC-SYMBIOTE-START", "speaker_id": "svs:sys_symbiote", "trigger": "on_accept"}],
    "E6_J12": [{"dialogue_id": "SPEC-SYMBIOTE-END", "speaker_id": "svs:sys_symbiote", "trigger": "on_complete"}],
}

BRANCH_OPTIONS_BY_KEY = {
    "E6_S01": [
        {
            "option_id": "diff_easy",
            "label": "微灯缓行（简单：敌对攻击 ×0.6，生命 ×0.8）",
            "sets_flag": "svs_difficulty=easy",
            "response_preview": "残界的褶皱对你网开一面，你有更宽裕的时间熟悉刀剑架势。",
            "never_locks_mainline": True,
        },
        {
            "option_id": "diff_normal",
            "label": "残界本相（普通：攻击 ×1.0，生命 ×1.0，推荐）",
            "sets_flag": "svs_difficulty=normal",
            "response_preview": "遗失版本原本的模样，每一分准备与每一发炮火都有回响。",
            "never_locks_mainline": True,
        },
        {
            "option_id": "diff_hard",
            "label": "深褶死斗（困难：敌对攻击 ×2.0，生命 ×1.5，掉落更丰厚）",
            "sets_flag": "svs_difficulty=hard",
            "response_preview": "所有折叠时代的恶意一并苏醒，胜者亦将撬出更丰厚战利品。",
            "never_locks_mainline": True,
        },
    ],
    "E6_A07": [
        {
            "option_id": "shenmo_curious",
            "label": "“‘接上了’是什么意思？这地方的地形会自己拼起来？”",
            "sets_flag": "svs_tone=curious",
            "response_preview": "沈默：“不是地形在走，是那些早该结束的日子舍不得散，全都折压到我们头上了。”",
            "never_locks_mainline": True,
        },
        {
            "option_id": "shenmo_pragmatic",
            "label": "“我对怪谈没兴趣。给我火种和路标，怎么活我自己算。”",
            "sets_flag": "svs_tone=pragmatic",
            "response_preview": "沈默：“也好。拿好火种——只要村里的灯还亮着，炉子和交易台就一直为你开门。”",
            "never_locks_mainline": True,
        },
    ],
    "E6_A10": [
        {
            "option_id": "sym_deal",
            "label": "“你钻进我身体里，是想吃掉我，还是想做笔交易？”",
            "sets_flag": "svs_sym_stance=deal",
            "response_preview": "异物：“你去猎杀硬骨头，我替你扛住腐烂——至于以后谁说了算，看你活到哪一天。”",
            "never_locks_mainline": True,
        },
        {
            "option_id": "sym_dominate",
            "label": "“不管你是什么，待在我体内就得按我的规矩来。”",
            "sets_flag": "svs_sym_stance=dominate",
            "response_preview": "异物：“好脾气。希望你的刀，和你的嘴一样硬。”",
            "never_locks_mainline": True,
        },
    ],
    "E6_V6_AFTER_M06": [
        {
            "option_id": "core_defense",
            "label": "“先稳住防线，优先升级据点炮塔核心。”",
            "sets_flag": "svs_golem_choice=defense",
            "response_preview": "红铁：“有脑子！防线立住了，后面再去搓第二枚核心建研究台也不迟。”",
            "never_locks_mainline": True,
        },
        {
            "option_id": "core_research",
            "label": "“直接开研究台，解锁旧文明高阶军工图纸。”",
            "sets_flag": "svs_golem_choice=research",
            "response_preview": "红铁：“野心不小！图纸和工位我都给你架好，剩下材料咱一步步凑。”",
            "never_locks_mainline": True,
        },
    ],
    "E6_V6_AFTER_M20": [
        {
            "option_id": "303_trace",
            "label": "“（对零号罗盘）别管干扰，反向锁死红字信道的源头！”",
            "sets_flag": "svs_303_taunt=false",
            "response_preview": "零号罗盘锁定异常信道；回村红铁触发紧急催战台词。",
            "never_locks_mainline": True,
        },
        {
            "option_id": "303_taunt",
            "label": "“（冷笑）省得我满世界找你。信道别关，我这就过去拆了你。”",
            "sets_flag": "svs_303_taunt=true",
            "response_preview": "记录挑衅标记，击败实体 303 后在红铁处解锁专属调侃台词。",
            "never_locks_mainline": True,
        },
    ],
}

# Realignment of dependencies in v6
REVISED_DEPS = {
    # Stage 2 parallel diamond: M04..M07 open in parallel after E6_V6_BORDER
    "E6_V6_ORDER_M04": ("all", ["E6_V6_BORDER"]),
    "E6_V6_ORDER_M05": ("all", ["E6_V6_BORDER"]),
    "E6_V6_ORDER_M06": ("all", ["E6_V6_BORDER"]),
    "E6_V6_ORDER_M07": ("all", ["E6_V6_BORDER"]),
    # M08 Captain Cornelia (truth reveal) converges all 4 Stage 2 branches
    "E6_V6_ORDER_M08": ("all", ["E6_V6_AFTER_M04", "E6_V6_AFTER_M05", "E6_V6_AFTER_M06", "E6_V6_AFTER_M07"]),
    # Stage 3 dual-branch parallel: M09 opens both Ember (M10-12) and Refusal Kings (M14-16)
    "E6_V6_BRIEF4": ("all", ["E6_V6_AFTER_M09"]),
    # M13 moved to bounty S25; M14 attaches cleanly to E6_V6_HOSPITAL; S25 unlocks after E6_V6_HOSPITAL
    "E6_V6_ORDER_M14": ("all", ["E6_V6_HOSPITAL"]),
    "E6_V6_ORDER_M13": ("all", ["E6_V6_HOSPITAL"]),
    # M17 converges Ember end + Refusal Kings end
    "E6_V6_ORDER_M17": ("all", ["E6_V6_FIRE_END", "E6_V6_AFTER_M16"]),
    # Collector T0 no longer depends on migrated M13
    "E6_C_T0": ("all", ["E6_C_T1", "E6_V6_AFTER_M09"]),
    # Stage 4: M19 moved to bounty S26; M20 follows M18
    "E6_V6_ORDER_M20": ("all", ["E6_V6_AFTER_M18"]),
    "E6_V6_ORDER_M19": ("all", ["E6_V6_AFTER_M18"]),
    # M21 moved to bounty S27; M22 follows LB02 Entity 303
    "E6_V6_ORDER_M22": ("all", ["E6_LB_ENTITY_303_AFTER"]),
    "E6_V6_ORDER_M21": ("all", ["E6_LB_ENTITY_303_AFTER"]),
    # Hunts: decouple forced single-chain S03->S19 into thematic sub-groups
    "E6_V4_S03": ("all", ["E6_V6_HUNT_ROOT"]),
    "E6_V4_S04": ("all", ["E6_V6_HUNT_ROOT"]),
    "E6_V4_S05": ("all", ["E6_V6_HUNT_ROOT"]),
    "E6_V4_S06": ("all", ["E6_V6_HUNT_ROOT"]),
    "E6_V4_S07": ("all", ["E6_V6_HUNT_ROOT"]),
    "E6_V4_S08": ("all", ["E6_V6_HUNT_ROOT"]),
    "E6_HUNT_ignis": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE1"]),
    "E6_HUNT_scylla": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE1"]),
    "E6_HUNT_leviathan": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE1"]),
    "E6_HUNT_harbinger": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE1"]),
    "E6_HUNT_remnant": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE1"]),
    "E6_HUNT_monstrosity": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE1"]),
    "E6_HUNT_ender_guardian": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE2"]),
    "E6_V4_S16": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE2"]),
    "E6_V4_S17": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE2"]),
    "E6_V4_S18": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE2"]),
    "E6_V4_S19": ("all", ["E6_V6_HUNT_ROOT", "E6_V4_PHASE2"]),
    # Souls: all 5 open in parallel from E6_V6_SOUL_ROOT (dual-pool random summon tickets)
    "E6_SOUL_boss_gundyr": ("all", ["E6_V6_SOUL_ROOT"]),
    "E6_SOUL_boss_artorias": ("all", ["E6_V6_SOUL_ROOT"]),
    "E6_SOUL_boss_gael": ("all", ["E6_V6_SOUL_ROOT"]),
    "E6_V4_S23": ("all", ["E6_V6_SOUL_ROOT"]),
    "E6_V4_S24": ("all", ["E6_V6_SOUL_ROOT"]),
}

ARENA_SLOTS = {
    "E6_V4_M08": ("cornelia", "aquamirae:captain_cornelia"),
    "E6_V4_M16": ("melkor", "souls_like_bosses:melkor"),
    "E6_V4_M22": ("nightlord", "souls_like_bosses:nightlord"),
}

BOUNTY_KEYS = {
    "E6_V6_ORDER_M13", "E6_V4_M13", "E6_V6_AFTER_M13",
    "E6_V6_ORDER_M19", "E6_V4_M19", "E6_V6_AFTER_M19",
    "E6_V6_ORDER_M21", "E6_V4_M21", "E6_V6_AFTER_M21",
    "E6_B05", "E6_B06", "E6_B07", "E6_B08",
}

MIGRATED_BOUNTY_KEYS = {
    "E6_V6_ORDER_M13", "E6_V4_M13", "E6_V6_AFTER_M13",
    "E6_V6_ORDER_M19", "E6_V4_M19", "E6_V6_AFTER_M19",
    "E6_V6_ORDER_M21", "E6_V4_M21", "E6_V6_AFTER_M21",
}

CATALOG_CHAPTERS = {"arsenal_t2", "arsenal_t1", "arsenal_t0", "curios"}

# Clean legacy text in all non-arsenal fields
FORBIDDEN_REPLACEMENTS = [
    ("天外四客", "名册之外"),
    ("天外来客", "名册之外"),
    ("天外生命", "异质共生体"),
    ("天外之声", "异物低语"),
    ("天外之力", "共生之力"),
    ("天基总攻", "母巢总攻"),
    ("天基打击", "重火力打击"),
    ("天基武库", "旧世重火力武库"),
    ("天基", "重火力"),
    ("终焉君王", "旧世诸王"),
    ("先行者", "过客"),
    ("战地手册", "残界手册"),
    ("守夜人", "执灯人"),
    ("向你宣誓效忠的臣民", "与火种共守据点的幸存者"),
]


def clean_v6_text(text: str) -> str:
    for old, new in FORBIDDEN_REPLACEMENTS:
        text = text.replace(old, new)
    return text


def slug_from_ftb_key(key: str) -> str:
    return key.lower()


def classify_quest(q: dict) -> tuple[str, str]:
    key = q["key"]
    ch = q["chapter"]
    if ch in CATALOG_CHAPTERS:
        return "catalog", "catalog"
    if key in BOUNTY_KEYS:
        return "bounty", "bounty"
    if ch in ("start", "departure", "journey", "fire", "front", "counterattack", "finale"):
        if q.get("optional", False):
            return "side", "side"
        return "main", "main"
    if ch == "military" and not q.get("optional", True):
        # E6_V4_FIRE and E6_V4_STRIKE are mandatory preconditions for E6_V4_M25 in FTB v6.1
        return "main", "military"
    if ch in ("collector", "smith", "dragon", "symbiote"):
        return "side", "specialization"
    if ch == "military":
        return "side", "military"
    if ch == "manual":
        return "side", "manual"
    return "side", "side"


def make_v6_id(q: dict) -> str:
    key = q["key"]
    ch = q["chapter"]
    bucket, cat = classify_quest(q)
    if bucket == "main":
        act = CHAPTER_V6_META[ch]["act"]
        return f"v6:main/{act}/{slug_from_ftb_key(key)}"
    if bucket == "bounty":
        sub = "repositioned_bounty" if key in MIGRATED_BOUNTY_KEYS else "cycles"
        return f"v6:bounty/{sub}/{slug_from_ftb_key(key)}"
    if bucket == "catalog":
        return f"v6:catalog/{ch}/{slug_from_ftb_key(key)}"
    return f"v6:side/{ch}/{slug_from_ftb_key(key)}"


def determine_availability(q: dict) -> tuple[str, str | None]:
    key = q["key"]
    avail = q.get("availability", "wired")
    if key in ARENA_SLOTS:
        return "designated_arena", "自然生成已禁用，开放后通过主世界指定磁石场地重复挑战（svs_challenges.js）"
    if key.startswith("E6_LB_") and ("VICTORY" in key or "RITUAL" in key or "ORDER" in key or "AFTER" in key):
        return "pending_mod_install", "Legendary Bosses JAR 尚未独立安装验收（见 docs/Legendary_Bosses_审查与入包_2026-10-18.md）"
    if avail == "pending":
        target = q["tasks"][0].get("target", "") if q.get("tasks") else ""
        return "pending_mechanic", f"底层事件/胜利判定尚待实装与验收：{target}"
    return "wired", None


def determine_attribution(q: dict, avail: str) -> tuple[str, list[str]]:
    key = q["key"]
    tasks = q.get("tasks", [])
    excluded = []
    if key == "E6_V4_M02":
        excluded = ["monsterexpansion:rakoth 附属部位实体"]
    elif key == "E6_V4_M03":
        excluded = ["jerotesvillage:duneshockler_part"]
    elif key in ("E6_V4_M04", "E6_V4_M05"):
        excluded = ["jerotesvillage:boss_show_entity"]
    elif key == "E6_V4_S02":
        excluded = ["bloodandmadness:father_gascoigne（一阶段人形退场不算完整胜利）"]
    elif key == "E6_V4_M25":
        excluded = ["普通野外击杀 spore:proto"]
    elif key == "E6_V4_M26":
        excluded = ["大圣一阶段倒地或形态移除"]

    if key in ARENA_SLOTS:
        return "指定场地磁石召唤 + FTB KillTask 队内击杀判定；可重复挑战不限次", excluded
    if avail == "pending_mod_install":
        return "原生最终胜利进度（advancement）授予仍追踪 Boss 血条的玩家；需先独立安装 Legendary Bosses", excluded
    if avail == "pending_mechanic":
        return "待事件/胜利桥接实装；严格禁止以 Checkmark 手动跳过替代", excluded
    if not tasks:
        return "已配置完成判定", excluded
    t0 = tasks[0]
    kind = t0.get("kind")
    if kind == "kill":
        return "FTB KillTask 队内单实体击杀判定", excluded
    if kind == "bridge":
        bt = t0.get("target")
        if bt in ("hostile_kills", "spore_kills", "spore_elite", "hunting_kill"):
            return "SvsDamageHelper.attackerOf 精确致命归因（排除环境/炮塔误计）", excluded
        if bt == "catalog_count":
            return "svs_quests_bridge 唯一已鉴定种类计数（不扣原物、同名不累加）", excluded
        return f"svs_quests_bridge 实时状态桥接（target={bt}）", excluded
    if kind == "advancement":
        return "Minecraft / 模组原生进度触发（advancement）", excluded
    if kind == "item":
        return "背包持有/提交检查（consume=False 仅检验不消耗）", excluded
    if kind == "structure":
        return "到达指定世界结构（structure）触发", excluded
    return "玩家阅读确认（checkmark）", excluded


def build_rewards(q: dict) -> dict:
    key = q["key"]
    items = []
    for entry in q.get("items", []):
        if isinstance(entry, list) and len(entry) >= 2:
            items.append({"item": entry[0], "count": int(entry[1]), "recipient": "personal"})
        elif isinstance(entry, dict):
            items.append({**entry, "recipient": "personal"})
    choices = list(q.get("select_rewards", []))
    if q.get("choice"):
        choices.append("svs:difficulty_three_tier")
    gamestages = [q["stage"]] if q.get("stage") else []
    rep = "first_time_only"
    if key in ("E6_B06", "E6_B08"):
        rep = "first_time_only"
    elif not items and not choices and not q.get("xp", 0) and not gamestages:
        rep = "none"
    return {
        "personal_items": items,
        "choice_tables": choices,
        "team_rewards": ["队伍共享任务完成记录与后续章节/场地解锁权限"] if not q.get("optional", False) else ["队伍共享任务进度记录"],
        "xp": int(q.get("xp", 0)),
        "gamestages": gamestages,
        "repeatability": rep,
    }


def extract_encounter_group(key: str) -> str | None:
    for prefix in ("E6_V6_ORDER_", "E6_V6_AFTER_", "E6_V4_"):
        if key.startswith(prefix):
            tail = key[len(prefix):]
            if tail.startswith("M") and tail[1:].isdigit():
                return tail
    if key.startswith("E6_LB_"):
        parts = key.split("_")
        if len(parts) >= 3:
            if parts[2] == "ENTITY":
                return "LB02"
            return {"HEROBRINE": "LB01", "NULL": "LB03", "NOTCH": "LB04"}.get(parts[2])
    return None


def main() -> None:
    qb = json.loads(QB_PATH.read_text(encoding="utf-8"))
    idmap_list = json.loads(IDMAP_PATH.read_text(encoding="utf-8"))
    idmap = {e["key"]: e for e in idmap_list}
    rankings = json.loads(RANKINGS_PATH.read_text(encoding="utf-8"))
    rank_by_id = {e["id"]: e for e in rankings.get("entries", [])}

    ftb_by_key = {q["key"]: q for q in qb["quests"]}
    v6_id_by_ftb = {k: make_v6_id(q) for k, q in ftb_by_key.items()}

    # Build chapters.json
    chapters_out = []
    ch_counts = Counter(q["chapter"] for q in qb["quests"])
    for idx, ch in enumerate(qb["chapters"]):
        ck = ch["key"]
        meta = CHAPTER_V6_META[ck]
        chapters_out.append({
            "chapter_key": ck,
            "order": idx,
            "group": ch["group"],
            "act": meta["act"],
            "title_v6": meta["title_v6"],
            "title_ftb_v61": ch["title"],
            "track_ownership": meta["track"],
            "intro_v6": meta["intro"],
            "emblem_icon": f"docs/content_v6/art/icons/16x16/emblem_{meta['emblem']}.png",
            "banner_image": f"docs/content_v6/art/covers/ftb_banners/banner_{ck}.png",
            "quest_count_v61": ch_counts[ck],
        })

    main_quests = []
    side_quests = []
    bounty_quests = []
    catalog_index = []
    mapping_records = []

    all_nodes_by_id: dict[str, dict] = {}

    for q in qb["quests"]:
        key = q["key"]
        ch = q["chapter"]
        bucket, category = classify_quest(q)
        v6_id = v6_id_by_ftb[key]
        m_entry = idmap[key]

        legacy_deps = list(q.get("deps", []))
        if key in REVISED_DEPS:
            prereq_mode, new_dep_ftb_keys = REVISED_DEPS[key]
            mig_status = "migrated_main_to_bounty" if key in MIGRATED_BOUNTY_KEYS else "realigned_v6"
        else:
            prereq_mode = "any" if q.get("dependency") == "any" else "all"
            new_dep_ftb_keys = legacy_deps
            mig_status = "migrated_main_to_bounty" if key in MIGRATED_BOUNTY_KEYS else "direct"

        prereq_v6_ids = [v6_id_by_ftb[d] for d in new_dep_ftb_keys]

        avail, blocker_reason = determine_availability(q)
        attr_rule, excluded_targets = determine_attribution(q, avail)

        override = V6_TEXT_OVERRIDES.get(key, {})
        raw_text = q.get("text", [])
        title = override.get("title") or clean_v6_text(q["title"])
        subtitle = override.get("subtitle") or clean_v6_text(q.get("subtitle", ""))
        summary = override.get("summary") or (clean_v6_text(raw_text[0]) if raw_text else title)
        narrative_lines = override.get("narrative_lines") or [clean_v6_text(line) for line in raw_text]

        objectives = []
        for idx, t in enumerate(q.get("tasks", [])):
            tkind = t.get("kind", "checkmark")
            ttarget = str(t.get("target", ""))
            tcount = int(t.get("count", 1))
            bridge_key = ttarget if tkind == "bridge" else None
            if key in ARENA_SLOTS and tkind == "kill":
                obj_type = "arena_challenge"
                notes = f"指定场地 {ARENA_SLOTS[key][0]}（开放后于主世界绑定磁石可重复召唤）"
            else:
                obj_type = tkind
                notes = None
            objectives.append({
                "type": obj_type,
                "target": ttarget,
                "count": tcount,
                "consume": t.get("consume", False if tkind == "item" else None),
                "bridge_key": bridge_key,
                "notes": notes,
            })

        req_stages = []
        for d in new_dep_ftb_keys:
            if ftb_by_key[d].get("stage"):
                req_stages.append(ftb_by_key[d]["stage"])

        dim = None
        if key in ("E6_C10", "E6_C11", "E6_C13", "E6_C14", "E6_C15"):
            dim = "jerotesvillage:second_round_world"
        elif key in ("E6_HUNT_ender_guardian", "E6_V4_S18"):
            dim = "minecraft:the_end"
        elif key in ("E6_V4_M10", "E6_V4_M11", "E6_V4_M12", "E6_V4_S17"):
            dim = "minecraft:the_nether / overworld_fault"
        else:
            dim = "minecraft:overworld"

        node = {
            "id": v6_id,
            "category": category,
            "chapter": ch,
            "act": CHAPTER_V6_META[ch]["act"],
            "title": title,
            "subtitle": subtitle,
            "summary": summary,
            "narrative_lines": narrative_lines,
            "optional": bool(q.get("optional", False)) if key not in MIGRATED_BOUNTY_KEYS else True,
            "encounter_group": extract_encounter_group(key),
            "boss_slot": ("S25" if key == "E6_V4_M13" else "S26" if key == "E6_V4_M19" else "S27" if key == "E6_V4_M21" else q.get("boss_slot")),
            "boss_entity": q.get("boss_entity"),
            "prerequisites": prereq_v6_ids,
            "prerequisite_mode": prereq_mode,
            "unlock_conditions": {
                "required_quests": prereq_v6_ids,
                "required_stages": req_stages,
                "dimension": dim,
                "availability": avail,
                "blocker_reason": blocker_reason,
                "never_gated_by_optional": bucket == "main",
            },
            "objectives": objectives,
            "npc_dialogues": DIALOGUE_BINDINGS.get(key, []),
            "branch_options": BRANCH_OPTIONS_BY_KEY.get(key, []),
            "completion_conditions": {
                "attribution_rule": attr_rule,
                "excluded_targets": excluded_targets,
                "team_shared": True,
                "manual_skip_allowed": False,
            },
            "rewards": build_rewards(q),
            "next_quests": [],
            "ftb_v61_mapping": {
                "ftb_keys": [key],
                "ftb_quest_ids": [m_entry["quest_id"]],
                "ftb_task_ids": list(m_entry.get("task_ids", [])),
                "migration_status": mig_status,
                "legacy_deps": [v6_id_by_ftb[d] for d in legacy_deps],
            },
            "arc_quest_ir": {
                "ir_version": "svs-arc-ir-1.0",
                "track_hud_title": title,
                "hud_priority": "critical" if key.startswith("E6_LB_") or key in ("E6_V4_M25", "E6_V4_M26") else ("main" if bucket == "main" else ("bounty" if bucket == "bounty" else "side")),
                "marker_hint": subtitle or None,
                "auto_advance_on_kill": any(o["type"] in ("kill", "arena_challenge", "advancement") for o in objectives),
            },
        }

        if bucket == "catalog":
            # Enrich catalog item metadata from rankings
            target_items = [t.get("target") for t in q.get("tasks", []) if t.get("kind") == "item"]
            r_meta = rank_by_id.get(target_items[0], {}) if target_items else {}
            node["catalog_meta"] = {
                "tier": r_meta.get("tier") or ("T2" if ch == "arsenal_t2" else "T1" if ch == "arsenal_t1" else "T0" if ch == "arsenal_t0" else "RELIC"),
                "kind": r_meta.get("kind") or ("curio" if ch == "curios" else "equipment"),
                "item_ids": target_items,
            }
            catalog_index.append(node)
        elif bucket == "main":
            main_quests.append(node)
        elif bucket == "bounty":
            bounty_quests.append(node)
        else:
            side_quests.append(node)

        all_nodes_by_id[v6_id] = node
        mapping_records.append({
            "ftb_key": key,
            "ftb_quest_id": m_entry["quest_id"],
            "ftb_task_ids": list(m_entry.get("task_ids", [])),
            "ftb_chapter": ch,
            "v6_id": v6_id,
            "v6_bucket": bucket,
            "migration_status": mig_status,
            "availability": avail,
        })

    # Add new v6 nodes (zero fake FTB IDs, clearly marked new_v6_node)
    new_v6_nodes = [
        {
            "id": "v6:main/stage1/saints_dragon_ecology",
            "category": "main",
            "chapter": "departure",
            "act": "stage_1",
            "title": "生态篇 · 未受腐败的古翼",
            "subtitle": "蓑鲉龙 / 噬焰龙观察与契约线索",
            "summary": "在菌潮肆虐的残界里，古老的龙类似乎从未登上腐败的食谱。前往高崖与林冠观察蓑鲉龙与噬焰龙（可驯养骑乘或正面狩猎，绝不强制击杀或卡主线）。",
            "narrative_lines": [
                "零号罗盘发现这些古老天空物种似乎置身于时代折叠的喧嚣之外。",
                "若选择驯服并乘龙巡视断层，可同时接通【狩龙人 · 古翼契约】专精；不强求击杀已认主伙伴。",
            ],
            "optional": True,
            "encounter_group": None,
            "boss_slot": "ECOLOGY",
            "boss_entity": "saintsdragons:volitans",
            "prerequisites": [v6_id_by_ftb["E6_V6_AFTER_M03"]],
            "prerequisite_mode": "all",
            "unlock_conditions": {
                "required_quests": [v6_id_by_ftb["E6_V6_AFTER_M03"]],
                "required_stages": [],
                "dimension": "minecraft:overworld",
                "availability": "wired",
                "blocker_reason": None,
                "never_gated_by_optional": True,
            },
            "objectives": [
                {
                    "type": "dialogue",
                    "target": "SPEC-DRAGON-START",
                    "count": 1,
                    "consume": None,
                    "bridge_key": None,
                    "notes": "与零号罗盘同步古翼生态档案，可自由决定驯养或狩猎",
                }
            ],
            "npc_dialogues": [{"dialogue_id": "SPEC-DRAGON-START", "speaker_id": "svs:npc_compass0", "trigger": "on_accept"}],
            "branch_options": [],
            "completion_conditions": {
                "attribution_rule": "阅读档案或完成任意一次圣龙观察/交互；绝不强制击杀",
                "excluded_targets": ["已驯服伙伴（严禁要求击杀）"],
                "team_shared": True,
                "manual_skip_allowed": False,
            },
            "rewards": {
                "personal_items": [{"item": "kubejs:spore_coin", "count": 8, "recipient": "personal"}],
                "choice_tables": [],
                "team_rewards": ["解锁【狩龙人】古翼生态档案导览"],
                "xp": 25,
                "gamestages": [],
                "repeatability": "first_time_only",
            },
            "next_quests": [],
            "ftb_v61_mapping": {
                "ftb_keys": [],
                "ftb_quest_ids": [],
                "ftb_task_ids": [],
                "migration_status": "new_v6_node",
                "legacy_deps": [],
            },
            "arc_quest_ir": {
                "ir_version": "svs-arc-ir-1.0",
                "track_hud_title": "古翼观察 · 蓑鲉龙 / 噬焰龙",
                "hud_priority": "side",
                "marker_hint": "荒野高崖与苍穹生态线索",
                "auto_advance_on_kill": False,
            },
        },
        {
            "id": "v6:bounty/cycles/dual_pool_summon_tickets",
            "category": "bounty",
            "chapter": "cycles",
            "act": "reference",
            "title": "悬赏双池 · 24h 首胜随机召唤券",
            "subtitle": "日课池与悬赏池独立计时",
            "summary": "混乱的旧封印石已彻底禁用；现通过【日课池】与【悬赏池】两池独立运作，每队每池每滚动 24 小时首胜各奖 1 张魂系随机召唤券。",
            "narrative_lines": [
                "两池互不挤压，用于开启 S20–S24 魂系回响残页的独立切磋。",
            ],
            "optional": True,
            "encounter_group": None,
            "boss_slot": None,
            "boss_entity": None,
            "prerequisites": [v6_id_by_ftb["E6_B05"]],
            "prerequisite_mode": "all",
            "unlock_conditions": {
                "required_quests": [v6_id_by_ftb["E6_B05"]],
                "required_stages": [],
                "dimension": "minecraft:overworld",
                "availability": "pending_mechanic",
                "blocker_reason": "依赖 DailyBoss/SkyArena 完整场次成功信号实装（Q09 双池规则已定稿）",
                "never_gated_by_optional": True,
            },
            "objectives": [
                {"type": "pending", "target": "svs:dual_pool_24h_first_win_ticket", "count": 1, "consume": None, "bridge_key": None, "notes": "每队每池滚动24h首胜1券"}
            ],
            "npc_dialogues": [{"dialogue_id": "BOUNTY-DUAL-POOL", "speaker_id": "svs:npc_compass0", "trigger": "on_accept"}],
            "branch_options": [],
            "completion_conditions": {
                "attribution_rule": "日课池/悬赏池各自每队每滚动 24 小时首胜发放 1 张随机召唤券",
                "excluded_targets": ["slu 封印石（已禁用）"],
                "team_shared": True,
                "manual_skip_allowed": False,
            },
            "rewards": {
                "personal_items": [],
                "choice_tables": [],
                "team_rewards": ["随机魂系 Boss 召唤券 ×1 / 池 / 24h"],
                "xp": 40,
                "gamestages": [],
                "repeatability": "repeatable_cooldown_24h",
            },
            "next_quests": [],
            "ftb_v61_mapping": {"ftb_keys": [], "ftb_quest_ids": [], "ftb_task_ids": [], "migration_status": "new_v6_node", "legacy_deps": []},
            "arc_quest_ir": {
                "ir_version": "svs-arc-ir-1.0",
                "track_hud_title": "双池随机召唤券 · 24h 首胜",
                "hud_priority": "bounty",
                "marker_hint": "日课池 / 悬赏池独立结算",
                "auto_advance_on_kill": False,
            },
        },
        {
            "id": "v6:bounty/cycles/spore_cleanup_repeat",
            "category": "bounty",
            "chapter": "cycles",
            "act": "reference",
            "title": "循环悬赏 · 削薄菌潮前线",
            "subtitle": "日常真菌与 SLU 残魂回收",
            "summary": "在据点围城间隙主动出击清剿 spore 真菌与回响敌对体，按精确致命击杀回收真菌残魂并缓解共生体压力。",
            "narrative_lines": [
                "精确致命击杀 SLU 敌对生物稳定掉落 1 枚真菌残魂；在共生体狩猎状态下击杀真菌享额外信赖与耐力回报。",
            ],
            "optional": True,
            "encounter_group": None,
            "boss_slot": None,
            "boss_entity": None,
            "prerequisites": [v6_id_by_ftb["E6_A12"]],
            "prerequisite_mode": "all",
            "unlock_conditions": {
                "required_quests": [v6_id_by_ftb["E6_A12"]],
                "required_stages": ["svs_stage1_prologue"],
                "dimension": "minecraft:overworld",
                "availability": "wired",
                "blocker_reason": None,
                "never_gated_by_optional": True,
            },
            "objectives": [
                {"type": "bridge", "target": "spore_kills", "count": 20, "consume": None, "bridge_key": "spore_kills", "notes": "SvsDamageHelper.attackerOf 精确致命归因"}
            ],
            "npc_dialogues": [{"dialogue_id": "BOUNTY-SPORE-CLEANUP", "speaker_id": "svs:npc_hongtie", "trigger": "on_accept"}],
            "branch_options": [],
            "completion_conditions": {
                "attribution_rule": "玩家精确致命击杀 spore 实体；排除环境死亡与炮塔击杀",
                "excluded_targets": [],
                "team_shared": False,
                "manual_skip_allowed": False,
            },
            "rewards": {
                "personal_items": [{"item": "kubejs:spore_coin", "count": 12, "recipient": "personal"}],
                "choice_tables": [],
                "team_rewards": ["野外击杀原生掉落与共生狩猎回报按场次即时生效"],
                "xp": 30,
                "gamestages": [],
                "repeatability": "repeatable_unlimited_native",
            },
            "next_quests": [],
            "ftb_v61_mapping": {"ftb_keys": [], "ftb_quest_ids": [], "ftb_task_ids": [], "migration_status": "new_v6_node", "legacy_deps": []},
            "arc_quest_ir": {
                "ir_version": "svs-arc-ir-1.0",
                "track_hud_title": "循环悬赏 · 削薄菌潮",
                "hud_priority": "bounty",
                "marker_hint": "据点外围 / 感染设施",
                "auto_advance_on_kill": True,
            },
        },
        {
            "id": "v6:bounty/arenas/designated_arena_rematch",
            "category": "bounty",
            "chapter": "cycles",
            "act": "reference",
            "title": "指定场地 · 三王无限重战指南",
            "subtitle": "科妮莉亚 / Melkor / 暗夜领主",
            "summary": "船长科妮莉亚、Melkor 与暗夜领主均保持禁用自然生成；对应主线击杀任务开放或完成后，可随时回到主世界绑定磁石空手右击无限重复挑战。",
            "narrative_lines": [
                "输入 `/svs arena list` 查询主世界已绑定磁石坐标；重复挑战奖励以原模组 Boss 战利品为准。",
            ],
            "optional": True,
            "encounter_group": None,
            "boss_slot": "ARENA_REMATCH",
            "boss_entity": None,
            "prerequisites": [v6_id_by_ftb["E6_V6_ORDER_M08"]],
            "prerequisite_mode": "all",
            "unlock_conditions": {
                "required_quests": [v6_id_by_ftb["E6_V6_ORDER_M08"]],
                "required_stages": [],
                "dimension": "minecraft:overworld",
                "availability": "designated_arena",
                "blocker_reason": None,
                "never_gated_by_optional": True,
            },
            "objectives": [
                {"type": "arena_challenge", "target": "svs:arenas/cornelia|melkor|nightlord", "count": 1, "consume": None, "bridge_key": None, "notes": "主手空手右击绑定磁石，场地需 3x3 实心地面与 7 格净空，非和平模式"}
            ],
            "npc_dialogues": [{"dialogue_id": "BOUNTY-ARENA-REMATCH", "speaker_id": "svs:npc_compass0", "trigger": "on_accept"}],
            "branch_options": [],
            "completion_conditions": {
                "attribution_rule": "svs_challenges.js 校验唯一尝试标签死亡后解锁场地占用；重复击杀享原模组掉落",
                "excluded_targets": ["场外同类实体或上一场残留通知不解锁当前场地"],
                "team_shared": True,
                "manual_skip_allowed": False,
            },
            "rewards": {
                "personal_items": [],
                "choice_tables": [],
                "team_rewards": ["对应 Boss 原模组战利品无限重复获取通道"],
                "xp": 0,
                "gamestages": [],
                "repeatability": "repeatable_unlimited_native",
            },
            "next_quests": [],
            "ftb_v61_mapping": {"ftb_keys": [], "ftb_quest_ids": [], "ftb_task_ids": [], "migration_status": "new_v6_node", "legacy_deps": []},
            "arc_quest_ir": {
                "ir_version": "svs-arc-ir-1.0",
                "track_hud_title": "指定场地 · 三王可重复挑战",
                "hud_priority": "bounty",
                "marker_hint": "/svs arena list",
                "auto_advance_on_kill": False,
            },
        },
    ]

    for node in new_v6_nodes:
        all_nodes_by_id[node["id"]] = node
        if node["category"] == "main":
            main_quests.append(node)
        else:
            bounty_quests.append(node)

    # Populate next_quests symmetrically from prerequisites
    for nid, node in all_nodes_by_id.items():
        for pid in node["prerequisites"]:
            if pid in all_nodes_by_id and nid not in all_nodes_by_id[pid]["next_quests"]:
                all_nodes_by_id[pid]["next_quests"].append(nid)

    # Write outputs
    (OUT_DIR / "chapters.json").write_text(json.dumps({"schema_version": "v6-1.0", "chapters": chapters_out}, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "main_quests.json").write_text(json.dumps({"schema_version": "v6-1.0", "count": len(main_quests), "quests": main_quests}, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "side_quests.json").write_text(json.dumps({"schema_version": "v6-1.0", "count": len(side_quests), "quests": side_quests}, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "bounty_quests.json").write_text(json.dumps({"schema_version": "v6-1.0", "count": len(bounty_quests), "quests": bounty_quests}, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "catalog_index.json").write_text(json.dumps({"schema_version": "v6-1.0", "count": len(catalog_index), "quests": catalog_index}, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT_DIR / "ftb_v61_id_mapping.json").write_text(json.dumps({
        "schema_version": "v6-1.0",
        "source_revision": qb.get("content_revision"),
        "total_ftb_v61_quests": len(mapping_records),
        "new_v6_nodes": [n["id"] for n in new_v6_nodes],
        "migrated_main_to_bounty": sorted(MIGRATED_BOUNTY_KEYS),
        "mappings": mapping_records,
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Built Phase 1 quests: chapters={len(chapters_out)}, main={len(main_quests)}, side={len(side_quests)}, bounty={len(bounty_quests)}, catalog={len(catalog_index)}, total={len(all_nodes_by_id)}, ftb_mapped={len(mapping_records)}")


if __name__ == "__main__":
    main()
