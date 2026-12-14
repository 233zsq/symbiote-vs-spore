// route contains the actual start and departure chapter SNBT. Native FTB actions
// are explicit test inputs. All bridge and stage decisions use the production script.
var pilot = new Player(), peer = new Player(), observer = new Player()
var registered = {}, storage = {}, residents = 0, bound = '', rank = 'UNBONDED'
var hunts = [], custom = 0, firstFlag = false
pilot.uuid = 'pilot'
peer.team = pilot.team
pilot.inventory.count = function(id) {return storage[id] || 0}
pilot.getPersistentData = function() {return {getString:function(k){return k === 'svs_fireseeds' ? bound : ''}}}
pilot.level.getEntitiesOfClass = function(){return {size:function(){return residents}}}
classes['com.scout.symbiote.tracker.SymbioteTracker'].get = function(){
  return {peek:function(id){return {stage:{name:function(){return id === pilot.uuid ? rank : 'UNBONDED'}}}}}
}
route.forEach(function(q){registered[q.id] = q})
global.svsQuestV2Bindings.forEach(function(b){
  customTasks[b.task_id]={id:b.task_id,max:1,button:true,target:b.target,
    getQuest:function(){return {id:b.quest_id}},
    setMaxProgress:function(n){this.max=n},setEnableButton:function(value){this.button=value}}
})
pilot.team.canStartTasks = function(q){
  return !!registered[q.id] && registered[q.id].dependencies.every(function(d){return !!pilot.team.done[d]})
}
pilot.team.addProgress = function(t,n){
  var id=t.getQuest().id
  check(this.canStartTasks({id:id})&&!this.done[id], 'premature or repeated '+id)
  this.amounts[t.id]=(this.amounts[t.id] || 0)+n
  check(this.amounts[t.id]<=t.max,'over-credit '+id)
  if (this.amounts[t.id]===t.max) this.done[id]=true
}
function fatal(type,actor) {callbacks.death({entity:new Monster(type),source:{attacker:actor}})}
function tickRoute() {poll([pilot,peer,observer])}
callbacks.loaded({})
fatal('minecraft:zombie',pilot)
check(!Object.keys(pilot.team.done).length,'kill before tutorial')
route.forEach(function(q,i){
  var task=q.tasks[0], goal=customTasks[task.id]
  check(pilot.team.canStartTasks(q),'blocked chapter path at '+q.title)
  if(i+1<route.length)check(!pilot.team.canStartTasks(route[i+1]),'next goal opened too early at '+q.title)
  if (task.type==='custom') {
    custom++
    check(goal&&!goal.button, 'missing or clickable '+q.title)
    if (goal.target==='hostile_kills') {
      fatal('minecraft:zombie',null)
      for(var a=1;a<5;a++)fatal('minecraft:zombie',pilot)
      check(pilot.team.amounts[task.id]===4,'hostile kills and attribution')
      fatal('minecraft:zombie',peer)
    } else if (goal.target==='bond') {
      tickRoute()
      check(!pilot.team.done[q.id],'bond before attachment')
      rank='ATTACHED'
    } else if (goal.target==='village') {
      residents=2
      tickRoute()
      check(!pilot.team.done[q.id],'two villagers')
      residents=3
    } else if (goal.target==='fireseed_ready') {
      check(storage['kubejs:fireseed_token']===1, 'prior quest supplies token')
    } else if (goal.target==='fireseed') {
      tickRoute()
      check(!pilot.team.done[q.id],'holding token does not bind it')
      storage['kubejs:fireseed_token']=0
      bound='pilot|1000'
    } else if (goal.target==='spore_kills') {
      fatal('minecraft:zombie',pilot)
      for(var b=1;b<12;b++)fatal('spore:infected_human',pilot)
      check(pilot.team.amounts[task.id]===11,'fungus sweep target')
      fatal('spore:infected_human',pilot)
    } else check(goal.target==='milestone','unmodelled goal '+goal.target)
    tickRoute()
    check(pilot.team.done[q.id],'incomplete bridge '+q.title)
  } else {
    if (task.type==='kill') {
      hunts.push(task.entity)
      check(task.value===1 && firstFlag,'boss before stage 1')
    } else if (task.type==='item') {
      if(task.item==='minecraft:bread')storage[task.item]=8
      check(storage[task.item]>=task.count,'missing supply for '+q.title)
      if(task.consume_items)storage[task.item]-=task.count
    } else check(task.type==='checkmark','unmodelled native task '+q.title)
    pilot.team.done[q.id]=true
  }
  q.rewards.forEach(function(r){
    if(r.type==='item'&&typeof r.item==='string')storage[r.item]=(storage[r.item]||0)+r.count
  })
  if(i===18){
    tickRoute()
    firstFlag=pilot.stages.svs_stage1_prologue && peer.stages.svs_stage1_prologue
    check(firstFlag && !observer.stages.svs_stage1_prologue,'stage 1 team scope')
  }
})
tickRoute()
check(route.length===32 && custom===11, 'unexpected chapter size')
check(hunts.join() === 'monsterexpansion:rhyza,monsterexpansion:rakoth,jerotesvillage:duneshockler','hunt order')
check(pilot.stages.svs_stage2_arena&&peer.stages.svs_stage2_arena&&!observer.stages.svs_stage2_arena,'stage 2 team scope')
check(!pilot.stages.svs_stage3_calamity,'no later stages')
'PASS'
