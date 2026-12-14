// Opt-in SLU 双池滚动 24 小时首胜随机召唤券 + 古战场指定场地（svs:arenas/slu_arena）
// 依据：2026-10-04 / 2026-10-11 Q09 裁决 —— 日课池与悬赏池各自独立，每队每池每滚动 24 小时首胜各奖 1 张召唤券；
//       手持召唤券右击已绑定古战场磁石召唤随机 SLU 英魂，优先从未完成 S20–S24 目标中加权抽取，可无限重打。
// Rhino 守则：不在控制流块或 try/catch 内声明 const/let；时间戳一律使用 Date.now() 存为字符串防 32 位整型溢出。

const SVSLU_Tag = Java.loadClass('net.minecraft.nbt.CompoundTag')
const SVSLU_Block = Java.loadClass('net.minecraft.world.level.block.Block')
const SVSLU_ServerPlayer = Java.loadClass('net.minecraft.server.level.ServerPlayer')
const SVSLU_Helper = Java.loadClass('com.svs.tweak.kubejs.SvsDamageHelper')
const SVSLU_QuestFile = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
const SVSLU_Team = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')

let SVSLU_Key = null
let SVSLU_Nbt = null
try { SVSLU_Key = Java.loadClass('com.pla.pladailyboss.entity.KeyEntity') } catch (e) { }
try { SVSLU_Nbt = Java.loadClass('net.minecraft.nbt.NbtUtils') } catch (e) { }

const SVSLU_COOLDOWN_MS = 24 * 60 * 60 * 1000
const SVSLU_ELITE_THRESHOLD = 10
const SVSLU_DIRECTIONS = { north: [0, -12], east: [12, 0], south: [0, 12], west: [-12, 0] }

// FTB v6.1 souls 章 S20–S24 优先目标
const SVSLU_PRIORITY_BOSSES = [
  { entity: 'slu:boss_gundyr', questId: '0007D58B5532E9FA', name: '审判者古达' },
  { entity: 'slu:boss_artorias', questId: '000032A08B566A20', name: '狼骑亚尔特留斯' },
  { entity: 'slu:boss_gael', questId: '000A7AEE62D64122', name: '奴隶骑士盖尔' },
  { entity: 'slu:boss_ancient_warrior', questId: '000F9582DE8B0FDD', name: '远古战士' },
  { entity: 'slu:boss_dragon_slayer_armour', questId: '000AB2DE82890EB0', name: '猎龙铠甲' }
]

// 经过 制作资料汇总.json 静态实证的 SLU 扩展候选池
const SVSLU_EXTENDED_BOSSES = [
  'slu:boss_abyss_watcher',
  'slu:boss_crucible_knight',
  'slu:boss_godfrey',
  'slu:boss_godskin_apostle',
  'slu:boss_fallen_lord',
  'slu:boss_beast_clergyman',
  'slu:boss_aatrox',
  'slu:boss_darius',
  'slu:boss_elemer',
  'slu:boss_count_robert',
  'slu:boss_looking_glass_knight',
  'slu:boss_ornstein'
]

const SVSLU_DAILY_TASKS = ['000309C624A1E3CB', '00010225A34BAAFA']

const SVSLU_BOUNTY_BOSSES = {
  'legendary_monsters:posessed_paladin': true,
  'legendary_monsters:annihilation_pursuer': true,
  'woc_remastered:zertar': true,
  'mowziesmobs:ferrous_wroughtnaut': true,
  'mowziesmobs:frostmaw': true,
  'mowziesmobs:sculptor': true,
  'mowziesmobs:umvuthi': true,
  'legendary_monsters:ancient_guardian': true,
  'block_factorys_bosses:kraken': true
}

const SVSLU_BOUNTY_PREFIXES = ['cataclysm:', 'bosses_of_mass_destruction:']

const SVSLU_SPORE_ELITES = {
  'spore:brute': true,
  'spore:knight': true,
  'spore:inquisitor': true,
  'spore:stalker': true,
  'spore:sieger': true,
  'spore:howitzer': true
}

let svsluWaiting = []
let svsluTicks = 0
let svsluWarnings = {}

function svsluWarn(key, err) {
  if (svsluWarnings[key]) return
  svsluWarnings[key] = true
  console.warn('[SVS-SLU] ' + key + ': ' + err)
}

function svsluOverworld(level) {
  const dim = level.dimension
  return String(dim.location ? dim.location() : dim) === 'minecraft:overworld'
}

function svsluPools(server) {
  const world = server.overworld()
  const pd = world.getPersistentData()
  let tag = pd.get('svs_slu_pools')
  if (!tag) {
    tag = new SVSLU_Tag()
    pd.put('svs_slu_pools', tag)
  }
  return tag
}

function svsluArenaTag(server) {
  return server.overworld().getPersistentData().get('svs_soul_arena')
}

function svsluTeamId(player) {
  let team = null
  try {
    team = SVSLU_Team.get(player)
    if (team && team.getTeamId) return String(team.getTeamId())
  } catch (e) { }
  return String(player.uuid || player.username)
}

function svsluRemainingMs(server, teamId, pool) {
  const pools = svsluPools(server)
  const key = 'last_' + pool + '_' + teamId
  const raw = String(pools.getString(key))
  const last = raw ? (Number(raw) || 0) : 0
  if (!last) return 0
  const elapsed = Date.now() - last
  return elapsed < SVSLU_COOLDOWN_MS ? (SVSLU_COOLDOWN_MS - elapsed) : 0
}

function svsluGiveTicket(player, pool) {
  const poolLabel = pool === 'daily' ? '日课竞技池' : '悬赏清剿池'
  const lore = '来自' + poolLabel + ' · 24h 队伍首胜凭证'
  const nbt = '{svs_soul_ticket:1b,svs_ticket_pool:"' + pool + '",Enchantments:[{id:"minecraft:unbreaking",lvl:1s}],HideFlags:1,display:{Name:\'{"text":"魂系随机召唤券","color":"light_purple","italic":false}\',Lore:[\'{"text":"' + lore + '","color":"gray","italic":false}\',\'{"text":"主手持券右击古战场绑定磁石开启随机英魂切磋","color":"gold","italic":false}\']}}'
  player.server.runCommandSilent('give ' + player.username + ' minecraft:paper' + nbt + ' 1')
}

global.svsAwardSoulTicket = (player, pool) => {
  let server = null, teamId = '', pools = null, rem = 0, key = ''
  if (!(player instanceof SVSLU_ServerPlayer)) return false
  if (pool !== 'daily' && pool !== 'bounty') return false
  server = player.server
  teamId = svsluTeamId(player)
  rem = svsluRemainingMs(server, teamId, pool)
  if (rem > 0) return false
  pools = svsluPools(server)
  key = 'last_' + pool + '_' + teamId
  pools.putString(key, String(Date.now()))
  svsluGiveTicket(player, pool)
  player.tell('§d[魂系双池] §a获得 1 张【魂系随机召唤券】（' + (pool === 'daily' ? '日课池' : '悬赏池') + ' 24 小时首胜）。')
  return true
}

function svsluIsBountyTarget(typeId) {
  let prefix = ''
  if (SVSLU_BOUNTY_BOSSES[typeId]) return true
  for (let i = 0; i < SVSLU_BOUNTY_PREFIXES.length; i++) {
    prefix = SVSLU_BOUNTY_PREFIXES[i]
    if (typeId.indexOf(prefix) === 0) return true
  }
  return false
}

function svsluLoaded(server, site) {
  const x = site.getInt('spawnX'), y = site.getInt('y'), z = site.getInt('spawnZ')
  let cmd = 'execute in minecraft:overworld'
  for (let dx = -1; dx <= 1; dx += 2) {
    for (let dz = -1; dz <= 1; dz += 2) {
      cmd += ' if loaded ' + (x + dx) + ' ' + y + ' ' + (z + dz)
    }
  }
  return server.runCommandSilent(cmd) > 0
}

function svsluReady(player, site) {
  const world = player.level
  const x = site.getInt('spawnX'), y = site.getInt('y'), z = site.getInt('spawnZ')
  let floor = null, id = ''
  if (!svsluLoaded(player.server, site)) {
    player.tell('§c古战场场地未加载，请靠近磁石后重试。')
    return false
  }
  for (let dx = -1; dx <= 1; dx++) {
    for (let dz = -1; dz <= 1; dz++) {
      floor = world.getBlock(x + dx, y, z + dz)
      if (!SVSLU_Block.canSupportRigidBlock(world, floor.pos)) {
        player.tell('§c请修复古战场中心 3×3 实心地面。')
        return false
      }
      for (let dy = 1; dy <= 7; dy++) {
        id = String(world.getBlock(x + dx, y + dy, z + dz).id)
        if (id === 'minecraft:air' || id === 'minecraft:cave_air') continue
        player.tell('§c古战场中心 3×3 区域上方需要留出 7 格净空。')
        return false
      }
    }
  }
  return true
}

function svsluPickBoss(player) {
  let file = null, team = null, uncompleted = [], entry = null, q = null
  let fullPool = [], idx = 0
  try {
    file = SVSLU_QuestFile.INSTANCE
    team = SVSLU_Team.get(player)
    if (file && team) {
      for (let i = 0; i < SVSLU_PRIORITY_BOSSES.length; i++) {
        entry = SVSLU_PRIORITY_BOSSES[i]
        q = file.getQuest(file.getID(entry.questId))
        if (!q || !team.isCompleted(q)) uncompleted.push(entry.entity)
      }
    }
  } catch (e) { }
  if (uncompleted.length > 0 && Math.random() < 0.65) {
    idx = Math.floor(Math.random() * uncompleted.length)
    return uncompleted[idx]
  }
  for (let i = 0; i < SVSLU_PRIORITY_BOSSES.length; i++) fullPool.push(SVSLU_PRIORITY_BOSSES[i].entity)
  for (let j = 0; j < SVSLU_EXTENDED_BOSSES.length; j++) fullPool.push(SVSLU_EXTENDED_BOSSES[j])
  idx = Math.floor(Math.random() * fullPool.length)
  return fullPool[idx]
}

function svsluStartFight(player, item, site) {
  const attempt = site.getInt('attempt') + 1
  const x = site.getInt('spawnX') + 0.5, y = site.getInt('y') + 1, z = site.getInt('spawnZ') + 0.5
  let bossId = '', marker = 'svs_soul_arena_' + attempt, cmd = ''
  if (site.getBoolean('active')) {
    player.tell('§6古战场当前正在挑战中，请等待当前英魂落败或由管理员确认。')
    return
  }
  if (player.server.runCommandSilent('difficulty') <= 0) {
    player.tell('§c和平模式下无法召唤英魂。')
    return
  }
  if (!svsluReady(player, site)) return
  bossId = svsluPickBoss(player)
  cmd = 'execute in minecraft:overworld positioned ' + x + ' ' + y + ' ' + z +
    ' unless entity @e[tag=' + marker + ',limit=1] summon ' + bossId + ' run tag @s add ' + marker
  if (player.server.runCommandSilent(cmd) <= 0) {
    player.tell('§c英魂召唤失败，请检查实体注册与区块状态。')
    return
  }
  item.count--
  site.putInt('attempt', attempt)
  site.putBoolean('active', true)
  site.putString('current_boss', bossId)
  player.tell('§d[古战场] §6已消耗 1 张魂系随机召唤券，现身目标：§e' + bossId)
}

function svsluBind(player, direction) {
  const world = player.level
  const x = Math.floor(player.x), y = Math.floor(player.y) - 1, z = Math.floor(player.z)
  const offset = SVSLU_DIRECTIONS[direction]
  let site = null
  if (!svsluOverworld(world) || String(world.getBlock(x, y, z).id) !== 'minecraft:lodestone') {
    player.tell('§c请站在主世界古战场磁石正上方。')
    return 0
  }
  site = svsluArenaTag(player.server) || new SVSLU_Tag()
  if (site.getBoolean('bound')) {
    player.tell('§c古战场已绑定于 ' + site.getInt('x') + ' ' + site.getInt('y') + ' ' + site.getInt('z') + '。')
    return 0
  }
  site.putInt('x', x)
  site.putInt('y', y)
  site.putInt('z', z)
  site.putInt('spawnX', x + offset[0])
  site.putInt('spawnZ', z + offset[1])
  if (!svsluReady(player, site)) return 0
  site.putBoolean('bound', true)
  world.getPersistentData().put('svs_soul_arena', site)
  player.tell('§a古战场磁石已绑定：' + x + ' ' + y + ' ' + z + '（主手持召唤券右击开战）。')
  return 1
}

function svsluList(player, admin) {
  const site = svsluArenaTag(player.server)
  const teamId = svsluTeamId(player)
  const dMin = Math.ceil(svsluRemainingMs(player.server, teamId, 'daily') / 60000)
  const bMin = Math.ceil(svsluRemainingMs(player.server, teamId, 'bounty') / 60000)
  const cdText = '日课池:' + (dMin > 0 ? dMin + '分钟冷却' : '可领') + ' | 悬赏池:' + (bMin > 0 ? bMin + '分钟冷却' : '可领')
  if (!site || !site.getBoolean('bound')) {
    player.tell((admin ? 'slu_arena: 未绑定 | ' : '§7古战场尚未在本世界绑定磁石。§r | ') + cdText)
    return 1
  }
  player.tell('§d[古战场] §b主世界 ' + site.getInt('x') + ' ' + site.getInt('y') + ' ' + site.getInt('z') +
    (site.getBoolean('active') ? ' §6进行中' : ' §a空闲（主手持券右击）') + ' §7| ' + cdText)
  return 1
}

function svsluManage(player, recover) {
  const site = svsluArenaTag(player.server)
  let marker = ''
  if (!site || !site.getBoolean('bound')) {
    player.tell('§7尚未绑定古战场磁石。')
    return 0
  }
  if (!recover) {
    if (site.getBoolean('active')) {
      player.tell('§c挑战进行中，禁止解绑。')
      return 0
    }
    site.putBoolean('bound', false)
    player.tell('§a已解除古战场绑定。')
    return 1
  }
  if (!site.getBoolean('active') || !svsluOverworld(player.level) ||
      Math.floor(player.x) !== site.getInt('x') || Math.floor(player.y) - 1 !== site.getInt('y') ||
      Math.floor(player.z) !== site.getInt('z')) {
    player.tell('§c请站回占用中的古战场磁石上方执行恢复。')
    return 0
  }
  marker = 'svs_soul_arena_' + site.getInt('attempt')
  if (!svsluLoaded(player.server, site) ||
      player.server.runCommandSilent('execute unless entity @e[tag=' + marker + ',limit=1]') <= 0) {
    player.tell('§c场地未加载或本场英魂仍在。')
    return 0
  }
  site.putBoolean('active', false)
  player.tell('§a古战场已恢复空闲。')
  return 1
}

function svsluKeyOwns(data, mobId, type) {
  let summoned = null, phases = null
  if (!SVSLU_Nbt) return false
  summoned = data.get('SummonedMobUUID')
  if (!summoned || !mobId || !SVSLU_Nbt.compareNbt(mobId, summoned, false)) return false
  if (String(data.getString('KeyState')) !== 'DISAPPEARED' || String(data.getString('SummonedMobRL')) !== type) return false
  phases = data.getList('PhaseChain', 8)
  return !data.getBoolean('MultiPhaseBoss') && (phases.size() < 2 || data.getInt('PhaseIndex') === phases.size() - 1)
}

function svsluCheckDailyBossDeath(event, killer) {
  let mob = event.entity, keys = null, mobId = null, key = null, keyCopy = null, mobCopy = null, kId = ''
  let elapsed = 0, pUuid = String(killer.uuid), targetMobId = null
  if (!SVSLU_Key) return
  try {
    if (String(mob.level.dimension) !== String(killer.level.dimension)) return
    keys = mob.level.getEntitiesOfClass(SVSLU_Key, mob.getBoundingBox().inflate(66))
    if (!keys || !keys.size()) return
    mobId = mob.getNbt().get('UUID')
    for (let i = 0; i < keys.size(); i++) {
      key = keys.get(i)
      if (Math.abs(key.x - killer.x) > 30 || Math.abs(key.z - killer.z) > 30 ||
          killer.y < key.y - 2 || killer.y > key.y + 62) continue
      if (svsluKeyOwns(key.getNbt(), mobId, String(mob.type))) {
        keyCopy = key
        mobCopy = mob
        targetMobId = mobId
        kId = String(killer.type)
        svsluWaiting.push({
          check: server => {
            let players = null, p = null, data = null
            elapsed++
            if (elapsed > 200 || mobCopy.health > 0) return false
            if (elapsed % 5 !== 0) return true
            data = keyCopy.getNbt()
            if (svsluKeyOwns(data, targetMobId, kId)) return true
            if (String(data.getString('KeyState')) !== 'DISABLED' || data.get('SummonedMobUUID')) return false
            players = server.getPlayers()
            for (let pi = 0; pi < players.size(); pi++) {
              p = players.get(pi)
              if (String(p.uuid) === pUuid) {
                global.svsAwardSoulTicket(p, 'daily')
                break
              }
            }
            return false
          }
        })
        return
      }
    }
  } catch (e) { svsluWarn('daily_watch', e) }
}

ServerEvents.tick(event => {
  let jobs = null, job = null, players = null, p = null, team = null, file = null
  let pools = null, tid = '', rem = 0, task = null, seenKey = ''
  if (svsluWaiting.length) {
    jobs = svsluWaiting
    svsluWaiting = []
    for (let i = 0; i < jobs.length; i++) {
      job = jobs[i]
      try {
        if (job.check(event.server)) svsluWaiting.push(job)
      } catch (e) { svsluWarn('wait_job', e) }
    }
  }
  svsluTicks++
  if (svsluTicks % 40 !== 0) return
  try {
    file = SVSLU_QuestFile.INSTANCE
    if (!file) return
    pools = svsluPools(event.server)
    players = event.server.getPlayers()
    for (let pi = 0; pi < players.size(); pi++) {
      p = players.get(pi)
      team = SVSLU_Team.get(p)
      if (!team) continue
      tid = String(team.getTeamId())
      for (let ti = 0; ti < SVSLU_DAILY_TASKS.length; ti++) {
        task = file.getTask(file.getID(SVSLU_DAILY_TASKS[ti]))
        if (!task || !team.isCompleted(task)) continue
        seenKey = 'seen_ftb_' + SVSLU_DAILY_TASKS[ti] + '_' + tid
        if (!pools.getBoolean(seenKey)) {
          pools.putBoolean(seenKey, true)
          global.svsAwardSoulTicket(p, 'daily')
        }
      }
    }
  } catch (e) { svsluWarn('tick_daily', e) }
})

BlockEvents.rightClicked('minecraft:lodestone', event => {
  const player = event.player, block = event.block, item = event.item
  let site = null, nbt = null
  if (String(event.hand).toUpperCase() !== 'MAIN_HAND') return
  if (String(item.id) !== 'minecraft:paper') return
  nbt = item.nbt
  if (!nbt || !nbt.getBoolean('svs_soul_ticket')) return
  if (!svsluOverworld(player.level)) return
  site = svsluArenaTag(player.server)
  if (!site || !site.getBoolean('bound')) return
  if (site.getInt('x') !== block.x || site.getInt('y') !== block.y || site.getInt('z') !== block.z) return
  svsluStartFight(player, item, site)
  event.cancel()
})

EntityEvents.death(event => {
  const mob = event.entity, typeId = String(mob.type)
  let site = null, tags = null, marker = '', killer = null, pools = null, tid = '', count = 0
  if (typeId.indexOf('slu:boss_') === 0) {
    site = svsluArenaTag(mob.server)
    if (site && site.getBoolean('active')) {
      tags = mob.getNbt().getList('Tags', 8)
      marker = 'svs_soul_arena_' + site.getInt('attempt')
      for (let i = 0; i < tags.size(); i++) {
        if (String(tags.getString(i)) === marker) {
          site.putBoolean('active', false)
          break
        }
      }
    }
  }
  try { killer = SVSLU_Helper.attackerOf(event.source) } catch (e) { }
  if (!(killer instanceof SVSLU_ServerPlayer)) return
  if (typeId === 'minecraft:warden' || typeId === 'minecraft:wither') {
    svsluCheckDailyBossDeath(event, killer)
    return
  }
  if (svsluIsBountyTarget(typeId)) {
    global.svsAwardSoulTicket(killer, 'bounty')
    return
  }
  if (SVSLU_SPORE_ELITES[typeId]) {
    pools = svsluPools(killer.server)
    tid = svsluTeamId(killer)
    count = pools.getInt('bounty_elite_' + tid) + 1
    if (count >= SVSLU_ELITE_THRESHOLD) {
      if (global.svsAwardSoulTicket(killer, 'bounty')) {
        pools.putInt('bounty_elite_' + tid, 0)
      } else {
        pools.putInt('bounty_elite_' + tid, SVSLU_ELITE_THRESHOLD)
      }
    } else {
      pools.putInt('bounty_elite_' + tid, count)
    }
  }
})

ServerEvents.commandRegistry(event => {
  const literal = name => event.commands.literal(name)
  const soul = literal('soul').then(literal('list').executes(ctx => ctx.source.player ? svsluList(ctx.source.player, false) : 0))
  soul.then(literal('status').requires(s => s.hasPermission(2)).executes(ctx => ctx.source.player ? svsluList(ctx.source.player, true) : 0))
  const bind = literal('bind').requires(s => s.hasPermission(2))
  Object.keys(SVSLU_DIRECTIONS).forEach(dir => {
    bind.then(literal(dir).executes(ctx => ctx.source.player ? svsluBind(ctx.source.player, dir) : 0))
  })
  soul.then(bind)
  soul.then(literal('unbind').requires(s => s.hasPermission(2)).executes(ctx => ctx.source.player ? svsluManage(ctx.source.player, false) : 0))
  soul.then(literal('recover').requires(s => s.hasPermission(2)).executes(ctx => ctx.source.player ? svsluManage(ctx.source.player, true) : 0))
  soul.then(literal('grant_daily').requires(s => s.hasPermission(2)).executes(ctx => ctx.source.player ? (global.svsAwardSoulTicket(ctx.source.player, 'daily') ? 1 : 0) : 0))
  event.register(literal('svs').then(soul))
})
