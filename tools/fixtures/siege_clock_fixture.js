var home = new Resident('Home'), guest = new Resident('Guest')
villagers = [new Villager(12,16), new Villager(16,16), new Villager(20,16)]
players = [home, guest]
seconds(1)
var village = data.get('svs_siege_v_0_0')
expect(village.getLong('remaining'), 168000, 'seven days on registration')
seconds(2)
expect(village.getLong('remaining'), 167960, 'two residents debit one shared timer')
guest.level = {dimension:'minecraft:the_nether'}
seconds(1)
expect(village.getLong('remaining'), 167940, 'one remains')
village.putLong('remaining', 1300)
home.x = 500
seconds(60)
home.x = 16
seconds(1)
expect(village.getLong('remaining'), 1300, 'a 60s absence neither advances nor rewinds')
seconds(1)
expect(village.getLong('remaining'), 1280, 'clock resumes')
players = []
seconds(61)
players = [home, guest]
seconds(1)
expect(village.getLong('remaining'), 6000, 'long absence returns to exactly five minutes')
seconds(1)
expect(village.getLong('remaining'), 5980, 'warning is not repeated')
village.putLong('remaining', 10000)
players = []
seconds(80)
players = [home]
seconds(1)
expect(village.getLong('remaining'), 10000, 'no invisible debit above the warning threshold')
now += 18000
seconds(1)
expect(village.getLong('remaining'), 9980, 'sleep or day skip is not an absence')
now = 0
seconds(1)
expect(village.getLong('remaining'), 9960, 'daylight changes do not set the timer')
'PASS'
