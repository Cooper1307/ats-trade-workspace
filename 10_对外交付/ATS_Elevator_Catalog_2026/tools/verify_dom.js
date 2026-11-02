// tools/verify_dom.js
const fs = require('fs');
const path = require('path');

const filePath = path.join(process.env.TEMP, 'dom_dump_en.html');
const html = fs.readFileSync(filePath, 'utf8');

const undefinedMatches = (html.match(/undefined/gi) || []).length;
console.log('Undefined count:', undefinedMatches);

const catSecCount = (html.match(/class="cat-section"/g) || []).length;
console.log('Category sections rendered:', catSecCount);

const svcCount = (html.match(/class="cat-svc-card"/g) || []).length;
console.log('Category service cards rendered:', svcCount);

const subcatCount = (html.match(/class="subcat-card"/g) || []).length;
console.log('Subcategory cards rendered:', subcatCount);

const modelItemCount = (html.match(/class="model-item"/g) || []).length;
console.log('Representative model items rendered:', modelItemCount);

// 关键红线：绝对不得存在任何商品图片
const productImgMatches = (html.match(/src=["'][^"']*assets\/products\/[^"']*["']/gi) || []).length;
console.log('Product images detected (must be 0):', productImgMatches);

const allImgMatches = [...html.matchAll(/<img[^>]+src=["']([^"']+)["']/gi)].map(m => m[1]);
console.log('All image sources rendered in DOM:', allImgMatches);

const secTitleMatch = html.match(/<h2 id="secTitle"[^>]*>(.*?)<\/h2>/);
console.log('Section Title:', secTitleMatch ? secTitleMatch[1] : 'NOT FOUND');

const secIntroMatch = html.match(/<div class="sec-intro" id="secIntro"[^>]*>(.*?)<\/div>/);
console.log('Section Intro snippet:', secIntroMatch ? secIntroMatch[1].slice(0, 100) + '...' : 'NOT FOUND');

const subcatTitles = [...html.matchAll(/<h4 class="subcat-title">([^<]+)<\/h4>/g)].map(m => m[1]);
console.log(`First 6 Subcategory titles rendered (out of ${subcatTitles.length}):`);
subcatTitles.slice(0, 6).forEach((name, i) => console.log(`  ${i + 1}. ${name}`));
