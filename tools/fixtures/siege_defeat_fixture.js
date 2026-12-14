var a = new Resident('A'), b = new Resident('B'), c = new Resident('C')
var away = new Resident('Away'), nether = new Resident('Nether')
away.x = 999
nether.level = {dimension:'minecraft:the_nether'}
players = [a, b, c, away, nether]
var v1 = new Villager(16,16), v2 = new Villager(16,16), v3 = new Villager(16,16)
villagers = [v1,v2,v3]
seconds(1)
var tag = data.get('svs_siege_v_0_0')
tag.putLong('remaining', 20)
seconds(1)
function death(v) {
  villagers = villagers.filter(function(other) { return other !== v })
  if (handlers.death) handlers.death({server:server, entity:v})
}
villagers = [v1] // A chunk unloading is not evidence of a death.
seconds(1)
expect(scores.length,0,'no false loss')
villagers = [v1,v2,v3]
death(new Villager(15,16))
death(v1)
death(v1)
seconds(1)
expect(scores.length,0,'unmarked or duplicate deaths do not count')
now += 24000
death(v2)
seconds(1)
expect(scores.length,1,'three villagers down to one must count as defeat')
expect(scores[0][0],-15,'civilization penalty')
expect(tag.getInt('defeatDone'),1,'settled once')
expect(a.hud,'村庄失守……','defeat HUD with fewer than three villagers')
death(v3)
seconds(2)
var fines = calls.filter(function(s) { return s.indexOf('clear ') === 0 })
expect(fines.length,3,'one debit each, in-village only')
var total = 0
fines.forEach(function(s) {
  var args = s.split(' ')
  expect(['A','B','C'].indexOf(args[1]) >= 0,true,'present in overworld')
  expect(args[2],'kubejs:spore_coin','fine currency')
  total += Number(args[3])
})
expect(total,40,'share indivisible remainder')
expect(scores.length,1,'no second civilization penalty')
expect(typeof away.notice,'undefined','outside radius')
expect(typeof nether.notice,'undefined','other dimension')
'PASS'
