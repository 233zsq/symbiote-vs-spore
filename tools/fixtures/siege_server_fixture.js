// Minecraft/KubeJS boundary for the production ServerEvents.tick and death handlers.
var now = 0, players = [], villagers = [], messages = [], scores = [], warnings = []
var handlers = {}, calls = [], summonsAllowed = true
var ServerEvents = {tick: function(f) { handlers.tick = f }}
var EntityEvents = {death: function(f) { handlers.death = f }}
var Text = {darkRed: function(s) { return s }}
var console = {info: function(s) { messages.push(s) }, warn: function(s) { warnings.push(s) }}
function Compound() { this.data = {} }
Compound.prototype.put = function(k, v) { this.data[k] = v }
Compound.prototype.get = function(k) { return this.data[k] }
Compound.prototype.getLong = function(k) { return this.data[k] || 0 }
Compound.prototype.getInt = Compound.prototype.getLong
Compound.prototype.getString = function(k) { return this.data[k] || '' }
Compound.prototype.putLong = Compound.prototype.put
Compound.prototype.putInt = Compound.prototype.put
Compound.prototype.putString = Compound.prototype.put
var classes = {
  'net.minecraft.nbt.CompoundTag': Compound,
  'net.minecraft.world.entity.npc.Villager': Villager,
  'net.minecraft.core.BlockPos': function(x,y,z) { this.x=x; this.y=y; this.z=z },
  'civil.civilization.BaseScoreApi': {
    add: function(level, lo, hi, points, key) { scores.push([points, key]) }
  }
}
var Java = {loadClass: function(name) {
  if (!classes[name]) throw Error('Missing class: ' + name)
  return classes[name]
}}
function list(items) {
  return {size: function() {return items.length}, get: function(i) {return items[i]}}
}
var data = new Compound()
var world = {
  dimension: {location: function() { return 'minecraft:overworld' }},
  getDayTime: function() { return now },
  getPersistentData: function() { return data },
  getEntitiesOfClass: function(type, box) {
    return list(villagers.filter(function(v) {
      return Math.abs(v.x-box.x) <= box.radius && Math.abs(v.z-box.z) <= box.radius
    }))
  }
}
var server = {
  overworld: function() { return world },
  getPlayers: function() { return list(players) },
  runCommandSilent: function(cmd) {
    calls.push(cmd)
    if (cmd.indexOf('summon ') >= 0) return summonsAllowed ? 1 : 0
    return cmd.indexOf('clear ') === 0 ? Number(cmd.split(' ')[3]) : 1
  }
}
function Villager(x,z) {
  this.type='minecraft:villager'; this.x=x; this.z=z; this.y=80; this.level=world
  this.data=new Compound()
}
Villager.prototype.getPersistentData = function() {return this.data}
function Resident(name) {
  this.username=name; this.x=16; this.y=80; this.z=16; this.level=world
  this.paint=function(h) { this.hud=h.svs_siege.text }
  this.tell=function(s) { this.notice=s }
  this.getBoundingBox=function() {
    var p=this
    return {inflate:function(r) {return {x:p.x,z:p.z,radius:r}}}
  }
}
function seconds(n) {
  for (var i=0; i<n*20; i++) { now++; handlers.tick({server:server}) }
  if (warnings.length) throw Error(warnings.join(' | '))
}
function expect(actual, expected, label) {
  if (actual !== expected) throw Error(label + ' expected ' + expected + ', got ' + actual)
}
