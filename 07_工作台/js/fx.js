'use strict';
/*
 * 汇率：三源自动降级（open.er-api → jsDelivr → frankfurter），失败降级为离线参考值

 * 内部统一口径：rates.quotes[X] = 1 单位 X 折人民币；手动微调优先级最高
 * ============================================================ */
function effRate(c){
  if(!c)return NaN;
  if(c==='CNY')return 1;
  if(S.settings.manual&&S.settings.manual[c])return +S.settings.manual[c];
  if(S.rates.quotes&&S.rates.quotes[c])return +S.rates.quotes[c];
  return SEED.fxFallback[c]||NaN;
}
function isManual(c){return !!(S.settings.manual&&S.settings.manual[c])}
function conv(amount,from,to){
  const a=effRate(from),b=effRate(to);
  if(!isFinite(a)||!isFinite(b)||!b)return NaN;
  return amount*a/b;
}
function fmtRate(v){
  if(!isFinite(v))return'-';
  if(v>=100)return v.toFixed(2);
  if(v>=1)return v.toFixed(4);
  if(v>=0.01)return v.toFixed(5);
  return v.toFixed(7);
}
function renderFx(){
  const g=$('#fxGrid');if(!g)return;
  const base=S.settings.base||'CNY';
  const sel=$('#fxBase');
  if(sel){
    const opts=['CNY'].concat(SEED.fxAll);
    sel.innerHTML=opts.map(c=>'<option value="'+c+'" '+(c===base?'selected':'')+'>'+c+' · '+esc(c==='CNY'?'人民币':(SEED.fxName[c]||''))+'</option>').join('');
  }
  const up=$('#fxUpdated');
  if(up){
    if(S.rates.offline){
      up.innerHTML='<span class="b b-amber">非实时</span> 内置参考值（核对于 '+esc(SEED.fxFallbackDate||'-')+'）· 报价请以 <b>中国银行外汇牌价</b> 为准'
        +(S.rates.failInfo?'<span class="xs muted">（抓取失败：'+esc(S.rates.failInfo)+'）</span>':'');
    }else if(S.rates.updated){
      up.innerHTML='数据日期 <b>'+esc(S.rates.dataDate||'未知')+'</b> · 来源 '+esc(S.rates.src||'-')+' · 抓取于 '+esc(S.rates.updated)
        +'<span class="xs muted">（公开接口每日更新一次，盘中波动不代表成交价；对外报价请以银行现汇价或公司核算口径为准）</span>';
    }else{
      up.innerHTML='尚未获取，点「刷新」联网获取（离线也能用手动微调）';
    }
  }
  const prev=(S.fxHistory&&S.fxHistory.length)?S.fxHistory[S.fxHistory.length-1]:null;
  g.innerHTML=SEED.fxShow.map(c=>{
    const v=effRate(c)/effRate(base);
    let delta='';
    if(prev&&prev.rates&&prev.rates[c]&&prev.rates[base]){
      const pv=prev.rates[c]/prev.rates[base];
      const pct=(v-pv)/pv*100;
      if(isFinite(pct)&&Math.abs(pct)>=0.005){
        delta='<span class="f-delta '+(pct>0?'up':'down')+'">'+(pct>0?'▲':'▼')+Math.abs(pct).toFixed(2)+'%</span>';
      }
    }
    let dev='';
    if(isManual(c)&&S.rates.quotes&&S.rates.quotes[c]){
      const rt=+S.rates.quotes[c],mn=+S.settings.manual[c];
      if(rt>0&&mn>0&&Math.abs(mn-rt)/rt>0.02){
        dev=' <span class="b b-red" title="手动核算值与联网值偏差超过 2%，请确认是不是忘记更新公司口径">偏离联网 '+(Math.abs(mn-rt)/rt*100).toFixed(1)+'%</span>';
      }
    }
    return '<div class="fcard" data-act="fx.use" data-code="'+c+'" title="点击用该币种打开换算器">'
      +'<div class="f-code">'+c+' <span class="xs muted">'+esc(SEED.fxName[c]||'')+'</span>'+(isManual(c)?' <span class="b b-amber">手</span>':'')+dev+'</div>'
      +'<div class="f-val num">'+fmtRate(v)+'</div>'
      +'<div class="f-sub">1 '+c+' = '+fmtRate(v)+' '+base+' '+delta+'</div>'
      +'</div>';
  }).join('');
}
async function fetchJSON(url,ms){
  let ctl=null;
  try{ctl=new AbortController()}catch(e){}
  const t=setTimeout(()=>{try{ctl&&ctl.abort()}catch(e){}},ms||9000);
  try{
    const r=await fetch(url,ctl?{signal:ctl.signal,cache:'no-store'}:{cache:'no-store'});
    if(!r.ok)throw new Error('HTTP '+r.status);
    return await r.json();
  }finally{clearTimeout(t)}
}
let fxLoading=false;
async function fetchRates(){
  if(fxLoading)return;
  fxLoading=true;
  const btn=$('#btnFxRefresh');if(btn)btn.disabled=true;
  const sources=[
    {name:'open.er-api',url:'https://open.er-api.com/v6/latest/USD',pick:j=>j&&j.rates?j.rates:null,
     date:j=>{try{return todayStr(new Date(j.time_last_update_utc))}catch(e){return ''}}},
    {name:'jsDelivr currency-api',url:'https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json',pick:j=>j&&j.usd?j.usd:null,date:j=>j&&j.date?j.date:''},
    {name:'currency-api（备用镜像）',url:'https://latest.currency-api.pages.dev/v1/currencies/usd.json',pick:j=>j&&j.usd?j.usd:null,date:j=>j&&j.date?j.date:''},
    {name:'frankfurter.dev（欧洲央行）',url:'https://api.frankfurter.dev/v1/latest?base=USD',pick:j=>j&&j.rates?j.rates:null,date:j=>j&&j.date?j.date:''},
    {name:'frankfurter.app（欧洲央行）',url:'https://api.frankfurter.app/latest?from=USD',pick:j=>j&&j.rates?j.rates:null,date:j=>j&&j.date?j.date:''}
  ];
  const errs=[];
  for(let i=0;i<sources.length;i++){
    const src=sources[i];
    try{
      const j=await fetchJSON(src.url,12000);
      const raw=src.pick(j);
      if(!raw)continue;
      const R={};
      Object.keys(raw).forEach(k=>{const v=+raw[k];if(isFinite(v)&&v>0)R[k.toUpperCase()]=v});
      if(!R.CNY)continue;
      const quotes={};
      SEED.fxAll.forEach(c=>{if(R[c]&&R[c]>0)quotes[c]=R.CNY/R[c]});
      if(Object.keys(quotes).length<5)continue;
      S.rates={quotes:quotes,src:src.name,updated:nowStamp(),offline:false,dataDate:(src.date?src.date(j):'')||'',failInfo:''};
      const t=todayStr();
      const last=S.fxHistory.length?S.fxHistory[S.fxHistory.length-1]:null;
      const snap=Object.assign({},quotes,{CNY:1});
      if(!last||last.date!==t){S.fxHistory.push({date:t,rates:snap});if(S.fxHistory.length>60)S.fxHistory.shift()}
      else last.rates=snap;
      saveState();renderFx();
      toast('汇率已更新（'+esc(src.name)+'）','ok');
      fxLoading=false;if(btn)btn.disabled=false;return true;
    }catch(e){errs.push(src.name+'：'+((e&&e.message)||e))}
  }
  S.rates.quotes=Object.assign({},SEED.fxFallback);
  S.rates.offline=true;
  S.rates.updated='';
  S.rates.src='内置参考值（核对于 '+(SEED.fxFallbackDate||'-')+'）';
  S.rates.dataDate=SEED.fxFallbackDate||'';
  S.rates.failInfo=errs.join('；');
  saveState();renderFx();
  toast('汇率抓取失败，已用内置参考值兜底（核对于 '+esc(SEED.fxFallbackDate||'-')+'）。<b>请勿直接用于对外报价</b>','warn');
  fxLoading=false;if(btn)btn.disabled=false;return false;
}
function fxOptionsHtml(sel){
  return ['CNY'].concat(SEED.fxAll).map(c=>'<option value="'+c+'" '+(c===sel?'selected':'')+'>'+c+' · '+esc(c==='CNY'?'人民币':(SEED.fxName[c]||''))+'</option>').join('');
}
ACTIONS['fx.refresh']=()=>fetchRates();
ACTIONS['fx.use']=ds=>openConverter(ds.code);
function openConverter(presetFrom){
  const base=S.settings.base||'CNY';
  const from=presetFrom||'USD',to=(from==='CNY')?'USD':'CNY';
  openModal({title:'汇率换算器',size:'sm',
    body:'<div class="col">'
      +'<div class="fld"><span class="lb">金额</span><input class="input num" id="cxAmt" type="number" value="1000" step="any"></div>'
      +'<div class="grid2">'
      +'<div class="fld"><span class="lb">从</span><select class="select" id="cxFrom">'+fxOptionsHtml(from)+'</select></div>'
      +'<div class="fld"><span class="lb">到</span><select class="select" id="cxTo">'+fxOptionsHtml(to)+'</select></div>'
      +'</div>'
      +'<div class="infobox" id="cxRes" style="font-size:15px;font-weight:700"></div>'
      +'<div class="xs muted">口径：1 单位外币 = X 人民币 · '+(S.rates.offline?('内置参考值（核对于 '+esc(SEED.fxFallbackDate||'-')+'），非实时'):('数据日期 '+esc(S.rates.dataDate||'未知')+' · 来源 '+esc(S.rates.src||'-')))+'；手动微调优先。</div>'
      +'</div>',
    foot:'<button class="btn" data-mclose>关闭</button><button class="btn primary" id="cxCopy">复制结果</button>',
    onOpen:root=>{
      const calc=()=>{
        const a=+root.querySelector('#cxAmt').value||0;
        const f=root.querySelector('#cxFrom').value,t=root.querySelector('#cxTo').value;
        const r=conv(a,f,t);
        root.querySelector('#cxRes').innerHTML=isFinite(r)
          ? money(a,2)+' '+esc(f)+' = <span style="color:var(--brand)">'+money(r,2)+' '+esc(t)+'</span><div class="xs muted mt4" style="font-weight:400">1 '+esc(f)+' = '+fmtRate(conv(1,f,t))+' '+esc(t)+'</div>'
          : '无法计算（缺少该币种汇率）';
      };
      ['#cxAmt','#cxFrom','#cxTo'].forEach(s=>{
        const el=root.querySelector(s);
        el.addEventListener('input',calc);el.addEventListener('change',calc);
      });
      root.querySelector('#cxCopy').onclick=()=>{
        copyText(root.querySelector('#cxRes').innerText.replace(/\s+/g,' ').trim());
      };
      calc();
    }});
}
ACTIONS['fx.manual']=()=>{
  const rows=SEED.fxAll.map(c=>{
    const m=isManual(c)?S.settings.manual[c]:'';
    return '<tr><td><b>'+c+'</b> <span class="xs muted">'+esc(SEED.fxName[c]||'')+'</span></td>'
      +'<td><input class="input num mr" data-c="'+c+'" value="'+esc(m)+'" placeholder="'+fmtRate(SEED.fxFallback[c]||'')+'" style="width:110px"></td>'
      +'<td class="xs muted">1 '+c+' = ? 人民币</td></tr>';
  }).join('');
  openModal({title:'手动微调汇率基准',size:'lg',
    body:'<div class="infobox mb12">用途：公司按固定汇率核算报价时，把口径写死在这里（如 USD 填 6.70），界面会显示「手」标记并优先使用；<b>留空 = 跟随联网数据</b>。<br>注意：联网数据来自公开免费接口（每日更新一次），不等于银行实时成交价；对外报价请以中行现汇价或公司核算口径为准。</div>'
      +'<div class="scrollx" style="max-height:46vh"><table class="tbl"><thead><tr><th>币种</th><th>手动值（1 外币 = ? 人民币）</th><th></th></tr></thead><tbody>'+rows+'</tbody></table></div>',
    foot:'<button class="btn" id="mrClear">全部恢复自动</button><button class="btn" data-mclose>取消</button><button class="btn primary" id="mrSave">保存</button>',
    onOpen:root=>{
      root.querySelector('#mrSave').onclick=()=>{
        const man={};
        $$('.mr',root).forEach(inp=>{
          const v=parseFloat(inp.value);
          if(isFinite(v)&&v>0)man[inp.dataset.c]=v;
        });
        S.settings.manual=man;saveState();renderFx();root.remove();
        toast('已保存手动汇率（覆盖项 '+Object.keys(man).length+' 个）','ok');
      };
      root.querySelector('#mrClear').onclick=()=>{
        confirmBox('清空全部手动汇率，恢复自动获取？',()=>{
          S.settings.manual={};saveState();renderFx();root.remove();toast('已恢复自动','ok');
        },'恢复自动');
      };
    }});
};
