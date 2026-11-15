#!/usr/bin/env node
/**
 * wb_audit.js — ATS 外贸工作台静态审校工具（同时支持「单文件」与「拆分多文件」两种形态）
 *
 * 用法：
 *   node tools/wb_audit.js "07_工作台"                                   # 目录或 index.html 均可
 *   node tools/wb_audit.js "07_工作台/index.html" --full                 # 显示全部可疑项
 *   node tools/wb_audit.js "07_工作台" --baseline "07_工作台/index.html.bak-20260922"
 *                                                                        # 与旧版文件对比（函数/处理函数/CSS 类丢失检查）
 *   node tools/wb_audit.js "07_工作台" --baseline-git "HEAD~1:07_工作台/index.html"
 *                                                                        # 从 git 历史取基线（需该版本已入库）
 *   node tools/wb_audit.js "07_工作台" --baseline "07_工作台/index.html.bak-20260922" ^
 *          --write-baseline "07_工作台/wb_baseline_20260922.json"
 *                                                                        # 从基线 HTML 生成随 Git 入库的契约快照
 *   node tools/wb_audit.js "07_工作台"                                   # 自动回退到同目录 wb_baseline_20260922.json
 *
 * H 段基线优先级：--baseline / --baseline-git 指定的 HTML → 同目录契约快照 → 都没有则 P() 硬失败（禁止静默跳过）。
 * 检查项：
 *   A 语法      —— 每个 JS 单元单独做语法解析
 *   B 接线      —— data-act/chg/inp 是否都有处理函数；页签是否都有渲染函数
 *   C 元素      —— 静态 id 重复；$('#x') 引用但找不到对应 id
 *   D 转义      —— 疑似未转义的用户数据拼接（启发式，需人工复核）
 *   E 死代码    —— 定义但从未被引用的函数
 *   F 内容审校  —— 开发信英文（单句词数/AI 腔）、市场情报来源标注、客户种子联系方式、离线汇率核对日期
 *   G 资源完整性—— index.html 引用的本地 css/js 是否存在、是否有重复/缺失
 *   H 基线对比  —— 与 --baseline 指定旧版对比，列出丢失/新增的函数与处理函数
 *
 * 退出码：0 = 无阻断问题；1 = 有需要处理的问题
 */
const fs = require('fs');
const path = require('path');
const os = require('os');
const { execFileSync } = require('child_process');

const argv = process.argv.slice(2);
const target = argv.find(a => !a.startsWith('--'));
const baselineArg = argv.includes('--baseline') ? argv[argv.indexOf('--baseline') + 1] : null;
// --baseline-git <rev>:<path>：从 git 历史取基线（换机器、没有 .bak 文件时用，例 HEAD~1:07_工作台/index.html）
const baselineGit = argv.includes('--baseline-git') ? argv[argv.indexOf('--baseline-git') + 1] : null;
const writeBaseline = argv.includes('--write-baseline') ? argv[argv.indexOf('--write-baseline') + 1] : null;
const baselineJsonArg = argv.includes('--baseline-json') ? argv[argv.indexOf('--baseline-json') + 1] : null;
const full = argv.includes('--full');
if (!target) { console.log('用法: node tools/wb_audit.js <工作台目录|index.html> [--full] [--baseline 旧版文件]'); process.exit(2); }

/* ---------- 定位 index.html 与资源 ---------- */
let htmlPath = target;
if (fs.existsSync(target) && fs.statSync(target).isDirectory()) htmlPath = path.join(target, 'index.html');
if (!fs.existsSync(htmlPath)) { console.log('找不到文件: ' + htmlPath); process.exit(2); }
const baseDir = path.dirname(htmlPath);
const html = fs.readFileSync(htmlPath, 'utf8');

const localJs = [...html.matchAll(/<script[^>]*\bsrc="([^"]+)"[^>]*>/g)].map(m => m[1]).filter(s => !/^https?:/i.test(s));
const localCss = [...html.matchAll(/<link[^>]*\bhref="([^"]+)"[^>]*>/g)].map(m => m[1]).filter(s => !/^https?:/i.test(s));
const isSplit = localJs.length > 0;

let problems = 0;
const P = s => { console.log(s); problems++; };
const OK = s => console.log('  [OK] ' + s);
const WARN = s => console.log('  [!]  ' + s);
const lineOf = (hay, needle) => hay.slice(0, hay.indexOf(needle)).split('\n').length;

console.log('审校对象: ' + htmlPath);
console.log('形态: ' + (isSplit ? ('拆分多文件（外链 JS ' + localJs.length + ' 个 / CSS ' + localCss.length + ' 个）') : '单文件内联'));

/* ---------- 组装 JS 单元 ---------- */
const units = [];   // {name, code}
if (isSplit) {
  localJs.forEach(rel => {
    const p = path.join(baseDir, rel);
    if (!fs.existsSync(p)) { P('  引用的脚本不存在: ' + rel); return; }
    units.push({ name: rel, code: fs.readFileSync(p, 'utf8') });
  });
  const inline = [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)];
  inline.forEach((m, i) => { if (m[1].trim()) units.push({ name: 'index.html#inline' + (i + 1), code: m[1] }); });
} else {
  [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)].forEach((m, i) => units.push({ name: 'script#' + (i + 1), code: m[1] }));
}
const jsAll = units.map(u => u.code).join('\n;\n');
const cssAll = isSplit ? localCss.map(rel => { const p = path.join(baseDir, rel); return fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : ''; }).join('\n') : (html.match(/<style>([\s\S]*?)<\/style>/) || [, ''])[1];

/* ---------- A 语法 ---------- */
console.log('\n=== A 语法检查 ===');
units.forEach(u => {
  try { new Function(u.code); console.log('  ' + u.name + '  OK (' + u.code.split('\n').length + ' 行)'); }
  catch (e) { P('  ' + u.name + ' 语法错误: ' + e.message); }
});

/* ---------- B 事件接线 ---------- */
console.log('\n=== B 事件接线 ===');
const defs = new Set([...jsAll.matchAll(/ACTIONS\['([^']+)'\]\s*=/g)].map(m => m[1]));
const used = new Set([...jsAll.matchAll(/data-(?:act|chg|inp)="([^"]+)"/g)].map(m => m[1]));
[...jsAll.matchAll(/ACTIONS\['([^']+)'\]\(/g)].forEach(m => used.add(m[1]));
const missH = [...used].filter(u => !defs.has(u));
if (missH.length) P('  未定义的处理函数: ' + missH.join(', ')); else OK('处理函数 ' + defs.size + ' 个，全部有定义');
const renders = new Set([...jsAll.matchAll(/RENDER\.([a-zA-Z]+)\s*=/g)].map(m => m[1]));
const tabs = [...html.matchAll(/data-tab="([^"]+)"/g)].map(m => m[1]);
const missT = tabs.filter(t => !renders.has(t));
if (missT.length) P('  页签缺少渲染函数: ' + missT.join(', ')); else OK('页签 ' + tabs.length + ' 个，全部有渲染函数');

/* ---------- C 元素与 ID ---------- */
console.log('\n=== C 元素与 ID ===');
const idCount = {};
[...html.matchAll(/id="([^"]+)"/g)].forEach(m => { idCount[m[1]] = (idCount[m[1]] || 0) + 1; });
const dupIds = Object.keys(idCount).filter(k => idCount[k] > 1);
if (dupIds.length) P('  静态 HTML 中重复 id: ' + dupIds.join(', ')); else OK('静态 HTML 无重复 id');
const declared = new Set([...html.matchAll(/id="([^"]+)"/g)].map(m => m[1]));
[...jsAll.matchAll(/id="([^"]+)"/g)].forEach(m => declared.add(m[1]));           // JS 模板串里生成的 id
[...jsAll.matchAll(/\.id\s*=\s*['"]([^'"]+)['"]/g)].forEach(m => declared.add(m[1])); // el.id='xxx' 动态生成
const refs = new Set([...jsAll.matchAll(/\$\('#([A-Za-z0-9_-]+)'\)/g)].map(m => m[1]));
const missingIds = [...refs].filter(r => !declared.has(r));
if (missingIds.length) P('  $() 引用但找不到 id: ' + missingIds.join(', ')); else OK('$() 引用的 ' + refs.size + ' 个 id 全部存在');

/* ---------- D 转义启发式 ---------- */
console.log('\n=== D 转义检查（启发式，需人工确认） ===');
const risky = [];
const reConcat = /\+([a-zA-Z_$][\w$]*(?:\.[\w$]+)+)\+/g;
let mm;
while ((mm = reConcat.exec(jsAll))) {
  const before = jsAll.slice(Math.max(0, mm.index - 40), mm.index);
  if (/esc\(\s*$/.test(before)) continue;
  if (/^(S|SEED)\.(settings|rates)\./.test(mm[1])) continue;
  risky.push({ line: lineOf(jsAll, mm[0]), expr: mm[1] });
}
if (risky.length) {
  WARN('发现 ' + risky.length + ' 处直接拼接（多为数值/日期字段）:');
  (full ? risky : risky.slice(0, 12)).forEach(r => console.log('        + ' + r.expr + ' +'));
  if (!full && risky.length > 12) console.log('        ...（更多用 --full 查看）');
} else OK('未发现未转义的字段拼接');

/* ---------- E 死代码 ---------- */
console.log('\n=== E 死代码 ===');
const fns = [...new Set([...jsAll.matchAll(/function ([A-Za-z0-9_$]+)\s*\(/g)].map(m => m[1]))];
const dead = fns.filter(n => (jsAll.split(n).length - 1) <= 1);
if (dead.length) WARN('定义但未被引用的函数 ' + dead.length + ' 个: ' + dead.join(', '));
else OK('函数 ' + fns.length + ' 个，全部被引用');

/* ---------- G 资源完整性 ---------- */
console.log('\n=== G 资源完整性 ===');
const dupScript = localJs.filter((s, i) => localJs.indexOf(s) !== i);
if (dupScript.length) P('  重复引用脚本: ' + [...new Set(dupScript)].join(', ')); else OK('外链脚本无重复');
localCss.forEach(rel => { const p = path.join(baseDir, rel); if (!fs.existsSync(p)) P('  引用的样式不存在: ' + rel); });
if (localCss.length) OK('外链样式 ' + localCss.length + ' 个均存在');
const pageCssClass = new Set([...html.matchAll(/class="([^"]+)"/g)].flatMap(m => m[1].split(/\s+/)));
const jsCssClass = new Set([...jsAll.matchAll(/class="([^"]+)"/g)].flatMap(m => m[1].split(/\s+/)));
const definedCss = new Set([...cssAll.matchAll(/\.([a-zA-Z][\w-]*)/g)].map(m => m[1]));
const usedCss = [...new Set([...pageCssClass, ...jsCssClass])].filter(c => c
  && !/^(hidden|grow|row|col|nb|top|rt|num|xs|sm|muted|scrollx)$/.test(c)
  && !/^fa[srb]?(-|$)/.test(c));                      // FontAwesome 图标类由 CDN 提供
const noStyle = usedCss.filter(c => !definedCss.has(c) && !/^(grid|flex|btn|card)/.test(c));
if (noStyle.length) WARN('使用但样式表未定义样式的类 ' + noStyle.length + ' 个: ' + noStyle.join(', '));
else OK('页面用到的自定义类均在样式表中有定义');

/* ---------- F 内容审校 ---------- */
console.log('\n=== F 内容审校 ===');
let SEED = null;
try {
  const start = jsAll.indexOf('const SEED = {');
  const end = jsAll.indexOf('\n};', start);
  if (start < 0) throw new Error('未找到 const SEED = {');
  SEED = eval('(' + jsAll.slice(start + 'const SEED = '.length, end + 2).trim() + ')');
} catch (e) {
  if (jsAll.indexOf('const SEED = {') < 0) WARN('  未找到 SEED 数据块 —— 本页不含工作台种子数据，F 项跳过（正常）');
  else P('  SEED 数据无法解析: ' + e.message);
}

if (SEED) {
  const banned = ['delve', 'leverage', 'robust', 'seamless', 'cutting-edge', 'game-chang', 'unlock',
    'in order to', 'please be advised', 'kindly note', 'at an early date', 'hope this email finds you well',
    'elevate', 'empower', 'streamline', 'comprehensive solution', 'look no further'];
  const longSent = [], bannedHit = [], longSubject = [];
  (SEED.templates || []).forEach(t => {
    const text = (t.subject + '. ' + t.body).replace(/\{[A-Za-z0-9_]+\}/g, 'X');
    text.split(/[.!?]\s|\n/).forEach(s => {
      const w = s.trim().split(/\s+/).filter(Boolean).length;
      if (w > 25) longSent.push(t.id + ' «' + s.trim().slice(0, 46) + '…» ' + w + ' 词');
    });
    const low = text.toLowerCase();
    banned.forEach(b => { if (low.indexOf(b) >= 0) bannedHit.push(t.id + ' 含「' + b + '」'); });
    if (t.subject.length > 90) longSubject.push(t.id + ' 主题 ' + t.subject.length + ' 字符');
  });
  console.log('  模板 ' + (SEED.templates || []).length + ' 个');
  if (longSent.length) P('  单句超 25 词 ' + longSent.length + ' 处:');
  else OK('  单句词数全部 ≤25');
  longSent.slice(0, 8).forEach(s => console.log('        ' + s));
  if (bannedHit.length) P('  命中 AI 腔/啰嗦词 ' + bannedHit.length + ' 处:');
  else OK('  无 AI 腔词表命中');
  bannedHit.forEach(s => console.log('        ' + s));
  if (longSubject.length) WARN('  主题行偏长: ' + longSubject.join('; '));

  const noSource = []; let todoN = 0, genericN = 0, hotN = 0;
  (SEED.markets || []).forEach(m => (m.hot || []).forEach(h => {
    hotN++;
    if (h.indexOf('——') < 0 && h.indexOf('[通用参考]') < 0 && h.indexOf('[待核]') < 0) noSource.push(m.country + ': ' + h.slice(0, 40));
    if (h.indexOf('[待核]') >= 0) todoN++;
    if (h.indexOf('[通用参考]') >= 0) genericN++;
  }));
  console.log('  市场卡 ' + (SEED.markets || []).length + ' 国 · 热卖条目 ' + hotN + ' 条（[待核] ' + todoN + ' · [通用参考] ' + genericN + '）');
  if (noSource.length) WARN('  无来源/无标记的热卖条目 ' + noSource.length + ' 条（建议补标记）:');
  else OK('  热卖条目均有来源或 [通用参考]/[待核] 标记');
  noSource.slice(0, 6).forEach(s => console.log('        ' + s));

  const leak = (SEED.seedCustomers || []).filter(c => c.email || c.whatsapp || c.wechat || /\d{6,}/.test(c.note || ''));
  if (leak.length) P('  客户种子含疑似联系方式: ' + leak.map(c => c.company).join(', '));
  else OK('  客户种子（' + (SEED.seedCustomers || []).length + ' 条）未含联系方式/长数字');

  console.log('  离线汇率兜底核对日期: ' + (SEED.fxFallbackDate || '未标注'));
  if (!SEED.fxFallbackDate) P('  未标注兜底汇率核对日期');
  const usd = (SEED.fxFallback || {}).USD;
  console.log('  离线兜底 USD/CNY = ' + usd + (usd > 7 ? '  ← [!] 可疑：疑似过时值' : ''));
  if (usd > 7) P('  离线兜底美元汇率疑似过时（>7）');
}

/* ---------- F2 汇率主源门禁（2026-11-14 P1） ----------
 * 只加独立硬断言，不改 D/G 启发式告警，避免动态类名误报被升级为阻断。 */
console.log('\n=== F2 汇率主源门禁 ===');
{
  const fxSrc = units.filter(u => /fx\.js$/.test(u.name)).map(u => u.code).join('\n');
  const gate = (ok, msg) => { if (ok) OK(msg); else P('  ' + msg); };
  if (!fxSrc) P('  未找到 js/fx.js');
  else {
    gate(/const FX_LOCAL\s*=\s*'http:\/\/127\.0\.0\.1:8787\/fx\/latest'/.test(fxSrc),
      '主源指向本机 CFETS 代理 127.0.0.1:8787/fx/latest');
    const pLocal = fxSrc.indexOf('fetchJSON(FX_LOCAL');
    const pThird = fxSrc.indexOf('https://open.er-api.com');
    gate(pLocal >= 0 && pThird >= 0 && pLocal < pThird, '本机代理排在第三方源之前');
    gate(/\[降级备用·非官方\]/.test(fxSrc), '第三方源显式标注「降级备用·非官方」');
    gate(/official:true/.test(fxSrc) && /official:false/.test(fxSrc), '官方/非官方来源标志齐全');
    gate(/\+raw\.USD>0/.test(fxSrc), '以 quotes.USD>0 判有效（不依赖 quotes.CNY）');
    gate(/fetchJSON\(FX_LOCAL,1500\)/.test(fxSrc), '本机代理探测 1.5 秒快速失败');
    gate(/SEED\.fxFallbackUnofficial/.test(fxSrc) || /unpublished/.test(fxSrc),
      '官方未公布币种有「参考」标注链路');
  }
  if (html.indexOf('chinamoney.com.cn') < 0) P('  汇率区缺中国货币网官方入口');
  else OK('  汇率区含中国货币网官方入口');
  if (html.indexOf('boc.cn/sourcedb/whpj/') < 0) P('  汇率区缺中行现汇牌价口径提示');
  else OK('  汇率区保留中行现汇牌价口径提示');
  if (jsAll.indexOf('三套口径') < 0) P('  缺三套汇率口径不可混用的说明');
  else OK('  含三套汇率口径不可混用的说明');
  if (SEED) {
    const d = SEED.fxFallbackDate || '';
    const s = SEED.fxFallbackSource || '';
    if (d && s.indexOf(d) >= 0) OK('  兜底日期与来源串一致（' + d + '）');
    else P('  兜底日期与 fxFallbackSource 不一致');
    const un = SEED.fxFallbackUnofficial || [];
    const miss = un.filter(c => !(SEED.fxFallback || {})[c]);
    if (miss.length) P('  官方未公布币种缺兜底值: ' + miss.join(', '));
    else OK('  官方未公布 ' + un.length + ' 币种均保留离线兜底值');
  }
}

/* ---------- I 跨文件重复声明（拆分结构高危项） ---------- */
if (isSplit) {
  console.log('\n=== I 跨文件重复声明 ===');
  const seenDecl = new Map();
  const dupErr = [], dupWarn = [];
  units.forEach(u => {
    const re = /^(const|let|var|function)\s+([A-Za-z_$][\w$]*)/gm;   // 只认顶格声明（缩进=函数内部，不参与跨文件冲突）
    let d;
    while ((d = re.exec(u.code))) {
      const kind = d[1], name = d[2];
      if (seenDecl.has(name)) {
        const prev = seenDecl.get(name);
        if (prev.file !== u.name) {
          const msg = name + '（' + prev.kind + ' @ ' + prev.file + ' ↔ ' + kind + ' @ ' + u.name + '）';
          if (kind === 'const' || kind === 'let' || prev.kind === 'const' || prev.kind === 'let') dupErr.push(msg);
          else dupWarn.push(msg);
        }
      } else seenDecl.set(name, { file: u.name, kind: kind });
    }
  });
  if (dupErr.length) P('  跨文件重复声明 ' + dupErr.length + ' 处（会导致浏览器直接报错）: ' + dupErr.join('; '));
  else OK('顶层声明 ' + seenDecl.size + ' 个，无 const/let 冲突');
  if (dupWarn.length) WARN('  var/function 重复定义（后者覆盖前者，确认是否有意）: ' + dupWarn.join('; '));
}

/* ---------- 基线契约：从 HTML 提取 / 从随 Git 入库的 JSON 快照读取 ----------
 * 背景：index.html.bak-20260922 是 153KB 本地文件且不在 Git 里（实测 git show HEAD: 报 not in HEAD）。
 * 换机器后 --baseline 会静默跳过 H 段、--baseline-git 失败也只是 console.log，审校仍报「全部通过」= 假绿。
 * 解法：把「函数/处理函数/CSS 类/原本没被调用的函数」清单固化成小 JSON 随仓库走；
 *       三级回退：显式 HTML → 契约快照 → 都没有则 P() 硬失败，绝不静默跳过。 */
function contractFromHtml(bHtml){
  const bJss = [...bHtml.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]).join('\n;\n');
  const functions = [...new Set([...bJss.matchAll(/function ([A-Za-z0-9_$]+)\s*\(/g)].map(m => m[1]))];
  const actions = [...new Set([...bJss.matchAll(/ACTIONS\['([^']+)'\]\s*=/g)].map(m => m[1]))];
  const bCss = (bHtml.match(/<style>([\s\S]*?)<\/style>/) || [, ''])[1];
  const cssClasses = [...new Set([...bCss.matchAll(/\.([a-zA-Z][\w-]*)/g)].map(m => m[1]))];
  const deadFunctions = functions.filter(f => (bJss.split(f).length - 1) <= 1);
  return {functions, actions, cssClasses, deadFunctions};
}
let baselineFile = baselineArg, baselineTmp = null;
let baselineHtml = null, baselineLabel = '';
if (baselineGit) {
  let repoRoot = baseDir;
  for (let i = 0; i < 6 && !fs.existsSync(path.join(repoRoot, '.git')); i++) repoRoot = path.dirname(repoRoot);
  try {
    const buf = execFileSync('git', ['-C', repoRoot, 'show', baselineGit], { maxBuffer: 128 * 1024 * 1024 });
    baselineTmp = path.join(os.tmpdir(), 'wb_baseline_' + Date.now() + '.html');
    fs.writeFileSync(baselineTmp, buf);
    baselineFile = baselineTmp;
    console.log('\n基线取自 git 历史：' + baselineGit);
  } catch (e) { console.log('\n!! 从 git 取基线失败：' + (e.message || e)); baselineFile = null; }
}
if (baselineFile && fs.existsSync(baselineFile)) {
  baselineHtml = fs.readFileSync(baselineFile, 'utf8');
  baselineLabel = baselineGit || path.basename(baselineFile);
}

/* 生成契约快照（一次性动作；把 .bak 的契约固化成可入库的小 JSON） */
if (writeBaseline) {
  if (!baselineHtml) P('  --write-baseline 需要可读取的基线 HTML（--baseline / --baseline-git）');
  else {
    const c = contractFromHtml(baselineHtml);
    const crypto = require('crypto');
    const payload = {
      schema: 'ats-wb-baseline-v1',
      source: baselineLabel,
      source_md5: crypto.createHash('md5').update(baselineHtml).digest('hex'),
      generated_at: new Date().toISOString().slice(0, 10),
      generated_by: 'tools/wb_audit.js --write-baseline',
      note: 'Baseline contract snapshot for H check when the .bak file is absent. Generated file: do not hand-edit; regenerate when the baseline is upgraded. See 00_索引.md.',
      ...c
    };
    try {
      fs.writeFileSync(writeBaseline, JSON.stringify(payload, null, 2) + '\n', 'utf8');
      console.log('\n[OK] 已写出基线契约快照: ' + writeBaseline
        + '（函数 ' + c.functions.length + ' / 处理函数 ' + c.actions.length
        + ' / CSS 类 ' + c.cssClasses.length + ' / 原死函数 ' + c.deadFunctions.length + '）');
    } catch (e) { P('  写出基线契约快照失败: ' + e.message); }
  }
}

/* ---------- H 基线对比 ---------- */
const snapshotPath = baselineJsonArg || path.join(baseDir, 'wb_baseline_20260922.json');
let contract = null, contractFrom = '';
if (baselineHtml) { contract = contractFromHtml(baselineHtml); contractFrom = baselineLabel + '（HTML 全文）'; }
else if (fs.existsSync(snapshotPath)) {
  try {
    const j = JSON.parse(fs.readFileSync(snapshotPath, 'utf8'));
    if (j && j.schema === 'ats-wb-baseline-v1' && Array.isArray(j.functions) && Array.isArray(j.actions) && Array.isArray(j.cssClasses)) {
      contract = j; contractFrom = path.basename(snapshotPath) + '（契约快照）';
    } else P('  契约快照 schema 或字段不合法: ' + snapshotPath);
  } catch (e) { P('  契约快照解析失败: ' + e.message); }
}
if (!contract) {
  P('  H 段无可用基线：--baseline / --baseline-git 均不可读，且找不到契约快照 ' + snapshotPath);
  console.log('    → 换机器后请确认 wb_baseline_20260922.json 已随 Git 入库；禁止跳过基线对比。');
} else {
  console.log('\n=== H 与基线版本对比（' + contractFrom + '） ===');
  const bFns = new Set(contract.functions);
  const cFns = new Set(fns);
  const lost = [...bFns].filter(f => !cFns.has(f));
  const deadSet = new Set(contract.deadFunctions || []);
  const lostDead = lost.filter(f => deadSet.has(f));
  const lostReal = lost.filter(f => !deadSet.has(f));
  const added = [...cFns].filter(f => !bFns.has(f));
  const bActs = new Set(contract.actions);
  const cActs = new Set([...jsAll.matchAll(/ACTIONS\['([^']+)'\]\s*=/g)].map(m => m[1]));
  const lostAct = [...bActs].filter(a => !cActs.has(a));
  console.log('  基线函数 ' + bFns.size + ' 个 → 当前 ' + cFns.size + ' 个');
  if (lostReal.length) P('  重构后丢失且在用的函数 ' + lostReal.length + ' 个: ' + lostReal.join(', '));
  else OK('  无「在用函数」丢失' + (lostDead.length ? ('（少了 ' + lostDead.length + ' 个原本就没人调用的: ' + lostDead.join(', ') + '）') : ''));
  if (lostAct.length) P('  重构后丢失的处理函数: ' + lostAct.join(', ')); else OK('  无处理函数丢失');
  if (added.length) console.log('  新增函数 ' + added.length + ' 个: ' + (full ? added.join(', ') : added.slice(0, 15).join(', ') + (added.length > 15 ? ' …' : '')));
  const bCssCls = new Set(contract.cssClasses);
  const cCssCls = new Set([...cssAll.matchAll(/\.([a-zA-Z][\w-]*)/g)].map(m => m[1]));
  const lostCss = [...bCssCls].filter(c => !cCssCls.has(c));
  console.log('  基线 CSS 类 ' + bCssCls.size + ' 个 → 当前 ' + cCssCls.size + ' 个');
  if (lostCss.length) P('  样式表中丢失的类 ' + lostCss.length + ' 个: ' + lostCss.join(', ')); else OK('  无样式类丢失');
}

/* 清理 git 基线临时文件 */
if (baselineTmp) { try { fs.unlinkSync(baselineTmp); } catch (e) {} }

console.log('\n=== 结论：' + (problems ? (problems + ' 项需要处理') : '全部通过') + ' ===');
process.exit(problems ? 1 : 0);
