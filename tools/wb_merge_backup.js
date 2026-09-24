#!/usr/bin/env node
/**
 * wb_merge_backup.js — 合并两份「ATS 外贸工作台」备份 JSON
 *
 * 用途：工作台数据存在浏览器 localStorage 里，不同浏览器 / 不同打开方式（file:// 双击
 *      与 http://127.0.0.1:8899 本地服务）各有一份互不相通的数据。用本工具把两份合起来，
 *      再用工作台「导入」一次性载入，避免"选一份丢一份"。
 *
 * 用法：
 *   node tools/wb_merge_backup.js <A.json> <B.json> [-o 输出.json]
 *
 * 规则：
 *   - 以 A 为基底：设置 / 主题 / 汇率 / 手动基准等标量字段优先取 A，A 缺的用 B 补
 *   - 数组字段按 id 合并去重；同 id 冲突时取"字段更全"的那条
 *   - todos 额外按「标题 + 截止日」去重（同一条任务在不同入口可能有不同 id）
 *   - checkitems / cities / templates / markets / links / customers / inquiries 同样按 id 合并
 *   - 输出为工作台可直接「导入」的完整状态 JSON
 *
 * 退出码：0 = 成功；1 = 参数或解析错误
 */
const fs = require('fs');
const path = require('path');

const argv = process.argv.slice(2);
const pos = argv.filter(a => !a.startsWith('-'));
const outIdx = argv.indexOf('-o');
if (pos.length < 2) {
  console.log('用法: node tools/wb_merge_backup.js <A.json> <B.json> [-o 输出.json]');
  process.exit(1);
}
const [fileA, fileB] = pos;
const outFile = outIdx >= 0 && argv[outIdx + 1]
  ? argv[outIdx + 1]
  : path.join(path.dirname(fileA), path.basename(fileA).replace(/\.json$/i, '') + '_合并_' + new Date().toISOString().slice(0, 10).replace(/-/g, '') + '.json');

function load(p) {
  try { return JSON.parse(fs.readFileSync(p, 'utf8')); }
  catch (e) { console.log('!! 读取/解析失败：' + p + ' → ' + e.message); process.exit(1); }
}
const A = load(fileA), B = load(fileB);

const size = o => Object.keys(o || {}).length;
function richer(x, y) { return size(x) >= size(y) ? x : y; }

const ARRAYS = ['cities', 'templates', 'markets', 'links', 'checklist', 'customers', 'inquiries', 'todos', 'fxHistory'];
const report = [];
const out = Object.assign({}, B, A);   // 标量/对象字段：A 优先，B 补缺

ARRAYS.forEach(key => {
  const a = Array.isArray(A[key]) ? A[key] : [];
  const b = Array.isArray(B[key]) ? B[key] : [];
  const map = new Map();
  const seenAlt = new Set();
  let addedB = 0, conflict = 0;

  const keyOf = it => {
    if (it && it.id) return 'id:' + it.id;
    if (key === 'todos') return 'td:' + String(it.title || '') + '|' + String(it.due || '');
    if (key === 'checklist') return 'ck:' + String(it.text || '');
    return 'raw:' + JSON.stringify(it);
  };

  a.forEach(it => map.set(keyOf(it), it));
  // todos 用「标题+截止」做副判据，避免同任务重复
  if (key === 'todos') a.forEach(it => seenAlt.add(String(it.title || '') + '|' + String(it.due || '')));

  b.forEach(it => {
    let k = keyOf(it);
    if (key === 'todos') {
      const alt = String(it.title || '') + '|' + String(it.due || '');
      if (seenAlt.has(alt)) return;          // 已存在同标题同日期 → 跳过
      seenAlt.add(alt);
    }
    if (map.has(k)) { map.set(k, richer(map.get(k), it)); conflict++; return; }
    map.set(k, it); addedB++;
  });

  out[key] = Array.from(map.values());
  report.push({ key, A: a.length, B: b.length, 合并后: out[key].length, B新增: addedB, 同id合并: conflict });
});

// 确保关键字段存在
if (!out.ver) out.ver = A.ver || B.ver || 1;
out.settings = Object.assign({}, B.settings || {}, A.settings || {});
if (!out.rates) out.rates = A.rates || B.rates || { quotes: {}, src: '', updated: '', offline: true };

fs.writeFileSync(outFile, JSON.stringify(out, null, 2), 'utf8');

console.log('A（基底）: ' + fileA);
console.log('B（补充）: ' + fileB);
console.log('\n字段合并情况：');
console.log('  ' + '字段'.padEnd(12) + 'A'.padStart(6) + 'B'.padStart(6) + '合并后'.padStart(8) + 'B新增'.padStart(7) + '同id合并'.padStart(9));
report.forEach(r => {
  console.log('  ' + r.key.padEnd(12) + String(r.A).padStart(6) + String(r.B).padStart(6) + String(r.合并后).padStart(8) + String(r.B新增).padStart(7) + String(r.同id合并).padStart(9));
});
console.log('\n输出：' + outFile);
console.log('（把该文件用工作台右上角「导入」载入即可）');
