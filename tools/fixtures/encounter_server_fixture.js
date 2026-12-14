// Extends quest_server_fixture with the three mods' public event boundaries.
var hooks = {hurt:{},spawned:{},death:{},use:{}}, frames = []
var skyAltar = null, activeUsers = [], nearby = [], arenaKeys = []
ServerEvents.tick = function(f) { frames.push(f) }
EntityEvents = {
  hurt:function(t,f){hooks.hurt[t]=f},
  spawned:function(t,f){hooks.spawned[t]=f},
  death:function(t,f){if (f) hooks.death[t]=f; else callbacks.death=t}
}
var BlockEvents = {rightClicked:function(t,f){hooks.use[t]=f}}
var PlayerEvents = {loggedOut:function(f){hooks.logout=f}}
function Nbt() { this.fields={} }
Nbt.prototype.put = function(k,v) {this.fields[k]=v}
Nbt.prototype.putBoolean = Nbt.prototype.put
Nbt.prototype.get = function(k) {return this.fields[k]}
Nbt.prototype.getBoolean = function(k){return !!this.get(k)}
Nbt.prototype.getString = function(k){return this.get(k)||''}
Nbt.prototype.getInt = function(k){return this.get(k)||0}
Nbt.prototype.getList = function(k,kind){return list(this.get(k)||[])}
function Father(){this.type=human;this.timesStunned=1;makeMob(this)}
function makeMob(m) {
  m.x=2.5;m.y=66;m.z=3.5;m.health=30;m.maxHealth=120
  m.level=scene;m.data=new Nbt();m.nbt=new Nbt();m.nbt.put('UUID','mob-42')
  m.getPersistentData=function(){return this.data}
  m.getNbt=function(){return this.nbt}
  m.getBoundingBox=function(){return {inflate:function(n){return n}}}
  m.getRemovalReason=function(){return this.removal||null}
  return m
}
function Key() {
  makeMob(this)
  this.nbt.put('KeyState','DISAPPEARED')
  this.nbt.put('SummonedMobRL',warden)
  this.nbt.put('SummonedMobUUID','mob-42')
}
function Altar(p) {
  this.activator=p;this.auto=false;this.active=false;this.end=0;this.lvl=1;this.wave=1;this.last=9999
  this.summonedMobs=list([])
}
Altar.prototype.getActivatingPlayer=function(){return this.activator}
Altar.prototype.isAutoWaveRun=function(){return this.auto}
Altar.prototype.isBattlePhaseActive=function(){return this.active}
Altar.prototype.getDifficultyLevel=function(p){return this.lvl}
Altar.prototype.getBattleDifficultyLevel=function(){return this.wave}
Altar.prototype.getBattleEndTime=function(){return this.end}
Altar.prototype.isBattleOngoing=function(n){return n<=this.last}
Altar.prototype.getArenaType=function(){return 'sky_arena'}
Altar.prototype.getBattleLossDistance=function(){return 35}
Altar.getAltarPosForPlayer=function(p){return skyAltar && skyAltar.activator===p ? anchor : null}
var anchor={x:2,y:66,z:3}
var scene={
  dimension:'minecraft:overworld',
  getEntitiesOfClass:function(type,radius) {
    if(type===Father) return list(nearby)
    if(type===Key) return list(arenaKeys)
    throw Error('unexpected class')
  },
  getBlock:function(){return {id:altarId,pos:anchor,x:2,y:66,z:3,entity:skyAltar}}
}
var human='bloodandmadness:father_gascoigne', beast='bloodandmadness:gascoigne_beast'
var warden='minecraft:warden', wither='minecraft:wither', altarId='skyarena:altar_battle'
classes['net.minecraft.nbt.CompoundTag']=Nbt
classes['net.minecraft.nbt.NbtUtils']={compareNbt:function(a,b){return !!a&&a===b}}
classes['com.nitespring.bloodborne.common.entities.mobs.boss.FatherGascoigneBossEntity']=Father
classes['com.pla.pladailyboss.entity.KeyEntity']=Key
classes['net.jrdemiurge.skyarena.block.entity.AltarBlockEntity']=Altar
var targets={gascoigne_full_encounter:'E6_V4_S02',daily_boss_victory:'E6_B06',sky_arena_final_wave:'E6_B08'}
function goals() {
  if (!global.svsQuestV2Bindings) global.svsQuestV2Bindings=Object.keys(targets).map(function(t){
    return {kind:'bridge',key:targets[t],target:t,quest_id:t,task_id:t,count:1}
  })
  global.svsQuestV2Bindings.forEach(function(b) {
    customTasks[b.task_id] = {
      id:b.task_id, max:1, button:true, getQuest:function(){return {id:b.quest_id}},
      setMaxProgress:function(n){this.max=n},setEnableButton:function(value){this.button=value}
    }
    if (b.key===targets[b.target]) targets[b.target]=b
  })
  callbacks.loaded({})
}
function user(id,group) {
  var p=new Player()
  p.uuid=id;p.level=scene;p.x=2;p.y=66;p.z=3
  p.team.getTeamId=function(){return group}
  activeUsers.push(p)
  return p
}
function unlock(p,b) {p.team.open[b.quest_id]=true}
function points(p,b,n,label) {
  var a=p.team.amounts[b.task_id]||0
  check(a===n,label+': got '+a+' expected '+n)
  check(!warnings.length,warnings.join(' | '))
}
function advance(n) {
  var e={server:{getPlayers:function(){return list(activeUsers)}}}
  for(var j=0;j<n;j++) frames.forEach(function(f){f(e)})
}
function hit(p,m){
  hooks.hurt[m.type]({entity:m,damage:5,source:{attacker:p}})
}
function kill(p,m){
  m.health=0
  hooks.death[m.type]({entity:m,source:{attacker:p}})
}
function transform(f,reason,dx) {
  var other=makeMob(new Monster(beast))
  other.x+=dx||0
  nearby=f?[f]:[]
  hooks.spawned[beast]({entity:other,level:scene})
  if(f) f.removal=reason
  nearby=[]
  advance(2)
  return other
}
