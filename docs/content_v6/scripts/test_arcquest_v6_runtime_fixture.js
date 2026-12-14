handlers.commands.forEach(function(h) {
  h({ commands: { literal: literal }, register: function(tree) { rootCommand = tree } })
})

expect(SVSAQ6_QUESTS.length, 30, 'compiled quest table has all 27 main + 3 bounty')
handlers.loaded({})

// 1. All 5 designated arena resolvers registered cleanly and enforce lock/completed guards
expect(Object.keys(resolvers).length, 5, 'all 5 arena resolvers registered')
var p1 = new Player('player-1')
onlinePlayers = [p1]

var rRhyza = resolvers['svs:rhyza_site'](p1, null, null)
var rDune = resolvers['svs:duneshockler_site'](p1, null, null)
var rMelkor = resolvers['svs:melkor_site'](p1, null, null)
var rNight = resolvers['svs:nightlord_site'](p1, null, null)
expect(rRhyza.x, 100.5, 'rhyza x')
expect(rDune.x, 300.5, 'duneshockler x')
expect(rMelkor, null, 'locked melkor returns null')
expect(rNight, null, 'completed nightlord returns null')

// 2. First 40-tick sync unlocks 8 system guides, accepts M01 when open, grants doc_09 & M08 dialogue on completion
p1.team.open['00061B759620BDF7'] = true // M01 open
p1.team.done['000A900672016711'] = true // M08 Cornelia done -> should grant doc_03 and auto-open svs:dlg_10!
for (var t = 0; t < 40; t++) handlers.tick({ server: server })

var st = stateOf(p1)
expect(st.guides['svs:sys_01'], true, 'sys guide 01 unlocked')
expect(st.guides['svs:sys_08'], true, 'sys guide 08 unlocked')
expect(st.guides['svs:doc_03'], true, 'M08 completion grants doc_03')
expect(st.isQuestActive('svs:main_m01'), true, 'M01 synced active')
expect(st.isQuestCompleted('svs:main_m08'), true, 'M08 synced completed')
expect(openedDlgs[0], 'svs:dlg_10', 'M08 completion triggers dlg_10 once')

// Second sync cycle must NOT duplicate dialogue
aqInDialogue = false
for (var t2 = 0; t2 < 40; t2++) handlers.tick({ server: server })
expect(openedDlgs.length, 1, 'auto dialogue never spams')

// 3. Standing compass right-click is NOT cancelled; crouching right-click opens latest unlocked compass bond act!
expect(handlers.itemId, 'explorerscompass:explorerscompass', 'compass event wired')
var standEvt = { player: p1, cancel: function() { this.cancelled = true } }
handlers.itemClick(standEvt)
expect(!!standEvt.cancelled, false, 'standing click left untouched')

p1.crouching = true
var crouchEvt = { player: p1, cancel: function() { this.cancelled = true } }
handlers.itemClick(crouchEvt)
expect(!!crouchEvt.cancelled, true, 'crouch click opens Zero-Compass bond')
expect(openedDlgs[1], 'svs:bond_compass0_act_1', 'M08 completed advances compass bond to act 1')

// 4. Story commands + LB03 -> auto-opens Hive Call climax dialogue
aqInDialogue = false
p1.team.done['000B445A2E66B056'] = true // LB03 Null cleared
expect(command(p1, 'svs story sync'), 1, 'svs story sync command works')
expect(openedDlgs[2], 'svs:bond_symbiote_hive_call', 'LB03 triggers Hive Call rejection dialogue')
aqInDialogue = false
expect(command(p1, 'svs story bond symbiote'), 1, 'svs story bond symbiote works')
expect(command(p1, 'svs story status'), 1, 'svs story status works')
expect(errors.length, 0, 'zero warnings: ' + errors.join(' | '))
'PASS'
