/**
 * ATS 淘宝素材抓取 · 字段定义（唯一改版修点）
 * 经典脚本，挂到 window.ATS_FIELDS 供 extract.js 使用（content script 不支持 ES module）。
 * DOM 兜底选择器：只用 [class*="前缀--"] 多候选，不用完整 hash class。
 */
(() => {
  const SELECTORS = {
    title: ['[class*="mainTitle--"]', 'h1[class*="title--"]', '#J_Title h3'],
    price: ['[class*="price--"] [class*="text--"]', '[class*="priceInt--"]'],
    shop: ['[class*="shopName--"]', '[class*="slogo--"] a'],
    mainImage: ['[class*="mainImage--"] img', '#J_ImgBooth', '[class*="picGallery--"] img']
  };

  function firstText(doc, selectors) {
    for (const sel of selectors) {
      const el = doc.querySelector(sel);
      if (el?.textContent?.trim()) return el.textContent.trim();
    }
    return '';
  }

  function firstImageUrls(doc, selectors) {
    const out = [];
    for (const sel of selectors) {
      for (const img of doc.querySelectorAll(sel)) {
        const u = img.getAttribute('src') || img.getAttribute('data-src') || '';
        if (/^https?:/.test(u) && !out.includes(u)) out.push(u);
      }
      if (out.length) break;
    }
    return out;
  }

  function domFallback(doc) {
    return {
      itemId: new URLSearchParams(location.search).get('id') || '',
      title: firstText(doc, SELECTORS.title),
      priceText: firstText(doc, SELECTORS.price),
      shopName: firstText(doc, SELECTORS.shop),
      images: firstImageUrls(doc, SELECTORS.mainImage),
      sellerNick: '', sellerId: '', sku: [], videos: [], descUrl: '',
      pageUrl: location.href
    };
  }

  window.ATS_FIELDS = { SELECTORS, firstText, firstImageUrls, domFallback };
})();
