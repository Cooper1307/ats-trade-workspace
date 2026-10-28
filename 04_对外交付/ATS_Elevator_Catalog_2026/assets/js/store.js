/* ============================================================
   store.js — 应用状态
   职责：集中存放 {lang, cat, q}，提供 setter 与订阅通知，避免各模块各自持有状态
   依赖：ELVCAT.I18n（初始语言）
   暴露：ELVCAT.Store = { init, get, setLang, setCat, setQ, subscribe }
   ============================================================ */
(function (global) {
  'use strict';

  var ELVCAT = global.ELVCAT = global.ELVCAT || {};

  var state = { lang: 'en', cat: 'all', q: '' };
  var subs = [];

  function notify() {
    for (var i = 0; i < subs.length; i++) {
      try {
        subs[i](state);
      } catch (e) {
        if (global.console && console.error) console.error('[store] 订阅回调异常：', e);
      }
    }
  }

  function setLang(v) {
    if (state.lang === v) return;
    state.lang = v;
    notify();
  }

  function setCat(v) {
    if (state.cat === v) return;
    state.cat = v;
    notify();
  }

  function setQ(v) {
    v = v == null ? '' : String(v);
    if (state.q === v) return;
    state.q = v;
    notify();
  }

  /* 订阅；返回取消订阅函数 */
  function subscribe(fn) {
    if (typeof fn !== 'function') return function () {};
    subs.push(fn);
    return function () {
      for (var i = 0; i < subs.length; i++) {
        if (subs[i] === fn) { subs.splice(i, 1); break; }
      }
    };
  }

  function init() {
    state.lang = ELVCAT.I18n ? ELVCAT.I18n.current() : 'en';
    state.cat = 'all';
    state.q = '';
  }

  ELVCAT.Store = {
    init: init,
    get: function () { return state; },
    setLang: setLang,
    setCat: setCat,
    setQ: setQ,
    subscribe: subscribe
  };

})(window);
