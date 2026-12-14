// 指定挑战点。每个世界、每个 Boss 一处，只有 OP 能登记。任务、掉落和击杀归属仍由原模组处理。
const SVSA_BOSSES = [
  { id: 'rhyza', name: '锐爪兽', type: 'monsterexpansion:rhyza' },
  { id: 'duneshockler', name: '沙行雷虫', type: 'jerotesvillage:duneshockler', radius: 2, height: 8, desert: true },
  { id: 'cornelia', name: '船长科妮莉亚', type: 'aquamirae:captain_cornelia' },
  { id: 'melkor', name: 'Melkor', type: 'souls_like_bosses:melkor' },
  { id: 'nightlord', name: '暗夜领主', type: 'souls_like_bosses:nightlord' }
]
const SVSA_DIRECTIONS = { north: [0, -12], east: [12, 0], south: [0, 12], west: [-12, 0] }
const SVSA_Tag = Java.loadClass('net.minecraft.nbt.CompoundTag')
const SVSA_Block = Java.loadClass('net.minecraft.world.level.block.Block')
const SVSA_QuestFile = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
const SVSA_Team = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')
const SVSA_Kill = Java.loadClass('dev.ftb.mods.ftbquests.quest.task.KillTask')
let svsaTasks = null
let svsaQuests = {}

function svsaOverworld(level) {
  const dim = level.dimension
  return String(dim.location ? dim.location() : dim) === 'minecraft:overworld'
}

// 只缓存任务定义，重载后按新列表重新查找。章节改序、任务 ID 变化都不影响实体匹配。
function svsaQuest(type) {
  const file = SVSA_QuestFile.INSTANCE
  if (!file) return null
  const tasks = file.getAllTasks()
  let task = null, data = null, entity = ''
  if (svsaTasks !== tasks) {
    svsaQuests = {}
    for (let i = 0; i < tasks.size(); i++) {
      task = tasks.get(i)
      if (!(task instanceof SVSA_Kill)) continue
      data = new SVSA_Tag()
      task.writeData(data)
      entity = String(data.getString('entity'))
      // 目标缺失或存在多个击杀任务时，拒绝猜测解锁条件。
      svsaQuests[entity] = svsaQuests[entity] === undefined ? task.getQuest() : null
    }
    svsaTasks = tasks
  }
  return svsaQuests[type]
}

function svsaAccess(player, boss) {
  const quest = svsaQuest(boss.type)
  const team = SVSA_Team.get(player)
  if (!quest || !team) return 'unknown'
  return team.isCompleted(quest) || team.canStartTasks(quest) ? 'open' : 'locked'
}

function svsaSite(world, boss) {
  return world.getPersistentData().get('svs_arena_' + boss.id)
}

// 给外置任务追踪器的只读快照。未开放的目标不透露位置，外部脚本拿不到存档对象。
global.svsChallengeState = (player, id) => {
  let boss = null, site = null, completed = false
  for (let i = 0; i < SVSA_BOSSES.length; i++) {
    boss = SVSA_BOSSES[i]
    if (boss.id !== id) continue
    if (svsaAccess(player, boss) !== 'open') return null
    completed = SVSA_Team.get(player).isCompleted(svsaQuest(boss.type))
    site = svsaSite(player.server.overworld(), boss)
    if (!site || !site.getBoolean('bound')) return { completed: completed, bound: false }
    return { completed: completed, bound: true, x: site.getInt('x'), y: site.getInt('y'), z: site.getInt('z') }
  }
  return null
}

function svsaLocation(site) {
  return site.getInt('x') + ' ' + site.getInt('y') + ' ' + site.getInt('z')
}

function svsaMarker(boss, attempt) {
  return 'svs_arena_' + boss.id + '_' + attempt
}

function svsaList(player, admin) {
  const world = player.server.overworld()
  let site = null, boss = null, access = '', locked = 0
  for (let i = 0; i < SVSA_BOSSES.length; ++i) {
    boss = SVSA_BOSSES[i]
    site = svsaSite(world, boss)
    access = svsaAccess(player, boss)
    if (admin) {
      player.tell(boss.id + ' · ' + (site && site.getBoolean('bound') ?
        svsaLocation(site) + (site.getBoolean('active') ? ' · 进行中' : ' · 空闲') : '未绑定') +
        (access === 'unknown' ? ' · 任务关联异常' : ''))
    } else if (access === 'unknown') player.tell('§c有挑战任务关联异常，请联系管理员。')
    else if (access !== 'open') locked++
    else if (!site || !site.getBoolean('bound')) player.tell('§7' + boss.name + ' · 本世界尚未设置场地。')
    else player.tell('§b' + boss.name + ' · 主世界 ' + svsaLocation(site) +
      (site.getBoolean('active') ? ' §6挑战进行中' : ' §a主手空手右击磁石'))
  }
  if (locked) player.tell('§7还有 ' + locked + ' 个挑战会随击杀任务开放。')
  return 1
}

PlayerEvents.loggedIn(event => {
  const world = event.player.server.overworld()
  let site = null
  for (let i = 0; i < SVSA_BOSSES.length; i++) {
    site = svsaSite(world, SVSA_BOSSES[i])
    if (site && site.getBoolean('bound')) {
      event.player.tell('§7输入 §b/svs arena list §7查看已开放的挑战场地。')
      return
    }
  }
})

// 两个魂系 Boss 的碰撞箱为 1.2 × 6.4，雷虫为 4 × 8。先查覆盖区块再读取地形。
function svsaLoaded(server, site, boss) {
  const x = site.getInt('spawnX'), y = site.getInt('y'), z = site.getInt('spawnZ')
  const r = boss.radius || 1
  let command = 'execute in minecraft:overworld'
  for (let dx = -r; dx <= r; dx += 2*r) {
    for (let dz = -r; dz <= r; dz += 2*r) {
      command += ' if loaded ' + (x + dx) + ' ' + y + ' ' + (z + dz)
    }
  }
  return server.runCommandSilent(command) > 0
}

function svsaReady(player, site, boss) {
  const world = player.level
  const x = site.getInt('spawnX'), y = site.getInt('y'), z = site.getInt('spawnZ')
  const r = boss.radius || 1, h = boss.height || 7, side = 2*r + 1, pad = side + '×' + side
  let floor = null, id = ''
  if (!svsaLoaded(player.server, site, boss)) {
    player.tell('§c场地未加载，请靠近场地后重试。')
    return false
  }
  if (boss.desert && player.server.runCommandSilent('execute in minecraft:overworld if biome ' +
      x + ' ' + (y + 1) + ' ' + z + ' #forge:is_desert') <= 0) {
    player.tell('§c沙行雷虫的场地中心须在主世界沙漠内。')
    return false
  }
  for (let dx = -r; dx <= r; ++dx) {
    for (let dz = -r; dz <= r; ++dz) {
      floor = world.getBlock(x + dx, y, z + dz)
      if (!SVSA_Block.canSupportRigidBlock(world, floor.pos)) {
        player.tell('§c请修复场地中心的 ' + pad + ' 实心地面。')
        return false
      }
      for (let dy = 1; dy <= h; ++dy) {
        id = String(world.getBlock(x + dx, y + dy, z + dz).id)
        if (id === 'minecraft:air' || id === 'minecraft:cave_air') continue
        player.tell('§c场地中心 ' + pad + ' 范围需要留出 ' + h + ' 格净空。')
        return false
      }
    }
  }
  return true
}

function svsaBind(player, boss, direction) {
  const world = player.level
  const x = Math.floor(player.x), y = Math.floor(player.y) - 1, z = Math.floor(player.z)
  const offset = SVSA_DIRECTIONS[direction]
  if (!svsaOverworld(world) || String(world.getBlock(x, y, z).id) !== 'minecraft:lodestone') {
    player.tell('§c请站在主世界指定场地的磁石正上方。')
    return 0
  }
  const site = svsaSite(world, boss) || new SVSA_Tag()
  let existing = null, separation = 0
  if (site.getBoolean('bound')) {
    player.tell('§c已绑定在 ' + svsaLocation(site) + '。迁移前请先解绑。')
    return 0
  }
  for (let i = 0; i < SVSA_BOSSES.length; ++i) {
    existing = svsaSite(world, SVSA_BOSSES[i])
    if (!existing || !existing.getBoolean('bound')) continue
    if (existing.getInt('x') === x && existing.getInt('y') === y && existing.getInt('z') === z) {
      player.tell('§c这块磁石已经绑定其他挑战。')
      return 0
    }
    separation = (SVSA_BOSSES[i].radius || 1) + (boss.radius || 1)
    if (Math.abs(existing.getInt('spawnX') - x - offset[0]) <= separation &&
        Math.abs(existing.getInt('spawnZ') - z - offset[1]) <= separation &&
        existing.getInt('y') <= y + (boss.height || 7) && existing.getInt('y') + (SVSA_BOSSES[i].height || 7) >= y) {
      player.tell('§c两个挑战的出生点重叠，请调整场地。')
      return 0
    }
  }
  site.putInt('x', x)
  site.putInt('y', y)
  site.putInt('z', z)
  site.putInt('spawnX', x + offset[0])
  site.putInt('spawnZ', z + offset[1])
  if (!svsaReady(player, site, boss)) return 0
  site.putBoolean('bound', true)
  world.getPersistentData().put('svs_arena_' + boss.id, site)
  player.tell('§a' + boss.name + ' · 已绑定 ' + svsaLocation(site) + '，主手空手右击开始。')
  return 1
}

function svsaManage(player, boss, recover) {
  const site = svsaSite(player.server.overworld(), boss)
  if (!site || !site.getBoolean('bound')) {
    player.tell('§7尚未绑定该挑战。')
    return 0
  }
  if (!recover) {
    if (site.getBoolean('active')) {
      player.tell('§c挑战进行中，不能解绑。')
      return 0
    }
    site.putBoolean('bound', false)
    player.tell('§a已解除绑定，保留场地和所有方块。')
    return 1
  }
  if (!site.getBoolean('active') || !svsaOverworld(player.level) || Math.floor(player.x) !== site.getInt('x') ||
      Math.floor(player.y) - 1 !== site.getInt('y') || Math.floor(player.z) !== site.getInt('z')) {
    player.tell('§c仅限在占用中的挑战点上执行。主世界 ' + svsaLocation(site))
    return 0
  }
  const marker = svsaMarker(boss, site.getInt('attempt'))
  if (!svsaLoaded(player.server, site, boss) ||
      player.server.runCommandSilent('execute unless entity @e[tag=' + marker + ',limit=1]') <= 0) {
    player.tell('§c场地未加载或本场 Boss 仍存在。')
    return 0
  }
  site.putBoolean('active', false)
  player.tell('§a场地已恢复空闲，未结算任务和奖励。')
  return 1
}

ServerEvents.commandRegistry(event => {
  const literal = name => event.commands.literal(name)
  const arena = literal('arena').then(literal('list').executes(ctx => ctx.source.player ? svsaList(ctx.source.player, false) : 0))
  arena.then(literal('status').requires(source => source.hasPermission(2))
    .executes(ctx => ctx.source.player ? svsaList(ctx.source.player, true) : 0))
  const bind = literal('bind').requires(source => source.hasPermission(2))
  const unbind = literal('unbind').requires(source => source.hasPermission(2))
  const recover = literal('recover').requires(source => source.hasPermission(2))
  SVSA_BOSSES.forEach(boss => {
    const node = literal(boss.id)
    Object.keys(SVSA_DIRECTIONS).forEach(dir => {
      node.then(literal(dir).executes(ctx => ctx.source.player ? svsaBind(ctx.source.player, boss, dir) : 0))
    })
    bind.then(node)
    unbind.then(literal(boss.id).executes(ctx => ctx.source.player ? svsaManage(ctx.source.player, boss, false) : 0))
    recover.then(literal(boss.id).executes(ctx => ctx.source.player ? svsaManage(ctx.source.player, boss, true) : 0))
  })
  event.register(literal('svs').then(arena.then(bind).then(unbind).then(recover)))
})

function svsaStart(player, boss, site) {
  const access = svsaAccess(player, boss)
  if (access !== 'open') {
    player.tell(access === 'locked' ? '§7先开放对应的击杀任务。' : '§c任务关联异常，请联系管理员。')
    return
  }
  if (site.getBoolean('active')) {
    player.tell('§6' + boss.name + ' 的挑战正在进行。')
    return
  }
  // 原版不带参数的 difficulty 只查询，返回难度 ID。0 为和平。
  if (player.server.runCommandSilent('difficulty') <= 0) {
    player.tell('§c和平模式下无法开始挑战。')
    return
  }
  if (!svsaReady(player, site, boss)) return
  const x = site.getInt('spawnX') + 0.5, y = site.getInt('y') + 1, z = site.getInt('spawnZ') + 0.5
  const attempt = site.getInt('attempt') + 1
  // execute summon 保留原模组 finalizeSpawn（装备、阶段、属性），只给本次实体加唯一标记。
  const command = 'execute in minecraft:overworld positioned ' + x + ' ' + y + ' ' + z +
    ' unless entity @e[type=' + boss.type + ',distance=..32,limit=1] summon ' + boss.type +
    ' run tag @s add ' + svsaMarker(boss, attempt)
  if (player.server.runCommandSilent(command) <= 0) {
    player.tell('§c召唤失败，请检查场内是否已有同类 Boss。')
    return
  }
  site.putInt('attempt', attempt)
  site.putBoolean('active', true)
  player.tell('§6' + boss.name + ' · 挑战开始。')
}

BlockEvents.rightClicked('minecraft:lodestone', event => {
  const player = event.player, block = event.block
  if (String(event.hand).toUpperCase() !== 'MAIN_HAND' || String(event.item.id) !== 'minecraft:air') return
  if (!svsaOverworld(player.level)) return
  let site = null
  for (let i = 0; i < SVSA_BOSSES.length; ++i) {
    site = svsaSite(player.level, SVSA_BOSSES[i])
    if (!site || !site.getBoolean('bound')) continue
    if (site.getInt('x') !== block.x || site.getInt('y') !== block.y || site.getInt('z') !== block.z) continue
    svsaStart(player, SVSA_BOSSES[i], site)
    event.cancel()
    return
  }
})

// 存档跨区块卸载和重启保留占用状态。误杀别处同类 Boss 或收到上一场的死亡通知均不能解锁。
EntityEvents.death(event => {
  const mob = event.entity
  const type = String(mob.type)
  let boss = null, site = null, tags = null, marker = ''
  for (let i = 0; i < SVSA_BOSSES.length; ++i) {
    boss = SVSA_BOSSES[i]
    if (type !== boss.type) continue
    site = svsaSite(mob.server.overworld(), boss)
    if (!site || !site.getBoolean('active')) return
    tags = mob.getNbt().getList('Tags', 8)
    marker = svsaMarker(boss, site.getInt('attempt'))
    for (let j = 0; j < tags.size(); j++) {
      if (String(tags.getString(j)) === marker) {
        site.putBoolean('active', false)
        return
      }
    }
    return
  }
})
