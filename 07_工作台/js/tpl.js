'use strict';
/*
 * 开发信模板库：分类 / 编辑 / 变量填充 / 预览 / 一键复制

 * 英文写法遵守 project_rules：单句≤25词、去 AI 腔、日期用 DD Mon YYYY
 * ============================================================ */
let tplF={cat:'',q:'',id:''};
function curTpl(){return S.templates.filter(t=>t.id===tplF.id)[0]}
function tplVars(t){
  const set={};
  String((t.subject||'')+'\n'+(t.body||'')).replace(/\{([A-Za-z0-9_]+)\}/g,(m,k)=>{set[k]=1;return m});
  return Object.keys(set);
}
function fillTpl(s){
  const vals=S.settings.vars||{};
  return String(s==null?'':s).replace(/\{([A-Za-z0-9_]+)\}/g,(m,k)=>(vals[k]!=null&&vals[k]!=='')?vals[k]:m);
}
RENDER.tpl=function(){
  $('#tab-tpl').innerHTML=
   '<div class="grid2" style="grid-template-columns:.85fr 1.15fr;gap:14px;align-items:start">'
  +'<div class="card"><div class="card-hd"><div class="card-tt">✉️ 模板库 <span class="xs muted" style="font-weight:400">'+S.templates.length+' 个</span></div>'
    +'<div class="card-tools"><input class="input" style="width:120px" placeholder="搜索" data-inp="tpl.q">'
    +'<button class="btn sm primary" data-act="tpl.new">+ 新建</button></div></div>'
    +'<div class="card-bd" style="padding-top:10px"><div class="chips mb12" id="tplCats"></div><div id="tplList" class="col" style="gap:8px"></div></div></div>'
  +'<div class="card" id="tplView"></div>'
  +'</div>';
  if(!tplF.id&&S.templates.length)tplF.id=S.templates[0].id;
  refreshTplCats();refreshTplList();refreshTplView();
};
function refreshTplCats(){
  const box=$('#tplCats');if(!box)return;
  const cats=[{k:'',t:'全部'}].concat(SEED.tplCats.map(c=>({k:c,t:c})));
  box.innerHTML=cats.map(c=>'<span class="chip '+(tplF.cat===c.k?'on':'')+'" data-act="tpl.cat" data-cat="'+esc(c.k)+'">'+esc(c.t)+'</span>').join('');
}
function refreshTplList(){
  const box=$('#tplList');if(!box)return;
  const q=(tplF.q||'').toLowerCase();
  const rows=S.templates.filter(t=>{
    if(tplF.cat&&t.cat!==tplF.cat)return false;
    if(q&&((t.name||'')+(t.subject||'')+(t.body||'')).toLowerCase().indexOf(q)<0)return false;
    return true;
  });
  box.innerHTML=rows.length?rows.map(t=>
    '<div class="fcard-mini" style="cursor:pointer;'+(tplF.id===t.id?'border-color:var(--brand);border-style:solid':'')+'" data-act="tpl.pick" data-id="'+t.id+'">'
    +'<div class="row nb"><b class="sm">'+esc(t.name)+'</b><span class="b b-gray" style="margin-left:auto">'+esc(t.cat||'未分类')+'</span></div>'
    +'<div class="xs muted mt4" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'+esc(t.subject||'(无主题)')+'</div>'
    +'</div>').join(''):'<div class="empty">没有匹配的模板</div>';
}
function refreshTplView(){
  const box=$('#tplView');if(!box)return;
  const t=curTpl();
  if(!t){box.innerHTML='<div class="empty">左侧选择一个模板，或点「+ 新建」</div>';return}
  const vars=tplVars(t);
  const vals=S.settings.vars||{};
  const varRows=vars.length?vars.map(v=>
    '<div class="fld"><span class="lb">{'+esc(v)+'}</span><input class="input" data-inp="tplvar" data-v="'+esc(v)+'" value="'+esc(vals[v]||'')+'" placeholder="'+esc(tplVarHint(v))+'"></div>').join('')
    :'<div class="xs muted">该模板没有占位符</div>';
  box.innerHTML=
   '<div class="card-hd"><div class="card-tt">编辑模板</div><div class="card-tools">'
    +'<select class="select" style="width:auto" data-chg="tpl.fillcust"><option value="">从客户带入变量</option>'+S.customers.map(c=>'<option value="'+c.id+'">'+esc(c.company)+'</option>').join('')+'</select>'
    +'<button class="btn sm" data-act="tpl.copySubj">复制主题</button>'
    +'<button class="btn sm" data-act="tpl.copyBody">复制正文</button>'
    +'<button class="btn sm" data-act="tpl.dup">复制为新模板</button>'
    +'<button class="btn sm" data-act="tpl.save">保存</button>'
    +'<button class="btn sm ghost danger" data-act="tpl.del">删除</button>'
   +'</div></div>'
   +'<div class="card-bd">'
    +'<div class="grid2">'
      +'<div class="fld"><span class="lb">模板名称</span><input class="input" data-inp="tpl.field" data-f="name" value="'+esc(t.name)+'"></div>'
      +'<div class="fld"><span class="lb">分类</span><select class="select" data-chg="tpl.field" data-f="cat">'+SEED.tplCats.map(c=>'<option '+(t.cat===c?'selected':'')+'>'+c+'</option>').join('')+'</select></div>'
    +'</div>'
    +'<div class="fld mt8"><span class="lb">Subject（主题行）</span><input class="input" data-inp="tpl.field" data-f="subject" value="'+esc(t.subject)+'"></div>'
    +'<div class="fld mt8"><span class="lb">正文（英文）</span><textarea class="textarea" style="min-height:230px" data-inp="tpl.field" data-f="body">'+esc(t.body)+'</textarea></div>'
    +'<div class="hr"></div>'
    +'<div class="sec-tt">① 变量填充（{CustomerName} 这类占位符会替换成下面的值）</div>'
    +'<div class="grid3">'+varRows+'</div>'
    +'<div class="sec-tt">② 最终预览（复制这段发给客户）</div>'
    +'<div class="fcard-mini mb8">Subject: <b id="tplSubj">'+esc(fillTpl(t.subject))+'</b></div>'
    +'<div id="tplPreview"><pre class="msg">'+esc(fillTpl(t.body))+'</pre></div>'
    +'<div class="xs muted mt8">发送前自查：单句≤25 词；日期写成 03 Sep 2026；不承诺价格/交期以外的事项；附件别忘上传。</div>'
   +'</div>';
}
function tplVarHint(v){
  return {CustomerName:'客户联系人，如 Jocelyn',Company:'客户公司全称',Product:'产品/型号，如 CDD15RN',
    Country:'客户国家',Qty:'数量，如 14 pcs',Price:'报价，如 USD 619.00',ValidUntil:'报价有效期，如 30 Sep 2026',
    Event:'展会名，如 CeMAT Asia 2026',PINo:'PI 号，如 ATS20260817',Date:'日期 03 Sep 2026',
    Date1:'起始日期',Date2:'结束日期',Port:'目的港，如 Port of Bari',MyName:'我的名字',MyCompany:'我的公司名',
    MyEmail:'我的邮箱',MyPhone:'我的电话/WhatsApp'}[v]||'';
}
function updTplPreview(){
  const t=curTpl();if(!t)return;
  const s=$('#tplSubj');if(s)s.textContent=fillTpl(t.subject);
  const p=$('#tplPreview');if(p)p.innerHTML='<pre class="msg">'+esc(fillTpl(t.body))+'</pre>';
}
ACTIONS['tpl.cat']=ds=>{tplF.cat=ds.cat;refreshTplCats();refreshTplList()};
ACTIONS['tpl.pick']=ds=>{tplF.id=ds.id;refreshTplList();refreshTplView()};
ACTIONS['tpl.q']=(ds,el)=>{tplF.q=el.value;refreshTplList()};
ACTIONS['tpl.field']=(ds,el)=>{
  const t=curTpl();if(!t)return;
  t[ds.f]=el.value;saveState();
  if(ds.f==='subject'||ds.f==='body')updTplPreview();
  if(ds.f==='name'||ds.f==='cat'){refreshTplList();refreshTplCats()}
};
ACTIONS['tplvar']=(ds,el)=>{
  S.settings.vars=S.settings.vars||{};
  S.settings.vars[ds.v]=el.value;saveState();updTplPreview();
};
ACTIONS['tpl.fillcust']=(ds,el)=>{
  const c=custOf(el.value);if(!c)return;
  S.settings.vars=S.settings.vars||{};
  const m={CustomerName:c.contact||c.company,Company:c.company,Country:c.country};
  Object.keys(m).forEach(k=>{if(m[k])S.settings.vars[k]=m[k]});
  saveState();
  $$('#tplView input[data-inp="tplvar"]').forEach(inp=>{
    const v=inp.dataset.v;
    if(S.settings.vars[v]!=null)inp.value=S.settings.vars[v];
  });
  updTplPreview();toast('已带入客户变量','ok');
};
ACTIONS['tpl.new']=()=>{
  const t={id:uid('t'),cat:tplF.cat||SEED.tplCats[0],name:'新模板',subject:'',body:''};
  S.templates.push(t);tplF.id=t.id;saveState();refreshTplList();refreshTplView();
  toast('已创建，直接在右侧编辑即可','ok');
};
ACTIONS['tpl.dup']=()=>{
  const t=curTpl();if(!t)return;
  const c=Object.assign({},t,{id:uid('t'),name:t.name+'（副本）'});
  S.templates.push(c);tplF.id=c.id;saveState();refreshTplList();refreshTplView();toast('已复制为新模板','ok');
};
ACTIONS['tpl.del']=()=>{
  const t=curTpl();if(!t)return;
  confirmBox('删除模板「'+esc(t.name)+'」？',()=>{
    S.templates=S.templates.filter(x=>x.id!==t.id);tplF.id=S.templates.length?S.templates[0].id:'';
    saveState();refreshTplList();refreshTplView();toast('已删除','ok');
  },'删除');
};
ACTIONS['tpl.save']=()=>{saveState(1);updTplPreview();toast('已保存到本地','ok')};
ACTIONS['tpl.copySubj']=()=>{const t=curTpl();if(t)copyText(fillTpl(t.subject))};
ACTIONS['tpl.copyBody']=()=>{
  const t=curTpl();if(!t)return;
  copyText(fillTpl(t.body));
};
