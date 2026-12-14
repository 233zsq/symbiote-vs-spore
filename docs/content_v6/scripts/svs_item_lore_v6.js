// Opt-in SvS v6 物品氛围 Lore 客户端 Tooltip 脚本（KubeJS client_scripts）。
// 严格只附加 §7§o...§r 单行氛围文案，不修改任何物品数值或合成配方。
// 跳过尚未在 startup 注册的概念位物品：svs:concept_survey_tally, svs:concept_sage_seal
// Rhino 守则：不在控制流/try 块内部声明 const/let。
const SVS_LORE_ENTRIES = [
  {
    "id": "kubejs:spore_coin",
    "name": "真菌残魂",
    "lore": "§7§o从腐败手里抠出来的残余质能——残界里唯一不会过期的硬通货。§r"
  },
  {
    "id": "kubejs:fireseed_token",
    "name": "火种契印",
    "lore": "§7§o一小撮不肯熄灭的现实微光，把今天与明天牢牢钉在同一座村落里。§r"
  },
  {
    "id": "kubejs:refined_iron_ingot",
    "name": "精制铁锭",
    "lore": "§7§o经跨纪炉火反复锤去杂质的冷铁，勉强撑得起你在荒野挥出的第一刀。§r"
  },
  {
    "id": "kubejs:tempered_steel_billet",
    "name": "淬魔钢坯",
    "lore": "§7§o浸过旧世余烬与强敌骨灰的粗坯，只等铁砧赋予它名字。§r"
  },
  {
    "id": "kubejs:abyss_ingot",
    "name": "深渊合金锭",
    "lore": "§7§o把数个断裂纪元的重压锻进同一块金属里，连寒意都显得沉甸甸。§r"
  },
  {
    "id": "kubejs:broken_hero_blade",
    "name": "破损的英雄之刃",
    "lore": "§7§o前一个已死时代的断锋；它记不住主人的名字，却还记得怎么向前挥砍。§r"
  },
  {
    "id": "artifacts:universal_attractor",
    "name": "收藏家之记",
    "lore": "§7§o十几个时代终会合页，唯有刀架上的每一件，主人都叫得出来历。§r"
  },
  {
    "id": "artifacts:obsidian_skull",
    "name": "锻造师之记",
    "lore": "§7§o炉子不问零件来自哪一纪，只认你落下去的每一锤。§r"
  },
  {
    "id": "relics:hunter_belt",
    "name": "狩龙人之记",
    "lore": "§7§o它认下的是与你并肩乘风的契约，不是一张冷冰冰的收集表。§r"
  },
  {
    "id": "artifacts:cross_necklace",
    "name": "共生使之记",
    "lore": "§7§o走完这片折叠残界，两个不在名册上的家伙依然认得出彼此。§r"
  },
  {
    "id": "wom:ruine",
    "name": "废灭（毕业王权赏）",
    "lore": "§7§o归档令已撤回——接下来的纪元，由这把刃替你开篇。§r"
  },
  {
    "id": "cataclysm:the_incinerator",
    "name": "焚世炎刃（毕业王权赏）",
    "lore": "§7§o昔日用来焚尽天地的余火，如今只听新纪元执灯人调遣。§r"
  },
  {
    "id": "slu:moonlight_sword",
    "name": "暗月大剑（毕业王权赏）",
    "lore": "§7§o冰冷的月光越过消散的古战场，落在依然活着的掌心里。§r"
  },
  {
    "id": "legendarybosses:herobrine_greatsword",
    "name": "Herobrine 之刃",
    "lore": "§7§o白瞳在无云雷暴中留下的黑曜重刃——它审判过无数过期王朝，如今向名册之外低头。§r"
  },
  {
    "id": "legendarybosses:entity_303_scythe",
    "name": "实体 303 之镰",
    "lore": "§7§o浸透暗红篡改信号的异质长镰；再锋利的伪造指令，也切不断握刀之人的实感。§r"
  },
  {
    "id": "legendarybosses:entity_303_hood",
    "name": "实体 303 兜帽",
    "lore": "§7§o残存着微弱红字杂音的旧织物，戴上它仿佛能听见机械底层仍在低鸣的余波。§r"
  },
  {
    "id": "legendarybosses:creation_pickaxe",
    "name": "创世之镐",
    "lore": "§7§o造界者收起归档令后留下的第一块草地之证——不是为了称霸输出，而是为了亲手重塑新纪元。§r"
  },
  {
    "id": "monsterexpansion:rhyza_claw",
    "name": "锐爪兽利爪",
    "lore": "§7§o属于第一残页林线的凶悍撕裂爪；它教会了你不在名册里的第一课。§r"
  },
  {
    "id": "monsterexpansion:rakoth_carapace",
    "name": "岩壳巨兽甲片",
    "lore": "§7§o带着三万年前沉积岩纹的厚甲，最终成了村口炮塔最硬的底座。§r"
  },
  {
    "id": "jerotesvillage:tyrant_of_the_mountain_realm_helmet_plume",
    "name": "镇山大王羽冠",
    "lore": "§7§o一位早已亡国的山岭军阀，至死以为外面的世界还在向他交税。§r"
  },
  {
    "id": "jerotesvillage:serpon_credential",
    "name": "蛇龙执战凭证",
    "lore": "§7§o盖着数千年前封边印章的冷铁牌；戒严令随着执战者一同折断。§r"
  },
  {
    "id": "legendary_monsters:atmospheric_boots",
    "name": "大气之靴",
    "lore": "§7§o云端巨像停机前最后余温里剥出的机关战靴。§r"
  },
  {
    "id": "eeeabsmobs:guardian_axe",
    "name": "无名守卫者战斧",
    "lore": "§7§o连王朝国号都风化了，这柄巨斧却依然记得站哨的姿势。§r"
  },
  {
    "id": "aquamirae:frozen_key",
    "name": "冰海沉船残钥",
    "lore": "§7§o向四个方向航行一百四十日也驶不出浓雾——这把钥匙打开的是残界的真相。§r"
  },
  {
    "id": "block_factorys_bosses:knight_sword",
    "name": "下界骑士大剑",
    "lore": "§7§o焦土边境第一道死守火线的沉重钢刃，至今仍发着微烫。§r"
  },
  {
    "id": "irons_spellbooks:cinder_essence",
    "name": "原初余烬",
    "lore": "§7§o曾试图烧穿大地以绝腐败的疯狂余火，如今老实留在你的刃锋里。§r"
  },
  {
    "id": "dungeons_and_combat:oath_sword",
    "name": "冥骸誓剑",
    "lore": "§7§o以枯骨抗拒归档的亡王之誓——活人不必变成骸骨来逃避明天。§r"
  },
  {
    "id": "dungeons_and_combat:sunrise_sword",
    "name": "破晓之剑",
    "lore": "§7§o再耀眼的正午，也没有资格把今天锁死在昨天。§r"
  },
  {
    "id": "souls_like_bosses:spear_of_melkor",
    "name": "Melkor 之矛",
    "lore": "§7§o试图切碎时间逃避归档的狂徒遗物，枪尖尚带一丝时隙冷光。§r"
  },
  {
    "id": "cataclysm:cursium_ingot",
    "name": "咒翼灵锭",
    "lore": "§7§o凝结了无数过期时代不甘战魂的寒铁。§r"
  },
  {
    "id": "legendary_monsters:portal_shard",
    "name": "构造体传送碎片",
    "lore": "§7§o拆毁自律战争主脑时迸落的晶体，背面隐约闪着一丝赤红杂讯。§r"
  },
  {
    "id": "souls_like_bosses:dark_moon_greatsword",
    "name": "暗夜大剑",
    "lore": "§7§o永夜囚笼崩裂后坠落的冷冽大剑，剑身映出母巢边界的第一缕微光。§r"
  },
  {
    "id": "eeeabsmobs:ancient_drive_crystal",
    "name": "界域驱动晶",
    "lore": "§7§o边界巨门倒塌时震落的古代核心，往前一步便是绝对空白。§r"
  },
  {
    "id": "legendary_monsters:soul_great_sword",
    "name": "魂铸大剑（S25）",
    "lore": "§7§o守了数百年空门的圣骑留下的佩剑，门后早已没有敌人。§r"
  },
  {
    "id": "woc_remastered:zweiender",
    "name": "终末双手剑（S27）",
    "lore": "§7§o妄图屠尽所有断层独霸废界的狂王之剑，如今合进了抄录者的旧史。§r"
  }
]

ItemEvents.tooltip(event => {
  let entry = null
  for (let i = 0; i < SVS_LORE_ENTRIES.length; i++) {
    entry = SVS_LORE_ENTRIES[i]
    try {
      event.add(entry.id, Text.of(entry.lore))
    } catch (e) {
      // 可选模组（如尚未独立安装的 Legendary Bosses）未加载时静默跳过，不阻塞其余条目
    }
  }
})
