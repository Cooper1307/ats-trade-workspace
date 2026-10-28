/* ============================================================
   modal.js — 商品详情弹层
   职责：填充并展示单品详情（图/名称/型号/价格/规格表/注意事项），处理三种关闭通道
   依赖：ELVCAT.Data / ELVCAT.I18n / ELVCAT.Dom / ELVCAT.Render（价格格式化）
   暴露：ELVCAT.Modal = { init, open, close }
   ============================================================ */
(function (global) {
  'use strict';

  var ELVCAT = global.ELVCAT = global.ELVCAT || {};
  var doc = global.document;

  var currentId = null;
  var inited = false;

  function specRows(p) {
    var lang = ELVCAT.I18n.current();
    var html = '', i, s;
    for (i = 0; i < p.specs.length; i++) {
      s = p.specs[i];
      var label = '', val = '';
      if (s.length >= 6) {
        if (lang === 'zh') {
          label = s[0]; val = s[3];
        } else if (lang === 'es') {
          label = s[2]; val = s[5];
        } else {
          label = s[1]; val = s[4];
        }
      } else {
        /* 兼容老格式 [cnLabel, esLabel, value] */
        label = (lang === 'es') ? s[1] : s[0];
        val = s[2];
      }
      html += '<tr><th>' + label + '</th><td>' + val + '</td></tr>';
    }
    return html;
  }

  function open(id) {
    var p = ELVCAT.Data.getProduct(id);
    if (!p) return;
    var lang = ELVCAT.I18n.key();

    var pName = p.name[lang] || p.name.en || p.name.cn || '';
    var pUnit = p.unit[lang] || p.unit.en || p.unit.cn || '';
    var pLead = p.lead[lang] || p.lead.en || p.lead.cn || '';
    var pNote = p.note[lang] || p.note.en || p.note.cn || '';

    /* 纯文本技术规格式弹层：移除任何图片显示，确保工程严谨度 */
    var img = ELVCAT.Dom.get('mimg');
    if (img) {
      img.style.display = 'none';
      img.innerHTML = '';
    }

    var name = ELVCAT.Dom.get('mname');
    if (name) name.textContent = pName;

    var model = ELVCAT.Dom.get('mmodel');
    if (model) model.textContent = p.model;

    var price = ELVCAT.Dom.get('mprice');
    if (price) {
      price.textContent = p.price == null
        ? ELVCAT.I18n.t('priceInq')
        : ELVCAT.Render.money(p.price);
    }

    var note = ELVCAT.Dom.get('mpriceNote');
    if (note) {
      note.textContent = pUnit + ' · ' + pLead;
    }

    var spec = ELVCAT.Dom.get('mspec');
    if (spec) spec.innerHTML = specRows(p);

    var mnote = ELVCAT.Dom.get('mnote');
    if (mnote) mnote.textContent = pNote;

    var mask = ELVCAT.Dom.get('mask');
    if (mask) mask.className = 'mask show';
    doc.body.style.overflow = 'hidden';
    currentId = id;
  }

  function close() {
    var mask = ELVCAT.Dom.get('mask');
    if (mask) mask.className = 'mask';
    doc.body.style.overflow = '';
    currentId = null;
  }

  function onKey(e) {
    if ((e.key === 'Escape' || e.keyCode === 27) && currentId) close();
  }

  function init() {
    if (inited) return;
    inited = true;

    var btn = ELVCAT.Dom.get('mclose');
    if (btn) btn.onclick = close;

    var mask = ELVCAT.Dom.get('mask');
    if (mask) {
      /* 只在点遮罩本身时关闭，防止点内容区误触 */
      mask.onclick = function (e) {
        if (e.target === mask) close();
      };
    }

    doc.addEventListener('keydown', onKey);
  }

  ELVCAT.Modal = { init: init, open: open, close: close };

})(window);
