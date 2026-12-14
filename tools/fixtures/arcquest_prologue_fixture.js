aqInitCommands()
expect(typeof handlers.aqLoaded, 'function', 'loaded hook')
expect(typeof handlers.aqTick, 'function', 'tick hook')
handlers.aqLoaded({ server: server })

var resolver = aqResolvers['svs:rhyza_site']
expect(typeof resolver, 'function', 'rhyza mark resolver registered')

var op = new Player(true, 'op-uuid')
var p1 = new Player(false, 'p1-uuid')
var p2 = new Player(false, 'p2-uuid')
var playersOnline = [p1, p2]
server.getPlayers = function() { return tasks(playersOnline) }

function stepTicks(n) {
  for (var i = 0; i < n; i++) handlers.aqTick({ server: server })
}

// 1. Locked FTB M01: tick sync must NOT accept quest and resolver must return null.
expect(resolver(p1, world, null), null, 'locked resolver returns null')
expect(command(p1, 'svs aq track'), 0, 'cannot track locked M01')
stepTicks(40)
expect(aqStateOf(p1).isQuestActive('svs:trail_rhyza'), false, 'locked M01 stays unaccepted')

// 2. Unlock FTB M01 before arena is bound: accepts & tracks, resolver still null until bound.
p1.team.open.first = true
stepTicks(40)
expect(aqStateOf(p1).isQuestActive('svs:trail_rhyza'), true, 'open M01 auto-accepted')
expect(aqStateOf(p1).tracked, 'svs:trail_rhyza', 'open M01 auto-tracked')
expect(aqTracked.length, 1, 'tracked once')
expect(resolver(p1, world, null), null, 'unbound arena resolver returns null')

// 3. Bind rhyza lodestone and verify resolved 3D marker coordinates.
op.x = 120.2; op.z = 20.6
blocks['120,69,20'] = 'minecraft:lodestone'
expect(command(op, 'svs arena bind rhyza west'), 1, 'bind rhyza arena')
var target = resolver(p1, world, null)
expect(!!target, true, 'bound open resolver returns position')
expect(target.x, 120.5, 'marker x')
expect(target.y, 70.5, 'marker y')
expect(target.z, 20.5, 'marker z')
expect(target.dimension, 'minecraft:overworld', 'marker dim')

// Idempotent across another 40 ticks.
stepTicks(40)
expect(aqTracked.length, 1, 'no duplicate track calls')

// 4. Dialogue command + in-dialogue guard + automatic symbiote trigger once.
expect(command(p1, 'svs aq talk shenmo'), 1, 'talk shenmo opens dialogue')
expect(aqStarted.length, 1, 'dialogue started')
expect(aqStarted[0].tree, 'svs:prologue_shenmo', 'shenmo tree')
expect(command(p1, 'svs aq talk hongtie'), 0, 'blocked while already in dialogue')

aqInDialogue = false
p1.pd.putString('svs_bond_applied', 'ATTACHED')
stepTicks(40)
expect(aqStarted.length, 2, 'symbiote auto dialogue fired once')
expect(aqStarted[1].tree, 'svs:prologue_symbiote', 'symbiote tree')
aqInDialogue = false
stepTicks(40)
expect(aqStarted.length, 2, 'symbiote auto dialogue does not spam')

// 5. FTB M01 completion syncs Arc Quest once and hides marker.
p1.team.open.first = false
p1.team.done.first = true
stepTicks(40)
expect(aqStateOf(p1).isQuestCompleted('svs:trail_rhyza'), true, 'M01 synced completed')
expect(aqNotify.length, 1, 'notifyCustom once')
expect(resolver(p1, world, null), null, 'completed quest hides marker')
stepTicks(40)
expect(aqNotify.length, 1, 'no duplicate completion notifications')

// 6. Late teammate with M01 already done in FTB receives completed sync cleanly without tracking HUD.
p2.team.done.first = true
stepTicks(40)
expect(aqStateOf(p2).isQuestCompleted('svs:trail_rhyza'), true, 'teammate already-done sync')
expect(aqStateOf(p2).tracked, null, 'completed quest not force-tracked')
expect(command(p1, 'svs aq status'), 1, 'status command succeeds')
expect(errors.length, 0, 'no runtime warnings or errors: ' + errors.join(' | '))
'PASS'
