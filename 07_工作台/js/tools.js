'use strict';
/*
 * 工具箱 ① 装柜计算器  ② 报价速算

 * 柜型内尺寸为行业参考值，一切以船司/货代实测为准；装柜数为理论值建议留 5~10% 余量
 * ============================================================ */
function packCfg(){
  S.settings.pack=S.settings.pack||{ctn:'40HQ',custom:{L:1203,W:235,H:270,maxLoad:26000},rows:[{name:'',L:'',W:'',H:'',kg:'',qty:''}]};
  const p=S.settings.pack;
  if(!Array.isArray(p.rows)||!p.rows.length)p.rows=[{name:'',L:'',W:'',H:'',kg:'',qty:''}];
  p.custom=p.custom||{L:1203,W:235,H:270,maxLoad:26000};
  return p;
}
function currentCtn(){
  const p=packCfg();
  if(p.ctn==='custom'){
    const c=p.custom;
    const vol=(+c.L)*(+c.W)*(+c.H)/1e6;
    return {id:'custom',name:'自定义柜',L:+c.L,W:+c.W,H:+c.H,vol:vol,maxLoad:+c.maxLoad,note:'自定义参数'};
  }
  return SEED.containers.filter(c=>c.id===p.ctn)[0]||SEED.containers[2];
}
function maxBoxes(box,ctn){
  const d=[+box.L,+box.W,+box.H];
  if(!(d[0]>0&&d[1]>0&&d[2]>0))return 0;
  const perms=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];
  let best=0;
  perms.forEach(p=>{
    const n=Math.floor(ctn.L/d[p[0]])*Math.floor(ctn.W/d[p[1]])*Math.floor(ctn.H/d[p[2]]);
    if(n>best)best=n;
  });
  return best;
}
let packRes=null;
RENDER.tools=function(){
  packCfg();
  $('#tab-tools').innerHTML=
   '<div class="grid2" style="gap:14px;align-items:start">'
   +'<div class="card" id="packCard"></div>'
   +'<div class="card" id="quoteCard"></div>'
   +'</div>'
   +'<div class="grid2 mt12" style="gap:14px;align-items:start">'
   +'<div class="card" id="checkCard"></div>'
   +'<div class="card" id="navCard"></div>'
   +'</div>'
   +'<div class="card mt12" id="phraseCard"></div>';
  renderPack();renderQuote();renderCheck();renderNav();renderPhrase();
};
/* ---------------- ① 装柜计算器 ---------------- */
function renderPack(){
  const box=$('#packCard');if(!box)return;
  const p=packCfg(),ctn=currentCtn();
  box.innerHTML=
   '<div class="card-hd"><div class="card-tt">📦 装柜计算器</div>'
    +'<div class="card-tools">'
    +'<select class="select" style="width:auto" data-chg="pack.ctn">'
      +SEED.containers.map(c=>'<option value="'+c.id+'" '+(p.ctn===c.id?'selected':'')+'>'+c.name+'（约'+c.vol+' m³）</option>').join('')
      +'<option value="custom" '+(p.ctn==='custom'?'selected':'')+'>自定义柜型</option></select>'
    +'<button class="btn sm" data-act="pack.addrow">+ 货物行</button>'
    +'<button class="btn sm primary" data-act="pack.calc">计算</button>'
    +'</div></div>'
   +'<div class="card-bd">'
    +'<div class="grid4 mb12">'
      +'<div class="fcard-mini"><div class="xs muted">柜型内尺寸（cm）</div><b class="num">'+ctn.L+' × '+ctn.W+' × '+ctn.H+'</b></div>'
      +'<div class="fcard-mini"><div class="xs muted">参考容积</div><b class="num">'+ctn.vol+' m³</b></div>'
      +'<div class="fcard-mini"><div class="xs muted">常用限重</div><b class="num">'+(ctn.maxLoad/1000)+' t</b></div>'
      +'<div class="fcard-mini"><div class="xs muted">说明</div><span class="xs">'+esc(ctn.note||'')+'</span></div>'
    +'</div>'
    +(p.ctn==='custom'?'<div class="grid4 mb12">'
      +'<div class="fld"><span class="lb">内长 cm</span><input class="input num" data-inp="pack.custom" data-k="L" value="'+esc(p.custom.L)+'"></div>'
      +'<div class="fld"><span class="lb">内宽 cm</span><input class="input num" data-inp="pack.custom" data-k="W" value="'+esc(p.custom.W)+'"></div>'
      +'<div class="fld"><span class="lb">内高 cm</span><input class="input num" data-inp="pack.custom" data-k="H" value="'+esc(p.custom.H)+'"></div>'
      +'<div class="fld"><span class="lb">限重 kg</span><input class="input num" data-inp="pack.custom" data-k="maxLoad" value="'+esc(p.custom.maxLoad)+'"></div>'
      +'</div>':'')
    +'<div class="scrollx"><table class="tbl"><thead><tr><th>品名</th><th>长 cm</th><th>宽 cm</th><th>高 cm</th><th>单箱毛重 kg</th><th>箱数</th><th>体积 m³</th><th></th></tr></thead><tbody>'
    +p.rows.map((r,i)=>'<tr>'
      +'<td><input class="input" style="width:120px" data-inp="pack.cell" data-i="'+i+'" data-k="name" value="'+esc(r.name)+'" placeholder="如 CDD15RN"></td>'
      +'<td><input class="input num" style="width:72px" data-inp="pack.cell" data-i="'+i+'" data-k="L" value="'+esc(r.L)+'"></td>'
      +'<td><input class="input num" style="width:72px" data-inp="pack.cell" data-i="'+i+'" data-k="W" value="'+esc(r.W)+'"></td>'
      +'<td><input class="input num" style="width:72px" data-inp="pack.cell" data-i="'+i+'" data-k="H" value="'+esc(r.H)+'"></td>'
      +'<td><input class="input num" style="width:88px" data-inp="pack.cell" data-i="'+i+'" data-k="kg" value="'+esc(r.kg)+'"></td>'
      +'<td><input class="input num" style="width:70px" data-inp="pack.cell" data-i="'+i+'" data-k="qty" value="'+esc(r.qty)+'"></td>'
      +'<td class="xs num">'+(rowVol(r)*+r.qty>0?(rowVol(r)*+r.qty).toFixed(3):'')+'</td>'
      +'<td><button class="btn sm ghost danger" data-act="pack.delrow" data-i="'+i+'">删</button></td>'
    +'</tr>').join('')
    +'</tbody></table></div>'
    +'<div class="row mt8"><button class="btn sm ghost" data-act="pack.reset">清空重填</button>'
      +'<span class="xs muted">尺寸单位 cm；多行货物按体积/重量累加估算（不含加固缝隙，建议再留 5~10% 余量）</span></div>'
    +'<div id="packRes" class="mt12"></div>'
   +'</div>';
  if(packRes)renderPackResult();
}
function rowVol(r){const L=+r.L,W=+r.W,H=+r.H;return (L>0&&W>0&&H>0)?L*W*H/1e6:0}
ACTIONS['pack.ctn']=(ds,el)=>{packCfg().ctn=el.value;saveState();renderPack();if(packRes)calcPack()};
ACTIONS['pack.cell']=(ds,el)=>{const p=packCfg();p.rows[+ds.i][ds.k]=el.value;saveState()};
ACTIONS['pack.custom']=(ds,el)=>{const p=packCfg();p.custom[ds.k]=el.value;saveState()};
ACTIONS['pack.addrow']=()=>{packCfg().rows.push({name:'',L:'',W:'',H:'',kg:'',qty:''});saveState();renderPack()};
ACTIONS['pack.delrow']=ds=>{const p=packCfg();p.rows.splice(+ds.i,1);if(!p.rows.length)p.rows.push({name:'',L:'',W:'',H:'',kg:'',qty:''});saveState();renderPack()};
ACTIONS['pack.reset']=()=>{const p=packCfg();p.rows=[{name:'',L:'',W:'',H:'',kg:'',qty:''}];packRes=null;saveState();renderPack()};
ACTIONS['pack.calc']=()=>calcPack();
function calcPack(){
  const p=packCfg(),rows=p.rows.filter(r=>rowVol(r)>0&&+r.qty>0);
  if(!rows.length){toast('请至少填一行：尺寸 + 箱数','bad');return}
  let cbm=0,kg=0;
  rows.forEach(r=>{cbm+=rowVol(r)*+r.qty;kg+=((+r.kg)||0)*(+r.qty)});
  packRes={cbm:cbm,kg:kg,rows:rows.map(r=>({name:r.name||'未命名',vol:rowVol(r),qty:+r.qty,kg:+r.kg||0,
    L:+r.L,W:+r.W,H:+r.H}))};
  renderPackResult();
}
function renderPackResult(){
  const box=$('#packRes');if(!box||!packRes)return;
  const {cbm,kg}=packRes;
  const list=SEED.containers.map(c=>{
    const vu=cbm/c.vol*100,wu=(+c.maxLoad>0)?kg/+c.maxLoad*100:0;
    const ok=vu<=100&&wu<=100;
    const single=(packRes.rows.length===1)?maxBoxes(packRes.rows[0],c):0;
    const need=single?Math.ceil(packRes.rows[0].qty/single):0;
    return {c:c,vu:vu,wu:wu,ok:ok,single:single,need:need};
  });
  const reco=list.filter(x=>x.ok).sort((a,b)=>a.c.vol-b.c.vol)[0];
  const fmt=v=>'<span class="b '+v.cls+'">'+v.t+'</span>';
  box.innerHTML=
   '<div class="grid4">'
    +'<div class="kpi"><div class="v num">'+cbm.toFixed(3)+'</div><div class="l">总体积 m³</div></div>'
    +'<div class="kpi"><div class="v num">'+(kg/1000).toFixed(2)+'</div><div class="l">总毛重 t</div></div>'
    +'<div class="kpi"><div class="v num">'+(reco?reco.vu.toFixed(0)+'%':'—')+'</div><div class="l">体积利用率（推荐柜）</div></div>'
    +'<div class="kpi"><div class="v num">'+(reco&&reco.c.maxLoad>0?reco.wu.toFixed(0)+'%':'—')+'</div><div class="l">重量利用率（推荐柜）</div></div>'
   +'</div>'
   +'<div class="mt12 '+(reco?'infobox':'warnbox')+'">'
    +(reco?('推荐柜型：<b>'+reco.c.name+'</b>（约 '+reco.c.vol+' m³ / 限重 '+(reco.c.maxLoad/1000)+' t）；剩余体积约 '+(reco.c.vol-cbm).toFixed(2)+' m³。')
          :'⚠ 一柜装不下或超重：请核对尺寸/箱数，或拆分多个柜 / 改用高柜。')
   +'</div>'
   +'<div class="scrollx mt12"><table class="tbl"><thead><tr><th>柜型</th><th>容积 m³</th><th>体积利用率</th><th>重量利用率</th><th>单规格理论可装（按第 1 行）</th><th>结论</th></tr></thead><tbody>'
   +list.map(x=>'<tr>'
     +'<td><b>'+x.c.id+'</b> <span class="xs muted">'+esc(x.c.name)+'</span></td>'
     +'<td class="num">'+x.c.vol+'</td>'
     +'<td class="num">'+x.vu.toFixed(1)+'%</td>'
     +'<td class="num">'+(x.c.maxLoad>0?x.wu.toFixed(1)+'%':'—')+'</td>'
     +'<td class="num">'+(x.single?(x.single+' 箱'+(x.need>1?'（需 '+x.need+' 柜）':'')):'—')+'</td>'
     +'<td>'+fmt(x.ok?{cls:'b-green',t:'可装'}:{cls:'b-red',t:(x.wu>100?'超重':'超容积')})+'</td>'
   +'</tr>').join('')
   +'</tbody></table></div>'
   +'<div class="xs muted mt8">理论装柜数按 6 种摆放方向取最优，未计木架/加固/装卸缝隙；实际订舱数量请再与货代确认，并预留 5~10% 余量。</div>';
}
/* ---------------- ② 报价速算 ---------------- */
function renderQuote(){
  const box=$('#quoteCard');if(!box)return;
  S.settings.quote=S.settings.quote||{cost:'',qty:'1',fee:'',rate:'',k:'1.25',freight:''};
  const q=S.settings.quote;
  const rate=q.rate||(isFinite(effRate('USD'))?String(effRate('USD').toFixed(4)):'');
  box.innerHTML=
   '<div class="card-hd"><div class="card-tt">🧮 报价速算</div>'
    +'<div class="card-tools"><span class="xs muted">[推导] 仅粗估，须以工厂实价 + 货代实价为准</span>'
    +'<button class="btn sm primary" data-act="quote.calc">计算</button></div></div>'
   +'<div class="card-bd">'
    +'<div class="grid3">'
      +'<div class="fld"><span class="lb">出厂单价 ¥ / 台</span><input class="input num" data-inp="quote.f" data-k="cost" value="'+esc(q.cost)+'"></div>'
      +'<div class="fld"><span class="lb">数量（台）</span><input class="input num" data-inp="quote.f" data-k="qty" value="'+esc(q.qty)+'"></div>'
      +'<div class="fld"><span class="lb">国内费用合计 ¥</span><input class="input num" data-inp="quote.f" data-k="fee" value="'+esc(q.fee)+'" placeholder="拖车/报关/单证等"></div>'
    +'</div>'
    +'<div class="grid3 mt8">'
      +'<div class="fld"><span class="lb">汇率 ¥/USD</span><input class="input num" data-inp="quote.f" data-k="rate" value="'+esc(rate)+'"></div>'
      +'<div class="fld"><span class="lb">报价系数（推荐 1.2~1.3）</span><input class="input num" data-inp="quote.f" data-k="k" value="'+esc(q.k)+'"></div>'
      +'<div class="fld"><span class="lb">海运费 USD 合计</span><input class="input num" data-inp="quote.f" data-k="freight" value="'+esc(q.freight)+'" placeholder="CIF 才需填"></div>'
    +'</div>'
    +'<div id="quoteRes" class="mt12"></div>'
    +'<div class="xs muted mt8">口径：FOB 单价 =（出厂价×系数 + 国内费用/台）÷ 汇率；CIF ≈ FOB + 海运费/台。系数按量与竞争度调整（历史口径 1.2~1.3 按量递减 —— 03_distilled/14_定价方法论，系 AI 推算仅粗估）。</div>'
   +'</div>';
  renderQuoteRes();
}
ACTIONS['quote.f']=(ds,el)=>{const q=S.settings.quote;q[ds.k]=el.value;saveState()};
ACTIONS['quote.calc']=()=>{renderQuoteRes();toast('已重新计算','ok')};
function renderQuoteRes(){
  const box=$('#quoteRes');if(!box)return;
  const q=S.settings.quote||{};
  const cost=+q.cost,qty=Math.max(1,+q.qty||1),fee=+q.fee||0,rate=+q.rate||effRate('USD'),k=+q.k||1.25,frt=+q.freight||0;
  if(!(cost>0)||!(rate>0)){box.innerHTML='<div class="empty">填入出厂价与汇率后自动出结果</div>';return}
  const feePer=fee/qty;
  const fob=(cost*k+feePer)/rate;
  const fob0=(cost+feePer)/rate;
  const cif=fob+frt/qty;
  const total=cost*qty+fee;
  box.innerHTML='<div class="grid4">'
    +'<div class="kpi"><div class="v num">USD '+fob.toFixed(2)+'</div><div class="l">FOB 单价（系数 '+k+'）</div></div>'
    +'<div class="kpi"><div class="v num">USD '+fob0.toFixed(2)+'</div><div class="l">保本单价（系数 1.0）</div></div>'
    +'<div class="kpi"><div class="v num">USD '+cif.toFixed(2)+'</div><div class="l">CIF 单价（含海运）</div></div>'
    +'<div class="kpi"><div class="v num">¥ '+(total/10000).toFixed(2)+' 万</div><div class="l">采购成本合计</div></div>'
   +'</div>'
   +'<div class="infobox mt12">订单总额（FOB）：<b>USD '+(fob*qty).toFixed(2)+'</b> · 毛利粗估 <b>'+(k>0?((1-1/k)*100).toFixed(0):'0')+'%</b>（按 1−1/系数，未含退税与财务费用）</div>'
   +'<div class="row mt8"><button class="btn sm" id="quoteCopy">复制报价口径</button></div>';
  const cb=box.querySelector('#quoteCopy');
  if(cb)cb.onclick=()=>copyText('FOB USD '+fob.toFixed(2)+'/unit x '+qty+' units = USD '+(fob*qty).toFixed(2)+' (rate '+rate.toFixed(4)+')');
}
/* ---------------- ③ 出货前检查清单 ---------------- */
function renderCheck(){
  const box=$('#checkCard');if(!box)return;
  const done=S.checklist.filter(x=>x.done).length;
  box.innerHTML=
   '<div class="card-hd"><div class="card-tt">✅ 出货前检查清单 <span class="xs muted" style="font-weight:400">'+done+'/'+S.checklist.length+'</span></div>'
    +'<div class="card-tools"><button class="btn sm" data-act="check.add">+ 加一条</button>'
    +'<button class="btn sm ghost" data-act="check.reset">全部取消勾选</button></div></div>'
   +'<div class="card-bd"><div class="col" style="gap:6px">'
    +S.checklist.map((x,i)=>'<label class="row nb" style="gap:8px;cursor:pointer">'
      +'<input type="checkbox" data-chg="check.toggle" data-id="'+x.id+'" '+(x.done?'checked':'')+'>'
      +'<span class="sm grow'+(x.done?' muted':'')+'" style="'+(x.done?'text-decoration:line-through':'')+'">'+esc(x.text)+'</span>'
      +'<button class="btn sm ghost danger" data-act="check.del" data-id="'+x.id+'">×</button></label>').join('')
   +'</div>'
   +'<div class="xs muted mt12">清单来源：单证审核规则（rules/trade-doc_rules.md R1~R15）与实务经验整理；每票货出货前从头勾一遍，勾选状态保存在本机。</div>'
   +'</div>';
}
ACTIONS['check.toggle']=(ds,el)=>{const x=S.checklist.filter(i=>i.id===ds.id)[0];if(x){x.done=el.checked;saveState();renderCheck()}};
ACTIONS['check.del']=ds=>{S.checklist=S.checklist.filter(i=>i.id!==ds.id);saveState();renderCheck()};
ACTIONS['check.reset']=()=>{S.checklist.forEach(x=>x.done=false);saveState();renderCheck();toast('已重置，可开始新一票货','ok')};
ACTIONS['check.add']=()=>{
  openModal({title:'新增检查项',size:'sm',body:'<div class="fld"><span class="lb">检查内容</span><input class="input" id="ckText" placeholder="如：确认客户已确认包装唛头"></div>',
    foot:'<button class="btn" data-mclose>取消</button><button class="btn primary" id="ckSave">保存</button>',
    onOpen:root=>{root.querySelector('#ckSave').onclick=()=>{
      const v=root.querySelector('#ckText').value.trim();if(!v)return;
      S.checklist.push({id:uid('k'),text:v,done:false});saveState();renderCheck();root.remove();toast('已添加','ok');
    }}});
};
/* ---------------- ④ 国际资讯与常用导航 ---------------- */
function renderNav(){
  const box=$('#navCard');if(!box)return;
  const cats=[];S.links.forEach(l=>{if(cats.indexOf(l.cat)<0)cats.push(l.cat)});
  box.innerHTML=
   '<div class="card-hd"><div class="card-tt">📰 国际资讯与常用导航</div>'
    +'<div class="card-tools"><button class="btn sm" data-act="nav.add">+ 加链接</button></div></div>'
   +'<div class="card-bd"><div class="col" style="gap:14px">'
    +cats.map(c=>'<div><div class="sec-tt" style="margin-top:0">'+esc(c)+'</div><div class="col" style="gap:6px">'
      +S.links.filter(l=>l.cat===c).map(l=>'<div class="row nb">'
        +'<a class="linkcard grow" href="'+esc(l.url)+'" target="_blank" rel="noopener"><span class="ic">↗</span>'
        +'<span class="grow"><b>'+esc(l.name)+'</b><div class="xs muted">'+esc(l.desc||l.url)+'</div></span></a>'
        +'<button class="btn sm ghost danger" data-act="nav.del" data-id="'+l.id+'">×</button></div>').join('')
    +'</div></div>').join('')
   +'</div></div>';
}
ACTIONS['nav.del']=ds=>{S.links=S.links.filter(l=>l.id!==ds.id);saveState();renderNav();toast('已删除','ok')};
ACTIONS['nav.add']=()=>{
  openModal({title:'新增导航链接',size:'sm',
    body:'<div class="col">'
      +'<div class="fld"><span class="lb">分类</span><input class="input" id="lnCat" value="我的链接"></div>'
      +'<div class="fld"><span class="lb">名称</span><input class="input" id="lnName"></div>'
      +'<div class="fld"><span class="lb">网址</span><input class="input" id="lnUrl" placeholder="https://"></div>'
      +'<div class="fld"><span class="lb">备注</span><input class="input" id="lnDesc"></div>'
      +'</div>',
    foot:'<button class="btn" data-mclose>取消</button><button class="btn primary" id="lnSave">保存</button>',
    onOpen:root=>{root.querySelector('#lnSave').onclick=()=>{
      const g=s=>{const el=root.querySelector(s);return el.value.trim()};
      let url=g('#lnUrl');if(!url)return;
      if(!/^https?:\/\//.test(url))url='https://'+url;
      S.links.push({id:uid('l'),cat:g('#lnCat')||'我的链接',name:g('#lnName')||url,url:url,desc:g('#lnDesc')});
      saveState();renderNav();root.remove();toast('已添加','ok');
    }}});
};
/* ---------------- ⑤ 多语言短语速查 ---------------- */
let phF={cat:'',lang:'en'};
const PH_LANGS=[{k:'en',t:'English'},{k:'it',t:'Italiano'},{k:'fr',t:'Français'},{k:'ar',t:'العربية'},{k:'es',t:'Español'},{k:'de',t:'Deutsch'},{k:'ru',t:'Русский'}];
function renderPhrase(){
  const box=$('#phraseCard');if(!box)return;
  const lang=phF.lang;
  const rows=SEED.phrases.filter(p=>!phF.cat||p.cat===phF.cat);
  box.innerHTML=
   '<div class="card-hd"><div class="card-tt">🗣️ 多语言商务短语速查</div>'
    +'<div class="card-tools">'
    +'<span class="xs muted">目标语言</span><select class="select" style="width:auto" data-chg="ph.lang">'
      +PH_LANGS.map(l=>'<option value="'+l.k+'" '+(lang===l.k?'selected':'')+'>'+l.t+'</option>').join('')+'</select>'
    +'</div></div>'
   +'<div class="card-bd"><div class="chips mb12">'
    +'<span class="chip '+(phF.cat?'':'on')+'" data-act="ph.cat" data-c="">全部</span>'
    +SEED.phraseCats.map(c=>'<span class="chip '+(phF.cat===c?'on':'')+'" data-act="ph.cat" data-c="'+esc(c)+'">'+esc(c)+'</span>').join('')
   +'</div>'
   +'<div class="scrollx"><table class="tbl"><thead><tr><th style="width:32%">中文意思</th><th>'+esc((PH_LANGS.filter(l=>l.k===lang)[0]||{}).t||'English')+'</th><th style="width:70px"></th></tr></thead><tbody>'
    +rows.map(p=>'<tr><td class="sm">'+esc(p.zh)+'</td><td class="'+(lang==='ar'?'rtl':'')+'">'+esc(p[lang]||'')+'</td>'
      +'<td><button class="btn sm ghost" data-act="ph.copy" data-zh="'+esc(p.zh)+'" data-txt="'+esc(p[lang]||'')+'">复制</button></td></tr>').join('')
   +'</tbody></table></div>'
   +'<div class="xs muted mt8">短语为离线内置（机器整理），正式邮件/合同用语请再人工核对；中文→外语在线翻译可用：'
   +'<a href="https://www.deepl.com/translator" target="_blank" rel="noopener">DeepL</a> · '
   +'<a href="https://translate.google.com/" target="_blank" rel="noopener">Google 翻译</a>'
   +'（把上面英文复制过去，再让对方语言润色）。</div>'
   +'</div>';
}
ACTIONS['ph.lang']=(ds,el)=>{phF.lang=el.value;renderPhrase()};
ACTIONS['ph.cat']=ds=>{phF.cat=ds.c;renderPhrase()};
ACTIONS['ph.copy']=ds=>copyText(ds.txt||'');
