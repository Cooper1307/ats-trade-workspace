/* ============================================================
   search.js — 搜索过滤
   职责：监听输入与按钮，把关键词写入 Store（过滤与渲染统一由 Render 处理）
   依赖：ELVCAT.Dom / ELVCAT.Store
   暴露：ELVCAT.Search = { init, clear }
   ============================================================ */
(function (global) {
  'use strict';

  var ELVCAT = global.ELVCAT = global.ELVCAT || {};

  var inited = false;

  /* 去掉首尾空白并压缩连续空格；不做大小写转换（Render 侧统一 toLowerCase 比较） */
  function normalize(v) {
    return String(v == null ? '' : v).replace(/^\s+|\s+$/g, '').replace(/\s{2,}/g, ' ');
  }

  function init() {
    if (inited) return;
    inited = true;

    var input = ELVCAT.Dom.get('searchInput');
    var btn = ELVCAT.Dom.get('searchBtn');

    if (input) {
      input.addEventListener('input', function () {
        ELVCAT.Store.setQ(normalize(input.value));
      });
      /* 回车等同点搜索按钮 */
      input.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.keyCode === 13) {
          e.preventDefault();
          ELVCAT.Store.setQ(normalize(input.value));
        }
      });
    }

    if (btn) {
      btn.addEventListener('click', function () {
        if (!input) return;
        ELVCAT.Store.setQ(normalize(input.value));
        input.focus();
      });
    }
  }

  /* 清空关键词并同步输入框（供空态"重置"等场景调用） */
  function clear() {
    var input = ELVCAT.Dom.get('searchInput');
    if (input) input.value = '';
    ELVCAT.Store.setQ('');
  }

  ELVCAT.Search = { init: init, clear: clear };

})(window);
