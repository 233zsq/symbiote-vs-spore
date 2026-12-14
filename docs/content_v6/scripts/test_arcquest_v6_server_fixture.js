// Rhino server fixture for testing svs_arcquest_v6_runtime.js (30 quests, 18 guides, 5 resolvers, sneak compass, story bonds)
var global = {}
var handlers = { commands: [] }, errors = [], resolvers = {}, aqPlayers = {}, openedDlgs = [], notifyLog = [], trackedLog = []
var aqInDialogue = false, rootCommand = null
var challengeStates = {
  rhyza: { bound: true, completed: false, x: 100, y: 69, z: 200 },
  duneshockler: { bound: true, completed: false, x: 300, y: 69, z: 400 },
  cornelia: { bound: true, completed: false, x: 500, y: 69, z: 600 },
  melkor: null, // locked!
  nightlord: { bound: true, completed: true, x: 700, y: 69, z: 800 } // already completed -> hides marker
}
global.svsChallengeState = function(p, id) { return challengeStates[id] || null }

var console = { warn: function(s) { errors.push(String(s)) }, info: function() {} }
var ServerEvents = {
  loaded: function(f) { handlers.loaded = f },
  tick: function(f) { handlers.tick = f },
  commandRegistry: function(f) { handlers.commands.push(f) }
}
var ItemEvents = {
  rightClicked: function(id, f) { handlers.itemId = id; handlers.itemClick = f }
}

function Compound() { this.data = {} }
Compound.prototype.get = function(k) { return this.data[k] }
Compound.prototype.put = function(k, v) { this.data[k] = v }
Compound.prototype.putBoolean = Compound.prototype.put
Compound.prototype.putString = Compound.prototype.put
Compound.prototype.getBoolean = function(k) { return !!this.data[k] }
Compound.prototype.getString = function(k) { return this.data[k] || '' }

function Player(uuid) {
  this.uuid = uuid || 'p1'
  this.crouching = false
  this.pd = new Compound()
  this.messages = []
  this.team = { open: {}, done: {}, canStartTasks: function(q) { return !!this.open[q.id] }, isCompleted: function(q) { return !!this.done[q.id] } }
}
Player.prototype.getPersistentData = function() { return this.pd }
Player.prototype.isCrouching = function() { return this.crouching }
Player.prototype.tell = function(s) { this.messages.push(String(s)) }

function AqPlayerState(uuid) {
  this.uuid = uuid; this.active = {}; this.done = {}; this.guides = {}; this.tracked = null
}
AqPlayerState.prototype.isQuestActive = function(id) { return !!this.active[id] && !this.done[id] }
AqPlayerState.prototype.isQuestCompleted = function(id) { return !!this.done[id] }
AqPlayerState.prototype.getUnlockedGuides = function() {
  var keys = Object.keys(this.guides)
  return { size: function() { return keys.length } }
}
function stateOf(p) {
  if (!aqPlayers[p.uuid]) aqPlayers[p.uuid] = new AqPlayerState(p.uuid)
  return aqPlayers[p.uuid]
}

var questFile = {
  getID: function(id) { return id },
  getQuest: function(id) { return { id: id } }
}

var onlinePlayers = []
var server = { getPlayers: function() { return { size: function() { return onlinePlayers.length }, get: function(i) { return onlinePlayers[i] } } } }

function GuideUnlockService() {}
GuideUnlockService.prototype.grant = function(p, rl) { stateOf(p).guides[rl.id] = true; return true }

var classes = {
  'org.arcadia.arc_quest.api.ArcQuestAPI': { registerMarkTargetResolver: function(id, fn) { resolvers[id] = fn } },
  'org.arcadia.arc_quest.dialogue.registry.DialogueRegistry': { INSTANCE: { get: function(id) { return { id: id } } } },
  'org.arcadia.arc_quest.dialogue.runtime.DialogueSessionManager': {
    INSTANCE: {
      isInDialogue: function() { return aqInDialogue },
      startDialogue: function(p, t) { openedDlgs.push(t.id); aqInDialogue = true }
    }
  },
  'org.arcadia.arc_quest.questplayer.ArcQuestPlayerManager': { getOrCreate: function(p) { return stateOf(p) } },
  'org.arcadia.arc_quest.quest.logic.QuestProgressHandler': {
    acceptQuest: function(p, id) { stateOf(p).active[id] = true; return true }
  },
  'org.arcadia.arc_quest.quest.service.TrackedQuestService': {
    trackIfAbsent: function(p, id) { var s = stateOf(p); if (!s.tracked) { s.tracked = id; trackedLog.push(id); return true } return false }
  },
  'org.arcadia.arc_quest.quest.tracking.QuestEventManager': {
    notifyCustom: function(p, rl, n) {
      notifyLog.push(rl.id)
      var s = stateOf(p)
      var suffix = rl.id.replace('svs:ftb_', '')
      var qid = suffix.indexOf('s2') === 0 ? ('svs:bounty_' + suffix) : ('svs:main_' + suffix)
      delete s.active[qid]
      s.done[qid] = true
    }
  },
  'org.arcadia.arc_quest.questmarker.api.ResolvedMarkTarget': {
    position: function(x, y, z, dim) { return { x: x, y: y, z: z, dimension: dim } }
  },
  'org.arcadia.arc_quest.guide.runtime.GuideUnlockService': GuideUnlockService,
  'dev.ftb.mods.ftbquests.quest.ServerQuestFile': { INSTANCE: questFile },
  'dev.ftb.mods.ftbquests.quest.TeamData': { get: function(p) { return p.team } },
  'net.minecraft.resources.ResourceLocation': function(id) { this.id = String(id) },
  'net.minecraft.server.level.ServerPlayer': Player
}
var Java = { loadClass: function(n) { if (!classes[n]) throw Error('Missing ' + n); return classes[n] } }

function literal(key) {
  return {
    key: key, children: {},
    executes: function(f) { this.run = f; return this },
    then: function(node) { this.children[node.key] = node; return this }
  }
}
function command(p, cmdStr) {
  var parts = cmdStr.split(' '), cur = rootCommand
  var ctx = { source: { player: p } }
  for (var i = 1; i < parts.length; i++) {
    cur = cur.children[parts[i]]
    if (!cur) throw Error('Unknown cmd ' + cmdStr)
  }
  return cur.run(ctx)
}
function expect(a, b, msg) {
  if (a !== b) throw Error(msg + ' expected ' + b + ', got ' + a)
}
