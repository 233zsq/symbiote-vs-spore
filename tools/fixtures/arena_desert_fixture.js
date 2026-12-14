handlers.commands({commands:{literal:literal},register:function(tree) {rootCommand = tree}})
var op = new Player(true), p = new Player(false)
var bind = 'svs arena bind duneshockler north'
blocks['-5,69,20'] = 'minecraft:lodestone'
expect(command(op,bind),0,'refuse to bind outside the desert')
desert = true
blocks['-7,69,10'] = 'minecraft:water'
expect(command(op,bind),0,'four-block-wide body needs all five ground columns')
delete blocks['-7,69,10']
blocks['-3,77,6'] = 'minecraft:sandstone'
expect(command(op,bind),0,'eight-block-high head clearance')
delete blocks['-3,77,6']
expect(command(op,bind),1,'bind the desert site')
expect(calls.some(function(s) {return s.indexOf('if loaded -7 69 6') >= 0 && s.indexOf('if loaded -3 69 10') >= 0}),true,'all chunks tested')
expect(calls.some(function(s) {return s.indexOf('if biome -5 70 8 #forge:is_desert') >= 0}),true,'desert checked at the actual spawn point')
p.team.done.first = true
click(p,-5,20)
expect(spawned.length,0,'first hunt alone cannot start the third')
p.team.open.storm = true
blocks['-5,77,8'] = 'minecraft:sandstone'
click(p,-5,20)
delete blocks['-5,77,8']
desert = false
click(p,-5,20)
expect(spawned.length,0,'recheck terrain and biome on each attempt')
desert = true
click(p,-5,20)
expect(spawned.length,1,'open task')
expect(spawned[0].type,dune,'native body')
death({type:dune+'_part',marker:spawned[0].marker})
death({type:dune,marker:'firm_ice'})
click(p,-5,20)
expect(spawned.length,1,'neither a body part nor a native summon releases this attempt')
death(spawned[0])
p.team.open.storm = false
p.team.done.storm = true
click(p,-5,20)
expect(spawned.length,2,'repeat after M03')
expect(errors.length,0,'unexpected runtime warnings')
'PASS'
