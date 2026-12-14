handlers.commands.forEach(function(h) {
  h({ commands: { literal: literal }, register: function(tree) { rootCommand = tree } })
})

var teamA = makeTeam('team-a')
var teamRival = makeTeam('team-rival') // far away, not participating
teamRival.open[questObj.id] = true

var op = new Player(true, 'op', teamA, 50.2, 60.6)
var p1 = new Player(false, 'p1', teamA, 50.2, 50.0)
var pRival = new Player(false, 'rival', teamRival, 500.0, 500.0) // 450 blocks away!
onlinePlayers = [p1, pRival]

blocks['50,69,60'] = 'minecraft:lodestone'
expect(command(op, 'svs m25 bind north'), 1, 'op binds m25 arena')

// 1. Locked teamA cannot start and /svs m25 list hides coordinates
command(p1, 'svs m25 list')
expect(p1.messages.join(' ').indexOf('50 69 60'), -1, 'locked list hides coordinates')
var evtLocked = { player: p1, hand: 'MAIN_HAND', item: { id: 'minecraft:air' }, block: world.getBlock(50, 69, 60), cancel: function() { this.cancelled = true } }
handlers.use(evtLocked)
expect(spawned.length, 0, 'locked team cannot spawn M25 waves')

// 2. Open teamA starts M25 -> spawns Wave 1 (6 mobs)
teamA.open[questObj.id] = true
var evtStart = { player: p1, hand: 'MAIN_HAND', item: { id: 'minecraft:air' }, block: world.getBlock(50, 69, 60), cancel: function() { this.cancelled = true } }
handlers.use(evtStart)
expect(evtStart.cancelled, true, 'open team starts M25')
expect(spawned.length, 6, 'Wave 1 spawns 6 mobs')

// Wild spore:proto WITHOUT core tag during Wave 1 must NOT complete M25!
handlers.death({ entity: makeMob('spore:proto', 'wild') })
expect(teamA.progress[taskObj.id] || 0, 0, 'wild proto rejected during wave 1')

// Kill Wave 1 (6 mobs, including null attacker turret kills!) -> triggers Wave 2 (5 mobs)
for (var i = 0; i < 6; i++) {
  spawned[i].alive = false
  handlers.death({ entity: makeMob(spawned[i].type, spawned[i].tag) })
}
expect(spawned.length, 11, 'Wave 2 spawns 5 more mobs (total 11)')

// Kill Wave 2 (5 mobs) -> triggers Wave 3 (3 mobs)
for (var j = 6; j < 11; j++) {
  spawned[j].alive = false
  handlers.death({ entity: makeMob(spawned[j].type, spawned[j].tag) })
}
expect(spawned.length, 14, 'Wave 3 spawns 3 more mobs (total 14)')

// Kill Wave 3 (3 mobs) -> triggers Phase 4 Core (1 spore:proto + 2 spore:knight guards = total 17)
for (var k = 11; k < 14; k++) {
  spawned[k].alive = false
  handlers.death({ entity: makeMob(spawned[k].type, spawned[k].tag) })
}
expect(spawned.length, 17, 'Core phase spawns proto + 2 guards (total 17)')

// Wild spore:proto during Phase 4 STILL must NOT complete M25!
handlers.death({ entity: makeMob('spore:proto', 'wild_nearby') })
expect(teamA.progress[taskObj.id] || 0, 0, 'wild proto rejected even in Phase 4')

// Tagged Core death completes M25 for participating teamA ONLY (NOT far rival team)!
var coreMob = spawned[14]
expect(coreMob.type, 'spore:proto', 'core is spore:proto')
coreMob.alive = false
handlers.death({ entity: makeMob(coreMob.type, coreMob.tag) })
expect(teamA.progress[taskObj.id], 1, 'teamA awarded M25 completion once')
expect(teamRival.progress[taskObj.id] || 0, 0, 'non-participating rival team NOT awarded')
expect(storage.get('svs_m25_site').getBoolean('active'), false, 'arena released after core victory')

// 3. Replay attempt can be aborted cleanly by OP or timeout
var evtReplay = { player: p1, hand: 'MAIN_HAND', item: { id: 'minecraft:air' }, block: world.getBlock(50, 69, 60), cancel: function() { this.cancelled = true } }
handlers.use(evtReplay)
expect(spawned.length, 23, 'completed team can replay M25')
mockNow += (25 * 60 * 1000) + 1
for (var t = 0; t < 40; t++) handlers.tick({ server: server })
expect(storage.get('svs_m25_site').getBoolean('active'), false, 'timeout clears stuck run')
expect(errors.length, 0, 'no errors: ' + errors.join(' | '))
'PASS'
