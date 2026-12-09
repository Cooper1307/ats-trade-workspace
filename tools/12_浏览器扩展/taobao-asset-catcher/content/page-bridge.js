/**
 * ATS 淘宝素材抓取 · 主世界桥
 * 注入到页面 MAIN world，读取 __ICE_APP_CONTEXT__，把筛过的小字段 postMessage 给隔离世界。
 * 不修改页面数据，不执行任何绕过风控的逻辑。
 *
 * 2026-12-04 实测快照结构：
 *   res.item.{itemId,title,images[],videos[]} · res.seller.{sellerNick,shopName,sellerId}
 *   res.skuBase.skus[] · res.descUrl（部分页面）
 */
(() => {
  const send = (type, payload) => window.postMessage({ __ats: 1, type, payload }, '*');

  function walk(root, visit, depth = 0) {
    if (!root || typeof root !== 'object' || depth > 8) return;
    visit(root);
    for (const k of Object.keys(root)) walk(root[k], visit, depth + 1);
  }

  function findItem(root) {
    let best = null;
    walk(root, o => {
      if (o && typeof o === 'object' && Array.isArray(o.images) &&
          typeof o.title === 'string' && (o.itemId || o.itemNumId)) {
        if (!best || (o.images.length + o.title.length) > (best.images.length + best.title.length)) best = o;
      }
    });
    return best;
  }

  function findSeller(root) {
    let best = null;
    walk(root, o => {
      if (o && typeof o === 'object' && !Array.isArray(o) &&
          (o.sellerNick || o.shopName || o.sellerId)) {
        if (!best || Object.keys(o).length > Object.keys(best).length) best = o;
      }
    });
    return best;
  }

  function findSkuBase(root) {
    let best = null;
    walk(root, o => {
      if (o && typeof o === 'object' && Array.isArray(o.skus) && o.skus[0]?.skuId && !best) best = o;
    });
    return best;
  }

  function findDescUrl(root) {
    let found = null;
    walk(root, o => {
      if (!found && o && typeof o === 'object' && typeof o.descUrl === 'string' && o.descUrl) found = o.descUrl;
    });
    return found || '';
  }

  function readICE() {
    const ctx = window.__ICE_APP_CONTEXT__;
    if (!ctx) return null;
    const item = findItem(ctx);
    if (!item) return null;
    const seller = findSeller(ctx) || {};
    const skuBase = findSkuBase(ctx) || {};
    return {
      itemId: String(item.itemId || item.itemNumId || ''),
      title: String(item.title || ''),
      priceText: String(item.priceText || item.price || item.reservePrice || ''),
      sellerNick: String(seller.sellerNick || ''),
      shopName: String(seller.shopName || ''),
      sellerId: String(seller.sellerId || ''),
      images: (Array.isArray(item.images) ? item.images : []).filter(u => typeof u === 'string' && /^https?:/.test(u)),
      sku: (Array.isArray(skuBase.skus) ? skuBase.skus : []).map(s => ({
        skuId: String(s.skuId || ''), propPath: String(s.propPath || ''),
        priceText: String(s.priceText || s.price || '')
      })),
      videos: (Array.isArray(item.videos) ? item.videos : []).map(v => ({
        url: String(v.url || ''), videoId: String(v.videoId || ''),
        thumbnail: String(v.videoThumbnailURL || '')
      })).filter(v => v.url),
      descUrl: findDescUrl(ctx),
      pageUrl: location.href
    };
  }

  let lastSentItemId = null;
  function tryRead() {
    const data = readICE();
    if (data && data.itemId && data.itemId !== lastSentItemId) {
      lastSentItemId = data.itemId;
      send('ITEM', data);
      return true;
    }
    return false;
  }

  // 三重触发：DOM mutation + 定时轮询（ICE 赋值不产生 DOM 变化时兜底）+ PING
  const obs = new MutationObserver(() => tryRead());
  obs.observe(document.documentElement || document, { childList: true, subtree: true });
  let ticks = 0;
  const timer = setInterval(() => {
    if (tryRead() || ++ticks > 60) { clearInterval(timer); obs.disconnect(); }
  }, 500); // 最长 30 秒

  window.addEventListener('message', e => {
    if (e.source !== window || !e.data || e.data.__atsReq !== 1 || e.data.type !== 'PING') return;
    if (!tryRead()) send('ITEM_EMPTY', { pageUrl: location.href, reason: !window.__ICE_APP_CONTEXT__ ? 'NO_ICE' : 'ICE_NO_ITEM' });
  });
})();
