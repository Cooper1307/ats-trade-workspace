/**
 * 魔数判真格式 + manifest / 台账 / 索引 文本生成。
 * 与 tools/img_norm.ps1 的魔数口径一致，不信扩展名。
 */

export function trueFormat(bytes) {
  if (bytes[0] === 0xff && bytes[1] === 0xd8 && bytes[2] === 0xff) return 'JPEG';
  if (bytes[0] === 0x89 && bytes[1] === 0x50 && bytes[2] === 0x4e && bytes[3] === 0x47) return 'PNG';
  const s = String.fromCharCode(...bytes.slice(0, 12));
  if (s.startsWith('RIFF') && s.slice(8, 12) === 'WEBP') return 'WEBP';
  if (s.slice(4, 8) === 'ftyp' && /avif|avis/.test(s.slice(8, 12))) return 'AVIF';
  if (s.startsWith('GIF8')) return 'GIF';
  return '?';
}

export function extFor(magic) {
  return ({ JPEG: 'jpg', PNG: 'png', WEBP: 'webp', AVIF: 'avif', GIF: 'gif' })[magic] || 'bin';
}

export function buildManifest({ batch_dir, captured_at, item, files, skipped, ethics }) {
  return {
    schema: 'ats-tb-catch/v1',
    batch_dir, captured_at, extension_version: '0.1.0',
    source: {
      platform: /tmall/.test(item.pageUrl || '') ? 'tmall' : 'taobao',
      item_url: item.pageUrl || '', item_id: item.itemId || '',
      title_raw: item.title || '', price_text: item.priceText || '',
      shop_name: item.shopName || '', seller_id: item.sellerId || '',
      seller_nick: item.sellerNick || '',
      shop_url: item.shopUrl || ''
    },
    sku: item.sku || [],
    counts: {
      files: files.length, main: files.filter(f => f.role === 'main').length,
      detail: files.filter(f => f.role === 'detail').length,
      video: files.filter(f => f.role === 'video').length,
      skipped: skipped.length
    },
    files, skipped, ethics
  };
}

function csvCell(v) {
  const s = String(v ?? '');
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

export function buildLedger(m) {
  const head = ['抓取日期', '批次目录', '平台', '商品ID', '商品短名', '文件相对路径', '角色', '序号', '真格式', '落盘格式', '转换状态', '字节', 'SHA256', '宽', '高', '原图URL', '店铺名', '卖家ID', '商品链接', '备注'];
  const rows = m.files.map(f => [
    m.captured_at.slice(0, 10), m.batch_dir, m.source.platform, m.source.item_id,
    m.batch_dir, f.path, f.role, f.seq, f.true_format, f.saved_format,
    f.converted === false ? '未转换' : f.converted, f.bytes, f.sha256,
    f.width ?? '', f.height ?? '', f.origin_url, m.source.shop_name,
    m.source.seller_id, m.source.item_url, ''
  ]);
  return [head, ...rows].map(r => r.map(csvCell).join(',')).join('\r\n') + '\r\n';
}

export function buildIndex(m) {
  const lines = [
    `# 00_索引 · ${m.batch_dir}`, '',
    `- 来源：${m.source.platform} · 商品ID ${m.source.item_id}`,
    `- 链接：${m.source.item_url}`,
    `- 标题：${m.source.title_raw}`,
    `- 店铺：${m.source.shop_name} · 卖家ID ${m.source.seller_id}`,
    `- 抓取时间：${m.captured_at}`,
    `- 文件数：${m.counts.files}（主图 ${m.counts.main} / 详情 ${m.counts.detail} / 视频 ${m.counts.video} / 跳过 ${m.counts.skipped}）`,
    `- 风控：${m.ethics.captcha_hit ? '命中并停止' : '未命中'}`, '',
    '## 文件清单', ''
  ];
  for (const f of m.files) lines.push(`- ${f.path} — ${f.true_format} · ${f.bytes}B · ${f.sha256.slice(0, 12)}`);
  lines.push('', '> 本目录含上游店铺名/卖家ID/链接，仅供内部溯源；外发前须经脱敏处理。');
  return lines.join('\n') + '\n';
}
