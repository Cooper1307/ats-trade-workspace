/**
 * ATS 淘宝素材抓取 · background service worker
 * 串行 fetch（扩展 host 权限跨域）；命中风控即停；不绕验证码。
 */

const STOP_WORDS = ['punish', '_____tmd_____', 'captcha', '验证码', 'FAIL_SYS_TOKEN', 'RGV587'];

async function fetchOne(url) {
  const res = await fetch(url, { credentials: 'include', cache: 'no-store' });
  const type = (res.headers.get('content-type') || '').toLowerCase();
  // 页面返回 HTML 通常是风控/登录失效信号，不把 HTML 当图片落盘
  if (type.includes('text/html')) {
    throw Object.assign(new Error('返回 HTML，可能未登录或命中风控'), { riskControl: true });
  }
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const buf = await res.arrayBuffer();
  if (buf.byteLength < 100) throw new Error('响应过小，疑似占位图');
  // 用字节数组返回（ArrayBuffer 结构化克隆后 UI 侧可重新构造 Uint8Array）
  return { ok: true, bytes: Array.from(new Uint8Array(buf)), contentType: type };
}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg?.type === 'FETCH_ONE' && typeof msg.url === 'string') {
    fetchOne(msg.url)
      .then(r => sendResponse(r))
      .catch(err => sendResponse({ ok: false, error: String(err.message || err), riskControl: !!err.riskControl }));
    return true;
  }
  if (msg?.type === 'ATS_PING') sendResponse({ ok: true, pong: true });
});

// 扩展图标点击 → 打开独立页（popup 会被原生选目录框抢焦点）
chrome.action.onClicked.addListener(() => {
  chrome.tabs.create({ url: chrome.runtime.getURL('ui/index.html') });
});
