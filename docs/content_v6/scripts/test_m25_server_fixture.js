// Rhino server fixture for testing svs_m25_hivemind.js (finite 3 waves + proto core + anti-cheese)
var handlers = { commands: [] }, errors = [], spawned = [], killedTags = [], rootCommand = null
var loaded = true, difficulty = 'NORMAL', blocks = {}, mockNow = 1797350000000

Date.now = function() { return mockNow }

var console = { warn: function(s) { errors.push(String(s)) }, info: function() {} }
var ServerEvents = {
  commandRegistry: function(f) { handlers.commands.push(f) },
  tick: function(f) { handlers.tick = f }
}
var BlockEvents = { rightClicked: function(id, f) { handlers.block = id; handlers.use = f } }
var EntityEvents = { death: function(f) { handlers.death = f } }

function Compound() { this.data = {} }
Compound.prototype.get = function(k) { return this.data[k] }
Compound.prototype.put = function(k, v) { this.data[k] = v }
Compound.prototype.putInt = Compound.prototype.put
Compound.prototype.putBoolean = Compound.prototype.put
Compound.prototype.putString = Compound.prototype.put
Compound.prototype.getInt = function(k) { return this.data[k] || 0 }
Compound.prototype.getBoolean = function(k) { return !!this.data[k] }
Compound.prototype.getString = function(k) { return this.data[k] || '' }

var storage = new Compound()
var world = {
  dimension: { location: function() { return 'minecraft:overworld' } },
  getPersistentData: function() { return storage },
  getBlock: function(x, y, z) {
    var id = blocks[[x, y, z].join()] || (y === 69 ? 'minecraft:stone' : 'minecraft:air')
    return { id: id, x: x, y: y, z: z, pos: { x: x, y: y, z: z } }
  }
}

function makeTeam(id) {
  return {
    id: id, open: {}, done: {}, progress: {},
    getTeamId: function() { return this.id },
    canStartTasks: function(q) { return !!this.open[q.id] },
    isCompleted: function(x) { return !!(this.done[x.id] || this.progress[x.id]) },
    addProgress: function(t, n) { this.progress[t.id] = (this.progress[t.id] || 0) + n }
  }
}

function Player(op, uuid, team, x, z) {
  this.op = op
  this.uuid = uuid
  this.username = uuid
  this.x = x; this.y = 70; this.z = z
  this.level = world
  this.server = server
  this.messages = []
  this.team = team
}
Player.prototype.tell = function(s) { this.messages.push(String(s)) }

var onlinePlayers = []
var server = {
  overworld: function() { return world },
  getPlayers: function() { return { size: function() { return onlinePlayers.length }, get: function(i) { return onlinePlayers[i] } } },
  runCommandSilent: function(cmd) {
    if (cmd === 'difficulty') return difficulty === 'PEACEFUL' ? 0 : 2
    if (cmd.indexOf('if loaded') >= 0 && !loaded) return 0
    var m = / summon ([\w:]+) run tag @s add ([\w-]+)$/.exec(cmd)
    if (m) {
      spawned.push({ type: m[1], tag: m[2], alive: true })
      return 1
    }
    var k = /^kill @e\[tag=([^\]]+)\]$/.exec(cmd)
    if (k) {
      killedTags.push(k[1])
      spawned.forEach(function(s) { if (s.tag === k[1]) s.alive = false })
      return 1
    }
    if (cmd.indexOf('unless entity @e[') >= 0) {
      return spawned.some(function(s) { return s.alive && cmd.indexOf(s.tag) >= 0 }) ? 0 : 1
    }
    return 1
  }
}

var questObj = { id: '0007F2E9945CCD17' }
var taskObj = { id: '00061B9C1D531802', setEnableButton: function() {}, setMaxProgress: function() {}, getQuest: function() { return questObj } }
var questFile = {
  getID: function(id) { return id },
  getTask: function(id) { return id === '00061B9C1D531802' ? taskObj : null }
}

var classes = {
  'net.minecraft.nbt.CompoundTag': Compound,
  'net.minecraft.world.level.block.Block': {
    canSupportRigidBlock: function(level, pos) {
      var id = level.getBlock(pos.x, pos.y, pos.z).id
      return id !== 'minecraft:air' && id !== 'minecraft:water'
    }
  },
  'net.minecraft.server.level.ServerPlayer': Player,
  'dev.ftb.mods.ftbquests.quest.ServerQuestFile': { INSTANCE: questFile },
  'dev.ftb.mods.ftbquests.quest.TeamData': { get: function(player) { return player.team } }
}
var Java = { loadClass: function(n) { if (!classes[n]) throw Error('Missing ' + n); return classes[n] } }

function literal(key) {
  return {
    key: key, children: {},
    requires: function(f) { this.allow = f; return this },
    executes: function(f) { this.run = f; return this },
    then: function(node) { this.children[node.key] = node; return this }
  }
}

function command(p, cmdStr) {
  var parts = cmdStr.split(' '), cur = rootCommand
  var ctx = { source: { player: p, hasPermission: function(n) { return p.op && n >= 2 } } }
  for (var i = 1; i < parts.length; i++) {
    cur = cur.children[parts[i]]
    if (!cur) throw Error('Unknown cmd ' + cmdStr)
    if (cur.allow && !cur.allow(ctx.source)) return 0
  }
  return cur.run(ctx)
}

function makeMob(type, tag) {
  return {
    type: type, server: server,
    getNbt: function() {
      return {
        getList: function() {
          return { size: function() { return tag ? 1 : 0 }, getString: function() { return tag } }
        }
      }
    }
  }
}

function expect(a, b, msg) {
  if (a !== b) throw Error(msg + ' expected ' + b + ', got ' + a)
}
