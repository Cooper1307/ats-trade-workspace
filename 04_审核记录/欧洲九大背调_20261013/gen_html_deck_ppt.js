// 由 ai_studio_code.html（23 页深色主题演示稿）原生重建为可编辑 PPTX
const pptxgen = require("pptxgenjs");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.author = "ATS INTERNATIONAL TRADING";
pres.title = "欧洲多国工程机械与工贸目标实体深度穿透商业尽调报告";

const F = "Microsoft YaHei";
const W = 13.333, H = 7.5, M = 0.55, CW = W - M * 2;
const TOTAL = 23;
let idx = 0;

const C = {
  BG: "090D16", SURFACE: "111827", CARD: "1E293B", CARD2: "16233B", CARD3: "0F1A2E",
  BORDER: "334155", TEXT: "F1F5F9", MUTED: "94A3B8",
  PRIMARY: "38BDF8", GOLD: "F59E0B", EMERALD: "10B981", ROSE: "F43F5E",
  WHITE: "FFFFFF", DANGER_BG: "3A1620", QUOTE: "7DD3FC"
};

function box(s, x, y, w, h, fill, line, lw) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: line ? { color: line, width: lw || 0.75 } : undefined });
}

function head(s, tag, title, meta) {
  s.background = { color: C.BG };
  box(s, 0, 0, W, 0.05, C.CARD);
  box(s, 0, 0, W * (idx / TOTAL), 0.05, C.PRIMARY);
  box(s, M, 0.365, 0.10, 0.10, C.PRIMARY);
  s.addText(tag, { x: M + 0.19, y: 0.30, w: 9, h: 0.24, fontSize: 10, bold: true, color: C.PRIMARY, fontFace: F, margin: 0, charSpacing: 1 });
  s.addText(title, { x: M, y: 0.60, w: 9.65, h: 0.86, fontSize: 21, bold: true, color: C.WHITE, fontFace: F, margin: 0, valign: "top" });
  if (meta) s.addText(meta, { x: W - M - 2.6, y: 0.62, w: 2.6, h: 0.80, fontSize: 9, color: C.MUTED, fontFace: F, align: "right", margin: 0, valign: "top" });
  box(s, M, 1.52, CW, 0.012, C.BORDER);
  return 1.70;
}

function foot(s, icon, label, text) {
  box(s, M, 6.30, CW, 0.82, C.CARD3, C.BORDER, 0.5);
  box(s, M, 6.30, 0.07, 0.82, C.GOLD);
  s.addText([
    { text: icon + "  ", options: { fontSize: 10.5 } },
    { text: label + "：", options: { bold: true, color: C.GOLD, fontSize: 10.5 } },
    { text: text, options: { color: C.TEXT, fontSize: 10.5 } }
  ], { x: M + 0.24, y: 6.30, w: CW - 0.46, h: 0.82, fontFace: F, valign: "middle", margin: 0 });
  s.addText(String(idx).padStart(2, "0") + " / " + TOTAL, { x: W - M - 1.2, y: 7.14, w: 1.2, h: 0.22, fontSize: 8, color: C.MUTED, fontFace: F, align: "right", margin: 0 });
  s.addText("ATS International Trading  ·  绝密 · 操盘团队内部审议", { x: M, y: 7.14, w: 7, h: 0.22, fontSize: 8, color: C.MUTED, fontFace: F, margin: 0 });
}

function runs(items, fs, color, gap) {
  const out = [];
  items.forEach((it, i) => {
    const last = i === items.length - 1;
    if (typeof it === "string") {
      out.push({ text: it, options: { bullet: true, breakLine: !last, fontSize: fs, color, paraSpaceAfter: gap || 3 } });
    } else {
      const rs = Array.isArray(it) ? it : (it.runs || []);
      const indent = Array.isArray(it) ? 0 : (it.indent || 0);
      rs.forEach((r, j) => {
        out.push({
          text: r.t, options: {
            bullet: j === 0, indentLevel: indent, breakLine: (j === rs.length - 1) && !last,
            fontSize: r.fs || fs, color: r.c || color, bold: !!r.b, paraSpaceAfter: gap || 3
          }
        });
      });
    }
  });
  return out;
}

function card(s, o) {
  box(s, o.x, o.y, o.w, o.h, C.CARD, C.BORDER, 0.75);
  const tc = o.titleColor || C.WHITE;
  box(s, o.x + 0.20, o.y + 0.205, 0.095, 0.095, tc);
  s.addText(o.title, { x: o.x + 0.40, y: o.y + 0.13, w: o.w - 0.60, h: 0.28, fontSize: 11.5, bold: true, color: tc, fontFace: F, margin: 0 });
  let yy = o.y + 0.50;
  if (o.sub) {
    s.addText(o.sub, { x: o.x + 0.22, y: yy, w: o.w - 0.44, h: 0.26, fontSize: 9, color: C.MUTED, fontFace: F, margin: 0 });
    yy += 0.28;
  }
  if (o.note) {
    s.addText(o.note, { x: o.x + 0.22, y: yy, w: o.w - 0.44, h: 0.26, fontSize: 9.5, bold: true, color: o.noteColor || C.GOLD, fontFace: F, margin: 0 });
    yy += 0.30;
  }
  if (o.body) {
    s.addText(runs(o.body, o.fs || 9.5, C.TEXT, o.gap), {
      x: o.x + 0.22, y: yy, w: o.w - 0.44, h: o.y + o.h - yy - 0.14, fontFace: F, valign: "top", margin: 0
    });
  }
}

function danger(s, o) {
  box(s, o.x, o.y, o.w, o.h, C.DANGER_BG, C.ROSE, 1);
  box(s, o.x, o.y, 0.07, o.h, C.ROSE);
  s.addText([
    { text: o.label + "  ", options: { bold: true, color: C.ROSE, fontSize: 10.5 } },
    { text: o.text, options: { color: C.TEXT, fontSize: 10.5 } }
  ], { x: o.x + 0.24, y: o.y, w: o.w - 0.46, h: o.h, fontFace: F, valign: "middle", margin: 0 });
}

function tableDark(s, headers, rows, o) {
  const fs = o.fs || 9;
  const data = [headers.map(h => ({ text: h, options: { fill: { color: C.CARD }, color: C.PRIMARY, bold: true, fontSize: fs, align: "left", valign: "middle", margin: [3, 5, 3, 5] } }))];
  rows.forEach((r, i) => {
    data.push(r.map(c => {
      const t = (typeof c === "object") ? c.t : c;
      return {
        text: String(t), options: {
          fill: { color: i % 2 ? C.CARD2 : C.SURFACE }, color: (typeof c === "object" && c.c) ? c.c : C.TEXT,
          bold: (typeof c === "object" && c.b) === true, fontSize: fs, align: "left", valign: "middle", margin: [3, 5, 3, 5]
        }
      };
    }));
  });
  s.addTable(data, { x: o.x, y: o.y, w: o.w, colW: o.colW, border: { pt: 0.5, color: C.BORDER }, fontFace: F, rowH: o.rowH });
}

const w2 = (CW - 0.24) / 2, w3 = (CW - 0.44) / 3, w4 = (CW - 0.54) / 4;
const x2 = M + w2 + 0.24, x3 = i => M + i * (w3 + 0.22), x4 = i => M + i * (w4 + 0.18);

/* ================= S1 封面 ================= */
idx++;
{
  const s = pres.addSlide();
  s.background = { color: C.BG };
  box(s, 0, 0, W, 0.05, C.CARD);
  box(s, M, 0.42, 0.10, 0.10, C.PRIMARY);
  s.addText("ATS International Trading · 跨国尽调风控专案", { x: M + 0.19, y: 0.36, w: 9, h: 0.24, fontSize: 10, bold: true, color: C.PRIMARY, fontFace: F, margin: 0, charSpacing: 1 });
  s.addText("欧洲多国工程机械与工贸目标实体深度穿透商业尽调报告", { x: M, y: 0.70, w: CW - 3, h: 0.46, fontSize: 20, bold: true, color: C.WHITE, fontFace: F, margin: 0 });
  s.addText([{ text: "基准时点：", options: { bold: true, color: C.MUTED, fontSize: 9 } }, { text: "2026-10-13 11:19:33\n", options: { color: C.TEXT, fontSize: 9 } }, { text: "涉密等级：", options: { bold: true, color: C.MUTED, fontSize: 9 } }, { text: "绝密 · 操盘团队内部审议", options: { color: C.ROSE, fontSize: 9, bold: true } }],
    { x: W - M - 3.1, y: 0.74, w: 3.1, h: 0.44, fontFace: F, align: "right", margin: 0 });
  box(s, M, 1.30, CW, 0.012, C.BORDER);
  s.addText([
    { text: "巴尔干进口套利暗网、中东欧壳体架构与南欧工坊实体\n", options: { fontSize: 20, bold: true, color: C.WHITE } },
    { text: "全景穿透与商业决策底牌", options: { fontSize: 20, bold: true, color: C.PRIMARY } }
  ], { x: M, y: 1.75, w: 9.4, h: 1.05, fontFace: F, align: "center", margin: 0, valign: "middle" });
  s.addText("覆盖西班牙、匈牙利、斯洛文尼亚、波兰、波黑、斯洛伐克、克罗地亚、葡萄牙等 9 大实体主数据，系统性拆解其组织治理、业务实质、历史采购轨迹与风险防火墙。", {
    x: 1.55, y: 2.92, w: 10.2, h: 0.72, fontSize: 11.5, color: C.MUTED, fontFace: F, align: "center", margin: 0
  });
  const stats = [
    ["09 家", "欧洲本土目标实体", C.GOLD],
    ["03 家", "巴尔干微挖暗网核心节点", C.PRIMARY],
    ["02 起", "公职冲突与破产高敏雷区", C.ROSE],
    ["100%", "多源官方信源真值交叉核验", C.EMERALD]
  ];
  stats.forEach((st, i) => {
    const x = x4(i);
    box(s, x, 3.85, w4, 1.30, C.CARD, C.BORDER, 0.75);
    s.addText(st[0], { x: x + 0.18, y: 4.02, w: w4 - 0.36, h: 0.46, fontSize: 20, bold: true, color: st[2], fontFace: F, margin: 0 });
    s.addText(st[1], { x: x + 0.18, y: 4.56, w: w4 - 0.36, h: 0.46, fontSize: 9.5, color: C.MUTED, fontFace: F, margin: 0 });
  });
  foot(s, "🎯", "核心交付价值", "为核心业务员 Cooper 及 ATS 管理层提供设备直供、独家避碰、整柜托盘分销及资金结算安全垫。");
}

/* ================= S2 专案立项 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "专案立项与工作定义", "明确目标对象、业务背景与核心决策用途", "Slide 02 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "🔍 尽调发起背景与对象范围", body: [
      [{ t: "立项缘起", b: true }, { t: "：针对海外前线获取的 9 份真实开票/注册资料（含意大利语工商业系统提取档案），开展反向穿透，杜绝盲目报盘与空壳坏账风险。" }],
      [{ t: "覆盖国别与主体", b: true }, { t: "：横跨西欧、中东欧与巴尔干，形态涵盖自雇个体（Autónomo）、有限合伙（Sp. z o.o. Sp.k.）、有限责任公司（Kft/d.o.o./s.r.o.）。" }],
      [{ t: "ATS 优势品类匹配", b: true }, { t: "：精准对接电动堆高车、剪叉式升降台、微挖属具（破碎锤/倾斜斗）、特种不锈钢搬运设备及吊装索具。" }]
    ], fs: 11, gap: 10
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "⚙️ 四大核心商业决策用途", body: [
      [{ t: "准入过滤（Filtering）", b: true }, { t: "：精准甄别真实具备清关与仓储实力的重工买家，剔除增值税洗票空壳。" }],
      [{ t: "授信与结算控制（Financing Control）", b: true }, { t: "：根据责任主体形态锁死付款节点，坚决杜绝远期赊销（O/A）。" }],
      [{ t: "品牌避碰（Conflict Avoidance）", b: true }, { t: "：核准斯洛伐克等国独家总代理授权边界，规避跨境侵权纠纷。" }],
      [{ t: "破冰话术精准定制（Direct Engagement）", b: true }, { t: "：反推其实际车间工位瓶颈，以极短单气泡直接切中痛点。" }]
    ], fs: 11, gap: 10
  });
  foot(s, "💡", "结论性建议", "严禁采用泛欧洲模板盲目发函，必须按“微挖进口商 / 车间维修直客 / 控股过账壳体”实施精准分流。");
}

/* ================= S3 方法论 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "方法论与证据链", "多维穿透尽调框架与信源交叉验证体系", "Slide 03 / 23");
  card(s, {
    x: x3(0), y: t, w: w3, h: 4.42, title: "🏛️ 官方商事与税务登记簿", sub: "核验法定存在性、经营范围与增值税存续状态：",
    body: ["欧盟委员会 VIES 增值税验真系统", "西班牙 Registro Mercantil & 工业局 RUE", "波兰 KRS / CEIDG 司法法院登记网", "匈牙利司法部 e-Cégjegyzék 电子档案", "斯洛伐克 ORSR / 斯洛文尼亚 AJPES", "克罗地亚 Sudski registar / 波黑 APIF"], fs: 10, gap: 6
  });
  card(s, {
    x: x3(1), y: t, w: w3, h: 4.42, title: "⚖️ 司法判例与行政公报", sub: "穿透法律诉讼、破产重整与公职违规风险：",
    body: ["西班牙《国家官方公报》(BOE) 公职名单", "西班牙司法部 Publicidad Concursal 破产网", "葡萄牙地方法院破产管理人公开处置卷宗", "波兰国家税务总局 (KAS) GAAR 反避税通报", "克罗地亚与波黑失信执行公告"], fs: 10, gap: 8
  });
  card(s, {
    x: x3(2), y: t, w: w3, h: 4.42, title: "🌐 实体产业足迹与招聘数据", sub: "验证实际经营场地、在途货柜与业务扩张：",
    body: ["Google Maps 工业园区高分卫星与街景", "垂直商城：bagershop.sk / topcommerce.si", "行业展厅：Avto.net / Mascus / OCC Sport", "斯洛伐克 Profesia.sk 售后机修技师招聘", "Facebook / 官方独立站实机展示视频"], fs: 10, gap: 8
  });
  foot(s, "🔒", "证据链铁律", "所有数据均锁定至 2026年10月13日 11:19:33，排除一切主观推断，确保数据 100% 可溯源。");
}

/* ================= S4 全景格局 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "全景格局分析", "9 家欧洲目标实体地理分布与产业带总览", "Slide 04 / 23");
  card(s, {
    x: x3(0), y: t, w: w3, h: 4.42, title: "🌲 泛巴尔干重工进口暗网", titleColor: C.ROSE, sub: "亚得里亚海至多瑙河物流走廊  ·  【核心采购大客】",
    body: [
      [{ t: "03 TOP COMMERCE (斯洛文尼亚)", b: true }, { t: "：欧盟境内租赁与进口中心，主打 JKW/TK 系列微挖。" }],
      [{ t: "06 Top bager (波黑)", b: true }, { t: "：非欧盟区低成本集散大仓，承接中国集装箱拆柜。" }],
      [{ t: "08 IRON TOYS (克罗地亚/波黑)", b: true }, { t: "：双国籍关税缓冲壳体，协同清关与账务调度。" }]
    ], fs: 10, gap: 8
  });
  card(s, {
    x: x3(1), y: t, w: w3, h: 4.42, title: "🏭 中东欧走廊控股与代理", titleColor: C.GOLD, sub: "维斯瓦河与喀尔巴阡山产业腹地  ·  【专业分销商】",
    body: [
      [{ t: "07 BagerTech (斯洛伐克)", b: true }, { t: "：华盛/TOROS 斯洛伐克独家总代，重资产建设维修基地。" }],
      [{ t: "05 JUL-KOM (波兰)", b: true }, { t: "：双层有限合伙架构，控股外卖平台并经营大宗仓储。" }],
      [{ t: "02 & 04 匈牙利双实体", b: true }, { t: "：瑙吉考尼饶与基什泰莱克低活跃度过账/休眠建筑壳。" }]
    ], fs: 10, gap: 8
  });
  card(s, {
    x: x3(2), y: t, w: w3, h: 4.42, title: "🛠️ 伊比利亚半岛终端工坊", titleColor: C.EMERALD, sub: "大西洋沿岸工业走廊  ·  【车间直客/耗材】",
    body: [
      [{ t: "01 Anton Corral (西班牙)", b: true }, { t: "：卢戈省机修厂 Autos La Finca + 改装件 + 线上课程培训。" }],
      [{ t: "09 Isolino Torres (葡萄牙)", b: true }, { t: "：巴塞卢什破产机械拆解、不良资产处置与金属回收。" }]
    ], fs: 10, gap: 8
  });
  foot(s, "🧭", "战略分流", "巴尔干与斯洛伐克主攻大金额整机与配套属具；西班牙与波兰主攻车间提效工装与耐磨耗材。");
}

/* ================= S5 横向矩阵 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "横向综合对比", "目标实体多维横向评级与准入建议矩阵", "Slide 05 / 23");
  tableDark(s, ["序号与实体全称", "国别", "核心标签", "数据透明度", "商业壁垒 / 核心竞争力", "核心合规与系统性风险源", "推荐准入评级"], [
    [{ t: "01 Anton Corral Castiñeira", b: true }, "西班牙", "机修/汽保零售", "中高", "线下维保+线上知识变现闭环", "国家税务局/警察编制选拔利益冲突", { t: "B+ 优质小微直客", c: C.GOLD, b: true }],
    [{ t: "02 Loyal-Corner Bau Kft", b: true }, "匈牙利", "建筑工程分包", "极低", "区域政商网络（推测）", "长期零申报休眠壳，增值税洗票风险", { t: "D 风险阻断", c: C.ROSE, b: true }],
    [{ t: "03 TOP COMMERCE D.O.O.", b: true }, "斯洛文尼亚", "重工进口/租赁", "极高", "极速现场售后体系+微挖全系属具", "2024新设烧钱扩张期，对垫资敏感", { t: "S 重点战略客户", c: C.GOLD, b: true }],
    [{ t: "04 ADM-T Hungary Kft.", b: true }, "匈牙利", "机电中间贸易", "极低", "无实质展示，农业带挂靠", "典型空壳代持，缺乏独立履约能力", { t: "C 审慎现结", c: C.MUTED, b: true }],
    [{ t: "05 JUL-KOM SP. Z O.O. SP.K.", b: true }, "波兰", "控股/仓储贸易", "高", "Sp.k. 完美个人债务风险隔离", "复杂跨界持股易触发 GAAR 反避税", { t: "B+ 铁路直发直客", c: C.GOLD, b: true }],
    [{ t: "06 Top bager d.o.o.", b: true }, "波黑", "重工进口/集散", "高", "非欧盟低关税低成本仓储集散地", "卷入跨国暗网，涉嫌转移定价", { t: "S 核心整柜大客", c: C.GOLD, b: true }],
    [{ t: "07 BagerTech s.r.o.", b: true }, "斯洛伐克", "中国微挖总代", "高", "华盛/TOROS 独家代理+自建售后", "强品牌绑定，供应链单点中断脆弱", { t: "A 核心专业代理", c: C.EMERALD, b: true }],
    [{ t: "08 IRON TOYS D.O.O", b: true }, "克/波", "跨境机械贸易", "中", "双国籍主体自由切换欧盟关税壁垒", "与 Top bager 同址运营，影子公司特征", { t: "S- 协同大客网络", c: C.GOLD, b: true }],
    [{ t: "09 Isolino J. Torres Costa", b: true }, "葡萄牙", "不良资产回收", "低", "破产法庭人脉+RSA金属回收巨头", "破产资产确权纠纷与现金交易洗钱", { t: "C- 仅限耗材现结", c: C.MUTED, b: true }]
  ], { x: M, y: t + 0.02, w: CW, colW: [2.55, 0.92, 1.30, 0.92, 2.34, 2.80, 1.40], rowH: 0.44, fs: 8 });
  foot(s, "📊", "矩阵执行红线", "S级客户重在“抢份额防侵权”，A/B级重在“推高毛利工装”，D级直接打入休眠冷冻库。");
}

/* ================= S6 巴尔干暗网 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重大情报穿透", "泛巴尔干“微型工程机械进口套利暗网”解密", "Slide 06 / 23");
  danger(s, { x: M, y: t, w: CW, h: 0.80, label: "🚨 核心实锤发现", text: "克罗地亚 IRON TOYS 在波黑设立的机构（GVOZDENE IGRAČKE d.o.o.）与波黑 Top bager d.o.o. 登记在完全相同的物理地址：Miše Stupara 4, 78000 Banja Luka。两者实为同一利益联合体！" });
  const y2 = t + 0.94, h2 = 6.16 - y2;
  card(s, {
    x: x3(0), y: y2, w: w3, h: h2, title: "1. 中国源头 OEM 白标采购", sub: "掌控上游制造资源：", body: [
      "从中国主机厂以极其低廉的出厂价整柜采购微型挖掘机与翻斗车。",
      [{ t: "全部采用白标贴牌策略，抹除中国原厂标识，统一定制为 " }, { t: "JKW 与 TK", b: true, c: C.PRIMARY }, { t: " 系列标识。" }]
    ], fs: 10.5, gap: 8
  });
  card(s, {
    x: x3(1), y: y2, w: w3, h: h2, title: "2. 波黑非欧盟区物流大仓", sub: "利用监管与成本洼地：", body: [
      "以巴尼亚卢卡为核心集散中心（由 Top bager 与 Iron Toys 共管）。",
      "依托波黑超低的仓储租金与装配人工成本，完成属具拼装、贴花与售前调校。"
    ], fs: 10.5, gap: 8
  });
  card(s, {
    x: x3(2), y: y2, w: w3, h: h2, title: "3. 欧盟双跳板免税辐射", sub: "实现利润跨国套利：", body: [
      "斯洛文尼亚 (Top Commerce) + 克罗地亚 (IRON TOYS) 拥有欧盟 VAT 税号。",
      "合法免关税倾销至意大利、奥地利等高购买力欧盟国家，获取暴利。"
    ], fs: 10.5, gap: 8
  });
  foot(s, "⚡", "业务操盘军规", "Mark Jelen 为核心幕后人。Cooper 对接 03、06、08 时必须报出同一套严密价格，杜绝买家内部比价套利。");
}

/* ================= S7 TOP COMMERCE 概况 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 03", "TOP COMMERCE D.O.O. (斯洛文尼亚) —— 概况与市场定位", "Slide 07 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "📋 法定工商档案与股权治理", body: [
      [{ t: "企业全称", b: true }, { t: "：TOP COMMERCE d.o.o.  |  成立时间：2024年6月11日" }],
      [{ t: "注册机关", b: true }, { t: "：卢布尔雅那地方法院（Okrožno sodišče Ljubljana）" }],
      [{ t: "唯一代码", b: true }, { t: "：Matična številka: 9684689000  |  统一税号：SI50578367" }],
      [{ t: "法定地址", b: true }, { t: "：Obrtna cona Logatec 1, 1370 Logatec（斯洛文尼亚交通枢纽）" }],
      [{ t: "银行账户", b: true }, { t: "：于斯洛文尼亚最大商业银行 NLB d.d. 开设结算账户" }],
      [{ t: "治理结构", b: true }, { t: "：执行董事垂直负责制，极速审批，决策链条不足 24 小时。" }]
    ], fs: 10.5, gap: 8
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "🎯 市场定位与下沉侵略策略", body: [
      [{ t: "战略赛道", b: true }, { t: "：主动避开卡特、小松垄断的 10 吨以上大中挖，全面统领 0.8T ~ 2.0T 微型施工场景。" }],
      [{ t: "客群聚焦", b: true }, { t: "：阿尔卑斯山区农场主、园林绿化工程公司、室内装修改造队及市政管道小微承包商。" }],
      [{ t: "全渠道渗透", b: true }, { t: "：搭建独立商城（topcommerce.si），并在 Avto.net 与 Bolha 等本地巨头平台常态化霸屏展示。" }]
    ], fs: 10.5, gap: 10
  });
  foot(s, "💼", "客户画像", "极度饥渴的扩张期重工贸易商，现金流周转极快，是对接 ATS 整柜挖掘机属具的黄金窗口。");
}

/* ================= S8 TOP COMMERCE 定价 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 03", "TOP COMMERCE D.O.O. —— 产品定价矩阵与服务壁垒", "Slide 08 / 23");
  tableDark(s, ["核心机械型号 / 属具", "欧洲官方售价（不含税）", "动力与技术配置参数", "市场竞争策略与定价逻辑"], [
    [{ t: "微型挖掘机 TK08 (800kg)", b: true }, { t: "€5,500", c: C.GOLD, b: true }, "单缸柴油动力，紧凑机身，可进室内门洞", "极致性价比入口机型，用于打穿农户与个人买家"],
    [{ t: "微型挖掘机 JKW18 ProLine (1.8T)", b: true }, { t: "€10,290", c: C.GOLD, b: true }, "国产成熟动力，强化液压主泵，带破碎锤管路", "走量主力工程机，满足中小型承包商日常施工"],
    [{ t: "微型挖掘机 JKW18 (久保田配置)", b: true }, { t: "€11,499", c: C.GOLD, b: true }, "日本原装 Kubota 引擎，欧五 (Stage V) 环保", "高端品牌背书，直面欧美一线品牌竞争"],
    [{ t: "微型滑移装载机 SDJK 480Z", b: true }, { t: "€6,500", c: C.GOLD, b: true }, "高压齿轮泵，全液压驱动，原地 360° 转向", "替代人工搬运，搭配快换夹具拓展农牧市场"],
    [{ t: "液压破碎锤 (Hidraulični čekić)", b: true }, { t: "€990", c: C.GOLD, b: true }, "高频活塞打击，标配钎杆与氮气充气套件", "属具极低毛利捆绑，主要用于带动整机销售"],
    [{ t: "倾斜平整斗 (Nagibna planirka 800mm)", b: true }, { t: "€550", c: C.GOLD, b: true }, "双液压油缸倾动，左右各 45° 自由摆角", "高频易损件，用于护坡整平，复购极高"]
  ], { x: M, y: t + 0.02, w: CW, colW: [3.50, 1.95, 3.40, 3.38], rowH: 0.44, fs: 9 });
  const y3 = t + 3.18;
  box(s, M, y3, CW, 1.20, C.CARD, C.BORDER, 0.75);
  box(s, M, y3, 0.07, 1.20, C.PRIMARY);
  s.addText([
    { text: "🛡️ 核心服务护城河：", options: { bold: true, color: C.WHITE, fontSize: 10.5 } },
    { text: "承诺所有新机提供 1 年质保，并在斯洛文尼亚全国范围内实现“协议达成后数小时内携配件抵达现场”的突击维修服务。备件自持率远超当地同侪。", options: { color: C.MUTED, fontSize: 10 } }
  ], { x: M + 0.24, y: y3, w: CW - 0.46, h: 1.20, fontFace: F, valign: "middle", margin: 0 });
  foot(s, "🚀", "ATS 切入点", "定向供给大流量倾斜平整斗、高寿命破碎锤活塞，以及车间调运微挖所必需的 2.5 吨重型电动堆高车。");
}

/* ================= S9 Top bager ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 06", "Top bager d.o.o. (波黑) —— 离岸低成本集散中心与白标克隆网络", "Slide 09 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "🏢 商业实体与大本营配置", body: [
      [{ t: "法定名称", b: true }, { t: "：Top bager d.o.o.  |  " }, { t: "注册城市", b: true }, { t: "：波黑塞族共和国巴尼亚卢卡" }],
      [{ t: "详细地址", b: true }, { t: "：ulica Miše Stupara 4, 78000 Banja Luka（带大型露天设备堆场）" }],
      [{ t: "线上主页", b: true }, { t: "：topbager.ba (波黑门户) / topbager.com  |  " }, { t: "联络点", b: true }, { t: "：+387 65 632 795" }],
      [{ t: "生态关联", b: true }, { t: "：对外联络邮箱直接使用 " }, { t: "info@topcommerce.si", c: C.PRIMARY, b: true }, { t: "，彻底暴露其与斯洛文尼亚实体的同源性。" }]
    ], fs: 10.5, gap: 10
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "🔄 产品线克隆与价格折算体系", body: [
      [{ t: "型号完全对应", b: true }, { t: "：主推 JKW10/12/18、TK08/10/30/40、Dingo TX 1000 及履带翻斗车。" }],
      [{ t: "锁死汇率统一定价：", b: true }],
      { indent: 1, runs: [{ t: "JKW18 (国产机)：波黑标价 19,999 KM ➔ 折合 €10,255（与斯洛文尼亚 €10,290 几无差异）" }] },
      { indent: 1, runs: [{ t: "JKW18 (久保田)：波黑标价 23,499 KM ➔ 折合 €12,050（存在约 550 欧合理溢价）" }] },
      [{ t: "吞吐能力", b: true }, { t: "：月吞吐中国微挖 15~30 台，拥有整柜清关与拆柜分拨作业资质。" }]
    ], fs: 10.5, gap: 8
  });
  foot(s, "📦", "合作底牌", "巴尔干采购网络的核心集散大仓。ATS 可直接报青岛/宁波 FOB 价，提供国内集装箱装箱加固一站式方案。");
}

/* ================= S10 IRON TOYS ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 08", "IRON TOYS D.O.O (克罗地亚/波黑) —— 双国籍空壳架构与穿透审计", "Slide 10 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "⚡ 极速设立的双重国籍架构", body: [
      [{ t: "波黑实体（2025年2月26日设立）", b: true }],
      { indent: 1, runs: [{ t: "塞族语全称：GVOZDENE IGRAČKE d.o.o. (JIB: 4405369900000)" }] },
      { indent: 1, runs: [{ t: "地址：Miše Stupara 4, Banja Luka（与 Top bager 完全同址）" }] },
      { indent: 1, runs: [{ t: "唯一法定所有人：Mark Jelen" }] },
      [{ t: "克罗地亚实体（2025年5月8日设立）", b: true }],
      { indent: 1, runs: [{ t: "IRON TOYS d.o.o. (OIB: 58881544110 | MBS: 081650314)" }] },
      { indent: 1, runs: [{ t: "地址：Karlovačka cesta 20, 10255 Gornji Stupnik / Kalinovica" }] },
      { indent: 1, runs: [{ t: "董事会成员：Mark Jelen & Mark Stražišar" }] }
    ], fs: 10, gap: 5
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "⚠️ 评级异动与战略分工假面", titleColor: C.GOLD, body: [
      [{ t: "商业评级悖论", b: true }, { t: "：波黑分支成立仅数月即获 AAA 级评级，克罗地亚获 AA+ 评级，证实其被迅速注入了关联财团的巨额过账流水。" }],
      [{ t: "战略跳板职能", b: true }, { t: "：充当财团在克罗地亚边境的“免税清关与资金周转漏斗”，便于从亚得里亚海沿岸（如里耶卡港 Rijeka）直卸中国货柜。" }],
      [{ t: "核心联系人", b: true }, { t: "：业务邮箱 " }, { t: "mr.markjelen@gmail.com", c: C.PRIMARY, b: true }, { t: " 为最高决策通道。" }]
    ], fs: 10.5, gap: 10
  });
  foot(s, "🔍", "决策结论", "典型的离岸影子公司。涉及订单签约与收付款时，必须指定具有欧盟 OIB 税号的克罗地亚公司执行。");
}

/* ================= S11 巴尔干协同 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "战略协同与商务博弈", "巴尔干集团跨国协同、转移定价与 ATS 攻防战", "Slide 11 / 23");
  card(s, {
    x: x3(0), y: t, w: w3, h: 4.42, title: "1. 跨国转移定价风险", sub: "财团内部套利把控：", body: [
      "利用波黑低税率截留进口利润，再以低估发票转口至欧盟。",
      "易诱发欧盟海关反倾销（CVD）倒查与增值税补缴风险。",
      [{ t: "ATS对策", b: true, c: C.EMERALD }, { t: "：报关单据严格按真实 FOB 价格规范出具，不配合双重低开阴阳发票。" }]
    ], fs: 10, gap: 8
  });
  card(s, {
    x: x3(1), y: t, w: w3, h: 4.42, title: "2. 品牌与白标 OEM 协议", sub: "杜绝贴牌权属纠纷：", body: [
      "该财团习惯抹除中国工厂品牌，统一喷涂 JKW 标识。",
      [{ t: "ATS对策", b: true, c: C.EMERALD }, { t: "：签署正式 OEM 中性出厂授权协议，但在核心车架大梁隐蔽刻印 ATS 唯一质检钢印，确保售后溯源。" }]
    ], fs: 10, gap: 8
  });
  card(s, {
    x: x3(2), y: t, w: w3, h: 4.42, title: "3. 统一报价与阶梯门槛", sub: "封死比价套利空间：", body: [
      "在 CRM 系统中将 03、06、08 关联至 Mark Jelen 集团母账户。",
      [{ t: "加价阶梯", b: true }, { t: "：1~2 台样品按 1.28 系数坚决不让步；整柜（≥6 台）释放 1.12 加价系数与特种属具赠送权益。" }]
    ], fs: 10, gap: 8
  });
  foot(s, "🛡️", "终极底牌", "坚决主导 FOB 交付或国内拼箱交付，拒绝包办巴尔干境内陆运，彻底规避滞港与二程拖车暴涨风险。");
}

/* ================= S12 BagerTech ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 07", "BagerTech s.r.o. (斯洛伐克) —— 独家品牌代理与重资产服务转型", "Slide 12 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "🥇 正规军路径：独家授权与电商自建", body: [
      [{ t: "企业工商", b: true }, { t: "：BagerTech s.r.o. (IČO: 56802854 | SK2122454026)  |  班斯卡-比斯特里察" }],
      [{ t: "法定代表人", b: true }, { t: "：Erik Riečan（兼执行董事与 100% 股权所有人）" }],
      [{ t: "核心护城河", b: true }, { t: "：中国机械品牌 " }, { t: "HUAYEE（华盛）", c: C.PRIMARY, b: true }, { t: " 与 " }, { t: "TOROS", c: C.PRIMARY, b: true }, { t: " 在斯洛伐克的官方独家总代理商。" }],
      [{ t: "电商闭环", b: true }, { t: "：独立站 bagershop.sk 涵盖主机在线选配、信贷分期（Financovanie）与备件订购。" }]
    ], fs: 10.5, gap: 10
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "🔨 关键风向：大举招聘打造重资产售后基地", body: [
      [{ t: "招聘实锤", b: true }, { t: "：在斯洛伐克招聘巨头 Profesia.sk 发布招聘启事，正在班斯卡-比斯特里察 Sládkovičova 92 筹建大型技术维保中心。" }],
      [{ t: "高薪抢人", b: true }, { t: "：开出 €1,500 欧/月起薪（远超当地中东欧机修均薪），急聘专业的微挖售后技师（Servisný technik）。" }],
      [{ t: "战略脆弱性", b: true }, { t: "：深度绑定 HUAYEE/TOROS，品牌供应链过于单一，急需高品质差异化属具丰富产品库。" }]
    ], fs: 10.5, gap: 10
  });
  foot(s, "🤝", "合作切入点", "避开 HUAYEE 冲突主机，向其新建维修车间定向推销 ATS 锂电全电动堆高车、大吨位油压机及独家定制重型属具。");
}

/* ================= S13 Anton 概况 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 01", "Anton Corral Castiñeira (西班牙) —— 线下工坊运营与线上知识变现", "Slide 13 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "🛠️ 实体工坊大本营：Autos La Finca", body: [
      [{ t: "法律形态", b: true }, { t: "：Empresario Individual (个体工商户)  |  NIF: ES33538320L" }],
      [{ t: "官方注册码", b: true }, { t: "：NRIG: 27010577（加利西亚工业厅正式注册机修厂）" }],
      [{ t: "作业厂区", b: true }, { t: "：Begonte 工业区第一地块（Parcela nº1, 27373 Begonte, Lugo）" }],
      [{ t: "业务范围", b: true }, { t: "：轮胎更换、底盘机电大修、钣金喷漆及二手车整备买卖。" }],
      [{ t: "分销网络", b: true }, { t: "：加盟 OCC Sport Plus 官方零售网络，分销赛车改装配件与底盘强化件。" }]
    ], fs: 10.5, gap: 8
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "💻 线上数字化变现：Mundo Cars Academy", body: [
      [{ t: "知识付费平台", b: true }, { t: "：创建 " }, { t: "mundocarsacademy.es", c: C.PRIMARY, b: true }, { t: " 独立站，全网招募二手车买卖实战学员。" }],
      [{ t: "私域流量反哺", b: true }, { t: "：通过线上车辆评估与买卖课程，为线下车间源源不断导入优质二手车辆整备与维修订单。" }],
      [{ t: "体量测算", b: true }, { t: "：3~6 人精干工坊，年营收约 35~65 万欧元，现金流回流极快，但单次固定资产开支控制在 €8,000 欧以内。" }]
    ], fs: 10.5, gap: 10
  });
  foot(s, "📍", "客户定性", "南欧典型的技术实操派老板，具备极高工坊自主权。对车间提效设备有强劲升级意愿。");
}

/* ================= S14 Anton 合规雷区 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 01", "Anton Corral Castiñeira —— 致命合规雷区：公职人员利益冲突", "Slide 14 / 23");
  danger(s, { x: M, y: t, w: CW, h: 0.92, label: "⚠️ 官方公报核验预警", text: "西班牙《国家官方公报》(BOE) 决议（BOE-A-2025-22037 / BOE-A-2025-13664）明确载明：名为 Anton Corral Castiñeira 的人员通过选拔，拟录用为西班牙国家税务总局（AEAT）税务专员（Cuerpo Técnico de Hacienda）与国家警察！" });
  const y2 = t + 1.06, h2 = 6.16 - y2;
  card(s, {
    x: M, y: y2, w: w2, h: h2, title: "⚖️ 西班牙公职法禁令风险", body: [
      "根据西班牙《公职人员利益冲突法》（Ley 53/1984 de Incompatibilidades），税务官员与警察被绝对禁止从事私人营利性商业活动。",
      "一旦其正式入编，名下 Autos La Finca 实体车间将面临法定义务注销、股权转让或交由家族隐名代持。",
      "若隐瞒公职身份继续从事跨境大宗机械交易，极易遭遇纪律调查与银行账户司法冻结。"
    ], fs: 10.5, gap: 8
  });
  card(s, {
    x: x2, y: y2, w: w2, h: h2, title: "🔒 ATS 隔离风控三大原则", titleColor: C.EMERALD, body: [
      [{ t: "绝对现金清偿", b: true }, { t: "：坚决执行 30% 预付 + 发货前视频验货结清 70%，严禁放任何天数的账期。" }],
      [{ t: "名实对齐开票", b: true }, { t: "：所有单据与发票严格以自雇税号 ES33538320L 出具，合同文本彻底剥离任何个人非商业称谓。" }],
      [{ t: "轻量化推品", b: true }, { t: "：推销 1.5 吨轻型电动堆高车或剪叉升降台（货值 €2,000~€3,500），把单笔资金暴露降至最低。" }]
    ], fs: 10.5, gap: 8
  });
  foot(s, "🛑", "业务员底线", "切勿向买家主动探听公职考试情况，恪守商务边界，单票单结，落袋为安。");
}

/* ================= S15 Isolino ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 09", "Isolino Joaquim Torres Costa (葡萄牙) —— 破产清算与不良资产回收网络", "Slide 15 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "🏗️ 破产清算“资产清道夫”身份", body: [
      [{ t: "登记属性", b: true }, { t: "：葡萄牙北部巴塞卢什个体自雇主体  |  NIF: 195065182" }],
      [{ t: "登记地址", b: true }, { t: "：Rua de Reibão Nº 450, Tamel Santa Leocádia, Barcelos" }],
      [{ t: "司法卷宗记录", b: true }, { t: "：深度卷入葡萄牙知名破产案件（如 \"Luz & Irmão, S.A.\" 以及 \"José Pimentel Nunes & Filhos, SA\" 清算案）。" }],
      [{ t: "核心业务逻辑", b: true }, { t: "：在企业破产拍卖中以极低折价批量竞拍二手重型机械、报废车辆与厂房金属构件。" }]
    ], fs: 10.5, gap: 8
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "⚠️ 供应链捆绑与反洗钱 (AML) 审查", titleColor: C.GOLD, body: [
      [{ t: "绑定回收巨头", b: true }, { t: "：与葡萄牙废旧金属与报废设备巨头 RSA（Reciclagem de Sucatas Abrantina, S.A.）深度绑定。" }],
      [{ t: "业务操作实质", b: true }, { t: "：将拍卖获取的机器拆解分类，金属废料直供 RSA 冶炼厂，尚有残值的配件翻新后再售。" }],
      [{ t: "风控隐患", b: true }, { t: "：不良资产清算伴随高额现金交割与复杂的资产确权瑕疵，是欧洲反洗钱监管的重点监控对象。" }]
    ], fs: 10.5, gap: 8
  });
  foot(s, "🔗", "品类推荐", "坚决不向其推销高价值新机；仅推荐 ATS 耐磨扁平吊装带、钢丝绳索具及重型抓斗，必须 100% 现款结算。");
}

/* ================= S16 JUL-KOM ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 05", "JUL-KOM SP. Z O.O. SP.KOM. (波兰) —— 复合型控股与债务隔离架构", "Slide 16 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "🏛️ 精密多层有限合伙架构设计", body: [
      [{ t: "实体全称", b: true }, { t: "：JUL-KOM SP. Z O.O. SP.K. (KRS: 0000566872 | NIP: 6793113600)" }],
      [{ t: "注册地", b: true }, { t: "：波兰克拉科夫（ul. Kazimierza Siemienowicza 7/25）" }],
      [{ t: "核心操盘人", b: true }, { t: "：Piotr Józef Warchoł（出生于 1952 年，资深商业控制人）" }],
      [{ t: "债务防火墙", b: true }, { t: "：由有限责任公司担任普通合伙人（Komplementariusz），在波兰法律层面完美切断债权人对幕后自然人的无限连带清偿追索权。" }]
    ], fs: 10.5, gap: 8
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "🌐 跨界轻重资产资本运作", body: [
      [{ t: "多行业渗透", b: true }, { t: "：登记为大宗非专业化批发（PKD 46.90.Z），实质投资控股餐饮外卖数字化平台 " }, { t: "nawynosik.pl", c: C.PRIMARY, b: true }, { t: "。" }],
      [{ t: "重资产仓储支撑", b: true }, { t: "：参股控制大型仓储物流企业 " }, { t: "PSP MAGAZYN SP. Z O.O.", c: C.PRIMARY, b: true }, { t: "。" }],
      [{ t: "税务风控焦点", b: true }, { t: "：波兰国家税务总局（KAS）对 Sp.k. 架构跨行业资金调度与利润分配实施严密的反避税（GAAR）审查。" }]
    ], fs: 10.5, gap: 10
  });
  foot(s, "🚆", "渠道赋能", "结合中欧班列直达波兰马拉舍维奇的物流优势，推介重型电动托盘车与高位仓储货架堆高设备。");
}

/* ================= S17 匈牙利双实体 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "重点目标深度拆解 · 02 & 04", "匈牙利双实体对比 —— Loyal-Corner Bau 与 ADM-T Hungary 壳体风险", "Slide 17 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "🏚️ Loyal-Corner Bau Kft（瑙吉考尼饶）", body: [
      [{ t: "统一税号", b: true }, { t: "：HU32815009220  |  地籍编号：hrsz 1839/40" }],
      [{ t: "运营状态", b: true }, { t: "：极度缺乏数字化足迹，无官网、无社媒、无在途招标。" }],
      [{ t: "行业黑幕", b: true }, { t: "：“Bau”代表建筑业。在匈牙利高达 27% 增值税重负下，大量工程分包 Kft 项目竣工后即沦为“休眠洗票壳体”。" }],
      [{ t: "准入结论", b: true }, { t: "：" }, { t: "D 级风险阻断", c: C.ROSE, b: true }, { t: "，坚决不分配核心销售精力。" }]
    ], fs: 10.5, gap: 8
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "📦 ADM-T Hungary Kft.（基什泰莱克）", body: [
      [{ t: "统一税号", b: true }, { t: "：HU32130845  |  注册号：06-09-028369" }],
      [{ t: "地理分布", b: true }, { t: "：挂靠于南部农业小镇临街民房（Kossuth utca 88/A）。" }],
      [{ t: "运作特征", b: true }, { t: "：缺乏独立仓储堆场，属典型的家族资产代持平台或过账中间贸易商。" }],
      [{ t: "准入结论", b: true }, { t: "：" }, { t: "C 级观察名单", c: C.MUTED, b: true }, { t: "，须索要无欠税证明（NAV）且见全款方可发货。" }]
    ], fs: 10.5, gap: 8
  });
  foot(s, "⛔", "避坑铁律", "两家匈牙利实体均存在严重信息不透明，严禁在未见全额前款的情况下投入任何定制生产资源。");
}

/* ================= S18 风险全景 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "全景风险审计", "法律、税务与合规风险全景排查总览", "Slide 18 / 23");
  const dfn = [
    ["公职利益冲突禁令", C.ROSE, ["波及目标：01 西班牙 Anton", "致险因素：国家税务官员/警察编制选拔入围。", "应对底牌：合同主体必须限于企业，实行零账期单票现清。"]],
    ["增值税洗票与休眠", C.GOLD, ["波及目标：02 & 04 匈牙利实体", "致险因素：27% 增值税倒挂诱发空壳买卖发票。", "应对底牌：索取匈牙利税务局 NAV 无欠税清关凭单。"]],
    ["转移定价与暗网反倾销", C.PRIMARY, ["波及目标：03/06/08 巴尔干三合一", "致险因素：非欧盟波黑总装集散，欧盟低报套利。", "应对底牌：报关单证单对齐，拒绝签署阴阳低报发票。"]],
    ["欧盟机械指令 CE 门禁", C.EMERALD, ["波及目标：全体 9 家采购标的", "致险因素：欧盟 2006/42/EC 指令与环保认证。", "应对底牌：全系设备标配正规 CE 证书、欧标电机与全英文手册。"]]
  ];
  dfn.forEach((d, i) => {
    const x = x4(i);
    box(s, x, t, w4, 4.42, C.CARD, C.BORDER, 0.75);
    box(s, x, t, w4, 0.06, d[1]);
    s.addText(d[0], { x: x + 0.20, y: t + 0.22, w: w4 - 0.40, h: 0.56, fontSize: 11.5, bold: true, color: d[1], fontFace: F, margin: 0 });
    s.addText(runs(d[2], 10, C.TEXT, 12), { x: x + 0.20, y: t + 0.86, w: w4 - 0.40, h: 3.40, fontFace: F, valign: "top", margin: 0 });
  });
  foot(s, "📑", "合规红线", "任何出口合同必须内置免责条款，将关税变动、反倾销调查与当地牌照准入责任划归买方。");
}

/* ================= S19 采购画像 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "供应链对位匹配", "目标实体采购画像与 ATS 出海优势品类供给矩阵", "Slide 19 / 23");
  card(s, {
    x: M, y: t, w: w2, h: 4.42, title: "🚢 整柜大宗分销型（S级 / A级）", note: "对应买家：斯洛文尼亚 Top Commerce / 波黑 Top bager / 斯洛伐克 BagerTech", noteColor: C.GOLD, body: [
      [{ t: "采购节拍", b: true }, { t: "：按季度/月度整柜采购（40HQ），对装箱空间利用率极其严苛。" }],
      [{ t: "核心诉求", b: true }, { t: "：动力核心选装（久保田/洋马）、全套微挖属具（破碎锤/液压剪/螺旋钻）。" }],
      [{ t: "ATS 供给对位", b: true }, { t: "：高承重倾斜斗、快换接头、液压破碎锤配件包，以及车间组装微挖所需的 2.5 吨全电动搬运叉车。" }]
    ], fs: 10.5, gap: 10
  });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "🔧 工坊升级与耗材型（B+级 / C级）", note: "对应买家：西班牙 Anton Corral / 波兰 JUL-KOM / 葡萄牙 Isolino", noteColor: C.EMERALD, body: [
      [{ t: "采购节拍", b: true }, { t: "：单台或小批量零散采购（LCL），高度依赖在华集运仓拼箱。" }],
      [{ t: "核心诉求", b: true }, { t: "：紧凑狭窄工位作业、即插即用、耐用免维护。" }],
      [{ t: "ATS 供给对位", b: true }, { t: "：1.5 吨步行式锂电电动堆高车、移动剪叉式高空平台、重型扁平吊装带及发动机移车工装。" }]
    ], fs: 10.5, gap: 10
  });
  foot(s, "🎯", "操盘军规", "杜绝向工坊主报盘大吨位重机，杜绝向整柜进口商推介普通地牛，实现产品与客户属性精准咬合。");
}

/* ================= S20 授信分级 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "商务决策底牌", "客户分类准入模型与授信结算分级策略", "Slide 20 / 23");
  card(s, {
    x: x3(0), y: t, w: w3, h: 4.42, title: "🏆 梯队一：S级战略合作", titleColor: C.GOLD, note: "加价系数 1.10~1.15", noteColor: C.GOLD, body: [
      [{ t: "对象", b: true }, { t: "：Top Commerce / Top bager / Iron Toys" }],
      [{ t: "结算模型", b: true }, { t: "：30% T/T 定金 + 70% 见提单副本付款，或开具不可撤销即期信用证（L/C at sight）。" }],
      [{ t: "服务赋能", b: true }, { t: "：提供 OEM 白标贴牌与定制中性包装，赠送易损件包。" }]
    ], fs: 10, gap: 8
  });
  card(s, {
    x: x3(1), y: t, w: w3, h: 4.42, title: "🥈 梯队二：A/B+级专业直客", titleColor: C.EMERALD, note: "加价系数 1.18~1.25", noteColor: C.EMERALD, body: [
      [{ t: "对象", b: true }, { t: "：斯洛伐克 BagerTech / 西班牙 Anton / 波兰 JUL-KOM" }],
      [{ t: "结算模型", b: true }, { t: "：30% T/T 定金 + 70% 完工视频验机结清后发货。" }],
      [{ t: "服务赋能", b: true }, { t: "：国内拼箱免运费送至指定集运仓，配套 10 秒短视频操作指导。" }]
    ], fs: 10, gap: 8
  });
  card(s, {
    x: x3(2), y: t, w: w3, h: 4.42, title: "⚠️ 梯队三：C/D级冷冻观察", titleColor: C.ROSE, note: "全额前 T/T 现结", noteColor: C.ROSE, body: [
      [{ t: "对象", b: true }, { t: "：匈牙利双实体 / 葡萄牙 Isolino" }],
      [{ t: "结算模型", b: true }, { t: "：100% 前 T/T 款到生产，绝不提供任何垫资与授信敞口。" }],
      [{ t: "服务赋能", b: true }, { t: "：仅提供标准通用现货，拒绝任何非标定制改制投入。" }]
    ], fs: 10, gap: 8
  });
  foot(s, "💰", "唯一利润公式", "FOB USD 价格 = (含税出厂价 RMB / 实时汇率) × 对应系数，留足 1.5% 汇率防震缓冲垫。");
}

/* ================= S21 巴尔干 SOP ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "落地作战指令", "针对巴尔干机械网络（Mark Jelen 集团）的商务攻防 SOP", "Slide 21 / 23");
  card(s, {
    x: x3(0), y: t, w: w3, h: 4.42, title: "Step 1：情报破壁震慑", sub: "首轮建立平视对等话语权：", body: [
      "在沟通中精准提及其实体布局（Logatec 车间、Banja Luka 大仓及 JKW/TK 主销型号）。",
      "不戳穿其同址底牌，但让对方确信 ATS 是深谙欧洲行情的源头重工大厂。"
    ], fs: 10, gap: 8
  });
  card(s, {
    x: x3(1), y: t, w: w3, h: 4.42, title: "Step 2：化解运费阻力", sub: "粉碎高运费弃货借口：", body: [
      [{ t: "直报青岛/宁波出厂净价，报价加注：" }, { t: "around $XXXX FOB (based on current 40HQ load plan)", c: C.PRIMARY }],
      "海运费按船公司订舱实价透明代办，或直接交由其欧洲签约货代承运。"
    ], fs: 10, gap: 8
  });
  card(s, {
    x: x3(2), y: t, w: w3, h: 4.42, title: "Step 3：属具利刃撬动整机", sub: "用高毛利配件撕开采购缺口：", body: [
      "先推当地暴利的“倾斜斗”与“微型液压抓木器”，出厂价仅为其零售价的 35%。",
      "以属具混装集装箱打消买家库存顾虑，顺势锁死后续微挖整机采购。"
    ], fs: 10, gap: 8
  });
  foot(s, "🎯", "幕僚提醒", "Cooper 保持沉稳专业，用装箱排布 CAD 图纸与压力流量参数表对话，速战速决。");
}

/* ================= S22 Anton 破冰 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "落地作战指令", "针对西班牙工坊 (Anton) 及小微直客的即时破冰行动", "Slide 22 / 23");
  box(s, M, t, w2, 4.42, C.CARD, C.BORDER, 0.75);
  box(s, M + 0.20, t + 0.205, 0.095, 0.095, C.WHITE);
  s.addText("📱 移动端单气泡破冰实操话术（Ready-to-Send）", { x: M + 0.40, y: t + 0.13, w: w2 - 0.60, h: 0.28, fontSize: 11.5, bold: true, color: C.WHITE, fontFace: F, margin: 0 });
  box(s, M + 0.22, t + 0.52, w2 - 0.44, 1.70, "0A1420", C.PRIMARY, 1);
  s.addText("\"Hola Antón, vimos tu taller en Begonte. Para mover cajas y motores en espacios justos, este apilador eléctrico de 1.5T entra perfecto entre elevadores. Te paso un video de 10 seg funcionando. ¿Tenéis envío consolidado en China o te cotizamos a Vigo? 👍\"", {
    x: M + 0.36, y: t + 0.62, w: w2 - 0.72, h: 1.50, fontSize: 10, color: C.QUOTE, fontFace: "Consolas", margin: 0, valign: "top"
  });
  s.addText([
    { text: "中文含义", options: { bold: true, color: C.WHITE, fontSize: 10 } },
    { text: "：你好Antón，关注到你们在Begonte的实体工坊。针对狭窄工位搬运发动机与货箱，这台1.5吨紧凑型电动堆高车在举升机之间作业非常灵活。附上10秒实测视频。你们在中国有拼箱集运仓，还是需要我们预估到维戈港？👍", options: { color: C.MUTED, fontSize: 10 } }
  ], { x: M + 0.22, y: t + 2.34, w: w2 - 0.44, h: 1.90, fontFace: F, margin: 0, valign: "top" });
  card(s, {
    x: x2, y: t, w: w2, h: 4.42, title: "🛠️ 人情世故与实操风控指南", body: [
      [{ t: "去 AI 套话", b: true }, { t: "：杜绝“Dear Sir/Madam”或冗长公司介绍，地道西班牙加利西亚工坊口吻沟通。" }],
      [{ t: "视频为王", b: true }, { t: "：仅发送 1 段 10 秒短视频（直观展示狭窄过道升降发动机），不甩上百页 PDF 目录。" }],
      [{ t: "公职免提", b: true }, { t: "：严禁探听公职考试，所有发票开具抬头严格遵循：NIF: ES33538320L。" }]
    ], fs: 10.5, gap: 10
  });
  foot(s, "⏱️", "发送窗口", "锁定西班牙当地工作日 08:30~09:30（北京时间 14:30~15:30），当天触达，当天穿透！");
}

/* ================= S23 免责声明 ================= */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "终极风控防火墙", "法律与技术免责声明专区 (Disclaimers)", "Slide 23 / 23");
  box(s, M, t, CW, 4.42, C.CARD2, C.PRIMARY, 1);
  box(s, M, t, 0.07, 4.42, C.PRIMARY);
  const paras = [
    ["1. 数据时效与溯及力声明", "本尽调报告所采信之商业登记、裁判文书、公报决议及外贸流通数据，严格以北京时间 2026年10月13日 11:19:33 为绝对截断窗口。此基准点之后各目标主体发生的新增股权变更、破产重整申请、公职录用生效或司法纠纷，本报告不承担自动追踪与溯及责任。"],
    ["2. 私人实体数据推算免责", "鉴于西班牙个体工商户（Autónomo）及中东欧私人有限责任公司（d.o.o./s.r.o./Kft）依法不承担强制公开年度财务审计报告之义务，报告中有关其营收规模、采购吨位与工位产能数据系基于场地街景面积、设备标准流转率与同行业供应链模型测算，供内部决策参考，不构成法定资产评估报告。"],
    ["3. 进出口关税与合规归责", "欧盟各成员国海关关税（TARIC）、反倾销附加税（CVD）及增值税（VAT）执行标准存在动态波动，实际通关税率以货物到港时买方报关行报备为据；进出口机械必须加贴 CE 标志并符合欧盟机械指令（2006/42/EC）。"]
  ];
  const items = [];
  paras.forEach((p, i) => {
    items.push({ text: p[0], options: { bold: true, color: C.PRIMARY, fontSize: 10.5, breakLine: true, paraSpaceBefore: i ? 8 : 0, paraSpaceAfter: 2 } });
    items.push({ text: p[1], options: { color: C.TEXT, fontSize: 10.5, breakLine: i < paras.length - 1, paraSpaceAfter: 2 } });
  });
  s.addText(items, { x: M + 0.30, y: t + 0.22, w: CW - 0.60, h: 3.98, fontFace: F, valign: "top", margin: 0 });
  foot(s, "⚖️", "报告生效归档", "本尽职调查案卷全量落盘即时生效，由 ATS International Trading 国际贸易风控委员会归档备查。");
}

pres.writeFile({ fileName: process.argv[2] || "output.pptx" }).then(f => console.log("OK -> " + f));
