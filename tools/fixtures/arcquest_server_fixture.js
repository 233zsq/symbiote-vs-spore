// Extend arena_server_fixture with Arc Quest runtime doubles and multi-listener commands/ticks.
var aqResolvers = {}, aqPlayers = {}, aqTrees = {
  'svs:prologue_shenmo': { id: 'svs:prologue_shenmo' },
  'svs:prologue_hongtie': { id: 'svs:prologue_hongtie' },
  'svs:prologue_symbiote': { id: 'svs:prologue_symbiote' },
  'svs:prologue_compass': { id: 'svs:prologue_compass' }
}
var aqStarted = [], aqTracked = [], aqNotify = [], aqInDialogue = false, aqCommandHandlers = []

ServerEvents.commandRegistry = function(f) { aqCommandHandlers.push(f) }
ServerEvents.loaded = function(f) { handlers.aqLoaded = f }
ServerEvents.tick = function(f) { handlers.aqTick = f }

function aqMergeNode(dst, src) {
  if (!dst) return src
  Object.keys(src.children || {}).forEach(function(k) {
    if (dst.children[k]) aqMergeNode(dst.children[k], src.children[k])
    else dst.children[k] = src.children[k]
  })
  if (src.run) dst.run = src.run
  if (src.allow) dst.allow = src.allow
  return dst
}

function aqInitCommands() {
  aqCommandHandlers.forEach(function(h) {
    h({ commands: { literal: literal }, register: function(tree) { rootCommand = aqMergeNode(rootCommand, tree) } })
  })
}

function AqPlayerState(uuid) {
  this.uuid = uuid; this.active = {}; this.done = {}; this.flags = {}; this.vars = {}; this.tracked = null
}
AqPlayerState.prototype.isQuestActive = function(id) { return !!this.active[id] && !this.done[id] }
AqPlayerState.prototype.isQuestCompleted = function(id) { return !!this.done[id] }
AqPlayerState.prototype.hasFlag = function(k) { return !!this.flags[k] }
AqPlayerState.prototype.getVariable = function(k) { return this.vars[k] || 0 }

function aqStateOf(player) {
  var id = String(player.uuid || 'default')
  if (!aqPlayers[id]) aqPlayers[id] = new AqPlayerState(id)
  return aqPlayers[id]
}

var oldPlayer = Player
Player = function(op, uuid) {
  oldPlayer.call(this, op)
  this.uuid = uuid || (op ? 'op-1' : 'p-1')
  this.pd = new Compound()
}
Player.prototype = oldPlayer.prototype
Player.prototype.getPersistentData = function() { return this.pd }

classes['net.minecraft.resources.ResourceLocation'] = function(id) { this.id = String(id) }
classes['net.minecraft.server.level.ServerPlayer'] = Player
classes['org.arcadia.arc_quest.api.ArcQuestAPI'] = {
  registerMarkTargetResolver: function(id, fn) { aqResolvers[id] = fn }
}
classes['org.arcadia.arc_quest.dialogue.registry.DialogueRegistry'] = {
  INSTANCE: { get: function(id) { return aqTrees[id] || null } }
}
classes['org.arcadia.arc_quest.dialogue.runtime.DialogueSessionManager'] = {
  INSTANCE: {
    isInDialogue: function() { return aqInDialogue },
    startDialogue: function(player, tree) { aqStarted.push({ uuid: player.uuid, tree: tree.id }); aqInDialogue = true }
  }
}
classes['org.arcadia.arc_quest.questplayer.ArcQuestPlayerManager'] = {
  getOrCreate: function(player) { return aqStateOf(player) }
}
classes['org.arcadia.arc_quest.quest.logic.QuestProgressHandler'] = {
  acceptQuest: function(player, id) { aqStateOf(player).active[id] = true; return true }
}
classes['org.arcadia.arc_quest.quest.service.TrackedQuestService'] = {
  trackIfAbsent: function(player, id) {
    var s = aqStateOf(player); if (!s.tracked) { s.tracked = id; aqTracked.push({ uuid: player.uuid, id: id }); return true } return false
  },
  ensureTrackedQuest: function(player, id) { aqStateOf(player).tracked = id; aqTracked.push({ uuid: player.uuid, id: id, forced: true }); return true }
}
classes['org.arcadia.arc_quest.quest.tracking.QuestEventManager'] = {
  notifyCustom: function(player, rl, n) {
    aqNotify.push({ uuid: player.uuid, id: rl.id, count: n })
    if (rl.id === 'svs:m01_team_clear') {
      var s = aqStateOf(player); delete s.active['svs:trail_rhyza']; s.done['svs:trail_rhyza'] = true
    }
  }
}
classes['org.arcadia.arc_quest.questmarker.api.ResolvedMarkTarget'] = {
  position: function(x, y, z, dim) { return { x: x, y: y, z: z, dimension: dim } }
}
