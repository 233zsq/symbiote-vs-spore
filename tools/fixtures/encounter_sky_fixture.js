goals()
var sky=targets.sky_arena_final_wave,p=user('pilot','p1'),other=user('rival','p2')
function start(who,mode,top) {
  skyAltar=new Altar(who)
  skyAltar.auto=!!mode
  var block=scene.getBlock()
  if (top) hooks.use[altarId+'_top']({player:who,block:{id:altarId+'_top',down:block}})
  else hooks.use[altarId]({player:who,block:block})
  beginWave()
}
function beginWave() {
  skyAltar.active=true
  skyAltar.summonedMobs=list([{}])
  skyAltar.wave=skyAltar.lvl
  advance(8)
}
function reward() {
  skyAltar.summonedMobs=list([])
  skyAltar.lvl++
  skyAltar.end+=100
  skyAltar.active=false
  advance(12)
}
start(p)
unlock(p,sky);unlock(other,sky)
reward()
points(p,sky,0,'locked when the challenge started')
start(p)
points(p,sky,0,'starting the challenge does not count')
skyAltar.summonedMobs=list([])
skyAltar.active=false
advance(10)
points(p,sky,0,'defeat')
start(p)
skyAltar.lvl++
skyAltar.active=false
advance(10)
points(p,sky,0,'difficulty change alone')
start(p)
skyAltar.activator=other
reward()
points(p,sky,0,'unrelated player')
points(other,sky,0,'no spectator credit')
start(p)
skyAltar.summonedMobs=list([])
skyAltar.end+=100
skyAltar.active=false
advance(12)
points(p,sky,0,'end time alone')
start(p)
p.level={dimension:'minecraft:the_nether'}
reward()
p.level=scene
points(p,sky,0,'dimension change')
start(p,false,true)
reward()
points(p,sky,1,'full manual round, upper altar block')
start(p)
reward()
points(p,sky,1,'no second reward')
start(other,true)
skyAltar.last=2
reward()
points(other,sky,0,'not yet at end of automatic series')
advance(88)
beginWave()
reward()
points(other,sky,1,'verified last automatic wave')
'PASS'
