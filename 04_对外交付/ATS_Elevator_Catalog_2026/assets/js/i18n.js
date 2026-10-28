/* ============================================================
   i18n.js — 语言字典与切换
   职责：中/英/西三文字典（覆盖 index.html 全部 data-i18n* 键 + 动态渲染键）、
         语言切换、localStorage 记忆、<html lang> 同步、#langBtn 文案
   依赖：ELVCAT.Data（间接，仅动态键取值不需要）
   暴露：ELVCAT.I18n = { init, toggle, setLang, current, t, apply, key, pick, other }
   ============================================================ */
(function (global) {
  'use strict';

  var ELVCAT = global.ELVCAT = global.ELVCAT || {};

  var STORE_KEY = 'elvcat_lang';
  var DEFAULT_LANG = 'en'; /* 默认优先采用英语，切合外贸交付与客户首要要求 */

  var dict = {
    /* 顶栏与搜索 */
    brandSub: {
      cn: '电梯维保服务与产品册 · 2026',
      en: 'Elevator Maintenance Services & Spare Parts Catalog · 2026',
      es: 'Servicios y repuestos · 2026'
    },
    searchPh: {
      cn: '搜索型号 / 产品名 / modelo…',
      en: 'Search model / product name / specifications…',
      es: 'Buscar modelo / producto…'
    },
    searchBtn: { cn: '搜索', en: 'Search', es: 'Buscar' },

    /* 头图 */
    heroTitle: {
      cn: '电梯维保服务与产品册',
      en: 'Elevator Maintenance Services & Product Catalog',
      es: 'Servicios y repuestos para mantenimiento de ascensores'
    },
    heroDesc: {
      cn: '面向电梯维保公司、工程承包商与安装团队的一站式供应手册：控制板与控制器、扶梯易损件、曳引主机、变频驱动、按钮门机、起重安装设备，以及维保改造与全球寻源服务。工厂直采 · 阿里信保全额担保 · 空运快件 / 海运拼箱灵活交付。',
      en: 'Comprehensive one-stop supply catalog for elevator maintenance contractors, engineering companies, and modernization specialists: control boards, escalator wear parts, traction machines, inverter drives, operating panels, shaft hoisting equipment, and turnkey modernization packages. Direct from factory · 100% Alibaba Trade Assurance · Air express and ocean LCL flexible freight.',
      es: 'Catálogo integral para empresas de mantenimiento, contratistas e instaladores: tarjetas y controladores, repuestos de escalera, máquinas de tracción, variadores, operadores y botoneras, equipo de izaje, además de modernización y búsqueda global de repuestos. Directo de fábrica · Trade Assurance · aéreo urgente o marítimo LCL.'
    },
    ctaQuote: { cn: '立即询价', en: 'Request a Quote', es: 'Solicitar cotización' },
    ctaWa: { cn: 'WhatsApp 联系 Cooper', en: 'Chat on WhatsApp with Cooper', es: 'WhatsApp con Cooper' },
    heroMeta: {
      cn: '制定日期：2026-10-22 · 核算基准汇率：1 USD = 6.71 CNY（含1.5%安全垫） · Wuhan HQ / Parma, Italy · 出口市场：拉美 / 欧洲 / 中东 · 货币：USD',
      en: 'Issue Date: 2026-10-22 · Baseline FX: 1 USD = 6.71 CNY (w/ 1.5% Risk Cushion) · Wuhan HQ / Parma Branch · LatAm / Europe / Middle East · USD',
      es: 'Fecha de emisión: 2026-10-22 · Tipo de cambio base: 1 USD = 6.71 CNY (con 1.5% margen de seguridad) · Sede Wuhan / Parma · LatAm / Europa / Medio Oriente · USD'
    },
    empty: {
      cn: '没有找到相关产品，请换个关键词试试。',
      en: 'No matching products found. Please try another keyword.',
      es: 'No se encontraron productos. Pruebe con otra palabra clave.'
    },

    /* 公司信息 */
    coTitle: {
      cn: '关于 ATS / About ATS / Sobre ATS',
      en: 'About ATS International Trading',
      es: 'Sobre ATS International Trading'
    },
    coEnt: { cn: '公司与团队', en: 'Company & Global Team', es: 'Empresa y equipo' },
    coEnt1: {
      cn: '出口主体：武汉艾特斯进出口贸易有限公司（ATS INTERNATIONAL TRADING）',
      en: 'Exporter Entity: ATS INTERNATIONAL TRADING (Wuhan Aitesi Import & Export Trading Co., Ltd.)',
      es: 'Exportador: Wuhan Aitesi Import & Export Trading Co., Ltd. (ATS INTERNATIONAL TRADING)'
    },
    coEnt2: {
      cn: '总部：武汉光谷（东湖高新区）· 海外分支：意大利帕尔马',
      en: 'Headquarters: Wuhan Optics Valley (Hubei, China) · Overseas Branch: Parma, Italy',
      es: 'Sede: Wuhan Optics Valley (Hubei) · Oficina: Parma, Italia'
    },
    coEnt3: {
      cn: '业务覆盖：电梯/扶梯备件、曳引主机、变频驱动、门机按钮、起重安装设备',
      en: 'Business Scope: Elevator & escalator spare parts, traction machines, VFD inverters, operating panels, shaft rigging equipment',
      es: 'Líneas: repuestos de ascensor y escalera, máquinas de tracción, variadores, operadores y botoneras, equipo de izaje'
    },
    coEnt4: {
      cn: '合作工厂：苏州吴江 / 湖州南浔 / 温州瑞安 / 山东临沂 / 上海等产业带',
      en: 'Manufacturing Clusters: Wujiang (Suzhou) / Nanxun (Huzhou) / Ruian (Wenzhou) / Linyi / Shanghai clusters',
      es: 'Fábricas aliadas: Wujiang (Suzhou) / Nanxun (Huzhou) / Ruian (Wenzhou) / Linyi (Shandong) / Shanghái'
    },
    coPay: { cn: '付款与保障', en: 'Payment & Guarantees', es: 'Pago y garantías' },
    coPay1: {
      cn: 'Alibaba Trade Assurance 阿里信保 100% 预付，订单全额担保',
      en: 'Alibaba Trade Assurance: 100% advance protection, platform-guaranteed security',
      es: 'Alibaba Trade Assurance: pago 100% protegido por la plataforma'
    },
    coPay2: {
      cn: '支持 T/T 电汇（付款前书面确认收款账户）',
      en: 'T/T Wire Transfer supported (bank details formally confirmed in written PI)',
      es: 'Transferencia T/T (datos bancarios confirmados por escrito antes del pago)'
    },
    coPay3: {
      cn: '随货提供商业发票 / 装箱单 / 原产地证明等清关文件',
      en: 'Official export documents provided: Commercial Invoice, Packing List, Certificate of Origin (CO)',
      es: 'Documentos de exportación: factura comercial, packing list y certificado de origen'
    },
    coLog: { cn: '物流与交付', en: 'Logistics & Delivery', es: 'Logística y entrega' },
    coLog1: {
      cn: '空运快件：单票毛重 < 50 KG，门到门 4-7 个工作日（规避正式报关与高额关税）',
      en: 'Air Express: Gross weight strictly < 50 KG per parcel, door-to-door in 4-7 business days',
      es: 'Aéreo urgente: < 50 KG por bulto, puerta a puerta en 4-7 días hábiles'
    },
    coLog2: {
      cn: '海运拼箱 LCL：熏蒸木箱 / IPPC-ISPM15 合规包装，30-45 天到哥伦比亚港口',
      en: 'Ocean LCL Freight: ISPM 15 fumigated wooden crates, 30-45 days to international destination ports',
      es: 'Marítimo LCL: embalaje de madera tratada (IPPC-ISPM15), 30-45 días a puerto colombiano'
    },
    coLog3: {
      cn: '贸易术语：FOB 中国口岸 / CIF 目的港 / DAP 到门（Incoterms 2020）',
      en: 'Incoterms 2020: FOB China Port / CIF Destination Port / DAP Door Delivery',
      es: 'Incoterms 2020: FOB puerto chino / CIF puerto destino / DAP'
    },
    coLog4: {
      cn: '分批出运策略：按目的国清关规则规划包裹节奏，避免并票合并征税',
      en: 'Staged dispatch strategy: shipments planned per destination customs thresholds to avoid duty spikes',
      es: 'Despachos parciales planificados según la norma aduanera del país destino, para evitar consolidación y sobrecostos'
    },
    coContact: { cn: '联系方式', en: 'Direct Contacts', es: 'Contacto' },

    /* 免责与页脚 */
    discTitle: {
      cn: '法律与技术免责声明 / Legal & Technical Disclaimers',
      en: 'Legal & Technical Disclaimers',
      es: 'Avisos legales y técnicos'
    },
    footCopy: {
      cn: '© 2026 ATS International Trading (制定日期: 2026-10-22 · 核算基准汇率: 6.71) · 本册内容如有调整恕不另行通知，以正式形式发票为准',
      en: '© 2026 ATS International Trading (Issued: 2026-10-22 · Baseline FX: 6.71) · Specifications and prices subject to change without prior notice; formal Proforma Invoice prevails',
      es: '© 2026 ATS International Trading (Emitido: 2026-10-22 · Tipo de cambio base: 6.71) · Precios y especificaciones sujetos a cambios; prevalece la factura proforma formal'
    },

    /* 弹层 */
    close: { cn: '关闭', en: 'Close', es: 'Cerrar' },
    mWa: { cn: 'WhatsApp 询价', en: 'Inquire via WhatsApp', es: 'Cotizar por WhatsApp' },
    mMail: { cn: '邮件询价', en: 'Inquire via Email', es: 'Cotizar por correo' },

    /* 动态渲染键（JS 拼装处使用） */
    priceInq: { cn: '询价', en: 'Inquire for Quote', es: 'A confirmar' },
    imgPh: { cn: '示意图', en: 'Reference Image', es: 'Imagen referencial' },
    cnt: { cn: '共 {n} 项', en: '{n} Items', es: '{n} elementos' },
    inqBtn: { cn: '询价', en: 'Quote', es: 'Cotizar' },
    catTitle: { cn: '商品与服务分类', en: 'Categories', es: 'Categorías' },
    svcSecTitle: {
      cn: '一站式维保与技术支持服务',
      en: 'One-Stop Maintenance & Engineering Services',
      es: 'Servicios Integrales de Mantenimiento y Soporte Técnico'
    },
    secServices: {
      cn: '配套工程与技术支持服务',
      en: 'Engineering & Maintenance Services',
      es: 'Servicios de Ingeniería y Mantenimiento'
    },
    secSubcats: {
      cn: '产品小类与技术说明',
      en: 'Product Subcategories & Technical Descriptions',
      es: 'Subcategorías de Productos y Fichas Técnicas'
    },
    repModels: {
      cn: '代表型号与基准参考价',
      en: 'Representative Models & Baseline Prices',
      es: 'Modelos Representativos y Precios Base'
    },
    viewSpecs: {
      cn: '技术规格',
      en: 'View Specs',
      es: 'Ver Ficha'
    },
    noProductsInSubcat: {
      cn: '支持按图纸或原厂件号定制加工，出运前经工况测试，欢迎询价',
      en: 'Custom manufacturing available by sample or drawing. Tested before export; contact for quote.',
      es: 'Fabricación a medida según plano o muestra con pruebas previas al despacho; consultar cotización.'
    },
    specTitle: {
      cn: '技术参数与工况规格表',
      en: 'Technical Specifications',
      es: 'Especificaciones Técnicas'
    }
  };

  var lang = DEFAULT_LANG;

  function readStored() {
    try {
      var v = global.localStorage.getItem(STORE_KEY);
      return (v === 'zh' || v === 'en' || v === 'es') ? v : DEFAULT_LANG;
    } catch (e) {
      return DEFAULT_LANG;
    }
  }

  function writeStored(v) {
    try { global.localStorage.setItem(STORE_KEY, v); } catch (e) { /* 隐私模式下静默降级 */ }
  }

  /* 取键值；缺键时回退英文或中文并告警，绝不返回 undefined 污染界面 */
  function t(k, vars) {
    var entry = dict[k];
    var s;
    if (!entry) {
      if (global.console && console.warn) console.warn('[i18n] Missing key: ' + k);
      return '';
    }
    var lk = key(); /* zh 映射到 cn */
    s = entry[lk] != null ? entry[lk] : (entry[lang] != null ? entry[lang] : (entry.en != null ? entry.en : entry.cn));
    if (vars) {
      for (var k in vars) {
        if (Object.prototype.hasOwnProperty.call(vars, k)) {
          s = s.split('{' + k + '}').join(vars[k]);
        }
      }
    }
    return s;
  }

  /* 语言 → 数据字段键：zh -> cn, en -> en, es -> es */
  function key() {
    if (lang === 'zh') return 'cn';
    if (lang === 'es') return 'es';
    return 'en';
  }

  /* 取某一语言下某字段对象（如 name:{cn,en,es}）的值 */
  function pick(obj, l) {
    if (!obj) return '';
    var k = l ? (l === 'zh' ? 'cn' : l) : key();
    if (obj[k] != null) return obj[k];
    if (obj.en != null) return obj.en;
    if (obj.cn != null) return obj.cn;
    return '';
  }

  /* 取副语言值（用于副标题/副名） */
  function other(obj) {
    if (lang === 'en') return pick(obj, 'cn');
    if (lang === 'zh') return pick(obj, 'en');
    return pick(obj, 'en');
  }

  /* 把静态文本刷到 DOM：[data-i18n] / [data-i18n-ph] / [data-i18n-aria] */
  function apply() {
    var i, nodes, k;

    nodes = global.document.querySelectorAll('[data-i18n]');
    for (i = 0; i < nodes.length; i++) {
      k = nodes[i].getAttribute('data-i18n');
      if (dict[k]) nodes[i].textContent = t(k);
    }

    nodes = global.document.querySelectorAll('[data-i18n-ph]');
    for (i = 0; i < nodes.length; i++) {
      k = nodes[i].getAttribute('data-i18n-ph');
      if (dict[k]) nodes[i].setAttribute('placeholder', t(k));
    }

    nodes = global.document.querySelectorAll('[data-i18n-aria]');
    for (i = 0; i < nodes.length; i++) {
      k = nodes[i].getAttribute('data-i18n-aria');
      if (dict[k]) nodes[i].setAttribute('aria-label', t(k));
    }

    var htmlLang = lang === 'zh' ? 'zh-CN' : (lang === 'es' ? 'es' : 'en');
    global.document.documentElement.setAttribute('lang', htmlLang);

    /* 顶部按钮显示当前与切换提示：EN / 中文 / ES 循环 */
    var btn = global.document.getElementById('langBtn');
    if (btn) {
      if (lang === 'en') btn.textContent = 'ES';
      else if (lang === 'es') btn.textContent = '中文';
      else btn.textContent = 'EN';
      btn.setAttribute('title', 'Switch language: English / Español / 中文');
    }
  }

  /* 切换语言：en -> es -> zh -> en 循环 */
  function toggle() {
    if (lang === 'en') lang = 'es';
    else if (lang === 'es') lang = 'zh';
    else lang = 'en';

    writeStored(lang);
    apply();
    return lang;
  }

  function setLang(newLang) {
    if (newLang === 'zh' || newLang === 'en' || newLang === 'es') {
      lang = newLang;
      writeStored(lang);
      apply();
    }
    return lang;
  }

  function init() {
    lang = readStored();
    apply();
    return lang;
  }

  ELVCAT.I18n = {
    init: init,
    apply: apply,
    toggle: toggle,
    setLang: setLang,
    current: function () { return lang; },
    key: key,
    t: t,
    pick: pick,
    other: other,
    dict: dict
  };

})(window);
