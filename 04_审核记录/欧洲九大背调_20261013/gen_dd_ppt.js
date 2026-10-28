// 欧洲九大目标实体商业背调报告 PPT 生成器
// 双源合成：公司背调202610131115.md（v3.0 终审定稿）+ European Entities Due Diligence.md
const pptxgen = require("pptxgenjs");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.author = "ATS INTERNATIONAL TRADING";
pres.title = "欧洲九大目标实体商业背调报告";

const F = "Microsoft YaHei";
const W = 13.333, H = 7.5, M = 0.55, CW = W - M * 2;

const C = {
  NAVY: "1E2761", NAVY_DEEP: "152052", INK: "1F2937", MUTED: "5B6B8C",
  BG: "F7F9FC", ICE: "EAF0FA", ICEBAND: "F2F6FC", LINE: "D7E0F0",
  AMBER: "E8A33D", AMBER_DEEP: "B98322",
  RED: "B23A48", RED_BG: "FBEDEF",
  GREEN: "2E7D5B", WHITE: "FFFFFF"
};

const TOTAL = 27;
let idx = 0;

function shadow() { return { type: "outer", color: "000000", blur: 8, offset: 2, angle: 135, opacity: 0.08 }; }

function footer(s) {
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 7.04, w: CW, h: 0.012, fill: { color: C.LINE } });
  s.addText("ATS INTERNATIONAL TRADING  ·  商务决策机密  ·  仅限内部操盘团队使用", {
    x: M, y: 7.08, w: 9, h: 0.22, fontSize: 8, color: C.MUTED, fontFace: F, margin: 0
  });
  s.addText(String(idx).padStart(2, "0") + " / " + TOTAL, {
    x: W - M - 1.3, y: 7.08, w: 1.3, h: 0.22, fontSize: 8, color: C.MUTED, fontFace: F, align: "right", margin: 0
  });
}

function head(s, part, title, lead) {
  s.background = { color: C.BG };
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.12, h: H, fill: { color: C.NAVY } });
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 0.30, w: 0.12, h: 0.12, fill: { color: C.AMBER } });
  s.addText(part, { x: M + 0.20, y: 0.245, w: 9, h: 0.24, fontSize: 10.5, bold: true, color: C.AMBER_DEEP, fontFace: F, margin: 0 });
  s.addText(title, { x: M, y: 0.55, w: CW, h: 0.58, fontSize: 25, bold: true, color: C.NAVY, fontFace: F, margin: 0 });
  if (lead) s.addText(lead, { x: M, y: 1.14, w: CW, h: 0.30, fontSize: 11, color: C.MUTED, fontFace: F, margin: 0 });
  footer(s);
  return lead ? 1.52 : 1.28;
}

function concl(s, text) {
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 6.30, w: CW, h: 0.82, fill: { color: C.ICE } });
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 6.30, w: 0.07, h: 0.82, fill: { color: C.AMBER } });
  s.addText([
    { text: "本页结论 / 建议   ", options: { bold: true, color: C.AMBER_DEEP, fontSize: 11 } },
    { text: text, options: { color: C.INK, fontSize: 11 } }
  ], { x: M + 0.24, y: 6.30, w: CW - 0.46, h: 0.82, fontFace: F, valign: "middle", margin: 0 });
}

function card(s, o) {
  s.addShape(pres.shapes.RECTANGLE, { x: o.x, y: o.y, w: o.w, h: o.h, fill: { color: C.WHITE }, line: { color: C.LINE, width: 0.75 }, shadow: shadow() });
  s.addShape(pres.shapes.RECTANGLE, { x: o.x, y: o.y, w: 0.06, h: o.h, fill: { color: o.accent || C.NAVY } });
  s.addText(o.title, { x: o.x + 0.22, y: o.y + 0.13, w: o.w - 0.40, h: 0.26, fontSize: 12.5, bold: true, color: C.NAVY, fontFace: F, margin: 0 });
  const fs = o.fs || 10.5;
  let body;
  if (Array.isArray(o.body)) {
    body = o.body.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < o.body.length - 1, fontSize: fs, color: C.INK } }));
  } else {
    body = [{ text: o.body, options: { fontSize: fs, color: C.INK } }];
  }
  s.addText(body, { x: o.x + 0.22, y: o.y + 0.44, w: o.w - 0.40, h: o.h - 0.56, fontFace: F, valign: "top", margin: 0, paraSpaceAfter: 4 });
}

function statCard(s, o) {
  s.addShape(pres.shapes.RECTANGLE, { x: o.x, y: o.y, w: o.w, h: o.h, fill: { color: C.WHITE }, line: { color: C.LINE, width: 0.75 }, shadow: shadow() });
  s.addShape(pres.shapes.RECTANGLE, { x: o.x, y: o.y, w: o.w, h: 0.07, fill: { color: o.accent || C.AMBER } });
  s.addText(o.value, { x: o.x + 0.12, y: o.y + 0.26, w: o.w - 0.24, h: 0.66, fontSize: o.vfs || 21, bold: true, color: C.NAVY, fontFace: F, align: "center", margin: 0 });
  s.addText(o.label, { x: o.x + 0.12, y: o.y + 0.94, w: o.w - 0.24, h: 0.30, fontSize: 10.5, bold: true, color: C.INK, fontFace: F, align: "center", margin: 0 });
  s.addText(o.sub || "", { x: o.x + 0.12, y: o.y + 1.23, w: o.w - 0.24, h: o.h - 1.32, fontSize: 9, color: C.MUTED, fontFace: F, align: "center", margin: 0 });
}

function table(s, headers, rows, o) {
  const fs = o.fs || 9.5;
  const data = [headers.map(h => ({ text: h, options: { fill: { color: C.NAVY }, color: C.WHITE, bold: true, fontSize: fs, align: "left", valign: "middle", margin: [3, 6, 3, 6] } }))];
  rows.forEach((r, i) => {
    data.push(r.map((c, j) => ({
      text: String(c),
      options: {
        fill: { color: i % 2 ? C.ICEBAND : C.WHITE }, color: C.INK, fontSize: fs,
        bold: j === 0 && o.boldFirst === true, align: "left", valign: "middle", margin: [3, 6, 3, 6]
      }
    })));
  });
  s.addTable(data, { x: o.x, y: o.y, w: o.w, colW: o.colW, border: { pt: 0.5, color: C.LINE }, fontFace: F, rowH: o.rowH });
}

/* ============================ S1 封面 ============================ */
idx++;
{
  const s = pres.addSlide();
  s.background = { color: C.NAVY_DEEP };
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.16, h: H, fill: { color: C.AMBER } });
  s.addShape(pres.shapes.RECTANGLE, { x: M + 0.3, y: 1.05, w: 0.14, h: 0.14, fill: { color: C.AMBER } });
  s.addText("ATS INTERNATIONAL TRADING  ·  内部商务情报", { x: M + 0.55, y: 0.99, w: 8, h: 0.26, fontSize: 11, bold: true, color: C.AMBER, fontFace: F, margin: 0 });
  s.addText("欧洲九大目标实体", { x: M + 0.3, y: 1.55, w: 8.6, h: 0.78, fontSize: 38, bold: true, color: C.WHITE, fontFace: F, margin: 0 });
  s.addText("商业背调报告", { x: M + 0.3, y: 2.33, w: 8.6, h: 0.78, fontSize: 38, bold: true, color: C.WHITE, fontFace: F, margin: 0 });
  s.addShape(pres.shapes.RECTANGLE, { x: M + 0.3, y: 3.32, w: 1.5, h: 0.05, fill: { color: C.AMBER } });
  s.addText("西班牙 Anton Corral Castiñeira 纵深尽调  +  匈牙利 / 斯洛文尼亚 / 波兰 / 波黑 / 斯洛伐克 / 克罗地亚 / 葡萄牙 8 家资产池全景穿透", {
    x: M + 0.3, y: 3.55, w: 8.3, h: 0.85, fontSize: 12.5, color: "C3D0EA", fontFace: F, margin: 0
  });
  const meta = [
    ["数据基准", "北京时间 2026-10-13（源文档基准窗口 11:19:33）"],
    ["双源合成", "公司背调202610131115.md（v3.0 终审定稿）× European Entities Due Diligence.md"],
    ["密级", "商务决策机密 · 仅限内部操盘业务团队使用"]
  ];
  meta.forEach((m, i) => {
    const y = 4.62 + i * 0.42;
    s.addText(m[0], { x: M + 0.3, y: y, w: 1.3, h: 0.28, fontSize: 9.5, bold: true, color: C.AMBER, fontFace: F, margin: 0 });
    s.addText(m[1], { x: M + 1.65, y: y, w: 6.9, h: 0.28, fontSize: 9.5, color: "AEBBD6", fontFace: F, margin: 0 });
  });
  // 九宫格
  const gx0 = 9.55, gy0 = 1.55, gs = 0.92, gap = 0.13;
  for (let i = 0; i < 9; i++) {
    const x = gx0 + (i % 3) * (gs + gap), y = gy0 + Math.floor(i / 3) * (gs + gap);
    s.addShape(pres.shapes.RECTANGLE, {
      x, y, w: gs, h: gs, fill: { color: i === 0 ? C.AMBER : "22336F" },
      line: { color: i === 0 ? C.AMBER : "3C4E96", width: 0.75 }
    });
    s.addText("0" + (i + 1), { x, y, w: gs, h: gs, fontSize: 15, bold: true, color: i === 0 ? C.NAVY_DEEP : "9FB4E8", fontFace: F, align: "center", valign: "middle", margin: 0 });
  }
  s.addText("9 家实体  ·  7 个司法管辖区  ·  个体 / Kft. / d.o.o. / s.r.o. / Sp.k.", {
    x: 9.55, y: 4.75, w: 3.3, h: 0.6, fontSize: 9.5, color: "9FB4E8", fontFace: F, align: "center", margin: 0
  });
}

/* ============================ S2 目标对象与用途 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "导读  ·  Report Orientation", "目标对象、报告用途与阅读地图", "本报告由《公司背调202610131115.md》v3.0 终审定稿与《European Entities Due Diligence.md》深度穿透报告双源合成，覆盖 7 个司法管辖区 9 家目标实体。");
  const w3 = (CW - 0.4) / 3;
  const objs = [
    ["01 主目标 · 纵深尽调", "Anton Corral Castiñeira（西班牙·卢戈）", ["个体工坊型商业实体（Autónomo）", "双源已完成工商、司法、采购、合规全维度穿透", "本报告第 4–14 页为主目标专章"]],
    ["02–09 资产池 · 交叉穿透", "中东欧 / 巴尔干 / 南欧 8 家实体", ["匈牙利 2 家、波兰、波黑、斯洛伐克、克罗地亚、葡萄牙、斯洛文尼亚各 1 家", "各国商业登记库 + OSINT 公开情报交叉核验", "本报告第 15–22 页为速查专章"]],
    ["共性主线", "工程机械进出口网络 + 汽车后市场工坊", ["微型挖掘机、翻斗车、滑移装载机、农林机械", "高度集中于中国源头采购的分销与自用客群", "个体工坊型终端用户与区域代理并存"]]
  ];
  objs.forEach((o, i) => {
    card(s, { x: M + i * (w3 + 0.2), y: t, w: w3, h: 1.95, title: o[0], accent: i === 0 ? C.AMBER : C.NAVY, body: [o[1]].concat(o[2]), fs: 10 });
  });
  const w2 = (CW - 0.24) / 2, y2 = t + 2.08;
  card(s, {
    x: M, y: y2, w: w2, h: 2.28, title: "报告用途（四项明确用途）", accent: C.AMBER,
    body: [
      "CRM 建档与 PI 开具：税号 / 地址 / 邮箱 / 控制人结构化录入",
      "供应商准入与采购切入：采购节拍、痛点、切入路径、报价策略",
      "风控设限：结算红线、出口合规、信用与反洗钱边界",
      "管理层汇报：向 Max 呈报九实体「机会 × 风险」全景与行动优先级"
    ], fs: 10.5
  });
  card(s, {
    x: M + w2 + 0.24, y: y2, w: w2, h: 2.28, title: "阅读地图（九大模块 + 资产池附录）", accent: C.NAVY,
    body: [
      "模块一 公司概况 → 模块二 股权与治理 → 模块三 业务与商业模式",
      "模块四 市场与竞争 → 模块五 财务与经营 → 模块六 核心团队",
      "模块七 法律与合规风险 → 模块七 舆情与信用记录 → 模块八 合作策略",
      "资产池附录：8 家速查 + 横向对比矩阵 + 客群分级 + 结论与免责"
    ], fs: 10.5
  });
  concl(s, "本报告以「主目标纵深 + 8 家资产池速查」双轨合成；所有关键字段均附官方登记入口，可回溯取证，决策前须以最新登记状态复核。");
}

/* ============================ S3 决策速览 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "决策速览  ·  Executive Summary", "九实体机会 × 风险总评与三大战略研判", "按「机会等级 × 合规风险」双轴排序：机会集中于巴尔干微挖产业链，风险集中于休眠壳体、转移定价网络与个体灰区。");
  const w4 = (CW - 0.6) / 4;
  const lv = [
    ["S 级 · 战略突破", C.AMBER, "03 TOP COMMERCE（斯洛文尼亚）微挖专业进口批发商；06 Top bager（波黑）巴尔干核心经销商。主推微挖高端属具、快换接头、电动仓储设备。"],
    ["A 级 · 核心代理", "2E7D5B", "07 BagerTech（斯洛伐克）HUAYEE / TOROS 独家代理，自建电商 + 本地维保网络。推介定制属具、液压剪叉台、锂电叉车。"],
    ["B+ 级 · 小微直客", "1E2761", "01 Anton Corral Castiñeira（西班牙）优质小微直客，决策链极短、粘性高。首单锁定 1.5T 堆高车 / 小型剪叉台。"],
    ["限制 / 谨慎", C.RED, "02 Loyal-Corner、04 ADM-T（休眠壳疑点）；05 JUL-KOM（GAAR 审查）；08 IRON TOYS（地址重合）；09 Torres Costa（AML 高危）。"]
  ];
  lv.forEach((l, i) => {
    card(s, { x: M + i * (w4 + 0.2), y: t, w: w4, h: 2.05, title: l[0], accent: l[1], body: l[2], fs: 10 });
  });
  const w3 = (CW - 0.4) / 3, y2 = t + 2.18;
  const jd = [
    ["研判一 · 巴尔干网络已具规模", "Top Commerce（斯洛文尼亚）、Top bager（波黑）与 IRON TOYS（克罗地亚 / 波黑）绝非松散贸易商，而是同一幕后财团构筑的跨国白标 OEM 分销网络：以波黑非欧盟监管洼地为物理集散中心，以斯洛文尼亚、克罗地亚为跳板辐射欧盟腹地。"],
    ["研判二 · 中东欧架构防御化", "JUL-KOM 以 Sp. z o.o. Sp.k. 双层嵌套实现自然人债务完美隔离；匈牙利 Loyal-Corner、ADM-T 则通过休眠保持极低能见度。交易前必须穿透至最终受益人（UBO）级别。"],
    ["研判三 · 个体户复合型危机", "01 Anton 面临公职利益冲突红线，09 Torres Costa 深嵌破产重整与不良资产回收灰区。个体主体尽调重心须从「信用额度」转向「行政纪律审查 + 反洗钱溯源 + 反腐败合规」。"],
  ];
  jd.forEach((j, i) => {
    card(s, { x: M + i * (w3 + 0.2), y: y2, w: w3, h: 2.32, title: j[0], accent: i === 2 ? C.RED : C.NAVY, body: j[1], fs: 10 });
  });
  concl(s, "资源向 03 / 06 / 07 微挖产业链倾斜；01 快速破冰；02 / 04 / 09 设置合规闸门，未补齐官方文件前不进入交易流程。");
}

/* ============================ S4 模块一 基础档案 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块一  ·  公司概况", "01 Anton Corral Castiñeira · 基础档案卡片", "双源合并：主报告 v3.0 登记信息 + 补充文件新增市区地址与知识付费域名；标注 [待核] 项为两源表述差异，须以官方登记为准。");
  const wl = 6.0, wr = 6.0, xr = M + wl + 0.23;
  s.addText("法定身份与登记信息", { x: M, y: t, w: wl, h: 0.28, fontSize: 12.5, bold: true, color: C.NAVY, fontFace: F, margin: 0 });
  table(s, ["字段", "内容"], [
    ["实体全称", "Anton Corral Castiñeira"],
    ["法律类型", "Empresario Individual（Autónomo 个体经营者）"],
    ["存续状态", "正常活跃存续（Activa）"],
    ["税号 NIF", "ES33538320L（部分记录尾号 ***3832）[待核]"],
    ["行业登记", "NRIG: 27010577（加利西亚 RUE 工业及机修企业注册簿）"],
    ["商号", "Taller \"Autos La Finca\" / Accesorios Evolution / Mundo Cars Academy"],
    ["经营者 / UBO", "Antón Corral Castiñeira（100% 持有，无限责任 Ilimitada）"],
    ["联系方式 🔒", "+34 692984884 / alfautomocion@gmail.com（内部使用，外发须脱敏）"]
  ], { x: M, y: t + 0.34, w: wl, colW: [1.75, 4.25], rowH: 0.44, fs: 9.5 });
  s.addText("经营地址与核验入口", { x: xr, y: t, w: wr, h: 0.28, fontSize: 12.5, bold: true, color: C.NAVY, fontFace: F, margin: 0 });
  table(s, ["地址 / 入口", "内容"], [
    ["登记地址", "Av coruña N10/12, 27370 Rabade (Lugo)"],
    ["实际作业基地", "Polígono Industrial de Begonte, Parcela nº1, 27373 Begonte"],
    ["市区地址 [新增]", "Duquesa de Lugo 33 Baixo（卢戈市区）"],
    ["配件展示点", "Lugar O Marco Carral, 27371 Begonte（OCC Sport / Plus 加盟名录）"],
    ["线上入口", "Facebook Autos La Finca；Mundo Cars Academy（mundocarsacademy.es）"],
    ["官方核验", "VIES 税号验真 / 加利西亚 RUE / BOE / Google Maps 卫星定位"]
  ], { x: xr, y: t + 0.34, w: wr, colW: [1.75, 4.25], rowH: 0.44, fs: 9.5 });
  concl(s, "登记址、车间、展示点、市区址四址分立为南欧个体工坊常态；补充文件新增市区址与知识付费域名，建档前须确认开票主址。");
}

/* ============================ S5 模块一 业务矩阵 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块一  ·  公司概况", "业务实质与四大主营板块", "线下重资产维保与线上轻资产知识付费并行：车辆买卖、售后维修与零配件分销深度绑定，构成区域汽车后市场的抗风险闭环。");
  const w2 = (CW - 0.27) / 2, h1 = 2.05;
  const blocks = [
    ["① 重型机修与维保服务", C.NAVY, ["轮胎装配与动平衡", "底盘机械维修", "车辆电路与电控诊断", "钣金喷漆（Carrocería y Pintura）"]],
    ["② 零配件与工装改装件分销", C.NAVY, ["Accesorios Evolution 对接 OCC Sport / OCC Sport Plus 供应链", "越野改装件、专用辅件", "底盘易损件分销", "覆盖区域改装件零售网络"]],
    ["③ 二手机械与车辆贸易", C.NAVY, ["二手车辆、工程作业轻卡 / 面包车", "检测评估、整备翻新与再销售（Compraventa）", "依托本地二手车信息平台获客", "与维保业务形成整备能力互补"]],
    ["④ 知识变现 [补充文件新增]", C.AMBER, ["Mundo Cars Academy 平台（mundocarsacademy.es）", "开展汽车买卖培训课程（Cursos compraventa）", "具备完整隐私政策与法律声明体系", "构建私域流量池，反哺线下二手车交易"]]
  ];
  blocks.forEach((b, i) => {
    card(s, { x: M + (i % 2) * (w2 + 0.27), y: t + Math.floor(i / 2) * (h1 + 0.22), w: w2, h: h1, title: b[0], accent: b[1], body: b[2], fs: 10.5 });
  });
  concl(s, "「线下重资产维保 + 线上轻资产知识付费」复合模式；自用工装升级是其对接中国供应链最自然的第一个进口品类。");
}

/* ============================ S6 模块二 股权与治理 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块二  ·  股权与治理结构", "股权穿透、责任形态与权责矩阵", "单一自然人无限责任主体：无董事会 / 股东会设置（个体形态不适用），采购与资金调度由主理人 100% 终断。");
  const wl = 4.75, wr = 7.25, xr = M + wl + 0.23;
  card(s, {
    x: M, y: t, w: wl, h: 4.55, title: "股权结构与责任边界", accent: C.AMBER,
    body: [
      "股权结构：Empresario Individual → 自然人 Antón Corral Castiñeira 100% 持有并经营",
      "责任形态：Ilimitada 无限责任，以个人资产兜底",
      "治理形态：「老板带技师」精干结构，无董事会 / 监事会",
      "文件未披露 [!]：无股权质押、交叉持股、隐名合伙人记录",
      "风控含义：授信按「个人偿付能力」而非「公司资产负债表」口径评估",
      "严禁远期信用赊销（O/A 60 / 90 天）"
    ], fs: 10.5
  });
  s.addText("核心职能部门与权责划分矩阵", { x: xr, y: t, w: wr, h: 0.28, fontSize: 12.5, bold: true, color: C.NAVY, fontFace: F, margin: 0 });
  table(s, ["角色", "核心职能", "采购决策参与度", "准入把关关键指标"], [
    ["主理人（Antón）", "统揽全局、资金调度与采购立项", "100% 最终决断权", "落地总成本（含海运）、机器耐用度、售后易损件通用性"],
    ["车间机修组", "机械实测、工装夹具组装、维保应用", "技术实质审核（一票否决）", "额定载荷真实度、升降平稳性、欧标电气兼容 220V / 380V 50Hz"],
    ["外部代账（Gestoría）", "审核境外 PI / CI、VAT 税号核验", "财务合规通道", "发票须列明 NIF: ES33538320L、HS Code 归类、支持进项抵扣"],
    ["客户服务 / 销售", "收集维修诉求、二手设备整备工期", "间接需求发起方", "现货交期时效、是否能解决工位瓶颈"]
  ], { x: xr, y: t + 0.34, w: wr, colW: [1.32, 1.85, 1.45, 2.63], rowH: 0.78, fs: 9.5 });
  concl(s, "决策链极短（主理人一言定）但技术把关真实存在——技术资料一次到位可显著缩短成交周期。");
}

/* ============================ S7 模块三 商业模式 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块三  ·  业务与商业模式", "产业链上下游穿透与现金流特征", "上游受多层经销商加价挤压、下游客群稳定现结；中间价差与跨境物流门槛正是 ATS 供应链能力的补位点。");
  const bw = 3.35, bh = 1.62, gap = 0.28;
  const flow = [
    ["上游 · 供应端", C.MUTED, "西班牙本土汽配汽保一级批发商（OCC Sport / OCC Sport Plus）及少量欧洲跨境采买", "进货成本受多层经销商加价挤压 40%~60%"],
    ["本主体 · 经营端", C.NAVY, "机修维保 + 配件分销 + 二手机械整备转售 + 汽车买卖培训", "区域维保客群粘性强，自主施工改装能力完备"],
    ["下游 · 客户端", C.AMBER, "卢戈省 Begonte 工业区及周边林业、石材、农业物流运输车队；当地散户工程车辆维修", "日常维护翻新与整备需求稳定"]
  ];
  flow.forEach((f, i) => {
    const x = M + i * (bw + gap + 0.35);
    s.addShape(pres.shapes.RECTANGLE, { x: x, y: t, w: bw, h: bh, fill: { color: C.WHITE }, line: { color: C.LINE, width: 0.75 }, shadow: shadow() });
    s.addShape(pres.shapes.RECTANGLE, { x: x, y: t, w: bw, h: 0.07, fill: { color: f[1] } });
    s.addText(f[0], { x: x + 0.18, y: t + 0.18, w: bw - 0.36, h: 0.28, fontSize: 12, bold: true, color: C.NAVY, fontFace: F, margin: 0 });
    s.addText(f[2], { x: x + 0.18, y: t + 0.50, w: bw - 0.36, h: 0.62, fontSize: 10, color: C.INK, fontFace: F, margin: 0 });
    s.addText(f[3], { x: x + 0.18, y: t + 1.14, w: bw - 0.36, h: 0.40, fontSize: 9.5, color: C.MUTED, fontFace: F, margin: 0 });
    if (i < 2) s.addText("▶", { x: x + bw + 0.05, y: t + 0.55, w: 0.35, h: 0.4, fontSize: 16, bold: true, color: C.AMBER, fontFace: F, align: "center", margin: 0 });
  });
  const w2 = (CW - 0.24) / 2, y2 = t + 1.85;
  card(s, {
    x: M, y: y2, w: w2, h: 2.76, title: "现金流与资金特征", accent: C.NAVY,
    body: [
      "终端客户维修现结或月结，现金回流周期极短（7~15 天）",
      "账面无大额长期应收款坏账风险",
      "企业自有资金池偏紧，单笔资本开支严格控制在 €3,000~8,000 以内",
      "设备类采购 1~2 年一次；耗材配件每季度小批量补仓",
      "结算习惯：本地 30 天月结或 SEPA 银行转账"
    ], fs: 10.5
  });
  card(s, {
    x: M + w2 + 0.24, y: y2, w: w2, h: 2.76, title: "ATS 供应链补位点", accent: C.AMBER,
    body: [
      "痛点一：从本地分销商拿货被加价 40%~60%，渴望直连源头工厂",
      "痛点二：不懂复杂的国际海运拼箱（LCL）与清关流程",
      "解法一：FOB 中国主要港口 + 可免费送至买家指定在华拼箱仓（水头 / 佛山 / 义乌）",
      "解法二：给出 CIF 维戈（Vigo）/ 希洪（Gijón）到港预估，消除跨境大件恐惧",
      "解法三：配件耗材长尾复购——液压油缸、脚轮、吊装带、环链葫芦"
    ], fs: 10.5
  });
  concl(s, "商业模式痛点清晰且可被 ATS 供应链能力直接对冲——「去中间商价差 + 不用操心的跨境交付」即本客群核心成交逻辑。");
}

/* ============================ S8 模块三 采购历史 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块三  ·  业务与商业模式", "近期采购历史轨迹（2024.10 – 2026.10）", "近 24 个月采购特征以欧洲二级分销调拨 + 小额工业五金进口为主；数据参考西班牙公共采购平台与行业垂直供应渠道。");
  table(s, ["采购时间", "采购品类 / 标的物", "规格参数 / 项目背景", "金额规模", "供货商 / 源头国别", "置信度"], [
    ["2026-05", "工业级移动液压千斤顶与举升工装配件", "3.5T~5T 重型气动液压式，用于车间底盘维保", "€1,800~3,200", "西班牙瓦伦西亚分销商（源头中国）", "中"],
    ["2025-11", "车间物料托盘车及维修作业辅助升降台", "500kg 剪叉平台 + 2.0T 手动搬运车", "€1,500~2,400", "西班牙北部机械五金商行", "中"],
    ["2025-04", "轮胎拆装机辅机与气动扳手消耗件", "欧规防爆电机配气管附件", "€2,000~4,000", "意大利 / 西班牙汽保工具批发商", "高"],
    ["2024-10", "改装悬挂件及重型结构紧固连接件", "越野 / 工程底盘改装，定制规格", "€1,200~2,500", "欧洲专业汽摩配网络（OCC Sport）", "高"]
  ], { x: M, y: t + 0.1, w: CW, colW: [1.05, 2.75, 2.75, 1.35, 2.95, 1.38], rowH: 0.55, fs: 9.5 });
  card(s, {
    x: M, y: t + 2.95, w: CW, h: 1.63, title: "采购行为偏好与节拍总结", accent: C.AMBER,
    body: [
      "频次低但确定性高：设备类采购 1~2 年一次，耗材配件每季度小批量补仓",
      "痛点高度明确：本地分销商加价 40%~60%，渴望源头直采但困于拼箱与清关门槛",
      "结算习惯：本地 30 天月结或 SEPA 转账；首次境外采购必须 30% 预付 + 70% 提单草本 / 发货前视频验货结清"
    ], fs: 10.5
  });
  concl(s, "单笔量级 €1,200~4,000、节拍低频高确定性——报价与备货按「小批量、快响应、易损耗」设计，不做重型大机备货。");
}

/* ============================ S9 模块四 市场与竞争 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块四  ·  市场与竞争", "需求前瞻（2026 Q4 – 2027）与切入路径", "车间扩充与二手工程农用机械整备业务增加，共同构成 2026 Q4 – 2027 的明确采购窗口。");
  const w2 = (CW - 0.27) / 2;
  card(s, {
    x: M, y: t, w: w2, h: 2.1, title: "已明确 / 在途车间升级需求", accent: C.AMBER,
    body: [
      "1.5T~2.0T 紧凑型电动堆高车（升高 1.6m~2.5m）：用于高层货架重型发动机、变速箱及备件托盘垂直搬运",
      "自走式 / 固定式液压剪叉升降台（载荷 500kg~1000kg，平台高度 1.0m~1.5m）：替代老旧不可移动维修台"
    ], fs: 10.5
  });
  card(s, {
    x: M + w2 + 0.27, y: t, w: w2, h: 2.1, title: "业务扩充衍生的潜在采购缺口", accent: C.NAVY,
    body: [
      "10T~20T 气动液压压机（二手工程农用机械整备业务增加配套）",
      "环链电动葫芦（悬臂吊用）",
      "移动式锂电搬运车（代替传统手动地牛，提高工位流转效率）"
    ], fs: 10.5
  });
  card(s, {
    x: M, y: t + 2.32, w: CW, h: 2.28, title: "供应商准入与切入路径推荐", accent: C.GREEN,
    body: [
      "破冰切入点：不要一上来推销数十吨重型大机，直击车间痛点——推荐 1.5T 步行式锂电电动堆高车或双叉式小型液压剪叉升降台",
      "报价杀手锏：直接报 FOB 中国主要港口（并说明可免费送至买家指定的在华拼箱仓），同时给出 CIF 维戈（Vigo）/ 希洪（Gijón）到港预估，消除其对跨境大件海运的恐惧感",
      "支付设计：30% T/T 预付定金 + 70% 生产完成视频验机后付清（发货前结清）"
    ], fs: 10.5
  });
  concl(s, "首单锁定「1.5T 堆高车 / 小型剪叉台」单品突破；FOB + 拼箱仓双选项消除跨境恐惧，忌推重型大机。");
}

/* ============================ S10 模块五 财务与经营 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块五  ·  财务与经营状况", "经营体量与关键财务指标", "西班牙个体经营者（Autónomo）依法无需向商业登记处公开完整财报，以下营收与体量数据为按产能与同业均值反推的估算口径。");
  const sw = (CW - 0.88) / 5;
  const stats = [
    ["3~6 人", "核心作业人员", "老板带技师精干型南欧私人工坊"],
    ["600~1,000 ㎡", "Begonte 独立厂房", "3~4 个独立工位 + 举升机位 + 轮胎专区 + 配件库房"],
    ["€35万~65万", "预估年营业额", "参照 Informa D&B 加利西亚中小企业均值模型"],
    ["7~15 天", "现金回流周期", "现结 / 月结，账面无大额长期应收坏账"],
    ["€3,000~8,000", "单笔资本开支上限", "自有资金池偏紧，严控单笔投入"]
  ];
  stats.forEach((st, i) => {
    statCard(s, { x: M + i * (sw + 0.22), y: t, w: sw, h: 2.0, value: st[0], label: st[1], sub: st[2], vfs: i === 2 ? 18 : 21 });
  });
  card(s, {
    x: M, y: t + 2.2, w: CW, h: 2.4, title: "估算口径与披露说明", accent: C.RED,
    body: [
      "西班牙个体经营者（Autónomo）依法无需向商业登记处（Registro Mercantil）公开披露年度完整财务损益表与资产负债表",
      "本页采购体量与营收数据系根据其车间产能、官方工位登记规模、同行业供应链平均水准反推，供内部商务参考，不构成法定审计报告",
      "风险提示：该主体为个体责任（Ilimitada），以个人资产兜底，抗宏观系统性风险能力较弱",
      "严禁做远期信用赊销（O/A 60 / 90 天）；签约前不得以本页估算数据作为授信依据"
    ], fs: 10.5
  });
  concl(s, "按「小微现金流健康但资本开支受限」设计付款与分批方案；财务数据均为估算口径，签约前不以其做授信依据。");
}

/* ============================ S11 模块六 核心团队 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块六  ·  核心团队", "核心管理层、决策链与沟通风格", "典型南欧实操派技术老板：决策链极短，但技术实质审核由车间工长把持，商务信任建立慢、忠诚度极高。");
  const w3 = (CW - 0.4) / 3;
  const team = [
    ["主理人 · Antón Corral Castiñeira", C.AMBER, ["南欧实操派技术老板，常年驻守车间一线", "亲自统筹业务与配件采购：供应商对接、询价、商务决策", "掌握资金调度与采购立项，100% 最终决断权"]],
    ["车间维修工长", C.NAVY, ["负责工位调度、机械安装、技术图纸与参数验证", "对额定载荷真实度、升降平稳性、欧标电气兼容持技术一票否决", "是技术方案能否过关的实际把关人"]],
    ["兼职财税代账 · Gestoría", C.NAVY, ["负责每季度 IVA 申报与跨境进出口报税", "审核境外商业发票（PI / CI）、VAT 税号核验", "发票须列明 NIF、HS Code 归类，支持进项税抵扣"]]
  ];
  team.forEach((m, i) => {
    card(s, { x: M + i * (w3 + 0.2), y: t, w: w3, h: 2.32, title: m[0], accent: m[1], body: m[2], fs: 10.5 });
  });
  const w2 = (CW - 0.24) / 2, y2 = t + 2.42;
  card(s, {
    x: M, y: y2, w: w2, h: 2.1, title: "沟通风格与谈判偏好", accent: C.GREEN,
    body: [
      "忌繁琐公关套话与长篇大论，偏好 WhatsApp 或平台即时沟通",
      "对实物细节关注度远高于品牌宣传册：钢板厚度、液压泵牌号、电机电压配置、装配视频",
      "前端只给极简确定结论，算透明账、替客户省心清关物流"
    ], fs: 10.5
  });
  card(s, {
    x: M + w2 + 0.24, y: y2, w: w2, h: 2.1, title: "商务信任曲线", accent: C.AMBER,
    body: [
      "建立信任慢：需以实物视频与真实参数反复验证",
      "一旦首单履约顺利且机器好用，忠诚度极高",
      "不会轻易因几美元差价更换供应商——价格战对其效力有限"
    ], fs: 10.5
  });
  concl(s, "决策链极短但技术把关真实存在——技术资料（视频 / 参数 / 铭牌）一次到位，可显著缩短成交周期。");
}

/* ============================ S12 模块七 法律与合规 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块七  ·  法律与合规风险", "合规风险排查：主体侧红线 + 出口侧硬门槛", "补充文件新增「公职人员利益冲突」极高风险项，构成该实体存续的最大系统性风险，接触前必须先核实身份状态。");
  const wl = 7.0, wr = 5.0, xr = M + wl + 0.23;
  card(s, {
    x: M, y: t, w: wl, h: 4.55, title: "主体侧 · 公职身份与利益冲突风险（补充文件新增 · 极高）", accent: C.RED,
    body: [
      "BOE 官方决议（BOE-A-2025-22037 / 13664）显示：同名 Anton Corral Castiñeira 深度参与国家公职人员选拔系统",
      "获批推迟参加 2023 年度 Cuerpo Técnico de Hacienda（西班牙国家税务总局技术官员）选择性培训课程",
      "同名记录还出现在国家警察（Policía Nacional）基础岗位学员录用名单中",
      "西班牙《公职人员利益冲突法》框架下，税务 / 执法体系公职人员被严格禁止从事可能产生利益冲突的私人商业活动，尤其是大宗商品交易、进出口贸易及营利性教育培训",
      "若其最终完成入编仍以个人或隐名合伙人身份维持 Autos La Finca 及 Mundo Cars Academy 运营，将面临严重纪律处分乃至法律制裁",
      "[!] 待核：BOE 记录是否为同一自然人（同名风险），须经专业法律复核"
    ], fs: 10.5
  });
  card(s, {
    x: xr, y: t, w: wr, h: 4.55, title: "出口侧 · ATS 交付合规硬门槛", accent: C.NAVY,
    body: [
      "机械指令：出口升降搬运机械须完全符合欧盟机械指令 2006/42/EC 并加贴 CE 标志",
      "电气兼容：标配 230V / 400V 50Hz 欧规电机及插头",
      "文件交付：英文铭牌与使用说明书",
      "报关税则：HS 编码（如 8427 / 8428）关税与进口增值税由买家当地报关行最终核准",
      "发票要素：须列明 NIF: ES33538320L，支持进项税抵扣",
      "司法与存续：加利西亚法院及 Publicidad Concursal 破产公示系统无公开债务执行或破产清算记录"
    ], fs: 10.5
  });
  concl(s, "主体侧新增「公职利益冲突」极高风险——先核实身份再谈商务；出口侧 CE / 欧规电气 / HS 归类为不可豁免的硬门槛。");
}

/* ============================ S13 模块七 舆情与信用 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块七  ·  舆情与信用记录", "信用记录、公共记录与舆情足迹", "传统信用面干净（无破产 / 失信），但 BOE 公职人事类公开记录构成新型合规红旗，授信须维持「小额 + 预付」底线。");
  const w2 = (CW - 0.24) / 2;
  card(s, {
    x: M, y: t, w: w2, h: 4.55, title: "信用与合规记录（正面）", accent: C.GREEN,
    body: [
      "司法涉诉：加利西亚法院及西班牙司法部破产公示系统（Publicidad Concursal）无公开债务执行或破产清算记录，信誉良好",
      "企业存续：自雇 NIF（ES33538320L）状态正常，税号在西班牙境内可直接开具合法 IVA 增值税发票",
      "行业登记：NRIG 27010577 在加利西亚自治区工业及机修企业官方注册簿（RUE）有效存案",
      "支付习惯：无破产或失信黑名单记录，小额付汇爽快",
      "数字足迹：中高——Facebook 本地企业页活跃；Mundo Cars Academy 站点具备完善隐私政策与法律声明体系"
    ], fs: 10.5
  });
  card(s, {
    x: M + w2 + 0.24, y: t, w: w2, h: 4.55, title: "红旗与待补事项", accent: C.RED,
    body: [
      "公共记录异常：BOE 决议涉国家税务 / 警察系统公职选拔——属行政人事类公开记录，非涉诉或失信，但构成合规红旗",
      "同名风险未排除：BOE 记录与商业主体是否同一自然人尚未证实",
      "[!] 待补：无第三方信用评级分数、无银行资信证明、无公开财务报表",
      "[!] 待补：社保与用工记录、实际雇员规模未获官方文件佐证",
      "风控底线：严禁远期信用赊销（O/A 60 / 90 天）；首单坚持 30% 预付 + 70% 发货前结清"
    ], fs: 10.5
  });
  concl(s, "传统信用面干净但 BOE 公共记录构成新型合规红旗；接触前核实公职身份，授信维持「小额 + 预付 + 不赊销」。");
}

/* ============================ S14 模块八 合作策略 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "模块八  ·  合作策略", "商务谈判策略与三道风控防火墙", "结算红线、运费解绑、技术合规对齐三道防火墙必须同时落地，方可放行首单交易。");
  const w3 = (CW - 0.4) / 3;
  const fw = [
    ["防火墙一 · 结算红线", C.RED, ["坚持 30% T/T 预付定金 + 70% 生产完成视频验机后付清（发货前结清）", "严禁见提单副本后付款，防货物到港滞期买家弃货", "严禁远期信用赊销（O/A 60 / 90 天）"]],
    ["防火墙二 · 运费解绑", C.AMBER, ["重型设备体积大，极力引导交付买家指定在华代理人仓库", "如需 ATS 安排海运，PI 中必须注明：CIF Vigo / Bilbao / Gijón ocean freight subject to shipping line live booking rate", "将跨国长途涨价、目的港滞期及清关风险隔离"]],
    ["防火墙三 · 技术合规对齐", C.NAVY, ["必须标配 CE 证书", "230V / 400V 50Hz 欧规电机及插头", "英文铭牌与使用说明书，随货提供装配视频"]]
  ];
  fw.forEach((f, i) => {
    card(s, { x: M + i * (w3 + 0.2), y: t, w: w3, h: 2.25, title: f[0], accent: f[1], body: f[2], fs: 10.5 });
  });
  card(s, {
    x: M, y: t + 2.48, w: CW, h: 2.1, title: "落地行动第一步（Cooper 执行）", accent: C.GREEN,
    body: [
      "定性：高价值、粘性强、决策链路极短的欧洲本土汽修工坊「金牌直客」",
      "破冰动作：使用西语简短单气泡直接破冰，询问其工坊目前使用的举升机 / 堆高车规格",
      "配套素材：同步发送 1 段 10 秒 1.5T 紧凑型堆高车实操视频切入",
      "发送窗口：锁定买家当地工作日早晨开工时段，避免深夜 / 周末私人时段打扰"
    ], fs: 10.5
  });
  concl(s, "首单小件工装 + 预付款闭环 + 运费动态声明，三道防火墙同时落地方可放行；今日即可发起西语破冰。");
}

/* ============================ S15 资产池主数据总表 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "资产池  ·  客户主数据", "9 家目标实体 CRM 建档级主数据总表", "交叉印证：06 Top bager 邮箱域名与 03 Top Commerce 官网域名一致；08 IRON TOYS 邮箱前缀 markjelen 与 06 负责人同名——网络关联已双向印证。");
  table(s, ["序号", "公司抬头（Denominazione）", "国家", "税号 VAT / Partita IVA", "城市 / 邮编", "联系邮箱"], [
    ["01", "Anton corral castiñeira", "西班牙", "ES33538320L", "Rabade / 27370", "alfautomocion@gmail.com"],
    ["02", "Loyal-Corner Bau Kft", "匈牙利", "HU32815009220", "Nagykanizsa（表载 Budapest [待核]）/ 8800", "—"],
    ["03", "TOP COMMERCE D.O.O.", "斯洛文尼亚", "SI50578367", "Logatec / 1370", "—"],
    ["04", "ADM-T Hungary Kft.", "匈牙利", "HU32130845", "Kistelek / 6760", "—"],
    ["05", "JUL-KOM SP. Z O.O. SP.KOM.", "波兰", "6793113600（NIP）", "Kraków / 30-725", "—"],
    ["06", "Top bager d.o.o.", "波黑", "—（源表未载）", "Banja Luka / 78000", "info@topcommerce.si"],
    ["07", "BagerTech s.r.o.", "斯洛伐克", "SK2122454026", "Banská Bystrica / 97401", "bagertechbb@gmail.com"],
    ["08", "IRON TOYS D.O.O", "克罗地亚", "58881544110（OIB）", "Kalinovica / 10255", "mr.markjelen@gmail.com"],
    ["09", "Isolino Joaquim Torres Costa", "葡萄牙", "195065182（NIF）", "Barcelos / 4750-703", "torrescosta@live.com.pt"]
  ], { x: M, y: t + 0.08, w: CW, colW: [0.68, 3.35, 1.35, 2.35, 2.55, 1.95], rowH: 0.44, fs: 9.5, boldFirst: true });
  concl(s, "9 家主数据可直接录入 CRM 并用于 PI 开具；06 与 03 的邮箱域名重合是巴尔干网络最直观的物证。");
}

/* ============ S16-S22 资产池逐家速查（统一版式） ============ */
function entitySlide(no, name, country, tags, leftTitle, leftBody, rightTitle, rightBody, riskTitle, riskBody, strategyTitle, strategyBody, conclText, riskAccent) {
  idx++;
  const s = pres.addSlide();
  const t = head(s, "资产池  ·  " + no + " " + name + "（" + country + "）", no + " " + name + " · 业务穿透与风险速查", tags);
  const w2 = (CW - 0.27) / 2;
  card(s, { x: M, y: t, w: w2, h: 2.28, title: leftTitle, accent: C.NAVY, body: leftBody, fs: 10.5 });
  card(s, { x: M + w2 + 0.27, y: t, w: w2, h: 2.28, title: rightTitle, accent: C.NAVY, body: rightBody, fs: 10.5 });
  const y2 = t + 2.38;
  card(s, { x: M, y: y2, w: 7.4, h: 2.22, title: riskTitle, accent: riskAccent || C.RED, body: riskBody, fs: 10.5 });
  card(s, { x: M + 7.4 + 0.23, y: y2, w: 4.6, h: 2.22, title: strategyTitle, accent: C.GREEN, body: strategyBody, fs: 10.5 });
  concl(s, conclText);
}

entitySlide("02", "Loyal-Corner Bau Kft", "匈牙利",
  "匈牙利西南部佐洛州瑙吉考尼饶（Nagykanizsa）建筑类有限责任公司；数字足迹极度匮乏，呈现典型中东欧建筑业「休眠壳体」特征。",
  "法定登记信息", [
    "全称：Loyal-Corner Bau Korlátolt Felelősségű Társaság（Kft. 有限责任公司）",
    "注册地：佐洛州瑙吉考尼饶（Nagykanizsa），地籍编号 hrsz 1839/40",
    "税号：HU32815009220",
    "名称含「Bau」→ 业务最初设定为建筑施工、工程分包或建材贸易"
  ],
  "运营轨迹与数字足迹", [
    "除基础属地信息与法定名称外，缺乏任何实质性商业运营轨迹",
    "无官方网站、无数字营销记录、无公共采购参与记录",
    "中东欧小型建筑公司常作为大型基建 / 房地产项目的次级分包商存在",
    "特定项目结束后往往转入休眠状态"
  ],
  "风险判定（高）", [
    "存在沦为增值税过账、成本虚增或劳务派遣洗盘「空壳节点」的风险",
    "匈牙利环境：27% 标准增值税率（欧洲最高）+ 复杂劳工合规",
    "低透明度实体：任何建立商业信用的行为都必须基于深度财务审计"
  ],
  "破冰与风控建议", [
    "风控底线：要求出具匈牙利国家税务与海关局（NAV）无欠税证明（Tax Clearance Certificate）",
    "未取得该证明前，不授信、不赊销、不做账期",
    "业务方向：针对工程项目推介柴油 / 全地形越野叉车及吊装属具"
  ],
  "低透明度休眠壳体——未取得 NAV 无欠税证明前不进入交易流程；业务定位可保留越野叉车与吊装属具推介。");

entitySlide("03", "TOP COMMERCE D.O.O.", "斯洛文尼亚",
  "2024 年新设的工程机械进口与租赁综合体；以极具侵略性的价格战策略 + 重资产售后服务，快速整合下沉市场与紧凑型施工场景。",
  "法定登记与产品矩阵", [
    "设立：2024-06-11 由卢布尔雅那地方法院批准成立",
    "注册地：Obrtna cona Logatec 1, 1370 Logatec；注册号 9684689000；税号 SI50578367",
    "SKD 行业代码 N77.320：建筑机械和设备的租赁与租赁",
    "产品：微型挖掘机（JKW / TK 系列）、微型滑移装载机、微型自卸车、激光清洗设备、升降平台"
  ],
  "定价策略与服务护城河", [
    "TK08（800kg）不含税售价 €5,500；JKW18 ProLine（1800kg）售价 €11,499（选配久保田 Kubota 发动机）",
    "差异化动力配置满足不同层级承包商需求，属具生态丰富（倾斜平整斗、液压破碎锤、螺旋钻机）",
    "服务护城河：一年全面质保 + 基础备件供应 + 达成协议后数小时技师抵达现场",
    "NLB d.d. 企业账户与充沛备件库存 → 背后资金链强大，与远东（推测中国区）OEM 链路通畅"
  ],
  "风险判定（中）", [
    "成立不足两年，处于扩张烧钱期，存在资金链断裂风险",
    "重资产售后投入对初创企业极为罕见，需持续关注其现金流",
    "与波黑 Top bager、克罗地亚 IRON TOYS 产品线高度同质（详见第 20–21 页）"
  ],
  "合作策略（S 级重点分销商）", [
    "推介微挖专用液压属具、工程履带及仓储配套设备",
    "利用其成熟的售后网络，切入备件与易损件长尾供应",
    "交易前核查其新设主体的资金链与付款记录"
  ],
  "S 级重点分销商——产品与售后体系成熟、中国供应链通畅，是属具与仓储设备的最佳切入口；但须核查新设主体资金链。", C.AMBER);

entitySlide("04", "ADM-T Hungary Kft.", "匈牙利",
  "匈牙利南部非核心商业带的低活跃度贸易节点；隐蔽性极高，无实质经营场所展示，常被用作资产代持或中间开票主体。",
  "法定登记信息", [
    "注册地：琼格拉德-乔纳德州基什泰莱克（Kistelek），Kossuth utca 88/A",
    "税号：32130845-2-06；统一企业注册号：06-09-028369",
    "业务标签：农机与轻型建筑机械经销、设备配件维修",
    "周边商业生态以地方性服务业为主（非核心商业带）"
  ],
  "运营轨迹与数字足迹", [
    "公开情报网络中同样缺乏官方网站、产品目录或任何对外商业交互记录",
    "无明显人员招聘动作，仅挂靠一个临街地址",
    "此类 Kft 结构常被用作资产代持平台、家族财富隔离工具",
    "或作为跨国供应链中负责开具发票、截留利润的中间贸易商"
  ],
  "风险判定（高）", [
    "空壳代持疑点：防范跨境洗钱及增值税欺诈牵连",
    "无法从公开渠道判断其是否具备实质性商业履约能力",
    "与 02 Loyal-Corner 同属匈牙利低透明度实体集群"
  ],
  "核查路径与业务建议", [
    "唯一评估途径：向当地法院或注册局调阅年度资产负债表（Mérleg）及电子版损益表",
    "分析流动资产、应收账款与营业收入的匹配度",
    "业务方向：农林两用微挖属具与小型电动堆高机（待财报验证后推进）"
  ],
  "空壳代持疑点实体——未调阅 Mérleg 财报前不评估履约能力；业务推介暂缓至财务验证完成。");

entitySlide("05", "JUL-KOM SP. Z O.O. SP.KOM.", "波兰",
  "本次尽调中顶层法律架构最精密的实体：以 Sp. z o.o. Sp.k. 双层嵌套实现自然人债务完美隔离，实为投资控股与资金归集中心。",
  "法定登记与架构设计", [
    "全称：JUL-KOM SPÓŁKA Z OGRANICZONĄ ODPOWIEDZIALNOŚCIĄ SPÓŁKA KOMANDYTOWA",
    "设立 2015-07-14；ul. Kazimierza Siemienowicza 7/25, 30-725 Kraków",
    "KRS 0000566872；NIP 6793113600；REGON 361999060",
    "架构核心：普通合伙人（Komplementariusz）由有限责任公司担任 → 日常运营与无限连带责任落在有限合伙，但普通合伙人本身为有限责任，切断对最终自然人的债务追索"
  ],
  "UBO 与资本网络", [
    "关键人物：Piotr Józef Warchoł（1952 年生），掌握关键代表权与投票权",
    "PKD 登记代码 46.90.Z：非专业化大宗商品批发贸易",
    "实质角色：投资控股与资金归集中心",
    "跨界参股：NAWYNOSIK.PL SP. Z O.O.（KRS 0000850414，外卖数字平台）+ PSP MAGAZYN SP. Z O.O.（KRS 0000078451，仓储物流）"
  ],
  "风险判定（中高）", [
    "主要风险不在业务违约，而在波兰税务机关（KAS）日益严厉的反避税（GAAR）审查",
    "高风险轻资产互联网 + 低风险重资产仓储物流混合置于有限合伙框架下的税务优化操作",
    "交叉持股结构复杂，利润转移调查风险高"
  ],
  "合作策略（谨慎推进）", [
    "穿透至 UBO Warchoł 级别评估实际偿付能力",
    "利用波兰中欧班列陆运优势，推介免拼箱直达工装产品",
    "业务方向：工业备件、物流周转托盘车、车间工装配件"
  ],
  "债务隔离完美的控股平台——穿透至 UBO 评估；可借中欧班列陆运优势推介免拼箱直达工装，但须关注 KAS 反避税审查连带风险。", C.AMBER);

/* ============ S20 巴尔干网络 · 实体与证据 ============ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "资产池  ·  06 + 08 巴尔干重工进口网络", "Top bager × IRON TOYS · 地址重合与产品克隆证据链", "06 与 08 孤立分析无法看清全貌；横向交叉比对揭示出一个横跨欧盟内外、精密运作的泛巴尔干微型机械进口网络。");
  const w2 = (CW - 0.27) / 2;
  card(s, {
    x: M, y: t, w: w2, h: 1.95, title: "06 Top bager d.o.o.（波黑）", accent: C.NAVY,
    body: [
      "注册于波黑塞族共和国首府巴尼亚卢卡（Banja Luka），Miše Stupara 4, 78000",
      "对外联络电话：+387 65 632 795",
      "产品涵盖微挖、装载机及各类属具，树立专业工程机械进口商形象"
    ], fs: 10.5
  });
  card(s, {
    x: M + w2 + 0.27, y: t, w: w2, h: 1.95, title: "08 IRON TOYS D.O.O（克罗地亚 / 波黑 · 双国籍）", accent: C.NAVY,
    body: [
      "波黑分支：2025-02-26 设立，GVOZDENE IGRAČKE d.o.o.，JIB 4405369900000，MBS 57-01-0053-25",
      "克罗地亚总部：2025-05-08 设立，OIB 58881544110，MBS 081650314，Karlovačka cesta 20, 10255 Gornji Stupnik",
      "控制权：克罗地亚实体由 Mark Jelen + Mark Stražišar 共同控制并任董事；波黑实体由 Mark Jelen 单独任负责人及所有者"
    ], fs: 10.5
  });
  card(s, {
    x: M, y: t + 2.02, w: CW, h: 1.28, title: "决定性证据（三条）", accent: C.RED,
    body: [
      "① 地址绝对重合：IRON TOYS 波黑注册地址（Miše Stupara 4, 78000 Banja Luka）与 Top bager 总部地址字毫不差完全一致",
      "② 产品基因级克隆：JKW10 / JKW12 / JKW18 ProLine、TK08 / TK10 / TK30 / TK40、Dingo TX 1000、SDJK 480Z 与 Top Commerce 型号参数一一对应",
      "③ 信用评级异常：IRON TOYS 波黑分支极短时间获 AAA 级商业评级，克罗地亚分支 AA+ → 庞大过账现金流"
    ], fs: 10.5
  });
  card(s, {
    x: M, y: t + 3.4, w: CW, h: 1.22, title: "商业模式：白标 OEM 分销财团", accent: C.AMBER,
    body: [
      "中国低成本引入通用型工程机械 → 统一定制 JKW 与 TK 标识 → 以巴尼亚卢卡（非欧盟低仓储 / 低税负）为总物流集散中心（Top bager 与 IRON TOYS 波黑分支共管）",
      "再以克罗地亚（IRON TOYS）与斯洛文尼亚（Top Commerce）为跳板实体突破欧盟海关壁垒，将设备辐射至奥地利、意大利等欧盟腹地"
    ], fs: 10.5
  });
  concl(s, "03 / 06 / 08 实为同一财团操盘的网络——合并为集团大客户突破；但交易须合同隔离，拒绝任何关联方过账或第三方付款安排。");
}

/* ============ S21 巴尔干网络 · 定价套利表 ============ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "资产池  ·  06 + 08 巴尔干重工进口网络", "跨国定价套利对照（波黑 KM : 欧元 ≈ 1.95 : 1）", "同一型号在欧盟（斯洛文尼亚）与非欧盟（波黑）两个市场并轨销售，价差与倒挂并存，揭示统一定价权与倾销嫌疑。");
  table(s, ["核心机械型号 / 属具", "Top Commerce（斯洛文尼亚 / 欧盟）", "Top Bager（波黑 / 非欧盟）", "折合欧元与套利分析", "动力与技术配置"], [
    ["微型挖掘机 JKW18 ProLine (1800kg)", "10,290 欧元", "19,999 KM", "约 10,255 欧元（价格高度一致，统一定价权）", "强化液压系统，紧凑型履带"],
    ["微挖 JKW18 ProLine（久保田发动机）", "11,499 欧元", "23,499 KM", "约 12,050 欧元（波黑溢价约 550 欧）", "Kubota 进口引擎加持"],
    ["微型挖掘机 TK08 (800kg)", "5,500 欧元", "10,999 KM", "约 5,640 欧元（基准微差价）", "适用于狭窄庭院及室内拆除"],
    ["滑移装载机 SDJK 480Z", "6,500 欧元", "13,499 KM", "约 6,922 欧元（波黑溢价约 422 欧）", "结构紧凑，强劲负载"],
    ["液压破碎锤", "990 欧元", "1,999 KM", "约 1,025 欧元（配件毛利控制极严）", "混凝土结构高效拆除"],
    ["倾斜平整斗（800 mm）", "550 欧元", "900 KM", "约 461 欧元（波黑配件价格倒挂，有倾销嫌疑）", "地形平整与物料刮涂"]
  ], { x: M, y: t + 0.08, w: CW, colW: [2.7, 2.35, 2.1, 3.0, 2.08], rowH: 0.44, fs: 9.5 });
  card(s, {
    x: M, y: t + 3.25, w: CW, h: 1.35, title: "合规风险研判", accent: C.RED,
    body: [
      "价格高度一致的统一定价权 + 配件价格倒挂 → 存在利用不同实体间频繁关联交易（Transfer Pricing）进行增值税欺诈或利润转移的重大嫌疑",
      "ATS 介入风险：被卷入此类「影子公司」关联交易网络，将面临知识产权流失、倾销反补贴调查（CVD）及增值税连带审查风险"
    ], fs: 10.5
  });
  concl(s, "可作为 S 级战略大客做大宗对接，但必须在合同中明确唯一交易主体、拒绝过账与第三方付款，并保留完整交易凭证。");
}

entitySlide("07", "BagerTech s.r.o.", "斯洛伐克",
  "相较于巴尔干网络的套壳运作，BagerTech 走的是正统品牌深耕路径：独家代理 + 自建电商 + 重资产本地维保。",
  "法定登记与控制人", [
    "注册地：Muškátová 15752/39, Banská Bystrica；IČO 56802854",
    "注册资本：标准的 5,000 欧元",
    "实际控制人兼执行董事：自然人 Erik Riečan",
    "定位：斯洛伐克官方独家经销商（Slovenský oficiálny distribútor）"
  ],
  "商业护城河与扩张信号", [
    "独家代理 HUAYEE（华盛）及 TOROS 两大品牌的微挖与微型运输车（Minidumpre）",
    "依托自建电商平台 Bagershop.sk，建立机器展示、信贷融资（Financovanie）、配件支持与操作培训完整闭环",
    "扩张信号：在 Profesia.sk 以起薪 1,500 欧元/月（远超当地同类技术工种均价）招募售后技师与送货人员，新服务据点位于 Sládkovičova 92",
    "战略转型：由「纯进口倒卖」向「重资产本地维保与技术服务输出」转型"
  ],
  "风险判定（中）", [
    "产品线高度绑定 HUAYEE 与 TOROS，品牌集中度过高",
    "一旦上游供应链断裂或品牌方取消授权，其重资产投入将面临极大闲置沉没风险",
    "单点故障易引发存货积压"
  ],
  "合作策略（A 级核心代理商）", [
    "推介挖掘机定制属具、液压剪叉台及锂电仓储叉车，充实其产品线",
    "借其服务网络扩张，切入备件与售后耗材供应",
    "关注 HUAYEE / TOROS 授权稳定性，作为供应连续性风险指标"
  ],
  "A 级核心代理商——品牌授权与本地维保能力是真实护城河；推介定制属具与锂电叉车，同时监控其上游品牌绑定风险。", C.AMBER);

entitySlide("09", "Isolino Joaquim Torres Costa", "葡萄牙",
  "非阳光化新设备贸易主体：商业痕迹深埋于破产法庭公告、不良资产（NPL）处置与废金属回收供应链底层，属 AML 审计重灾区。",
  "法定登记与业务实质", [
    "NIF 195065182；Rua de Reibão Nº 450, Tamel Santa Leocádia, Barcelos（布拉加区）",
    "业务标签：农林机械与石材搬运个体工坊",
    "与其他阳光化新设备贸易实体不同，其商业痕迹深埋于葡萄牙破产法庭公告与不良资产处置底层",
    "在区域内扮演类似「资产清道夫」的角色"
  ],
  "破产网络与上游绑定", [
    "在葡萄牙知名 \"Luz & Irmão\" 公司破产清算案中，被识别为重要参与方或债权声索方",
    "业务轨迹与 RSA（Reciclagem de Sucatas Abrantina, S.A.）——葡萄牙金属废料与报废机械回收巨头——紧密绑定",
    "底层逻辑：利用地缘关系与法院破产管理人网络，以极低折价从破产企业批量接盘废旧机械、机床或金属废料",
    "经简单拆解翻新后，作为大宗工业原料倒卖给 RSA 等回收冶炼厂赚取中间差价"
  ],
  "风险判定（极高 · 合规红线）", [
    "不良资产处置往往涉及高比例现金交割、复杂的资产确权以及隐蔽的佣金返点",
    "该实体所处商业环境是反洗钱（AML）审计的重灾区",
    "任何跨国资本涉足其供应链，都必须启动最高等级的合规尽调程序"
  ],
  "业务建议（合规前置）", [
    "完成 AML 最高等级尽调后方可接触",
    "任何交易须排除现金交割与第三方代付安排",
    "业务方向：结合 ATS 石材与重工优势，推介不锈钢特种搬运车与大吨位起重吊索"
  ],
  "合规红线最高——启动最高等级 AML 尽调后方可接触；任何交易须排除现金交割与第三方代付，业务推介置于合规放行之后。");

/* ============================ S23 横向对比矩阵 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "综合研判  ·  横向对比", "九实体多维横向对比矩阵", "按「运营透明度」与「核心风险源」双维度横向排序：高透明主体构成机会区，极低透明与个体灰区构成风险区。");
  table(s, ["目标实体", "司法管辖区", "核心产业标签", "运营透明度", "核心合规与系统性风险源"], [
    ["01 Anton Corral Castiñeira", "西班牙", "汽车后市场 / 知识变现", "中高", "极高：国家税务总局 / 警察系统公职候选身份引发的法定利益冲突与兼职禁令"],
    ["02 Loyal-Corner Bau Kft", "匈牙利", "建筑工程 / 分包", "极低", "工程洗票节点或休眠壳公司，资质违规及税务稽查风险"],
    ["03 TOP COMMERCE D.O.O.", "斯洛文尼亚", "重工设备进口 / 租赁", "极高", "2024 年新设，处于扩张烧钱期，资金链断裂风险"],
    ["04 ADM-T Hungary Kft.", "匈牙利", "贸易 / 过账平台", "极低", "典型空壳代持结构，跨境洗钱及增值税欺诈牵连"],
    ["05 JUL-KOM SP. Z O.O. SP.KOM.", "波兰", "投资控股 / 大宗贸易", "高", "复杂交叉持股（外卖平台、仓储）易触发 KAS 反避税及利润转移调查"],
    ["06 Top bager d.o.o.", "波黑", "重工设备进口 / 集散", "高", "深度卷入跨国财团利益网，存在严重转移定价合规瑕疵"],
    ["07 BagerTech s.r.o.", "斯洛伐克", "重工设备品牌代理", "高", "强品牌绑定导致供应链脆弱，单点故障易引发存货积压"],
    ["08 IRON TOYS D.O.O", "克罗地亚 / 波黑", "机械贸易 / 跨境套利", "中", "极高：与 Top bager 共用同一实体地址，涉嫌组建暗网进行资本洗牌"],
    ["09 Isolino J. Torres Costa", "葡萄牙", "不良资产 / 废旧金属", "低", "破产重整交易中资金来源合法性审查与高现金流洗钱（AML）红线"]
  ], { x: M, y: t + 0.08, w: CW, colW: [2.75, 1.55, 2.15, 1.2, 4.58], rowH: 0.46, fs: 9.5, boldFirst: true });
  concl(s, "透明度与风险呈反向分布——高透明的 03 / 06 / 07 为机会区；极低透明的 02 / 04 与个体灰区的 01 / 09 为风险区。");
}

/* ============================ S24 客群分级与行动优先级 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "综合研判  ·  客群分级", "客群分级、行动优先级与三大动作", "按「机会等级 × 合规闸门」分配业务资源：S / A 级重点投入，B+ 级快速破冰，限制级须先过合规闸门。");
  const w3 = (CW - 0.4) / 3;
  const lv = [
    ["S 级 · 战略突破", C.AMBER, ["03 TOP COMMERCE（微挖分销）", "06 Top bager（巴尔干集散）", "主推：微挖高端属具、快换接头、电动仓储物料设备"]],
    ["A 级 · 核心代理", "2E7D5B", ["07 BagerTech（HUAYEE / TOROS 独家代理）", "主推：挖掘机定制属具、液压剪叉台、锂电仓储叉车"]],
    ["B+ 级 · 小微直客", "1E2761", ["01 Anton Corral Castiñeira", "首单：1.5T 堆高车 / 小型剪叉台", "今日即可西语单气泡破冰 + 10 秒实操视频"]]
  ];
  lv.forEach((l, i) => {
    card(s, { x: M + i * (w3 + 0.2), y: t, w: w3, h: 1.86, title: l[0], accent: l[1], body: l[2], fs: 10.5 });
  });
  const w2 = (CW - 0.24) / 2, y2 = t + 1.94;
  card(s, {
    x: M, y: y2, w: w2, h: 1.38, title: "谨慎推进", accent: C.MUTED,
    body: [
      "05 JUL-KOM：Sp.k. 控股平台，利用中欧班列陆运优势推介免拼箱直达工装",
      "08 IRON TOYS：并入 03 / 06 网络统一商务洽谈，提供整柜混装方案"
    ], fs: 10
  });
  card(s, {
    x: M + w2 + 0.24, y: y2, w: w2, h: 1.38, title: "限制 / 禁止（合规闸门）", accent: C.RED,
    body: [
      "02 Loyal-Corner：须取得 NAV 无欠税证明；04 ADM-T：须调阅 Mérleg 年度财报",
      "09 Torres Costa：须完成最高等级 AML 尽调；01 Anton：须先核实公职身份状态"
    ], fs: 10
  });
  card(s, {
    x: M, y: y2 + 1.46, w: CW, h: 1.20, title: "三大执行动作", accent: C.GREEN,
    body: [
      "① 集团突破：将 03 + 06 + 08 合并为一个集团大客户战略突破口，统一接洽微挖属具与电动仓储设备",
      "② 快速破冰：Cooper 今日用西语短消息询问 01 现用举升机 / 堆高车规格，附 10 秒 1.5T 堆高车实操视频",
      "③ 合规闸门：02 / 04 / 09 未补齐官方文件前，一律不进入报价与交易流程"
    ], fs: 9.5
  });
  concl(s, "资源向 03 / 06 / 07 微挖产业链倾斜；01 快速破冰；02 / 04 / 09 设合规闸门，未过闸不报价。");
}

/* ============================ S25 结论与行动建议（深色） ============================ */
idx++;
{
  const s = pres.addSlide();
  s.background = { color: C.NAVY_DEEP };
  s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: 0.16, h: H, fill: { color: C.AMBER } });
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 0.32, w: 0.12, h: 0.12, fill: { color: C.AMBER } });
  s.addText("结论  ·  Conclusions & Actions", { x: M + 0.22, y: 0.265, w: 9, h: 0.24, fontSize: 10.5, bold: true, color: C.AMBER, fontFace: F, margin: 0 });
  s.addText("总体结论与行动建议", { x: M, y: 0.58, w: CW, h: 0.58, fontSize: 25, bold: true, color: C.WHITE, fontFace: F, margin: 0 });
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 1.28, w: CW, h: 0.95, fill: { color: "22336F" } });
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 1.28, w: 0.07, h: 0.95, fill: { color: C.AMBER } });
  s.addText([
    { text: "总体结论   ", options: { bold: true, color: C.AMBER, fontSize: 11.5 } },
    { text: "九实体横跨 7 个司法管辖区，呈「三极分化」：巴尔干微挖分销网络（03 / 06 / 08）是最大机会与最大合规隐患并存区；中东欧架构（05 / 02 / 04）防御化、须穿透至 UBO；个体主体（01 / 09）隐藏行政纪律与 AML 黑天鹅。", options: { color: "DCE5F5", fontSize: 11.5 } }
  ], { x: M + 0.24, y: 1.28, w: CW - 0.5, h: 0.95, fontFace: F, valign: "middle", margin: 0 });
  const w3 = (CW - 0.4) / 3;
  const acts = [
    ["行动一 · 机会侧", ["将 03 / 06 / 08 合并为一个集团大客户战略突破口", "主推微挖高端属具、快换接头、电动仓储物料设备", "07 BagerTech 作为 A 级代理同步推进定制属具"]],
    ["行动二 · 风控侧", ["02 / 04 取得 NAV 无欠税证明与 Mérleg 财报后方可交易", "09 完成最高等级 AML 尽调", "01 先核实公职身份状态，再启动商务接触"]],
    ["行动三 · 执行侧", ["统一套用「30% 预付 + 70% 发货前结清」结算红线", "PI 注明运费动态声明（subject to live booking rate）", "CE 证书、230V / 400V 50Hz 欧规、英文铭牌与说明书齐备"]]
  ];
  acts.forEach((a, i) => {
    const x = M + i * (w3 + 0.2);
    s.addShape(pres.shapes.RECTANGLE, { x: x, y: 2.45, w: w3, h: 3.15, fill: { color: "22336F" } });
    s.addShape(pres.shapes.RECTANGLE, { x: x, y: 2.45, w: w3, h: 0.06, fill: { color: C.AMBER } });
    s.addText(a[0], { x: x + 0.22, y: 2.60, w: w3 - 0.44, h: 0.3, fontSize: 13, bold: true, color: C.WHITE, fontFace: F, margin: 0 });
    s.addText(a[1].map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < a[1].length - 1, fontSize: 10.5, color: "C3D0EA" } })),
      { x: x + 0.22, y: 2.98, w: w3 - 0.44, h: 2.5, fontFace: F, valign: "top", margin: 0, paraSpaceAfter: 6 });
  });
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 5.78, w: CW, h: 0.72, fill: { color: C.AMBER } });
  s.addText([
    { text: "今日可执行   ", options: { bold: true, color: C.NAVY_DEEP, fontSize: 12 } },
    { text: "Cooper 用西语简短单气泡破冰 01 主体，询问其工坊现用举升机 / 堆高车规格，同步发送 1 段 10 秒 1.5T 紧凑型堆高车实操视频。", options: { color: C.NAVY_DEEP, fontSize: 12 } }
  ], { x: M + 0.24, y: 5.78, w: CW - 0.5, h: 0.72, fontFace: F, valign: "middle", margin: 0 });
  s.addShape(pres.shapes.RECTANGLE, { x: M, y: 7.04, w: CW, h: 0.012, fill: { color: "3C4E96" } });
  s.addText("ATS INTERNATIONAL TRADING  ·  商务决策机密  ·  仅限内部操盘团队使用", { x: M, y: 7.08, w: 9, h: 0.22, fontSize: 8, color: "8FA0C4", fontFace: F, margin: 0 });
  s.addText(String(idx).padStart(2, "0") + " / " + TOTAL, { x: W - M - 1.3, y: 7.08, w: 1.3, h: 0.22, fontSize: 8, color: "8FA0C4", fontFace: F, align: "right", margin: 0 });
}

/* ============================ S26 数据来源与免责 ============================ */
idx++;
{
  const s = pres.addSlide();
  const t = head(s, "附则  ·  数据来源与免责声明", "官方核验入口、双源待核项与免责声明");
  const w2 = (CW - 0.27) / 2;
  const src = [
    ["西班牙（01）", ["欧盟 VIES 增值税验真系统", "加利西亚 RUE 工业及机修企业注册簿（oficinavirtualindustria.xunta.gal）", "西班牙国家官方公报 BOE（boe.es）决议", "破产公示系统 Publicidad Concursal", "Mundo Cars Academy（mundocarsacademy.es）"]],
    ["中东欧（02 / 04 / 05 / 07）", ["匈牙利 e-Cégjegyzék、Céginfo、OPTEN、cegtalalo.hu", "波兰国家法院登记网 KRS、rejestr.io、imsig.pl", "斯洛伐克商业登记簿 ORSR、e-creditreform.sk", "NAV 无欠税证明（税务与海关局）"]],
    ["巴尔干（03 / 06 / 08）", ["斯洛文尼亚 AJPES 商事登记簿、bizi.si", "波黑塞族共和国企业登记局（companywall.ba）", "克罗地亚司法部商业登记簿 sudreg.pravosudje.hr（MBS 081650314）", "Top Commerce / Top Bager / Bagershop 官方站点"]],
    ["南欧与其他（09）", ["葡萄牙政府企业门户 eportugal.gov.pt", "葡萄牙税号验真库 nif.pt（NIF 195065182）", "葡萄牙破产重整法庭文件（nunooliveiradasilva.pt）", "Informa D&B 加利西亚中小企业均值模型"]]
  ];
  src.forEach((g, i) => {
    card(s, { x: M + (i % 2) * (w2 + 0.27), y: t + Math.floor(i / 2) * 1.48, w: w2, h: 1.40, title: g[0], accent: C.NAVY, body: g[1], fs: 9 });
  });
  const y2 = t + 2.96;
  card(s, {
    x: M, y: y2, w: w2, h: 1.92, title: "双源冲突与待核项 [!]", accent: C.RED,
    body: [
      "NIF 尾号：ES33538320L vs 部分记录 ***3832",
      "Loyal-Corner 城市：源表载 Budapest vs 补充文件 Nagykanizsa（佐洛州）",
      "OCC Sport vs OCC Sport Plus 加盟名录表述差异",
      "01 主体同名风险：BOE 公职记录是否为同一自然人未证实",
      "06 / 08 与 03 的股权关系：源文档表述为「同一股东网络 / 同一财团」，具体持股比例未披露"
    ], fs: 10
  });
  card(s, {
    x: M + w2 + 0.27, y: y2, w: w2, h: 1.92, title: "法律与技术免责声明", accent: C.MUTED,
    body: [
      "数据时效：以北京时间 2026-10-13（源文档基准窗口 11:19:33）为准，此后变更不在本报告溯及范围",
      "估算免责：西班牙 Autónomo 无需公开财报，营收与采购体量为按产能与同业均值反推，不构成法定审计报告",
      "合规表述：涉公职身份、转移定价、AML 等指控性内容均引自源文件援引的公开情报与登记库，未经独立司法核验，须经专业法律复核",
      "敏感信息：本报告含客户个人联系信息，🔒 仅限内部使用，任何外发须脱敏"
    ], fs: 10
  });
  concl(s, "所有对外承诺与授信决策前，须以最新官方登记状态 + 专业法律复核为准；涉指控性内容不得直接对外引用。");
}

pres.writeFile({ fileName: process.argv[2] || "output.pptx" }).then(f => console.log("OK -> " + f));
