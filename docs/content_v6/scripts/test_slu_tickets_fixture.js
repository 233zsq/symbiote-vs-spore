handlers.commands.forEach(function(h) {
  h({ commands: { literal: literal }, register: function(tree) { rootCommand = tree } })
})

var op = new Player(true, 'op-uuid', 'team-op', 'Op')
var p1 = new Player(false, 'p1-uuid', 'team-a', 'Alice')
var p2 = new Player(false, 'p2-uuid', 'team-a', 'Bob') // Same team as p1!
var p3 = new Player(false, 'p3-uuid', 'team-b', 'Carol') // Different team!
onlinePlayers = [p1, p2, p3]

// 1. Bind lodestone at (10, 69, 20)
blocks['10,69,20'] = 'minecraft:lodestone'
expect(command(p1, 'svs soul bind north'), 0, 'non-op bind forbidden')
expect(command(op, 'svs soul bind north'), 1, 'op bind succeeds')

// 2. Bounty pool grants once per team per rolling 24h; Daily pool is independent!
handlers.death({ entity: { type: 'legendary_monsters:posessed_paladin' }, source: { attacker: p1 } })
expect(itemsGiven.length, 1, 'bounty boss grants 1 ticket')
// Same team teammate p2 killing another bounty boss inside 24h does NOT get another ticket
handlers.death({ entity: { type: 'cataclysm:ignis' }, source: { attacker: p2 } })
expect(itemsGiven.length, 1, 'team-a bounty pool cooldown blocks duplicate within 24h')
// Different team p3 DOES get bounty ticket
handlers.death({ entity: { type: 'cataclysm:ignis' }, source: { attacker: p3 } })
expect(itemsGiven.length, 2, 'team-b bounty pool grants independently')

// 3. Daily pool on team-a is NOT blocked by bounty pool!
expect(global.svsAwardSoulTicket(p1, 'daily'), true, 'daily pool independent from bounty pool')
expect(itemsGiven.length, 3, 'team-a gets daily ticket')
expect(global.svsAwardSoulTicket(p2, 'daily'), false, 'daily pool cooldown blocks team-a same day')

// 4. Advance clock by 24h - 1ms -> still blocked; + 2ms -> granted again!
mockNow += (24 * 60 * 60 * 1000) - 1
expect(global.svsAwardSoulTicket(p1, 'daily'), false, '24h - 1ms still blocked')
mockNow += 2
expect(global.svsAwardSoulTicket(p1, 'daily'), true, '24h + 1ms unlocks daily pool')
expect(itemsGiven.length, 4, 'rolling 24h re-grant')

// 5. Right-click bound lodestone with ticket -> consumes 1, spawns S20..S24 or extended boss, unlocks on tagged death
var paperTicket = {
  id: 'minecraft:paper', count: 2,
  nbt: { getBoolean: function(k) { return k === 'svs_soul_ticket' } }
}
var evt = { player: p1, hand: 'MAIN_HAND', item: paperTicket, block: world.getBlock(10, 69, 20), cancel: function() { this.cancelled = true } }
handlers.use(evt)
expect(evt.cancelled, true, 'lodestone click handled')
expect(paperTicket.count, 1, 'consumed exactly 1 ticket')
expect(spawned.length, 1, 'spawned 1 SLU boss')
expect(spawned[0].type.indexOf('slu:boss_'), 0, 'valid SLU boss spawned')

// Unrelated kill does NOT unlock arena
handlers.death({
  entity: { type: spawned[0].type, server: server, getNbt: function() { return { getList: function() { return { size: function() { return 1 }, getString: function() { return 'other' } } } } } },
  source: {}
})
// Second click rejected while active
var evt2 = { player: p1, hand: 'MAIN_HAND', item: paperTicket, block: world.getBlock(10, 69, 20), cancel: function() { this.cancelled = true } }
handlers.use(evt2)
expect(spawned.length, 1, 'arena stays locked on unrelated death')

// Tagged boss death unlocks arena cleanly!
handlers.death({
  entity: { type: spawned[0].type, server: server, getNbt: function() { return { getList: function() { return { size: function() { return 1 }, getString: function() { return spawned[0].marker } } } } } },
  source: {}
})
spawned[0].alive = false
var evt3 = { player: p1, hand: 'MAIN_HAND', item: paperTicket, block: world.getBlock(10, 69, 20), cancel: function() { this.cancelled = true } }
handlers.use(evt3)
expect(spawned.length, 2, 're-clickable after boss death')
expect(paperTicket.count, 0, 'consumed second ticket')

// 6. Simulate missing boss + /svs soul recover
spawned[1].alive = false
op.x = 10.2; op.z = 20.6
expect(command(op, 'svs soul recover'), 1, 'op recover frees stuck arena')
expect(errors.length, 0, 'no errors: ' + errors.join(' | '))
'PASS'
