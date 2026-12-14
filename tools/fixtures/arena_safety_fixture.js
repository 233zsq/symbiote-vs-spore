handlers.commands({commands:{literal:literal},register:function(tree) {rootCommand = tree}})
var op = new Player(true), p = new Player(false), other = new Player(false)
var bind = 'svs arena bind melkor east', free = 'svs arena recover melkor', remove = 'svs arena unbind melkor'
p.team.open.clock = true
other.team.open.clock = true
expect(command(op,bind),0,'must stand on lodestone')
blocks['-5,69,20'] = 'minecraft:lodestone'
op.level = {dimension:'minecraft:the_nether'}
expect(command(op,bind),0,'overworld only')
op.level = world
loaded = false
expect(command(op,bind),0,'do not load new chunks')
loaded = true
blocks['6,69,21'] = 'minecraft:water'
expect(command(op,bind),0,'edge of pad missing')
delete blocks['6,69,21']
blocks['8,76,20'] = 'minecraft:stone'
expect(command(op,bind),0,'6.4 block tall boss needs 7 blocks clear')
delete blocks['8,76,20']
expect(command(op,bind),1,'valid site')
expect(command(op,bind),0,'no silent overwrite')
p.level = {dimension:'minecraft:the_nether'}
expect(click(p,-5,20),false,'same coordinates in the Nether')
p.level = world
difficulty = 'PEACEFUL'
click(p,-5,20)
difficulty = 'NORMAL'
blocks['7,73,19'] = 'minecraft:stone'
click(p,-5,20)
delete blocks['7,73,19']
loaded = false
click(p,-5,20)
loaded = true
expect(spawned.length,0,'peaceful / obstruction / unloaded pad rejected')
canSpawn = false
click(p,-5,20)
canSpawn = true
click(p,-5,20)
expect(spawned.length,1,'spawn failure did not start a phantom run')
expect(spawned[0].type,melkor,'Melkor targeting')
expect(spawned[0].cmd.indexOf('positioned 7.5 70 20.5 ') >= 0,true,'east direction')
spawned[0].alive = true
click(other,-5,20)
expect(spawned.length,1,'other team shares the same active session')
expect(command(op,remove),0,'cannot remove live arena')
expect(command(op,free),0,'cannot recover a living boss')
spawned[0].alive = false
expect(command(p,free),0,'players cannot reset')
op.x = 80
expect(command(op,free),0,'no remote recovery')
op.x = -4.2
loaded = false
expect(command(op,free),0,'cannot clear unloaded arena')
loaded = true
expect(command(op,free),1,'operator can recover an abandoned arena on site')
expect(command(p,remove),0,'no unauthorized unbind')
expect(command(op,remove),1,'operator unbind')
expect(click(p,-5,20),false,'removed site is a normal lodestone')
expect(command(op,'svs arena bind nightlord south'),1,'reuse idle point')
var old = all
p.team.open.throne = true
all = tasks([new KillTask(night,'throne'),new KillTask(night,'other')])
click(p,-5,20)
all = tasks([])
click(p,-5,20)
expect(spawned.length,1,'ambiguous and missing tasks fail closed')
all = old
click(p,-5,20)
expect(spawned.length,2,'quest definitions can reload')
expect(spawned[1].type,night,'Nightlord targeting')
expect(spawned[1].cmd.indexOf('positioned -4.5 70 32.5 ') >= 0,true,'south direction')
expect(errors.length,0,'unexpected runtime warnings')
'PASS'
