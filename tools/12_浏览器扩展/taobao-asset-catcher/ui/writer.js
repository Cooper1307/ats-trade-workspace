/**
 * File System Access 写盘：批次/文件重名追加序号，写前 exists 检查，绝不 truncate。
 */
import { trueFormat, extFor } from './manifest.js';

function sanitize(raw) {
  return String(raw || '')
    .replace(/[\s　]+/g, '_')
    .replace(/[（）()【】\[\]{}《》：:，,；;／\/\\|#%&+!?，。、；：'"~`*<>]/g, '')
    .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu, '')
    .replace(/_+/g, '_')
    .replace(/^_+|_+$/g, '')
    .slice(0, 40) || 'item';
}

function today() {
  const d = new Date();
  return `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, '0')}${String(d.getDate()).padStart(2, '0')}`;
}

async function hasEntry(dir, name) {
  try { await dir.getDirectoryHandle(name); return true; } catch {}
  try { await dir.getFileHandle(name); return true; } catch {}
  return false;
}

async function ensureUniqueDir(root, base) {
  let name = base, n = 2;
  while (await hasEntry(root, name)) name = `${base}__${n++}`;
  return { handle: await root.getDirectoryHandle(name, { create: true }), name };
}

async function writeFile(dir, name, blob) {
  let fn = name, n = 2;
  while (await hasEntry(dir, fn)) {
    const dot = name.lastIndexOf('.');
    fn = dot > 0 ? `${name.slice(0, dot)}_${n++}${name.slice(dot)}` : `${name}_${n++}`;
  }
  const fh = await dir.getFileHandle(fn, { create: true });
  const w = await fh.createWritable();
  await w.write(blob);
  await w.close();
  return fn;
}

async function sha256(bytes) {
  const digest = await crypto.subtle.digest('SHA-256', bytes);
  return Array.from(new Uint8Array(digest)).map(b => b.toString(16).padStart(2, '0')).join('');
}

/** 主入口：rootHandle = 用户选中的「待处理素材」目录 handle */
export async function writeBatch(rootHandle, item, selected, onProgress) {
  const date = today();
  const shortName = sanitize(item.shortName || item.itemId || 'item');
  const base = `${date}_淘宝_${shortName}`;
  const { handle: batch, name: batchName } = await ensureUniqueDir(rootHandle, base);

  const dirs = {};
  for (const [key, folder] of Object.entries({
    main: '01_主图', detail: '02_详情图', video: '03_视频', info: '04_信息'
  })) {
    dirs[key] = await batch.getDirectoryHandle(folder, { create: true });
  }

  const files = [];
  const skipped = [];
  let requests = 0, captchaHit = false, stoppedEarly = false, stopReason = '';

  for (const entry of selected) {
    if (stoppedEarly) { skipped.push({ origin_url: entry.url, reason: 'STOPPED_BY_RISK_CONTROL' }); continue; }
    onProgress?.({ phase: 'fetch', current: requests + 1, total: selected.length });
    await new Promise(r => setTimeout(r, 400 + Math.floor(Math.random() * 500)));
    requests++;
    const res = await chrome.runtime.sendMessage({ type: 'FETCH_ONE', url: entry.url });
    if (!res?.ok) {
      if (res?.riskControl) { stoppedEarly = true; captchaHit = true; stopReason = res.error; }
      skipped.push({ origin_url: entry.url, reason: res?.error || 'FETCH_FAILED' });
      continue;
    }
    const bytes = new Uint8Array(res.bytes);
    const magic = trueFormat(bytes);
    if (magic === '?') { skipped.push({ origin_url: entry.url, reason: 'UNKNOWN_FORMAT' }); continue; }
    const ext = extFor(magic);
    const prefix = entry.role === 'main' ? '主图' : entry.role === 'detail' ? '详情图' : '视频';
    const seq = String(files.filter(f => f.role === entry.role).length + 1).padStart(2, '0');
    const filename = `${prefix}${seq}_${date}.${ext}`;
    const dir = dirs[entry.role] || dirs.main;
    const saved = await writeFile(dir, filename, new Blob([bytes]));
    files.push({
      path: `${entry.role === 'main' ? '01_主图' : entry.role === 'detail' ? '02_详情图' : '03_视频'}/${saved}`,
      role: entry.role, seq: Number(seq), origin_url: entry.url,
      true_format: magic, saved_format: ext, converted: false,
      bytes: bytes.length, sha256: await sha256(bytes.buffer),
      width: null, height: null, has_exif: false
    });
  }

  const { buildManifest, buildLedger, buildIndex } = await import('./manifest.js');
  const capturedAt = new Date().toISOString();
  const manifest = buildManifest({
    batch_dir: batchName, captured_at: capturedAt, item, files, skipped,
    ethics: { requests, max_concurrency: 1, throttle_ms: '400-900', captcha_hit: captchaHit, stopped_early: stoppedEarly, stop_reason: stopReason }
  });
  await writeFile(batch, 'manifest.json', new Blob([JSON.stringify(manifest, null, 2)], { type: 'application/json' }));
  await writeFile(batch, `台账_${date}.csv`, new Blob(['﻿' + buildLedger(manifest)], { type: 'text/csv' }));
  await writeFile(batch, '00_索引.md', new Blob([buildIndex(manifest)], { type: 'text/markdown' }));
  await writeFile(dirs.info, `商品_${item.itemId || 'unknown'}_信息_${date}.json`, new Blob([JSON.stringify(item, null, 2)], { type: 'application/json' }));

  onProgress?.({ phase: 'done', total: files.length, skipped: skipped.length, stoppedEarly, stopReason });
  return { batchName, files: files.length, skipped: skipped.length, stoppedEarly, stopReason };
}
