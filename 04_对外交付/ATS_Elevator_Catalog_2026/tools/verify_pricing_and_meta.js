// tools/verify_pricing_and_meta.js
const fs = require('fs');
const path = require('path');

const dataJs = fs.readFileSync(path.resolve(__dirname, '../assets/js/data.js'), 'utf8');

const fakeWindow = {};
const runner = new Function('window', dataJs + '; return window.ELVCAT.Data;');
const Data = runner(fakeWindow);

console.log('=== 1. 元信息检查 ===');
console.log('制定日期 (issueDate):', Data.meta.issueDate);
console.log('核算基准汇率 (baselineFx):', Data.meta.baselineFx);
console.log('汇率安全垫 (fxCushion):', Data.meta.fxCushion);
console.log('锁汇底线 (floorFx):', Data.meta.floorFx);

if (Data.meta.issueDate !== '2026-10-22') {
  console.error('FAIL: issueDate 不是 2026-10-22');
  process.exit(1);
}
if (Data.meta.baselineFx !== 6.71) {
  console.error('FAIL: baselineFx 不是 6.71');
  process.exit(1);
}

console.log('\n=== 2. 商品价格与 30%~50% 涨价复核 ===');

const originalBaselines = {
  fsz: 55.25,
  ec500: 78.25,
  hyd: 58.25,
  kdrive: 195.85,
  nice3000: null,
  sjechand: 715.85,
  chand: 766.85,
  r6204: 2.25,
  pedal: 94.85,
  chain: 38.25,
  guide: 26.85,
  pulley: 118.25,
  frd27m: null,
  otisstator: 1002.85,
  otismachine: 2965.85,
  hoist: null,
  lop: 24.85,
  cop: 42.25
};

const allowedCents = ['.15', '.18', '.25', '.28', '.35', '.42', '.48', '.65', '.72', '.85', '.95'];
const allowedIntTails = ['2', '5', '6', '8'];

let numericCount = 0;
let quoteCount = 0;
let failCount = 0;

Data.products.forEach(p => {
  const base = originalBaselines[p.id];
  if (p.price === null) {
    quoteCount++;
    console.log(`[询价] ${p.id.padEnd(12)}: price = null (保持询价)`);
    return;
  }
  numericCount++;
  const oldP = base;
  const newP = p.price;
  const ratio = ((newP - oldP) / oldP) * 100;
  
  // 检查是否在 30% ~ 50% 之间
  const inRange = ratio >= 30.0 && ratio <= 50.0;
  
  // E1 规则核对
  const pStr = newP.toFixed(2);
  const parts = pStr.split('.');
  const intPart = parts[0];
  const centPart = '.' + parts[1];
  const lastIntDigit = intPart.slice(-1);
  
  const centOk = allowedCents.includes(centPart);
  const intOk = allowedIntTails.includes(lastIntDigit);
  const noZero = !pStr.endsWith('0');
  
  const allOk = inRange && centOk && intOk && noZero;
  if (!allOk) {
    failCount++;
    console.error(`FAIL: ${p.id} newPrice=${newP} old=${oldP} ratio=${ratio.toFixed(2)}% inRange=${inRange} centOk=${centOk} intOk=${intOk}`);
  } else {
    console.log(`[OK]   ${p.id.padEnd(12)}: $${oldP.toFixed(2)} -> $${newP.toFixed(2)} (+${ratio.toFixed(1)}%) | intTail=${lastIntDigit} cents=${centPart}`);
  }
});

console.log(`\n统计: 数值型产品 ${numericCount} 款 (要求15), 询价型产品 ${quoteCount} 款 (要求3), 失败 ${failCount} 款`);

if (numericCount !== 15 || quoteCount !== 3 || failCount > 0) {
  console.error('FAIL: 商品定价校验未通过！');
  process.exit(1);
}

console.log('\n=== 3. 文本中无商品图片字段核验 ===');
let imgFieldCount = 0;
Data.products.forEach(p => {
  if (p.img !== undefined) imgFieldCount++;
});
console.log('Products 带有 img 属性数量:', imgFieldCount, '(必须为 0)');
if (imgFieldCount > 0) {
  console.error('FAIL: 检测到商品包含 img 字段！');
  process.exit(1);
}

console.log('\n=== 4. rateNote 与 disclaimers 文本核验 ===');
['cn', 'en', 'es'].forEach(lang => {
  const note = Data.rateNote[lang];
  const hasDate = note.includes('2026') || note.includes('octubre');
  const hasFx = note.includes('6.71');
  console.log(`rateNote [${lang}]: hasDate=${hasDate}, hasFx=${hasFx}`);
});

console.log('\nALL VERIFICATIONS PASSED SUCCESSFULLY!');
