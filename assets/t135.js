/* t135: update top-right memory legend to 6 semantic tiers */
(function () {
  'use strict';
  function updateLegend() {
    var leg = document.querySelector('#t131-thpop .t134-hl-legend');
    if (!leg || leg.getAttribute('data-t135') === '1') return;
    leg.setAttribute('data-t135', '1');
    leg.innerHTML =
      '<span class="hl-core">核心金句</span>' +
      '<span class="hl-christ">基督三一</span>' +
      '<span class="hl-cov">圣约恩典</span>' +
      '<span class="hl-warn">罪与辨析</span>' +
      '<span class="hl-logic">逻辑骨架</span>' +
      '<span class="hl-glory">安慰确据</span>';
  }
  updateLegend();
  setTimeout(updateLegend, 220);
  setTimeout(updateLegend, 600);
})();
