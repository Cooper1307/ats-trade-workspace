'use strict';
/*
 * CRM：询盘登记 + 客户跟进

 * ============================================================ */
const STATUS_CLS={'新询盘':'b-blue','已回复':'b-teal','已报价':'b-amber','打样中':'b-violet','待付款':'b-orange','已成交':'b-green','已丢单':'b-gray','暂停':'b-gray'};
const GRADE_CLS={A:'b-red',B:'b-amber',C:'b-blue',D:'b-gray'};
function flagOf(country){
  if(!country)return '';
  const m=SEED.markets.filter(x=>String(country).indexOf(x.country)>=0||x.country.indexOf(String(country))>=0)[0];
  return m?m.flag:'🌐';
}
function custOf(id){return S.customers.filter(c=>c.id===id)[0]}
let crmF={month:todayStr().slice(0,7),status:'',grade:'',q:'',cq:'',cg:''};
function monthOf(d){return String(d||'').slice(0,7)}
function inquirySet(){return S.inquiries.filter(x=>monthOf(x.date)===crmF.month)}
function inquiryFiltered(){
  return inquirySet().filter(x=>{
    if(crmF.status&&x.status!==crmF.status)return false;
    if(crmF.grade&&x.grade!==crmF.grade)return false;
    if(crmF.q){
      const k=crmF.q.toLowerCase();
      const hay=((x.customer||'')+(x.country||'')+(x.category||'')+(x.note||'')+(x.channel||'')).toLowerCase();
      if(hay.indexOf(k)<0)return false;
    }
    return true;
  }).sort((a,b)=>(b.date||'').localeCompare(a.date||''));
}
function customerFiltered(){
  return S.customers.filter(c=>{
    if(crmF.cg&&c.grade!==crmF.cg)return false;
    if(crmF.cq){
      const k=crmF.cq.toLowerCase();
      const hay=((c.company||'')+(c.contact||'')+(c.country||'')+(c.note||'')+(c.source||'')).toLowerCase();
      if(hay.indexOf(k)<0)return false;
    }
    return true;
  }).sort((a,b)=>{
    const da=a.nextAt||'9999-99-99',db=b.nextAt||'9999-99-99';
    if(da!==db)return da.localeCompare(db);
    return (b.lastAt||'').localeCompare(a.lastAt||'');
  });
}
RENDER.crm=function(){
  $('#tab-crm').innerHTML=
   '<div class="grid2" style="gap:14px;align-items:start">'
  +'<div class="card">'
    +'<div class="card-hd"><div class="card-tt">📋 询盘登记与记录</div>'
      +'<div class="card-tools">'
      +'<input type="month" class="input" style="width:140px" data-chg="crm.month" value="'+esc(crmF.month)+'">'
      +'<select class="select" style="width:auto" data-chg="crm.f.status"><option value="">全部状态</option>'+SEED.statuses.map(s=>'<option '+(crmF.status===s?'selected':'')+'>'+s+'</option>').join('')+'</select>'
      +'<select class="select" style="width:auto" data-chg="crm.f.grade"><option value="">全部等级</option>'+SEED.grades.map(g=>'<option '+(crmF.grade===g?'selected':'')+'>'+g+'</option>').join('')+'</select>'
      +'<input class="input" style="width:130px" placeholder="搜索客户/产品" data-inp="crm.q" value="'+esc(crmF.q)+'">'
      +'<button class="btn sm" data-act="inq.csv">导出 CSV</button>'
      +'<button class="btn sm primary" data-act="inq.new">+ 新增询盘</button>'
      +'</div></div>'
    +'<div class="card-bd" style="padding-top:10px"><div id="inqStats" class="row nb mb12" style="gap:8px"></div>'
      +'<div class="scrollx"><table class="tbl"><thead><tr>'
      +'<th>日期</th><th>客户</th><th>渠道</th><th>产品</th><th>数量</th><th>目标价</th><th>等级</th><th>状态</th><th>下次跟进</th><th></th>'
      +'</tr></thead><tbody id="inqTbody"></tbody></table></div>'
    +'</div>'
  +'</div>'
  +'<div class="card">'
    +'<div class="card-hd"><div class="card-tt">👥 客户跟进</div>'
      +'<div class="card-tools">'
      +'<select class="select" style="width:auto" data-chg="crm.f.cg"><option value="">全部等级</option>'+SEED.grades.map(g=>'<option '+(crmF.cg===g?'selected':'')+'>'+g+'</option>').join('')+'</select>'
      +'<input class="input" style="width:130px" placeholder="搜索客户/国家" data-inp="crm.cq" value="'+esc(crmF.cq)+'">'
      +'<button class="btn sm primary" data-act="cust.new">+ 新增客户</button>'
      +'</div></div>'
    +'<div class="card-bd" style="padding-top:10px"><div id="custList" class="col" style="gap:8px"></div></div>'
  +'</div>'
  +'</div>';
  refreshInquiry();
  refreshCustomers();
};
function refreshInquiry(){
  const set=inquirySet(),rows=inquiryFiltered();
  const stat=(v,l)=>'<div class="kpi"><div class="v num">'+v+'</div><div class="l">'+l+'</div></div>';
  const deal=set.filter(x=>x.status==='已成交').length;
  const rate=set.length?Math.round(deal/set.length*100):0;
  const box=$('#inqStats');
  if(box)box.innerHTML=stat(set.length,'本月询盘')+stat(set.filter(x=>x.status==='已报价').length,'已报价')
    +stat(set.filter(x=>x.status==='打样中').length,'打样中')+stat(deal,'已成交')+stat(rate+'%','转化率')
    +stat(set.filter(x=>x.grade==='A').length,'A 级需求');
  const tb=$('#inqTbody');if(!tb)return;
  tb.innerHTML=rows.length?rows.map(x=>{
    const overdue=x.nextAt&&x.nextAt<=todayStr()&&x.status!=='已成交'&&x.status!=='已丢单';
    return '<tr>'
    +'<td class="num">'+esc(x.date||'')+'</td>'
    +'<td>'+flagOf(x.country)+' <b>'+esc(x.customer||'-')+'</b><div class="xs muted">'+esc(x.country||'')+'</div></td>'
    +'<td class="xs">'+esc(x.channel||'')+'</td>'
    +'<td class="xs">'+esc(x.category||'')+'</td>'
    +'<td class="xs">'+esc(x.qty||'')+'</td>'
    +'<td class="xs num">'+esc(x.price?((x.currency||'USD')+' '+x.price):'')+'</td>'
    +'<td><span class="b '+(GRADE_CLS[x.grade]||'b-gray')+'">'+esc(x.grade||'-')+'</span></td>'
    +'<td><span class="b '+(STATUS_CLS[x.status]||'b-gray')+'">'+esc(x.status||'-')+'</span></td>'
    +'<td class="xs num">'+(x.nextAt?(overdue?'<span class="b b-red">'+esc(x.nextAt)+'</span>':esc(x.nextAt)):'')+'</td>'
    +'<td class="act"><button class="btn sm ghost" data-act="inq.edit" data-id="'+x.id+'">编辑</button>'
      +'<button class="btn sm ghost" data-act="inq.tocus" data-id="'+x.id+'">转客户</button>'
      +'<button class="btn sm ghost danger" data-act="inq.del" data-id="'+x.id+'">删</button></td>'
    +'</tr>';
  }).join(''):'<tr><td colspan="10"><div class="empty">本月暂无询盘记录，点右上「+ 新增询盘」开始记录</div></td></tr>';
}
ACTIONS['crm.month']=(ds,el)=>{crmF.month=el.value||todayStr().slice(0,7);refreshInquiry()};
ACTIONS['crm.f.status']=(ds,el)=>{crmF.status=el.value;refreshInquiry()};
ACTIONS['crm.f.grade']=(ds,el)=>{crmF.grade=el.value;refreshInquiry()};
ACTIONS['crm.f.cg']=(ds,el)=>{crmF.cg=el.value;refreshCustomers()};
ACTIONS['crm.q']=(ds,el)=>{crmF.q=el.value;refreshInquiry()};
ACTIONS['crm.cq']=(ds,el)=>{crmF.cq=el.value;refreshCustomers()};
function countryDatalist(){
  return '<datalist id="ctryList">'+SEED.markets.map(m=>'<option value="'+esc(m.country)+'">').join('')+'</datalist>';
}
function customerDatalist(){
  return '<datalist id="custList2">'+S.customers.map(c=>'<option value="'+esc(c.company)+'">').join('')
    +S.customers.filter(c=>c.contact).map(c=>'<option value="'+esc(c.contact)+'">').join('')+'</datalist>';
}
function inquiryForm(x){
  const isNew=!x;
  const o=x||{id:uid('i'),date:todayStr(),customer:'',country:'',channel:'阿里国际站询盘',category:'',grade:'C',qty:'',price:'',currency:'USD',status:'新询盘',nextAt:'',note:'',custId:''};
  openModal({title:isNew?'新增询盘':'编辑询盘',size:'lg',
    body:countryDatalist()+customerDatalist()
      +'<div class="grid3">'
      +'<div class="fld"><span class="lb">询盘日期</span><input class="input" type="date" id="iDate" value="'+esc(o.date)+'"></div>'
      +'<div class="fld"><span class="lb">客户（公司或联系人）</span><input class="input" id="iCust" list="custList2" value="'+esc(o.customer)+'" placeholder="可输入新客户"></div>'
      +'<div class="fld"><span class="lb">国家 / 地区</span><input class="input" id="iCountry" list="ctryList" value="'+esc(o.country)+'"></div>'
      +'</div>'
      +'<div class="grid3 mt8">'
      +'<div class="fld"><span class="lb">来源渠道</span><select class="select" id="iChannel">'+SEED.channels.map(c=>'<option '+(o.channel===c?'selected':'')+'>'+c+'</option>').join('')+'</select></div>'
      +'<div class="fld"><span class="lb">产品品类</span><select class="select" id="iCat"><option value="">未指定</option>'+SEED.categories.map(c=>'<option '+(o.category===c?'selected':'')+'>'+c+'</option>').join('')+'</select></div>'
      +'<div class="fld"><span class="lb">需求等级</span><select class="select" id="iGrade">'+SEED.grades.map(g=>'<option value="'+g+'" '+(o.grade===g?'selected':'')+'>'+g+' — '+SEED.gradeTip[g]+'</option>').join('')+'</select></div>'
      +'</div>'
      +'<div class="grid3 mt8">'
      +'<div class="fld"><span class="lb">数量 / 规格</span><input class="input" id="iQty" value="'+esc(o.qty)+'" placeholder="如 2 台 / 350kg-1.3m"></div>'
      +'<div class="fld"><span class="lb">客户目标价</span><input class="input" id="iPrice" value="'+esc(o.price)+'" placeholder="如 210"></div>'
      +'<div class="fld"><span class="lb">币种</span><select class="select" id="iCur">'+['USD','CNY','EUR','GBP','AED'].map(c=>'<option '+(o.currency===c?'selected':'')+'>'+c+'</option>').join('')+'</select></div>'
      +'</div>'
      +'<div class="grid3 mt8">'
      +'<div class="fld"><span class="lb">当前状态</span><select class="select" id="iStatus">'+SEED.statuses.map(s=>'<option '+(o.status===s?'selected':'')+'>'+s+'</option>').join('')+'</select></div>'
      +'<div class="fld"><span class="lb">下次跟进日期</span><input class="input" type="date" id="iNext" value="'+esc(o.nextAt)+'"></div>'
      +'<div class="fld"><span class="lb">关联客户档案</span><select class="select" id="iLink"><option value="">不关联</option>'+S.customers.map(c=>'<option value="'+c.id+'" '+(o.custId===c.id?'selected':'')+'>'+esc(c.company)+'</option>').join('')+'</select></div>'
      +'</div>'
      +'<div class="fld mt8"><span class="lb">备注（需求要点 / 报价口径 / 风险）</span><textarea class="textarea" id="iNote" placeholder="如：单位口径必须锁死（磅 vs 吨）；报价含木箱">'+esc(o.note)+'</textarea></div>',
    foot:'<button class="btn" data-mclose>取消</button><button class="btn primary" id="iSave">保存</button>',
    onOpen:root=>{
      root.querySelector('#iSave').onclick=()=>{
        const g=s=>{const el=root.querySelector(s);return el?el.value.trim():''};
        o.date=g('#iDate')||todayStr();o.customer=g('#iCust');o.country=g('#iCountry');
        o.channel=g('#iChannel');o.category=g('#iCat');o.grade=g('#iGrade');
        o.qty=g('#iQty');o.price=g('#iPrice');o.currency=g('#iCur');o.status=g('#iStatus');
        o.nextAt=g('#iNext');o.custId=g('#iLink');o.note=g('#iNote');
        if(!o.customer){toast('请填写客户名','bad');return}
        if(isNew)S.inquiries.push(o);
        saveState();refreshInquiry();root.remove();toast(isNew?'询盘已登记':'已更新','ok');
      };
    }});
}
ACTIONS['inq.new']=()=>inquiryForm(null);
ACTIONS['inq.edit']=ds=>{const x=S.inquiries.filter(i=>i.id===ds.id)[0];if(x)inquiryForm(x)};
ACTIONS['inq.del']=ds=>{
  const x=S.inquiries.filter(i=>i.id===ds.id)[0];if(!x)return;
  confirmBox('删除询盘记录「'+esc(x.customer||'')+' '+esc(x.date||'')+'」？',()=>{
    S.inquiries=S.inquiries.filter(i=>i.id!==ds.id);saveState();refreshInquiry();toast('已删除','ok');
  },'删除');
};
ACTIONS['inq.csv']=()=>{
  const rows=[['日期','客户','国家','渠道','产品品类','等级','数量','目标价','币种','状态','下次跟进','备注']]
    .concat(inquiryFiltered().map(x=>[x.date,x.customer,x.country,x.channel,x.category,x.grade,x.qty,x.price,x.currency,x.status,x.nextAt,x.note]));
  download('询盘记录_'+crmF.month+'.csv',toCSV(rows),'text/csv;charset=utf-8');
  toast('已导出 '+crmF.month+' 询盘 CSV（Excel 可直接打开）','ok');
};
ACTIONS['inq.tocus']=ds=>{
  const x=S.inquiries.filter(i=>i.id===ds.id)[0];if(!x)return;
  if(x.custId&&custOf(x.custId)){openCustDetail(x.custId);toast('该询盘已关联客户档案','warn');return}
  const dup=S.customers.filter(c=>c.company===(x.customer||'')&&x.customer)[0];
  if(dup){x.custId=dup.id;saveState();refreshInquiry();openCustDetail(dup.id);toast('已关联到现有客户「'+esc(dup.company)+'」','warn');return}
  const c={id:uid('cus'),company:x.customer||'未命名客户',contact:'',country:x.country||'',tz:SEED.countryTz[x.country]||'',
    grade:x.grade||'C',source:x.channel||'',email:'',whatsapp:'',wechat:'',note:'由询盘转入：'+(x.note||''),
    createdAt:todayStr(),lastAt:x.date||todayStr(),nextAt:x.nextAt||'',logs:[]};
  S.customers.push(c);
  x.custId=c.id;
  saveState();refreshCustomers();refreshInquiry();
  toast('已建立客户档案，可在右侧继续记跟进','ok');
};
function refreshCustomers(){
  const box=$('#custList');if(!box)return;
  const rows=customerFiltered(),t=todayStr();
  box.innerHTML=rows.length?rows.map(c=>{
    const overdue=c.nextAt&&c.nextAt<=t;
    const days=c.lastAt?diffDays(c.lastAt,t):null;
    const stale=days!=null&&days>=7;
    let right='';
    if(overdue)right='<span class="b b-red" style="margin-left:auto">待跟进 '+esc(c.nextAt)+'</span>';
    else if(stale)right='<span class="b b-amber" style="margin-left:auto">'+days+' 天未跟进</span>';
    else if(c.nextAt)right='<span class="b b-gray" style="margin-left:auto">下次 '+esc(c.nextAt)+'</span>';
    return '<div class="fcard-mini">'
      +'<div class="row nb"><span style="font-weight:700">'+flagOf(c.country)+' '+esc(c.company)+'</span>'
        +'<span class="b '+(GRADE_CLS[c.grade]||'b-gray')+'">'+esc(c.grade||'-')+'</span>'+right+'</div>'
      +'<div class="xs muted mt4">'+esc(c.contact||'—')+' · '+esc(c.country||'')+' · '+esc(c.source||'')
        +(c.lastAt?' · 最近跟进 '+esc(c.lastAt):'')+(c.logs&&c.logs.length?' · 共 '+c.logs.length+' 条记录':'')+'</div>'
      +'<div class="row mt8">'
        +'<button class="btn sm primary" data-act="log.new" data-id="'+c.id+'">记跟进</button>'
        +'<button class="btn sm" data-act="cust.detail" data-id="'+c.id+'">详情 / 时间线</button>'
        +'<button class="btn sm ghost" data-act="cust.edit" data-id="'+c.id+'">编辑</button>'
        +'<button class="btn sm ghost danger" data-act="cust.del" data-id="'+c.id+'">删</button>'
      +'</div></div>';
  }).join(''):'<div class="empty">暂无客户，点右上「+ 新增客户」</div>';
}
function customerForm(c){
  const isNew=!c;
  const o=c||{id:uid('cus'),company:'',contact:'',country:'',tz:'',grade:'C',source:'阿里国际站询盘',email:'',whatsapp:'',wechat:'',note:'',createdAt:todayStr(),lastAt:'',nextAt:'',logs:[]};
  openModal({title:isNew?'新增客户':'编辑客户',size:'lg',
    body:countryDatalist()
      +'<div class="grid2">'
      +'<div class="fld"><span class="lb">公司名称 / 客户代号</span><input class="input" id="uCompany" value="'+esc(o.company)+'"></div>'
      +'<div class="fld"><span class="lb">联系人</span><input class="input" id="uContact" value="'+esc(o.contact)+'"></div>'
      +'</div>'
      +'<div class="grid3 mt8">'
      +'<div class="fld"><span class="lb">国家 / 地区</span><input class="input" id="uCountry" list="ctryList" value="'+esc(o.country)+'"></div>'
      +'<div class="fld"><span class="lb">时区（留空自动匹配国家）</span><input class="input" id="uTz" list="tzlist" value="'+esc(o.tz)+'"></div>'
      +'<div class="fld"><span class="lb">等级</span><select class="select" id="uGrade">'+SEED.grades.map(g=>'<option value="'+g+'" '+(o.grade===g?'selected':'')+'>'+g+' — '+SEED.gradeTip[g]+'</option>').join('')+'</select></div>'
      +'</div>'
      +'<div class="grid3 mt8">'
      +'<div class="fld"><span class="lb">来源渠道</span><select class="select" id="uSource">'+SEED.channels.map(x=>'<option '+(o.source===x?'selected':'')+'>'+x+'</option>').join('')+'</select></div>'
      +'<div class="fld"><span class="lb">邮箱</span><input class="input" id="uEmail" value="'+esc(o.email)+'"></div>'
      +'<div class="fld"><span class="lb">WhatsApp / 电话</span><input class="input" id="uWa" value="'+esc(o.whatsapp)+'"></div>'
      +'</div>'
      +'<div class="grid3 mt8">'
      +'<div class="fld"><span class="lb">微信 / 其他</span><input class="input" id="uWc" value="'+esc(o.wechat)+'"></div>'
      +'<div class="fld"><span class="lb">下次跟进日期</span><input class="input" type="date" id="uNext" value="'+esc(o.nextAt)+'"></div>'
      +'<div class="fld"><span class="lb">首次接触</span><input class="input" type="date" id="uCreated" value="'+esc(o.createdAt)+'"></div>'
      +'</div>'
      +'<div class="fld mt8"><span class="lb">备注（需求 / 风险 / 沟通偏好）</span><textarea class="textarea" id="uNote">'+esc(o.note)+'</textarea></div>'
      +'<div class="xs muted mt8">提示：客户联系方式属敏感信息，对外发送任何材料前请先脱敏；导出备份文件也不建议通过公开渠道传输。</div>',
    foot:'<button class="btn" data-mclose>取消</button><button class="btn primary" id="uSave">保存</button>',
    onOpen:root=>{
      root.querySelector('#uSave').onclick=()=>{
        const g=s=>{const el=root.querySelector(s);return el?el.value.trim():''};
        const country=g('#uCountry');
        o.company=g('#uCompany')||'未命名客户';o.contact=g('#uContact');o.country=country;
        o.tz=g('#uTz')||SEED.countryTz[country]||'';o.grade=g('#uGrade');o.source=g('#uSource');
        o.email=g('#uEmail');o.whatsapp=g('#uWa');o.wechat=g('#uWc');
        o.nextAt=g('#uNext');o.createdAt=g('#uCreated')||todayStr();o.note=g('#uNote');
        if(isNew)S.customers.push(o);
        saveState();refreshCustomers();root.remove();toast(isNew?'客户已建立':'已更新','ok');
      };
    }});
}
function cityWorkCfg(tz){
  // 优先用用户改过的城市配置（S.cities），其次取内置种子，都没有则按标准 09:00-18:00
  const c=(S.cities||[]).filter(x=>x.tz===tz)[0]||SEED.cities.filter(x=>x.tz===tz)[0];
  return c||{wd:[1,2,3,4,5],ws:'09:00',we:'18:00'};
}
function customerLocalLine(c){
  if(!c.tz)return '<span class="muted">未设置时区</span>';
  const p=tzParts(c.tz);if(!p.ok)return '<span class="muted">时区无效</span>';
  const st=cityStatus(cityWorkCfg(c.tz),p);
  return esc(p.hh+':'+pad(p.mm))+' '+WDZH[WD[p.wd]]+' · '+esc(offsetLabel(c.tz))+' · '
    +(st.k==='open'?'<span class="b b-green">对方工作时间</span>':(st.k==='off'?'<span class="b b-gray">休息日</span>':'<span class="b b-gray">非工作时间</span>'));
}
function timelineHtml(c){
  if(!c.logs||!c.logs.length)return '<div class="empty">还没有跟进记录，点下面「＋ 记一条跟进」</div>';
  return '<div class="tl">'+c.logs.slice().sort((a,b)=>String(b.date||'').localeCompare(String(a.date||''))).map(l=>
    '<div class="tl-item"><div class="tl-hd"><b>'+esc(l.date||'')+'</b><span class="b b-blue">'+esc(l.type||'联系')+'</span>'
    +(l.next?'<span class="xs muted">下次跟进 '+esc(l.next)+'</span>':'')
    +'<button class="btn sm ghost danger" style="margin-left:auto" data-act="log.del" data-id="'+c.id+'" data-log="'+l.id+'">删除</button></div>'
    +'<div class="tl-txt">'+esc(l.text||'')+'</div></div>').join('')+'</div>';
}
function openCustDetail(id){
  const c=custOf(id);if(!c)return;
  const inqs=S.inquiries.filter(i=>i.custId===c.id);
  openModal({title:'客户档案 · '+c.company,size:'lg',
    body:'<div class="grid2" style="gap:10px">'
      +'<div class="fcard-mini"><div class="xs muted">联系人</div><b>'+esc(c.contact||'—')+'</b></div>'
      +'<div class="fcard-mini"><div class="xs muted">国家 / 当地现在</div><b>'+flagOf(c.country)+' '+esc(c.country||'—')+'</b><div class="xs">'+customerLocalLine(c)+'</div></div>'
      +'<div class="fcard-mini"><div class="xs muted">等级 / 来源</div><b><span class="b '+(GRADE_CLS[c.grade]||'b-gray')+'">'+esc(c.grade||'-')+'</span> '+esc(c.source||'')+'</b></div>'
      +'<div class="fcard-mini"><div class="xs muted">最近跟进 / 下次跟进</div><b>'+esc(c.lastAt||'—')+' → '+esc(c.nextAt||'未设置')+'</b></div>'
      +'<div class="fcard-mini"><div class="xs muted">邮箱</div>'+esc(c.email||'—')+'</div>'
      +'<div class="fcard-mini"><div class="xs muted">WhatsApp / 微信</div>'+esc(c.whatsapp||'—')+' / '+esc(c.wechat||'—')+'</div>'
      +'</div>'
      +(c.note?'<div class="infobox mt12">'+esc(c.note)+'</div>':'')
      +(inqs.length?'<div class="sec-tt">关联询盘（'+inqs.length+'）</div>'+inqs.map(i=>'<div class="fcard-mini mb8"><b>'+esc(i.date)+'</b> · '+esc(i.category||'')+' · '+esc(i.qty||'')+' · <span class="b '+(STATUS_CLS[i.status]||'b-gray')+'">'+esc(i.status)+'</span></div>').join(''):'')
      +'<div class="sec-tt">跟进时间线</div>'+timelineHtml(c),
    foot:'<button class="btn" data-mclose>关闭</button><button class="btn" data-act="cust.edit" data-id="'+c.id+'">编辑资料</button>'
      +'<button class="btn primary" data-act="log.new" data-id="'+c.id+'" data-reopen="1">＋ 记一条跟进</button>'});
}
ACTIONS['cust.new']=()=>customerForm(null);
ACTIONS['cust.edit']=ds=>{const c=custOf(ds.id);if(c)customerForm(c)};
ACTIONS['cust.detail']=ds=>openCustDetail(ds.id);
ACTIONS['cust.del']=ds=>{
  const c=custOf(ds.id);if(!c)return;
  confirmBox('删除客户「'+esc(c.company)+'」及其 '+((c.logs||[]).length)+' 条跟进记录？',()=>{
    S.customers=S.customers.filter(x=>x.id!==ds.id);saveState();refreshCustomers();refreshBadges();toast('已删除','ok');
  },'删除');
};
ACTIONS['log.new']=ds=>{
  const c=custOf(ds.id);if(!c)return;
  const reopen=ds.reopen==='1';
  const def=addDays(todayStr(),3);
  openModal({title:'记录跟进 · '+c.company,size:'sm',
    body:'<div class="col">'
      +'<div class="grid2">'
      +'<div class="fld"><span class="lb">跟进日期</span><input class="input" type="date" id="lDate" value="'+todayStr()+'"></div>'
      +'<div class="fld"><span class="lb">节点类型</span><select class="select" id="lType">'+SEED.logTypes.map(t=>'<option>'+t+'</option>').join('')+'</select></div>'
      +'</div>'
      +'<div class="fld"><span class="lb">跟进内容（客户说了什么 / 我做了什么 / 待办）</span><textarea class="textarea" id="lText" style="min-height:96px" placeholder="例：已发 CIF 巴里港报价，客户嫌运费高，说明天回复是否拼柜"></textarea></div>'
      +'<div class="fld"><span class="lb">下次跟进日期</span><input class="input" type="date" id="lNext" value="'+def+'"></div>'
      +'<div class="xs muted">保存后自动更新「最近跟进」与「下次跟进」，到期会在待办角标和提醒里出现。</div>'
      +'</div>',
    foot:'<button class="btn" data-mclose>取消</button><button class="btn primary" id="lSave">保存</button>',
    onOpen:root=>{
      root.querySelector('#lSave').onclick=()=>{
        const g=s=>{const el=root.querySelector(s);return el?el.value.trim():''};
        const log={id:uid('g'),date:g('#lDate')||todayStr(),type:g('#lType'),text:g('#lText'),next:g('#lNext')};
        if(!log.text){toast('请写点跟进内容','bad');return}
        c.logs=c.logs||[];c.logs.push(log);
        c.lastAt=log.date;
        if(log.next)c.nextAt=log.next;
        saveState();refreshCustomers();refreshBadges();
        if(reopen){$$('#modalRoot .mask').forEach(m=>m.remove());openCustDetail(c.id)}else root.remove();
        toast('已记录，下次跟进 '+esc(c.nextAt||'未设置'),'ok');
      };
    }});
};
ACTIONS['log.del']=ds=>{
  const c=custOf(ds.id);if(!c)return;
  confirmBox('删除这条跟进记录？',()=>{
    c.logs=(c.logs||[]).filter(l=>l.id!==ds.log);
    const rest=c.logs.slice().sort((a,b)=>String(a.date).localeCompare(String(b.date)));
    const last=rest[rest.length-1];
    c.lastAt=last?last.date:'';
    c.nextAt='';
    for(let i=rest.length-1;i>=0;i--){if(rest[i].next){c.nextAt=rest[i].next;break}}
    saveState();refreshCustomers();
    $$('#modalRoot .mask').forEach(m=>m.remove());
    openCustDetail(c.id);
    toast('已删除','ok');
  },'删除');
};
