import {display as atlasLabel} from './atlas.js'
// Public Pulse · language in frozen, attributed samples
export function publicPulse({api,go,reload,notify,queryString,modal,btn,form,field,check,select,ta,e,icon,link,empty,dialog,state,btnEvidence}){
 let index,focus={},current,selected,page,observer
 const ask=(op,args)=>api('pulse-'+op+'?'+queryString(args))
 const modes={frequency:'Frequency',distinct:'Distinctiveness',momentum:'Momentum',concepts:'Concepts'}
 const guide={
  frequency:'Size counts original occurrences. A repeated word can occur several times in one passage.',
  distinct:'Size follows absolute regularized log odds divided by its approximate standard error. Positive values favor your sample. Descriptive only.',
  momentum:'Size follows absolute change in the share of documents containing a term, in percentage points. Positive means more prevalent in the later window.',
  concepts:'Provisional model themes. Size counts distinct cited passages in this sample. The model did not code every passage.'
 }
 const palettes=[['tide','Tide'],['orchard','Orchard'],['ink','Ink']]
 const names={zh:'Mandarin / written Chinese',yue:'Cantonese',ja:'Japanese',en:'English'}
 const compact=n=>Number(n).toLocaleString('en-US')
 const sign=v=>(v>0?'+':'')+Number(v).toFixed(2)
 const citation=(url,title)=>/^https?:\/\//i.test(url||'')?link(url,title):e(title)
 const entries=Object.entries
 const pick=(a,k,ops,label,blank=null)=>select(label,k,ops,a[k],blank)
 const outline=(a,label,v='')=>btn('p-'+a,label,v,'outline')
 const cta=(a,label,v='')=>btn('p-'+a,label,v,'primary')
 const chip=(a,label,v,on)=>btn('p-'+a,label,v,'pp-chip'+(on?' is-on':''))
 const row=(...s)=>'<div class="pp-row">'+s.join('')+'</div>'
 const get=id=>index.cases.find(c=>c.id===id)
 const date=s=>e(s?.slice(0,10))
 const region=(s,g)=>e(s.groups[g]||'All groups')
 const when=(s,p)=>e(s.periods[p]?.label||'All windows')
 const line=items=>entries(items||{}).map(([k,v])=>e(k)+' '+e(v)).join(' · ')
 const title=s=>s.fixture?'Fixture · '+s.title:s.title
 const val=(t,mode)=>({distinct:sign(t.weight),momentum:sign(t.weight)+' pp',frequency:compact(t.count),concepts:t.df})[mode]
 const loadIndex=async()=>index=await api('pulse')
 function defaults(s){
  return {case:s.id,period:s.id==='youth'?'2025':'',group:'',order:'time',limit:0,dedupe:'1',kind:'all',mode:'frequency',display:'original',palette:'tide',layout:'cloud',take:42,min:1}
 }
 function switchMode(s,mode){
  let a={...focus,mode}
  const groups=Object.keys(s.groups),times=Object.keys(s.periods).sort((p,q)=>s.periods[p].start.localeCompare(s.periods[q].start))
  if(mode==='distinct'){
   a.group ||= groups[0]
   a.against=groups.find(k=>k!==a.group)||''
   a.prior=a.period
   if(groups.length===1){a.against=a.group;a.period=times.at(-1);a.prior=times.at(-2)}
  }
  if(mode==='momentum'){
   a.period=times.at(-1);a.prior=times.at(-2);a.against=a.group
  }
  if(mode==='concepts')Object.assign(a,{termFilter:'',kind:'all',min:1,limit:0})
  return a
 }
 function controls(s,a){
  const comp=['distinct','momentum'].includes(a.mode), periods=entries(s.periods).map(([id,p])=>[id,p.label])
  const order=[['time','Earliest first'],['threads','Across threads']]
  if(s.top)order.push(['top','Highest score'])
  const base=pick(a,'group',entries(s.groups),'Group','All groups')+pick(a,'period',periods,'Window','All windows')
  const compare=comp?((a.mode==='distinct'?pick(a,'against',entries(s.groups),'Compared with','All groups'):'')+pick(a,'prior',periods,'Reference window','All windows')):''
  return `<form class="pp-form" data-name="p-set">
   <div class="pp-fields">${base}${compare}${pick(a,'order',order,'Draw order')}${field('Size per side · 0 = all','limit',a.limit,'number','min="0" max="25000"')}<button class="primary">Apply</button></div>
   <details ${a.termFilter||a.match||a.threads||a.translated?'open':''}><summary>Find a term, refine the sample or change appearance</summary>
   <div class="pp-fields">${field('Contains · original text','match',a.match)}${field('Cached translation contains','translated',a.translated)}${field('Thread IDs · comma list','threads',a.threads)}${pick(a,'dedupe',[['1','Suppress copies'],['0','Keep all']],'Duplicates')}
    ${field('Filter labels','termFilter',a.termFilter)}${pick(a,'kind',[['all','All terms'],['word','Words'],['phrase','Phrases']],'Lexical units')}
    ${field('Min. documents · pooled','min',a.min,'number','min="1"')}${field('Terms shown','take',a.take,'number','min="1" max="150"')}${pick(a,'palette',palettes,'Palette')}
    ${pick(a,'language',entries(names),'Term language','All languages')}<button class="outline">Apply settings</button></div>
   <small>Text and thread filters apply to both samples. Label, language and unit filters affect lexical results only.</small></details></form>`
 }
 function audit(s,r){
  const a=r.sample
  const summary=x=>`<b>${region(s,x.group)} · ${when(s,x.period)}</b> &nbsp; ${x.n} of ${x.available} ${e(s.unit)} · ${x.threads} of ${x.poolThreads} threads · ${x.skipped} duplicates skipped ${x.shared?'· '+x.shared+' shared URLs removed ':''}· ${s.unit==='excerpts'?'source dates ':''}${date(x.first)} – ${date(x.last)}`
  return `<div class="pp-stats">${summary(a)}${r.comparison?'<br>vs &nbsp; '+summary(r.comparison):''}</div>
  <details class="pp-method"><summary>Selection, repetition and observed agreement</summary>
   <p>${e(s.selection)}</p><p>${e(s.gaps)}</p>
   <p>${Object.values(s.periods).map(p=>e(p.label)+' · '+date(p.start)+' to '+date(p.end)).join(' &nbsp; / &nbsp; ')} · Ends exclusive. ${e(s.engine)} · ${r.analysisMs} ms</p>
   <p>Selected languages · ${line(a.languages)}. ${a.repeated} shared nine-token sequences and ${a.repetitive} low-variety passages. Reuse may reflect a quote, common wording or syndicated text. Coordination is unproven. ${a.echoes?.length?'Example pairs · '+a.echoes.map(x=>x.map(e).join(' ↔ ')).join(' / '):''}</p>
   <p>Review coverage · ${line(a.stance)}. ${entries(a.targets).map(([k,v])=>e(k)+' · '+line(v)).join(' / ')} Scores measure engagement only. No population estimate.</p>
   ${s.requests?'<p>Acquisition details are in the measurement export.</p>':''}
   <small>Snapshot · ${e(s.digest)}</small></details>`
 }
 function display(t,a){return atlasLabel(t.label,t,a.display)}
 function art(r,a){
  const ratio=Math.max(...r.terms.map(t=>Math.abs(t.weight)),.00001)
  const html=r.terms.map((t,i)=>{
   const w=Math.sqrt(Math.abs(t.weight)/ratio),label=display(t,a)
   const shade=r.comparison?(t.weight<0?'minus':t.weight>0?'plus':'neutral'):'h'+(i%5)
   const hover=t.label+' · '+val(t,r.mode)+' · '+t.df+' selected documents'+(r.comparison?' / '+t.base+' reference':'')
   return `<button type="button" data-act="p-term" data-val="${e(t.id)}" lang="${e(a.display==='english'&&t.english?'en':t.lang)}" title="${e(hover)}" aria-label="${e(label+' · '+hover)}" class="${shade}" style="--pp-w:${w.toFixed(4)}">${e(label)}</button>`
  }).join('')
  return `<div class="pp-cloud ${palettes.some(p=>p[0]===a.palette)?a.palette:'tide'}" role="group" aria-label="${e(modes[r.mode])} word cloud">${html}</div>`
 }
 function table(r,a){
  const concept=r.mode==='concepts'
  return `<div class="pp-scroll"><table><thead><tr><th>Term</th><th>${e(modes[r.mode])}</th><th>Documents</th>${concept?'<th>Interpretation</th>':'<th>Occurrences</th><th>Threads</th><th>Score sum</th>'}
   ${r.comparison?'<th>Reference docs</th><th>Δ log odds</th><th>Approx. SE</th>':''}</tr></thead>
   <tbody>${r.terms.map(t=>`<tr><th>${btn('p-term',e(display(t,a)),t.id,'textlink')}<small> ${e(t.lang)} · ${e(t.unit)}</small></th>
   <td>${val(t,r.mode)}</td><td>${t.df} / ${r.sample.n}</td>${concept?'<td>'+e(t.model)+'</td>':`<td>${t.count}</td><td>${t.threads}</td><td>${t.attention??'—'}</td>`}
   ${r.comparison?`<td>${t.base} / ${r.comparison.n}</td><td>${sign(t.delta)}</td><td>${t.se.toFixed(2)}</td>`:''}</tr>`).join('')}</tbody></table></div>`
 }
 function result(r,a){
  if(!r.terms.length)return empty(r.mode==='concepts'?'No anchored themes here. Widen the sample or add reviewed interpretations.':'No terms match this draw. Try fewer filters.')
  return `<p class="pp-guide">${guide[r.mode]} ${r.comparison?'<b class="plus">＋ Selected</b> &nbsp; <b class="minus">− Reference</b>':''}</p>
    ${a.layout==='table'?table(r,a):art(r,a)}
   <div class="pp-row pp-foot"><span>${r.terms.length} of ${compact(r.total)} · Select any term for its evidence.</span>${a.display==='english'?'<span>Approximate labels · '+r.terms.filter(t=>!t.english).length+' in original script only</span>':''}</div>`
 }
 function toggles(a){
  return row(chip('label','Original','original',a.display==='original'),chip('label','Reading','reading',a.display==='reading'),chip('label','Latin script','romaji',a.display==='romaji'),chip('label','Combined','combined',a.display==='combined'),chip('label','English','english',a.display==='english'),'<span class="spacer"></span>',chip('layout','Cloud','cloud',a.layout!=='table'),chip('layout','Table','table',a.layout==='table'))
 }
 async function view(filters){
  const idx=await loadIndex()
  const s=get(filters.case)||idx.cases[0]
  const mast=`<div class="heading"><div><h1>Public Pulse</h1></div>${row(outline('registry','Listening Posts · '+idx.communities.length),outline('book','Cultural Lexicon · '+idx.saved.length),outline('people','Professionals'),outline('import','Import snapshot'))}</div>`
  if(!s)return mast+empty('Import a permitted snapshot to begin.')
  const a={...defaults(s),...filters,case:s.id}
  let r,problem
  try{r=await ask('cloud',a)}catch(err){problem=err.message}
  focus=a;current=r
  const trail=entries(s.lexicon||{}).map(([term,c])=>chip('jump',e(term),c.id,false)).join('')
  return `<section class="pp">${mast}
  <div class="pp-rail">${idx.cases.map((x,i)=>btn('p-case',`<small>${String(i+1).padStart(2,'0')} &nbsp; ${e(x.scope)}</small><strong>${e(title(x))}</strong>`,x.id,'pp-place'+(s.id===x.id?' is-on':''))).join('')}</div>
  <section class="pp-sheet"><div class="pp-row"><div><small>${s.fixture?'SYNTHETIC FIXTURE · ':''}${compact(s.count)} ${e(s.unit)} · ${e(s.scope)}</small><h2>${e(s.prompt)}</h2></div>
  <div class="spacer"></div>${r?outline('export','Measurements')+cta('pin','Add to Study'):''}</div>
  ${filters.pin?'<p>Set up your cloud, then choose Add to Study.</p>':''}
  <div class="pp-modes">${entries(modes).filter(([k])=>k!=='momentum'||Object.keys(s.periods).length>1).map(([k,v])=>chip('mode',v,k,a.mode===k)).join('')}<span class="spacer"></span><div class="pp-toggle">${r?toggles(a):''}</div>${btn('p-case','Reset',s.id,'textlink')}</div>
  ${briefing(s)}${controls(s,a)}${r?audit(s,r)+'<div class="pp-result">'+result(r,a)+'</div>':empty(problem)}
  ${trail?row('<small>Read closely · full archive</small>',trail):''}
  ${s.finding?'<p class="pp-reading">'+e(s.finding)+'</p>':''}</section>
  <p class="pp-guide">${e(s.gaps)} Group labels describe the discussion, never the place of residence of a speaker.</p></section>`
 }

 function highlight(x){
  const letters=[...x.body]
  let last=0,out=''
  for(const [start,end] of x.spans){
   if(start<last)continue
   out+=e(letters.slice(last,start).join(''))+'<mark>'+e(letters.slice(start,end).join(''))+'</mark>'
   last=end
  }
  return out+e(letters.slice(last).join(''))
 }
 function passage(s,x){
  const m=x.meta
  return `<article class="pp-pass"><small>${e(x.side)} · ${region(s,x.group)} · ${e(x.lang)} · ${date(x.published)} · thread ${e(x.thread)}${x.score==null?'':' · score '+x.score}</small>
   <div class="pp-copy" dir="auto" lang="${e(x.lang)}">${highlight(x)}</div>
   ${entries(m.readings||{}).map(([task,t])=>`<div class="pp-reading"><small>${e(task)} · ${e(t.provider)} · ${e(t.basis)}</small>
   <div>${e(t.text)}</div>${t.evidence.map(([a,b,span])=>`<small>Original [${a}, ${b}) · ${e(span)}</small>`).join('')}
   <p>${e([t.route,...t.flags].join(' · '))}</p></div>`).join('')}
   ${m.stanceTarget?'<p>'+e(m.stance)+' · '+e(m.stanceTarget)+' · '+e(m.reviewer)+'</p>':''}
   <details><summary>${e(m.topic)} · Attribution &amp; source</summary>
   ${citation(m.url,'Original')} · ${citation(m.creditUrl,m.credit)} · ${citation(m.license,m.rights)}
   <p>${e(m.changes)} Retrieved ${e(m.fetched)} · ${e(x.id)} · Code points ${e(JSON.stringify(x.spans))}</p></details>
   ${row(outline('save','Save with this example',x.id),s.fixture?'':x.statement?btn('evidence','Open evidence →',x.statement,'textlink'):outline('cite','Cite in Study',x.id))}</article>`
 }
 async function explore(settings,term,offset=0){
  const args={...settings,term,offset}
  const x=await ask('term',args)
  selected=args;page=x
  const s=get(args.case),d=x.entry,c=x.context
  const dict=d.senses?.length?`<div class="pp-reading"><small>Dictionary · ${citation(d.ref,d.resource)} · ${e(d.license)}</small><h3>${e(d.reading)}</h3>
    ${d.senses.map(g=>'<div>'+e(g)+'</div>').join('')}${d.notice?'<details><summary>License notice</summary><pre>'+e(d.notice)+'</pre></details>':''}</div>`:'<p>No matching licensed entry in the local index.</p>'
  modal(x.concept?'Evidence for a theme':'Cultural Lexicon',`<div class="pp pp-lex">
    <small>${e(title(s))} · ${e(names[x.lang]||x.lang)} · ${e(x.unit)}</small>
    <h1 dir="auto">${e(atlasLabel(x.surface,d,settings.display))}</h1><small>${e(x.surface)} · ${e(d.reading||d.candidates||'No reading candidate')} · candidate only ${e(d.method)}</small>
    ${d.english?'<p>'+e(d.english)+' · '+e(d.labelBasis)+'</p>':''}
    ${d.audio?row(outline('hear','▶ Onsei · synthetic English',x.term)):''}
    <p>${x.selected} selected ${e(x.selected===1?s.unit.replace(/s$/,''):s.unit)} · ${x.concept?'Model anchors':x.occurrences+(x.occurrences===1?' occurrence':' occurrences')}${x.count>x.selected?' · '+(x.count-x.selected)+' reference hits':''}</p>
    ${x.concept?`<div class="pp-reading"><small>Theme · ${e(x.concept.model)}</small><p>${e(x.concept.summary)}</p></div>`:dict}
    ${d.characters?.length?row(...d.characters.map(v=>`<span class="pp-token"><b>${e(v.surface)}</b> ${e(v.gloss)}</span>`)):''}
    ${c?`<div class="pp-context"><small>Reading in context · ${e(c.model)}</small><p><b>Literal</b> · ${e(c.literal)}</p><p>${e(c.meaning)}</p>
     <p>Related · ${e(c.related)}</p><p>Uncertainty · ${e(c.uncertainty)}</p>${citation(c.url,c.span)}</div>`:''}
    <details><summary>Usage across the full archive · before filtering or deduplication</summary>
    ${x.cells.map(z=>`<div>${region(s,z.group)} · ${when(s,z.period)} — ${z.n} ${e(s.unit)}</div>`).join('')}
    <p>Shared passages in this draw · ${x.related.map(([w,n])=>e(w)+' ('+n+')').join(' / ')}</p></details>
    <h3>Original passages · ${offset+1}–${offset+x.matches.length} of ${x.count}</h3>
    ${x.matches.map(z=>passage(s,z)).join('')}
    ${row(offset?outline('offset','Previous',offset-15):'',offset+15<x.count?outline('offset','Next',offset+15):'')}</div>`,'wide')
 }
 function briefing(s){
  if(s.parent)return row(outline('case','← Return to briefing',s.parent))
  if(!s.brief)return ''
  return `<details class="lp-story" open><summary>Field briefing · ${e(s.brief.date)}</summary>
   ${row(outline('case','Original terms & translations →',s.brief.words),s.top?outline('draw','Inspect top ten',s.id):'')}
   <div class="lp-grid">${s.brief.sections.map(x=>`<article><h3>${e(x.heading)}</h3><p>${e(x.text)}</p>${row(...x.links.map(([label,url])=>citation(url,label)))}</article>`).join('')}</div>
   <small>${e(s.brief.audit)}</small></details>`
 }
 function registry(filter=''){
  document.querySelector('aside')?.classList.remove('visible')
  const statuses=['Ready for use','Manual research','Permission required','Unavailable','Not yet investigated']
  const counts=x=>index.communities.filter(c=>c.route===x).length
  const sources=index.communities.filter(x=>!filter||x.route===filter)
  modal('Listening Posts',`<section class="pp"><small>LOCAL BRIEFINGS · ${index.cases.length} snapshots</small>
    ${row(...index.cases.filter(x=>x.brief).map(x=>outline('case',e(x.title),x.id)),outline('import','Import snapshot'),outline('collect','Collect one question'))}
    <p>Open one attributed sample or import a permitted local file. Ready applies to the listed route only. No background collection.</p>
    ${row(chip('registry','All','',!filter),...statuses.map(x=>chip('registry',e(x)+' · '+counts(x),x,x===filter)))}
    ${sources.map(v=>{
     const hits=index.coverage.filter(x=>x.source===v.id)
     return `<details class="lp-source"><summary>${e(v.title)} · ${e(v.language)} · ${e(v.route)} · ${hits.reduce((n,x)=>n+x.n,0)} records</summary>
     <b>${e(v.region)} · ${e(v.subject)}</b><p>${e(v.access)} · ${e(v.rights)}</p>
     <p>${e(v.order)} · ${e(v.draw)}</p><p>Audience · ${e(v.audience)}. ${e(v.limits)}</p>
     <small>${e(v.checked)} · ${e(v.checkResult)} · ${e(v.cost)}</small>
     ${row(citation(v.url,'Community'),citation(v.policy,'Access record'),...hits.map(x=>outline('case',e(title(get(x.corpus)))+' · '+x.n+' in '+x.threads+' threads · '+date(x.checked),x.corpus)))}</details>`
    }).join('')||empty('No posts in this category.')}</section>`,'wide')
 }
 const studyPick=()=>select('Study','study',state().ws.studies.map(x=>[x.id,x.name]),state().study.id,null)
 const person=id=>index.people.find(x=>x.id===id)
 async function profile(id){
  const parts=await ask('profile',{id})
  const p=person(id)
  modal(p.name+' · Professional history',row(outline('role','Add role',id),btn('person','View arguments',id,'textlink'))+
   (parts.map(x=>`<article class="pp-pass"><h3>${e(x.role)} · ${e(x.detail)}</h3>
   ${e(x.start||'Start unknown')} – ${e(x.end||'end unrecorded')} · observed ${e(x.asof)}
   <p>${e(x.uncertainty)}</p>${citation(x.source,x.attribution)}</article>`).join('')||empty('No biographical claims yet.')))
 }
 function download(data,file){
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}))
  a.download=file+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
 }
 function widget(w){
  return `<div class="pp pp-widget" data-config="${e(JSON.stringify(w.pulse||{}))}">Preparing sample…</div>`
 }
 function paint(area){
  observer?.disconnect()
  observer=new ResizeObserver(xs=>{
   for(const {target,contentRect} of xs){
    const width=Math.floor(contentRect.width)
    if(!width||target.dataset.width===String(width))continue
    target.dataset.width=width
    // Pack measured button boxes in centered rows. Preserve rank in the tab order.
    let rows=[],row=[],used=0
    const words=[...target.children]
    target.style.setProperty('--pp-scale',Math.max(.44,Math.min(1,width/850)))
    for(const w of words)w.style.removeProperty('font-size')
    const boxes=words.map(w=>[w,w.offsetWidth,w.offsetHeight])
    for(const box of boxes){
     const [w,b,h]=box
     if(b>width-8){w.style.fontSize=Math.max(12,parseFloat(getComputedStyle(w).fontSize)*(width-10)/b)+'px';box[1]=Math.min(width,w.offsetWidth);box[2]=w.offsetHeight}
     if(used+box[1]>width-6&&row.length){rows.push(row);used=0;row=[]}
     row.push(box);used+=box[1]+3
    }
    if(row.length)rows.push(row)
    const lanes=[]
    rows.forEach((r,i)=>i%2?lanes.unshift(r):lanes.push(r))
    let y=8
    for(const lane of lanes){
     const height=Math.max(...lane.map(b=>b[2]))
     let x=(width-lane.reduce((n,b)=>n+b[1]+3,-3))/2
     const items=[]
     lane.forEach((box,i)=>i%2?items.unshift(box):items.push(box))
     for(const [w,b,h] of items){
      w.style.left=Math.max(0,x)+'px';w.style.top=(y+(height-h)/2)+'px';x+=b+3
     }
     y+=height+4
    }
    target.style.height=(y+4)+'px';target.classList.add('ready')
   }
  })
  area.querySelectorAll('.pp-cloud').forEach(x=>observer.observe(x))
 }
 async function hydrate(area){
  const widgets=[...area.querySelectorAll('.pp-widget')]
  if(!widgets.length)return
  try{
   await loadIndex()
   await Promise.all(widgets.map(async node=>{
    try{
     let a=JSON.parse(node.dataset.config)
     const s=get(a.case)||index.cases[0]
     a={...defaults(s),...a}
     node.dataset.config=JSON.stringify(a)
     const r=await ask('cloud',a)
     node.innerHTML=row('<b>'+e(title(s))+'</b>','<span class="spacer"></span>',outline('open','Explore'))+audit(s,r)+toggles(a)+result(r,a)
    }catch(err){node.innerHTML=empty(err.message)}
   }))
   if(widgets[0].isConnected)paint(area)
  }catch(err){notify(err.message,true)}
 }

 async function act(a,v,b){
  const widget=b.closest('.pp-widget')
  const cfg=widget?JSON.parse(widget.dataset.config):focus
  const s=get(cfg.case)
  switch(a){
   case 'p-case':return go('pulse',{case:v})
   case 'p-mode':return go('pulse',switchMode(s,v))
   case 'p-open':return go('pulse',cfg)
   case 'p-layout':case 'p-label':{
    const key=a==='p-layout'?'layout':'display'
    if(widget){
     widget.dataset.config=JSON.stringify({...cfg,[key]:v});return hydrate(document)
    }
    focus[key]=v
    document.querySelector('.pp-toggle').innerHTML=toggles(focus)
    const resultNode=document.querySelector('.pp-result')
    resultNode.innerHTML=result(current,focus);paint(resultNode)
    document.querySelector('.pp-toggle [data-val="'+v+'"]').focus({preventScroll:true})
    return
   }
   case 'p-jump':return explore({case:s.id,dedupe:'0',anchor:Object.values(s.lexicon).find(c=>c.id===v)?.piece},v)
   case 'p-term':return explore(cfg,v)
   case 'p-offset':return explore(selected,selected.term,+v)
   case 'p-registry':return registry(v)
   case 'p-draw':return go('pulse',{case:v,limit:10,kind:'word',order:'top'})
   case 'p-export':return download(await ask('export',focus),'pulse-'+s.id)
   case 'p-lex-export':return download(await ask('export',{kind:'lexicon'}),'vox-gengo')
   case 'p-book':{
    await loadIndex()
    const terms=await api('regional-saved')
    const shelf=terms.map(r=>`<article class="pp-pass"><b>${e(r.term)}</b> · ${e(r.termReading)} · ${e(r.literal)}
      <p>${e(r.components)}</p><p>${e(r.context)}</p>${r.id?btn('evidence','Original passage',r.id,'textlink'):e(r.lang)}</article>`).join('')
    return modal('Cultural Lexicon',shelf+outline('lex-export','Export Pulse entries for Gengo')+(index.saved.map(x=>`<article class="pp-pass">
     ${btn('p-reopen',e(atlasLabel(x.label,x,(state().view==='pulse'?focus.display:state().study?.mode)||'combined')),x.id,'textlink')} · ${e(x.item_type)} · ${e(x.language)}
     <p>${e(x.context_note)}</p>${citation(x.origin.url,title(get(x.corpus)))}</article>`).join('')||empty('Choose a term and save an example to begin.')))
   }
   case 'p-reopen':{
    const x=index.saved.find(t=>t.id===v)
    return explore({case:x.corpus,dedupe:'0',anchor:x.origin.piece},x.term_id)
   }
   case 'p-hear':{
    const audio=new Audio('data:audio/wav;base64,'+(await ask('audio',{term:v})).wav)
    audio.controls=true;b.replaceWith(audio);await audio.play();return
   }
   case 'p-save':return modal('Save to Cultural Lexicon',form(a,field('','piece',v,'hidden')+
    select('Item type','type',['word','phrase','grammar','concept'],page.unit,null)+ta('Personal note','note',page.surface)))
   case 'p-cite':return modal('Cite a community observation',form(a,field('','piece',v,'hidden')+
    studyPick()+field('Observation · keep the scope explicit','headline','','text','required maxlength="240"')+
    ta('Interpretation and limits','note')+select('Topic','tag',state().ws.tags.map(t=>[t.label,t.label]),'','No tag')+
    check('I have reviewed the source, attribution and reuse terms.','permission')+
    '<p>This adds a source, passage and statement to the library and Newsroom. Use its evidence view to start a question or connect an argument.</p>','Add evidence'))
   case 'p-pin':return modal('Add living word cloud',form(a,studyPick()+field('Widget title','title',s.title+' · '+modes[focus.mode]),'Add to Study'))
   case 'p-collect':return modal('One Stack Exchange question',form(a,
    '<p>One free API request. Keep up to 50 attributed CC BY-SA 4.0 comments on the question only. Use at most 92 UTC days. No retries or later updates.</p>'+
    select('Site','site',['academia','expatriates','money','travel','workplace'],'',null)+field('Question ID','question','','number','required min="1"')+
    field('First day','start','','date','required')+field('End day · excluded','end','','date','required')+
    citation('https://stackoverflow.com/legal/api-terms-of-use','API terms')+check('I reviewed the terms and the question is suitable for local research.','reviewed'),'Collect and save'))
   case 'p-import':return modal('Import permitted snapshot',form(a,'<p>One local JSON file using the schema in docs/PULSE.md. Use authorized, minimized records with links and attribution. Files marked as fixtures stay out of the library.</p><input type="file" name="snapshot" accept=".json" required>','Inspect and import'))
   case 'p-people':{
    await loadIndex()
    return modal('Professional contributors',form('p-person',select('Existing contributor','speaker',index.people.map(y=>[y.id,y.name]),'',null),'Open history')+
     '<p>Overlapping appointments with dated sources. Community participants are excluded.</p>'+row(...index.people.filter(y=>y.n).map(y=>outline('profile',e(y.name)+' · '+y.n,y.id))))
   }
   case 'p-profile':await loadIndex();return profile(v)
   case 'p-role':return modal('Document a role · '+person(v).name,form(a,field('','speaker',v,'hidden')+
    select('Professional role','role',index.roles,'',null)+field('Institution, specialty or region','detail','','text','required')+
    row(field('Known start','start','','date'),field('Known end','end','','date'))+field('As of','asof','','date','required')+
    field('Public evidence URL','source','','url','required')+field('Attribution','attribution','','text','required')+
    ta('Uncertainty or missing dates','uncertainty','',3,'required')))
  }
 }
 async function submit(name,d){
  switch(name){
   case 'p-set':return go('pulse',{...focus,...d,...(focus.mode==='momentum'?{against:d.group}:{})})
   case 'p-person':return profile(d.speaker)
   case 'p-role':await api('pulse-role',d);await loadIndex();return profile(d.speaker)
   case 'p-collect':{
    const r=await api('pulse-collect',{...d,reviewed:!!d.reviewed})
    return go('pulse',{case:r.id})
   }
   case 'p-import':{
    const r=await api('pulse-import',JSON.parse(await d.snapshot.text()))
    return go('pulse',{case:r.id})
   }
   case 'p-cite':{
    if(!d.permission)throw Error('Review reuse rights first.')
    const x=await api('pulse-promote',{...selected,...d,permission:true,tags:d.tag?[d.tag]:[]})
    dialog.close();await reload();return btnEvidence(x.id)
   }
   case 'p-save':await api('pulse-save',{...selected,...d});dialog.close();await reload();notify('Saved to Cultural Lexicon');return
   case 'p-pin':{
    const study=state().ws.studies.find(x=>x.id===d.study)
    await api('pulse-widget',{...d,settings:focus,revision:study.revision})
    dialog.close();await reload(d.study);localStorage.study=d.study;await go('board');notify('Cloud added to '+study.name);return
   }
  }
 }
 return {book:async()=>{await loadIndex();return act('p-book','',document.body)},view,act,submit,paint,hydrate,widget,posts:async()=>{await loadIndex();registry()}}
}
