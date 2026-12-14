// Stand-ins for the command dispatcher, right-click/death events, world and FTB file.
var global = {}
var handlers = {}, rootCommand, errors = [], calls = [], spawned = []
var loaded = true, canSpawn = true, blocks = {}, difficulty = 'NORMAL'
var console = {warn:function(s) { errors.push(s) }, info:function() {}}
var ServerEvents = { commandRegistry:function(f) { handlers.commands = f } }
var BlockEvents = { rightClicked:function(id, f) { handlers.block = id; handlers.use = f } }
var EntityEvents = { death:function(f) { handlers.death = f } }
var PlayerEvents = { loggedIn:function(f) { handlers.join = f } }
function expect(actual, expected, label) {
  if (actual !== expected) throw Error(label + ' expected ' + expected + ', got ' + actual)
}
function Compound() { this.data = {} }
Compound.prototype.get = function(k) { return this.data[k] }
Compound.prototype.put = function(k, v) { this.data[k] = v }
Compound.prototype.putInt = Compound.prototype.put
Compound.prototype.putBoolean = Compound.prototype.put
Compound.prototype.putString = Compound.prototype.put
Compound.prototype.getInt = function(k) { return this.data[k] || 0 }
Compound.prototype.getBoolean = function(k) { return !!this.data[k] }
Compound.prototype.getString = function(k) { return this.data[k] || '' }
function KillTask(entity, id) { this.target = entity; this.owner = {id:id} }
KillTask.prototype.writeData = function(nbt) { nbt.putString('entity', this.target) }
KillTask.prototype.getQuest = function() { return this.owner }
var captain = 'aquamirae:captain_cornelia', melkor = 'souls_like_bosses:melkor', night = 'souls_like_bosses:nightlord'
function tasks(a) {
  return {size:function() { return a.length }, get:function(i) { return a[i] }}
}
var rhyza = 'monsterexpansion:rhyza'
var dune = 'jerotesvillage:duneshockler', desert = false
var all = tasks([{}, new KillTask(rhyza,'first'), new KillTask(dune,'storm'), new KillTask(captain,'sea'), new KillTask(melkor,'clock'), new KillTask(night,'throne')])
var classes = {
  'net.minecraft.nbt.CompoundTag': Compound,
  'net.minecraft.world.level.block.Block': {canSupportRigidBlock:function(level, pos) {
    var id = level.getBlock(pos.x,pos.y,pos.z).id
    return id !== 'minecraft:air' && id !== 'minecraft:water'
  }},
  'dev.ftb.mods.ftbquests.quest.ServerQuestFile': {INSTANCE:{getAllTasks:function() {return all}}},
  'dev.ftb.mods.ftbquests.quest.TeamData': {get:function(player) {return player.team}},
  'dev.ftb.mods.ftbquests.quest.task.KillTask': KillTask
}
var Java = {loadClass:function(k) { if (!classes[k]) throw Error(k); return classes[k] }}
var storage = new Compound()
var world = {
  dimension:{location:function(){return 'minecraft:overworld'}},
  getPersistentData:function() {return storage},
  getBlock:function(x, y, z) {
    var id = blocks[[x,y,z].join()] || (y === 69 ? 'minecraft:stone' : 'minecraft:air')
    return {id:id,x:x,y:y,z:z,pos:{x:x,y:y,z:z}}
  }
}
var server = {
  overworld:function() {return world},
  runCommandSilent:function(cmd) {
    calls.push(cmd)
    if (cmd === 'difficulty') return difficulty === 'PEACEFUL' ? 0 : 2
    if (cmd.indexOf('if loaded') >= 0 && !loaded) return 0
    if (cmd.indexOf('if biome ') >= 0) return desert && cmd.endsWith(' #forge:is_desert') ? 1 : 0
    var match = / summon ([\w:]+) run tag @s add ([\w-]+)$/.exec(cmd)
    if (match) {
      if (!canSpawn) return 0
      spawned.push({type:match[1], marker:match[2], cmd:cmd})
    } else if (cmd.indexOf('unless entity @e[') >= 0) {
      return spawned.some(function(s) {return s.alive && cmd.indexOf(s.marker) >= 0}) ? 0 : 1
    }
    return 1
  }
}
function Player(op) {
  this.op = op; this.server = server; this.level = world; this.messages = []
  this.x = -4.2; this.y = 70; this.z = 20.6
  this.team = {open:{},done:{},canStartTasks:function(q) {return !!this.open[q.id]},isCompleted:function(q) {return !!this.done[q.id]}}
}
Player.prototype.tell = function(s) { this.messages.push(String(s)) }
function literal(key) {
  return {key:key,children:{},requires:function(f) { this.allow=f; return this },
    executes:function(f) { this.run=f; return this },
    then:function(node) { this.children[node.key]=node; return this }}
}
function command(p, name) {
  var path = name.split(' '), cursor = rootCommand
  var ctx = {source:{player:p,hasPermission:function(n) { return p.op && n >= 2 }}}
  expect(cursor.key, path[0], name)
  for (var i=1; i<path.length; i++) {
    cursor = cursor.children[path[i]]
    if (!cursor) throw Error('unknown command ' + name)
    if (cursor.allow && !cursor.allow(ctx.source)) return 0
  }
  return cursor.run(ctx)
}
function click(p, x, z, item, hand) {
  var e = {player:p,block:world.getBlock(x,69,z),item:{id:item || 'minecraft:air'},hand:hand || 'MAIN_HAND',
    cancel:function() {this.cancelled = true}}
  if (e.block.id === handlers.block) handlers.use(e)
  return !!e.cancelled
}
function death(entity) {
  entity.alive = false
  handlers.death({entity:{type:entity.type,level:world,server:server,getNbt:function() {
    return {getList:function(k,t) {
      expect(k,'Tags','scoreboard tags')
      expect(t,8,'string tag type')
      return {size:function(){return 2},getString:function(i){return i ? entity.marker : 'unrelated'}}
    }}
  }}})
}
