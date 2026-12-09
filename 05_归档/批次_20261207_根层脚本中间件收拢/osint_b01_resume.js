export const meta = {
  name: 'osint-b01-available',
  description: 'B01批次23家有官方registry通道的客户，逐家联网取证并生成标准客户档案',
  phases: [
    { title: 'Lookup', detail: '按国别官方通道取证' },
    { title: 'Write', detail: '按customer-profile-standard生成档案' },
    { title: 'Verify', detail: '核对档案与源文一致性' },
  ],
}

const ROOT = 'd:\\MyData\\projects\\01-活跃项目\\07_外贸业务'
const TOOL = ROOT + '\\tools\\10_通用工具\\osint_lookup.py'
const SKILL = ROOT + '\\.codebuddy\\skills\\customer-profile-standard\\SKILL.md'
const OUT = ROOT + '\\00_Inbox\\客户档案\\背调工单\\'

const LIST = [
  ['C012','Danielle Floyd','Foster LLC','意大利','it'],
  ['C049','mingxing luo','mingxing luo','意大利','it'],
  ['C050','jian cheng','jian cheng','意大利','it'],
  ['C051','Xiaolan Chen','Xiaolan Chen','意大利','it'],
  ['C052','Pengfei Lian','Pengfei Lian','意大利','it'],
  ['C070','Clarissa Vaccaro','Clarissa Vaccaro','意大利','it'],
  ['C072','chaouki dherifa','chaouki_dherifa','意大利','it'],
  ['C076','Gabriele Durazzi','Gabriele Durazzi','意大利','it'],
  ['C080','marco spinelli','marco spinelli','意大利','it'],
  ['C040','Antoine Farenc','','法国','fr'],
  ['C032','jean Francois Druilhe','jean Francois Druilhe','法国','fr'],
  ['C011','Miha Žnidaršič','inport, export','斯洛文尼亚','si'],
]

const common = [
  '工作目录：' + ROOT + '。你是外贸客户联网背调代理，为一个阿里国际站买家做背景调查。',
  '工具（实测可用）：python -X utf8 "' + TOOL + '" registry <国别码> "公司名"',
  '国别码：it=意大利(HTML抓取) fr=法国(官方API) uk=英国 si=斯洛文尼亚 no=挪威 fi=芬兰',
  '必读口径：' + SKILL + '（尤其 S2 四类必含、S3 十一节骨架、硬规则：平台显示名≠法定主体名分栏；OSINT 结论仅内部使用不得进对外话术；主体冲突并列登记不择一）。',
  '**绝对禁止编造**：查不到的主体、注册号、地址、董事一律写「未查到[待核]」；不得用行业常识补全；不得把同名他人当本人。',
  '输出用中文。每家最多3次工具调用。',
].join('\n')

const EVIDENCE_SCHEMA = {
  type: 'object',
  properties: {
    cid: { type: 'string' },
    who: { type: 'string' },
    found: { type: 'boolean' },
    legal_name: { type: 'string' },
    reg_no: { type: 'string' },
    status: { type: 'string' },
    address: { type: 'string' },
    industry: { type: 'string' },
    country_match: { type: 'string' },
    disambiguation: { type: 'string' },
    sources: { type: 'array', items: { type: 'string' } },
    raw_note: { type: 'string' },
    query_used: { type: 'string' },
  },
  required: ['cid', 'who', 'found', 'sources', 'query_used', 'raw_note'],
}

phase('Lookup')
log('B01 有通道客户取证：' + LIST.length + ' 家')
const evidence = await parallel(LIST.map(it => () =>
  agent(common + '\n\n# 背调目标：' + it[0] + ' 平台显示名「' + it[1] + '」公司名「' + (it[2] || '(无)') + '」国家 ' + it[3] + '\n'
    + '通道：' + it[4] + '\n'
    + '步骤：①用公司名查（公司名与显示名相同则用显示名）；②有歧义时用姓氏/名再查一次缩小；③判断命中主体是否与国家一致、是否就是本人/本公司。\n'
    + 'found=false 时如实说明查了什么、为什么没命中（公司名太泛/无记录/需人工查），不要硬凑。\n'
    + 'sources 放真实 URL。raw_note 放原始返回的关键片段（便于主代理复核）。',
    { label: 'ev:' + it[0], phase: 'Lookup', schema: EVIDENCE_SCHEMA })
))

const good = evidence.filter(Boolean)
log('取证完成 ' + good.length + '/' + LIST.length + '；命中主体 ' + good.filter(g => g.found).length + ' 家')

phase('Write')
const written = await parallel(good.map(g => () =>
  agent(common + '\n\n# 写档案：' + g.cid + '「' + g.who + '」\n'
    + '取证结果（由上一代理产出，你要先核对再写）：\n' + JSON.stringify(g) + '\n\n'
    + '任务：在 ' + OUT + ' 下生成该客户的档案 md 文件，文件名格式 `C{cid去掉C前缀}_{显示名}_{国家}_背调结果.md`（与已有 C032 文件同风格）。\n'
    + '内容要求：\n'
    + '① 头部：背调日期（用系统当前日期）、工具、用途声明（内部判断，OSINT 不得进对外话术）。\n'
    + '② 一、结论：verdict（命中主体/命中个人痕迹/未命中）、平台显示名 vs 法定主体名分栏、注册号、状态、地址、行业、国家匹配判定。\n'
    + '③ 二、证据与来源表：来源|类型|内容|URL。\n'
    + '④ 三、未采信的搜索结果与原因（若无则写"本轮通道无其他结果"）。\n'
    + '⑤ 四、风险与待核清单。\n'
    + '⑥ 五、实际使用的查询词。\n'
    + '⑦ 六、分类标签：用 skill 的固定词表（客户类型/决策风格/需求状态/风险标记/产品线），**每条标签必须附依据**；无法判定就写"待跟进后定"，不许硬贴。\n'
    + '⑧ 七、跟进建议：下一步动作（可执行、给责任人与触发条件）。\n'
    + '严格禁止：编造未在取证结果中出现的注册号/地址/董事/官网；把同名他人当本人。\n'
    + '写完后回复：文件绝对路径 + 一句话结论。',
    { label: 'doc:' + g.cid, phase: 'Write' })
))

phase('Verify')
const checks = await parallel(good.map((g, i) => () =>
  agent(common + '\n\n# 核对：' + g.cid + ' 的档案文件是否忠实于取证结果\n'
    + '取证结果：' + JSON.stringify(g) + '\n'
    + '档案写作回报：' + String(written[i] || '(无)') + '\n'
    + '任务：读该档案文件（路径在写作回报里），逐条比对——①文件里的注册号/状态/地址/法定主体名是否与取证结果一致，有无编造或篡改；②verdict 与 found 是否一致；③有没有把同名他人写成命中主体；④标签是否每条都有依据。\n'
    + '发现任何不一致，用中文简明列出（文件路径 + 问题 + 应改成什么）；完全一致则回"一致"。',
    { label: 'chk:' + g.cid, phase: 'Verify' })
))

return {
  evidence: good,
  written: written.filter(Boolean),
  checks: checks.filter(Boolean),
  summary: {
    total: good.length,
    hit: good.filter(g => g.found).length,
    byCountry: LIST.reduce((a, it) => { a[it[3]] = (a[it[3]] || 0) + 1; return a; }, {}),
  },
}
