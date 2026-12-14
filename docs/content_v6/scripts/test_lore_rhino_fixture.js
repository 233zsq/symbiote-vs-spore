// Rhino mock setup for testing docs/content_v6/scripts/svs_item_lore_v6.js via RhinoRegression.java.
var addedTooltips = []
var tooltipHandlers = []
var failOptionalOnce = 'legendarybosses:herobrine_greatsword'

var Text = {
  of: function(s) { return { text: String(s) } }
}

var ItemEvents = {
  tooltip: function(cb) {
    tooltipHandlers.push(cb)
  }
}

function runLoreTooltipTest() {
  var evt = {
    add: function(id, textObj) {
      if (id === failOptionalOnce) throw Error('Simulated missing optional mod item: ' + id)
      addedTooltips.push({ id: id, text: textObj.text })
    }
  }
  for (var i = 0; i < tooltipHandlers.length; i++) {
    tooltipHandlers[i](evt)
  }
  if (addedTooltips.length !== 34) {
    throw Error('Expected 34 tooltips (35 real - 1 simulated missing), got ' + addedTooltips.length)
  }
  for (var j = 0; j < addedTooltips.length; j++) {
    if (addedTooltips[j].id.indexOf('svs:concept_') === 0) {
      throw Error('Concept item leaked into client tooltip: ' + addedTooltips[j].id)
    }
    if (addedTooltips[j].text.indexOf('§7§o') !== 0) {
      throw Error('Missing §7§o formatting for ' + addedTooltips[j].id)
    }
  }
  return 'PASS'
}
