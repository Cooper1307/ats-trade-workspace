'use strict';
/*
 * 市场情报：区域 → 国家卡（热销款式/包装/合规/习惯），可自主编辑

 * 数据来源见各卡标注；[待核]/[通用参考] 内容不得直接对外承诺
 * ============================================================ */
let mktF={region:''};
RENDER.market=function(){
  const regions=[];S.markets.forEach(m=>{if(regions.indexOf(m.region)<0)regions.push(m.region)});
  $('#tab-market').innerHTML=
   '<div class="card mb12"><div class="card-hd"><div class="card-tt">🧭 我的产品线速查</div>'
    +'<span class="xs muted">来源：03_distilled/01_主体_公司与团队.md、18_定向征品发品实盘记录.md</span></div>'
    +'<div class="card-bd sm">仓储搬运整机（电动叉车 / 电动堆高车 / 手动地牛 / 升降平台剪叉台）· 仓储设备（货架 / 穿梭车货架 / 周转笼车 / 平台手推车）'
    +'· 属具（叉车双叉套吊钩 ATS-FFH1000）· 配件（900+ SKU 易损件 / 轮子脚轮 / 叉车传动轴 / 环链电动葫芦）</div></div>'
   +'<div class="card"><div class="card-hd"><div class="card-tt">🌐 目标市场与品类情报</div>'
    +'<div class="card-tools"><span class="xs muted">[待核]/[通用参考] 的内容勿直接对外承诺</span>'
    +'<button class="btn sm primary" data-act="mkt.new">+ 添加国家/地区</button></div></div>'
    +'<div class="card-bd" style="padding-top:10px"><div class="chips mb12" id="mktRegions"></div>'
    +'<div id="mktList" class="grid2" style="gap:12px;align-items:start"></div></div></div>';
  refreshMktRegions();refreshMktList();
};
function refreshMktRegions(){
  const box=$('#mktRegions');if(!box)return;
  const regions=[];S.markets.forEach(m=>{if(regions.indexOf(m.region)<0)regions.push(m.region)});
  box.innerHTML=[{k:'',t:'全部'}].concat(regions.map(r=>({k:r,t:r})))
    .map(r=>'<span class="chip '+(mktF.region===r.k?'on':'')+'" data-act="mkt.region" data-r="'+esc(r.k)+'">'+esc(r.t)+'</span>').join('');
}
function hotLine(line){
  let main=String(line),src='';
  const i=main.indexOf('——');
  if(i>=0){src=main.slice(i+2).trim();main=main.slice(0,i).trim()}
  const warn=line.indexOf('[待核]')>=0;
  const gen=line.indexOf('[通用参考]')>=0;
  main=main.replace('[通用参考]','').replace('[待核]','').trim();
  return '<li style="margin-bottom:7px">'+esc(main)
    +(warn?' <span class="b b-amber">待核</span>':'')
    +(gen?' <span class="b b-gray">通用参考</span>':'')
    +(src?'<div class="src mt4">来源：'+esc(src)+'</div>':'')+'</li>';
}
function refreshMktList(){
  const box=$('#mktList');if(!box)return;
  const rows=S.markets.filter(m=>!mktF.region||m.region===mktF.region);
  box.innerHTML=rows.length?rows.map(m=>
    '<div class="card"><div class="card-hd" style="padding:10px 14px">'
      +'<div class="card-tt">'+esc(m.flag)+' '+esc(m.country)+' <span class="b b-gray">'+esc(m.region)+'</span></div>'
      +'<div class="card-tools"><button class="btn sm ghost" data-act="mkt.edit" data-id="'+m.id+'">编辑</button>'
      +'<button class="btn sm ghost danger" data-act="mkt.del" data-id="'+m.id+'">删</button></div></div>'
      +'<div class="card-bd" style="padding:12px 14px">'
      +(m.hot&&m.hot.length?'<div class="sec-tt" style="margin-top:0">🔥 热销品类与款式偏好</div><ul style="margin:0;padding-left:18px">'+m.hot.map(hotLine).join('')+'</ul>':'')
      +(m.packing?'<div class="sec-tt">📦 包装与物流要点</div><div class="sm">'+esc(m.packing)+'</div>':'')
      +(m.compliance?'<div class="sec-tt">✅ 合规与认证</div><div class="sm">'+esc(m.compliance)+'</div>':'')
      +(m.culture?'<div class="sec-tt">🤝 商贸习惯与沟通</div><div class="sm">'+esc(m.culture)+'</div>':'')
      +(m.note?'<div class="infobox mt12">✏️ '+esc(m.note)+'</div>':'')
      +'</div></div>').join(''):'<div class="empty">该区域暂无记录，点「+ 添加国家/地区」补充</div>';
}
ACTIONS['mkt.region']=ds=>{mktF.region=ds.r;refreshMktRegions();refreshMktList()};
function marketForm(m){
  const isNew=!m;
  const o=m||{id:uid('mk'),region:'欧洲',country:'',flag:'🌐',hot:[],packing:'',compliance:'',culture:'',note:''};
  const regions=['欧洲','中东','北非','非洲其他','东南亚','南亚','东亚','拉美','北美','大洋洲'];
  openModal({title:isNew?'添加国家/地区':'编辑 · '+o.country,size:'lg',
    body:'<div class="grid3">'
      +'<div class="fld"><span class="lb">国家/地区</span><input class="input" id="mCountry" value="'+esc(o.country)+'"></div>'
      +'<div class="fld"><span class="lb">所属区域</span><input class="input" id="mRegion" list="mktRegions2" value="'+esc(o.region)+'"><datalist id="mktRegions2">'+regions.map(r=>'<option value="'+r+'">').join('')+'</datalist></div>'
      +'<div class="fld"><span class="lb">旗帜</span><input class="input" id="mFlag" value="'+esc(o.flag)+'"></div>'
      +'</div>'
      +'<div class="fld mt8"><span class="lb">热销品类与款式偏好（每行一条；可用「—— 来源」标注出处）</span>'
      +'<textarea class="textarea" id="mHot" style="min-height:100px" placeholder="手动 0.5 吨堆高机 · 农场/车库引流款 —— 来源 06_Prompt/供不应求_20260915">'+esc((o.hot||[]).join('\n'))+'</textarea></div>'
      +'<div class="grid2 mt8">'
      +'<div class="fld"><span class="lb">包装与物流要点</span><textarea class="textarea" id="mPack">'+esc(o.packing)+'</textarea></div>'
      +'<div class="fld"><span class="lb">合规与认证（写清 [待核]）</span><textarea class="textarea" id="mComp">'+esc(o.compliance)+'</textarea></div>'
      +'</div>'
      +'<div class="fld mt8"><span class="lb">商贸习惯与沟通</span><textarea class="textarea" id="mCult">'+esc(o.culture)+'</textarea></div>'
      +'<div class="fld mt8"><span class="lb">备注 / 我的补充</span><textarea class="textarea" id="mNote">'+esc(o.note)+'</textarea></div>',
    foot:'<button class="btn" data-mclose>取消</button><button class="btn primary" id="mSave">保存</button>',
    onOpen:root=>{
      root.querySelector('#mSave').onclick=()=>{
        const g=s=>{const el=root.querySelector(s);return el?el.value.trim():''};
        o.country=g('#mCountry')||'未命名';o.region=g('#mRegion')||'其他';o.flag=g('#mFlag')||'🌐';
        o.hot=g('#mHot').split('\n').map(s=>s.trim()).filter(Boolean);
        o.packing=g('#mPack');o.compliance=g('#mComp');o.culture=g('#mCult');o.note=g('#mNote');
        if(isNew)S.markets.push(o);
        saveState();refreshMktRegions();refreshMktList();root.remove();toast(isNew?'已添加':'已更新','ok');
      };
    }});
}
ACTIONS['mkt.new']=()=>marketForm(null);
ACTIONS['mkt.edit']=ds=>{const m=S.markets.filter(x=>x.id===ds.id)[0];if(m)marketForm(m)};
ACTIONS['mkt.del']=ds=>{
  const m=S.markets.filter(x=>x.id===ds.id)[0];if(!m)return;
  confirmBox('删除市场档案「'+esc(m.country)+'」？',()=>{
    S.markets=S.markets.filter(x=>x.id!==ds.id);saveState();refreshMktRegions();refreshMktList();toast('已删除','ok');
  },'删除');
};
