'use strict';
/*
 * 设置 / 启动

 * ============================================================ */
function openSettings(){
  const my=S.settings.my;
  const m=openModal({title:'设置',size:'lg',
    body:'<div class="sec-tt" style="margin-top:0">我的落款（用于模板变量 {MyName} 等与邮件签名）</div>'
      +'<div class="grid2">'
      +'<div class="fld"><span class="lb">姓名 / 英文名</span><input class="input" id="stName" value="'+esc(my.name)+'"></div>'
      +'<div class="fld"><span class="lb">公司英文名</span><input class="input" id="stCompany" value="'+esc(my.company)+'"></div>'
      +'</div>'
      +'<div class="grid3 mt8">'
      +'<div class="fld"><span class="lb">邮箱</span><input class="input" id="stEmail" value="'+esc(my.email)+'"></div>'
      +'<div class="fld"><span class="lb">电话 / WhatsApp</span><input class="input" id="stPhone" value="'+esc(my.phone)+'"></div>'
      +'<div class="fld"><span class="lb">我的时区（留空自动识别）</span><input class="input" id="stTz" list="tzlist" value="'+esc(my.myTz)+'"></div>'
      +'</div>'
      +'<div class="sec-tt">提醒</div>'
      +'<label class="row nb"><input type="checkbox" id="stNotify" '+(S.settings.notify?'checked':'')+'> <span class="sm">开启浏览器桌面通知（页面需保持打开）</span></label>'
      +'<div class="sec-tt">工作台数据备份目录</div>'
      +'<div class="row"><span class="sm">当前：<b>'+esc(S.settings.backupDir||'未设置')+'</b></span>'
      +'<button class="btn sm" id="stPickDir">选择 / 更改目录</button>'
      +'<button class="btn sm" id="stWrite">立即备份一份</button>'
      +'<button class="btn sm danger" id="stClearDir">清除</button></div>'
      +'<div class="xs muted mt8">建议选 <code>D:\\...\\07_工作台\\backup</code>（工作台目录里的 backup 文件夹）。授权一次后，顶栏「导出备份」会直接写入该文件夹，并随 Git 自动上云。换浏览器或清理浏览器数据后需重新授权一次。</div>'
      +'<label class="row nb mt8"><input type="checkbox" id="stAuto" '+(S.settings.autoBackup?'checked':'')+'> <span class="sm">改动后自动存一份到备份目录（自动落盘，需先授权目录）</span></label>'
      +'<div class="sec-tt">数据管理</div>'
      +'<div class="row"><button class="btn" id="stExport">导出备份 JSON</button>'
      +'<button class="btn" id="stImport">从备份导入</button>'
      +'<button class="btn" id="stRollback">恢复本地快照</button>'
      +'<button class="btn danger" id="stClear">清空并恢复默认</button></div>'
      +'<div class="xs muted mt8">数据只保存在本机浏览器（localStorage）。每天首次打开会自动留一份<b>本地快照</b>（可回滚到当天打开时的状态）；建议每周再导出一次备份存到 D 盘固定目录 —— 换电脑或清理浏览器缓存都会导致数据丢失。</div>'
      +'<div class="sec-tt">当前数据源（重要）</div>'
      +'<div class="xs muted">地址：<code>'+esc(location.href)+'</code><br>客户 <b>'+S.customers.length+'</b> · 询盘 <b>'+S.inquiries.length+'</b> · 未完成待办 <b>'+S.todos.filter(x=>!x.done).length+'</b>'
      +(S.settings.backupDir?' · 备份目录 '+esc(S.settings.backupDir):'')+'</div>'
      +'<div class="xs" style="color:var(--warn);margin-top:6px">⚠ 双击打开（file://）与本地服务（127.0.0.1:8899）是<b>两份互不相通的数据</b>。请固定用同一种方式打开，否则会"看不到自己的数据"。</div>'
      +'<div class="sec-tt">关于</div>'
      +'<div class="xs muted">ATS 外贸工作台 v1.1 · 模块化结构（css/ + js/ 分文件，双击 index.html 仍可离线运行）· 汇率来自公开接口（open.er-api → jsDelivr → frankfurter 自动降级），全部失败时使用内置参考值并显著标注；时钟按 IANA 时区规则本地计算，离线可用；'
      +'市场情报中 [待核]/[通用参考] 属未核验线索，对外承诺前请逐条核查。单证与承诺类内容一律人工终审。</div>',
    foot:'<button class="btn" data-mclose>关闭</button><button class="btn primary" id="stSave">保存</button>',
    onOpen:root=>{
      root.querySelector('#stSave').onclick=()=>{
        const g=s=>{const el=root.querySelector(s);return el?el.value.trim():''};
        S.settings.my={name:g('#stName'),company:g('#stCompany'),email:g('#stEmail'),phone:g('#stPhone'),myTz:g('#stTz')};
        S.settings.notify=root.querySelector('#stNotify').checked;
        S.settings.autoBackup=root.querySelector('#stAuto').checked;
        saveState();applyTheme();renderClock();renderFx();root.remove();toast('设置已保存','ok');
      };
      root.querySelector('#stExport').onclick=exportBackup;
      const pd=root.querySelector('#stPickDir');
      if(pd)pd.onclick=function(){root.remove();pickBackupDir()};
      const sw=root.querySelector('#stWrite');
      if(sw)sw.onclick=function(){root.remove();exportBackup()};
      const cd=root.querySelector('#stClearDir');
      if(cd)cd.onclick=function(){idbDel('backupDir');S.settings.backupDir='';saveState();toast('已清除备份目录设置','ok')};
      root.querySelector('#stImport').onclick=()=>$('#fileImport').click();
      const rb=root.querySelector('#stRollback');
      if(rb)rb.onclick=function(){root.remove();ACTIONS['data.rollback']()};
      root.querySelector('#stClear').onclick=()=>confirmBox(
        '将清空全部本地数据（客户 / 询盘 / 待办 / 模板修改 / 市场补充），恢复为内置默认。<br><b>此操作不可撤销</b>，建议先导出备份。确认清空？',
        ()=>{clearTimeout(saveT);localStorage.removeItem(KEY);location.reload()},'清空并恢复');
    }});
}
function stripToggle(target,btn){
  const t=$(target);if(!t)return;
  const hid=t.classList.toggle('hidden');
  const i=btn.querySelector('i');
  if(i)i.className='fa-solid '+(hid?'fa-chevron-down':'fa-chevron-up');
}
function maybeFetchRates(){
  const r=S.rates||{};
  const u=r.updated;
  if(r.official&&r.dataDate&&String(r.dataDate).slice(0,10)===todayStr())return;  // 今日官方中间价已取到，不必重复打代理
  let stale=true;
  if(u){try{stale=(Date.now()-new Date(u.replace(/-/g,'/')).getTime())>6*3600*1000}catch(e){stale=true}}
  if(stale&&navigator.onLine!==false)fetchRates();
}
function boot(){
  loadState();
  applyTheme();
  fillTzList();
  $('#btnTheme').onclick=()=>{S.settings.theme=(S.settings.theme==='dark')?'light':'dark';saveState();applyTheme()};
  $('#btnExport').onclick=exportBackup;
  $('#btnImport').onclick=()=>$('#fileImport').click();
  $('#btnSettings').onclick=openSettings;
  $('#btnNotify').onclick=askNotify;
  $('#btnCityAdd').onclick=()=>ACTIONS['clock.edit']({});
  $('#btnFxCalc').onclick=()=>openConverter();
  $('#btnFxManual').onclick=()=>ACTIONS['fx.manual']();
  $('#btnFxRefresh').onclick=()=>fetchRates();
  $('#btnStripClock').onclick=()=>stripToggle('#clockGrid',$('#btnStripClock'));
  $('#btnStripFx').onclick=()=>stripToggle('#fxGrid',$('#btnStripFx'));
  $('#fxBase').onchange=e=>{S.settings.base=e.target.value;saveState();renderFx()};
  $('#fileImport').addEventListener('change',e=>{
    const f=e.target.files&&e.target.files[0];
    if(f)importBackup(f);
    e.target.value='';
  });
  $$('#tabs .tabbtn').forEach(b=>b.onclick=()=>{
    switchTab(b.dataset.tab);
    try{history.replaceState(null,'','#'+b.dataset.tab)}catch(e){}
  });
  window.addEventListener('online',()=>{if(S.rates.offline)toast('网络已恢复，可点汇率区「刷新」更新','ok')});
  window.addEventListener('offline',()=>toast('网络已断开：汇率使用缓存/参考值，其余功能不受影响','warn'));
  renderClock();
  renderFx();
  const hash=(location.hash||'').replace('#','');
  switchTab(RENDER[hash]?hash:'crm');
  setInterval(tickClock,1000);
  setInterval(renderClock,60000);
  setInterval(tickRemind,60000);
  setTimeout(tickRemind,3000);
  setTimeout(maybeFetchRates,1500);
  setTimeout(refreshBackupBadge,4000);
  setInterval(refreshBackupBadge,30*60*1000);
}
boot();
