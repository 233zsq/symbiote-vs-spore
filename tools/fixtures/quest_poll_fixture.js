global.svsQuestV2Bindings.forEach(function(b) {
  customTasks[b.task_id] = {
    id: b.task_id, max: 1, button: true,
    getQuest: function() { return {id: b.quest_id} },
    setMaxProgress: function(n) { this.max = n },
    setEnableButton: function(value) { this.button = value }
  }
})
callbacks.loaded({})
var a = new Player(), b = new Player()
poll([a])
poll([a, b])
global.svsQuestV2Bindings.forEach(function(binding) {
  var task = customTasks[binding.task_id]
  check(!task.button && task.max === binding.count, 'counter setup: ' + binding.key)
  check(!a.team.amounts[task.id] && !b.team.amounts[task.id], 'locked: ' + binding.key)
})
// The first acquisition alone must not fill the ledger. Three others, with
// the first one absent, must count even after a different team's poll.
var ledger = global.svsQuestV2Bindings.filter(function(t) {
  return t.key === 'E6_C_T2_weapon_3'
})[0]
var ids = ledger.quest_ids
a.team.open[ledger.quest_id] = true
a.team.done[ids[0]] = true
b.team.done[ids[1]] = b.team.done[ids[2]] = b.team.done[ids[3]] = true
poll([a, b])
check(!a.team.amounts[ledger.task_id], 'one acquisition must not count as three')
check(!b.team.amounts[ledger.task_id], 'three records cannot bypass a locked milestone')
b.team.open[ledger.quest_id] = true
poll([a, b])
poll([b, a])
check(b.team.amounts[ledger.task_id] === 3, 'three different records should complete once')
check(!a.team.amounts[ledger.task_id], 'teams must not share their counts')
// Catalogues split by profession can share the first item and catalogue size.
global.svsQuestV2Bindings = [
  {key:'alpha',kind:'bridge',target:'catalog_count',count:2,quest_ids:['one','two'],task_id:'one'},
  {key:'beta',kind:'bridge',target:'catalog_count',count:2,quest_ids:['one','three'],task_id:'two'}
]
customTasks.one = customTasks[ledger.task_id]
customTasks.two = {id:'beta',max:2,getQuest:function(){return {id:ledger.quest_id}},
  setMaxProgress:function(n){this.max=n},setEnableButton:function(){}}
a.team.done.one = a.team.done.two = true
poll([a])
check(!a.team.amounts.beta, 'two catalogues with the same first record and size must not share a count')
'PASS'
