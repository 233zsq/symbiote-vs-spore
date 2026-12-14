var centerX = -70.25, centerZ = 15.75
var a = new Resident('A'), b = new Resident('B'), far = new Resident('Far')
a.x = centerX; b.x = centerX; b.y = 220; far.x = 900
players = [a,b,far]
villagers = [new Villager(centerX-1,centerZ), new Villager(centerX,centerZ), new Villager(centerX+1,centerZ)]
seconds(1)
var tag = data.get('svs_siege_v_-2_0')
tag.putLong('remaining',20)
seconds(1)
expect(tag.getInt('cycle'),1,'one wave per village')
var mobs = calls.filter(function(c) { return c.indexOf('summon spore:') >= 0 })
expect(mobs.length,8,'first wave')
mobs.forEach(function(cmd) {
  var args=cmd.split(' '), i=args.indexOf('positioned')
  var dx=Number(args[i+1])-centerX, dz=Number(args[i+3])-centerZ
  var radius=Math.sqrt(dx*dx+dz*dz)
  expect(radius >= 32 && radius <= 48,true,'spawn ring ' + cmd)
  expect(cmd.indexOf('if loaded ~ ~ ~ positioned over motion_blocking_no_leaves') > 0,true,'loaded ground')
})
expect(calls.some(function(s) {return s.indexOf('spreadplayers') >= 0}),false,'no global redistribution')
expect(calls.some(function(s) {return s.indexOf('title B title ') >= 0}),true,'high terrain notification')
expect(calls.some(function(s) {return s.indexOf('title Far ') >= 0}),false,'do not broadcast outside the village')
seconds(121)
calls = []
summonsAllowed = false
tag.putLong('remaining',20)
seconds(1)
expect(tag.getInt('cycle'),1,'no viable location must not consume a wave')
expect(calls.some(function(s) {return s.indexOf('title ') >= 0}),false,'no false announcement')
expect(calls.length <= 30,true,'bounded attempts')
summonsAllowed = true
seconds(10)
expect(tag.getInt('cycle'),2,'retry once when ground is available')
'PASS'
