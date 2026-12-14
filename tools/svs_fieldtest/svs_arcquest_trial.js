// 仅随 Arc Quest 序章试装包（AQ-2）加载。
// 只读消费 FTB / svs_challenges 状态并同步 Arc Quest 表现层（对话、追踪 HUD、3D 路标），
// 严禁在此绕过 FTB 发放物品/经验奖励或伪造击杀进度。
const SVSAQ_API = Java.loadClass('org.arcadia.arc_quest.api.ArcQuestAPI')
const SVSAQ_DialogueReg = Java.loadClass('org.arcadia.arc_quest.dialogue.registry.DialogueRegistry')
const SVSAQ_SessionMgr = Java.loadClass('org.arcadia.arc_quest.dialogue.runtime.DialogueSessionManager')
const SVSAQ_PlayerMgr = Java.loadClass('org.arcadia.arc_quest.questplayer.ArcQuestPlayerManager')
const SVSAQ_Progress = Java.loadClass('org.arcadia.arc_quest.quest.logic.QuestProgressHandler')
const SVSAQ_Tracked = Java.loadClass('org.arcadia.arc_quest.quest.service.TrackedQuestService')
const SVSAQ_Events = Java.loadClass('org.arcadia.arc_quest.quest.tracking.QuestEventManager')
const SVSAQ_ResolvedTarget = Java.loadClass('org.arcadia.arc_quest.questmarker.api.ResolvedMarkTarget')
const SVSAQ_ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
const SVSAQ_ServerPlayer = Java.loadClass('net.minecraft.server.level.ServerPlayer')

const SVSAQ_ROLES = ['shenmo', 'hongtie', 'symbiote', 'compass']
const SVSAQ_ROLE_NAMES = {
  shenmo: '司灯人·沈默',
  hongtie: '红铁',
  symbiote: '体内异物',
  compass: '零号罗盘'
}
const SVSAQ_QUEST_ID = 'svs:trail_rhyza'
const SVSAQ_RESOLVER_ID = 'svs:rhyza_site'
const SVSAQ_CLEAR_ID = 'svs:m01_team_clear'

let svsaqResolverBound = false
let svsaqTicks = 0
let svsaqWarnings = {}

function svsaqWarn(key, err) {
  if (svsaqWarnings[key]) return
  svsaqWarnings[key] = true
  console.warn('[SVS-ArcQuest] ' + key + ': ' + err)
}

function svsaqResolveRhyza(player, level, customResolver) {
  let state = null
  if (!player) return null
  try {
    state = global.svsChallengeState ? global.svsChallengeState(player, 'rhyza') : null
    if (!state || !state.bound || state.completed) return null
    return SVSAQ_ResolvedTarget.position(state.x + 0.5, state.y + 1.5, state.z + 0.5, 'minecraft:overworld')
  } catch (e) {
    svsaqWarn('resolver', e)
    return null
  }
}

function svsaqEnsureResolver() {
  if (svsaqResolverBound) return
  try {
    SVSAQ_API.registerMarkTargetResolver(SVSAQ_RESOLVER_ID, (player, level, obj) => svsaqResolveRhyza(player, level, obj))
    svsaqResolverBound = true
  } catch (e) {
    svsaqWarn('register_resolver', e)
  }
}

function svsaqOpenDialogue(player, role) {
  let treeId = 'svs:prologue_' + role
  let reg = null, mgr = null, tree = null
  if (!(player instanceof SVSAQ_ServerPlayer)) return 0
  try {
    reg = SVSAQ_DialogueReg.INSTANCE
    mgr = SVSAQ_SessionMgr.INSTANCE
    if (!reg || !mgr) {
      player.tell('§cArc Quest 对话系统尚未就绪。')
      return 0
    }
    if (mgr.isInDialogue(player)) {
      player.tell('§7当前已有对话正在进行，请先结束当前对话。')
      return 0
    }
    tree = reg.get(treeId)
    if (!tree) {
      player.tell('§c未找到对话树：' + treeId + '（请检查数据包是否加载）。')
      return 0
    }
    mgr.startDialogue(player, tree)
    return 1
  } catch (e) {
    svsaqWarn('open_' + role, e)
    return 0
  }
}

function svsaqSyncPlayer(player) {
  let state = null, aqPlayer = null, active = false, done = false
  let bond = '', pd = null, sessions = null
  if (!(player instanceof SVSAQ_ServerPlayer)) return null
  svsaqEnsureResolver()
  try {
    state = global.svsChallengeState ? global.svsChallengeState(player, 'rhyza') : null
    aqPlayer = SVSAQ_PlayerMgr.getOrCreate(player)
    if (!aqPlayer) return null
    if (state !== null) {
      active = !!aqPlayer.isQuestActive(SVSAQ_QUEST_ID)
      done = !!aqPlayer.isQuestCompleted(SVSAQ_QUEST_ID)
      if (!active && !done) {
        if (SVSAQ_Progress.acceptQuest(player, SVSAQ_QUEST_ID)) {
          if (state.completed) {
            SVSAQ_Events.notifyCustom(player, new SVSAQ_ResourceLocation(SVSAQ_CLEAR_ID), 1)
          } else {
            SVSAQ_Tracked.trackIfAbsent(player, SVSAQ_QUEST_ID)
          }
        }
      } else if (active && !done && state.completed) {
        SVSAQ_Events.notifyCustom(player, new SVSAQ_ResourceLocation(SVSAQ_CLEAR_ID), 1)
      }
    }
    pd = player.getPersistentData()
    bond = String(pd.getString('svs_bond_applied'))
    sessions = SVSAQ_SessionMgr.INSTANCE
    if (bond && bond !== 'UNBONDED' && !aqPlayer.hasFlag('svs_prologue_symbiote') &&
        !pd.getBoolean('svs_aq_sym_auto') && sessions && !sessions.isInDialogue(player)) {
      pd.putBoolean('svs_aq_sym_auto', true)
      svsaqOpenDialogue(player, 'symbiote')
    }
    return state
  } catch (e) {
    svsaqWarn('sync', e)
    return null
  }
}

function svsaqTrackCommand(player) {
  let state = null
  if (!(player instanceof SVSAQ_ServerPlayer)) return 0
  state = svsaqSyncPlayer(player)
  if (state === null) {
    player.tell('§7M01 · 锐爪兽 尚未在 FTB 任务书中解锁，追踪暂未开放。')
    return 0
  }
  if (state.completed) {
    player.tell('§aM01 · 锐爪兽 已由队伍完成，Arc Quest 追踪已同步收口。')
    return 1
  }
  try {
    SVSAQ_Tracked.ensureTrackedQuest(player, SVSAQ_QUEST_ID)
    player.tell(state.bound ?
      '§b已置顶追踪 M01 · 锐爪兽（主世界磁石 ' + state.x + ' ' + state.y + ' ' + state.z + '）。' :
      '§e已置顶追踪 M01 · 锐爪兽（当前世界尚未绑定指定磁石场地）。')
    return 1
  } catch (e) {
    svsaqWarn('track', e)
    return 0
  }
}

function svsaqStatusCommand(player) {
  let aqPlayer = null, state = null, role = '', done = false, summary = []
  let tone = 0, stance = 0, questState = '未解锁'
  if (!(player instanceof SVSAQ_ServerPlayer)) return 0
  try {
    aqPlayer = SVSAQ_PlayerMgr.getOrCreate(player)
    state = global.svsChallengeState ? global.svsChallengeState(player, 'rhyza') : null
    if (!aqPlayer) return 0
    for (let i = 0; i < SVSAQ_ROLES.length; i++) {
      role = SVSAQ_ROLES[i]
      done = !!aqPlayer.hasFlag('svs_prologue_' + role)
      summary.push((SVSAQ_ROLE_NAMES[role] || role) + ':' + (done ? '已读' : '未读'))
    }
    tone = aqPlayer.getVariable('svs_tone')
    stance = aqPlayer.getVariable('svs_sym_stance')
    if (aqPlayer.isQuestCompleted(SVSAQ_QUEST_ID)) questState = '已完成'
    else if (aqPlayer.isQuestActive(SVSAQ_QUEST_ID)) questState = state && state.bound ? '追踪中(已绑场地)' : '追踪中(未绑场地)'
    else if (state !== null) questState = '已解锁待同步'
    player.tell('§6[Arc Quest 序章]§r ' + summary.join(' | '))
    player.tell('§7倾向变量: svs_tone=' + tone + ', svs_sym_stance=' + stance + ' | M01=' + questState)
    return 1
  } catch (e) {
    svsaqWarn('status', e)
    return 0
  }
}

ServerEvents.loaded(event => {
  svsaqEnsureResolver()
})

ServerEvents.tick(event => {
  svsaqTicks++
  if (svsaqTicks % 40 !== 0) return
  svsaqEnsureResolver()
  const players = event.server.getPlayers()
  for (let i = 0; i < players.size(); i++) {
    svsaqSyncPlayer(players.get(i))
  }
})

ServerEvents.commandRegistry(event => {
  const literal = name => event.commands.literal(name)
  const aq = literal('aq')
  const talk = literal('talk')
  SVSAQ_ROLES.forEach(role => {
    talk.then(literal(role).executes(ctx => ctx.source.player ? svsaqOpenDialogue(ctx.source.player, role) : 0))
  })
  aq.then(talk)
  aq.then(literal('track').executes(ctx => ctx.source.player ? svsaqTrackCommand(ctx.source.player) : 0))
  aq.then(literal('status').executes(ctx => ctx.source.player ? svsaqStatusCommand(ctx.source.player) : 0))
  event.register(literal('svs').then(aq))
})
