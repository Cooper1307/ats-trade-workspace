/* ============================================================
   app.js — 启动装配与事件绑定
   职责：按序初始化各模块、绑定语言切换/分类筛选/卡片点击，串起 Store → Render 的数据流
   依赖：ELVCAT.I18n / Dom / Store / Render / Modal / Search
   暴露：ELVCAT.App = { start }
   ============================================================ */
(function (global) {
  'use strict';

  var ELVCAT = global.ELVCAT = global.ELVCAT || {};
  var doc = global.document;

  function closest(el, sel) {
    while (el && el !== doc) {
      if (el.nodeType === 1 && el.matches && el.matches(sel)) return el;
      el = el.parentNode;
    }
    return null;
  }

  function bindLang() {
    var btn = ELVCAT.Dom.get('langBtn');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var lang = ELVCAT.I18n.toggle();   /* 刷静态文本 + 持久化 */
      ELVCAT.Store.setLang(lang);        /* 触发 Render.update 重绘动态区块 */
    });
  }

  function bindCats() {
    function handler(e) {
      var el = closest(e.target, '[data-cat]');
      if (!el) return;
      e.preventDefault();
      ELVCAT.Store.setCat(el.getAttribute('data-cat'));
      /* 服务分类切走时把关键词保留，切回仍生效；不做清空 */
    }
    var panel = ELVCAT.Dom.get('catsPanel');
    var chips = ELVCAT.Dom.get('chipsRow');
    if (panel) panel.addEventListener('click', handler);
    if (chips) chips.addEventListener('click', handler);
  }

  function bindGrid() {
    var grid = ELVCAT.Dom.get('grid');
    if (!grid) return;
    grid.addEventListener('click', function (e) {
      /* 支持点击型号行、规格按钮或带有 data-id 的条目打开技术参数弹层 */
      var item = closest(e.target, '[data-id]');
      if (!item) return;
      var id = item.getAttribute('data-id');
      if (id) {
        ELVCAT.Modal.open(id);
      }
    });
  }

  function start() {
    ELVCAT.I18n.init();
    ELVCAT.Store.init();

    ELVCAT.Render.update();
    ELVCAT.Modal.init();
    ELVCAT.Search.init();

    bindLang();
    bindCats();
    bindGrid();

    ELVCAT.Store.subscribe(function () {
      ELVCAT.Render.update();
    });
  }

  ELVCAT.App = { start: start };

  if (doc.readyState === 'loading') {
    doc.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }

})(window);
