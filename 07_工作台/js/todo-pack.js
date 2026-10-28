'use strict';
/*
 * 待办包（按项目记忆 project/*.md 于 2026-10-07 汇总）
 * 用法：待办页点「载入 10/07 待办包」→ 按标题幂等合并，不覆盖已有待办、不动已完成项
 * 数据源：00_Inbox/20261007_AssetForge-AU_*.md 复核节 + memory/ 各 project 条目
 * ============================================================ */
const TODO_PACK_20261007=[
  /* —— AssetForge-AU（Deal 5，最高优先，明早即发） —— */
  {t:'【AssetForge】07:30 发 Jayson 正式报价邮件 $695（NRE450+样机190+DDP55）',due:'2026-10-08',prio:'high',k:'AssetForge Australia'},
  {t:'【AssetForge】web-verify：ACMA RCM 对研发样机/进口电气产品的责任与豁免口径（禁凭记忆断言）',due:'2026-10-07',prio:'high',k:'AssetForge Australia'},
  {t:'【AssetForge】web-verify：澳洲 GST 低值商品门槛 A$1,000 与 CI 申报 $190 的合规性',due:'2026-10-07',prio:'high',k:'AssetForge Australia'},
  {t:'【AssetForge】客户回复 Go ahead / 收款后，再向淘宝「众石云联」下单（¥2,500 已议定、5 天交付）—— 先不催报价、不画饼',due:'2026-10-09',prio:'low',k:'AssetForge Australia'},
  {t:'【AssetForge】PI 定稿：$695 三段拆分 + 认证费不含条款 + 交期写明「收到全款后起算」',due:'2026-10-08',prio:'mid',k:'AssetForge Australia'},
  {t:'【AssetForge】支付通道二选一：阿里信保在线订单 vs 公司美金 T/T（需阿里卖家账号权限）',due:'2026-10-08',prio:'mid',k:'AssetForge Australia'},
  {t:'【AssetForge】报价口径统一为国内成本 ¥3,020~3,750（消灭 ¥3,100 / ¥2,800 两套口径）',due:'2026-10-08',prio:'mid',k:'AssetForge Australia'},
  {t:'【AssetForge】报价发出 24h 未回 → WhatsApp 短气泡跟进（勿轰炸）',due:'2026-10-09',prio:'mid',k:'AssetForge Australia'},
  {t:'【AssetForge】样机到手：拍照+录像发 WhatsApp 供客户验收，随后转 DDP 发出',due:'2026-10-20',prio:'mid',k:'AssetForge Australia'},
  {t:'【AssetForge】建档：并入 03_distilled/02_客户档案.md + ats_master.json（须 Cooper 先同意再动主数据）',due:'2026-10-09',prio:'low',k:'AssetForge Australia'},

  /* —— 在跟老单 —— */
  {t:'【意大利双线】复核泊航两价是否已过期 + 电驱 UN3171 危货方案（Liliana CIF 那不勒斯 / Patrick 全电动 DDP）',due:'2026-10-12',prio:'high',k:''},
  {t:'【Deal 4 哥伦比亚】Fabián 二开线索跟进：变频器 + 电动葫芦',due:'2026-10-09',prio:'mid',k:''},
  {t:'【Deal 3 美国光伏】两个未解阻塞推进：RFQ 主体≠买办机构、$/W 无工厂托底',due:'2026-10-13',prio:'mid',k:''},
  {t:'【三德产品册】意语本地化 v5 落版后剩余批次校对',due:'2026-10-14',prio:'low',k:''},
  {t:'【上架线】ATS-CHB 压板 v6 / ATS-SR 展示架 v1：跟三德询证与承重依据',due:'2026-10-13',prio:'mid',k:''},
  {t:'【FT-1500】三条待工厂确认项：层数「一层」矛盾 / 冷却辊「320」存疑 / 柳丰英文名未证实',due:'2026-10-10',prio:'low',k:''},

  /* —— 内部合规与卫生 —— */
  {t:'【合规】清理 10-04 / 10-05 逾期旧待办（含那条标题串行污染的脏数据，手动删）',due:'2026-10-08',prio:'mid',k:''},
  {t:'【合规】对外头衔统一 Technical Sales Director，销号旧记忆里的 Technical Sales 冲突条目',due:'2026-10-08',prio:'low',k:''}
];
ACTIONS['todo.loadPack']=()=>{
  let n=0;
  TODO_PACK_20261007.forEach(p=>{
    if(S.todos.some(x=>x.title===p.t))return;      // 幂等：同标题不重复导入
    S.todos.push({id:uid('td'),title:p.t,due:p.due,prio:p.prio,custId:'',done:false,doneAt:''});
    n++;
  });
  saveState();refreshTodoChips();refreshTodoList();renderRemind();
  toast(n?('已载入待办包，新增 '+n+' 条'):'待办包内容均已存在，无需重复载入',n?'ok':'warn');
};