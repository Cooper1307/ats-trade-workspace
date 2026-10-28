/* ============================================================
   render.js — 渲染层（层级化纯文本版）
   职责：按当前语言/分类/关键词渲染承诺条、分类树、大类板块、
         配套服务项目、产品小类与说明、代表型号基准价、免责声明与汇率注脚
   规范：无任何商品图片，严格保留 E1 定价规则与合规红线，中英西三语全量支持
   依赖：ELVCAT.Data / ELVCAT.I18n / ELVCAT.Dom / ELVCAT.Store
   暴露：ELVCAT.Render = { update, renderBadges, renderCats, renderGrid,
                           renderServices, renderDisclaimers, renderRate, money }
   ============================================================ */
(function (global) {
  'use strict';

  var ELVCAT = global.ELVCAT = global.ELVCAT || {};

  /* ---------- 工具 ---------- */

  /* 价格格式化：55.25 -> "USD 55.25"；2965.85 -> "USD 2,965.85" */
  function money(n) {
    var s = Number(n).toFixed(2).split('.');
    s[0] = s[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return 'USD ' + s[0] + '.' + s[1];
  }

  /* 关键词命中：匹配名称、型号、说明、规格等 */
  function hitText(str, q) {
    if (!q) return true;
    if (!str) return false;
    return String(str).toLowerCase().indexOf(q) !== -1;
  }

  function hitProduct(p, q) {
    if (!q) return true;
    var hay = [p.id, p.model, p.name.cn || '', p.name.en || '', p.name.es || '', p.note.cn || '', p.note.en || '', p.note.es || ''];
    if (p.specs && p.specs.length) {
      for (var i = 0; i < p.specs.length; i++) {
        var sp = p.specs[i];
        for (var j = 0; j < sp.length; j++) {
          if (sp[j]) hay.push(sp[j]);
        }
      }
    }
    return hay.join(' ').toLowerCase().indexOf(q) !== -1;
  }

  function hitSubcategory(sc, q) {
    if (!q) return true;
    if (hitText(sc.name.cn, q) || hitText(sc.name.en, q) || hitText(sc.name.es, q)) return true;
    if (hitText(sc.desc.cn, q) || hitText(sc.desc.en, q) || hitText(sc.desc.es, q)) return true;
    if (hitText(sc.highlights.cn, q) || hitText(sc.highlights.en, q) || hitText(sc.highlights.es, q)) return true;
    if (sc.productIds && sc.productIds.length) {
      for (var i = 0; i < sc.productIds.length; i++) {
        var p = ELVCAT.Data.getProduct(sc.productIds[i]);
        if (p && hitProduct(p, q)) return true;
      }
    }
    return false;
  }

  function hitService(s, q) {
    if (!q) return true;
    if (hitText(s.name.cn, q) || hitText(s.name.en, q) || hitText(s.name.es, q)) return true;
    if (hitText(s.desc.cn, q) || hitText(s.desc.en, q) || hitText(s.desc.es, q)) return true;
    return false;
  }

  function hitCategory(c, q) {
    if (!q) return true;
    if (hitText(c.cn, q) || hitText(c.en, q) || hitText(c.es, q)) return true;
    if (c.desc && (hitText(c.desc.cn, q) || hitText(c.desc.en, q) || hitText(c.desc.es, q))) return true;
    var i;
    if (c.services && c.services.length) {
      for (i = 0; i < c.services.length; i++) {
        if (hitService(c.services[i], q)) return true;
      }
    }
    if (c.subcategories && c.subcategories.length) {
      for (i = 0; i < c.subcategories.length; i++) {
        if (hitSubcategory(c.subcategories[i], q)) return true;
      }
    }
    return false;
  }

  /* ---------- 承诺条 ---------- */
  function renderBadges() {
    var row = ELVCAT.Dom.get('badgesRow');
    if (!row) return;
    var list = ELVCAT.Data.badges || [];
    var icons = ELVCAT.Data.icons;
    var html = '';
    for (var i = 0; i < list.length; i++) {
      var b = list[i];
      html += '<span class="badge">' + (icons[b.icon] || '') +
        ELVCAT.I18n.pick(b) + '</span>';
    }
    row.innerHTML = html;
  }

  /* ---------- 分类树 + chips ---------- */
  function renderCats() {
    var st = ELVCAT.Store.get();
    var cats = ELVCAT.Data.categories;
    var panel = ELVCAT.Dom.get('catsPanel');
    var chips = ELVCAT.Dom.get('chipsRow');
    var i, c, on;

    if (panel) {
      var html = '<div class="ct">' + ELVCAT.I18n.t('catTitle') + '</div>';
      for (i = 0; i < cats.length; i++) {
        c = cats[i];
        on = c.id === st.cat ? ' on' : '';
        html += '<a class="cat' + on + '" data-cat="' + c.id + '">' +
          ELVCAT.I18n.pick(c) +
          '<small>' + ELVCAT.I18n.other(c) + '</small></a>';
      }
      panel.innerHTML = html;
    }

    if (chips) {
      var h2 = '';
      for (i = 0; i < cats.length; i++) {
        c = cats[i];
        on = c.id === st.cat ? ' on' : '';
        h2 += '<a class="chip' + on + '" data-cat="' + c.id + '">' +
          ELVCAT.I18n.pick(c) + '</a>';
      }
      chips.innerHTML = h2;
    }
  }

  /* ---------- 代表型号单行渲染 ---------- */
  function modelRowHtml(p) {
    var lang = ELVCAT.I18n.key();
    var pName = p.name[lang] || p.name.en || p.name.cn || '';
    var pUnit = p.unit[lang] || p.unit.en || p.unit.cn || '';

    var priceHtml;
    if (p.price == null) {
      priceHtml = '<span class="mprice inq">' + ELVCAT.I18n.t('priceInq') + '</span>';
    } else {
      priceHtml = '<span class="mprice">' + money(p.price) + '</span>';
    }

    var tagsHtml = '';
    if (p.tags && p.tags.length) {
      for (var i = 0; i < p.tags.length; i++) {
        var tg = p.tags[i];
        tagsHtml += '<span class="tg ' + tg.k + '">' + ELVCAT.I18n.pick(tg) + '</span>';
      }
    }

    return '<div class="model-item" data-id="' + p.id + '">' +
      '<div class="mleft">' +
        '<div class="mcode">' + p.model + '</div>' +
        '<div class="mtitle">' + pName + '</div>' +
        (tagsHtml ? '<div class="mtags">' + tagsHtml + '</div>' : '') +
      '</div>' +
      '<div class="mright">' +
        '<div class="mprice-wrap">' + priceHtml + '<small class="munit">' + pUnit + '</small></div>' +
        '<button class="spec-btn" data-id="' + p.id + '">' + ELVCAT.I18n.t('viewSpecs') + '</button>' +
      '</div>' +
    '</div>';
  }

  /* ---------- 产品小类卡片渲染 ---------- */
  function subcatCardHtml(sc, q) {
    var scName = ELVCAT.I18n.pick(sc.name);
    var scOther = ELVCAT.I18n.other(sc.name);
    var scDesc = ELVCAT.I18n.pick(sc.desc);
    var scHl = ELVCAT.I18n.pick(sc.highlights);

    var modelsHtml = '';
    var hasMatchedModels = false;

    if (sc.productIds && sc.productIds.length) {
      for (var i = 0; i < sc.productIds.length; i++) {
        var p = ELVCAT.Data.getProduct(sc.productIds[i]);
        if (p && hitProduct(p, q)) {
          modelsHtml += modelRowHtml(p);
          hasMatchedModels = true;
        }
      }
    }

    /* 如果有关键词且产品未命中但小类文本命中了，或者无过滤关键词但本小类无指定SKU */
    if (!modelsHtml) {
      modelsHtml = '<div class="model-empty-note">' +
        '<span>' + ELVCAT.I18n.t('noProductsInSubcat') + '</span>' +
        '<a class="m-inq-link" href="https://wa.me/8615282651307" target="_blank">' + ELVCAT.I18n.t('inqBtn') + '</a>' +
      '</div>';
    }

    return '<div class="subcat-card">' +
      '<div class="subcat-head">' +
        '<div class="subcat-title-wrap">' +
          '<h4 class="subcat-title">' + scName + '</h4>' +
          (scOther ? '<span class="subcat-sub">' + scOther + '</span>' : '') +
        '</div>' +
        (scHl ? '<span class="subcat-pill">' + scHl + '</span>' : '') +
      '</div>' +
      '<p class="subcat-desc">' + scDesc + '</p>' +
      '<div class="subcat-models-box">' +
        '<div class="models-sec-label">' + ELVCAT.I18n.t('repModels') + '</div>' +
        '<div class="models-list">' + modelsHtml + '</div>' +
      '</div>' +
    '</div>';
  }

  /* ---------- 配套服务卡片渲染 ---------- */
  function serviceCardHtml(s) {
    var sName = ELVCAT.I18n.pick(s.name);
    var sOther = ELVCAT.I18n.other(s.name);
    var sDesc = ELVCAT.I18n.pick(s.desc);
    var iconSvg = ELVCAT.Data.icons[s.icon] || ELVCAT.Data.icons.board;

    return '<div class="cat-svc-card">' +
      '<div class="csvc-icon">' + iconSvg + '</div>' +
      '<div class="csvc-body">' +
        '<h4 class="csvc-title">' + sName + '</h4>' +
        (sOther ? '<div class="csvc-sub">' + sOther + '</div>' : '') +
        '<p class="csvc-desc">' + sDesc + '</p>' +
      '</div>' +
    '</div>';
  }

  /* ---------- 大类板块渲染 ---------- */
  function categorySectionHtml(c, q) {
    var cName = ELVCAT.I18n.pick(c);
    var cOther = ELVCAT.I18n.other(c);
    var cDesc = (c.desc) ? ELVCAT.I18n.pick(c.desc) : '';

    var svcsHtml = '';
    var i;
    if (c.services && c.services.length) {
      for (i = 0; i < c.services.length; i++) {
        var s = c.services[i];
        if (hitService(s, q) || !q) {
          svcsHtml += serviceCardHtml(s);
        }
      }
    }

    var subcatsHtml = '';
    if (c.subcategories && c.subcategories.length) {
      for (i = 0; i < c.subcategories.length; i++) {
        var sc = c.subcategories[i];
        if (hitSubcategory(sc, q) || !q) {
          subcatsHtml += subcatCardHtml(sc, q);
        }
      }
    }

    /* 若检索状态下，该分类下无任何服务或小类命中，则不渲染该大类板块 */
    if (q && !svcsHtml && !subcatsHtml) {
      return '';
    }

    var servicesSection = '';
    if (svcsHtml) {
      servicesSection = '<div class="cat-sec-block">' +
        '<h4 class="cat-block-title">' + ELVCAT.I18n.t('secServices') + '</h4>' +
        '<div class="cat-svc-grid">' + svcsHtml + '</div>' +
      '</div>';
    }

    var subcatsSection = '';
    if (subcatsHtml) {
      subcatsSection = '<div class="cat-sec-block">' +
        '<h4 class="cat-block-title">' + ELVCAT.I18n.t('secSubcats') + '</h4>' +
        '<div class="subcat-grid">' + subcatsHtml + '</div>' +
      '</div>';
    }

    return '<section class="cat-section" id="cat-sec-' + c.id + '">' +
      '<div class="cat-sec-header">' +
        '<div class="cat-sec-title-wrap">' +
          '<h3 class="cat-sec-title">' + cName + '</h3>' +
          (cOther ? '<span class="cat-sec-sub">' + cOther + '</span>' : '') +
        '</div>' +
        (cDesc ? '<p class="cat-sec-intro">' + cDesc + '</p>' : '') +
      '</div>' +
      servicesSection +
      subcatsSection +
    '</section>';
  }

  /* ---------- 主内容网格渲染 ---------- */
  function renderGrid() {
    var st = ELVCAT.Store.get();
    var grid = ELVCAT.Dom.get('grid');
    var empty = ELVCAT.Dom.get('empty');
    if (!grid) return;

    var cats = ELVCAT.Data.categories;
    var q = st.q.toLowerCase();
    var html = '';
    var totalSections = 0;
    var i, c;

    if (st.cat === 'all') {
      /* 全部商品：按序展示所有 6 大业务分类板块 */
      for (i = 1; i < cats.length; i++) {
        c = cats[i];
        if (hitCategory(c, q)) {
          var secHtml = categorySectionHtml(c, q);
          if (secHtml) {
            html += secHtml;
            totalSections++;
          }
        }
      }
    } else {
      /* 单一选中分类板块 */
      c = ELVCAT.Data.getCategory(st.cat);
      if (c && c.id !== 'all') {
        var singleHtml = categorySectionHtml(c, q);
        if (singleHtml) {
          html += singleHtml;
          totalSections++;
        }
      }
    }

    grid.innerHTML = html;
    if (empty) {
      empty.style.display = (totalSections === 0) ? 'block' : 'none';
    }
  }

  /* ---------- 服务项目（兼容保留） ---------- */
  function renderServices() {
    /* 服务已直接作为一级要素内嵌在各大类板块之中，旧有的底部服务块隐藏 */
    var box = ELVCAT.Dom.get('svcBlock');
    if (box) box.style.display = 'none';
  }

  /* ---------- 免责声明与汇率注脚 ---------- */
  function renderDisclaimers() {
    var ol = ELVCAT.Dom.get('discList');
    if (!ol) return;
    var list = ELVCAT.Data.disclaimers;
    var html = '';
    for (var i = 0; i < list.length; i++) {
      html += '<li>' + ELVCAT.I18n.pick(list[i]) + '</li>';
    }
    ol.innerHTML = html;
  }

  function renderRate() {
    var box = ELVCAT.Dom.get('rateNote');
    if (!box) return;
    box.innerHTML = ELVCAT.I18n.pick(ELVCAT.Data.rateNote);
  }

  /* ---------- 区块标题与分组介绍 ---------- */
  function renderHeading(count) {
    var st = ELVCAT.Store.get();
    var cat = ELVCAT.Data.getCategory(st.cat);
    var title = ELVCAT.Dom.get('secTitle');
    var sub = ELVCAT.Dom.get('secSub');
    var cnt = ELVCAT.Dom.get('secCnt');
    var intro = ELVCAT.Dom.get('secIntro');

    if (title) title.textContent = ELVCAT.I18n.pick(cat);
    if (sub) sub.textContent = ELVCAT.I18n.other(cat);
    if (cnt) cnt.textContent = ELVCAT.I18n.t('cnt', { n: count });

    if (intro) {
      var descText = (cat && cat.desc) ? ELVCAT.I18n.pick(cat.desc) : '';
      intro.textContent = descText;
      intro.style.display = (descText && st.cat === 'all') ? 'block' : 'none';
    }
  }

  /* ---------- 编排 ---------- */
  function update() {
    var st = ELVCAT.Store.get();
    renderBadges();
    renderCats();
    renderGrid();
    renderServices();
    renderDisclaimers();
    renderRate();

    /* 统计项：计算当前展示的子类数与服务数总和 */
    var totalItems = 0;
    var cats = ELVCAT.Data.categories;
    var q = st.q.toLowerCase();

    for (var i = 1; i < cats.length; i++) {
      var c = cats[i];
      if (st.cat !== 'all' && st.cat !== c.id) continue;
      if (c.subcategories) {
        for (var j = 0; j < c.subcategories.length; j++) {
          if (hitSubcategory(c.subcategories[j], q)) totalItems++;
        }
      }
      if (c.services) {
        for (var k = 0; k < c.services.length; k++) {
          if (hitService(c.services[k], q)) totalItems++;
        }
      }
    }

    renderHeading(totalItems);
  }

  ELVCAT.Render = {
    update: update,
    renderBadges: renderBadges,
    renderCats: renderCats,
    renderGrid: renderGrid,
    renderServices: renderServices,
    renderDisclaimers: renderDisclaimers,
    renderRate: renderRate,
    money: money
  };

})(window);
