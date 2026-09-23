'use strict';
/*
 * 全球商贸时钟（Intl 时区计算，纯本地，离线可用）

 * ============================================================ */
const WD={'Sun':0,'Mon':1,'Tue':2,'Wed':3,'Thu':4,'Fri':5,'Sat':6};
const WDZH=['周日','周一','周二','周三','周四','周五','周六'];
/* Intl.DateTimeFormat 构造较贵：时钟每秒刷新 × 24 城，必须复用实例（缓存失败不入表） */
const _tzFmt={};
function tzFmt(tz){
  if(!_tzFmt[tz]){
    _tzFmt[tz]=new Intl.DateTimeFormat('en-US',{timeZone:tz,hour12:false,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',weekday:'short'});
  }
  return _tzFmt[tz];
}
function tzParts(tz,d){
  d=d||new Date();
  try{
    const p={};
    tzFmt(tz).formatToParts(d).forEach(x=>{if(x.type!=='literal')p[x.type]=x.value});
    return {y:p.year,mo:p.month,da:p.day,hh:(+p.hour)%24,mm:+p.minute,ss:+p.second,wd:p.weekday,ok:true};
  }catch(e){return {ok:false}}
}
function hm2min(s){const p=String(s||'09:00').split(':');return (+p[0]||0)*60+(+p[1]||0)}
function myTz(){return (S&&S.settings&&S.settings.my&&S.settings.my.myTz)||Intl.DateTimeFormat().resolvedOptions().timeZone||'Asia/Shanghai'}
function tzOffsetMin(tz,d){
  const p=tzParts(tz,d||new Date());
  if(!p.ok)return NaN;
  const asUTC=Date.UTC(+p.y,+p.mo-1,+p.da,p.hh,p.mm,p.ss);
  return Math.round((asUTC-(d||new Date()).getTime())/60000);
}
function offsetLabel(tz){
  const o=(tzOffsetMin(tz)-tzOffsetMin(myTz()))/60;
  if(!isFinite(o))return'';
  if(Math.abs(o)<0.01)return'同时区';
  const v=Math.abs(o)%1?Math.abs(o).toFixed(1):String(Math.abs(o));
  return o>0?('快 '+v+' 小时'):('慢 '+v+' 小时');
}
function cityStatus(c,p){
  const wd=WD[p.wd];
  const days=(c.wd&&c.wd.length)?c.wd:[1,2,3,4,5];
  if(days.indexOf(wd)<0)return {k:'off',t:'休息日',cls:'b-gray'};
  const m=p.hh*60+p.mm,a=hm2min(c.ws),b=hm2min(c.we);
  if(m>=a&&m<b)return {k:'open',t:'营业中',cls:'b-green'};
  if(m<a)return {k:'before',t:'未上班',cls:'b-gray'};
  return {k:'after',t:'已下班',cls:'b-gray'};
}
function renderClock(){
  const grid=$('#clockGrid');if(!grid)return;
  const mt=myTz(),p0=tzParts(mt);
  const head=$('#clockMyTz');
  if(head)head.textContent='我的时区 '+mt+(p0.ok?' · 现在 '+pad(p0.hh)+':'+pad(p0.mm):'');
  const list=S.cities.slice().sort((a,b)=>{
    const pa=tzParts(a.tz),pb=tzParts(b.tz);
    const oa=pa.ok&&cityStatus(a,pa).k==='open'?0:1;
    const ob=pb.ok&&cityStatus(b,pb).k==='open'?0:1;
    if(oa!==ob)return oa-ob;
    return (b.star?1:0)-(a.star?1:0);
  });
  grid.innerHTML=list.map(c=>{
    const p=tzParts(c.tz);
    if(!p.ok)return '';
    const st=cityStatus(c,p);
    return '<div class="ccard '+(st.k==='open'?'open':'closed')+'" data-act="clock.edit" data-id="'+c.id+'" title="点击编辑城市与工作时间">'
      +(c.star?'<span class="cc-star">★</span>':'')
      +'<div class="cc-hd">'+esc(c.flag)+' '+esc(c.name)+'</div>'
      +'<div class="cc-time num" data-tz="'+esc(c.tz)+'">'+pad(p.hh)+':'+pad(p.mm)+'<span class="xs muted">:'+pad(p.ss)+'</span></div>'
      +'<div class="cc-sub">'+p.mo+'-'+p.da+' '+WDZH[WD[p.wd]]+' · '+esc(offsetLabel(c.tz))+'</div>'
      +'<div class="cc-badge"><span class="b '+st.cls+'">'+st.t+'</span> <span class="xs muted">'+esc(c.ws)+'-'+esc(c.we)+'</span></div>'
      +'</div>';
  }).join('')||'<div class="empty">暂无城市，点右上「城市」添加</div>';
  let hint=$('#clockHint');
  if(!hint){hint=document.createElement('div');hint.id='clockHint';hint.className='sm mt8';grid.parentNode.appendChild(hint)}
  const opens=[];
  S.cities.forEach(c=>{const p=tzParts(c.tz);if(p.ok&&cityStatus(c,p).k==='open')opens.push(c.flag+c.name)});
  hint.innerHTML=opens.length
    ? '<span class="b b-green">现在可联系</span> '+esc(opens.slice(0,10).join('、'))+(opens.length>10?' 等 '+opens.length+' 个市场':'')
      +' <span class="muted xs">（对方正在工作时间，是打电话/发消息的好时机）</span>'
    : '<span class="b b-gray">当前无市场处于工作时间</span> <span class="muted xs">可发邮件，等对方上班再看</span>';
}
function tickClock(){
  $$('#clockGrid .cc-time[data-tz]').forEach(el=>{
    const p=tzParts(el.dataset.tz);if(!p.ok)return;
    el.innerHTML=pad(p.hh)+':'+pad(p.mm)+'<span class="xs muted">:'+pad(p.ss)+'</span>';
  });
}
ACTIONS['clock.edit']=ds=>{
  const c=S.cities.filter(x=>x.id===ds.id)[0];
  const isNew=!c;
  const city=c||{id:uid('c'),name:'',flag:'🌍',tz:'Asia/Shanghai',ws:'09:00',we:'18:00',wd:[1,2,3,4,5],star:0};
  const wdBox=[0,1,2,3,4,5,6].map(i=>'<label class="row nb xs" style="gap:4px"><input type="checkbox" id="cw'+i+'" '+((city.wd||[1,2,3,4,5]).indexOf(i)>=0?'checked':'')+'> '+WDZH[i]+'</label>').join('');
  openModal({title:isNew?'添加城市':'编辑城市 · '+city.name,size:'sm',
    body:'<div class="col">'
      +'<div class="grid2">'
      +'<div class="fld"><span class="lb">城市名</span><input class="input" id="cName" value="'+esc(city.name)+'"></div>'
      +'<div class="fld"><span class="lb">旗帜 / 图标</span><input class="input" id="cFlag" value="'+esc(city.flag)+'"></div>'
      +'</div>'
      +'<div class="fld"><span class="lb">时区（IANA 名称，可输入关键字搜索）</span><input class="input" id="cTz" list="tzlist" value="'+esc(city.tz)+'" placeholder="如 Europe/Rome"></div>'
      +'<div class="grid2">'
      +'<div class="fld"><span class="lb">上班时间</span><input class="input" type="time" id="cWs" value="'+esc(city.ws)+'"></div>'
      +'<div class="fld"><span class="lb">下班时间</span><input class="input" type="time" id="cWe" value="'+esc(city.we)+'"></div>'
      +'</div>'
      +'<div class="fld"><span class="lb">工作日</span><div class="row">'+wdBox+'</div></div>'
      +'<label class="row nb"><input type="checkbox" id="cStar" '+(city.star?'checked':'')+'> <span class="sm">标为重点市场 ★</span></label>'
      +'</div>',
    foot:(isNew?'':'<button class="btn danger" id="cDel">删除</button>')
      +'<button class="btn" data-mclose>取消</button><button class="btn primary" id="cSave">保存</button>',
    onOpen:root=>{
      root.querySelector('#cSave').onclick=()=>{
        const tz=root.querySelector('#cTz').value.trim();
        if(!tzParts(tz).ok){toast('时区无效，请从下拉建议里选择一个','bad');return}
        const wd=[0,1,2,3,4,5,6].filter(i=>root.querySelector('#cw'+i).checked);
        if(!wd.length){toast('至少选择一个工作日','bad');return}
        Object.assign(city,{name:root.querySelector('#cName').value.trim()||tz,flag:root.querySelector('#cFlag').value.trim()||'🌍',
          tz:tz,ws:root.querySelector('#cWs').value||'09:00',we:root.querySelector('#cWe').value||'18:00',wd:wd,
          star:root.querySelector('#cStar').checked?1:0});
        if(isNew)S.cities.push(city);
        saveState();renderClock();root.remove();toast('已保存','ok');
      };
      const d=root.querySelector('#cDel');
      if(d)d.onclick=()=>{confirmBox('删除城市「'+esc(city.name)+'」？',()=>{
        S.cities=S.cities.filter(x=>x.id!==city.id);saveState();renderClock();root.remove();
      },'删除')};
    }});
};
