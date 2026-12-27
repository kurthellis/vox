// The Historical Atlas. One map and one clock over every journey, and the way out to the applications that hold
// the numbers (Econoland) and the texts (Scriptorium). Vox keeps references to them, never copies: a series or a
// passage is read when it is shown, and a missing application leaves the reference readable and says so.
import {reader,openers} from './instruments.js'
import {openMap,blank} from './mapkit.js'
import {yearText,amount} from './journey.js'
const VIEWS=[['world','Map, clock and what happened at the same time'],['dossier','One place, civilization, theme, person or event'],['numbers','A series read from Econoland'],['passage','A passage read from Scriptorium']]
const TRAVEL={documented:'Documented',probable:'Probable',uncertain:'Uncertain',disputed:'Disputed'}
const APP={econoland:'Econoland',scriptorium:'Scriptorium'}
const REL={same:'The same country record',"part of":'Part of this country record',contains:'Contains this country record',successor:'A later state on part of the territory',overlaps:'Overlaps this country record',
 measures:'Measures it',proxy:'Stands in for it',context:'Context only',contemporary:'Written at the time',later:'Written later',thematic:'Same question, no link shown',refused:'Refused'}
const relOf=l=>l.says?l.says:l.contact?'Same question, link documented':REL[l.relation]
const SURE={documented:'documented',probable:'probable',uncertain:'uncertain',disputed:'disputed'}
const A=-200,B=2020
const LIVE=2

export function historicalAtlas({state,api,btn,icon,e,link,modal,field,select,empty,queryString,dialog,save,notify}){
 const read=reader(api),wait=ms=>new Promise(ok=>setTimeout(ok,ms))
 // A slow application is asked again before the page says anything.
 const get=async path=>{for(let n=0;;n++){const r=await read(path+(n?(path.includes('?')?'&':'?')+'again='+n:''));if(!r?.busy||n>1)return r;await wait(2500)}}
 const q=o=>String(queryString(Object.fromEntries(Object.entries(o).filter(([,v])=>v!==''&&v!=null))))
 const act=(a,html,v='',cls='textlink',tip='')=>btn('h-'+a,html,v,cls,tip)
 const local=new Map(),live=new Map(),refs=new Map(),trail=[]
 let space=null,cat=null,all=null,partners=null,themes=[]
 const world=async()=>{
  const w=await get('atlas-world')
  if(w===all?.raw)return all
  const lanes=w.civilizations.map(c=>({id:c.id,title:c.title,j:c.journeys,civ:true,span:c.span})),held=new Set(lanes.flatMap(l=>l.j))
  for(const j of w.journeys)if(!held.has(j.id))lanes.push({id:'',title:j.title,j:[j.id],span:j.span})
  lanes.sort((a,b)=>a.span[0]-b.span[0])
  return all={raw:w,...w,lanes,byId:new Map(w.places.map(p=>[p.id,p])),jn:new Map(w.journeys.map(j=>[j.id,j]))}
 }
 const st=key=>local.get(key)
 const find=id=>(state().study?.widgets||[]).find(k=>k.id===id)
 const out=(app,to,label)=>`<a class="ha-out" href="/open/${app}?to=${encodeURIComponent(to)}" target="_blank" rel="noreferrer">${e(label)} ${icon('link',13)}</a>`
 const go=(id,html,cls='textlink')=>act('go',html,id,cls)
 const sources=v=>v?.length?`<details class="lg-notes"><summary>${v.length} source${v.length>1?'s':''}</summary><ol>${v.map(x=>`<li>${x.url?link(x.url,x.title):e(x.title)} <small>${e([x.publisher,x.kind,x.published&&'published '+x.published,x.accessed&&'read '+x.accessed].filter(Boolean).join(' · '))}</small></li>`).join('')}</ol></details>`:''
 const span=(a,b)=>a==null&&b==null?'':a===b?yearText(a):`${a==null?'':yearText(a)}–${b==null?'':yearText(b)}`
 const nameAt=(p,y)=>p.names?.find(n=>(n[1]??-1e9)<=y&&(n[2]??1e9)>=y)?.[0]||p.name
 const holds=(spans,y)=>spans.some(([a,b])=>a<=y&&b>=y)
 const pid=p=>p.id.includes('|')?'place:'+p.id:p.id
 const laneOf=j=>all.lanes.find(l=>l.j.includes(j))
 // ---------------------------------------------------------------- references to the other applications
 const absent=r=>`<div class="ha-absent" role="status"><b>${e(r.absent)}.</b> The reference is kept. ${act('retry','Try again',r.app)} ${r.busy?'':`<small>Open ${e(APP[r.app])} from Omni first.</small>`}</div>`
 const stale=t=>t?`<p class="ec-warn">Read at ${new Date(t*1000).toLocaleTimeString()}. The application does not answer now.</p>`:''
 const changed=(now,then)=>then&&then!==now?`<p class="ec-warn">The source has changed since this reference was saved. What you see is its present state.</p>`:''
 const recipeOf=v=>typeof v==='string'?JSON.parse(v):v
 const years=r=>r.params.years?span(...r.params.years):''
 function toEcon(r,at){
  if((partners?.econoland?.links||[]).includes('view'))return out('econoland','history=view:'+JSON.stringify(r),'Open this comparison in Econoland')
  if(at)return out('econoland',at,at.startsWith('study=')?'Open the Study in Econoland':'Open in Econoland')
  const c=r.params.ents?.[0]
  return out('econoland',c?'history=country:'+c:'history=library','Open in Econoland')
 }
 async function numbersHtml(o,pin=''){
  const r=recipeOf(o.recipe),d=await get('partner-numbers?'+q({recipe:JSON.stringify(r)}))
  partners??=await get('partners')
  if(d.absent)return absent(d)+`<p class="lg-hint">${e(r.items.join(', '))} · ${e((r.params.ents||[]).join(', '))} · ${e(years(r))}</p>`
  const f=d.figure
  Object.assign(f,{definition:d.items.map(i=>i.label+'. '+(i.note||'')).join(' '),caveat:[...d.warnings,...d.notes].join(' '),form:'line'})
  const y=o.year,near=s=>s.points.reduce((a,b)=>y!=null&&Math.abs(b.t-y)<Math.abs(a.t-y)?b:a,s.points.at(-1))
  return `${openers.figure(f,{plain:true})}${d.warnings.map(t=>`<p class="ec-warn">${e(t)}</p>`).join('')}
   ${d.excluded.length?`<p class="ec-why">Left out by Econoland: ${d.excluded.map(x=>e([x.name||x.ent,x.why||x.reason||x.note].filter(Boolean).join(', '))).join(' · ')}</p>`:''}
   <div class="ha-values"><small>${y!=null&&!f.axis?'Nearest to '+e(yearText(y)):'Latest'}. Select a value for its source.</small>${f.series.map(s=>{const p=near(s),t=f.axis?(s.zero??0)+ +p.t:+p.t;return act('point',`${e(s.label)} <b>${amount(p.v)}</b> <small>${e(yearText(t))} · ${e(p.basis)}</small>`,s.item+'|'+s.ent+'|'+t,'chip')}).join('')}</div>
   <details class="lg-notes"><summary>${d.items.length} source${d.items.length>1?'s':''} · edition kept by Econoland</summary><ol>${d.items.map(i=>`<li>${e(i.label)} <small>${e([i.unit,i.basis&&(typeof i.basis==='string'?i.basis:''),i.source&&(typeof i.source==='string'?i.source:i.source.title||i.source.name||i.source.short||i.source.id)].filter(Boolean).join(' · '))}</small></li>`).join('')}</ol></details>
   ${changed(d.digest,o.seen)}${stale(d.stale)}<div class="row wrap">${toEcon(r,o.open)}${pin?act('pin','Add to Study',pin+'|'+d.digest,'outline'):''}</div>`
 }
 // The passage's own reference without the work's short name: Deut.23.20 becomes 23.20.
 const placeIn=p=>p.ref?.startsWith(p.work+'.')?p.ref.slice(p.work.length+1):p.label
 const lines=p=>`<div class="ha-text" ${p.edition==='oshb'?'dir="rtl"':''}><small dir="ltr">${e([p.about?.author,(p.about?.title||p.work)+' '+placeIn(p)].filter(Boolean).join(' · '))}</small><p${/[\u1f00-\u1fff]/.test(p.body.normalize('NFC'))?' class="grc" lang="grc"':''}>${e(p.body.normalize('NFC'))}</p></div>`
 async function passageHtml(o,pin=''){
  const d=await get('partner-passage?'+q({key:o.passage,beside:o.beside}))
  if(d.absent)return absent(d)+`<p class="lg-hint">${e(o.passage)}</p>`
  return `<div class="ha-pair">${lines(d)}${d.beside?d.beside.error?`<div class="ec-why">${e(d.beside.error)}</div>`:lines(d.beside):''}</div>
   ${d.about?.period?`<small class="lg-hint">Work dated ${e(d.about.period)}</small>`:''}${changed(d.digest,o.seen)}${stale(d.stale)}
   <div class="row wrap">${out('scriptorium',d.key,'Read on in Scriptorium')}${pin?act('pin','Add to Study',pin+'|'+d.digest,'outline'):''}</div>`
 }
 function reference(l){
  refs.set(l.id,l)
  const tag=`<small class="ha-rel r-${e(l.relation.replace(/\W+/g,'-'))}">${e(relOf(l))}${l.certainty?' · '+e(SURE[l.certainty]):''}${l.t0!=null||l.t1!=null?' · '+e(span(l.t0,l.t1)):''}</small>`
  if(l.relation==='refused')return `<div class="ha-ref no"><b>${e(l.label)}</b><p class="ec-why">Not compared. ${e(l.note)}</p></div>`
  if(l.kind==='entity')return `<div class="ha-ref"><b>${e(l.label)}</b>${tag}${l.note?`<p>${e(l.note)}</p>`:''}${out('econoland','history=country:'+l.target,'Country page in Econoland')}</div>`
  if(l.kind==='work')return `<div class="ha-ref"><b>${e(l.label)}</b>${tag}${l.note?`<p>${e(l.note)}</p>`:''}${out('scriptorium','Library/work/'+l.target,'Open the work in Scriptorium')}</div>`
  if(l.kind==='idea')return `<div class="ha-ref"><b>${e(l.label)}</b>${tag}<p>${e(l.note)}</p>${+(partners?.scriptorium?.version||0).toString().split('.')[0]>=8?out('scriptorium','Observatory/idea/'+l.target+'/0','Open the journey of ideas in Scriptorium'):'<small class="lg-hint">Opens with Scriptorium 8 or later.</small>'}</div>`
  return `<details class="ha-ref" data-ha-ref="${e(l.id)}"><summary><b>${e(l.label)}</b>${tag}</summary>${l.note?`<p>${e(l.note)}</p>`:''}<div class="ha-load"><div class="bio-wait">Reading…</div></div></details>`
 }
 openers.reference=reference
 const references=v=>{
  const part=(t,f)=>{const x=v.filter(f);return x.length?`<h4>${t}</h4>${x.map(reference).join('')}`:''}
  return part('Measured, from Econoland',l=>l.kind==='numbers'&&l.relation!=='refused')+part('In writing, from Scriptorium',l=>l.app==='scriptorium'&&l.relation!=='refused')+part('Comparisons that are refused',l=>l.relation==='refused')+part('How it maps to country records',l=>l.kind==='entity'&&l.relation!=='refused')
 }
 async function load(box){
  const l=refs.get(box.dataset.haRef),node=box.querySelector('.ha-load')
  try{node.innerHTML=l.kind==='numbers'?await numbersHtml({recipe:l.recipe,open:l.open,year:stateOf(box)?.year},'ref|'+l.id):await passageHtml({passage:l.target,beside:l.beside},'ref|'+l.id);openers.paint(node)}
  catch(err){node.innerHTML=empty(err.message)}
 }
 document.addEventListener('toggle',ev=>{const n=ev.target;if(n.matches?.('[data-ha-ref]')&&n.open&&!n._on){n._on=true;load(n)}},true)
 // ---------------------------------------------------------------- the panel
 const eventRow=v=>`<li class="k-${e(v.kind||'')}"><time>${e(yearText(v.t))}</time><div>${go(v.id.startsWith('event:')?v.id:'event:'+v.id,e(v.title),'ha-ev')}</div></li>`
 const people=v=>v?.length?`<h4>People and institutions</h4><div class="jy-people">${v.slice(0,12).map(p=>go('person:'+p.id,`<b>${e(p.name)}</b><small>${e(p.role)}</small>`,'jy-person')).join('')}</div>`:''
 const studies=v=>`<div class="row wrap">${v.filter(j=>j.study).map(j=>btn('study',icon('time',13)+e(j.title),j.study,'chip')).join('')}</div>`
 const together=(y,w,skip='')=>{
  const near=all.events.filter(v=>v.id!==skip&&v.t<=y+w&&(v.end??v.t)>=y-w)
  const rows=all.lanes.map(l=>[l,near.filter(v=>l.j.includes(v.j))]).filter(x=>x[1].length)
  const quiet=all.lanes.filter(l=>l.span[0]<=y&&l.span[1]>=y&&!rows.some(r=>r[0]===l))
  return `${rows.map(([l,v])=>`<div class="ha-same"><h5>${l.civ?go(l.id,e(l.title)):e(l.title)}</h5><ol class="jy-events mini">${v.slice(0,6).map(eventRow).join('')}</ol>${v.length>6?`<small class="lg-hint">and ${v.length-6} more. Narrow the window to see them.</small>`:''}</div>`).join('')||empty('No event is recorded in these years.')}
   ${quiet.length?`<p class="lg-hint">Nothing recorded in these years for ${quiet.map(l=>e(l.title)).join(', ')}. That is a gap in these journeys, not in history.</p>`:''}`
 }
 const moving=s=>{const v=all.crossings.filter(c=>c.t0<=s.year+s.win&&c.t1>=s.year-s.win);return v.length?`<div class="ha-same"><h5>Texts on the move</h5><ol class="jy-events mini">${v.map(c=>`<li class="k-ideas"><time>${e(yearText(c.t0))}</time><div>${go(c.id,e(c.title),'ha-ev')}<small class="jy-kind">${e(c.start.name)} → ${e(c.stop.name)}</small></div></li>`).join('')}</ol></div>`:''}
 const windowed=s=>`<div class="ec-look">${[5,25,50].map(n=>act('window','± '+n+' years',s.key+'|'+n,s.win===n?'lit':'')).join('')}</div>`
 const same=(s,skip='')=>`<details class="ha-more" ${s.id?'':'open'}><summary>At the same time elsewhere · ${e(yearText(s.year))}</summary>${windowed(s)}${together(s.year,s.win,skip)}${moving(s)}</details>`
 function overview(s){
  const g=k=>all.themes.filter(t=>t.group===k)
  return `<small class="lg-kind">${e(yearText(s.year))} · ${all.places.filter(p=>holds(p.spans,s.year)).length} places in ${all.lanes.filter(l=>l.span[0]<=s.year&&l.span[1]>=s.year).length} stories</small><h3>What was happening</h3>${s.key==='space'?`<div class="row">${act('pin','Add this moment to Study','world')}</div>`:''}${windowed(s)}${together(s.year,s.win)}${moving(s)}
   ${all.civilizations.length?`<h4>Start from a civilization</h4><div class="row wrap">${all.civilizations.map(c=>go(c.id,e(c.title),'chip')).join('')}</div>`:''}
   ${g('economy').length?`<h4>Start from the economy</h4><div class="row wrap">${g('economy').map(c=>go(c.id,e(c.title),'chip')).join('')}</div>`:''}
   ${g('ideas').length?`<h4>Start from an idea</h4><div class="row wrap">${g('ideas').map(c=>go(c.id,e(c.title),'chip')).join('')}</div>`:''}`
 }
 const pops=f=>f.length?`<table class="jy-pop">${[...f].sort((a,b)=>parseInt(a.t)-parseInt(b.t)).map(x=>`<tr><th>${e(yearText(x.t))}</th><td><b>${amount(x.v)}</b>${x.lo!=null?` <small>${amount(x.lo)}–${amount(x.hi)}</small>`:''}</td><td><small>${e([x.basis,x.by].filter(Boolean).join(' · '))}</small></td></tr>`).join('')}</table>`:''
 const econ=v=>v.length?`<div class="ec-here">${v.map(f=>btn('e-fact',`<span>${e(f.title)} <small>${e(yearText(f.t))}</small></span><b>${amount(f.v)} <small>${e(f.unit)}</small></b>`,f.id,'')).join('')}</div>`:''
 const chips=(d)=>`${d.threads?.length?`<h4>Subjects through several stories</h4><div class="row wrap">${d.threads.map(t=>btn('e-opent',e(t.title),t.id,'chip')).join('')}</div>`:''}${d.comparisons?.length?`<h4>Comparisons with their working</h4><div class="row wrap">${d.comparisons.map(t=>btn('e-compare',icon('chart',13)+e(t.title),t.id,'chip')).join('')}</div>`:''}`
 function dossier(d,s){
  const head=(k,t='')=>`<small class="lg-kind">${k}</small><h3>${e(d.title)}${t}</h3>`
  if(d.kind==='event')return `${head(`${e(yearText(d.when))} · ${e(d.sort)}`)}<p>${e(d.text)}</p>${d.place?`<div class="row">${go(d.place.id,icon('globe',13)+e(d.place.name),'chip')}</div>`:''}${people(d.people)}${references(d.links)}<h4>Told in</h4>${studies(d.journeys)}${sources(d.evidence)}${same(s,d.id.slice(6))}`
  if(d.kind==='person')return `${head(e(d.role||'Person or institution'),d.native?` <span class="lg-o">${e(d.native)}</span>`:'')}<p>${e(d.text||'')}</p><div class="row">${btn('l-bio',icon('people',13)+'Open the biography',d.entity,'chip')}</div>${d.events.length?`<h4>In the chronology</h4><ol class="jy-events mini">${d.events.map(eventRow).join('')}</ol>`:''}${d.places.length?`<h4>Places</h4><div class="row wrap">${d.places.map(p=>go(p.id,e(p.name),'chip')).join('')}</div>`:''}${references(d.links)}<h4>Told in</h4>${studies(d.journeys)}`
  if(d.kind==='site')return `${head('Place'+(d.parts.length>1?` · ${d.parts.length} stories`:''),d.parts[0].native?` <span class="lg-o">${e(d.parts[0].native)}</span>`:'')}
   ${d.names?.length?`<table class="ha-names"><caption>Its names by date</caption>${d.names.map(n=>`<tr class="${(n.from??-1e9)<=s.year&&(n.to??1e9)>=s.year?'on':''}"><th>${e(n.name)}</th><td>${e(span(n.from,n.to))}</td><td><small>${e(n.note||'')}</small></td></tr>`).join('')}</table>`:''}${d.basis?`<p class="lg-hint">${e(d.basis)}</p>`:''}
   ${d.parts.map((p,i)=>`<details class="ha-part" ${i===0||d.parts.length<3?'open':''}><summary><b>${e(p.title)}</b> <small>${e(p.span[0]!=null?span(...p.span):'')}</small></summary><p>${e(p.role)}</p>${pops(p.pop)}${econ(p.facts)}${p.events.length?`<ol class="jy-events mini">${p.events.map(eventRow).join('')}</ol>`:''}${p.people.length?`<div class="row wrap">${p.people.map(x=>go('person:'+x.id,e(x.name),'chip')).join('')}</div>`:''}${p.study?btn('study','Open this Study',p.study,'textlink'):''}</details>`).join('')}
   ${references(d.links)}${d.civilizations?.length?`<h4>Belongs to</h4><div class="row wrap">${d.civilizations.map(c=>go(c,e(all.civilizations.find(x=>x.id===c)?.title||c),'chip')).join('')}</div>`:''}${sources(d.evidence)}${same(s)}`
  if(d.kind==='crossing')return `${head('A text on the move · '+e(span(d.t0,d.t1)))}<p class="ec-q">${e(d.start.name)} → ${e(d.stop.name)}</p><p><b>Carried by</b> ${e(d.who)}.</p><p>${e(d.text)}</p><small class="ha-rel">${TRAVEL[d.certainty]}</small><p class="lg-hint">The straight line joins two points. It is not the road that was travelled. No specialist has reviewed Scriptorium’s account of these journeys.</p>${+(partners?.scriptorium?.version||0).toString().split('.')[0]>=9?out('scriptorium','Observatory/genealogy/'+d.target,'Follow the texts in Scriptorium'):'<p class="lg-hint">The texts themselves open with Scriptorium 9, which is not running here yet.</p>'}${sources(d.evidence)}${same(s)}`
  if(d.kind==='theme')return `${head(d.group==='ideas'?'Idea':'Economic question')}<p class="ec-q">${e(d.question)}</p>${d.text?`<p>${e(d.text)}</p>`:''}${references(d.links)}${chips(d)}${sources(d.evidence)}`
  return `${head('Civilization · '+e(span(d.t0,d.t1)))}<p class="ec-stand">${e(d.standfirst)}</p>${d.limits?`<p class="ec-warn">${e(d.limits)}</p>`:''}${studies(d.journeys)}${references(d.links)}
   ${d.topics.length?`<h4>Recorded in its own units</h4><div class="row wrap">${d.topics.map(t=>btn('e-cell',e(t.topic)+' <b>'+t.n+'</b>',d.society+'|'+t.topic,'chip')).join('')}</div>`:''}${chips(d)}${people(d.people)}${sources(d.evidence)}${same(s)}`
 }
 async function panel(s){
  if(s.found!=null)return results(s)
  if(s.build)return builder(s)
  if(!s.id)return overview(s)
  const [d]=await Promise.all([get('atlas-node?'+q({id:s.id})),partners??get('partners').then(r=>partners=r).catch(()=>{})])
  return `<div class="row ha-top">${trail.length&&s.key==='space'?act('back','← Back'):''}${act('clear','Overview',s.key)}${s.key==='space'?act('pin','Add to Study','node|'+s.id):''}</div>`+dossier(d,s)+(openers.institution?.(d.institutions)||'')
 }
 async function results(s){
  const r=await get('atlas-find?'+q({q:s.found}))
  return `<small class="lg-kind">Search</small><h3>${e(s.found)}</h3>${r.groups.map(g=>`<h4>${e(g.name)} · ${g.total}</h4><div class="jy-list">${g.items.map(i=>go(i.id,`<b>${e(i.title)}</b><small>${e([i.t!=null&&yearText(i.t),i.note].filter(Boolean).join(' · '))}</small>`,'jy-row')).join('')}</div>`).join('')||empty('No place, person, event or theme of the atlas has this name.')}
   <h4>In the texts</h4><div class="ha-found">${act('texts','Search Scriptorium for “'+e(s.found)+'”',s.found,'outline')}</div>`
 }
 async function builder(s){
  const h=await get('partner-holdings')
  if(h.absent)return absent(h)
  const b=s.build,groups=[...new Set(h.indicators.map(i=>i.group))]
  const names=new Map(h.entities.map(x=>[x.id,x.name]))
  return `<div class="row ha-top">${act('clear','Overview',s.key)}</div><small class="lg-kind">Econoland works out the comparison</small><h3>Compare over time</h3>
   <form class="ha-build" data-ha-build="${e(s.key)}"><label>Series<select name="item">${groups.map(g=>`<optgroup label="${e(g)}">${h.indicators.filter(i=>i.group===g).map(i=>`<option value="${e(i.id)}" ${b.item===i.id?'selected':''}>${e(i.label)} · ${i.first}–${i.last}</option>`).join('')}</optgroup>`).join('')}</select></label>
   <label>And, if wanted<select name="second"><option value="">One series only</option>${h.indicators.map(i=>`<option value="${e(i.id)}" ${b.second===i.id?'selected':''}>${e(i.label)}</option>`).join('')}</select></label>
   <label>Countries<select name="ents" multiple size="7">${h.entities.map(x=>`<option value="${e(x.id)}" ${b.ents.includes(x.id)?'selected':''}>${e(x.name)}</option>`).join('')}</select></label>
   <div class="row"><label>From<input name="from" type="number" value="${b.from}"></label><label>To<input name="to" type="number" value="${b.to}"></label><button class="primary">Compare</button></div></form>
   <small class="ec-key">Country records follow the borders each source chose, often today’s. They are not the states of the time.</small>
   <div class="ha-answer">${b.run?await numbersHtml({recipe:b.run,year:s.year},'recipe|'+encodeURIComponent(JSON.stringify(b.run))).catch(err=>`<p class="ec-why"><b>Econoland refused.</b> ${e(err.message)}</p>`):`<p class="lg-hint">Chosen: ${b.ents.map(k=>e(names.get(k)||k)).join(', ')}</p>`}</div>`
 }
 document.addEventListener('submit',ev=>{const f=ev.target;if(!f.matches?.('[data-ha-build]'))return;ev.preventDefault();ev.stopPropagation();const s=st(f.dataset.haBuild),d=new FormData(f),ents=d.getAll('ents').slice(0,8),item=d.get('item'),second=d.get('second')
  Object.assign(s.build,{item,second,ents,from:+d.get('from'),to:+d.get('to')});s.build.run={items:second&&second!==item?[item,second]:[item],display:'histline',params:{ents,years:[s.build.from,s.build.to]}};update(s)},true)
 // ---------------------------------------------------------------- the clock
 function lanes(s){
  const W=1000,L=172,H=19,T=4,x=y=>L+(W-L-8)*(Math.max(A,Math.min(B,y))-A)/(B-A),rows=all.lanes
  const bottom=T+H*rows.length
  return `<svg viewBox="0 0 ${W} ${bottom+18}" class="ha-lanes" data-ha-clock="${e(s.key)}" role="img" aria-label="Chronology of ${rows.length} stories with ${all.events.length} dated events">
   ${rows.map((l,i)=>`<g><text ${l.civ?`class="go" data-act="h-go" data-val="${e(l.id)}"`:''} x="${L-8}" y="${T+H*i+13}" text-anchor="end">${e(l.title.length>28?l.title.slice(0,27)+'…':l.title)}</text>${l.j.map(k=>all.jn.get(k)).map(j=>`<rect class="ha-life${j.span[0]<=s.year&&j.span[1]>=s.year?' on':''}" x="${x(j.span[0])}" y="${T+H*i+3}" width="${Math.max(2,x(j.span[1])-x(j.span[0]))}" height="${H-6}" rx="3"><title>${e(j.title+' · '+span(...j.span))}</title></rect>`).join('')}${all.events.filter(v=>l.j.includes(v.j)).map(v=>`<path class="ha-tick k-${e(v.kind)}${Math.abs(v.t-s.year)<=s.win?' on':''}" d="M${x(v.t).toFixed(1)} ${T+H*i+4}v${H-8}"/>`).join('')}</g>`).join('')}
   ${[0,500,1000,1500,2000].map(y=>`<text class="t" x="${x(y)}" y="${bottom+13}" text-anchor="middle">${y===0?'1 CE':y}</text>`).join('')}
   <rect class="ha-win" x="${x(s.year-s.win)}" y="${T}" width="${x(s.year+s.win)-x(s.year-s.win)}" height="${bottom-T}"/><path class="ha-now" d="M${x(s.year)} ${T}V${bottom}"/></svg>`
 }
 const clock=s=>`<div class="ha-clock">${act('step','‹',s.key+'|-10','iconbtn','Ten years earlier')}<output>${e(yearText(s.year))}</output>${act('step','›',s.key+'|10','iconbtn','Ten years later')}<input type="range" min="${A}" max="${B}" value="${s.year}" data-ha-year="${e(s.key)}" aria-label="Year"></div>`
 // ---------------------------------------------------------------- the map
 function features(s){
  const y=s.year,out=[],near=new Set(all.events.filter(v=>v.place&&v.t<=y+s.win&&(v.end??v.t)>=y-s.win).map(v=>v.place))
  const civ=all.civilizations.find(c=>c.id===s.id),here=p=>s.id===pid(p)||(s.place&&s.place===p.id)
  for(const c of all.crossings)if(c.id===s.id||(c.t0<=y+s.win&&c.t1>=y-s.win))out.push({type:'Feature',properties:{t:'text',id:c.id,name:c.title,sure:+(c.certainty==='documented'),sel:+(c.id===s.id)},geometry:{type:'LineString',coordinates:[[c.start.lon,c.start.lat],[c.stop.lon,c.stop.lat]]}})
  for(const r of all.routes)if(r.span[0]<=y&&r.span[1]>=y)out.push({type:'Feature',properties:{t:'route',name:r.name,sch:+r.sch},geometry:{type:'LineString',coordinates:r.path}})
  for(const p of all.places){
   const on=holds(p.spans,y),sel=here(p)
   if(!on&&!sel&&!near.has(p.id))continue
   const f=p.pop.filter(v=>Math.abs(v[0]-y)<=60).sort((a,b)=>Math.abs(a[0]-y)-Math.abs(b[0]-y))[0]
   out.push({type:'Feature',properties:{t:'place',id:p.id,name:nameAt(p,y),ev:+near.has(p.id),sel:+sel,own:+(!civ||p.j.some(j=>civ.journeys.includes(j))),r:f?4+Math.sqrt(Math.min(1,f[1]/1.2e6))*15:4,many:p.j.length},geometry:{type:'Point',coordinates:[p.lon,p.lat]}})
  }
  return {type:'FeatureCollection',features:out}
 }
 const mapDoc=(s,view)=>({...blank(),view:view||{center:[62,26],zoom:1.25,bearing:0,pitch:0},layers:[...(s.year>=1886?[{id:'historic-borders',visible:true,opacity:.5,period:Math.min(2019,s.year)}]:[])]})
 function dress(m,s,node){
  const map=m.map,dark=document.documentElement.dataset.theme==='dark',sel=['==',['get','sel'],1],own=['==',['get','own'],1],ev=['==',['get','ev'],1]
  for(const id of ['base-locality','base-region','l-adm1','l-adm2'])if(map.getLayer(id))map.setLayoutProperty(id,'visibility','none')
  if(map.getLayer('l-country'))map.setPaintProperty('l-country','line-opacity',.2)
  if(map.getLayer('base-country'))map.setPaintProperty('base-country','text-opacity',.35)
  map.addSource('ha',{type:'geojson',data:features(s)})
  const add=l=>map.addLayer({source:'ha',...l})
  for(const k of [0,1])add({id:'ha-route'+k,type:'line',filter:['all',['==',['get','t'],'route'],['==',['get','sch'],k]],paint:{'line-color':dark?'#7f98b5':'#5b7a99','line-width':1.3,'line-opacity':.6,...(k?{'line-dasharray':[2,2]}:{})}})
  for(const k of [1,0])add({id:'ha-text'+k,type:'line',filter:['all',['==',['get','t'],'text'],['==',['get','sure'],k]],layout:{'line-cap':'round'},paint:{'line-color':dark?'#c4a5f0':'#7a4fb5','line-width':['case',sel,4,2.4],'line-opacity':.85,...(k?{}:{'line-dasharray':[1.5,2]})}})
  add({id:'ha-place',type:'circle',filter:['==',['get','t'],'place'],paint:{'circle-radius':['get','r'],'circle-color':['case',sel,'#b4532a',ev,'#e09a76',dark?'#3a4d68':'#dfe6ee'],'circle-opacity':['case',own,.9,.25],'circle-stroke-color':['case',sel,dark?'#fff':'#3a1d10',ev,'#b4532a',dark?'#8fa5c2':'#5b7088'],'circle-stroke-width':['case',sel,2.8,['>',['get','many'],1],2,1.1],'circle-stroke-opacity':['case',own,1,.3]}})
  add({id:'ha-label',type:'symbol',filter:['==',['get','t'],'place'],layout:{'text-font':['Segoe UI','sans-serif'],'text-field':['get','name'],'text-size':['case',sel,13,11],'text-variable-anchor':['top','bottom','left','right'],'text-radial-offset':.7,'text-optional':true,'symbol-sort-key':['-',0,['+',['get','r'],['*',60,['get','sel']],['*',12,['get','ev']]]]},paint:{'text-color':dark?'#e8edf7':'#2a2f3a','text-opacity':['case',own,1,.35],'text-halo-color':dark?'#121a26':'#fbfaf6','text-halo-width':1.6}})
  const hit=p=>map.queryRenderedFeatures([[p.x-5,p.y-5],[p.x+5,p.y+5]],{layers:['ha-place']})[0]||map.queryRenderedFeatures([[p.x-5,p.y-5],[p.x+5,p.y+5]],{layers:['ha-text0','ha-text1']})[0]
  map.on('click',ev=>{const f=hit(ev.point)?.properties;if(f)choose(s,f.t==='text'?f.id:pid(all.byId.get(f.id)),false)})
  map.on('mousemove',ev=>{map.getCanvas().style.cursor=hit(ev.point)?'pointer':''})
 }
 async function start(node,s){
  if(live.has(s.key)||node._busy)return
  node._busy=true
  const dressed=document.documentElement.dataset.theme;let again=false
  try{
   cat??=await get('geo-catalog')
   while(live.size>=LIVE)drop(live.keys().next().value)
   const host=node.querySelector('.ha-map'),box=document.createElement('div');box.className='ct-canvas';host.append(box)
   const m=await openMap(box,mapDoc(s,s.view),{catalog:cat,api:get,compact:true,on:{first:()=>host.querySelector('.ct-wait')?.remove(),view:v=>{s.view=v},error:x=>node.dataset.error=x}})
   if(!node.isConnected||dressed!==document.documentElement.dataset.theme){m.destroy();box.remove();again=node.isConnected;return}   // The theme changed while the map was opening.
   dress(m,s,node);live.set(s.key,{map:m,node,box});host.querySelector('.ct-wait')?.remove()
  }catch(err){node.querySelector('.ha-map').innerHTML=`<div class="ct-wait">${e(/webgl/i.test(err.message||err)?'This browser could not start its map graphics. The clock and the panel still work.':'The map could not be opened. '+(err.message||err))}</div>`}
  finally{node._busy=false;if(again)start(node,s)}
 }
 function drop(key){const x=live.get(key);if(!x)return;live.delete(key);x.map.destroy();x.box.remove();const h=x.node.querySelector('.ha-map');if(h&&!h.querySelector('.ct-wait'))h.insertAdjacentHTML('beforeend','<div class="ct-wait">Map loads when it is in view</div>')}
 const inView=new IntersectionObserver(list=>{for(const x of list){const s=st(x.target.dataset.haStage);if(!s)continue;if(x.isIntersecting)start(x.target,s);else drop(s.key)}},{rootMargin:'140px'})
 // ---------------------------------------------------------------- drawing
 const stage=s=>`<div class="ha-stage" data-ha-stage="${e(s.key)}"><div class="ha-main"><div class="ha-clockbox"></div><div class="ha-map" aria-label="Map of the year chosen"><div class="ct-wait">Map loads when it is in view</div></div><div class="ha-chron"></div><small class="ec-key">Orange: something is recorded here within the window. Circle area follows a population figure within 60 years, where one exists. Coastlines are today’s. A dashed route is schematic. Purple: a text that moved, dotted where this is only probable.</small></div><div class="ha-side" aria-live="polite"></div></div>`
 function tick(s){            // Only what depends on the year. Runs while the slider moves.
  const node=document.querySelector(`[data-ha-stage="${CSS.escape(s.key)}"]`);if(!node||!all)return
  const chron=node.querySelector('.ha-chron');chron.innerHTML=lanes(s)
  if(chron.scrollWidth>chron.clientWidth)chron.scrollLeft=(172+(s.year-A)/(B-A)*820)/1000*chron.scrollWidth-chron.clientWidth/2   // Narrow screens keep the year in sight.
  const o=node.querySelector('output');if(o)o.textContent=yearText(s.year)
  const m=live.get(s.key);if(m){m.map.map.getSource('ha')?.setData(features(s));if((s.year>=1886)!==!!s.border||s.year>=1886){s.border=s.year>=1886;clearTimeout(s.bt);s.bt=setTimeout(()=>live.get(s.key)?.map.set(mapDoc(s,s.view)),250)}}
 }
 async function update(s,{keep=false}={}){
  const seq=s.seq=(s.seq||0)+1
  if(s.key==='space')history.replaceState(null,'',location.pathname+'#atlas='+encodeURIComponent((s.id||'')+'@'+s.year))
  await world()
  const node=document.querySelector(`[data-ha-stage="${CSS.escape(s.key)}"]`);if(!node)return
  const box=node.querySelector('.ha-clockbox');if(!box.firstChild)box.innerHTML=clock(s);else{box.querySelector('input').value=s.year}
  tick(s)
  let html;try{html=await panel(s)}catch(err){html=act('clear','Overview',s.key)+empty(err.message)}
  if(s.seq!==seq)return
  const side=node.querySelector('.ha-side');side.innerHTML=html;if(!keep)side.scrollTop=0;openers.paint(side)
  inView.observe(node)
 }
 const stateOf=n=>{const k=n.closest('[data-ha-stage]')?.dataset.haStage;return k&&st(k)}
 async function choose(s,id,move=true){
  if(id.startsWith('year:')){s.year=+id.slice(5);s.id='';s.found=null;return update(s)}
  if(s.key==='space'&&(s.id||s.found!=null)&&s.id!==id)trail.push({id:s.id,year:s.year,found:s.found})
  s.id=id;s.found=null;s.build=null
  await world()
  const p=all.byId.get(id.replace(/^place:/,'')),ev=id.startsWith('event:')&&all.events.find(v=>v.id===id.slice(6)),c=all.civilizations.find(x=>x.id===id),leg=all.crossings.find(x=>x.id===id)
  if(leg&&(s.year<leg.t0||s.year>leg.t1))s.year=Math.round((leg.t0+leg.t1)/2)
  if(ev)s.year=ev.t
  s.place=ev?ev.place:''
  if(p&&!holds(p.spans,s.year))s.year=Math.round((p.spans[0][0]+p.spans[0][1])/2)
  if(c&&(s.year<c.span[0]||s.year>c.span[1]))s.year=Math.round((c.span[0]+c.span[1])/2)
  const m=live.get(s.key)?.map.map,at=p||(ev&&all.byId.get(ev.place))
  if(m&&move){if(at)m.easeTo({center:[at.lon,at.lat],zoom:Math.max(m.getZoom(),3.2),duration:600});else if(leg)m.fitBounds([[Math.min(leg.start.lon,leg.stop.lon),Math.min(leg.start.lat,leg.stop.lat)],[Math.max(leg.start.lon,leg.stop.lon),Math.max(leg.start.lat,leg.stop.lat)]],{padding:70,maxZoom:5,duration:600});else if(c?.frame)m.easeTo({center:c.frame.center,zoom:c.frame.zoom,duration:600})}
  return update(s)
 }
 const widget=w=>(w.view||'world')==='world'?`<div class="bio-w lg-w ec-w ha-w" data-ha="${e(w.id)}">${stage(mine(w))}</div>`:`<div class="bio-w lg-w ec-w ha-w" data-ha="${e(w.id)}"><div class="bio-wait">Loading…</div></div>`
 function mine(w){let s=local.get(w.id);const mark=[w.view,w.node,w.year].join('|');if(!s||s.mark!==mark)local.set(w.id,s={key:w.id,id:w.node||'',year:+(w.year||1100),win:25,found:null,mark});return s}
 async function paint(node,w){
  const v=w.view||'world',s=mine(w)
  if(v==='world')return update(s)
  try{
   if(v==='dossier'){await world();partners??=await get('partners').catch(()=>null);const d=await get('atlas-node?'+q({id:w.node}));if(d.t0!=null&&(s.year<d.t0||s.year>(d.t1??B)))s.year=d.t0;node.innerHTML=`<div class="ha-solo" data-ha-stage="${e(s.key)}">${dossier(d,s)}</div>`}
   else node.innerHTML=(w.relation?`<p class="ha-relation">${e(w.relation)}</p>`:'')+(w.note?`<p>${e(w.note)}</p>`:'')+(v==='numbers'?await numbersHtml({...w,year:w.year?+w.year:null}):await passageHtml(w))
   openers.paint(node)
  }catch(err){node.innerHTML=empty(err.message)+btn('editwidget','Edit this widget',w.id,'textlink')}
 }
 function hydrate(root=document){
  for(const [k,x] of [...live])if(!x.node.isConnected){x.map.destroy();live.delete(k)}
  const eye=new IntersectionObserver((v,o)=>{for(const x of v)if(x.isIntersecting){o.unobserve(x.target);const w=find(x.target.dataset.ha);if(w)paint(x.target,w)}},{rootMargin:'400px'})
  for(const n of root.querySelectorAll('[data-ha]'))if(find(n.dataset.ha))eye.observe(n)
 }
 const editor=w=>w.type!=='atlas'?'':select('Show','view',VIEWS,w.view||'world',null)+field('Year to begin with','year',w.year||'')+field('Record: a civilization, place, theme, person or event','node',w.node||'')+field('Econoland recipe','recipe',w.recipe||'')+field('Scriptorium passage','passage',w.passage||'')+field('Second edition beside it','beside',w.beside||'')+field('How it relates to this Study','relation',w.relation||'')+field('Note','note',w.note||'')
 // ---------------------------------------------------------------- the workspace
 const isOpen=()=>!!space&&!space.hidden
 function close(){if(!space)return;space.hidden=true;drop('space');document.body.classList.remove('lang-open');if(location.hash.startsWith('#atlas='))history.replaceState(null,'',location.pathname)}
 function mount(){
  if(space)return
  space=document.createElement('section');space.id='atlas-space';space.hidden=true;space.setAttribute('aria-label','Historical Atlas workspace');document.body.append(space)
  space.addEventListener('input',ev=>{if(ev.target.id==='atlas-q'){const s=st('space');clearTimeout(s.timer);s.timer=setTimeout(()=>{const v=ev.target.value.trim();s.build=null;s.found=v.length>1?v:null;update(s)},220)}})
  document.addEventListener('keydown',ev=>{if(ev.key!=='Escape'||ev.defaultPrevented||!isOpen()||dialog.open)return
   if([...document.querySelectorAll('#bio-space:not([hidden]),#carto-space:not([hidden]),#lang-space:not([hidden]),#econ-space:not([hidden]),#inst-space:not([hidden])')].some(x=>+x.style.zIndex>+space.style.zIndex))return
   ev.preventDefault();close()})
 }
 async function open(o={}){
  mount();if(dialog.open)dialog.close()
  const s=st('space')||{key:'space',id:'',year:1100,win:25,found:null}
  Object.assign(s,{found:null,build:null},o);local.set('space',s);drop('space')
  space.hidden=false;document.body.classList.add('lang-open')
  space.style.zIndex=Math.max(30,...[...document.querySelectorAll('#bio-space,#carto-space,#lang-space,#econ-space,#inst-space')].map(x=>+x.style.zIndex||0))+1
  const v=state()
  space.innerHTML=`<header class="bio-bar"><div><b>Historical Atlas</b><span>One map, one clock, every story</span></div><label class="search">${icon('search',18)}<input id="atlas-q" type="search" autocomplete="off" placeholder="A place by any of its names, a person, an event, a theme" aria-label="Search the atlas"></label>${act('build',icon('chart',14)+'Compare over time')}<span class="ha-who"></span><div class="spacer"></div>${act('close',v.view==='board'&&v.study?'← Back to '+e(v.study.name):'Close','','primary')}</header><main class="ha-pane ec-w lg-w">${stage(s)}</main>`
  who();await update(s)
 }
 async function who(fresh){if(fresh||!partners)partners=await get('partners?'+q({at:Date.now()})).catch(()=>null);const n=space?.querySelector('.ha-who');if(n&&partners)n.innerHTML=Object.entries(partners).map(([k,p])=>`<small class="${p.running?'yes':'no'}" title="${e(p.title+(p.running?' '+p.version+' is running':' is not running. Its references stay readable.'))}">${e(p.title)}</small>`).join('')}
 const parse=v=>{const [id,y]=decodeURIComponent(v).split('@');return {id:/^[\w:|.\-]{0,120}$/.test(id)?id:'',...(y&&/^-?\d{1,4}$/.test(y)?{year:Math.max(A,Math.min(B,+y))}:{})}}
 addEventListener('hashchange',()=>{if(location.hash.startsWith('#atlas='))open(parse(location.hash.slice(7)))})   // An address followed from another application, or typed.
 document.addEventListener('input',ev=>{const k=ev.target.dataset?.haYear;if(!k)return;const s=st(k);s.year=+ev.target.value;tick(s)})
 document.addEventListener('change',ev=>{const k=ev.target.dataset?.haYear;if(k)update(st(k),{keep:true})})
 document.addEventListener('click',ev=>{const c=ev.target.closest?.('[data-ha-clock]');if(!c||ev.target.closest('[data-act]'))return
  const r=c.getBoundingClientRect(),x=(ev.clientX-r.left)/r.width*1000,s=st(c.dataset.haClock);if(x<172)return;s.year=Math.round(A+(x-172)/(1000-180)*(B-A));if(s.found!=null)s.found=null;update(s,{keep:true})})
 async function point(v){
  const [item,ent,year]=v.split('|'),d=await get('partner-point?'+q({item,ent,year}))
  if(d.absent)return modal('Where this value comes from',absent(d))
  const t=x=>x==null?'':typeof x==='object'?[x.title||x.name||x.label,x.edition||x.version,x.publisher].filter(Boolean).join(' · '):String(x)
  modal('Where this value comes from',`<div class="ec-fact"><p class="ec-big"><b>${e(typeof d.value==='number'?amount(d.value):t(d.value))}</b> ${e(d.item?.unit||'')}</p><dl><dt>Series</dt><dd>${e(t(d.item?.label||d.item))}</dd><dt>Country record</dt><dd>${e(t(d.country))}</dd><dt>Year</dt><dd>${e(yearText(d.year))}</dd><dt>What kind of figure</dt><dd>${e([t(d.nature),t(d.means)].filter(Boolean).join('. '))}</dd>${d.rule?`<dt>How it was read</dt><dd>${e(t(d.rule))}</dd>`:''}<dt>Source</dt><dd>${d.source?.page?link(d.source.page,t(d.source)):e(t(d.source))}</dd>${d.source?.limits?`<dt>Limits</dt><dd>${e(d.source.limits)}</dd>`:''}${d.source?.licence?.name?`<dt>Licence</dt><dd>${e(d.source.licence.name)}</dd>`:''}</dl>
   ${d.others?.length?`<h4>What other sources say</h4><ul>${d.others.map(o=>`<li>${e([t(o.label||o.item||o),o.value!=null&&amount(o.value),o.unit,o.year].filter(Boolean).join(' · '))}</li>`).join('')}</ul>`:''}${out('econoland','history=country:'+ent,'Open the country page in Econoland')}</div>`)
 }
 async function pin(v){
  const s=state();if(!s.study)return
  const [kind,a,b]=v.split('|').length>3?[v.split('|')[0],v.split('|').slice(1).join('|')]:v.split('|')
  let w
  if(kind==='node'){const id=v.slice(5),d=await get('atlas-node?'+q({id}));w={type:'atlas',view:'dossier',node:id,year:String(st('space').year),title:d.title.slice(0,80),size:2}}
  else if(kind==='world')w={type:'atlas',view:'world',year:String(st('space').year),node:st('space').id,title:'The world in '+yearText(st('space').year),size:3,density:'expanded'}
  else if(kind==='recipe'){const r=decodeURIComponent(a);w={type:'atlas',view:'numbers',recipe:r,seen:b,title:JSON.parse(r).items.join(' and ').slice(0,80),relation:'Your own comparison',size:2,density:'expanded'}}
  else{const l=refs.get(a),relation=relOf(l)+(l.certainty?' · '+SURE[l.certainty]:'');w=l.kind==='numbers'?{type:'atlas',view:'numbers',recipe:JSON.stringify(l.recipe),...(l.open?{open:l.open}:{}),seen:b,relation,note:l.note||'',title:l.label.slice(0,80),size:2,density:'expanded'}:{type:'atlas',view:'passage',passage:l.target,beside:l.beside||'',seen:b,relation,note:l.note||'',title:l.label.slice(0,80),size:2}}
  await save({...s.study,widgets:[...s.study.widgets,w]});notify('Added to '+s.study.name)
 }
 async function handle(a,v,b){
  const [key,rest='']=v.split('|'),s=stateOf(b)
  switch(a){
   case 'h-open':return open(v?parse(v):{})
   case 'h-close':return close()
   case 'h-go':return s&&s.key!=='space'&&find(s.key)?.view==='dossier'?open({id:v}):choose(s||st('space'),v)
   case 'h-back':{const x=trail.pop(),t=st('space');Object.assign(t,x||{id:''});return update(t)}
   case 'h-clear':Object.assign(st(key),{id:'',found:null,build:null,place:''});if(key==='space')trail.length=0;return update(st(key))
   case 'h-step':{const t=st(key);t.year=Math.max(A,Math.min(B,t.year+ +rest));return update(t,{keep:true})}
   case 'h-window':{const t=st(key);t.win=+rest;const w=find(key);return w&&w.view==='dossier'?paint(document.querySelector(`[data-ha="${CSS.escape(key)}"]`),w):update(t,{keep:true})}
   case 'h-build':{const t=st('space');t.found=null;t.build??={item:'gdp_pc.mpd23',second:'',ents:['GBR','CHN','JPN'],from:1000,to:1913};return update(t)}
   case 'h-texts':{const box=b.closest('.ha-found');box.innerHTML='<div class="bio-wait">Searching…</div>';const r=await get('partner-search?'+q({q:v}));box.innerHTML=r.absent?absent(r):r.items.map(x=>`<div class="ha-hit"><small>${e([x.title,x.unit&&x.unit!==x.label?x.unit+'.'+x.label:x.label,x.edition].filter(Boolean).join(' · '))}</small><p>${e(x.body.length>260?x.body.slice(0,260)+'…':x.body)}</p>${out('scriptorium',x.key,'Read in Scriptorium')}</div>`).join('')||empty('No passage contains this. Scriptorium searches the words of each edition, not their meaning.');return}
   case 'h-retry':{await who(true);const n=b.closest('[data-ha-ref]');if(n)return load(n);const h=b.closest('[data-ha]'),w=h&&find(h.dataset.ha);if(w)return paint(h,w);return s?update(s):undefined}
   case 'h-point':return point(v)
   case 'h-pin':return pin(v)
  }
 }
 function theme(){for(const [k,x] of [...live]){const n=x.node,s=st(k);drop(k);start(n,s)}}
 return {widget,hydrate,editor,open,close,isOpen,parse,theme,act:handle,probe:()=>[...live].map(([k,x])=>({key:k,places:x.map.map.querySourceFeatures('ha').length}))}
}
