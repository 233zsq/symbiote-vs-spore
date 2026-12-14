// Only stand in for external KubeJS, game and FTB APIs. Load the real bindings and
// bridge after this fixture, as separate Rhino scripts in the same global scope.
var global = {}, callbacks = {}, warnings = [], customTasks = {}
var console = { info: function() {}, warn: function(s) { warnings.push(s) } }
var ServerEvents = {
  loaded: function(f) { callbacks.loaded = f },
  tick: function(f) { callbacks.tick = f }
}
var EntityEvents = { death: function(f) { callbacks.death = f } }
var questFile = {
  getID: function(id) { return id },
  getQuest: function(id) { return {id: id} },
  getTask: function(id) { return customTasks[id] }
}
var registry = {containsKey: function() { return true }}
var classes = {
  'dev.ftb.mods.ftbquests.quest.TeamData': {get: function(p) { return p.team }},
  'dev.ftb.mods.ftbquests.quest.ServerQuestFile': {INSTANCE: questFile},
  'net.minecraft.world.entity.monster.Monster': Monster,
  'net.minecraft.server.level.ServerPlayer': Player,
  'net.minecraft.world.entity.npc.Villager': function() {},
  'com.scout.symbiote.tracker.SymbioteTracker': {get: function() { return null }},
  'com.svs.tweak.kubejs.SvsDamageHelper': {attackerOf: function(s) { return s.attacker }},
  'net.darkhax.gamestages.GameStageHelper': {
    hasStage: function(p, stage) { return !!p.stages[stage] },
    addStage: function(p, stage) { p.stages[stage] = true }
  },
  'net.minecraftforge.registries.ForgeRegistries': {ITEMS: registry, ENTITY_TYPES: registry},
  'net.minecraft.resources.ResourceLocation': function() {}
}
var Java = { loadClass: function(name) {
  if (!classes[name]) throw Error('Unavailable class: ' + name)
  return classes[name]
}}

function Monster(type) { this.type = type }
function Player() {
  this.stages = {}
  this.level = { dimension: 'minecraft:overworld', getEntitiesOfClass: function() { return list([]) } }
  this.inventory = { count: function() { return 0 } }
  this.team = {
    open: {}, done: {}, amounts: {},
    canStartTasks: function(q) { return !!this.open[q.id] },
    isCompleted: function(x) { return x.max ? this.amounts[x.id] >= x.max : !!this.done[x.id] },
    addProgress: function(t, n) { this.amounts[t.id] = (this.amounts[t.id] || 0) + n }
  }
}
Player.prototype.getBoundingBox = function() { return { inflate: function() { return {} } } }
Player.prototype.getPersistentData = function() { return { getString: function() { return '' } } }
function list(items) {
  return { size: function() { return items.length }, get: function(i) { return items[i] } }
}
function poll(players) {
  var event = {server: {getPlayers: function() { return list(players) }}}
  for (var i = 0; i < 40; i++) callbacks.tick(event)
  if (warnings.length) throw Error(warnings.join(' | '))
}
function check(ok, message) { if (!ok) throw Error(message) }
