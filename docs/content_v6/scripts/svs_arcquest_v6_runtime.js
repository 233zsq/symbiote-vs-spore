// Opt-in Full v6 Arc Quest 1.0.9 运行时同步与演出桥接（AQ-3）。
// 职责：1) 注册 5 处指定场地自定义路标解析器；2) 只读同步 FTB v6.1 -> 30 条 Arc Quest 追踪条目；
//       3) 解锁 8 份系统指南与 10 篇残界文献；4) 非侵入式共生阶段/关键剧情单次演出触发。
// 严禁绕过 FTB 发放物品/经验或篡改击杀进度。
// Rhino 守则：不在控制流块或 try/catch 内声明 const/let。

const SVSAQ6_API = Java.loadClass('org.arcadia.arc_quest.api.ArcQuestAPI')
const SVSAQ6_DialogueReg = Java.loadClass('org.arcadia.arc_quest.dialogue.registry.DialogueRegistry')
const SVSAQ6_SessionMgr = Java.loadClass('org.arcadia.arc_quest.dialogue.runtime.DialogueSessionManager')
const SVSAQ6_PlayerMgr = Java.loadClass('org.arcadia.arc_quest.questplayer.ArcQuestPlayerManager')
const SVSAQ6_Progress = Java.loadClass('org.arcadia.arc_quest.quest.logic.QuestProgressHandler')
const SVSAQ6_Tracked = Java.loadClass('org.arcadia.arc_quest.quest.service.TrackedQuestService')
const SVSAQ6_Events = Java.loadClass('org.arcadia.arc_quest.quest.tracking.QuestEventManager')
const SVSAQ6_ResolvedTarget = Java.loadClass('org.arcadia.arc_quest.questmarker.api.ResolvedMarkTarget')
const SVSAQ6_GuideUnlock = Java.loadClass('org.arcadia.arc_quest.guide.runtime.GuideUnlockService')
const SVSAQ6_QuestFile = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
const SVSAQ6_Team = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')
const SVSAQ6_ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
const SVSAQ6_ServerPlayer = Java.loadClass('net.minecraft.server.level.ServerPlayer')

const SVSAQ6_ARENAS = ["rhyza", "duneshockler", "cornelia", "melkor", "nightlord"]
const SVSAQ6_SYS_GUIDES = ["svs:sys_01", "svs:sys_02", "svs:sys_03", "svs:sys_04", "svs:sys_05", "svs:sys_06", "svs:sys_07", "svs:sys_08"]
const SVSAQ6_QUESTS = [
  {
    "slot": "M01",
    "aqId": "svs:main_m01",
    "ftbId": "00061B759620BDF7",
    "objId": "svs:ftb_m01",
    "autoTrack": true,
    "guides": [
      "svs:doc_09"
    ],
    "autoDlg": null
  },
  {
    "slot": "M02",
    "aqId": "svs:main_m02",
    "ftbId": "000A9882E1873805",
    "objId": "svs:ftb_m02",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M03",
    "aqId": "svs:main_m03",
    "ftbId": "000213118878987A",
    "objId": "svs:ftb_m03",
    "autoTrack": true,
    "guides": [
      "svs:doc_01"
    ],
    "autoDlg": null
  },
  {
    "slot": "M04",
    "aqId": "svs:main_m04",
    "ftbId": "00054B88F777969D",
    "objId": "svs:ftb_m04",
    "autoTrack": true,
    "guides": [
      "svs:doc_02"
    ],
    "autoDlg": null
  },
  {
    "slot": "M05",
    "aqId": "svs:main_m05",
    "ftbId": "0009E4A256305D43",
    "objId": "svs:ftb_m05",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M06",
    "aqId": "svs:main_m06",
    "ftbId": "00062C0A2932E35C",
    "objId": "svs:ftb_m06",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M07",
    "aqId": "svs:main_m07",
    "ftbId": "000BABA0B393D702",
    "objId": "svs:ftb_m07",
    "autoTrack": true,
    "guides": [
      "svs:doc_04"
    ],
    "autoDlg": null
  },
  {
    "slot": "M08",
    "aqId": "svs:main_m08",
    "ftbId": "000A900672016711",
    "objId": "svs:ftb_m08",
    "autoTrack": true,
    "guides": [
      "svs:doc_03"
    ],
    "autoDlg": "svs:dlg_10"
  },
  {
    "slot": "M09",
    "aqId": "svs:main_m09",
    "ftbId": "000F36675E7E7730",
    "objId": "svs:ftb_m09",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M10",
    "aqId": "svs:main_m10",
    "ftbId": "000701E2BD6E9064",
    "objId": "svs:ftb_m10",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M11",
    "aqId": "svs:main_m11",
    "ftbId": "0003110B421EB269",
    "objId": "svs:ftb_m11",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M12",
    "aqId": "svs:main_m12",
    "ftbId": "000BFC82E80A6117",
    "objId": "svs:ftb_m12",
    "autoTrack": true,
    "guides": [
      "svs:doc_05"
    ],
    "autoDlg": null
  },
  {
    "slot": "M14",
    "aqId": "svs:main_m14",
    "ftbId": "00048EBF404EFAA8",
    "objId": "svs:ftb_m14",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M15",
    "aqId": "svs:main_m15",
    "ftbId": "0006A4870CF70D13",
    "objId": "svs:ftb_m15",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M16",
    "aqId": "svs:main_m16",
    "ftbId": "000ED841CCABAF85",
    "objId": "svs:ftb_m16",
    "autoTrack": true,
    "guides": [
      "svs:doc_06"
    ],
    "autoDlg": null
  },
  {
    "slot": "M17",
    "aqId": "svs:main_m17",
    "ftbId": "000C3C0DFAE93BDE",
    "objId": "svs:ftb_m17",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "LB01",
    "aqId": "svs:main_lb01",
    "ftbId": "0000C8A3B42A3254",
    "objId": "svs:ftb_lb01",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M18",
    "aqId": "svs:main_m18",
    "ftbId": "00081CE075F9D070",
    "objId": "svs:ftb_m18",
    "autoTrack": true,
    "guides": [
      "svs:doc_07"
    ],
    "autoDlg": null
  },
  {
    "slot": "M20",
    "aqId": "svs:main_m20",
    "ftbId": "0006A823642C5035",
    "objId": "svs:ftb_m20",
    "autoTrack": true,
    "guides": [],
    "autoDlg": "svs:dlg_16"
  },
  {
    "slot": "LB02",
    "aqId": "svs:main_lb02",
    "ftbId": "0004DE0294D1E4EC",
    "objId": "svs:ftb_lb02",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M22",
    "aqId": "svs:main_m22",
    "ftbId": "00092EB8968541DE",
    "objId": "svs:ftb_m22",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M23",
    "aqId": "svs:main_m23",
    "ftbId": "000AEA8B76A99D0D",
    "objId": "svs:ftb_m23",
    "autoTrack": true,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "M24",
    "aqId": "svs:main_m24",
    "ftbId": "000CAE16E2626CF1",
    "objId": "svs:ftb_m24",
    "autoTrack": true,
    "guides": [
      "svs:doc_08"
    ],
    "autoDlg": "svs:dlg_18"
  },
  {
    "slot": "LB03",
    "aqId": "svs:main_lb03",
    "ftbId": "000B445A2E66B056",
    "objId": "svs:ftb_lb03",
    "autoTrack": true,
    "guides": [],
    "autoDlg": "svs:bond_symbiote_hive_call"
  },
  {
    "slot": "M25",
    "aqId": "svs:main_m25",
    "ftbId": "0007F2E9945CCD17",
    "objId": "svs:ftb_m25",
    "autoTrack": true,
    "guides": [],
    "autoDlg": "svs:dlg_19b"
  },
  {
    "slot": "LB04",
    "aqId": "svs:main_lb04",
    "ftbId": "00023CECA0D0BC78",
    "objId": "svs:ftb_lb04",
    "autoTrack": true,
    "guides": [
      "svs:doc_10"
    ],
    "autoDlg": "svs:dlg_20a"
  },
  {
    "slot": "M26",
    "aqId": "svs:main_m26",
    "ftbId": "000459ED7F2EF366",
    "objId": "svs:ftb_m26",
    "autoTrack": true,
    "guides": [],
    "autoDlg": "svs:dlg_20b"
  },
  {
    "slot": "S25",
    "aqId": "svs:bounty_s25",
    "ftbId": "000F17C850CFBEB1",
    "objId": "svs:ftb_s25",
    "autoTrack": false,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "S26",
    "aqId": "svs:bounty_s26",
    "ftbId": "0004C1786843641E",
    "objId": "svs:ftb_s26",
    "autoTrack": false,
    "guides": [],
    "autoDlg": null
  },
  {
    "slot": "S27",
    "aqId": "svs:bounty_s27",
    "ftbId": "000791A8DD35F8FD",
    "objId": "svs:ftb_s27",
    "autoTrack": false,
    "guides": [],
    "autoDlg": null
  }
]

const SVSAQ6_TALK_MAP = {
  shenmo: 'svs:dlg_01',
  hongtie: 'svs:dlg_02',
  symbiote: 'svs:dlg_03',
  compass: 'svs:dlg_04',
  faceless: 'svs:dlg_14',
  hive_call: 'svs:bond_symbiote_hive_call'
}

const SVSAQ6_SYMBIOTE_STAGE_DLGS = {
  ATTACHED: 'svs:dlg_03',
  INTEGRATED: 'svs:bond_symbiote_integrated',
  COOPERATIVE: 'svs:bond_symbiote_cooperative',
  DOMINANT: 'svs:bond_symbiote_dominant'
}

const SVSAQ6_BOND_PROGRESSION = {
  shenmo: [
    { ftbId: '00023CECA0D0BC78', dlg: 'svs:bond_shenmo_act_3' },
    { ftbId: '000A900672016711', dlg: 'svs:bond_shenmo_act_2' },
    { ftbId: '00061B759620BDF7', dlg: 'svs:bond_shenmo_act_1' }
  ],
  hongtie: [
    { ftbId: '0004DE0294D1E4EC', dlg: 'svs:bond_hongtie_act_3' },
    { ftbId: '00081CE075F9D070', dlg: 'svs:bond_hongtie_act_2' },
    { ftbId: '000A9882E1873805', dlg: 'svs:bond_hongtie_act_1' }
  ],
  compass: [
    { ftbId: '00023CECA0D0BC78', dlg: 'svs:bond_compass0_act_3' },
    { ftbId: '000B445A2E66B056', dlg: 'svs:bond_compass0_act_2' },
    { ftbId: '000A900672016711', dlg: 'svs:bond_compass0_act_1' }
  ],
  faceless: [
    { ftbId: '000459ED7F2EF366', dlg: 'svs:bond_faceless_scribe_act_2' },
    { ftbId: '000B445A2E66B056', dlg: 'svs:bond_faceless_scribe_act_1' }
  ],
  symbiote: [
    { ftbId: '000B445A2E66B056', dlg: 'svs:bond_symbiote_hive_call' }
  ]
}

let svsaq6ResolversBound = false
let svsaq6Ticks = 0
let svsaq6Warnings = {}

function svsaq6Warn(key, err) {
  if (svsaq6Warnings[key]) return
  svsaq6Warnings[key] = true
  console.warn('[SVS-AQ6] ' + key + ': ' + err)
}

function svsaq6ResolveArena(arenaId, player) {
  let state = null
  if (!player) return null
  try {
    state = global.svsChallengeState ? global.svsChallengeState(player, arenaId) : null
    if (!state || !state.bound || state.completed) return null
    return SVSAQ6_ResolvedTarget.position(state.x + 0.5, state.y + 1.5, state.z + 0.5, 'minecraft:overworld')
  } catch (e) {
    svsaq6Warn('resolve_' + arenaId, e)
    return null
  }
}

function svsaq6EnsureResolvers() {
  let aid = ''
  if (svsaq6ResolversBound) return
  try {
    for (let i = 0; i < SVSAQ6_ARENAS.length; i++) {
      aid = SVSAQ6_ARENAS[i]
      SVSAQ6_API.registerMarkTargetResolver('svs:' + aid + '_site', ((idCopy) => (player, level, obj) => svsaq6ResolveArena(idCopy, player))(aid))
    }
    svsaq6ResolversBound = true
  } catch (e) {
    svsaq6Warn('bind_resolvers', e)
  }
}

function svsaq6OpenDialogue(player, treeId) {
  let reg = null, mgr = null, tree = null
  if (!(player instanceof SVSAQ6_ServerPlayer)) return 0
  try {
    reg = SVSAQ6_DialogueReg.INSTANCE
    mgr = SVSAQ6_SessionMgr.INSTANCE
    if (!reg || !mgr || mgr.isInDialogue(player)) return 0
    tree = reg.get(treeId)
    if (!tree) {
      player.tell('§c未找到对话树：' + treeId)
      return 0
    }
    mgr.startDialogue(player, tree)
    return 1
  } catch (e) {
    svsaq6Warn('open_' + treeId, e)
    return 0
  }
}

function svsaq6GrantGuide(guideSvc, player, gid, pd) {
  const key = 'svs_aq_guide_' + gid.replace(':', '_')
  if (pd.getBoolean(key)) return false
  pd.putBoolean(key, true)
  try {
    guideSvc.grant(player, new SVSAQ6_ResourceLocation(gid))
    return true
  } catch (e) {
    svsaq6Warn('guide_' + gid, e)
    return false
  }
}

function svsaq6SyncPlayer(player) {
  let file = null, team = null, aqPlayer = null, guideSvc = null, pd = null
  let row = null, q = null, canStart = false, isDone = false, active = false, done = false
  let triggeredDlg = false, gid = '', bond = '', stageDlg = '', autoKey = ''
  if (!(player instanceof SVSAQ6_ServerPlayer)) return null
  svsaq6EnsureResolvers()
  try {
    file = SVSAQ6_QuestFile.INSTANCE
    team = SVSAQ6_Team.get(player)
    aqPlayer = SVSAQ6_PlayerMgr.getOrCreate(player)
    if (!file || !team || !aqPlayer) return null
    pd = player.getPersistentData()
    guideSvc = new SVSAQ6_GuideUnlock()
    if (!pd.getBoolean('svs_aq_sys_guides')) {
      pd.putBoolean('svs_aq_sys_guides', true)
      for (let si = 0; si < SVSAQ6_SYS_GUIDES.length; si++) {
        svsaq6GrantGuide(guideSvc, player, SVSAQ6_SYS_GUIDES[si], pd)
      }
    }
    for (let qi = 0; qi < SVSAQ6_QUESTS.length; qi++) {
      row = SVSAQ6_QUESTS[qi]
      q = file.getQuest(file.getID(row.ftbId))
      if (!q) continue
      isDone = !!team.isCompleted(q)
      canStart = isDone || !!team.canStartTasks(q)
      if (!canStart) continue
      active = !!aqPlayer.isQuestActive(row.aqId)
      done = !!aqPlayer.isQuestCompleted(row.aqId)
      if (!active && !done) {
        if (SVSAQ6_Progress.acceptQuest(player, row.aqId)) {
          if (isDone) SVSAQ6_Events.notifyCustom(player, new SVSAQ6_ResourceLocation(row.objId), 1)
          else if (row.autoTrack) SVSAQ6_Tracked.trackIfAbsent(player, row.aqId)
        }
      } else if (active && !done && isDone) {
        SVSAQ6_Events.notifyCustom(player, new SVSAQ6_ResourceLocation(row.objId), 1)
      }
      if (isDone && row.guides && row.guides.length) {
        for (let gi = 0; gi < row.guides.length; gi++) {
          gid = row.guides[gi]
          svsaq6GrantGuide(guideSvc, player, gid, pd)
        }
      }
      if (isDone && row.autoDlg && !triggeredDlg) {
        autoKey = 'svs_aq_auto_' + row.autoDlg
        if (!pd.getBoolean(autoKey) && !SVSAQ6_SessionMgr.INSTANCE.isInDialogue(player)) {
          pd.putBoolean(autoKey, true)
          if (svsaq6OpenDialogue(player, row.autoDlg)) triggeredDlg = true
        }
      }
    }
    bond = String(pd.getString('svs_bond_applied'))
    stageDlg = SVSAQ6_SYMBIOTE_STAGE_DLGS[bond] || ''
    if (stageDlg && !triggeredDlg) {
      autoKey = 'svs_aq_auto_' + stageDlg
      if (!pd.getBoolean(autoKey) && !SVSAQ6_SessionMgr.INSTANCE.isInDialogue(player)) {
        pd.putBoolean(autoKey, true)
        svsaq6OpenDialogue(player, stageDlg)
      }
    }
    return { activeCount: SVSAQ6_QUESTS.length }
  } catch (e) {
    svsaq6Warn('sync_player', e)
    return null
  }
}

function svsaq6OpenBond(player, role) {
  const rules = SVSAQ6_BOND_PROGRESSION[role] || []
  const file = SVSAQ6_QuestFile.INSTANCE
  const team = SVSAQ6_Team.get(player)
  let chosen = SVSAQ6_TALK_MAP[role] || '', rule = null, q = null
  if (file && team) {
    for (let i = 0; i < rules.length; i++) {
      rule = rules[i]
      q = file.getQuest(file.getID(rule.ftbId))
      if (q && team.isCompleted(q)) {
        chosen = rule.dlg
        break
      }
    }
  }
  return chosen ? svsaq6OpenDialogue(player, chosen) : 0
}

function svsaq6Status(player) {
  let aqPlayer = null, completed = 0, active = 0, guides = 0, row = null
  if (!(player instanceof SVSAQ6_ServerPlayer)) return 0
  try {
    aqPlayer = SVSAQ6_PlayerMgr.getOrCreate(player)
    if (!aqPlayer) return 0
    for (let i = 0; i < SVSAQ6_QUESTS.length; i++) {
      row = SVSAQ6_QUESTS[i]
      if (aqPlayer.isQuestCompleted(row.aqId)) completed++
      else if (aqPlayer.isQuestActive(row.aqId)) active++
    }
    if (aqPlayer.getUnlockedGuides) guides = aqPlayer.getUnlockedGuides().size()
    player.tell('§6[SvS v6 Story] §a已完成追踪: ' + completed + '/' + SVSAQ6_QUESTS.length + ' | 进行中: ' + active + ' | 已解锁档案: ' + guides)
    return 1
  } catch (e) {
    svsaq6Warn('status', e)
    return 0
  }
}

ServerEvents.loaded(event => {
  svsaq6EnsureResolvers()
})

ServerEvents.tick(event => {
  svsaq6Ticks++
  if (svsaq6Ticks % 40 !== 0) return
  svsaq6EnsureResolvers()
  const players = event.server.getPlayers()
  for (let i = 0; i < players.size(); i++) {
    svsaq6SyncPlayer(players.get(i))
  }
})

// 随身呼唤零号罗盘：仅限【潜行 + 右键】探险家指南针触发，不干扰站立右键常规结构定位
ItemEvents.rightClicked('explorerscompass:explorerscompass', event => {
  if (!event.player || !event.player.isCrouching()) return
  if (svsaq6OpenBond(event.player, 'compass') > 0) event.cancel()
})

ServerEvents.commandRegistry(event => {
  const literal = name => event.commands.literal(name)
  const story = literal('story')
  const talk = literal('talk')
  Object.keys(SVSAQ6_TALK_MAP).forEach(role => {
    talk.then(literal(role).executes(ctx => ctx.source.player ? svsaq6OpenDialogue(ctx.source.player, SVSAQ6_TALK_MAP[role]) : 0))
  })
  const bond = literal('bond')
  Object.keys(SVSAQ6_BOND_PROGRESSION).forEach(role => {
    bond.then(literal(role).executes(ctx => ctx.source.player ? svsaq6OpenBond(ctx.source.player, role) : 0))
  })
  story.then(talk)
  story.then(bond)
  story.then(literal('sync').executes(ctx => ctx.source.player && svsaq6SyncPlayer(ctx.source.player) ? 1 : 0))
  story.then(literal('status').executes(ctx => ctx.source.player ? svsaq6Status(ctx.source.player) : 0))
  event.register(literal('svs').then(story))
})
