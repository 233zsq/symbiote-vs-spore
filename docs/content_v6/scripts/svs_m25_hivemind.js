// Opt-in M25 腐败母巢有限波次攻坚事件（svs:arenas/m25_hivemind）
// 严守：三波有限真菌增援（6 + 5 + 3）全部清场后才召唤携带唯一场次标签的 spore:proto 核心；
//       野外击杀 spore:proto、未清完前置波次、或未参战队伍均不判定胜利。
// Rhino 守则：不在控制流块或 try/catch 内声明 const/let；时间戳一律使用 Date.now() 存为字符串。

const SVSM25_Tag = Java.loadClass('net.minecraft.nbt.CompoundTag')
const SVSM25_Block = Java.loadClass('net.minecraft.world.level.block.Block')
const SVSM25_ServerPlayer = Java.loadClass('net.minecraft.server.level.ServerPlayer')
const SVSM25_QuestFile = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
const SVSM25_Team = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')

const SVSM25_QUEST_ID = '0007F2E9945CCD17'
const SVSM25_TASK_ID = '00061B9C1D531802'
const SVSM25_TIMEOUT_MS = 25 * 60 * 1000
const SVSM25_PARTICIPATE_RADIUS_SQ = 48 * 48
const SVSM25_DIRECTIONS = { north: [0, -12], east: [12, 0], south: [0, 12], west: [-12, 0] }

// 全部实体 ID 均在 制作资料汇总.json 实证存在
const SVSM25_WAVES = [
  ['spore:inf_human', 'spore:claw', 'spore:spitter', 'spore:scamper', 'spore:inf_human', 'spore:claw'],
  ['spore:brute', 'spore:knight', 'spore:stalker', 'spore:griefer', 'spore:braiomil'],
  ['spore:inquisitor', 'spore:vigil', 'spore:sieger']
]

let svsm25Ticks = 0
let svsm25Warnings = {}

function svsm25Warn(key, err) {
  if (svsm25Warnings[key]) return
  svsm25Warnings[key] = true
  console.warn('[SVS-M25] ' + key + ': ' + err)
}

function svsm25Overworld(level) {
  const dim = level.dimension
  return String(dim.location ? dim.location() : dim) === 'minecraft:overworld'
}

function svsm25Site(server) {
  return server.overworld().getPersistentData().get('svs_m25_site')
}

function svsm25TaskAndQuest() {
  const file = SVSM25_QuestFile.INSTANCE
  let task = null
  if (!file) return null
  task = file.getTask(file.getID(SVSM25_TASK_ID))
  if (!task) return null
  task.setEnableButton(false)
  task.setMaxProgress(1)
  return { file: file, task: task, quest: task.getQuest() }
}

function svsm25Access(player) {
  const pair = svsm25TaskAndQuest()
  const team = SVSM25_Team.get(player)
  if (!pair || !team || !pair.quest) return 'unknown'
  return (team.isCompleted(pair.quest) || team.canStartTasks(pair.quest)) ? 'open' : 'locked'
}

function svsm25Loaded(server, site) {
  const x = site.getInt('spawnX'), y = site.getInt('y'), z = site.getInt('spawnZ')
  let cmd = 'execute in minecraft:overworld'
  for (let dx = -2; dx <= 2; dx += 4) {
    for (let dz = -2; dz <= 2; dz += 4) {
      cmd += ' if loaded ' + (x + dx) + ' ' + y + ' ' + (z + dz)
    }
  }
  return server.runCommandSilent(cmd) > 0
}

function svsm25Ready(player, site) {
  const world = player.level
  const x = site.getInt('spawnX'), y = site.getInt('y'), z = site.getInt('spawnZ')
  let floor = null, id = ''
  if (!svsm25Loaded(player.server, site)) {
    player.tell('§c母巢总攻场地尚未加载，请靠近磁石后重试。')
    return false
  }
  for (let dx = -2; dx <= 2; dx++) {
    for (let dz = -2; dz <= 2; dz++) {
      floor = world.getBlock(x + dx, y, z + dz)
      if (!SVSM25_Block.canSupportRigidBlock(world, floor.pos)) {
        player.tell('§c请修复母巢场地中心 5×5 实心地面。')
        return false
      }
      for (let dy = 1; dy <= 8; dy++) {
        id = String(world.getBlock(x + dx, y + dy, z + dz).id)
        if (id === 'minecraft:air' || id === 'minecraft:cave_air') continue
        player.tell('§c母巢场地中心 5×5 区域需要留出 8 格净空。')
        return false
      }
    }
  }
  return true
}

function svsm25RecordNearbyTeams(server, site) {
  let parts = site.get('participants')
  const sx = site.getInt('spawnX') + 0.5, sz = site.getInt('spawnZ') + 0.5
  const players = server.getPlayers()
  let p = null, dx = 0, dz = 0, team = null, tid = ''
  if (!parts) {
    parts = new SVSM25_Tag()
    site.put('participants', parts)
  }
  for (let i = 0; i < players.size(); i++) {
    p = players.get(i)
    if (!svsm25Overworld(p.level)) continue
    dx = p.x - sx
    dz = p.z - sz
    if (dx * dx + dz * dz > SVSM25_PARTICIPATE_RADIUS_SQ) continue
    team = SVSM25_Team.get(p)
    if (!team) continue
    tid = String(team.getTeamId())
    parts.putBoolean(tid, true)
  }
}

function svsm25TellNearby(server, site, msg) {
  const sx = site.getInt('spawnX') + 0.5, sz = site.getInt('spawnZ') + 0.5
  const players = server.getPlayers()
  let p = null, dx = 0, dz = 0
  for (let i = 0; i < players.size(); i++) {
    p = players.get(i)
    if (!svsm25Overworld(p.level)) continue
    dx = p.x - sx
    dz = p.z - sz
    if (dx * dx + dz * dz <= SVSM25_PARTICIPATE_RADIUS_SQ) p.tell(msg)
  }
}

function svsm25SpawnWave(server, site, phase) {
  const list = SVSM25_WAVES[phase - 1]
  const attempt = site.getInt('attempt')
  const sx = site.getInt('spawnX') + 0.5, sy = site.getInt('y') + 1, sz = site.getInt('spawnZ') + 0.5
  const turn = 2 * Math.acos(-1)
  const tag = 'svs_m25_' + attempt + '_w' + phase
  let spawned = 0, angle = 0, rad = 0, x = 0, z = 0, cmd = ''
  for (let i = 0; i < list.length; i++) {
    angle = (i + 0.3 * Math.random()) * turn / list.length
    rad = 6 + (i % 3) * 1.5
    x = Math.floor(sx + Math.cos(angle) * rad) + 0.5
    z = Math.floor(sz + Math.sin(angle) * rad) + 0.5
    cmd = 'execute in minecraft:overworld positioned ' + x + ' ' + sy + ' ' + z +
      ' summon ' + list[i] + ' run tag @s add ' + tag
    if (server.runCommandSilent(cmd) > 0) spawned++
  }
  site.putInt('phase', phase)
  site.putInt('remaining', spawned)
  svsm25TellNearby(server, site, '§4[M25 母巢总攻] §c第 ' + phase + '/3 波真菌增援袭来（' + spawned + ' 只）！')
  return spawned > 0
}

function svsm25SpawnCore(server, site) {
  const attempt = site.getInt('attempt')
  const sx = site.getInt('spawnX') + 0.5, sy = site.getInt('y') + 1, sz = site.getInt('spawnZ') + 0.5
  const coreTag = 'svs_m25_' + attempt + '_core'
  const guardTag = 'svs_m25_' + attempt + '_guard'
  const coreCmd = 'execute in minecraft:overworld positioned ' + sx + ' ' + sy + ' ' + sz +
    ' summon spore:proto run tag @s add ' + coreTag
  let gx = 0, gz = 0, gcmd = ''
  if (server.runCommandSilent(coreCmd) <= 0) {
    site.putBoolean('active', false)
    svsm25TellNearby(server, site, '§c[M25 母巢总攻] 核心实体生成失败，战役已中止并重置场地。')
    return false
  }
  for (let i = 0; i < 2; i++) {
    gx = sx + (i === 0 ? -4 : 4)
    gz = sz - 3
    gcmd = 'execute in minecraft:overworld positioned ' + gx + ' ' + sy + ' ' + gz +
      ' summon spore:knight run tag @s add ' + guardTag
    server.runCommandSilent(gcmd)
  }
  site.putInt('phase', 4)
  site.putInt('remaining', 1)
  svsm25TellNearby(server, site, '§6[M25 母巢总攻] §4三波外围防线已击穿！腐败母巢核心现已现身——亲手将其焚毁！')
  return true
}

function svsm25CleanupTags(server, attempt) {
  const prefixes = ['_w1', '_w2', '_w3', '_core', '_guard']
  for (let i = 0; i < prefixes.length; i++) {
    server.runCommandSilent('kill @e[tag=svs_m25_' + attempt + prefixes[i] + ']')
  }
}

function svsm25Start(player, site) {
  const server = player.server
  const access = svsm25Access(player)
  let attempt = 0, parts = null, team = null
  if (access !== 'open') {
    player.tell(access === 'locked' ? '§7请先解锁主线任务 E6_V4_M25（母巢总攻）。' : '§cM25 任务绑定异常，请联系管理员。')
    return
  }
  if (site.getBoolean('active')) {
    player.tell('§6M25 母巢总攻当前正在进行（第 ' + site.getInt('phase') + ' 阶段）。')
    return
  }
  if (server.runCommandSilent('difficulty') <= 0) {
    player.tell('§c和平模式下无法开启母巢总攻。')
    return
  }
  if (!svsm25Ready(player, site)) return
  attempt = site.getInt('attempt') + 1
  site.putInt('attempt', attempt)
  site.putBoolean('active', true)
  site.putString('started_ms', String(Date.now()))
  parts = new SVSM25_Tag()
  team = SVSM25_Team.get(player)
  if (team) parts.putBoolean(String(team.getTeamId()), true)
  site.put('participants', parts)
  svsm25RecordNearbyTeams(server, site)
  if (!svsm25SpawnWave(server, site, 1)) {
    site.putBoolean('active', false)
    player.tell('§c母巢波次召唤失败，请检查场地与区块。')
  }
}

function svsm25Bind(player, direction) {
  const world = player.level
  const x = Math.floor(player.x), y = Math.floor(player.y) - 1, z = Math.floor(player.z)
  const offset = SVSM25_DIRECTIONS[direction]
  let site = null
  if (!svsm25Overworld(world) || String(world.getBlock(x, y, z).id) !== 'minecraft:lodestone') {
    player.tell('§c请站在主世界母巢总攻场地磁石正上方。')
    return 0
  }
  site = svsm25Site(player.server) || new SVSM25_Tag()
  if (site.getBoolean('bound')) {
    player.tell('§c母巢场地已绑定在 ' + site.getInt('x') + ' ' + site.getInt('y') + ' ' + site.getInt('z') + '。')
    return 0
  }
  site.putInt('x', x)
  site.putInt('y', y)
  site.putInt('z', z)
  site.putInt('spawnX', x + offset[0])
  site.putInt('spawnZ', z + offset[1])
  if (!svsm25Ready(player, site)) return 0
  site.putBoolean('bound', true)
  world.getPersistentData().put('svs_m25_site', site)
  player.tell('§aM25 母巢总攻场地已绑定：' + x + ' ' + y + ' ' + z + '（主手空手右击磁石开战）。')
  return 1
}

function svsm25List(player, admin) {
  const site = svsm25Site(player.server)
  const access = svsm25Access(player)
  if (!admin && access !== 'open') {
    player.tell('§7M25 母巢总攻将在完成前置准备后解锁并公布坐标。')
    return 1
  }
  if (!site || !site.getBoolean('bound')) {
    player.tell(admin ? 'm25: 未绑定' : '§7M25 母巢总攻场地尚未在本世界设置。')
    return 1
  }
  player.tell('§4[M25 母巢总攻] §b主世界 ' + site.getInt('x') + ' ' + site.getInt('y') + ' ' + site.getInt('z') +
    (site.getBoolean('active') ? ' §c进行中(阶段 ' + site.getInt('phase') + ')' : ' §a空闲（主手空手右击磁石）'))
  return 1
}

function svsm25Manage(player, action) {
  const site = svsm25Site(player.server)
  let attempt = 0, phase = 0, tag = ''
  if (!site || !site.getBoolean('bound')) {
    player.tell('§7尚未绑定 M25 场地。')
    return 0
  }
  if (action === 'unbind') {
    if (site.getBoolean('active')) {
      player.tell('§c战役进行中，请先 abort 或等结束。')
      return 0
    }
    site.putBoolean('bound', false)
    player.tell('§a已解除 M25 场地绑定。')
    return 1
  }
  if (!site.getBoolean('active')) {
    player.tell('§7M25 场地当前已为空闲。')
    return 0
  }
  attempt = site.getInt('attempt')
  if (action === 'abort') {
    svsm25CleanupTags(player.server, attempt)
    site.putBoolean('active', false)
    site.putInt('phase', 0)
    player.tell('§e已强制中止本次 M25 战役并清场，未结算胜利。')
    return 1
  }
  phase = site.getInt('phase')
  tag = phase === 4 ? ('svs_m25_' + attempt + '_core') : ('svs_m25_' + attempt + '_w' + phase)
  if (!svsm25Loaded(player.server, site) ||
      player.server.runCommandSilent('execute unless entity @e[tag=' + tag + ',limit=1]') <= 0) {
    player.tell('§c场地未加载或本阶段实体仍在存活中。')
    return 0
  }
  svsm25CleanupTags(player.server, attempt)
  site.putBoolean('active', false)
  site.putInt('phase', 0)
  player.tell('§aM25 场地已恢复空闲（未结算胜利）。')
  return 1
}

function svsm25HasTag(mob, wanted) {
  const tags = mob.getNbt().getList('Tags', 8)
  for (let i = 0; i < tags.size(); i++) {
    if (String(tags.getString(i)) === wanted) return true
  }
  return false
}

function svsm25GrantVictory(server, site) {
  const attempt = site.getInt('attempt')
  const parts = site.get('participants')
  const pair = svsm25TaskAndQuest()
  const players = server.getPlayers()
  let awardedTeams = {}, p = null, team = null, tid = ''
  site.putBoolean('active', false)
  site.putInt('phase', 0)
  svsm25CleanupTags(server, attempt)
  svsm25TellNearby(server, site, '§6[M25 母巢总攻] §a母巢核心已焚毁！百年归档挂起状态正在解除……')
  if (!pair || !parts) return
  for (let i = 0; i < players.size(); i++) {
    p = players.get(i)
    team = SVSM25_Team.get(p)
    if (!team) continue
    tid = String(team.getTeamId())
    if (!parts.getBoolean(tid) || awardedTeams[tid]) continue
    awardedTeams[tid] = true
    if (pair.quest && team.canStartTasks(pair.quest) && !team.isCompleted(pair.task)) {
      team.addProgress(pair.task, 1)
    }
  }
}

BlockEvents.rightClicked('minecraft:lodestone', event => {
  const player = event.player, block = event.block
  let site = null
  if (String(event.hand).toUpperCase() !== 'MAIN_HAND' || String(event.item.id) !== 'minecraft:air') return
  if (!svsm25Overworld(player.level)) return
  site = svsm25Site(player.server)
  if (!site || !site.getBoolean('bound')) return
  if (site.getInt('x') !== block.x || site.getInt('y') !== block.y || site.getInt('z') !== block.z) return
  svsm25Start(player, site)
  event.cancel()
})

EntityEvents.death(event => {
  const mob = event.entity
  const server = mob.server
  const site = server ? svsm25Site(server) : null
  let attempt = 0, phase = 0, expectedTag = '', rem = 0
  if (!site || !site.getBoolean('active')) return
  attempt = site.getInt('attempt')
  phase = site.getInt('phase')
  if (phase >= 1 && phase <= 3) {
    expectedTag = 'svs_m25_' + attempt + '_w' + phase
    if (!svsm25HasTag(mob, expectedTag)) return
    rem = Math.max(0, site.getInt('remaining') - 1)
    site.putInt('remaining', rem)
    if (rem <= 0) {
      if (phase < 3) svsm25SpawnWave(server, site, phase + 1)
      else svsm25SpawnCore(server, site)
    }
    return
  }
  if (phase === 4 && String(mob.type) === 'spore:proto') {
    expectedTag = 'svs_m25_' + attempt + '_core'
    if (svsm25HasTag(mob, expectedTag)) {
      svsm25GrantVictory(server, site)
    }
  }
})

ServerEvents.tick(event => {
  let site = null, started = 0, attempt = 0
  svsm25Ticks++
  if (svsm25Ticks % 40 !== 0) return
  site = svsm25Site(event.server)
  if (!site || !site.getBoolean('active')) return
  svsm25RecordNearbyTeams(event.server, site)
  started = Number(String(site.getString('started_ms'))) || 0
  if (started > 0 && Date.now() - started >= SVSM25_TIMEOUT_MS) {
    attempt = site.getInt('attempt')
    svsm25CleanupTags(event.server, attempt)
    site.putBoolean('active', false)
    site.putInt('phase', 0)
    svsm25TellNearby(event.server, site, '§c[M25 母巢总攻] 攻坚超时（25 分钟），波次已散去，场地重置。')
  }
})

ServerEvents.commandRegistry(event => {
  const literal = name => event.commands.literal(name)
  const m25 = literal('m25').then(literal('list').executes(ctx => ctx.source.player ? svsm25List(ctx.source.player, false) : 0))
  m25.then(literal('status').requires(s => s.hasPermission(2)).executes(ctx => ctx.source.player ? svsm25List(ctx.source.player, true) : 0))
  const bind = literal('bind').requires(s => s.hasPermission(2))
  Object.keys(SVSM25_DIRECTIONS).forEach(dir => {
    bind.then(literal(dir).executes(ctx => ctx.source.player ? svsm25Bind(ctx.source.player, dir) : 0))
  })
  m25.then(bind)
  m25.then(literal('unbind').requires(s => s.hasPermission(2)).executes(ctx => ctx.source.player ? svsm25Manage(ctx.source.player, 'unbind') : 0))
  m25.then(literal('recover').requires(s => s.hasPermission(2)).executes(ctx => ctx.source.player ? svsm25Manage(ctx.source.player, 'recover') : 0))
  m25.then(literal('abort').requires(s => s.hasPermission(2)).executes(ctx => ctx.source.player ? svsm25Manage(ctx.source.player, 'abort') : 0))
  event.register(literal('svs').then(m25))
})
