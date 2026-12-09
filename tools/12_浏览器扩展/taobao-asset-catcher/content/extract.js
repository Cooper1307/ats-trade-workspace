/**
 * ATS 淘宝素材抓取 · 隔离世界 content script（经典脚本）
 * 收主世界桥数据；DOM 兜底；收到 PING 同步回传（sendResponse）。
 */
(() => {
  let itemData = null;

  const fallback = () => {
    try {
      return window.ATS_FIELDS?.domFallback?.(document) || null;
    } catch { return null; }
  };

  // 接收主世界桥的 ITEM（可能在 content script 注入前就发出，故首屏主动 PING 补一次）
  window.addEventListener('message', e => {
    if (e.source !== window || !e.data || e.data.__ats !== 1) return;
    if (e.data.type === 'ITEM') itemData = e.data.payload;
    if (e.data.type === 'ITEM_EMPTY' && !itemData) itemData = fallback();
  });

  // 首屏主动触发主世界桥重发（桥在 document_start 执行，此时可能已发过一次但我们没收到）
  window.postMessage({ __atsReq: 1, type: 'PING' }, '*');

  chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (!msg || msg.__ats === 1 && msg.type === 'PING') {
      // 桥还没就绪时再 PING 一次，本次先用现有数据/兜底回
      window.postMessage({ __atsReq: 1, type: 'PING' }, '*');
      const data = itemData || fallback();
      sendResponse({ ok: !!data, payload: data });
      return; // 同步回传，不 return true
    }
  });
})();
