// Historical economics. Observations stay in their own units; every comparison is worked out on the server from
// cited observations and cited conversions, and arrives with its steps, its range and its warnings. This module
// draws them. One implementation serves the Study widget, the workspace and the embeds inside essays.
import {reader,openers} from './instruments.js'
import {yearText} from './journey.js'
const TABS=[['overview','Overview'],['compare','Comparisons'],['afford','What a day buys'],['facts','Observations'],['thread','Threads'],['factors','Conversions']]
const VIEWS=[['compare','One comparison with its working'],['afford','What one wage buys'],['coverage','What is covered, by society and topic'],['facts','A list of observations'],['thread','One subject through several journeys'],['factors','Conversions used']]
export const STATUS={contemporary:['●','Recorded at the time'],register:['◆','Official statistic of the time'],measured:['●','Modern measurement'],reconstructed:['◐','Reconstructed from many records'],estimated:['○','Scholar’s estimate'],claim:['△','Claim by a writer of the time'],disputed:['◇','Disputed between scholars']}
const SOFT=['estimated','claim','disputed']
const GROUND={measurement:'A measurement',chronology:'An order in time',correlation:'A correlation','plausible mechanism':'A plausible mechanism','established cause':'An established cause'}
const LINE={documented:'','inferred':'7 4','parallel only':'1.5 4'}
const sig=v=>v==null?'–':v===0?'0':Math.abs(v)>=1e9?+(v/1e9).toPrecision(3)+' bn':Math.abs(v)>=1e6?+(v/1e6).toPrecision(3)+' M':Math.abs(v)>=1000?Math.round(+v.toPrecision(4)).toLocaleString('en'):String(+(+v).toPrecision(3))
const when=f=>yearText(f.t)+(f.end&&f.end!==f.t?'–'+yearText(f.end):'')

export function economics({state,api,btn,icon,e,link,modal,field,select,empty,queryString,dialog,save,notify}){
 const get=reader(api),q=o=>String(queryString(Object.fromEntries(Object.entries(o).filter(([,v])=>v!==''&&v!=null))))
 const act=(a,html,v='',cls='textlink',tip='')=>btn('e-'+a,html,v,cls,tip)
 const local=new Map(),S={tab:'overview',item:'',society:'',topic:'',words:'',wage:'',token:0}
 let space=null,order=null,lists=null
 // A society keeps one colour everywhere: its place in the order of first appearance.
 const known=async()=>{const r=await get('econ?limit=1');order=new Map(r.societies.map((s,i)=>[s.id,i%7+1]));return r}
 const hue=s=>'s'+(order?.get(s)||7)
 const mark=s=>`<span class="ec-mark" title="${e(STATUS[s]?.[1]||s)}">${STATUS[s]?.[0]||''}</span>`
 const range=(x,u='')=>x.lo!=null&&(x.lo!==x.v||x.hi!==x.v)?` <small>${sig(x.lo)}–${sig(x.hi)}${u}</small>`:''
 const sources=v=>{v=Object.values(v||{});const by=new Map(v.map(x=>[x.url||x.title,x]));v=[...by.values()];return v.length?`<details class="lg-notes"><summary>${v.length} source${v.length>1?'s':''}</summary><ol>${v.map(x=>`<li>${x.url?link(x.url,x.title):e(x.title)} <small>${e([x.publisher,x.kind,x.published&&'published '+x.published,x.accessed&&'read '+x.accessed].filter(Boolean).join(' · '))}</small>${x.quote?`<br><q>${e(x.quote)}</q>`:''}</li>`).join('')}</ol></details>`:''}
 // ---------------------------------------------------------------- one comparison
 function steps(list,unit){
  return `<ol class="ec-steps">${list.map(s=>`<li class="${e(s.kind)}"><i>${s.op}</i><span>${s.kind==='fact'?act('fact',e(s.label),s.id,'lg-ref')+' '+mark(s.status)+` <small>${e(yearText(s.t))}</small>`:s.kind==='factor'?act('factor',e(s.label),s.id,'lg-ref')+(s.disputed?' <em>disputed</em>':''):s.kind==='assumption'?`<em>Our choice:</em> ${e(s.label)}`:e(s.label)}${s.parts?`<ul>${s.parts.map(p=>`<li>${e(p.label)} <b>${sig(p.v)}</b></li>`).join('')}</ul>`:''}</span><b>${sig(s.v)}${range(s)}<small> ${e(s.kind==='factor'?'':s.unit||'')}</small></b></li>`).join('')}</ol>`
 }
 function compareHtml(d,key){
  const h=local.get(key)||{},good=d.rows.filter(r=>r.v!=null),max=Math.max(...good.map(r=>r.hi??r.v)),min=Math.min(...good.map(r=>r.lo??r.v))
  const log=h.log??(d.scale==='log'||(d.scale!=='linear'&&max/min>60)),a=log?Math.floor(Math.log10(min)):0,b=log?Math.ceil(Math.log10(max)):max
  const x=v=>log?Math.max(0,(Math.log10(v)-a)/((b-a)||1)*100):v/max*100
  const sorted=h.sort?[...d.rows].sort((p,r)=>(p.v??1e99)-(r.v??1e99)):d.rows
  return `<article class="ec-cmp" data-key="${e(key)}"><div class="ec-top"><h3>${act('compare',e(d.title),d.id,'ec-title')}</h3><p class="ec-q">${e(d.question)}</p>
   <div class="ec-pills"><span class="g-${e(d.grade.replace(/\W+/g,'-'))}" title="How far the rows can be compared">${e(d.grade)}</span><span title="What the comparison establishes">${e(GROUND[d.ground])}</span><span>${e(d.unit)}${d.better?` · ${e(d.better)} is better`:''}</span></div></div>
   <div class="ec-rows" role="list">${sorted.map(r=>r.refused!=null?`<div class="ec-row no" role="listitem"><span class="ec-lab">${e(r.label)}</span><span class="ec-why">Not compared. ${e(r.refused)}</span></div>`:
    `<details class="ec-row ${hue(r.society)}" role="listitem"><summary title="Show the working"><span class="ec-lab">${e(r.label)}${r.note?`<small>${e(r.note)}</small>`:''}</span><span class="ec-track">${r.lo!=null?`<i class="ec-range" style="left:${x(r.lo).toFixed(2)}%;width:${Math.max(.4,x(r.hi)-x(r.lo)).toFixed(2)}%"></i>`:`<i class="ec-stem" style="width:${x(r.v).toFixed(2)}%"></i>`}<i class="ec-dot${r.firm?'':' soft'}" style="left:${x(r.v).toFixed(2)}%"></i></span><b>${sig(r.v)}${range(r)}</b></summary>
     <div class="ec-work">${steps(r.steps,d.unit)}<p class="ec-sum">= <b>${sig(r.v)}</b> ${e(d.unit)}${range(r)}</p>${r.warnings.map(w=>`<p class="ec-warn">${e(w)}</p>`).join('')}</div></details>`).join('')}</div>
   <small class="ec-key">● rests on records or reconstructions · ○ rests on an estimate, a claim or a disputed figure. Bars show the range of the inputs, not a probability.${log?' Logarithmic scale.':''} ${act('log',log?'Linear scale':'Logarithmic scale',key+'|'+d.id)} · ${act('sort',h.sort?'Original order':'Order by value',key+'|'+d.id)}</small>
   <div class="ec-verdict"><section><h4>What this shows</h4><ul>${d.can.map(t=>`<li>${e(t)}</li>`).join('')}</ul></section><section class="no"><h4>What it cannot show</h4><ul>${d.cannot.map(t=>`<li>${e(t)}</li>`).join('')}</ul></section></div>
   <details class="lg-more"><summary>Method and what speaks against it</summary><p><b>Method.</b> ${e(d.method)}</p><p><b>Against.</b> ${e(d.against)}</p></details>${sources(d.evidence)}</article>`
 }
 // ---------------------------------------------------------------- what a wage buys
 function affordHtml(r,key){
  const h=local.get(key)||{},items=[...r.items].sort((a,b)=>a.days-b.days),unit=h.base&&items.some(x=>x.base)
  const rows=unit?items.filter(x=>x.base).map(x=>({...x,days:x.base.days*(x.base.unit==='kg'?1:1),lo:x.base.lo,hi:x.base.hi,per:x.base.unit,steps:x.base.steps,warnings:x.base.warnings})).sort((a,b)=>a.days-b.days):items
  const lo=Math.floor(Math.log10(Math.min(...rows.map(x=>x.lo??x.days),1))),hi=Math.ceil(Math.log10(Math.max(...rows.map(x=>x.hi??x.days),1))),x=v=>(Math.log10(v)-lo)/((hi-lo)||1)*100
  const time=d=>d>=365?sig(d/365)+' years of days':d>=1?sig(d)+(d===1?' day':' days'):d*10>=1?sig(d*10)+' h of a 10-hour day':sig(d*600)+' min'
  const groups=new Map();for(const w of r.wages){if(!groups.has(w.society))groups.set(w.society,[]);groups.get(w.society).push(w)}
  return `<div class="ec-afford ${hue(r.wage.society)}" data-key="${e(key)}"><label class="ec-pick"><span>Whose wage?</span><select data-ec-wage="${e(key)}">${[...groups].map(([s,v])=>`<optgroup label="${e(s)}">${v.map(w=>`<option value="${e(w.id)}" ${w.id===r.wage.id?'selected':''}>${e(w.title)} · ${e(when(w))}</option>`).join('')}</optgroup>`).join('')}</select></label>
   <p class="ec-wage"><b>${sig(r.wage.v)}</b> ${e(r.wage.unit)} ${mark(r.wage.status)} <small>${e([r.wage.where||r.wage.scope,when(r.wage),r.wage.by].filter(Boolean).join(' · '))}</small> ${act('fact','Source and method',r.wage.id)}</p><p class="ec-warn">${e(r.limits)}</p>
   <div class="ec-look">${act('base','As sold',key+'|',unit?'':'lit')}${items.some(x=>x.base)?act('base','By weight or volume',key+'|1',unit?'lit':''):''}</div>
   ${rows.length?`<div class="ec-rows">${rows.map(i=>`<details class="ec-row"><summary><span class="ec-lab">${e(i.fact.title)}<small>${i.per?e('one '+i.per):''}${i.gap?` · ${i.gap} years apart`:''}</small></span><span class="ec-track grid"><i class="ec-one" style="left:${x(1).toFixed(2)}%"></i>${i.lo!=null?`<i class="ec-range" style="left:${x(i.lo).toFixed(2)}%;width:${Math.max(.4,x(i.hi)-x(i.lo)).toFixed(2)}%"></i>`:''}<i class="ec-dot${SOFT.includes(i.fact.status)?' soft':''}" style="left:${x(i.days).toFixed(2)}%"></i></span><b>${time(i.days)}</b></summary><div class="ec-work">${steps(i.steps)}${i.warnings.map(w=>`<p class="ec-warn">${e(w)}</p>`).join('')}</div></details>`).join('')}</div><small class="ec-key">Logarithmic scale. The upright line marks one day of work. A shorter time means a cheaper good for this worker.</small>`:empty('No price in '+r.money+' lies near this wage in place and date.')}
   ${Object.keys(r.left).length?`<p class="lg-hint">Left out: ${Object.entries(r.left).map(([k,n])=>`${n} ${e(k)}`).join(' · ')}.</p>`:''}</div>`
 }
 // ---------------------------------------------------------------- observations
 const factRow=f=>`<tr><td>${act('fact',e(f.title),f.id,'lg-ref')}<small>${e([f.where||f.scope].join(''))}</small></td><td>${e(when(f))}</td><td class="n"><b>${sig(f.v)}</b>${range(f)}</td><td>${e(f.unit)}</td><td>${mark(f.status)} <small>${e(f.by)}</small></td></tr>`
 function factsHtml(r,all=true){
  if(!r.items.length)return empty('No observation matches this choice.')
  const by=new Map();for(const f of r.items){const k=f.society+'|'+f.topic;if(!by.has(k))by.set(k,[]);by.get(k).push(f)}
  return `<div class="bio-scroll"><table class="ec-table">${[...by].map(([k,v])=>`<tbody><tr class="ec-group"><th colspan="5"><i class="${hue(k.split('|')[0])}"></i>${e(k.split('|')[0])} · ${e(k.split('|')[1])}</th></tr>${v.map(factRow).join('')}</tbody>`).join('')}</table></div>${r.total>r.items.length?`<p class="lg-hint">${r.items.length} of ${r.total} shown. Choose a society or a topic to narrow the list.</p>`:''}`
 }
 function gridHtml(r){
  const top=Math.max(...Object.values(r.grid).flatMap(g=>Object.values(g).map(c=>c.n)))
  return `<div class="bio-scroll"><table class="ec-grid"><thead><tr><th></th>${r.societies.map(s=>`<th><i class="${hue(s.id)}"></i>${e(s.id)}<small>${e(yearText(String(s.first)))}–${e(yearText(String(s.last)))}</small></th>`).join('')}</tr></thead><tbody>${r.topics.map(t=>`<tr><th>${e(t)}</th>${r.societies.map(s=>{const c=r.grid[s.id]?.[t];return `<td>${c?act('cell',`<i class="${hue(s.id)}" style="--n:${(8+22*Math.sqrt(c.n/top)).toFixed(0)}px"></i>${c.n}`,s.id+'|'+t,'ec-cell',`${s.id}: ${c.n} on ${t}, ${yearText(String(c.first))}–${yearText(String(c.last))}`):'<span class="ec-none" title="Nothing recorded">·</span>'}</td>`}).join('')}</tr>`).join('')}</tbody></table></div><small class="ec-key">Number of observations. A dot means that nothing is recorded here: the sources are silent, or this research did not reach them.</small>`
 }
 async function fact(id){
  const f=await get('econ-fact?'+q({id}))
  modal(f.title,`<div class="ec-fact"><p class="ec-big"><b>${sig(f.v)}</b> ${e(f.unit)}${range(f)}</p><p class="ec-orig">“${e(f.original)}”</p>
   <dl><dt>When</dt><dd>${e(when(f))}${f.date_note?' · '+e(f.date_note):''}</dd><dt>Where</dt><dd>${e([f.where,f.scope].filter(Boolean).join(' · '))}</dd><dt>What kind of figure</dt><dd>${mark(f.status)} ${e(STATUS[f.status][1])} · ${e(f.by)}</dd><dt>How it was made</dt><dd>${e(f.method)}</dd><dt>Limits</dt><dd>${e(f.limits)}</dd>${f.transform?`<dt>What we did to it</dt><dd>${e(f.transform)}</dd>`:''}</dl>
   ${f.factors.length?`<h4>Conversions that apply</h4>${f.factors.map(c=>`<div>${act('factor',`1 ${e(c.from)} = ${sig(c.v)} ${e(c.to)}${c.item?' ('+e(c.item)+')':''}`,c.id,'lg-ref')} <small>${e(c.by)}</small></div>`).join('')}`:''}
   ${f.comparisons.length?`<h4>Used in</h4>${f.comparisons.map(c=>act('compare',e(c.title),c.id,'lg-ref')).join('<br>')}`:''}${sources(f.evidence)}</div>`)
 }
 async function factor(id){
  const c=(await get('econ-factors')).items.find(x=>x.id===id)
  modal('Conversion',`<div class="ec-fact"><p class="ec-big">1 ${e(c.from)} = <b>${sig(c.v)}</b> ${e(c.to)}${range(c)}</p><dl>${c.item?`<dt>For</dt><dd>${e(c.item)}</dd>`:''}${c.t?`<dt>When</dt><dd>${e(when(c))}</dd>`:''}<dt>From</dt><dd>${e(c.by)}</dd><dt>What it assumes</dt><dd>${e(c.note)}</dd>${c.disputed?`<dt>Disputed</dt><dd>${e(c.disputed)}</dd>`:''}</dl>${sources(c.evidence)}</div>`)
 }
 const factorsHtml=(r,society='')=>`<div class="bio-scroll"><table class="ec-table"><thead><tr><th>Conversion</th><th>Range</th><th>Society</th><th>Who, and what is assumed</th></tr></thead><tbody>${r.items.filter(c=>!society||c.society===society||!c.society).map(c=>`<tr><td>${act('factor',`1 ${e(c.from)} = ${sig(c.v)} ${e(c.to)}`,c.id,'lg-ref')}${c.item?`<small>${e(c.item)}</small>`:''}</td><td>${c.lo!=null?`${sig(c.lo)}–${sig(c.hi)}`:''}</td><td>${e(c.society||'General')}${c.t?`<small>${e(when(c))}</small>`:''}</td><td>${e(c.by)}<small>${e(c.note)}${c.disputed?' <em>Disputed: '+e(c.disputed)+'</em>':''}</small></td></tr>`).join('')}</tbody></table></div>`
 // ---------------------------------------------------------------- one subject through several journeys
 function threadHtml(d,key){
  const yr=s=>parseInt(s.t,10),lanes=Object.entries(d.journeys).sort((a,b)=>a[1].span[0]-b[1].span[0]),at=new Map(lanes.map(([k],i)=>[k,i]))
  const t0=Math.min(...d.stops.map(yr)),t1=Math.max(...d.stops.map(yr)),W=1000,L=190,R=24,H=30,T=8,x=t=>L+(W-L-R)*(t-t0)/Math.max(1,t1-t0),y=j=>T+H*at.get(j)+H/2,held=new Map(d.stops.map(s=>[s.id,s]))
  const step=[10,25,50,100,250,500].find(k=>(t1-t0)/k<=9)||1000,ticks=[];for(let k=Math.ceil(t0/step)*step;k<=t1;k+=step)ticks.push(k)
  const arcs=d.stops.flatMap(s=>(s.links||[]).map(l=>{const o=held.get(l.to),a=[x(yr(s)),y(s.journey)],b=[x(yr(o)),y(o.journey)],m=(a[0]+b[0])/2;return `<path class="ec-arc" data-from="${e(s.id)}" data-to="${e(o.id)}" stroke-dasharray="${LINE[l.evidence]}" d="M${a}C${m} ${a[1]} ${m} ${b[1]} ${b}"><title>${e(l.relation+' · '+l.evidence+'. '+l.text)}</title></path>`})).join('')
  const name=k=>d.names[k],rec=(s,f,kind,a)=>(s[f]||[]).map(k=>name(kind+':'+k)).filter(Boolean).map(n=>a(n)).join('')
  const card=s=>`<li id="ec-${e(key+'-'+s.id)}" class="ec-stop" data-stop="${e(s.id)}"><time>${e(when(s))}</time><div><small>${d.journeys[s.journey].study?btn('study',e(d.journeys[s.journey].title),d.journeys[s.journey].study,'textlink'):e(d.journeys[s.journey].title)}${s.where?' · '+e(s.where):''}</small><h4>${e(s.title)}</h4><p>${e(s.text)}</p>
   ${s.plates?.length?`<div class="jy-thumbs">${s.plates.map(k=>name('plate:'+k)).filter(Boolean).map(p=>btn('j-plate',`<img loading="lazy" decoding="async" src="/plate/${e(p.id)}${p.thumb?'.t':''}" alt=""><span>${e(p.label)}</span>`,p.id,'jy-thumb',p.label)).join('')}</div>`:''}
   <div class="ec-recs">${rec(s,'facts','fact',n=>act('fact',`${e(n.label)} <b>${e(n.note)}</b>`,n.id,'chip'))}${rec(s,'figures','m',n=>btn('l-measure',icon('chart',13)+e(n.label),n.id,'chip'))}${rec(s,'comparisons','cmp',n=>act('compare',icon('chart',13)+e(n.label),n.id,'chip'))}${rec(s,'words','lex',n=>btn('l-lexeme',`<span lang="${e(n.lang)}">${e(n.label)}</span> ${e(n.note)}`,n.id,'chip'))}${rec(s,'people','bio',n=>btn('l-bio',icon('people',13)+e(n.label),n.id,'chip'))}</div>
   ${(s.links||[]).map(l=>`<p class="ec-link e-${e(l.evidence.split(' ')[0])}"><b>${e(l.relation)}</b> <em>${e(l.evidence)}</em> ${e(l.text)} ${act('stop','→ '+e(held.get(l.to).title),key+'|'+l.to)}</p>`).join('')}</div></li>`
  return `<article class="ec-thread" data-key="${e(key)}"><div class="ec-top"><div class="ec-look">${d.others.map(o=>act('thread',e(o.title),key+'|'+o.id,o.id===d.id?'lit':'')).join('')}</div><h3>${e(d.title)}</h3><p class="ec-q">${e(d.question)}</p><p class="ec-stand">${e(d.standfirst)}</p></div>
   <div class="ec-lanes"><svg viewBox="0 0 ${W} ${T+H*lanes.length+22}" role="img" aria-label="${e(d.title)}: ${d.stops.length} stops in ${lanes.length} journeys">${lanes.map(([k,j],i)=>`<rect x="${L-6}" y="${T+H*i+1}" width="${W-L-R+12}" height="${H-2}" class="${i%2?'odd':''}"/><text x="${L-14}" y="${T+H*i+H/2+4}" text-anchor="end">${e(j.title.length>27?j.title.slice(0,26)+'…':j.title)}</text>`).join('')}${ticks.map(k=>`<path class="ec-tick" d="M${x(k)} ${T}V${T+H*lanes.length}"/><text class="t" x="${x(k)}" y="${T+H*lanes.length+15}" text-anchor="middle">${e(yearText(String(k)))}</text>`).join('')}${arcs}${d.stops.map(s=>`<g class="ec-node" data-act="e-stop" data-val="${e(key+'|'+s.id)}" tabindex="0" role="button" aria-label="${e(yearText(s.t)+' '+s.title)}"><circle cx="${x(yr(s))}" cy="${y(s.journey)}" r="6.5"/><title>${e(yearText(s.t)+' · '+s.title)}</title></g>`).join('')}</svg></div>
   <small class="ec-key">Solid line: the connection is documented. Dashed: inferred. Dotted: a parallel only, with no contact shown. Select a point to read it.</small>
   <ol class="ec-stops">${[...d.stops].sort((a,b)=>yr(a)-yr(b)).map(card).join('')}</ol>${d.gaps?.length?`<div class="lg-unsure"><b>What is missing</b><ul>${d.gaps.map(g=>`<li>${e(g)}</li>`).join('')}</ul></div>`:''}${sources(d.evidence)}</article>`
 }
 function toStop(key,id){
  const box=document.querySelector(`.ec-thread[data-key="${CSS.escape(key)}"]`),li=box?.querySelector(`[data-stop="${CSS.escape(id)}"]`);if(!li)return
  for(const x of box.querySelectorAll('.on'))x.classList.remove('on')
  li.classList.add('on');for(const a of box.querySelectorAll('.ec-arc'))a.classList.toggle('on',a.dataset.from===id||a.dataset.to===id)
  for(const n of box.querySelectorAll('.ec-node'))n.classList.toggle('on',n.dataset.val.endsWith('|'+id))
  li.scrollIntoView({block:'nearest',behavior:'smooth'})
 }
 const comparisonCards=v=>`<div class="ec-cards">${v.map(c=>act('compare',`<b>${e(c.title)}</b><span>${e(c.question)}</span><small>${e(c.grade)} · ${c.rows-c.refused} compared${c.refused?` · ${c.refused} refused`:''} · ${c.societies.map(s=>`<i class="${hue(s)}"></i>${e(s)}`).join(' ')}</small>`,c.id,'ec-card')).join('')}</div>`
 const threadCards=v=>`<div class="ec-cards">${v.map(t=>act('opent',`<b>${e(t.title)}</b><span>${e(t.standfirst)}</span><small>${t.stops} stops in ${t.journeys.length} journey${t.journeys.length>1?"s":""} · ${e(yearText(String(t.span[0])))}–${e(yearText(String(t.span[1])))}</small>`,t.id,'ec-card')).join('')}</div>`
 // ---------------------------------------------------------------- widget
 const widget=w=>`<div class="bio-w lg-w ec-w" data-histecon="${e(w.id)}"><div class="bio-wait">Loading…</div></div>`
 async function body(view,o,key){
  if(!order)await known()
  if(view==='compare')return compareHtml(await get('econ-compare?'+q({id:o.item})),key)
  if(view==='afford'){const id=local.get(key)?.wage||o.wage||(await get('econ?topic=wage&limit=1')).items[0]?.id;return id?affordHtml(await get('econ-afford?'+q({wage:id})),key):empty('No wage is recorded yet.')}
  if(view==='thread')return threadHtml(await get('thread?'+q({id:local.get(key)?.thread||o.item})),key)
  if(view==='factors')return factorsHtml(await get('econ-factors'),o.society)
  if(view==='facts')return factsHtml(await get('econ?'+q({society:o.society,topic:o.topic,q:o.query,ids:o.item})))
  return gridHtml(await get('econ?limit=1'))
 }
 async function paint(node,w){
  const seq=node._seq=(node._seq||0)+1
  try{const html=await body(w.view||'coverage',w,w.id);if(node._seq===seq)node.innerHTML=html}
  catch(err){if(node._seq===seq)node.innerHTML=empty(err.message)+btn('editwidget','Edit this widget',w.id,'textlink')}
 }
 const find=id=>(state().study?.widgets||[]).find(k=>k.id===id)
 function hydrate(root=document){
  const eye=new IntersectionObserver((v,o)=>{for(const x of v)if(x.isIntersecting){o.unobserve(x.target);const w=find(x.target.dataset.histecon);if(w)paint(x.target,w)}},{rootMargin:'500px'})
  for(const n of root.querySelectorAll('[data-histecon]'))if(find(n.dataset.histecon))eye.observe(n)
  if(root.querySelector('[data-histecon]')&&!lists)Promise.all([get('econ-comparisons'),get('threads')]).then(([c,t])=>lists={c:c.items,t:t.items}).catch(()=>{})
 }
 function editor(w){
  if(w.type!=='histecon')return ''
  const item=w.view==='thread'?lists?.t:w.view==='compare'?lists?.c:null
  return select('Show','view',VIEWS,w.view||'coverage',null)+(item?select(w.view==='thread'?'Subject':'Comparison','item',item.map(x=>[x.id,x.title]),w.item||'',null):field('Record: a comparison, a thread or observations separated by commas','item',w.item||''))+field('Wage, for what a day buys','wage',w.wage||'')+field('Society','society',w.society||'')+field('Topic','topic',w.topic||'')+field('Words','query',w.query||'')
 }
 // An essay may carry a comparison or a thread as a paragraph of its own.
 openers.embed=root=>{for(const n of root.querySelectorAll('[data-econ-embed]:not([data-on])')){n.dataset.on='1';const [kind,id]=n.dataset.econEmbed.split('|'),key='x'+Math.random().toString(36).slice(2,9);body(kind==='cmp'?'compare':'thread',{item:id},key).then(h=>n.innerHTML=h,err=>n.innerHTML=empty(err.message))}}
 // ---------------------------------------------------------------- workspace
 const isOpen=()=>!!space&&!space.hidden
 function close(){if(!space)return;space.hidden=true;document.body.classList.remove('lang-open');if(location.hash.startsWith('#econ'))history.replaceState(null,'',location.pathname)}
 function mount(){
  if(space)return
  space=document.createElement('section');space.id='econ-space';space.hidden=true;space.setAttribute('aria-label','Historical Economics workspace');document.body.append(space)
  space.addEventListener('input',ev=>{if(ev.target.id==='econ-q'){clearTimeout(S.timer);S.timer=setTimeout(()=>{S.words=ev.target.value.trim();S.tab='facts';S.item='';tabs();pane()},200)}})
  document.addEventListener('keydown',ev=>{if(ev.key!=='Escape'||ev.defaultPrevented||!isOpen()||dialog.open)return
   if([...document.querySelectorAll('#bio-space:not([hidden]),#carto-space:not([hidden]),#lang-space:not([hidden])')].some(x=>+x.style.zIndex>+space.style.zIndex))return
   ev.preventDefault();close()})
 }
 const tabs=()=>{space.querySelector('.lg-tabs').innerHTML=TABS.map(([k,l])=>act('tab',l,k,S.tab===k?'lit':'')).join('')}
 async function open(o={}){
  mount();if(dialog.open)dialog.close()
  Object.assign(S,{item:'',society:'',topic:'',words:''},o)
  space.hidden=false;document.body.classList.add('lang-open')
  space.style.zIndex=Math.max(30,...[...document.querySelectorAll('#bio-space,#carto-space,#lang-space')].map(x=>+x.style.zIndex||0))+1
  const st=state()
  space.innerHTML=`<header class="bio-bar"><div><b>Historical Economics</b><span>What people earned, paid, made and owed</span></div><label class="search">${icon('search',18)}<input id="econ-q" type="search" autocomplete="off" placeholder="Search observations" aria-label="Search economic observations" value="${e(S.words)}"></label><nav class="lg-tabs"></nav><div class="spacer"></div>${act('close',st.view==='board'&&st.study?'← Back to '+e(st.study.name):'Close','','primary')}</header><main class="lg-pane ec-w" aria-live="polite"></main>`
  tabs();await pane()
 }
 async function pane(){
  const node=space.querySelector('.lg-pane'),seq=++S.token,done=h=>{if(seq===S.token){node.innerHTML=h;node.scrollTop=0}}
  try{
   const r=await known(),pin=(v,t)=>state().study&&state().view==='board'?`<div class="row">${act('pin','Add to “'+e(state().study.name)+'”',v+'|'+t,'outline')}</div>`:''
   history.replaceState(null,'',location.pathname+'#econ='+encodeURIComponent(S.tab+(S.item?':'+S.item:'')))
   if(S.tab==='overview'){const [c,t]=await Promise.all([get('econ-comparisons'),get('threads')])
    if(!r.total)return done(empty('No economic observation has been loaded yet.'))
    return done(`<p class="ec-stand">Every figure keeps the unit of its source. Every conversion is cited. A comparison that the units or the evidence cannot carry is refused, and says why.</p><h3>Comparisons</h3>${comparisonCards(c.items)}<h3>Subjects that run through the journeys</h3>${threadCards(t.items)}<h3>What is covered</h3>${gridHtml(r)}`)}
   if(S.tab==='compare'){if(!S.item)return done(comparisonCards((await get('econ-comparisons')).items));return done(act('tab','← All comparisons','compare')+await body('compare',{item:S.item},'space')+pin('compare',S.item))}
   if(S.tab==='thread'){if(!S.item)return done(threadCards((await get('threads')).items));local.set('space',{...local.get('space'),thread:S.item});return done(await body('thread',{item:S.item},'space')+pin('thread',S.item))}
   if(S.tab==='afford'){const h=await body('afford',{wage:S.wage},'space');return done(h+pin('afford',local.get('space')?.wage||S.wage))}
   if(S.tab==='factors')return done(factorsHtml(await get('econ-factors')))
   const v=await get('econ?'+q({society:S.society,topic:S.topic,q:S.words}))
   done(`<div class="lg-filter">${act('soc','All societies','','chip'+(S.society?'':' on'))}${r.societies.map(s=>act('soc',e(s.id)+' <b>'+s.n+'</b>',s.id,'chip'+(S.society===s.id?' on':''))).join('')}</div><div class="lg-filter">${act('topic','All topics','','chip'+(S.topic?'':' on'))}${r.topics.map(t=>act('topic',e(t),t,'chip'+(S.topic===t?' on':''))).join('')}</div>`+factsHtml(v))
  }catch(err){done(empty(err.message))}
 }
 const redraw=key=>{if(key==='space')return pane();const n=document.querySelector(`[data-histecon="${CSS.escape(key)}"]`),w=find(key);if(n&&w)return paint(n,w)}
 document.addEventListener('change',ev=>{const k=ev.target.dataset?.ecWage;if(k){local.set(k,{...local.get(k),wage:ev.target.value,base:false});if(k==='space')S.wage=ev.target.value;redraw(k)}})
 async function handle(a,v,b){
  const [key,rest='']=v.split('|'),h=local.get(key)||{}
  switch(a){
   case 'e-open':return open({tab:v||'overview'})
   case 'e-close':return close()
   case 'e-tab':S.item='';S.tab=v;tabs();return pane()
   case 'e-compare':return open({tab:'compare',item:v})
   case 'e-opent':return open({tab:'thread',item:v})
   case 'e-thread':if(key==='space')S.item=rest;local.set(key,{...h,thread:rest});return document.querySelector(`[data-histecon="${CSS.escape(key)}"]`)||key==='space'?redraw(key):open({tab:'thread',item:rest})
   case 'e-stop':return toStop(key,rest)
   case 'e-fact':return fact(v)
   case 'e-factor':return factor(v)
   case 'e-cell':return open({tab:'facts',society:key,topic:rest})
   case 'e-soc':S.society=v;return pane()
   case 'e-topic':S.topic=v;return pane()
   case 'e-base':local.set(key,{...h,base:!!rest});return redraw(key)
   case 'e-log':case 'e-sort':{const box=b.closest('.ec-cmp'),d=await get('econ-compare?'+q({id:rest}));if(a==='e-sort')h.sort=!h.sort;else h.log=!b.textContent.startsWith('Linear');local.set(key,h);box.outerHTML=compareHtml(d,key);return}
   case 'e-pin':{const st=state(),w={type:'histecon',view:key,size:key==='afford'?2:3};if(key==='afford')Object.assign(w,{wage:rest,title:'What a day buys'});else Object.assign(w,{item:rest,title:(key==='thread'?(await get('thread?'+q({id:rest}))):(await get('econ-compare?'+q({id:rest})))).title.slice(0,80)})
    await save({...st.study,widgets:[...st.study.widgets,w]});return notify('Added to '+st.study.name)}
  }
 }
 return {widget,hydrate,editor,open,close,isOpen,act:handle}
}
