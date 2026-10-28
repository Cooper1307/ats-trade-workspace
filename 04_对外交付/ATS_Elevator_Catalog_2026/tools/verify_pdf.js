// tools/verify_pdf.js
const fs = require('fs');
const path = require('path');

const pdfPath = path.resolve(__dirname, '../ATS_Elevator_Catalog_2026_EN.pdf');
const buf = fs.readFileSync(pdfPath);

console.log('PDF File size:', buf.length, 'bytes');

// Search for /Type /Page
const content = buf.toString('latin1');
const pageMatches = (content.match(/\/Type\s*\/Page\b/g) || []).length;
console.log('Page count marker (/Type /Page):', pageMatches);

// Check embedded font subsets
const fonts = [...content.matchAll(/\/BaseFont\s*\/([A-Za-z0-9+#_-]+)/g)].map(m => m[1]);
console.log('Fonts found:', [...new Set(fonts)]);
