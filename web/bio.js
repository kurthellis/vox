// Biography · Anatomy of Influence. One implementation serves the Study widget, its in-place
// expansion and the full workspace. All data comes from the shared knowledge queries (kb-*).
import land from './land.js'
import {bus,reader,opener,openers} from './instruments.js'
const DOSSIER_TABS=[['overview','Overview'],['career','Career and education'],['relations','Relationships'],['positions','Positions'],
 ['geography','Geography'],['authority','Authority'],['evidence','Evidence'],['notes','Notes']]
const MODES=[['person','People'],['institution','Institutions'],['','Everything']]
export function biography({ready,state,api,btn,tool,icon,e,text,link,date,modal,form,field,select,ta,check,notify,empty,queryString,save,go,list,dialog}){
 const get=reader(api)
 let meta=null,space=null
 // The workspace keeps its own place, so closing it returns to the Study exactly as it was.
 const S={id:null,tab:'overview',filter:{kind:'person'},shown:30,pane:'dossier',tag:null,compare:[],deep:false,token:0}
 const local={open:new Map(),page:new Map()}
 const unfolded=w=>local.open.has(w.id)?local.open.get(w.id):w.display==='expanded'
 const schema=async()=>meta??=await get('kb-schema')
 const q=obj=>String(queryString(obj))
 const act=(a,title,v='',cls='textlink',tip='')=>btn('b-'+a,title,v,cls,tip)
 const initials=name=>e((name||'?').split(/\s+/).filter(Boolean).slice(0,2).map(x=>x[0]).join(''))
 // Portraits come only from the local, credited caches. Nothing is fetched from the network.
 const cachedImage=src=>src&&(!src.startsWith('/media/')||state().ws.media?.[src.slice(7)]?.retrieved)
 const portrait=(c,cls='')=>`<span class="bio-face ${cls} ${c.kind==='person'?'':'org'}">${initials(c.name)}${cachedImage(c.image)?`<img loading="lazy" src="${e(c.image)}" alt="">`:''}</span>`
 const years=c=>c.started||c.ended?e((c.started||'?')+(c.ended&&c.ended!==c.started?'–'+c.ended:c.ended?'':'–'))+(c.period?' · '+e(c.period):''):e(c.period||'Dates not recorded')
 const sure=c=>`<span class="bio-sure ${e(c.certainty)}" title="${e(meta.certainty[c.certainty])}">${e(c.certainty)}</span>`
 const pred=(c,incoming=false)=>incoming?meta.predicates[c.predicate].inverse||meta.predicates[c.predicate].label:meta.predicates[c.predicate].label
 const chip=([id,label])=>act('tag',e(label),id,'chip')
 const filterText=f=>[f.kind?{person:'People',institution:'Institutions'}[f.kind]||f.kind:'All records',f.country,f.tag&&'tag · '+f.tagLabel,
   f.related&&(f.predicate?meta?.predicates[f.predicate].inverse||'Related':'Related')+' · '+f.relatedLabel,f.place&&'place · '+f.place.split('>').at(-1).trim(),f.region&&'place · '+(f.regionLabel||f.region),f.area&&'drawn area',f.q&&'“'+f.q+'”'].filter(Boolean).join(' · ')
 const clean=f=>Object.fromEntries(Object.entries(f).filter(([k,v])=>v&&!k.endsWith('Label')))
 // ---------------------------------------------------------------- shared pieces
 function sources(c,d){
  if(!c.evidence.length)return c.certainty==='unknown'?'<small>Not established</small>':'<small>No source recorded · '+e(c.certainty)+'</small>'
  return `<details class="bio-src"><summary>${c.evidence.length} source${c.evidence.length>1?'s':''}</summary>${c.evidence.map(([id,quote])=>{
   const v=d.evidence[id]
   return `<p>${v.url?link(v.url,v.title):e(v.title)} <small>${e([v.publisher,v.kind,v.language,v.published&&'published '+v.published,v.accessed&&'read '+v.accessed].filter(Boolean).join(' · '))}</small>
   ${quote?`<q>${e(quote)}</q>`:''}${v.statement?btn('evidence','Open passage',v.statement,'textlink'):v.source?btn('source','Open in library',v.source,'textlink'):''}</p>`}).join('')}</details>`
 }
 function claimLine(c,d,incoming=false){
  const other=incoming?c.subject:c.object
  return `<div class="bio-claim"><div><b>${e(pred(c,incoming))}</b> ${other?act('open',e(c.other_name),other,'bio-ref')+(c.other_country?` <small>${e(c.other_country)}</small>`:''):''}
   ${c.value?`<span>${e(c.value)}</span>`:''}${c.role?`<span class="bio-role">${e(c.role)}</span>`:''}</div>
   <div class="bio-meta"><small>${years(c)}</small>${sure(c)}${c.tags.map(chip).join('')}${c.places.map(p=>`<span class="bio-place" title="${e(p.level+' · '+p.status)}">${e(meta.place_roles[p.role])} · ${e(p.path)}</span>`).join('')}
   ${c.origin==='owner'?act('unclaim','Remove',c.id,'textlink'):''}</div>
   ${c.note?`<p class="bio-note">${e(c.note)}</p>`:''}${sources(c,d)}</div>`
 }
 function card(c,opts={}){
  return `<div class="bio-card">${portrait(c,'lg')}<div class="bio-head">
   <div class="bio-name">${act('open',e(c.name),c.id,'bio-title','Open the full dossier')}${c.native?`<span lang="und" dir="auto">${e(c.native)}</span>`:''}</div>
   <div class="bio-role">${e(c.role||(c.kind==='institution'?'Institution':''))}${c.country?' · '+e(c.country):''}</div>
   ${c.ties.length?`<div class="bio-ties">${c.ties.map(t=>act('open',e(t.name),t.id,'bio-ref',meta.predicates[t.predicate].label+(t.role?' · '+t.role:''))).join(' · ')}</div>`:''}</div></div>
   ${c.significance?`<p class="bio-why"><small>Why this voice matters</small>${e(c.significance)}</p>`:''}
   <div class="row wrap">${c.tags.map(chip).join('')}</div>${opts.foot||''}`
 }
 const groupBy=(arr,fn)=>arr.reduce((m,x)=>{(m[fn(x)]??=[]).push(x);return m},{})
 // ---------------------------------------------------------------- Study widget (compact and expanded)
 const subject=w=>w.subject||''
 const groupFilter=w=>clean({kind:w.scope==='all'?'':w.scope||'person',country:w.country,tag:w.topic,related:w.related,predicate:w.relation,q:w.words,study:w.within==='study'?state().study.id:''})
 const follows=w=>w.linked!=='no'
 function widget(w){
  return `<div class="bio-w" data-bio="${e(w.id)}"><div class="bio-wait">${subject(w)||w.scope||w.country||w.topic||w.related||w.words?'Loading…':
   '<p>Choose a person, an institution or a group of contributors.</p>'+btn('editwidget',icon('edit',15)+'Configure',w.id,'outline')}</div></div>`
 }
 function quantWidget(w){return `<div class="bio-w bio-q" data-quant="${e(w.id)}"><div class="bio-wait">Counting…</div></div>`}
 const followChip=(w,sel)=>sel&&follows(w)&&bus.query(sel)?`<div class="bio-follow">Following ${e(sel.type)} · <b>${e(sel.label||sel.value)}</b> ${act('unfollow','Clear','','textlink')}</div>`:''
 async function paintWidget(node,w){
  await schema()
  const sel=bus.current
  try{
   if(subject(w)){
    const open=unfolded(w)
    const c=await get('kb-entity?'+q({id:subject(w),part:'card'}))
    node.innerHTML=card(c,{foot:`<div class="row bio-foot">${act('fold',open?'Compact view':'Expand here',w.id,'outline')}${act('open','Open workspace ⤢',c.id,'outline')}</div>`})+(open?'<div class="bio-expanded">Loading the dossier…</div>':'')
    if(open){
     const d=await get('kb-entity?'+q({id:c.id}))
     const target=node.querySelector('.bio-expanded')
     if(target)target.innerHTML=expanded(d)
    }
    return
   }
   const base=groupFilter(w),extra=follows(w)?bus.query(sel):null
   const size=w.display==='expanded'?12:6,page=local.page.get(w.id)||0
   const r=await get('kb-entities?'+q({...base,...extra,limit:size,offset:page*size}))
   node.innerHTML=followChip(w,extra&&sel)+`<small class="bio-count">${r.total} record${r.total===1?'':'s'} · ${e(filterText({...base,tagLabel:w.topic,relatedLabel:w.relatedLabel}))}</small>`+
    (r.items.map(c=>w.display==='expanded'?'<div class="bio-item">'+card(c)+'</div>':row(c)).join('')||empty(extra?'Nothing in this group matches the selection.':'No matching records yet.'))+
    `<div class="row bio-foot">${page?act('page','← Earlier',w.id+'|'+(page-1),'outline'):''}${(page+1)*size<r.total?act('page','More →',w.id+'|'+(page+1),'outline'):''}
     <span class="spacer"></span>${act('browse','Open workspace ⤢',w.id,'outline')}</div>`
  }catch(err){node.innerHTML=empty(err.message)+btn('editwidget','Edit this widget',w.id,'textlink')}
 }
 const row=c=>`<div class="bio-row">${portrait(c)}<div>${act('peek',e(c.name),c.id,'bio-title')}<small>${e([c.role,c.country].filter(Boolean).join(' · '))}</small></div></div>`
 function expanded(d){
  const by=groupBy(d.claims,c=>meta.predicates[c.predicate].dimension)
  const section=(key,max=4)=>by[key]?`<h4>${e(meta.dimensions[key])}</h4>${by[key].slice(0,max).map(c=>claimLine(c,d)).join('')}${by[key].length>max?`<small>${by[key].length-max} more in the dossier</small>`:''}`:''
  return `${d.summary?`<p class="bio-summary">${e(d.summary)}</p>`:''}${['career','office','education','positions','intellectual','media'].map(k=>section(k)).join('')}
   ${d.incoming.length?`<h4>Connected records</h4>${d.incoming.slice(0,5).map(c=>claimLine(c,d,true)).join('')}`:''}
   <small>${d.statements?d.statements+' recorded statements · ':''}${Object.keys(d.evidence).length} evidence records · ${d.claims.length+d.incoming.length} claims</small>`
 }
 async function paintQuant(node,w){
  await schema()
  const sel=bus.current,extra=follows(w)?bus.query(sel):null
  try{
   const r=await get('kb-quant?'+q({...groupFilter(w),...extra,by:w.measure||'country',family:w.family,via:w.via}))
   const top=Math.max(1,...r.rows.map(x=>x.n))
   const kind={country:'country',tag:'tag',institution:'entity'}[r.by]
   node.innerHTML=followChip(w,extra&&sel)+`<div class="bio-bars">${r.rows.slice(0,w.display==='expanded'?40:12).map(x=>
    `<button type="button" ${kind?`data-act="b-select" data-val="${e(kind+'|'+x.key+'|'+x.label)}" title="Use as the Study selection"`:'disabled'}><span>${e(x.label)}</span><i style="width:${Math.round(x.n/top*100)}%"></i><b>${x.n}</b></button>`).join('')||empty('Nothing to count in this selection.')}</div>
    <p class="bio-denominator"><b>${r.population}</b> records selected · <b>${r.covered}</b> counted · <b>${r.missing}</b> without this information<br>Unit · ${e(r.unit)}</p><small>${e(r.caution)}</small>`
  }catch(err){node.innerHTML=empty(err.message)+btn('editwidget','Edit this widget',w.id,'textlink')}
 }
 function hydrate(root=document){
  const widgets=state().study?.widgets||[]
  for(const node of root.querySelectorAll('[data-bio]')){const w=widgets.find(x=>x.id===node.dataset.bio);if(w)paintWidget(node,w)}
  for(const node of root.querySelectorAll('[data-quant]')){const w=widgets.find(x=>x.id===node.dataset.quant);if(w)paintQuant(node,w)}
 }
 bus.listeners.add(()=>{
  const widgets=state().study?.widgets||[]
  for(const w of widgets)if(follows(w))local.page.delete(w.id)
  for(const node of document.querySelectorAll('[data-bio],[data-quant]')){
   const w=widgets.find(x=>x.id===(node.dataset.bio||node.dataset.quant))
   if(w&&follows(w)&&!subject(w))node.dataset.bio?paintWidget(node,w):paintQuant(node,w)
  }
 })
 // Settings for both widget types. Field names become widget properties in the saved Study revision.
 function editor(w){
  if(w.type==='quant')return select('Count by','measure',[['country','Country of public activity'],['kind','Record kind'],['tag','Tags in a family'],['institution','Institution named by a relationship'],['certainty','Certainty of claims']],w.measure||'country',null)+
   field('Tag family · for “Tags in a family”','family',w.family||'','text','list="bio-families"')+tagList('bio-families',true)+
   select('Relationship · for “Institution”','via',relationOptions(true),w.via||'studied_at',null)+scopeFields(w)
  if(w.type!=='biography')return ''
  return `<fieldset class="bio-pick"><legend>One person or institution</legend><input type="hidden" name="subject" value="${e(w.subject||'')}">
   <div class="bio-chosen">${w.subject?'Selected · <b>'+e(w.subjectLabel||w.subject)+'</b> '+act('unpick','Clear','','textlink'):'None selected. Leave empty to show a group.'}</div>
   <input type="hidden" name="subjectLabel" value="${e(w.subjectLabel||'')}">
   <input type="search" data-bio-find placeholder="Search names, roles or institutions" autocomplete="off"><div class="bio-found"></div></fieldset>
   <fieldset><legend>Or a group of contributors</legend>${scopeFields(w)}</fieldset>`+
   select('Display','display',[['compact','Compact'],['expanded','Expanded']],w.display||'compact',null)
 }
 const relationOptions=objects=>Object.entries(meta?.predicates||{}).filter(([,p])=>!objects||p.object).map(([k,p])=>[k,p.label])
 const tagList=(id,families=false)=>`<datalist id="${id}">${state().ws.tags.filter(t=>families?t.kind==='family'||t.kind==='domain':true).map(t=>`<option value="${e(t.label)}">`).join('')}</datalist>`
 const scopeFields=w=>select('Records','scope',[['person','People'],['institution','Institutions'],['all','People and institutions']],w.scope||'person',null)+
  field('Country of public activity','country',w.country||'')+field('Tag','topic',w.topic||'','text','list="bio-tags"')+tagList('bio-tags')+
  field('Search words','words',w.words||'')+select('Limit to','within',[['','The whole library'],['study','Records tied to this Study’s sources']],w.within||'',null)+
  select('Follow selections in this Study','linked',[['yes','Yes · a map, tag or count selection filters this widget'],['no','No · keep this widget independent']],w.linked||'yes',null)
 // ---------------------------------------------------------------- full workspace
 function mount(){
  if(space)return
  space=document.createElement('section')
  space.id='bio-space';space.hidden=true;space.setAttribute('aria-label','Biography workspace')
  document.body.append(space)
  space.addEventListener('input',ev=>{
   if(ev.target.id!=='bio-q')return
   clearTimeout(S.timer)
   S.timer=setTimeout(()=>{S.filter={...S.filter,q:ev.target.value.trim()};S.shown=30;directory()},170)
  })
  document.addEventListener('keydown',ev=>{const over=[...document.querySelectorAll('#carto-space:not([hidden]),#lang-space:not([hidden]),#econ-space:not([hidden]),#atlas-space:not([hidden]),#inst-space:not([hidden])')].sort((a,b)=>b.style.zIndex-a.style.zIndex)[0]
   if(ev.key==='Escape'&&!ev.defaultPrevented&&space&&!space.hidden&&!dialog.open&&!(over&&+over.style.zIndex>+space.style.zIndex)){ev.preventDefault();close()}})
 }
 const isOpen=()=>!!space&&!space.hidden
 function close(){
  if(!space)return
  space.hidden=true;document.body.classList.remove('bio-open')
  if(location.hash.startsWith('#bio'))history.replaceState(null,'',location.pathname)
 }
 async function open(target){
  mount();await schema()
  if(dialog.open)dialog.close()
  if(target?.id){S.id=target.id;S.pane='dossier';S.tab=target.tab||'overview'}
  if(target?.filter){S.filter=target.filter;S.shown=30}
  if(target?.tag){S.tag=target.tag;S.pane='tag'}
  if(target?.pane)S.pane=target.pane
  space.hidden=false;document.body.classList.add('bio-open')
  space.style.zIndex=Math.max(30,...[...document.querySelectorAll('#carto-space,#lang-space,#econ-space,#atlas-space,#inst-space')].map(x=>+x.style.zIndex||0))+1
  frame();await Promise.all([directory(),pane()])
 }
 function frame(){
  const st=state()
  space.innerHTML=`<header class="bio-bar"><div><b>Biography</b><span>Anatomy of influence</span></div>
   <label class="search">${icon('search',18)}<input id="bio-q" type="search" autocomplete="off" placeholder="Search people, institutions, roles" aria-label="Search records" value="${e(S.filter.q||'')}"></label>
   <div class="spacer"></div>${act('pane','Institutions','institutions','outline')}${act('pane','Tags','tags','outline')}${act('pane','Compare'+(S.compare.length?' · '+S.compare.length:''),'compare','outline')}${act('new','+ Record','','outline')}
   ${act('close',st.view==='biography'?'Close':'← Back to '+e(st.study?.name||'Study'),'','primary')}</header>
   <div class="bio-cols"><nav class="bio-dir" aria-label="Directory"></nav><article class="bio-pane" aria-live="polite"></article></div>`
 }
 async function directory(){
  const node=space.querySelector('.bio-dir'),ticket=++S.token
  const r=await get('kb-entities?'+q({...clean(S.filter),limit:S.shown,facets:1}))
  if(ticket!==S.token)return
  const f=S.filter
  node.innerHTML=`<div class="bio-modes">${MODES.map(([k,l])=>act('mode',l,k,(f.kind||'')===k?'lit':'')).join('')}</div>
   ${['country','tag','related','place','region','area'].filter(k=>f[k]).map(k=>`<div class="bio-follow">${e({country:'Country',tag:'Tag',related:'Related to',place:'Place',region:'Place',area:'Map'}[k])} · <b>${e(k==='area'?'drawn area':f[k+'Label']||f[k])}</b> ${act('drop','×',k,'textlink','Remove filter')}</div>`).join('')}
   <details class="bio-facet" ${f.country?'':'open'}><summary>Countries of public activity</summary>${r.facets.country.map(([c,n])=>act('country',e(c)+' <b>'+n+'</b>',c,'chip'+(f.country===c?' on':''))).join('')}
   ${r.facets.unplaced?`<small>${r.facets.unplaced} without a recorded country</small>`:''}</details>
   <small class="bio-count">${r.total} record${r.total===1?'':'s'}${r.total?' · '+btn('c-query','Show on the map',JSON.stringify(f),'textlink'):''}${f.country?' · '+btn('c-region','Place dossier','@'+f.country,'textlink'):''}</small>
   <div class="bio-list">${r.items.map(c=>`<button type="button" data-act="b-open" data-val="${e(c.id)}" class="bio-row ${c.id===S.id&&S.pane==='dossier'?'on':''}">${portrait(c)}<div><b>${e(c.name)}</b><small>${e([c.role,c.country].filter(Boolean).join(' · '))}</small></div></button>`).join('')||empty('No matching records.')}</div>
   ${r.total>r.items.length?act('more','Show more · '+(r.total-r.items.length)+' remaining','','outline'):''}`
 }
 async function pane(){
  const node=space.querySelector('.bio-pane')
  const done=html=>{node.innerHTML=html;node.scrollTop=0}
  try{
   if(S.pane==='tags')return done(await tagIndex())
   if(S.pane==='tag')return done(await tagPane())
   if(S.pane==='compare')return done(await comparePane())
   if(!S.id)return done(`<div class="bio-intro"><h2>Who speaks, and why are they heard?</h2><p>Choose a record from the directory. Each dossier separates what a source documents from what is interpretation, and every claim opens its evidence.</p>
    <p>Authority is recorded in the terms of the society that confers it. There is no overall credibility score.</p></div>`)
   const d=await get('kb-entity?'+q({id:S.id}))
   history.replaceState(null,'',location.pathname+'#bio='+encodeURIComponent(d.id))
   node.innerHTML=dossierHead(d)+`<div class="bio-tabpane"></div>`
   await tab(d)
  }catch(err){done(empty(err.message))}
 }
 function dossierHead(d){
  const c=d.card,st=state(),inStudy=st.view!=='biography'&&st.study
  return `<div class="bio-top">${portrait(c,'xl')}<div><h1>${e(d.name)} ${d.native?`<span lang="und" dir="auto">${e(d.native)}</span>`:''}</h1>
   <p class="bio-role">${e(d.role||(d.kind==='institution'?'Institution':''))}${d.country?' · '+e(d.country):''}${d.aliases.length?' · also '+e(d.aliases.join(', ')):''}</p>
   <div class="row wrap">${c.tags.map(chip).join('')}</div>
   <div class="row wrap bio-actions">${act('compare',S.compare.includes(d.id)?'In comparison ✓':'Add to comparison',d.id,'outline')}${inStudy?act('pin','Add to “'+e(st.study.name)+'”',d.id,'outline'):''}
   ${act('claim','+ Claim',d.id,'outline')}${act('edit','Edit record',d.id,'outline')}${d.kind!=='person'?act('members','People connected to this record',d.id+'|'+d.name,'outline'):''}</div></div></div>
   <div class="tabs bio-tabs">${DOSSIER_TABS.filter(([k])=>d.kind==='person'||!['positions','authority'].includes(k)).map(([k,l])=>act('tab',l+(k==='evidence'?' <span>'+Object.keys(d.evidence).length+'</span>':k==='notes'&&d.notes.length?' <span>'+d.notes.length+'</span>':''),k,S.tab===k?'active':'')).join('')}</div>`
 }
 async function tab(d){
  const node=space.querySelector('.bio-tabpane')
  if(!node)return
  for(const b of space.querySelectorAll('.bio-tabs button'))b.classList.toggle('active',b.dataset.val===S.tab)
  const by=groupBy(d.claims,c=>meta.predicates[c.predicate].dimension)
  const block=(key,title=meta.dimensions[key])=>by[key]?`<section><h3>${e(title)}</h3>${by[key].map(c=>claimLine(c,d)).join('')}</section>`:''
  const incoming=groupBy(d.incoming,c=>pred(c,true))
  let html=''
  if(S.tab==='overview'){
   const image=d.extra.image_credit
   html=`${d.summary?`<p class="bio-summary">${e(d.summary)}</p>`:'<p class="bio-summary muted">No narrative summary recorded yet.</p>'}
    ${d.significance?`<p class="bio-why"><small>Why this voice matters</small>${e(d.significance)}</p>`:''}
    ${d.extra.tie?`<p class="bio-note">${e(d.extra.tie)}</p>`:''}
    ${d.extra.directory_note?`<p class="bio-note"><b>Regional directory note · recorded in the context of ${e(d.extra.scope||'a regional journal')}.</b> ${e(d.extra.directory_note)} It describes the people recorded with this institution and is not an account of the institution itself.</p>`:''}
    ${openers.institution?.(d.institutions)||''}${opener(d.language,'related',d.id,d.name)}
    <div class="bio-grid">${['identity','career','office','education','positions','politics','intellectual','media','recognition'].map(k=>by[k]?`<section><h3>${e(meta.dimensions[k])}</h3>${by[k].slice(0,3).map(c=>claimLine(c,d)).join('')}${by[k].length>3?act('tab',by[k].length-3+' more',({education:'career',career:'career',office:'career',positions:'positions',recognition:'authority'})[k]||'evidence'):''}</section>`:'').join('')}
    ${Object.entries(incoming).slice(0,4).map(([label,list])=>`<section><h3>${e(label)} <small>${list.length}</small></h3>${list.slice(0,4).map(c=>claimLine(c,d,true)).join('')}${list.length>4?act('tab','All relationships','relations'):''}</section>`).join('')}</div>
    <section class="bio-ids"><h3>One identity across Vox</h3>${d.keys.map(k=>k.scheme==='speaker'?`<p>${k.status==='confirmed'?'Speaker in the source library':'Possibly the same speaker · exact name match, not reviewed'} · <b>${e(k.name)}</b>
      ${k.status==='confirmed'?btn('person','Positions and claim maps',k.key,'textlink')+act('unlink','Not the same person',d.id+'|'+k.key,'textlink'):act('confirm','Confirm same person',d.id+'|'+k.key,'outline')+act('unlink','Different person',d.id+'|'+k.key,'textlink')}</p>`:
      `<p>${e({regional:'Regional journal profile',directory:'Regional directory institution',knowledge:'Research package key'}[k.scheme]||k.scheme)} · <code>${e(k.key)}</code></p>`).join('')||'<p>No earlier records point to this one.</p>'}
     ${d.studies.length?`<p>Appears through sources in ${d.studies.map(s=>btn('study',e(state().ws.studies.find(x=>x.id===s.id)?.name||s.id),s.id,'textlink')).join(' · ')}</p>`:''}
     ${image?`<small>Portrait · ${e(image[0])} · ${e(image[1])} ${image[2]?link(image[2],'source'):''}</small>`:''}
     ${d.extra.checked?`<small>${e(d.extra.checked)}</small>`:''}</section>`
  }else if(S.tab==='career'){
   const dated=d.claims.filter(c=>c.started&&['education','career','office','media','politics','publications','recognition','identity'].includes(meta.predicates[c.predicate].dimension))
   const undated=d.claims.filter(c=>!c.started&&['education','career','office'].includes(meta.predicates[c.predicate].dimension))
   html=`<section><h3>Timeline</h3>${dated.length?`<ol class="bio-time">${dated.map(c=>`<li><time>${e(c.started)}${c.ended&&c.ended!==c.started?'–'+e(c.ended):c.ended?'':' →'}</time>${claimLine(c,d)}</li>`).join('')}</ol>`:empty('No dated roles recorded.')}</section>
    ${undated.length?`<section><h3>Recorded without encoded dates</h3><p class="bio-note">The cited source gives no start date, or the date was not encoded. The wording of the period is kept as recorded.</p>${undated.map(c=>claimLine(c,d)).join('')}</section>`:''}`
  }else if(S.tab==='relations'){
   html=`<p class="bio-note">Direct relationships are claims with their own evidence, direction and dates. ${S.deep?'':act('deep','Show people who share an institution','1','outline')}</p>
    ${Object.entries(groupBy(d.claims.filter(c=>c.object),c=>pred(c))).map(([label,list])=>`<section><h3>${e(label)} <small>${list.length}</small></h3>${list.map(c=>claimLine(c,d)).join('')}</section>`).join('')}
    ${Object.entries(incoming).map(([label,list])=>`<section><h3>${e(label)} <small>${list.length}</small></h3>${list.map(c=>claimLine(c,d,true)).join('')}</section>`).join('')}
    ${d.claims.some(c=>c.object)||d.incoming.length?'':empty('No documented relationships yet.')}<div class="bio-indirect"></div>`
  }else if(S.tab==='positions'){
   html=block('positions')+block('politics')+block('intellectual')+`<section><h3>Recorded statements</h3><div class="bio-statements">${d.statements?'Loading passages…':'<p class="bio-note">No passages in the source library are attributed to a speaker linked to this record.</p>'}</div></section>`
  }else if(S.tab==='geography'){
   const refs=[...d.claims].flatMap(c=>c.places.map(p=>({...p,claim:c})))
   html=`<p class="bio-note">Each place carries the kind of association the source documents. A birthplace is not a residence, and a jurisdiction is not a home.</p>${map(refs)}<div class="row wrap">${btn('c-entity','Open in Cartography ⤢',d.id+'|'+d.name,'outline')}</div>
    ${Object.entries(groupBy(refs,p=>p.role)).map(([role,list])=>`<section><h3>${e(meta.place_roles[role])}</h3>${list.map(p=>`<div class="bio-claim"><div><b>${e(p.path)}</b> <small>${e(p.level+' · '+p.status+(p.lat==null?' · no coordinates recorded':''))}</small></div>
     <div class="bio-meta"><small>${e(pred(p.claim))} ${e(p.claim.other_name||p.claim.value||p.claim.role)} · ${years(p.claim)}</small>${state().view!=='biography'?act('tomap','Show on the Study map',d.id+'|'+p.claim.id+'|'+p.claim.places.indexOf(p.claim.places.find(x=>x.path===p.path&&x.role===p.role)),'outline'):''}</div>${p.note?`<p class="bio-note">${e(p.note)}</p>`:''}${sources(p.claim,d)}</div>`).join('')}</section>`).join('')||empty('No geographic associations recorded.')}
    ${block('origins')}`
  }else if(S.tab==='authority'){
   const judged=groupBy(d.appraisals,a=>a.dimension)
   html=`<p class="bio-note">Seven separate questions, each answered in words with a date, an author and a basis. A person can be authoritative on one subject and unreliable on another. There is no combined score.</p>
    ${block('recognition')}${block('audience')}${block('controversy')}
    <div class="bio-grid">${Object.entries(meta.appraisal).map(([k,label])=>`<section><h3>${e(label)}</h3>${(judged[k]||[]).map(a=>`<div class="bio-claim"><div>${e(a.judgment)}</div>
      <div class="bio-meta"><small>${e([a.domain&&'on '+a.domain,a.community&&'within '+a.community].filter(Boolean).join(' · '))}</small><small>${e(a.assessor)} · ${e(a.dated)}</small></div>
      <p class="bio-note">Basis · ${e(a.basis)} ${a.url?link(a.url,a.title||'Source'):''}</p></div>`).join('')||'<small>No judgment recorded.</small>'}</section>`).join('')}</div>
    ${act('judge','+ Record a judgment',d.id,'outline')}`
  }else if(S.tab==='evidence'){
   const uses={}
   for(const c of [...d.claims,...d.incoming])for(const [id,quote] of c.evidence)(uses[id]??=[]).push({c,quote})
   const counts=groupBy(d.claims,c=>c.certainty)
   html=`<div class="row wrap bio-legend">${Object.entries(meta.certainty).map(([k,l])=>`<span><span class="bio-sure ${k}">${k}</span> ${counts[k]?.length||0} · ${e(l)}</span>`).join('')}</div>
    ${Object.entries(uses).map(([id,list])=>{const v=d.evidence[id];return `<div class="bio-claim"><div>${v.url?link(v.url,v.title):`<b>${e(v.title)}</b>`}</div>
     <div class="bio-meta"><small>${e([v.publisher,v.kind,v.language,v.published&&'published '+v.published,v.accessed&&'read '+v.accessed].filter(Boolean).join(' · '))}</small>${v.source?btn('source','Open in library',v.source,'textlink'):''}</div>
     ${list.map(({c,quote})=>`<p class="bio-use">${sure(c)} ${e(pred(c,c.subject!==d.id))} ${e(c.other_name||c.value||c.role)}${quote?` <q>${e(quote)}</q>`:''}</p>`).join('')}</div>`}).join('')||empty('No evidence records.')}
    ${d.claims.filter(c=>!c.evidence.length).length?`<section><h3>Claims without a source</h3>${d.claims.filter(c=>!c.evidence.length).map(c=>claimLine(c,d)).join('')}</section>`:''}`
  }else{
   html=`<p class="bio-note">Personal research notes stay in this workspace. They are never exported with a research package.</p>
    ${form('b-note',field('','entity',d.id,'hidden')+ta('New note','body','',4,'required'),'Save note')}
    ${d.notes.map(n=>`<div class="bio-claim"><p>${text(n.body)}</p><div class="bio-meta"><small>${date(n.updated)}</small>${act('unnote','Delete',d.id+'|'+n.id,'textlink')}</div></div>`).join('')}`
  }
  node.innerHTML=html
  if(S.tab==='positions'&&d.statements){
   await ready()
   const r=await get('kb-entity?'+q({id:d.id,part:'statements'}))
   const target=space.querySelector('.bio-statements')
   if(target)target.innerHTML=`<small>${r.total} statement${r.total===1?'':'s'} attributed to linked speakers${r.total>r.confirmed.length?' · first '+r.confirmed.length+' shown':''}</small>`+list(r.confirmed,false)+
    r.candidate.map(c=>`<p class="bio-note">${c.total} more under “${e(c.name)}”, an unreviewed exact-name match. Confirm it on the Overview tab before reading them as this person’s words.</p>`).join('')
  }
  if(S.tab==='relations'&&S.deep)await indirect(d.id)
 }
 async function indirect(id){
  const target=space.querySelector('.bio-indirect')
  if(!target)return
  const r=await get('kb-network?'+q({id,depth:2}))
  const by=groupBy(r.indirect,x=>x.via)
  target.innerHTML=`<section class="bio-weak"><h3>Indirect · shared institutions</h3><p class="bio-note">${e(r.caution)} These are not relationships between the people listed.</p>
   ${Object.values(by).map(listed=>`<h4>${act('open',e(listed[0].via_name),listed[0].via,'bio-ref')} <small>${listed[0].more} other record${listed[0].more===1?'':'s'}</small></h4>
    ${listed.map(x=>`<p>${act('open',e(x.name),x.other,'bio-ref')} <small>${e([x.country,meta.predicates[x.predicate].label.toLowerCase(),x.role,x.started||x.period].filter(Boolean).join(' · '))}</small> <span class="bio-sure ${x.overlap==='overlapping dates'?'reported':'unknown'}">${e(x.overlap)}</span></p>`).join('')}`).join('')||empty('No shared institutions recorded.')}</section>`
 }
 // Plain orientation map. Only recorded coordinates are drawn. Nothing is geocoded here.
 function map(refs){
  const pts=refs.filter(p=>p.lat!=null)
  if(!pts.length)return ''
  const xs=pts.map(p=>p.lon),ys=pts.map(p=>-p.lat),mid=a=>(Math.min(...a)+Math.max(...a))/2
  const w=Math.min(380,Math.max(60,(Math.max(...xs)-Math.min(...xs))*1.5,(Math.max(...ys)-Math.min(...ys))*3))
  return `<svg class="bio-map" role="img" aria-label="Recorded places" viewBox="${[mid(xs)-w/2,mid(ys)-w/4,w,w/2].join(' ')}"><path fill="#9cc9bb" d="${land}"/>
   ${pts.map((p,i)=>`<g transform="translate(${p.lon} ${-p.lat}) scale(${w/60})"><circle r="1" fill="${({birthplace:'#983c18',residence:'#6a4c93',jurisdiction:'#153d60',professional:'#247758',seat:'#247758'})[p.role]||'#315879'}" stroke="white" stroke-width=".12"/><text y=".34" font-size="1" text-anchor="middle" fill="white">${i+1}</text><title>${e(meta.place_roles[p.role]+' · '+p.path)}</title></g>`).join('')}</svg>
   <small>${pts.map((p,i)=>(i+1)+' · '+e(meta.place_roles[p.role])+' · '+e(p.path.split(' > ').at(-1))).join(' &nbsp; ')} · Natural Earth 1:110m, orientation only</small>`
 }
 async function tagIndex(){
  const tags=await get('kb-tags')
  return `<h1>Tags across the library</h1><p class="bio-note">A tag belongs to the whole library, not to the Study where it was first used. Select one to see the people, institutions and passages that carry it in every country.</p>
   ${Object.entries(groupBy(tags,t=>t.family)).map(([family,items])=>`<section><h3>${e(family)}</h3><div class="row wrap">${items.map(t=>act('tag',e(t.label)+' <b>'+t.n+'</b>'+(t.countries>1?' <i>'+t.countries+' countries</i>':''),t.id,'chip')).join('')}</div></section>`).join('')||empty('No tagged records yet.')}`
 }
 async function tagPane(){
  const r=await get('kb-tag?'+q({id:S.tag}))
  const byCountry=groupBy(r.items,c=>c.country||'Country not recorded')
  const names=state().ws.studies
  return `<small>${act('pane','← All tags','tags')}</small><h1>${e(r.tag.label)}</h1><p class="bio-summary">${e(r.tag.definition)}</p>
   <div class="row wrap">${r.children.map(t=>chip([t.id,t.label])).join('')}${r.tag.parent?act('tag','↑ Broader','' + r.tag.parent,'outline'):''}
   ${act('usetag','List these records in the directory',r.tag.id+'|'+r.tag.label,'outline')}${btn('c-query','Show on the map',JSON.stringify({tag:r.tag.id,tagLabel:r.tag.label}),'outline')}${r.statements?btn('tag',r.statements+' passages in the source library',r.tag.id,'outline'):''}</div>
   <p class="bio-denominator"><b>${r.total}</b> record${r.total===1?'':'s'} in <b>${Object.keys(byCountry).length}</b> countr${Object.keys(byCountry).length===1?'y':'ies'}${r.studies.length?' · passages in '+r.studies.map(s=>btn('study',e(names.find(x=>x.id===s.id)?.name||s.id)+' ('+s.statements+')',s.id,'textlink')).join(' · '):''}</p>
   <div class="bio-grid">${Object.entries(byCountry).map(([country,items])=>`<section><h3>${e(country)} <small>${items.length}</small></h3>${items.map(c=>`<div class="bio-item">${row(c).replace('b-peek','b-open')}</div>`).join('')}</section>`).join('')}</div>
   ${r.claims.length?`<section><h3>Why these records carry the tag</h3>${r.claims.map(c=>`<p class="bio-use">${sure(c)} ${act('open',e(c.name),c.subject,'bio-ref')} <small>${e(c.country)}</small> · ${e(meta.predicates[c.predicate].label)} ${e(c.value||c.role)} <small>${c.evidence} source${c.evidence===1?'':'s'}</small></p>`).join('')}</section>`:''}`
 }
 async function comparePane(){
  if(S.compare.length<2)return `<h1>Compare</h1><p class="bio-note">Open a dossier and choose “Add to comparison”. Two to four records are shown side by side, dimension by dimension.</p>${S.compare.length?'<p>One record chosen so far.</p>':''}`
  const r=await get('kb-compare?'+q({ids:S.compare.join(',')}))
  const cell=(d,key)=>d.claims.filter(c=>meta.predicates[c.predicate].dimension===key).map(c=>`<p>${sure(c)} <b>${e(pred(c))}</b> ${e(c.other_name||'')} ${e(c.value)} <small>${e(c.role)} ${years(c)}</small></p>`).join('')||'<small class="muted">Nothing recorded</small>'
  const judged=(d,k)=>d.appraisals.filter(a=>a.dimension===k).map(a=>`<p>${e(a.judgment)} <small>${e(a.assessor)} · ${e(a.dated)}</small></p>`).join('')||'<small class="muted">No judgment recorded</small>'
  return `<h1>Compare</h1><p class="bio-note">“Nothing recorded” means this library holds no claim. It does not mean the person lacks the attribute.</p>
   <div class="bio-scroll"><table class="bio-compare"><thead><tr><th></th>${r.items.map(d=>`<th>${portrait(d.card)}${act('open',e(d.name),d.id,'bio-title')}<small>${e([d.role,d.country].filter(Boolean).join(' · '))}</small>${act('compare','Remove',d.id,'textlink')}</th>`).join('')}</tr></thead>
   <tbody>${Object.entries(r.dimensions).filter(([k])=>r.items.some(d=>d.claims.some(c=>meta.predicates[c.predicate].dimension===k))).map(([k,label])=>`<tr><th>${e(label)}</th>${r.items.map(d=>`<td>${cell(d,k)}</td>`).join('')}</tr>`).join('')}
   <tr class="bio-band"><th colspan="${r.items.length+1}">Bases of authority · judged separately, never combined</th></tr>
   ${Object.entries(meta.appraisal).map(([k,label])=>`<tr><th>${e(label)}</th>${r.items.map(d=>`<td>${judged(d,k)}</td>`).join('')}</tr>`).join('')}
   <tr><th>Evidence</th>${r.items.map(d=>`<td>${Object.keys(d.evidence).length} records · ${d.claims.length} claims · ${d.statements} statements</td>`).join('')}</tr></tbody></table></div>`
 }
 // ---------------------------------------------------------------- actions and forms
 async function changed(id){
  get.clear()
  if(isOpen()){await Promise.all([directory(),pane()])}
  hydrate()
 }
 async function handle(a,v,b){
  await schema()
  const st=state()
  switch(a){
   case 'b-open':return open({id:v})
   case 'b-peek':{
    const c=await get('kb-entity?'+q({id:v,part:'card'}))
    return modal(c.name,`<div class="bio-w">${card(c,{foot:`<div class="row bio-foot">${act('open','Open workspace ⤢',c.id,'outline')}</div>`})}</div>`)
   }
   case 'b-close':return st.view==='biography'?go('news'):close()
   case 'b-browse':{
    const w=st.study.widgets.find(x=>x.id===v)
    return open({filter:{...groupFilter(w),tagLabel:w.topic,...(follows(w)?bus.query()||{}:{})},pane:'dossier'})
   }
   case 'b-fold':{
    const w=st.study.widgets.find(x=>x.id===v)
    local.open.set(v,!unfolded(w))
    return paintWidget(b.closest('[data-bio]'),w)
   }
   case 'b-page':{const [id,n]=v.split('|');local.page.set(id,+n);return paintWidget(b.closest('[data-bio]'),st.study.widgets.find(x=>x.id===id))}
   case 'b-unfollow':return bus.emit(null)
   case 'b-select':{const [type,value,label]=v.split('|');return bus.emit(bus.current?.value===value?null:{type,value,label},'quant')}
   case 'b-mode':S.filter={...S.filter,kind:v};S.shown=30;return directory()
   case 'b-country':S.filter={...S.filter,country:S.filter.country===v?'':v};S.shown=30;return directory()
   case 'b-drop':{const f={...S.filter};delete f[v];delete f[v+'Label'];if(v==='related')delete f.predicate;S.filter=f;return directory()}
   case 'b-more':S.shown+=30;return directory()
   case 'b-pane':S.pane=v==='institutions'?'dossier':v;if(v==='institutions'){S.filter={kind:'institution'};S.shown=30;await directory()}return pane()
   case 'b-tab':S.tab=v;return tab(await get('kb-entity?'+q({id:S.id})))
   case 'b-deep':S.deep=true;b.remove();return indirect(S.id)
   case 'b-tag':return open({tag:v})
   case 'b-usetag':{const [id,label]=v.split('|');S.filter={kind:'',tag:id,tagLabel:label};S.shown=30;return directory()}
   case 'b-members':{const [id,label]=v.split('|');S.filter={kind:'person',related:id,relatedLabel:label};S.shown=30;return directory()}
   case 'b-compare':{
    S.compare=S.compare.includes(v)?S.compare.filter(x=>x!==v):[...S.compare,v].slice(-4)
    if(S.pane==='compare')return pane()
    frame();return Promise.all([directory(),pane()])
   }
   case 'b-pin':{
    const d=await get('kb-entity?'+q({id:v,part:'card'}))
    await save({...st.study,widgets:[...st.study.widgets,{type:'biography',size:1,subject:d.id,subjectLabel:d.name,display:'compact',linked:'yes'}]})
    return notify('Added to '+st.study.name)
   }
   case 'b-tomap':{
    const [id,claim,i]=v.split('|'),d=await get('kb-entity?'+q({id})),c=d.claims.find(x=>x.id===claim),p=c.places[+i]
    const place={path:p.path.replaceAll(' > ','>'),field:{birthplace:'Birthplace',residence:'Residence',jurisdiction:'Jurisdiction',professional:'Contributor',seat:'Contributor',event:'Event',subject:'Subject'}[p.role],
     level:p.level,status:p.status,entity:d.id,note:d.name+' · '+meta.place_roles[p.role]+' · '+pred(c)+' '+(c.other_name||c.value||c.role)}
    if(p.lat!=null){place.lat=String(p.lat);place.lon=String(p.lon)}
    if((st.study.places||[]).some(x=>x.entity===d.id&&x.path===place.path&&x.field===place.field))return notify('Already on this Study’s map')
    await save({...st.study,places:[...(st.study.places||[]),place]})
    return notify('Shown on the map of '+st.study.name)
   }
   case 'b-confirm':case 'b-unlink':{const [entity,key]=v.split('|');await api('kb-link',{scheme:'speaker',key,entity,action:a==='b-confirm'?'confirm':'remove'});return changed()}
   case 'b-unnote':{const [entity,id]=v.split('|');await api('kb-note',{entity,id,body:''});return changed()}
   case 'b-unclaim':await api('kb-claim-remove',{id:v});return changed()
   case 'b-unpick':{const f=b.closest('form');f.elements.subject.value='';f.elements.subjectLabel.value='';f.querySelector('.bio-chosen').textContent='None selected. Leave empty to show a group.';return}
   case 'b-choose':{const [id,name]=v.split('|'),f=b.closest('form');f.elements.subject.value=id;f.elements.subjectLabel.value=name;f.querySelector('.bio-chosen').innerHTML='Selected · <b>'+e(name)+'</b>';f.querySelector('.bio-found').innerHTML='';return}
   case 'b-new':case 'b-edit':{
    const d=a==='b-edit'?await get('kb-entity?'+q({id:v})):{kind:S.filter.kind||'person'}
    return modal(d.id?'Edit record':'New record',form('b-entity',field('','id',d.id||'','hidden')+field('','revision',d.revision||'','hidden')+
     select('Kind','kind',meta.kinds,d.kind,null)+field('Name','name',d.name,'text','required maxlength="160"')+field('Name in the original script','native',d.native)+
     field('Role in one line','role',d.role)+field('Country of public activity','country',d.country)+ta('Narrative summary · sourced facts only','summary',d.summary,5)+
     ta('Why this voice matters','significance',d.significance,3)+field('Tags, comma separated','tags',d.card?.tags.map(t=>t[1]).join(', ')||'','text','list="bio-tags"')+tagList('bio-tags'),'Save record'),'wide')
   }
   case 'b-claim':{
    const d=await get('kb-entity?'+q({id:v,part:'card'}))
    return modal('Add a claim about '+d.name,form('b-claim',field('','subject',v,'hidden')+
     select('What is claimed','predicate',Object.entries(meta.predicates).map(([k,p])=>[k,meta.dimensions[p.dimension]+' · '+p.label]),'employed_by',null)+
     `<label>Related person or institution · required for relationships<input type="hidden" name="object"><input type="search" data-bio-find="object" placeholder="Search records" autocomplete="off"></label><div class="bio-found"></div><div class="bio-chosen"></div>`+
     field('Value · degree, title of a work, position advocated','value')+field('Role or capacity','role')+
     `<div class="columns">${field('From · YYYY or YYYY-MM-DD','started')}${field('Until','ended')}</div>`+field('Period as the source words it','period')+
     select('Certainty','certainty',Object.entries(meta.certainty).map(([k,l])=>[k,k+' · '+l]),'documented',null)+ta('Note or reasoning','note','',2)+
     field('Evidence link','url','','url')+field('Evidence title','title')+select('Evidence kind','ekind',meta.evidence_kinds,'official biography',null)+ta('Supporting quotation','quote','',2),'Save claim'),'wide')
   }
   case 'b-judge':return modal('Record a judgment',form('b-judge',field('','entity',v,'hidden')+select('Question','dimension',Object.entries(meta.appraisal),'expertise',null)+
     field('Subject or claim it covers','domain')+field('Community whose view this is','community')+ta('The judgment, in words','judgment','',3,'required')+
     field('Who made it','assessor','','text','required')+field('Date · YYYY-MM-DD','dated',new Date().toISOString().slice(0,10),'text','required')+
     ta('Basis · what it rests on','basis','',2,'required')+field('Source link','url','','url'),'Save judgment'))
  }
 }
 async function submit(name,data,f){
  if(name==='b-note'){await api('kb-note',data);return changed()}
  if(name==='b-entity'){
   const r=await api('kb-entity-save',{...data,id:data.id||undefined,revision:data.revision?+data.revision:undefined,tags:data.tags})
   dialog.close();get.clear();return open({id:r.id})
  }
  if(name==='b-claim'){
   const {url,title,ekind,quote,...c}=data
   await api('kb-claim',{...c,evidence:url||title?[{url,title:title||url,kind:ekind,quote}]:[]})
   dialog.close();return changed()
  }
  if(name==='b-judge'){await api('kb-appraisal',data);dialog.close();return changed()}
 }
 // Record search inside forms. Results arrive from the same indexed query as the directory.
 document.addEventListener('input',ev=>{
  const el=ev.target
  if(!el.matches?.('[data-bio-find]'))return
  clearTimeout(S.find)
  S.find=setTimeout(async()=>{
   const box=el.closest('form').querySelector('.bio-found')
   if(el.value.trim().length<2){box.innerHTML='';return}
   const r=await get('kb-entities?'+q({q:el.value.trim(),limit:8}))
   box.innerHTML=r.items.map(c=>el.dataset.bioFind==='object'?
     `<button type="button" class="bio-row" data-bio-object="${e(c.id)}" data-name="${e(c.name)}">${portrait(c)}<div><b>${e(c.name)}</b><small>${e([c.role,c.country].filter(Boolean).join(' · '))}</small></div></button>`:
     btn('b-choose',portrait(c)+'<div><b>'+e(c.name)+'</b><small>'+e([c.role,c.country].filter(Boolean).join(' · '))+'</small></div>',c.id+'|'+c.name,'bio-row')).join('')||'<small>No matching record.</small>'
  },160)
 })
 document.addEventListener('click',ev=>{
  const b=ev.target.closest?.('[data-bio-object]')
  if(!b)return
  const f=b.closest('form')
  f.elements.object.value=b.dataset.bioObject
  f.querySelector('.bio-chosen').innerHTML='Related record · <b>'+e(b.dataset.name)+'</b>'
  f.querySelector('.bio-found').innerHTML=''
 })
 // Whether a speaker or an earlier profile already has a canonical record. Used by contextual openers.
 const resolve=ref=>get('kb-entity?'+q({id:ref,part:'card'})).catch(()=>null)
 return {widget,quantWidget,hydrate,editor,open,close,isOpen,act:handle,submit,resolve,schema}
}
