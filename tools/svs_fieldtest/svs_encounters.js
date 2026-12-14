// 仅随场次试验包加载。读取 FTB 任务，不注册可手动完成的按钮，不自行发奖。
const SVSE_File = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
const SVSE_Team = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')
const SVSE_Player = Java.loadClass('net.minecraft.server.level.ServerPlayer')
const SVSE_Helper = Java.loadClass('com.svs.tweak.kubejs.SvsDamageHelper')
const SVSE_Tag = Java.loadClass('net.minecraft.nbt.CompoundTag')
const SVSE_Father = Java.loadClass('com.nitespring.bloodborne.common.entities.mobs.boss.FatherGascoigneBossEntity')
const SVSE_GAS = 'gascoigne_full_encounter'
let svseWaiting = []
let svseWarnings = {}

function svseGoal(player, target) {
  if (!(player instanceof SVSE_Player)) return null
  const file = SVSE_File.INSTANCE
  const team = SVSE_Team.get(player)
  const definitions = global.svsQuestV2Bindings || []
  if (!file || !team) return null
  let task = null, b = null
  for (let i = 0; i < definitions.length; i++) {
    b = definitions[i]
    if (b.kind !== 'bridge' || b.target !== target || b.count !== 1) continue
    task = file.getTask(file.getID(b.task_id))
    if (!task || !team.canStartTasks(task.getQuest()) || team.isCompleted(task)) return null
    return {team: team, task: task, id: String(team.getTeamId())}
  }
  return null
}

function svseAttacker(event) {
  return SVSE_Helper.attackerOf(event.source)
}

// 只在等待原模组确认结算或转阶段时有工作。一个场次的异常不能阻断其他玩家。
ServerEvents.tick(event => {
  if (!svseWaiting.length) return
  const jobs = svseWaiting
  svseWaiting = []
  let job = null
  for (let i = 0; i < jobs.length; i++) {
    job = jobs[i]
    try {
      if (job.check(event.server)) svseWaiting.push(job)
    } catch (e) {
      if (!svseWarnings[job.kind]) console.warn('[SVS-场次] ' + job.kind + ' 终止核对 ' + e)
      svseWarnings[job.kind] = true
    }
  }
})

// 人形受击时只登记已开放任务的队伍。原模组 transform() 把位置与剩余生命交给新实体，
// 加入世界后才 discard 人形。等下一次 tick 确认移除原因，再把该场参战队伍交给兽形。
EntityEvents.hurt('bloodandmadness:father_gascoigne', event => {
  if (!(event.damage > 0)) return
  const goal = svseGoal(svseAttacker(event), SVSE_GAS)
  if (!goal) return
  const data = event.entity.getPersistentData()
  const teams = data.get('svs_gas_teams') || new SVSE_Tag()
  teams.putBoolean(goal.id, true)
  data.put('svs_gas_teams', teams)
})

EntityEvents.spawned('bloodandmadness:gascoigne_beast', event => {
  const beast = event.entity
  const humans = event.level.getEntitiesOfClass(SVSE_Father, beast.getBoundingBox().inflate(1))
  if (humans.size() !== 1) return
  const source = humans.get(0)
  const participants = source.getPersistentData().get('svs_gas_teams')
  if (!participants || source.x !== beast.x || source.y !== beast.y || source.z !== beast.z) return
  if (source.health <= 0 || beast.health !== Math.min(source.health, beast.maxHealth)) return
  if (source.timesStunned < 3 && source.health > source.maxHealth / 3) return
  svseWaiting.push({kind: SVSE_GAS, check: () => {
    if (String(source.getRemovalReason()).toUpperCase() === 'DISCARDED') {
      beast.getPersistentData().put('svs_gas_transformed', participants)
    }
    return false
  }})
})

EntityEvents.death('bloodandmadness:gascoigne_beast', event => {
  const teams = event.entity.getPersistentData().get('svs_gas_transformed')
  if (!teams) return
  const goal = svseGoal(svseAttacker(event), SVSE_GAS)
  if (goal && teams.getBoolean(goal.id)) goal.team.addProgress(goal.task, 1)
})

const SVSE_Key = Java.loadClass('com.pla.pladailyboss.entity.KeyEntity')
const SVSE_Nbt = Java.loadClass('net.minecraft.nbt.NbtUtils')
const SVSE_DAILY = 'daily_boss_victory'

function svseOnline(server, uuid) {
  const players = server.getPlayers()
  for (let i = 0; i < players.size(); i++) {
    if (String(players.get(i).uuid) === uuid) return players.get(i)
  }
  return null
}

function svseOwns(data, mobId, type) {
  const summoned = data.get('SummonedMobUUID')
  if (!summoned || !mobId || !SVSE_Nbt.compareNbt(mobId, summoned, false)) return false
  if (String(data.getString('KeyState')) !== 'DISAPPEARED' || String(data.getString('SummonedMobRL')) !== type) return false
  const phases = data.getList('PhaseChain', 8)
  return !data.getBoolean('MultiPhaseBoss') && (phases.size() < 2 || data.getInt('PhaseIndex') === phases.size() - 1)
}

// 核实原版钥匙持有本场实体的 UUID。死亡事件可能被撤销，须等钥匙清空实体并进入冷却。
function svseWatchDaily(key, mob, mobId, teamId, playerId) {
  let elapsed = 0
  svseWaiting.push({kind: SVSE_DAILY, check: server => {
    elapsed++
    if (elapsed > 200 || mob.health > 0) return false
    if (elapsed % 5 !== 0) return true
    const data = key.getNbt()
    if (svseOwns(data, mobId, String(mob.type))) return true
    if (String(data.getString('KeyState')) !== 'DISABLED' || data.get('SummonedMobUUID')) return false
    const player = svseOnline(server, playerId)
    const goal = svseGoal(player, SVSE_DAILY)
    if (goal && goal.id === teamId) goal.team.addProgress(goal.task, 1)
    return false
  }})
}

function svseDaily(event) {
  const player = svseAttacker(event)
  const goal = svseGoal(player, SVSE_DAILY)
  if (!goal) return
  const mob = event.entity
  if (String(mob.level.dimension) !== String(player.level.dimension)) return
  const keys = mob.level.getEntitiesOfClass(SVSE_Key, mob.getBoundingBox().inflate(66))
  if (!keys.size()) return
  const mobId = mob.getNbt().get('UUID')
  let key = null
  for (let i = 0; i < keys.size(); i++) {
    key = keys.get(i)
    // KeyEntity 控制的原生区域沿 X/Z 各 30 格，高 62 格。
    if (Math.abs(key.x - player.x) > 30 || Math.abs(key.z - player.z) > 30 ||
        player.y < key.y - 2 || player.y > key.y + 62) continue
    if (svseOwns(key.getNbt(), mobId, String(mob.type))) {
      svseWatchDaily(key, mob, mobId, goal.id, String(player.uuid))
      return
    }
  }
}

// 只为当前 DailyBoss 自带的两种配置注册死亡监听。
EntityEvents.death('minecraft:warden', svseDaily)
EntityEvents.death('minecraft:wither', svseDaily)

const SVSE_Altar = Java.loadClass('net.jrdemiurge.skyarena.block.entity.AltarBlockEntity')
const SVSE_SKY = 'sky_arena_final_wave'

// 原生 difficulty_level_1 在每次领波次奖励时都会触发，不能直接作为完整场次的判据。
// 右击时只记录前态，随后核对同一祭坛、起战者、出怪、原生结算时间和个人难度递增。
function svseSky(player, block) {
  const altar = block.entity
  if (!(altar instanceof SVSE_Altar) || altar.isBattlePhaseActive() || String(altar.getArenaType()) !== 'sky_arena') return
  const start = svseGoal(player, SVSE_SKY)
  if (!start) return
  const playerId = String(player.uuid), dimension = String(player.level.dimension), teamId = start.id
  const auto = altar.isAutoWaveRun()
  let difficulty = altar.getDifficultyLevel(player), lastEnd = altar.getBattleEndTime()
  let seen = false, waiting = 0, elapsed = 0
  if (auto && difficulty !== 1) return
  svseWaiting.push({kind: SVSE_SKY, check: server => {
    elapsed++
    if (elapsed > 1 && elapsed % 5 !== 0) return true
    const p = svseOnline(server, playerId)
    if (!p || String(p.level.dimension) !== dimension) return false
    const owner = altar.getActivatingPlayer()
    if (!owner || String(owner.uuid) !== playerId || altar.isAutoWaveRun() !== auto) return false
    const radius = altar.getBattleLossDistance()
    if (Math.abs(p.x - block.x) > radius || Math.abs(p.z - block.z) > radius) return false
    const level = altar.getDifficultyLevel(p)
    if (altar.isBattlePhaseActive()) {
      if (altar.getBattleDifficultyLevel() !== difficulty || level !== difficulty) return false
      if (altar.summonedMobs.size() > 0) seen = true
      return !!SVSE_Altar.getAltarPosForPlayer(p)
    }
    if (!seen) {
      // 自动波次原生倒计时为 100 tick，倒计时内要等到下一波实际出怪。
      waiting += 5
      return auto && waiting <= 120 && !!SVSE_Altar.getAltarPosForPlayer(p)
    }
    if (altar.getBattleEndTime() === lastEnd || level !== difficulty + 1 || altar.summonedMobs.size()) return false
    if (auto && altar.isBattleOngoing(level)) {
      difficulty = level
      lastEnd = altar.getBattleEndTime()
      waiting = 0
      seen = false
      return true
    }
    const goal = svseGoal(p, SVSE_SKY)
    if (goal && goal.id === teamId) goal.team.addProgress(goal.task, 1)
    return false
  }})
}

BlockEvents.rightClicked('skyarena:altar_battle', event => svseSky(event.player, event.block))
BlockEvents.rightClicked('skyarena:altar_battle_top', event => svseSky(event.player, event.block.down))
