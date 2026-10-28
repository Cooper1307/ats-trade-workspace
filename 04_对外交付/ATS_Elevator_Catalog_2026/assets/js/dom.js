/* ============================================================
   dom.js — DOM 元素查询缓存
   职责：按 id 缓存 index.html 的容器节点，避免重复查询；缺失时告警返回 null
   依赖：无
   暴露：ELVCAT.Dom = { get, all, refresh }
   ============================================================ */
(function (global) {
  'use strict';

  var ELVCAT = global.ELVCAT = global.ELVCAT || {};

  /* index.html 中被 JS 消费的全部 id（新增 id 必须在此登记） */
  var IDS = [
    'langBtn',
    'searchInput', 'searchBtn',
    'badgesRow', 'catsPanel', 'chipsRow',
    'secTitle', 'secSub', 'secCnt',
    'grid', 'empty', 'svcBlock', 'svcGrid',
    'discList', 'rateNote',
    'mask', 'mclose', 'mimg', 'mname', 'mmodel', 'mprice', 'mpriceNote', 'mspec', 'mnote'
  ];

  var cache = {};

  function get(id) {
    if (Object.prototype.hasOwnProperty.call(cache, id) && cache[id]) return cache[id];
    var el = global.document.getElementById(id);
    if (!el) {
      if (global.console && console.warn) console.warn('[dom] 缺少元素 #' + id);
      cache[id] = null;
      return null;
    }
    cache[id] = el;
    return el;
  }

  /* 批量取，返回 {id: node|null} */
  function all() {
    var out = {};
    for (var i = 0; i < IDS.length; i++) out[IDS[i]] = get(IDS[i]);
    return out;
  }

  /* 缓存失效（正常情况下不需要；便于调试） */
  function refresh() {
    cache = {};
  }

  ELVCAT.Dom = { get: get, all: all, refresh: refresh, IDS: IDS };

})(window);
