'use strict';
/*
 * 今日待办与提醒：到期红标 / 优先级 / 每日例行 / 桌面通知

 * ============================================================ */
let todoF={view:'pending'};   // 默认"待处理（逾期+今日）"：只显示"今天"会让人误以为数据被清空（2026-09-24 实际发生）
const PRIO={high:{t:'高',cls:'b-red'},mid:{t:'中',cls:'b-amber'},low:{t:'低',cls:'b-gray'}};
RENDER.todo=function(){
  $('#tab-todo').innerHTML=
   '<div class="card mb12"><div class="card-hd"><div class="card-tt">✅ 今日待办</div>'
    +'<div class="card-tools">'
    +'<input class="input" style="width:230px" id="tdTitle" placeholder="写一条待办，回车即可保存">'
    +'<input class="input" type="date" style="width:150px" id="tdDue" value="'+todayStr()+'">'
    +'<select class="select" style="width:auto" id="tdPrio"><option value="high">高</option><option value="mid" selected>中</option><option value="low">低</option></select>'
    +'<select class="select" style="width:auto" id="tdCust"><option value="">不关联客户</option>'+S.customers.map(c=>'<option value="'+c.id+'">'+esc(c.company)+'</option>').join('')+'</select>'
    +'<button class="btn primary" data-act="todo.add">添加</button>'
    +'<button class="btn sm" data-act="todo.loadPack" title="按 2026-10-07 项目记忆汇总的 18 条待办，按标题去重合并，不覆盖已有项">载入 10/07 待办包</button>'
    +'</div></div>'
    +'<div class="card-bd" style="padding-top:10px">'
    +'<div class="chips mb12" id="todoChips"></div>'
    +'<div id="todoList" class="col" style="gap:6px"></div>'
    +'</div></div>'
   +'<div class="grid2" style="gap:14px;align-items:start">'
    +'<div class="card" id="routineCard"></div>'
    +'<div class="card" id="remindCard"></div>'
   +'</div>';
  refreshTodoChips();refreshTodoList();renderRoutine();renderRemind();
  const t=$('#tdTitle');
  if(t)t.addEventListener('keydown',e=>{if(e.key==='Enter')ACTIONS['todo.add']()});
};
function refreshTodoChips(){
  const box=$('#todoChips');if(!box)return;
  const t=todayStr();
  const views=[{k:'pending',t:'待处理（'+S.todos.filter(x=>!x.done&&x.due&&x.due<=t).length+'）'},
    {k:'today',t:'今日（'+S.todos.filter(x=>!x.done&&x.due===t).length+'）'},
    {k:'overdue',t:'逾期（'+S.todos.filter(x=>!x.done&&x.due&&x.due<t).length+'）'},
    {k:'week',t:'未来 7 天（'+S.todos.filter(x=>!x.done&&x.due&&x.due>t&&x.due<=addDays(t,7)).length+'）'},
    {k:'all',t:'全部未完成（'+S.todos.filter(x=>!x.done).length+'）'},
    {k:'done',t:'已完成（'+S.todos.filter(x=>x.done).length+'）'}];
  box.innerHTML=views.map(v=>'<span class="chip '+(todoF.view===v.k?'on':'')+'" data-act="todo.view" data-v="'+v.k+'">'+v.t+'</span>').join('');
}
function todoSet(){
  const t=todayStr();
  return S.todos.filter(x=>{
    if(todoF.view==='pending')return !x.done&&x.due&&x.due<=t;   // 逾期 + 今日
    if(todoF.view==='today')return !x.done&&x.due===t;
    if(todoF.view==='overdue')return !x.done&&x.due&&x.due<t;
    if(todoF.view==='week')return !x.done&&x.due&&x.due>t&&x.due<=addDays(t,7);
    if(todoF.view==='all')return !x.done;
    return x.done;
  }).sort((a,b)=>{
    const pa={high:0,mid:1,low:2}[a.prio]||1,pb={high:0,mid:1,low:2}[b.prio]||1;
    if(pa!==pb)return pa-pb;
    return String(a.due||'').localeCompare(String(b.due||''));
  });
}
function refreshTodoList(){
  const box=$('#todoList');if(!box)return;
  const t=todayStr(),rows=todoSet();
  box.innerHTML=rows.length?rows.map(x=>{
    const od=!x.done&&x.due&&x.due<t;
    const c=x.custId?custOf(x.custId):null;
    return '<label class="row nb fcard-mini" style="gap:8px;cursor:pointer;'+(od?'border-color:rgba(220,38,38,.5)':'')+'">'
      +'<input type="checkbox" data-chg="todo.done" data-id="'+x.id+'" '+(x.done?'checked':'')+'>'
      +'<span class="b '+((PRIO[x.prio]||PRIO.mid).cls)+'">'+((PRIO[x.prio]||PRIO.mid).t)+'</span>'
      +'<span class="grow sm" style="'+(x.done?'text-decoration:line-through':'')+'">'+esc(x.title)
        +(c?' <span class="xs muted">· '+esc(c.company)+'</span>':'')+'</span>'
      +'<span class="xs num '+(od?'b b-red':'muted')+'">'+esc(x.due||'')+'</span>'
      +(c?'<button class="btn sm ghost" data-act="log.new" data-id="'+c.id+'">记跟进</button>':'')
      +'<button class="btn sm ghost danger" data-act="todo.del" data-id="'+x.id+'">×</button>'
    +'</label>';
  }).join(''):emptyTodoHint();
  refreshBadges();
}
function emptyTodoHint(){
  const t=todayStr();
  const undone=S.todos.filter(x=>!x.done).length;
  const done=S.todos.filter(x=>x.done).length;
  if(todoF.view==='done')return '<div class="empty">还没有已完成的任务</div>';
  if(undone===0){
    return '<div class="empty">'+(done?('没有未完成的任务（已完成 '+done+' 条，可点上排「已完成」查看）'):'还没有任何待办 —— 在上方输入框写一条，或到下面「每日例行」一键加入')+'</div>';
  }
  const pend=S.todos.filter(x=>!x.done&&x.due&&x.due<=t).length;
  const week=S.todos.filter(x=>!x.done&&x.due&&x.due>t&&x.due<=addDays(t,7)).length;
  const nodue=S.todos.filter(x=>!x.done&&!x.due).length;
  return '<div class="empty">这个分类下没有任务 —— 但<b>未完成合计 '+undone+' 条</b>（待处理 '+pend+' · 未来 7 天 '+week+(nodue?' · 无日期 '+nodue:'')+'），点上排「全部未完成」一次看全</div>';
}
ACTIONS['todo.view']=ds=>{todoF.view=ds.v;refreshTodoChips();refreshTodoList()};
ACTIONS['todo.add']=()=>{
  const ti=$('#tdTitle');if(!ti)return;
  const title=ti.value.trim();
  if(!title){toast('先写点内容','bad');return}
  S.todos.push({id:uid('td'),title:title,due:$('#tdDue').value||todayStr(),
    prio:$('#tdPrio').value,custId:$('#tdCust')?$('#tdCust').value:'',done:false,doneAt:''});
  saveState();ti.value='';refreshTodoChips();refreshTodoList();renderRemind();
  toast('已加入待办','ok');
};
ACTIONS['todo.done']=(ds,el)=>{
  const x=S.todos.filter(i=>i.id===ds.id)[0];if(!x)return;
  x.done=el.checked;x.doneAt=el.checked?nowStamp():'';
  saveState();refreshTodoChips();refreshTodoList();renderRemind();
};
ACTIONS['todo.del']=ds=>{S.todos=S.todos.filter(i=>i.id!==ds.id);saveState();refreshTodoChips();refreshTodoList();toast('已删除','ok')};
function renderRoutine(){
  const box=$('#routineCard');if(!box)return;
  box.innerHTML='<div class="card-hd"><div class="card-tt">🔁 每日例行</div>'
    +'<div class="card-tools"><button class="btn sm primary" data-act="todo.genRoutine">一键加入今日待办</button></div></div>'
   +'<div class="card-bd"><ul style="margin:0;padding-left:18px">'+SEED.routines.map(r=>'<li class="sm" style="margin-bottom:5px">'+esc(r)+'</li>').join('')+'</ul>'
   +'<div class="xs muted mt8">每天上班过一遍、下班再收一次口，是外贸业务最稳的节奏。点上方按钮会把这 4 条加进今日待办。</div></div>';
}
ACTIONS['todo.genRoutine']=()=>{
  const t=todayStr();let n=0;
  SEED.routines.forEach(r=>{
    if(S.todos.filter(x=>!x.done&&x.title===r&&x.due===t).length)return;
    S.todos.push({id:uid('td'),title:r,due:t,prio:'mid',custId:'',done:false,doneAt:''});n++;
  });
  saveState();refreshTodoChips();refreshTodoList();
  toast(n?('已加入 '+n+' 条例行任务'):'今日例行任务已存在，无需重复添加','ok');
};
function renderRemind(){
  const box=$('#remindCard');if(!box)return;
  const cs=dueCustomers();
  box.innerHTML='<div class="card-hd"><div class="card-tt">🔔 跟进提醒</div>'
    +'<div class="card-tools"><button class="btn sm'+(S.settings.notify?' primary':'')+'" data-act="remind.notify">'+(S.settings.notify?'桌面通知：已开启，点击关闭':'开启桌面通知')+'</button></div></div>'
   +'<div class="card-bd">'
   +'<div class="sm mb12">页面打开时每 60 秒自动检查：<b>待办到期</b>与<b>客户下次跟进到期</b>会在右下角弹提示，并计入顶部页签角标（逾期数字）。</div>'
   +'<div class="sec-tt">今日/逾期需跟进客户（'+cs.length+'）</div>'
   +(cs.length?cs.map(c=>'<div class="row nb fcard-mini mb8"><span class="grow"><b>'+esc(c.company)+'</b> <span class="xs muted">计划 '+esc(c.nextAt)+' · '+esc(c.country||'')+'</span></span>'
      +'<button class="btn sm" data-act="cust.detail" data-id="'+c.id+'">详情</button>'
      +'<button class="btn sm primary" data-act="log.new" data-id="'+c.id+'">记跟进</button></div>').join('')
     :'<div class="empty">今天没有到期需跟进的客户</div>')
   +'</div>';
}
ACTIONS['remind.notify']=askNotify;
function notifySys(title,body){
  if(!S.settings.notify)return;
  try{if(window.Notification&&Notification.permission==='granted')new Notification(title,{body:body})}catch(e){}
}
function askNotify(){
  S.settings.notify=!S.settings.notify;
  if(S.settings.notify){
    if(!window.Notification){toast('此浏览器不支持桌面通知，页面内提醒仍有效','warn');S.settings.notify=false;saveState();renderRemind();return}
    if(Notification.permission==='granted'){saveState();renderRemind();toast('桌面通知已开启','ok');return}
    Notification.requestPermission().then(p=>{
      if(p!=='granted'){S.settings.notify=false;toast('未授权桌面通知，将只做页面内提醒','warn')}
      else toast('桌面通知已开启','ok');
      saveState();renderRemind();
    });
    return;
  }
  saveState();renderRemind();toast('已关闭桌面通知（页面内提醒仍有效）','ok');
}
let remindSeen={};
function tickRemind(){
  dueTodos().forEach(x=>{
    if(remindSeen['t'+x.id])return;remindSeen['t'+x.id]=1;
    toast('⏰ 待办到期：'+esc(x.title),x.prio==='high'?'bad':'warn');
    notifySys('待办到期',x.title+'（'+x.due+'）');
  });
  dueCustomers().forEach(c=>{
    if(remindSeen['c'+c.id])return;remindSeen['c'+c.id]=1;
    toast('👤 该联系客户：'+esc(c.company)+'（计划 '+esc(c.nextAt)+'）','warn');
    notifySys('客户跟进提醒',c.company+' 计划 '+c.nextAt+' 跟进');
  });
  refreshBadges();
}
