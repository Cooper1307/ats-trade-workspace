/**
 * 独立扩展页主逻辑：授权目录 → 从商品页 tab 取数据 → 勾选 → 下载。
 */
import { saveRootHandle, getRootHandle, checkPermission, requestPermission } from './store.js';
import { writeBatch } from './writer.js';

const $ = id => document.getElementById(id);
let rootHandle = null;
let item = null;
let productTabId = null;

function setStatus(text, warn) {
  const el = $('log');
  el.textContent = text;
  el.className = warn ? 'bar warn' : 'bar muted';
}

async function refreshDirStatus() {
  rootHandle = await getRootHandle();
  const p = await checkPermission(rootHandle);
  $('dir-status').textContent = p === 'granted' ? '已授权' : rootHandle ? '需重新授权' : '未授权';
  $('btn-download').disabled = !(p === 'granted' && item?.images?.length);
}

$('btn-pick').addEventListener('click', async () => {
  try {
    const handle = await window.showDirectoryPicker({ id: 'ats-root', mode: 'readwrite' });
    const perm = await requestPermission(handle);
    if (perm !== 'granted') { setStatus('目录授权未完成', true); return; }
    await saveRootHandle(handle);
    rootHandle = handle;
    $('dir-status').textContent = '已授权';
    setStatus('目录已授权，等你打开商品页');
    await refreshDirStatus();
  } catch (e) {
    if (e.name !== 'AbortError') setStatus('授权失败：' + e.message, true);
  }
});

async function loadItem() {
  const all = await chrome.tabs.query({ url: ['https://item.taobao.com/*', 'https://detail.tmall.com/*'] });
  const me = await chrome.tabs.getCurrent().catch(() => null);
  const candidates = all.filter(t => t.id !== me?.id);
  if (!candidates.length) {
    $('item-info').innerHTML = '<strong>未检测到商品页</strong><br><span class="muted">请先在 Chrome/Edge 里打开淘宝或天猫商品页（地址栏含 item.taobao.com 或 detail.tmall.com），等主图出来后，再回到本页点下面的按钮刷新。</span><br><button id="btn-retry">刷新检测</button>';
    $('btn-retry').addEventListener('click', loadItem);
    return;
  }
  const target = candidates[0];
  productTabId = target.id;
  let res;
  try {
    res = await chrome.tabs.sendMessage(target.id, { __ats: 1, type: 'PING' });
  } catch (e) {
    $('item-info').innerHTML = `<strong>找到商品页但无法读取</strong><br><span class="muted">tab: ${escapeHtml(target.url.slice(0, 80))}<br>错误：${escapeHtml(e.message)}<br><strong>最可能原因：你刚重装/重载了插件，旧页面没注入新脚本。</strong><br>请切到商品页按 F5 刷新，等主图出来后回来点刷新检测。</span><br><button id="btn-retry">刷新检测</button>`;
    $('btn-retry').addEventListener('click', loadItem);
    return;
  }
  item = res?.payload;
  if (!item || !item.itemId) {
    $('item-info').innerHTML = `<strong>商品页数据尚未就绪</strong><br><span class="muted">已连接 tab ${escapeHtml(target.url.slice(0, 80))}，但页面数据还没读到。请确认：①已登录淘宝 ②主图已显示 ③刷新页面后等 2 秒再回来点刷新。</span><br><button id="btn-retry">刷新检测</button>`;
    $('btn-retry').addEventListener('click', loadItem);
    return;
  }
  $('item-info').innerHTML = `<strong>${escapeHtml(item.title || '无标题')}</strong><br>
    <span class="muted">商品ID ${escapeHtml(item.itemId)} · 店铺 ${escapeHtml(item.shopName || item.sellerNick || '未知')} · 主图 ${item.images.length} 张</span>`;
  $('short-name').value = item.itemId.slice(-6);
  const ul = $('img-list');
  ul.innerHTML = '';
  item.images.forEach((u, i) => {
    const li = document.createElement('li');
    const cb = document.createElement('input');
    cb.type = 'checkbox'; cb.checked = true; cb.value = String(i);
    const label = document.createElement('span');
    label.textContent = ` 主图${String(i + 1).padStart(2, '0')} · ${u.split('/').pop().slice(0, 24)}`;
    li.append(cb, label); ul.append(li);
  });
  $('img-count').textContent = `共 ${item.images.length} 张`;
  await refreshDirStatus();
}

function escapeHtml(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

$('btn-download').addEventListener('click', async () => {
  const selected = [];
  document.querySelectorAll('#img-list input:checked').forEach(cb => {
    selected.push({ role: 'main', url: item.images[Number(cb.value)] });
  });
  if (!selected.length) { setStatus('没勾选任何图片', true); return; }
  $('btn-download').disabled = true;
  try {
    item.shortName = $('short-name').value.trim();
    const result = await writeBatch(rootHandle, item, selected, p => {
      if (p.phase === 'fetch') setStatus(`下载中 ${p.current}/${p.total} …`);
    });
    setStatus(`完成：批次 ${result.batchName}，成功 ${result.files} 件，跳过 ${result.skipped} 件${result.stoppedEarly ? '；已因风控停止：' + result.stopReason : ''}`, result.stoppedEarly);
  } catch (e) {
    setStatus('失败：' + e.message, true);
  } finally {
    $('btn-download').disabled = false;
  }
});

refreshDirStatus();
loadItem();
