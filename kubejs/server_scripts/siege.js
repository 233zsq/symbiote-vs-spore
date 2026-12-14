// siege.js — 真菌围城 + HUD 天数计时器（魔改二期 · 决议一-1）
// 2026-10-05 村庄级共享重构（规格书_围城村庄级共享）：
//   计时从玩家 pd 迁移到主世界 level persistentData（键 svs_siege_v_<gx>_<gz>，
//   村庄身份 = 村民质心按 64 格网格量化）；多人同村共享同一倒计时（每秒只扣一次）；
//   波次生成以村民质心为圆心 32~48 格环带（村外生成向村推进）；失守判定随村庄走。
// 旧玩家 pd 键（svs_siege_*）废弃不迁移（规格书 C 节：村庄计时从零开始，旧键无害留存）。
// 2026-10-06 修正两处（test4 复盘）：① 维度判定改走 siegeDimensionId——level.dimension 是
//   ResourceKey，String() 带 "ResourceKey[...]" 包裹，旧的直比写法恒判"不在主世界"，
//   村庄从未注册过；② 回拨条件改"村庄空置间隙 > 1 分钟"——旧条件在村连续推进时每秒恒真，
//   把倒计时无限钉在 5:00，围城永不触发。
// 规格（docs/魔改设计决议.md 一-1）：① 7 天一周期；② 只在玩家于村（128 格）时走动、
//   离村/跨维度冻结；③ 回村回拨 5:00 预警；④ 不强加载；⑤ HUD 第 X 天/距围城 N 天；
//   ⑥ 失守（腰斩线）：文明 -15 + 在村者均摊罚款（单人全额）。
// 环境：KubeJS 2001.6.5 Rhino——全部声明在回调最外层（check_kubejs_rhino.py 约束）；
//   时间读法用 getDayTime()（9-30 探针实证唯一可用）；Level persistentData 走 getPersistentData()。

const SIEGE_Villager = Java.loadClass('net.minecraft.world.entity.npc.Villager')

// civillis 文明强度通道（与 fireseed.js 同一 API；独立 loadClass 避免依赖脚本加载顺序）
let SIEGE_BaseScoreApi = null
let SIEGE_BlockPos = null
try {
  SIEGE_BaseScoreApi = Java.loadClass('civil.civilization.BaseScoreApi')
  SIEGE_BlockPos = Java.loadClass('net.minecraft.core.BlockPos')
} catch (e) {
  console.warn('[SVS-围城] civillis BaseScoreApi 不可用，失守文明处罚关闭: ' + e)
}
const SIEGE_DEF_FINE_TOTAL = 40       // 失守罚款真菌残魂总额（在村玩家均摊，单人全额）
const SIEGE_DEF_SCORE = -15           // 失守文明分
const SIEGE_DEF_RANGE = 64

const SIEGE_PERIOD = 7 * 24000          // 7 个游戏日（tick）
const SIEGE_WARN = 5 * 60 * 20          // 5 分钟红色预警线（tick）
const SIEGE_RADIUS = 128                // 村庄区域半径（玩家在村判定 + 失守在场判定）
const SIEGE_MIN_VILLAGERS = 3
const SIEGE_ACTIVE_TICKS = 2 * 60 * 20  // 触发后"围城中"状态持续 2 分钟（HUD 用）
const SIEGE_GRID = 64                   // 村庄身份量化网格（格）——玩家与村民各自独立量化，对不上时以村民为准
const SIEGE_WAVE_RING_MIN = 32          // 波次环带内半径（质心起，村外）
const SIEGE_WAVE_RING_MAX = 48          // 波次环带外半径

const SIEGE_BASIC = [
  'spore:inf_human', 'spore:inf_villager', 'spore:inf_husk', 'spore:inf_pillager',
  'spore:claw', 'spore:howler', 'spore:braiomil', 'spore:conductor', 'spore:griefer', 'spore:leaper'
]
const SIEGE_ELITE = ['spore:brute', 'spore:knight', 'spore:inquisitor', 'spore:ogre', 'spore:hvindicator']
const SIEGE_ELITE_FROM_DAY = 14         // 世界第 14 天起精英掺入
const SIEGE_ELITE_RATIO = 0.2

const siegeWarned = {}
function siegeWarnOnce(tag, e) {
  if (siegeWarned[tag]) return
  siegeWarned[tag] = true
  console.warn('[SVS-围城] ' + tag + ' 失败（只提示一次）: ' + e)
}

function siegeFmt(ticks) {
  if (ticks >= 24000) return Math.ceil(ticks / 24000) + ' 天'
  const s = Math.ceil(ticks / 20)
  const m = Math.floor(s / 60)
  return m + ':' + ('0' + (s % 60)).slice(-2)
}

// 维度 id 读取（与 explorers_compass.js 同款已验收写法）：level.dimension 是 ResourceKey，
// String() 带 "ResourceKey[minecraft:dimension / ...]" 包裹，不能直接与 'minecraft:overworld' 比。
function siegeDimensionId(level) {
  let dim = level.dimension
  if (dim.location) {
    return String(dim.location())
  }
  return String(dim)
}

// ── 村庄实体（量化 key + 质心 + 村民数）───────────────────────────────────
// 村民质心按 64 格网格量化为村庄 key；玩家在村=128 格内村民 ≥3（沿旧判定）。
// 玩家的村庄 key 用"其 128 格内村民质心"计算（而非玩家自身坐标）——保证同村的
// 多个玩家算出同一 key（哪怕分立村庄两端）。
function siegeVillageOf(player) {
  let list = null
  if (siegeDimensionId(player.level) !== 'minecraft:overworld') return null
  try {
    list = player.level.getEntitiesOfClass(SIEGE_Villager, player.getBoundingBox().inflate(SIEGE_RADIUS))
  } catch (e) { siegeWarnOnce('村庄扫描', e); return null }
  const n = list ? list.size() : 0
  if (n < SIEGE_MIN_VILLAGERS) return null
  let sx = 0, sz = 0, v = null
  for (let i = 0; i < n; i++) {
    v = list.get(i)
    sx += v.x
    sz += v.z
  }
  const cx = sx / n, cz = sz / n
  return { key: 'svs_siege_v_' + Math.floor(cx / SIEGE_GRID) + '_' + Math.floor(cz / SIEGE_GRID), cx: cx, cz: cz, n: n, villagers: list }
}

// ── 村庄状态存取（主世界 level persistentData）────────────────────────────
// CompoundTag 键：remaining / lastTick / activeUntil / cycle / defeatDone / startVillagers
//（规格书 A.2；整村一个 CompoundTag，键名 svs_siege_v_<gx>_<gz>）
function siegeVillagePd(level) { return level.getPersistentData() }

//（siegeLoadVillage 已并入主循环的"首见村庄注册"段——村庄状态直接读写主世界 persistentData）

// ── HUD（KubeJS Painter，服务端驱动）──────────────────────────────────────
function siegeHud(player, text, color) {
  try {
    player.paint({ svs_siege: { type: 'text', text: text, x: 10, y: 10, alignX: 'left', alignY: 'top', scale: 1.0, color: color, shadow: true } })
  } catch (e) {
    siegeWarnOnce('HUD', e)   // Painter 不可用时只提示一次，机制照常
  }
}

function siegePresent(server, cx, cz) {
  const players = server.getPlayers()
  const present = []
  let p = null, dx = 0, dz = 0
  for (let i = 0; i < players.size(); i++) {
    p = players.get(i)
    if (siegeDimensionId(p.level) !== 'minecraft:overworld') continue
    dx = p.x - cx
    dz = p.z - cz
    if (dx * dx + dz * dz <= SIEGE_RADIUS * SIEGE_RADIUS) present.push(p)
  }
  return present
}

// 用水平距离选人。以 Y=0 为球心的 @a[distance=..128] 会漏掉高处的守村者。
function siegeTitle(server, cx, cz, title, subtitle) {
  const present = siegePresent(server, cx, cz)
  let command = ''
  for (let i = 0; i < present.length; i++) {
    command = 'title ' + present[i].username
    if (subtitle) server.runCommandSilent(command + ' subtitle ' + JSON.stringify({text: subtitle, color: 'gold'}))
    server.runCommandSilent(command + ' title ' + JSON.stringify({text: title, color: 'red', bold: true}))
  }
}

// ── 波次生成：村民质心为圆心的村外环带（规格书 B）──────────────────────────
function siegeSpawnWave(server, cx, cz, worldDay, cycle, key) {
  const count = Math.min(8 + 2 * cycle, 20)
  const eliteOk = worldDay >= SIEGE_ELITE_FROM_DAY
  const turn = 2 * Math.acos(-1) // 本包 Rhino 下 Math.PI 读取为 undefined
  const start = Math.random() * turn
  let pool = null, id = null, spawned = 0
  let angle = 0, radius = 0, x = 0, z = 0, cmd = ''
  for (let i = 0; i < count; i++) {
    pool = (eliteOk && Math.random() < SIEGE_ELITE_RATIO) ? SIEGE_ELITE : SIEGE_BASIC
    id = pool[Math.floor(Math.random() * pool.length)]
    // spreadplayers 的第一个距离是目标之间的最小间隔，不能用作环带内径。
    // 每个扇区最多试 3 次。先查区块是否加载，选表面时给方块取整留出 1 格余量。
    for (let attempt = 0; attempt < 3; attempt++) {
      angle = start + (i + 0.6 * Math.random()) * turn / count
      radius = SIEGE_WAVE_RING_MIN + 1 + Math.random() * (SIEGE_WAVE_RING_MAX - SIEGE_WAVE_RING_MIN - 2)
      x = Math.floor(cx + Math.cos(angle) * radius) + 0.5
      z = Math.floor(cz + Math.sin(angle) * radius) + 0.5
      cmd = 'execute in minecraft:overworld positioned ' + x + ' 0 ' + z +
        ' if loaded ~ ~ ~ positioned over motion_blocking_no_leaves' +
        ' unless block ~ ~-1 ~ minecraft:water unless block ~ ~-1 ~ minecraft:lava' +
        ' unless block ~ ~-1 ~ minecraft:air if block ~ ~ ~ minecraft:air if block ~ ~1 ~ minecraft:air' +
        ' run summon ' + id + ' ~ ~ ~'
      if (server.runCommandSilent(cmd) > 0) {
        spawned++
        break
      }
    }
  }
  if (!spawned) return false
  siegeTitle(server, cx, cz, '真菌围城！', '第 ' + (cycle + 1) + ' 波 · 守住村庄')
  console.info('[SVS-围城] ' + key + ' 触发第 ' + (cycle + 1) + ' 波围城：' + spawned + '/' + count + ' 只（世界第 ' + worldDay + ' 天，质心 ' + Math.floor(cx) + ',' + Math.floor(cz) + '）')
  return true
}

// ── 失守：文明扣分（质心区域）+ 在村者均摊罚款（规格书 B.3）────────────────
function siegeApplyDefeat(server, cx, cz, cycle, key) {
  let dfMin = null, dfMax = null
  if (SIEGE_BaseScoreApi) {
    try {
      dfMin = new SIEGE_BlockPos(cx - SIEGE_DEF_RANGE, 0, cz - SIEGE_DEF_RANGE)
      dfMax = new SIEGE_BlockPos(cx + SIEGE_DEF_RANGE, 256, cz + SIEGE_DEF_RANGE)
      SIEGE_BaseScoreApi.add(server.overworld(), dfMin, dfMax, SIEGE_DEF_SCORE, 'svs_siege_defeat_c' + cycle + '_' + key)
    } catch (e) {
      console.warn('[SVS-围城] 失守文明扣分失败: ' + e)
    }
  }
  // 在场玩家 = 质心 128 格内、主世界
  const present = siegePresent(server, cx, cz)
  let p2 = null, share = 0, paid = 0
  for (let i = 0; i < present.length; i++) {
    p2 = present[i]
    share = Math.floor(SIEGE_DEF_FINE_TOTAL / present.length) + (i < SIEGE_DEF_FINE_TOTAL % present.length ? 1 : 0)
    if (!share) continue
    paid = server.runCommandSilent('clear ' + p2.username + ' kubejs:spore_coin ' + share)
    p2.tell(Text.darkRed('【围城失守】村庄生灵涂炭…… -' + Math.max(0, paid) + ' 真菌残魂（在场均摊）'))
  }
  siegeTitle(server, cx, cz, '村庄失守……')
  console.info('[SVS-围城] ' + key + ' 失守：文明 ' + SIEGE_DEF_SCORE + '，' + present.length + ' 人均摊，罚款上限 ' + SIEGE_DEF_FINE_TOTAL)
}

// 只记录开波时在场的村民。村民走动、区块卸载、玩家站在村庄边界都不算阵亡。
function siegeMarkWave(pd, tag, village, clock, cycle) {
  const ends = clock + SIEGE_ACTIVE_TICKS
  tag.putLong('waveEnds', ends)
  tag.putInt('centerX', Math.floor(village.cx))
  tag.putInt('centerZ', Math.floor(village.cz))
  tag.putInt('losses', 0)
  pd.putLong('svs_siege_latest_end', ends)
  let resident = null
  for (let i = 0; i < village.n; i++) {
    resident = village.villagers.get(i).getPersistentData()
    resident.putString('svs_siege_home', village.key)
    resident.putInt('svs_siege_wave_cycle', cycle)
  }
}

EntityEvents.death(event => {
  const mob = event.entity
  if (!mob || String(mob.type) !== 'minecraft:villager') return
  let resident = null, key = '', tag = null, pd = null, losses = 0, cycle = 0
  try {
    if (siegeDimensionId(mob.level) !== 'minecraft:overworld') return
    resident = mob.getPersistentData()
    key = String(resident.getString('svs_siege_home'))
    if (!key) return
    pd = siegeVillagePd(mob.level)
    tag = pd.get(key)
    if (!tag || tag.getLong('waveEnds') <= pd.getLong('svs_siege_clock') || tag.getInt('defeatDone')) return
    cycle = tag.getInt('cycle')
    if (cycle !== resident.getInt('svs_siege_wave_cycle')) return
    resident.putString('svs_siege_home', '')
    losses = tag.getInt('losses') + 1
    tag.putInt('losses', losses)
    if (losses * 2 <= tag.getInt('startVillagers')) return
    tag.putInt('defeatDone', 1)
    siegeApplyDefeat(event.server, tag.getInt('centerX'), tag.getInt('centerZ'), cycle, key)
  } catch (e) { siegeWarnOnce('失守结算', e) }
})

// 仅在有进行中波次时查周围最多 5×5 个村庄键，不查区块、不加载实体。
function siegeNearbyWave(player, pd, clock) {
  if (pd.getLong('svs_siege_latest_end') <= clock || siegeDimensionId(player.level) !== 'minecraft:overworld') return null
  const gx = Math.floor(player.x / SIEGE_GRID), gz = Math.floor(player.z / SIEGE_GRID)
  let tag = null, best = null, dist = SIEGE_RADIUS * SIEGE_RADIUS, dx = 0, dz = 0
  for (let x = gx - 2; x <= gx + 2; x++) {
    for (let z = gz - 2; z <= gz + 2; z++) {
      tag = pd.get('svs_siege_v_' + x + '_' + z)
      if (!tag || tag.getLong('waveEnds') <= clock) continue
      dx = player.x - tag.getInt('centerX')
      dz = player.z - tag.getInt('centerZ')
      if (dx * dx + dz * dz <= dist) {
        dist = dx * dx + dz * dz
        best = tag
      }
    }
  }
  return best
}

// ── 主循环（每秒）────────────────────────────────────────────────────────
let siegeTick = 0
// 循环体外声明（Rhino 循环体 const/let 重声明血泪教训）
let siegePlayer = null
let siegeNow = 0, siegeWorldDay = 1
let siegeVillage = null, siegeKey = '', siegeTag = null
let siegeRemaining = 0, siegeLast = 0, siegeCycle = 0, siegeGap = 0
let siegeStartN = 0
let siegeTraceP = null, siegeTraceV = null, siegeTraceTag = null   // TEMP-TRACE-VERIFY（验证轮读数后删）
const siegeProcessedKeys = {}   // 每秒内已处理的村庄 key（多人同村只扣一次）

ServerEvents.tick(event => {
  siegeTick++
  if (siegeTick % 20 !== 0) return          // 每秒 1 次
  const server = event.server
  if (!server) return

  try {
    // 天数用于 HUD 和波次选怪。睡觉或 /time set 不应改变实际在村时长。
    siegeNow = server.overworld().getDayTime()
    siegeWorldDay = Math.floor(siegeNow / 24000) + 1
  } catch (e) {
    siegeWarnOnce('overworld 读取', e)
    return
  }

  // 每秒重置已处理标记
  for (let k in siegeProcessedKeys) delete siegeProcessedKeys[k]

  const players = server.getPlayers()
  const overworldPd = siegeVillagePd(server.overworld())
  // 全村共用一个随存档保存的服务器时钟。旧档没有 lastPresence 时保留剩余值。
  const clock = overworldPd.getLong('svs_siege_clock') + 20
  overworldPd.putLong('svs_siege_clock', clock)

  // TEMP-TRACE-VERIFY（验证轮读数后删）：维度原始串 + 主玩家村庄 key + 共享剩余
  if (siegeTick % 200 === 0) {
    try {
      siegeTraceP = players.size() >= 1 ? players.get(0) : null
      siegeTraceV = siegeTraceP ? siegeVillageOf(siegeTraceP) : null
      siegeTraceTag = siegeTraceV ? overworldPd.get(siegeTraceV.key) : null
      console.info('[SVS-围城][TRACE] tick=' + siegeTick + ' now=' + siegeNow + ' dimRaw=' + (siegeTraceP ? String(siegeTraceP.level.dimension) : 'n/a') + ' key=' + (siegeTraceV ? siegeTraceV.key : '无') + ' rem=' + (siegeTraceTag ? siegeTraceTag.getLong('remaining') : 'null'))
    } catch (e) { console.info('[SVS-围城][TRACE] 诊断行异常: ' + e) }
  }

  for (let i = 0; i < players.size(); i++) {
    siegePlayer = players.get(i)

    // 村庄判定（128 格内村民 ≥3 + 质心量化 key）
    siegeVillage = siegeVillageOf(siegePlayer)
    siegeKey = siegeVillage ? siegeVillage.key : ''

    if (siegeVillage && !siegeProcessedKeys[siegeKey]) {
      // ── 每村每秒只处理一次 ──
      siegeProcessedKeys[siegeKey] = true

      siegeTag = overworldPd.get(siegeKey)
      if (!siegeTag) {
        // 首见村庄：注册满周期状态（CompoundTag）
        try {
          overworldPd.put(siegeKey, new (Java.loadClass('net.minecraft.nbt.CompoundTag'))())
        } catch (e) { siegeWarnOnce('NBT 初始化', e); continue }
        siegeTag = overworldPd.get(siegeKey)
        try { siegeTag.putLong('remaining', SIEGE_PERIOD) } catch (e) {}
        try { siegeTag.putLong('lastTick', siegeNow) } catch (e) {}
        try { siegeTag.putLong('activeUntil', 0) } catch (e) {}
        try { siegeTag.putInt('cycle', 0) } catch (e) {}
        try { siegeTag.putInt('defeatDone', 0) } catch (e) {}
        try { siegeTag.putInt('startVillagers', 0) } catch (e) {}
        console.info('[SVS-围城] 新村庄注册：' + siegeKey + '（质心 ' + Math.floor(siegeVillage.cx) + ',' + Math.floor(siegeVillage.cz) + '，村民 ' + siegeVillage.n + '）')
      }

      try {
        siegeRemaining = siegeTag.getLong('remaining')
        siegeLast = siegeTag.getLong('lastPresence')
        siegeCycle = siegeTag.getInt('cycle')

        // 只统计两次在村采样之间实际缺席的秒数，回村这一秒不补扣。
        siegeGap = siegeLast > 0 ? clock - siegeLast - 20 : 0
        if (siegeRemaining < SIEGE_WARN && siegeRemaining > 0 && siegeGap > 20 * 60) {
          siegeRemaining = SIEGE_WARN
          siegeTitle(server, siegeVillage.cx, siegeVillage.cz, '围城迫近……村庄外的孢子正在聚集')
          console.info('[SVS-围城] ' + siegeKey + ' 回村回拨：剩余拉回 5:00（村庄空置 ' + siegeGap + ' tick）')
        } else if (siegeLast > 0 && siegeGap === 0) {
          siegeRemaining -= 20
        }
        siegeTag.putLong('lastPresence', clock)
        siegeTag.putLong('lastTick', siegeNow)

        if (siegeRemaining <= 0) {
          // ── 开波 ──
          if (siegeSpawnWave(server, siegeVillage.cx, siegeVillage.cz, siegeWorldDay, siegeCycle, siegeKey)) {
            siegeTag.putInt('cycle', siegeCycle + 1)
            siegeTag.putLong('activeUntil', siegeNow + SIEGE_ACTIVE_TICKS)
            siegeTag.putInt('startVillagers', siegeVillage.n)
            siegeTag.putInt('defeatDone', 0)
            siegeRemaining = SIEGE_PERIOD
            siegeTag.putLong('remaining', siegeRemaining)
            siegeMarkWave(overworldPd, siegeTag, siegeVillage, clock, siegeCycle + 1)
          } else {
            siegeRemaining = 200 // 未找到可用地表，10 秒后再试，不消耗本波。
          }
        }
        siegeTag.putLong('remaining', siegeRemaining)
      } catch (e) {
        siegeWarnOnce('村庄状态读写（' + siegeKey + '）', e)
      }
    }

    // 兼容升级时尚未结束的旧波次。新波次只依据本波村民死亡事件。
    if (siegeVillage) {
      siegeTag = overworldPd.get(siegeKey)
      if (siegeTag) {
        try {
          if (!siegeTag.getLong('waveEnds') && siegeTag.getLong('activeUntil') > siegeNow && siegeTag.getInt('defeatDone') === 0) {
            siegeStartN = siegeTag.getInt('startVillagers')
            // 村民数以判定时刻该村 128 格实数为准（用当前玩家的扫描结果）
            if (siegeStartN > 0 && siegeVillage.n * 2 < siegeStartN) {
              siegeTag.putInt('defeatDone', 1)
              siegeApplyDefeat(server, Math.floor(siegeVillage.cx), Math.floor(siegeVillage.cz), siegeTag.getInt('cycle'), siegeKey)
            }
          }
        } catch (e) { siegeWarnOnce('失守判定（' + siegeKey + '）', e) }
      }
    }

    // ── HUD（共享值）─────────────────────────────────────────────────────
    try {
      siegeTag = siegeNearbyWave(siegePlayer, overworldPd, clock)
      if (siegeTag) {
        if (siegeTag.getInt('defeatDone')) siegeHud(siegePlayer, '村庄失守……', 0xAA0000)
        else siegeHud(siegePlayer, '真菌围城中！', 0xFF5555)
      } else if (siegeVillage) {
        siegeTag = overworldPd.get(siegeKey)
        if (siegeTag) {
          siegeRemaining = siegeTag.getLong('remaining')
          if (!siegeTag.getLong('waveEnds') && siegeTag.getLong('activeUntil') > siegeNow) {
            if (siegeTag.getInt('defeatDone')) siegeHud(siegePlayer, '村庄失守……', 0xAA0000)
            else siegeHud(siegePlayer, '真菌围城中！', 0xFF5555)
          } else {
            siegeHud(siegePlayer, '第 ' + siegeWorldDay + ' 天 · 距围城 ' + siegeFmt(siegeRemaining), siegeRemaining <= SIEGE_WARN ? 0xFF5555 : 0xFFFFFF)
          }
        }
      } else {
        siegeHud(siegePlayer, '第 ' + siegeWorldDay + ' 天 · 围城暂缓（离村冻结）', 0xAAAAAA)
      }
    } catch (e) {
      siegeWarnOnce('HUD 数据', e)
    }
  }
})

console.info('[SVS-围城] 村庄级共享计时已装载（64 格量化村庄身份 / 主世界 persistentData / 村外 32~48 格环带生成）')
