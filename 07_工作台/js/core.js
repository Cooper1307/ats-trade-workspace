'use strict';
/*
 * CORE 核心层：状态 / 工具 / 弹窗 / 备份 / 主题

 * ============================================================ */
const KEY='ats_wb_v1';
let S=null, saveT=null, curTab='crm';
const ACTIONS={};
const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const $=(s,r)=>(r||document).querySelector(s);
const $$=(s,r)=>Array.from((r||document).querySelectorAll(s));
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const uid=p=>p+Math.random().toString(36).slice(2,7)+Date.now().toString(36).slice(-3);
const pad=n=>String(n).padStart(2,'0');
function todayStr(d){d=d||new Date();return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())}
function nowStamp(){const d=new Date();return todayStr(d)+' '+pad(d.getHours())+':'+pad(d.getMinutes())}
function addDays(s,n){const d=new Date(s+'T00:00:00');d.setDate(d.getDate()+n);return todayStr(d)}
function diffDays(a,b){return Math.round((new Date(b+'T00:00:00')-new Date(a+'T00:00:00'))/864e5)}
function money(n,d){n=Number(n);if(!isFinite(n))return'-';return n.toLocaleString('en-US',{minimumFractionDigits:(d==null?2:d),maximumFractionDigits:(d==null?2:d)})}

function defaultState(){
  const t=todayStr();
  return {
    ver:1,
    settings:{theme:'light',base:'CNY',manual:{},notify:false,backupDir:'',autoBackup:true,
      lastBackupAt:'',lastBackupVia:'',backupWarn:'',
      my:{name:'Cooper',company:'ATS INTERNATIONAL TRADING',email:'',phone:'',myTz:''}},
    cities:SEED.cities.map(c=>Object.assign({},c)),
    templates:SEED.templates.map(x=>Object.assign({},x)),
    markets:SEED.markets.map(m=>Object.assign({},m)),
    links:SEED.links.map((l,i)=>Object.assign({id:'l'+i},l)),
    checklist:SEED.checkitems.map((x,i)=>({id:'k'+i,text:x,done:false})),
    customers:SEED.seedCustomers.map((c,i)=>Object.assign({id:'cus'+i,createdAt:t,lastAt:'',nextAt:'',logs:[],email:'',whatsapp:'',wechat:'',tz:SEED.countryTz[c.country]||''},c)),
    inquiries:[],todos:[],
    rates:{quotes:{},src:'',updated:'',offline:true},
    fxHistory:[]
  };
}
function loadState(){
  let raw=null;
  try{raw=localStorage.getItem(KEY);if(raw)S=JSON.parse(raw)}catch(e){S=null}
  if(!S||!S.ver){
    let prev=null;
    try{prev=localStorage.getItem(KEY+'_prev')}catch(e){}
    S=defaultState();saveState(1);
    if(prev)setTimeout(()=>offerRollback(prev),1500);   // 数据空了但本地有快照 → 主动询问是否回滚
    else toast('已载入工作台，内置 '+S.customers.length+' 条在谈客户线索种子（来自客户档案 §六）','ok');
  }
  const d=defaultState();
  S.settings=Object.assign(d.settings,S.settings||{});
  S.settings.my=Object.assign(d.settings.my,(S.settings&&S.settings.my)||{});
  if(!S.settings.manual||typeof S.settings.manual!=='object')S.settings.manual={};
  ['cities','templates','markets','links','checklist','customers','inquiries','todos','fxHistory'].forEach(k=>{if(!Array.isArray(S[k]))S[k]=[]});
  if(!S.rates||typeof S.rates!=='object')S.rates=d.rates;
  if(!S.rates.quotes)S.rates.quotes={};
  /* 每日快照：当天首次打开时，把现有数据留一份到 KEY+'_prev'（数据被清空/误导入时可回滚） */
  try{
    const t=todayStr();
    if(raw&&S.settings.snapshotDay!==t){
      S.settings.snapshotDay=t;
      localStorage.setItem(KEY+'_prev',raw);
      saveState(1);
    }
  }catch(e){}
}
function offerRollback(prevJson){
  let p=null;
  try{p=JSON.parse(prevJson)}catch(e){}
  if(!p)return;
  const nc=(p.customers||[]).length,ni=(p.inquiries||[]).length,nt=(p.todos||[]).length;
  if(!(nc+ni+nt))return;
  confirmBox('检测到工作台主数据为空，但存在一份<b>本地快照</b>（'+nc+' 客户 · '+ni+' 询盘 · '+nt+' 待办）。<br>要用这份快照恢复吗？',
    ()=>{clearTimeout(saveT);localStorage.setItem(KEY,prevJson);location.reload()},'用快照恢复');
}
ACTIONS['data.rollback']=()=>{
  let prev=null;
  try{prev=localStorage.getItem(KEY+'_prev')}catch(e){}
  if(!prev){toast('没有可用的本地快照（快照在每天首次打开时自动生成）','warn');return}
  let p=null;try{p=JSON.parse(prev)}catch(e){}
  if(!p){toast('快照已损坏，无法恢复','bad');return}
  confirmBox('用本地快照覆盖当前数据？<br>快照内容：客户 '+((p.customers||[]).length)+' · 询盘 '+((p.inquiries||[]).length)+' · 待办 '+((p.todos||[]).length)+'<br><b>当前数据会被覆盖</b>，建议先导出备份。',
    ()=>{clearTimeout(saveT);localStorage.setItem(KEY,prev);location.reload()},'用快照恢复');
};
function saveState(now){
  if(now){clearTimeout(saveT);localStorage.setItem(KEY,JSON.stringify(S));return}   // 内部立即写（如 markBackup）不触发自动落盘，避免循环
  clearTimeout(saveT);saveT=setTimeout(()=>{localStorage.setItem(KEY,JSON.stringify(S));scheduleAutoBackup();},250);
}

/* ---- Toast / 弹窗 / 确认框 ---- */
function toast(msg,type){
  const el=document.createElement('div');
  el.className='toast'+(type?' t-'+type:'');
  el.innerHTML=msg;
  $('#toastRoot').appendChild(el);
  setTimeout(()=>{el.style.transition='.25s';el.style.opacity='0';el.style.transform='translateY(6px)';setTimeout(()=>el.remove(),280)},3400);
}
function openModal(o){
  const mask=document.createElement('div');
  mask.className='mask';
  mask.innerHTML='<div class="modal '+(o.size||'')+'">'
    +'<div class="m-hd">'+esc(o.title||'')+'<span class="m-x" data-mclose>✕</span></div>'
    +'<div class="m-bd">'+(o.body||'')+'</div>'
    +(o.foot?'<div class="m-ft">'+o.foot+'</div>':'')+'</div>';
  mask.addEventListener('click',e=>{if(e.target===mask||e.target.closest('[data-mclose]'))mask.remove()});
  $('#modalRoot').appendChild(mask);
  if(o.onOpen)o.onOpen(mask);
  return mask;
}
function confirmBox(msg,onYes,yesTxt){
  const m=openModal({title:'请确认',size:'sm',body:'<div style="font-size:13.5px;line-height:1.7">'+msg+'</div>',
    foot:'<button class="btn" data-mclose>取消</button><button class="btn danger" id="__cfy">'+esc(yesTxt||'确认')+'</button>'});
  m.querySelector('#__cfy').onclick=()=>{m.remove();onYes&&onYes()};
}
function copyText(t){
  if(!t){toast('内容为空','warn');return}
  const done=()=>toast('已复制到剪贴板','ok');
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(done).catch(()=>fallback())}
  else fallback();
  function fallback(){
    const ta=document.createElement('textarea');ta.value=t;ta.style.position='fixed';ta.style.left='-9999px';
    document.body.appendChild(ta);ta.select();
    try{document.execCommand('copy');done()}catch(e){toast('复制失败，请手动选中复制','bad')}
    ta.remove();
  }
}
function download(name,text,mime){
  const blob=new Blob([text],{type:mime||'text/plain;charset=utf-8'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;
  document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},600);
}
function toCSV(rows){
  return '\ufeff'+rows.map(r=>r.map(c=>{
    let s=String(c==null?'':c);
    if(/^[=+\-@\t]/.test(s))s="'"+s;
    return /[",\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;
  }).join(',')).join('\r\n');
}

/* ---- 主题 / 备份 ---- */
function applyTheme(){
  document.documentElement.classList.toggle('dark',S.settings.theme==='dark');
  const i=$('#btnTheme i');if(i)i.className=S.settings.theme==='dark'?'fa-solid fa-sun':'fa-solid fa-moon';
}
/* ---- 备份目录：授权一次后，「导出备份」直接写入工作区 07_工作台/backup/ ----
 * 原理：File System Access API（showDirectoryPicker）+ IndexedDB 持久化目录句柄
 * 降级：浏览器不支持或权限被拒 → 退回普通下载 */
const IDB_NAME='ats_wb_fs', IDB_ST='handles';
function idbOpen(){
  return new Promise(function(res,rej){
    const r=indexedDB.open(IDB_NAME,1);
    r.onupgradeneeded=function(){try{r.result.createObjectStore(IDB_ST)}catch(e){}};
    r.onsuccess=function(){res(r.result)};
    r.onerror=function(){rej(r.error)};
  });
}
function idbSet(k,v){return idbOpen().then(function(db){return new Promise(function(res,rej){const tx=db.transaction(IDB_ST,'readwrite');tx.objectStore(IDB_ST).put(v,k);tx.oncomplete=function(){res(1)};tx.onerror=function(){rej(tx.error)}})})}
function idbGet(k){return idbOpen().then(function(db){return new Promise(function(res,rej){const tx=db.transaction(IDB_ST,'readonly');const rq=tx.objectStore(IDB_ST).get(k);rq.onsuccess=function(){res(rq.result)};rq.onerror=function(){rej(rq.error)}})})}
function idbDel(k){return idbOpen().then(function(db){return new Promise(function(res,rej){const tx=db.transaction(IDB_ST,'readwrite');tx.objectStore(IDB_ST).delete(k);tx.oncomplete=function(){res(1)};tx.onerror=function(){rej(tx.error)}})})}
function fsSupported(){return !!window.showDirectoryPicker}
function backupName(){const d=new Date();return 'ATS工作台备份_'+todayStr().replace(/-/g,'')+'_'+pad(d.getHours())+pad(d.getMinutes())+'.json'}
async function getBackupDirHandle(){try{return await idbGet('backupDir')}catch(e){return null}}
async function ensurePerm(h){
  try{
    let p=await h.queryPermission({mode:'readwrite'});
    if(p==='granted')return true;
    p=await h.requestPermission({mode:'readwrite'});
    return p==='granted';
  }catch(e){return false}
}
function markBackup(via){
  S.settings.lastBackupAt=nowStamp();
  S.settings.lastBackupVia=via;
  saveState(1);
  setTimeout(refreshBackupBadge,300);
}
async function writeBackup(h){
  const name=backupName();
  const fh=await h.getFileHandle(name,{create:true});
  const w=await fh.createWritable();
  await w.write(JSON.stringify(S,null,2));
  await w.close();
  markBackup('dir');
  return name;
}
/* ---- 自动落盘：改动后静默自动写一份文件级备份（需已授权目录）----
 * 不替代手动「导出备份」；独立前缀与手动区分；保留最近 AUTO_BK_KEEP 份自动副本。
 * 未授权 / 句柄不可用 / API 不支持 → 静默跳过，退化到上轮已做的 badge 提醒。 */
const AUTO_BK_PREFIX='ATS工作台自动备份_', AUTO_BK_KEEP=7;
function autoBackupName(){const d=new Date();return AUTO_BK_PREFIX+todayStr().replace(/-/g,'')+'_'+pad(d.getHours())+pad(d.getMinutes())+'.json'}
let autoBusy=false, autoT=null;
function scheduleAutoBackup(){
  if(!S.settings.autoBackup)return;
  if(autoT||autoBusy)return;                          // 已有待执行或正在写，避免叠加
  autoT=setTimeout(()=>{autoT=null; autoBackup();},30000);   // 末次改动后 30s 落盘一次
}
async function autoBackup(){
  if(!S.settings.autoBackup||autoBusy)return;
  if(!fsSupported())return;                           // file:// 等不支持 → 退化提醒
  let h=null; try{h=await getBackupDirHandle();}catch(e){h=null;}
  if(!h)return;                                       // 未授权 → 退回 badge 提醒，不吞错
  if(!await ensurePerm(h))return;
  autoBusy=true;
  try{
    const name=autoBackupName();
    const fh=await h.getFileHandle(name,{create:true});
    const w=await fh.createWritable();
    await w.write(JSON.stringify(S,null,2));
    await w.close();
    markBackup('auto');
    await pruneAutoBackups(h);
  }catch(e){refreshBackupBadge();}                    // 写失败 → 触发提醒，不静默
  finally{autoBusy=false;}
}
async function pruneAutoBackups(h){
  try{
    const names=[];
    for await(const ent of h.values()){ if(ent.name&&ent.name.startsWith(AUTO_BK_PREFIX))names.push(ent.name); }
    names.sort();                                     // 前缀相同 → 字典序=时间序
    while(names.length>AUTO_BK_KEEP){ const old=names.shift(); try{await h.removeEntry(old);}catch(e){} }
  }catch(e){}
}
async function pickBackupDir(){
  if(!fsSupported()){toast('当前浏览器不支持直接写入文件夹（需 Edge / Chrome）。可先用「仅下载」，再把文件移动到 07_工作台/backup/','warn');return false}
  try{
    const h=await window.showDirectoryPicker({id:'ats_backup',mode:'readwrite',startIn:'documents'});
    await idbSet('backupDir',h);
    S.settings.backupDir=h.name;saveState();
    let fn='';
    try{fn=await writeBackup(h)}catch(e){}
    toast('备份目录已设为「'+esc(h.name)+'」'+(fn?'，并已写入一份 <b>'+esc(fn)+'</b>':'')+'。之后点「导出备份」会自动写入这里','ok');
    setTimeout(refreshBackupBadge,1200);
    return true;
  }catch(e){
    if(e&&e.name==='AbortError')return false;
    toast('选择目录失败：'+esc((e&&e.message)||e),'bad');return false;
  }
}
async function exportBackup(){
  const name=backupName(), text=JSON.stringify(S,null,2);
  const h=await getBackupDirHandle();
  if(h&&await ensurePerm(h)){
    try{
      const fn=await writeBackup(h);
      toast('已存入工作区备份目录：<b>'+esc(fn)+'</b>（'+esc(h.name)+'）','ok');
      setTimeout(refreshBackupBadge,1200);
      return;
    }catch(e){toast('写入目录失败，改用下载方式','warn')}
  }
  if(h){
    download(name,text,'application/json');
    markBackup('download');
    toast('未获得目录写入权限，已改为下载到浏览器下载夹 —— 记得手动移到 07_工作台/backup/','warn');
    return;
  }
  openModal({title:'导出备份到哪里？',size:'sm',
    body:'<div class="col"><div class="sm">推荐直接写入工作区的 <b>07_工作台/backup/</b> 目录 —— 授权一次后，以后每次导出都自动写入，并随 Git 备份到云端。</div>'
      +(fsSupported()?'':'<div class="warnbox">当前浏览器不支持「直接写入文件夹」，请用「仅下载」后再把文件移动到 07_工作台/backup/。</div>')
      +'</div>',
    foot:'<button class="btn" data-mclose>取消</button><button class="btn" id="__dl">仅下载</button>'
      +(fsSupported()?'<button class="btn primary" id="__pick">选择工作区备份目录</button>':''),
    onOpen:function(root){
      const b=root.querySelector('#__pick');
      if(b)b.onclick=function(){root.remove();pickBackupDir()};
      root.querySelector('#__dl').onclick=function(){
        root.remove();download(backupName(),text,'application/json');
        markBackup('download');
        toast('已下载，请手动移动到 07_工作台/backup/','ok');
      };
    }});
}
/* ---- 备份新鲜度：优先读已授权备份目录里的文件名；目录未授权/换浏览器时，
        回退到 settings.lastBackupAt 时间戳，避免「提醒整个静默」---- */
async function backupAgeDays(){
  let latest='',source='';
  try{
    const h=await getBackupDirHandle();
    if(h){
      let p=await h.queryPermission({mode:'read'});
      if(p!=='granted'){try{p=await h.queryPermission({mode:'readwrite'})}catch(e){}}
      if(p==='granted'){
        for await (const pair of h.entries()){
          const name=pair[0],entry=pair[1];
          if(!entry||entry.kind!=='file')continue;
          const m=/^ATS工作台备份_(\d{4})(\d{2})(\d{2})_/.exec(name);
          if(!m)continue;
          const ds=m[1]+'-'+m[2]+'-'+m[3];
          if(ds>latest){latest=ds;source='dir'}
        }
      }
    }
  }catch(e){}
  if(!latest&&S.settings.lastBackupAt){
    latest=String(S.settings.lastBackupAt).slice(0,10);
    source='stamp';
  }
  if(!latest)return {days:null,date:'',via:S.settings.lastBackupVia||'',source:'none'};
  return {days:diffDays(latest,todayStr()),date:latest,via:S.settings.lastBackupVia||'',source:source};
}
async function refreshBackupBadge(){
  const btn=$('#btnExport');if(!btn)return;
  const r=await backupAgeDays();
  if(!r)return;
  const warnOnce=()=>{
    if(S.settings.backupWarn===todayStr())return false;
    S.settings.backupWarn=todayStr();saveState();return true;
  };
  if(r.days===null){
    btn.style.borderColor='var(--warn)';
    btn.title='还没有任何备份记录，点此导出第一份';
    if(warnOnce())toast('⚠ 工作台还没有备份记录。数据只存在浏览器里，清缓存或换电脑就全没了 —— 点右上角「导出备份」存一份到 07_工作台/backup/','warn');
    return;
  }
  const stale=r.days>=7;
  const viaTxt=r.via==='download'?'（上次是「仅下载」，请确认已手动移入 backup/）':'';
  btn.style.borderColor=stale?'var(--warn)':'';
  btn.title='上次备份：'+r.date+'（'+r.days+' 天前）'+(stale?' —— 建议现在补一份':'');
  if(stale&&warnOnce()){
    toast('⚠ 工作台数据已 '+r.days+' 天未备份（上次 '+esc(r.date)+'）'+viaTxt+'。点右上角「导出备份」补一份 —— 浏览器缓存一清就全没了','warn');
  }
}
function importBackup(file){
  const r=new FileReader();
  r.onload=()=>{
    let o=null;
    try{o=JSON.parse(r.result)}catch(e){}
    if(!o||!o.settings||!Array.isArray(o.customers)){toast('导入失败：不是本工作台导出的备份文件','bad');return}
    confirmBox('导入将覆盖当前全部数据。确认覆盖？<br>系统会<b>先自动下载一份当前数据留底</b>到浏览器下载夹（防误覆盖）。',()=>{
      try{
        const d=new Date();
        download('ATS工作台备份_导入前留底_'+todayStr().replace(/-/g,'')+'_'+pad(d.getHours())+pad(d.getMinutes())+'.json',
          localStorage.getItem(KEY)||'{}','application/json');
      }catch(e){}
      clearTimeout(saveT);localStorage.setItem(KEY,JSON.stringify(o));location.reload();
    },'覆盖导入');
  };
  r.readAsText(file,'utf-8');
}

/* ---- 到期徽章 / Tab 切换 ---- */
function dueTodos(){const t=todayStr();return S.todos.filter(x=>!x.done&&x.due&&x.due<=t)}
function dueCustomers(){const t=todayStr();return S.customers.filter(c=>c.nextAt&&c.nextAt<=t)}
function refreshBadges(){
  const b=$('#badgeTodo');
  if(b){const n=dueTodos().length;b.textContent=n;b.classList.toggle('hidden',!n)}
  document.title=(dueTodos().length?'('+dueTodos().length+') ':'')+'ATS 外贸工作台';
}
const RENDER={};
function switchTab(name){
  curTab=name;
  $$('#tabs .tabbtn').forEach(b=>b.classList.toggle('active',b.dataset.tab===name));
  ['crm','tpl','market','tools','todo'].forEach(t=>$('#tab-'+t).classList.toggle('hidden',t!==name));
  if(RENDER[name])RENDER[name]();
  refreshBadges();
}
/* ---- 全局事件委托 ---- */
document.addEventListener('click',e=>{
  const el=e.target.closest('[data-act]');if(!el)return;
  const f=ACTIONS[el.dataset.act];if(f)f(el.dataset,el,e);
});
document.addEventListener('change',e=>{
  const el=e.target.closest('[data-chg]');if(!el)return;
  const f=ACTIONS[el.dataset.chg];if(f)f(el.dataset,el,e);
});
document.addEventListener('input',e=>{
  const el=e.target.closest('[data-inp]');if(!el)return;
  const f=ACTIONS[el.dataset.inp];if(f)f(el.dataset,el,e);
});
function fillTzList(){
  const dl=$('#tzlist');if(!dl)return;
  let list=[];
  try{list=Intl.supportedValuesOf('timeZone')}catch(e){list=['Asia/Shanghai','Europe/Rome','Europe/Brussels','Europe/London','Europe/Paris','Europe/Berlin','Europe/Madrid','Europe/Warsaw','Europe/Istanbul','Europe/Moscow','Africa/Algiers','Africa/Cairo','Africa/Lagos','Asia/Dubai','Asia/Riyadh','Asia/Bangkok','Asia/Singapore','Asia/Kolkata','America/New_York','America/Los_Angeles','America/Sao_Paulo','America/Mexico_City','Australia/Sydney']}
  dl.innerHTML=list.map(t=>'<option value="'+t+'">').join('');
}
