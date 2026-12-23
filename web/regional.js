
import {economy} from './industry.js'
export const kinds={
 brief:['feed','Selected reports'],industry:['chart','Country economy'],
 dispatch:['feed','Lead dispatch'],journal:['book','Language journal'],network:['people','Contributors'],
 register:['globe','Evidence distribution'],markets:['chart','Exchange rates'],economy:['chart','Regional comparisons'],
 vocabulary:['book','Cultural Lexicon · expressions'],chronicle:['time','Evidence timeline'],
 inquiry:['question','Investigation'],correspondents:['people','Who Said What']
}
const axes={subject:'Subject country',publication:'Published in',language:'Source language',locality:'Locality',scale:'Scale',community:'Community discussed',category:'Source type'}
const defaults={Thailand:'#5552aa',Vietnam:'#218359',China:'#b74b4e',Indonesia:'#b5771b',Myanmar:'#9456a8',Malaysia:'#16807b',Singapore:'#3c75ba',Japan:'#b04578'}
const inks=['#5760ac','#398265','#a65147','#ac792a','#9657a3','#288884','#4678a8','#895235']
const categoryColors={'Government release':'#5856b5',Journalism:'#a04c68',Business:'#128177',Education:'#b67416',th:'#6263c6',my:'#bc722a',en:'#298474',ms:'#428c99',zh:'#b74b4e',vi:'#577e40',id:'#99568e'}
const lang={th:'ไทย',en:'English',vi:'Tiếng Việt',zh:'中文',yue:'粵語',id:'Indonesia',ms:'Melayu',my:'မြန်မာ',ja:'日本語'}
const safe=x=>/^https?:\/\//i.test(x||'')
const numeric=x=>Number.isFinite(x)?x.toLocaleString('en-US',{maximumFractionDigits:4}):'—'
const unique=xs=>[...new Set(xs.filter(Boolean))]
const group=(xs,key)=>xs.reduce((m,x)=>{const k=key(x)||'Unspecified';if(!m.has(k))m.set(k,[]);m.get(k).push(x);return m},new Map())
const intervals=[['1','Day'],['2','Month'],['3','Year']]

export function regional({state,api,btn,link,e,field,form,modal,select,save,face,date}){
 const root=document.documentElement
 root.dataset.spacing=localStorage.getItem('vox-spacing')||'comfortable'
 const render=(w,tab)=>economy(pack,w,{e,href,source,button,numeric,hasMap:study().widgets.some(x=>x.type==='geo'&&!x.collapsed)},tab)
 let pack={},loaded,observer
 const study=()=>state().study
 const active=()=>study().widgets.some(w=>kinds[w.type])
 function load(){
  if(!loaded)loaded=api('regional').then(x=>pack=x).catch(err=>{loaded=null;throw err})
  return loaded
 }
 const button=(a,t,v='',cls='rd-link')=>btn('rd-'+a,e(t),v,cls)
 const href=(u,t)=>safe(u)?link(u,t):e(t)
 const record=id=>({...pack.records?.[id],...study().regionalTags?.[id]})
 const row=id=>state().items.find(r=>r.source===id)
 const source=id=>state().ws.sources.find(x=>x.id===id)
 const dim=()=>study().dimension||'subject'
 const meta=r=>({...record(r.source),language:r.language,category:r.category})
 function color(value,axis=dim()){
  const chosen=study().palette?.[axis+'|'+value]
  if(/^#[0-9a-f]{6}$/i.test(chosen))return chosen
  if(['language','category'].includes(axis)&&Object.hasOwn(categoryColors,value))return categoryColors[value]
  return (axis==='subject'||axis==='publication')&&Object.hasOwn(defaults,value)?defaults[value]:
   inks[Array.from(value||'?').reduce((n,c)=>(n*31+c.codePointAt(0))%inks.length,0)]
 }
 function marker(p){
  if(!active())return p.field==='Event'?'#983c18':'#153d60'
  const r=row(p.source)
  return r?color(meta(r)[dim()]):'#315879'
 }
 function places(original){
  if(!active())return original
  const linked=new Set(state().items.map(r=>r.source))
  return [...original,...[...linked].flatMap(id=>(record(id).places||[]).map(p=>({...p,source:id})))]
 }
 function routes(points,width){
  return points.filter(p=>p.to).map(p=>{
   const end=points.find(q=>q.path===p.to)
   return end?`<line x1="${Number(p.lon)}" y1="${-Number(p.lat)}" x2="${Number(end.lon)}" y2="${-Number(end.lat)}" stroke="#284863" stroke-dasharray="${width/95}" stroke-width="${width/400}"><title>${e(p.note)}</title></line>`:''
  }).join('')
 }
 function ribbon(){
  if(!active())return ''
  const values=unique(state().items.map(r=>meta(r)[dim()]))
  return `<div class="rd-ribbon">${button('directory','People & institutions')}<label>Lookup <select name="word-delay">${[[0,'Instant'],[350,'350 ms'],[750,'750 ms'],[-1,'Click only']].map(([n,t])=>`<option value="${n}" ${Number(localStorage.getItem('vox-delay')??350)===n?'selected':''}>${t}</option>`).join('')}</select></label><label>Spacing <select name="rd-spacing">${['compact','comfortable','spacious'].map(x=>`<option ${root.dataset.spacing===x?'selected':''}>${x}</option>`).join('')}</select></label>
   ${study().widgets.some(w=>w.type==='industry')?button('jump','Country economy ↓'):''}${button('palette',axes[dim()]+' ▾')}${values.map(v=>`<span style="--accent:${color(v)}">${button('facet',v,v)}</span>`).join('')}${button('assign','Source context')}${button('palette','Edit colors')}</div>`
 }
 function entries(rows){
  const preferred=study().orderSources||[]
  const order=id=>preferred.includes(id)?preferred.indexOf(id):10000
  return rows.map(r=>{
   const m=meta(r),a=m.passages?.[r.id]||{}
   const local=study().readings?.find(x=>x.statement===r.id&&x.original===r.excerpt)
   return {...r,...m,...a,...local,by:r.name||m.outlet||'Unassigned',accent:color(m[dim()])}
  }).sort((a,b)=>order(a.source)-order(b.source))
 }
 const idOf=r=>r.profile||r.speaker||r.source
 const profile=r=>pack.people?.[idOf(r)]
 function image(key,cls=''){
  const photo=pack.images?.[key]
  return photo?`<button type="button" data-act="rd-photo" data-val="${e(key)}" class="rd-photo ${cls}" title="View photograph and credit"><img src="/regional/${e(photo.key)}" alt="${e(photo.caption)}" loading="lazy" decoding="async"><span>ⓘ ${e(photo.caption)}</span></button>`:''
 }
 function byline(r){
  const p=profile(r)
  return `<div class="rd-by">${image(p?.image,'rd-avatar')||face({...r,name:r.by})}<div>${button('person',p?.name||r.by,r.id)}<small>${e(r.role||p?.atQuote||r.category)} ${e(r.organization)}</small>${p?.role?`<small>Profile · ${e(p.role)}</small>`:''}</div></div>`
 }
 function trail(r){
  return `<div class="rd-trail">${href(r.url,r.outlet||r.title)} · ${date(r.published)} · ${btn('evidence','Passage '+e(r.seq),r.id,'textlink')}<br>${e(unique([lang[r.language]||r.language,r.subject,r.locality,r.scale,r.topic]).join(' · '))}</div>`
 }
 function reading(r,focus=false){
  const m=study().mode||'combined', o=r.excerpt||r.headline
  const trans=r.english||r.explanation
  const original=m!=='english'||!trans
  const pronunciation=m==='romaji'?r.romaji||r.reading||r.termReading:r.reading||r.romaji||r.termReading
  return `<div class="rd-copy">${original?`<div class="rd-script" data-statement="${e(r.id)}" data-term="${e(r.term)}" data-reading="${e(r.termReading)}" data-meaning="${e(r.literal)}" data-context="${e(r.context)}" dir="auto" lang="${e(r.language)}">${e(o)}</div>`:''}
   ${pronunciation&&['combined','reading','romaji'].includes(m)?`<div class="rd-sound">${e(pronunciation)} · ${e(r.methodLabel||(r.termReading?'key phrase · provisional':'candidate'))}</div>`:''}
   ${trans&&['english','combined'].includes(m)?`<p>${e(trans)}</p>`:''}
   <small>${original?e(r.basis||'Stored excerpt')+(trans&&['english','combined'].includes(m)?' · ':''):''}${trans&&['english','combined'].includes(m)?e(r.wording||'Editorial summary'):''}</small>
   ${r.term?button('term',r.term,r.id,'rd-word'):''}</div>`
 }
 function article(r,kind='journal'){
  const lead=kind==='dispatch',voice=kind==='correspondents'
  return `<article class="rd-item" style="--accent:${r.accent}">
   ${lead?image(r.photo||study().cover,'rd-cover'):voice?'':image(r.photo,'rd-thumb')}
   <div class="rd-content">${voice?byline(r):lead?`<p class="ed-label">${e(r.outlet||r.by)} · ${date(r.published)} · Archive</p>`:''}
   ${btn('evidence',e(r.headline),r.id,'rd-head')}
   ${reading(r)}${study().world?'<p>'+e(r.explanation)+'</p>':''}${trail(r)}${study().widgets.some(w=>w.type==='industry'&&pack.countries?.[w.country]?.refs.includes(r.source))?button('jump','Compare companies and investment →'):''}${lead?button('place','Explore the evidence →',r.source):''}</div></article>`
 }
 function place(id){
  if(id.includes(','))return modal('Nearby evidence','<div class="rd-panel">'+id.split(',').map(k=>'<p>'+button('place',source(k)?.title||'Source',k)+'</p>').join('')+'</div>')
  const rows=entries(state().items.filter(x=>x.source===id))
  if(!rows.length)return modal('Source',btn('source','Open source',id,'outline'))
  const r=rows[0]
  modal(r.title,`<div class="rd-panel">${image(r.photo,'rd-cover')}${(r.places||[]).map(p=>`<p><b>${e(p.field)}</b> · ${e(p.path)} · ${e(p.status)}<br>${e(p.note)}</p>`).join('')}${rows.map(x=>article(x,'correspondents')).join('')}</div>`,'wide')
 }
 function contributors(r){
  const a=record(r.source)
  const primary=a.passages?.[r.id]?.profile||a.profile||r.speaker
  const related=Object.keys(pack.people||{}).filter(id=>id===primary||pack.people[id].works?.includes(r.source))
  return related.length?'<p>People in this source · '+related.map(id=>button('background',pack.people[id].name,id)).join(' · ')+'</p>':''
 }
 function associations(id){
  const d=pack.directory
  if(!d)return ''
  const person=pack.people?.[id]
  return (person?.region?'<p>'+e(person.region)+' · '+e((person.languages||[]).join(', '))+'</p>':'')+
   d.edges.filter(x=>x.person===id).map(x=>'<p>'+button('institution',d.organizations[x.org].name,x.org)+' · '+e(x.relation)+' · '+e(x.period)+' '+href(x.url,'Evidence')+'</p>').join('')+
   (person?.works||[]).map(s=>'<p>'+btn('source',e(source(s)?.title||'Open publication'),s,'textlink')+'</p>').join('')
 }
 function directory(){
  const group=(label,data,action)=>'<section><h3>'+e(label)+'</h3>'+Object.entries(data||{}).sort((a,b)=>a[1].name.localeCompare(b[1].name)).map(([id,p])=>'<p data-directory-row>'+button(action,p.name,id)+' · '+e([p.region,p.scope,p.role].filter(Boolean).join(' · '))+'</p>').join('')+'</section>'
  modal('People & institutions','<label>Search names, roles or regions<input type="search" id="directory-search"></label><div class="rd-panel">'+group('People',pack.people,'background')+group('Institutions',pack.directory?.organizations,'institution')+'</div>','wide')
  const input=document.getElementById('directory-search')
  input.oninput=()=>{for(const row of input.closest('dialog').querySelectorAll('[data-directory-row]'))row.hidden=!row.textContent.toLowerCase().includes(input.value.toLowerCase().trim())}
 }
 function institution(id){
  const d=pack.directory,org=d.organizations[id]
  const edges=d.edges.filter(x=>x.org===id)
  const works=new Set(edges.flatMap(x=>pack.people[x.person].works||[]))
  modal(org.name,'<div class="rd-panel">'+button('directory','All people & institutions')+' '+btn('b-open','Institution dossier ⤢','directory:'+id,'outline')+'<h3>'+e(org.scope)+'</h3><p>'+e(org.purpose)+' '+href(org.url,'Record')+'</p>'+
   edges.map(x=>'<p>'+button('background',pack.people[x.person].name,x.person)+' · '+e(x.relation)+' · '+e(x.period)+' '+href(x.url,'Source')+'</p>').join('')+
   '<h3>Related reading by or about these people</h3>'+Array.from(works,s=>'<p>'+btn('source',e(source(s)?.title||'Publication'),s,'textlink')+'</p>').join('')+'</div>','wide')
 }
 function person(r){
  const p=profile(r)||{},history=entries(state().items).filter(x=>idOf(r)===idOf(x)).sort((a,b)=>String(a.published).localeCompare(String(b.published)))
  modal(p.name||r.by,`<div class="rd-panel">${image(p.image,'rd-thumb')}<h3>${e(p.native)}</h3>
   <p>${e(p.role||[r.role,r.organization].filter(Boolean).join(' · ')||'No verified professional affiliation.')}</p>
   <p>${e(p.bio)}</p><p>${e(p.tie)}</p><p>${e(p.lens)}</p><small>${e(p.checked)}</small> ${(p.links||[]).map(([t,u])=>href(u,t)).join(' · ')}
   ${r.speaker?btn('person','Full contributor record',r.speaker,'outline'):''}
   ${associations(idOf(r))}<h3>On the record · ${history.length}</h3><small>Ordered by publication. A change in wording alone does not demonstrate a change of position.</small>
   ${history.map(x=>`<section>${reading(x)}${trail(x)}</section>`).join('')}</div>`,'wide')
 }
 function term(r){
  const matches=entries(state().items).filter(x=>x.excerpt?.includes(r.term))
  modal(r.term,`<div class="rd-panel"><h3>${e(r.termReading||r.reading||'No verified pronunciation')}</h3>
  <small>${e(r.methodLabel||'Editorial reading')} · provisional</small><p>${e(r.literal)}</p>
  <p>${e(r.components)}</p><h3>In this passage</h3><p>${e(r.context)}</p>
  <p>Related · ${e(r.related)}</p><h3>${matches.length} matching excerpts in this view</h3>
  ${matches.map(x=>`<p lang="${e(x.language)}">${e(x.excerpt)}</p>${trail(x)}`).join('')}
  ${button('save','Save to Cultural Lexicon',r.id,'outline')} ${btn('p-book','Saved Cultural Lexicon','','outline')}${button('export','Export vocabulary object',r.id)}</div>`)
 }
 function metrics(w){
  if(w.world==='choose'||(w.world==null&&isJournal()))return '<p>Edit this widget to select a region.</p>'
  const all=(w.world?pack.worldSeries?.[w.world]:pack.series)||[],s=all.find(x=>x.code===w.metric)||all[0]
  if(!s)return '<p>No local observation snapshot.</p>'
  const year=w.year||'2024',list=Object.entries(s.values)
  const max=Math.max(1,...list.map(([,x])=>Math.abs(x[year]||0)))
  return `<div class="rd-chart">${select('Indicator','rd-metric',all.map(x=>[x.code,x.label]),s.code,null)}${select('Year','rd-year',s.years,year,null)}
   <div class="rd-bars">${list.map(([k,x])=>{
    const n=x[year],vs=Object.values(x),lo=Math.min(...vs),hi=Math.max(...vs)
    const dots=s.years.map((y,i)=>Number.isFinite(x[y])?`<circle cx="${i*11+4}" cy="${21-17*(x[y]-lo)/(hi-lo||1)}" r="2"><title>${y} · ${numeric(x[y])}</title></circle>`:'').join('')
    return `<div style="--accent:${color(k,'subject')}"><span>${e(k)}</span><svg viewBox="0 0 90 24" aria-label="History">${dots}</svg><i style="width:${Math.abs(n||0)*100/max}%"></i><b>${numeric(n)}</b></div>`
   }).join('')}</div><small>${e(s.label)} · ${year} · magnitude bars, signed values. Dots show each country’s own range from ${s.years[0]} to ${s.years.at(-1)}. — missing.<br>${href(s.url,'World Bank WDI')} · retrieved ${e(s.at)} · historical snapshot</small></div>`
 }
 function isJournal(){return !!state().ws.studies.find(x=>x.layoutOnly&&x.id===study().template)}
 function market(w,expanded=false){
  if(w.world==='choose'||(w.world==null&&isJournal()))return '<p>Edit this widget to select a region.</p>'
  if(!expanded&&w.world&&pack.worldCurrencies?.[w.world])w={...w,currencies:pack.worldCurrencies[w.world]}
  const rates=w.world?pack.worldFX:pack.fx
  if(!rates)return '<p>No exchange observations.</p>'
  const i=+(w.interval||1),base=rates[0],prev=rates[i]
  return `<div class="rd-money"><div class="rd-controls"><b>Units per US dollar</b>${expanded?e(intervals[i-1][1]):intervals.map(([k,t])=>button('interval',t,k,+k===i?'rd-on':'rd-link')).join('')}</div>
   <div class="rd-rates">${Object.entries(base.values).filter(([code])=>!w.currencies?.length||w.currencies.includes(code)).map(([k,n])=>{
    const v=prev.values[k],change=n&&v?100*(n/v-1):null
    return `<div><small>USD / ${e(k)}</small><strong>${numeric(n)}</strong><span>${change===null?'Unavailable':(change>0?'+':'')+change.toFixed(2)+'%'}</span></div>`
   }).join('')}</div>
   <small>${href(base.url,base.day)} vs ${href(prev.url,prev.day)} · Frankfurter daily snapshot · retrieved ${e(base.at)} / ${e(prev.at)} · historical, no live feed</small>
   ${w.currencies?.length?button('fx','All currencies',w.id):''}
   <details><summary>${w.world?'Industry and trade notes':'Indices, yields and trading partners'}</summary>${((w.world?pack.worldContext?.[w.world]:pack.context)||[]).map(x=>`<p>${href(x.url,x.label)} · ${e(x.text)} · retrieved ${e(x.at)}</p>`).join('')}</details></div>`
 }
 function body(w,rows,seen){
  const t=w.type
  if(t==='industry'||t==='economy'||t==='markets')return '<div class="rd-lazy" aria-label="Loading local observations"></div>'
  const all=entries(rows)
  let list=w.picks?.length?w.picks.map(id=>all.find(r=>r.id===id)).filter(Boolean):all
  if(w.section&&seen&&['brief','dispatch','journal','correspondents'].includes(t)){
   const people=new Set()
   const accepted=[]
   for(const r of list){
    if(t==='correspondents'&&(!r.speaker||people.has(idOf(r))))continue
    const keys=['statement:'+r.id,'passage:'+r.source+':'+r.passage+':'+r.excerpt]
    if(r.story)keys.push('story:'+r.story+':'+(r.speaker||r.source)+':'+r.excerpt)
    if(keys.some(k=>seen.has(k)))continue
    keys.forEach(k=>seen.add(k))
    seen.add('source:'+r.source)
    people.add(idOf(r))
    accepted.push(r)
    if(accepted.length>=({dispatch:1,journal:6,brief:5,correspondents:3})[t])break
   }
   list=accepted
  }
  const first=w.section?list:[...group(list,x=>x.source).values()].map(rs=>rs[0])
  const notes=(w.updates||[]).map(x=>`<div class="ed-note"><small>${e(x.date)} · ${href(x.url,x.title)}</small><p>${e(x.body)}</p></div>`).join('')
  const label=w.freshness?`<div class="ed-label">${e(w.freshness)}</div>`:''
  if(t==='brief'&&!list.length&&!notes)return 'No selected reports in this view.'
  if(t==='brief')return label+list.slice(0,5).map(r=>`<article class="ed-news">${image(profile(r)?.image,'rd-avatar')}<small>${date(r.published)} · ${e(r.by)}</small>
    ${btn('evidence',e(r.headline),r.id,'rd-head')}
    <p>${e(r.english||r.explanation||r.excerpt)}</p>
    ${r.speaker?button('person',r.organization||profile(r)?.role||'Contributor profile',r.id):href(r.url,r.outlet||'Source')}</article>`).join('')+notes
  if(t==='network'&&w.roster?.length)return w.roster.map(id=>{
    const p=pack.people?.[id],r=all.find(x=>idOf(x)===id)
    if(!p&&!r)return ''
    return `<section class="rd-bio">${r?byline(r):image(p.image,'rd-avatar')+button('background',p.name,id)+'<small>'+e(p.role)+'</small>'}
     <p>${e(p?.lens||p?.tie||r?.topic)}</p></section>`
  }).join('')
  if(t==='inquiry')return `<div class="rd-essay">${(w.body||'').split('\n').map(x=>'<p>'+e(x)+'</p>').join('')}${(w.refs||[]).map(id=>button('place',w.section?record(id).outlet||source(id)?.author||'Supporting source':source(id)?.title||'Supporting source',id)).join(' · ')}</div>`
  if(!first.length)return 'Link a source with passages or widen the filters.'
  if(t==='dispatch')return article(first[0],t)+notes
  if(t==='correspondents'){
   const voices=[...group(list.filter(r=>r.speaker),idOf).values()].map(xs=>xs[0])
   return '<div class="rd-voices">'+voices.slice(0,3).map(x=>article(x,t)).join('')+'</div>'+button('all','All attributed statements · '+all.filter(x=>x.speaker).length,w.id)
  }
  if(t==='journal')return label+first.slice(0,6).map(x=>article(x)).join('')+button('all','Read all · '+all.length,w.id)
  if(t==='network'){
   const people=[...group(list.filter(x=>x.speaker),idOf).values()]
   return Object.entries(pack.people||{}).filter(([id,p])=>p.background&&study().background?.includes(id)).map(([id,p])=>'<section class="rd-bio">'+image(p.image,'rd-avatar')+button('background',p.name,id)+'<small>'+e(p.role)+'</small></section>').join('')+people.map(xs=>'<section class="rd-bio">'+byline(xs[0])+'<p>'+e(profile(xs[0])?.tie||xs[0].topic||'')+'</p></section>').join('')
  }
  if(t==='vocabulary'){
   const words=list.filter(x=>x.term).slice(0,w.section?4:Infinity)
   const counts=group(words,r=>r.term)
   return '<div class="rd-cloud">'+[...counts].map(([k,[r]])=>{
    const count=list.filter(x=>x.excerpt?.includes(k)).length
    return btn('rd-term',`<span style="font-size:${Math.min(30,16+count*3)}px">${e(study().mode==='english'?r.literal:k)}</span><sup>${count}</sup>`,r.id,'rd-link')
   }).join(' ')+'</div><small>Curated expressions · matching excerpts</small>'+words.map(x=>`<div class="rd-def">${button('term',x.term,x.id)} · ${e(x.literal)}<small>${e(x.context)}</small></div>`).join('')+btn('p-book','Saved Cultural Lexicon','','outline')
  }
  if(t==='chronicle')return first.sort((a,b)=>String(b.published).localeCompare(String(a.published))).map(r=>`<div class="rd-event" style="--accent:${r.accent}"><small>${date(r.published)} · ${e(r.topic||r.category)}</small>${button('place',w.section?r.outlet||r.by:r.headline,r.source)}</div>`).join('')
  const axis=w.grouping||dim()
  return select('Group sources','rd-axis',[...Object.entries(axes),['topic','Topic']],axis,null)+
   [...group(first,r=>r[axis])].sort((a,b)=>b[1].length-a[1].length).map(([k,rs])=>`<details class="rd-group" style="--accent:${color(k,axis)}"><summary>${e(k)} · ${rs.length}</summary>${rs.map(r=>button('place',r.headline,r.source)).join('')}</details>`).join('')+
   `<small>${first.length} sources with visible passages. ${e(study().sampling||'Purposeful selection. No population inference.')}</small>`
 }
 function mount(area,atlas){
  observer?.disconnect()
  observer=new IntersectionObserver(changes=>{
   for(const {target,isIntersecting} of changes)if(isIntersecting){
    const w=study().widgets.find(x=>x.id===target.closest('.widget').dataset.widget)
    if(w)target.innerHTML=w.type==='geo'?atlas.body(w,[]):w.type==='industry'?render(w):w.type==='markets'?market(w):metrics(w)
    observer.unobserve(target)
   }
  },{rootMargin:'300px'})
  area.querySelectorAll('.rd-lazy').forEach(x=>observer.observe(x))
 }
 function editor(w){
  const regions=()=>select('Snapshot region','world',[['choose','Select a region'],['','East and Southeast Asia'],['mena','Middle East & North Africa'],['afr','Sub-Saharan Africa'],['south','South Asia'],['eur','Europe'],['lat','Latin America']],w.world??(isJournal()?'choose':''),null)
  if(w.type==='industry')return select('Country snapshot','country',Object.entries(pack.countries||{}).map(([id,x])=>[id,x.country]),w.country,'Choose country')
  if(w.type==='inquiry')return '<label>Analysis<textarea name="body" rows="6">'+e(w.body)+'</textarea></label>'
  if(w.type==='markets')return regions()+select('Comparison','interval',intervals,w.interval||1,null)
  if(w.type==='economy')return regions()+select('Indicator','metric',((w.world?pack.worldSeries?.[w.world]:pack.series)||[]).map(x=>[x.code,x.label]),w.metric,null)+select('Year','year',pack.series?.[0]?.years||[],w.year||'2024',null)
  return ''
 }
 async function update(id,key,value){
  const s=study(),doc={...s,widgets:s.widgets.map(w=>w.id===id?{...w,[key]:value}:w)}
  if(key==='grouping')return save(doc)
  const node=[...document.querySelectorAll('.grid .widget')].find(n=>n.dataset.widget===id)
  const next=await api('study',doc)
  // The library and passage selection are unchanged by a scalar control.
  const entry=state().ws.studies.find(x=>x.id===s.id)
  if(entry?.revision===s.revision)Object.assign(entry,next)
  if(study()!==s)return
  Object.assign(s,next)
  const w=next.widgets.find(x=>x.id===id)
  if(node?.isConnected)node.querySelector('.rd-lazy').innerHTML=w.type==='markets'?market(w):metrics(w)
 }
 document.addEventListener('change',ev=>{
  if(ev.target.name==='rd-spacing'){
   root.dataset.spacing=ev.target.value
   localStorage.setItem('vox-spacing',ev.target.value)
  }
  const field={'rd-metric':'metric','rd-year':'year','rd-axis':'grouping'}[ev.target.name]
  if(field&&ev.target.closest('.widget'))update(ev.target.closest('.widget').dataset.widget,field,ev.target.value).catch(err=>modal('Unable to save',e(err.message)))
 })
 function palette(axis=dim()){
  const vals=unique(entries(state().items).map(x=>x[axis]))
  modal('Color by',form('rd-palette',select('Dimension','dimension',Object.entries(axes),axis,null)+
   vals.map(v=>field(v,'color:'+v,color(v,axis),'color')).join(''),'Apply colors'))
  document.querySelector('[data-name=rd-palette] select').onchange=ev=>palette(ev.target.value)
 }
 function assign(id){
  const options=unique(state().items.map(x=>x.source)).map(x=>[x,source(x)?.title])
  if(!options.length)return modal('Source context','Link evidence first.')
  id=id||options[0][0]
  const data=record(id)
  modal('Source context',form('rd-tags',select('Source','id',options,id,null)+
   '<p>Study-specific classifications. Leave unsupported fields blank. Language and type come from the source record.</p>'+
   ['subject','publication','locality','scale','community','topic'].map(k=>field(axes[k]||'Topic',k,data[k])).join(''),'Save context'))
  document.querySelector('[data-name=rd-tags] select').onchange=ev=>assign(ev.target.value)
 }
 function tags({id,...data}){
  const s=study()
  return save({...s,regionalTags:{...s.regionalTags,[id]:data}})
 }
 function submit(data){
  const s=study(),colors={...s.palette}
  for(const [key,v] of Object.entries(data))if(key.startsWith('color:'))colors[data.dimension+'|'+key.slice(6)]=v
  return save({...s,dimension:data.dimension,palette:colors})
 }
 function act(a,v,b){
  const items=state().items
  const entry=()=>entries(items.filter(x=>x.id===v))[0]
  switch(a){
   case 'rd-fx':{
    const w=study().widgets.find(x=>x.id===v)
    return modal('Exchange rates',market({...w,currencies:[]},true),'wide')
   }
   case 'rd-map':{
    const map=document.querySelector('.grid .geo')
    map?.scrollIntoView({block:'center'})
    map?.querySelector('[data-act="a-layer"][data-val="Industrial centre"]')?.click()
    return
   }
   case 'rd-jump':{
    document.querySelector('dialog')?.close()
    const target=document.querySelector('.grid .industry')
    target?.scrollIntoView({block:'start'})
    return
   }
   case 'rd-sector':{
    const node=b.closest('.widget'),w=study().widgets.find(x=>x.id===node.dataset.widget)
    node.querySelector('.rd-lazy').innerHTML=render(w,v)
    node.querySelector('.rd-on')?.focus({preventScroll:true})
    return
   }
   case 'rd-interval':return update(b.closest('.widget').dataset.widget,'interval',v)
   case 'rd-palette':return palette()
   case 'rd-assign':return assign(v)
   case 'rd-place':return place(v)
   case 'rd-person':return person(entry())
   case 'rd-directory':return directory()
   case 'rd-institution':return institution(v)
   case 'rd-background':{
    const p=pack.people[v]
    return modal(p.name,button('directory','All people & institutions')+' '+btn('b-open','Biography dossier ⤢','regional:'+v,'outline')+'<p>'+e(p.role)+'</p>'+associations(v)+image(p.image,'rd-thumb')+'<h3>'+e(p.native)+'</h3><p>'+e(p.bio)+'</p><p>'+e(p.tie)+'</p><small>'+e(p.checked)+'</small> '+(p.links||[]).map(([t,u])=>href(u,t)).join(' · '))
   }
   case 'rd-term':return term(entry())
   case 'rd-photo':{
    const p=pack.images[v]
    return modal(p.caption,`<img style="max-width:100%" src="/regional/${e(p.key)}" alt="${e(p.caption)}"><p>${href(p.url,p.credit)} · ${href(p.licenseUrl,p.license)} · scaled JPEG</p>`)
   }
   case 'rd-save':return api('regional-save',{id:v}).then(()=>{b.textContent='Saved';b.disabled=true})
   case 'rd-export':{
    const r=entry(),start=r.excerpt.indexOf(r.term)
    const payload={schema:'vox.gengo.expression/1',surface:r.term,language:r.language,reading:r.termReading||null,
     literal:r.literal,context_note:r.context,origin:{url:r.url,statement:r.id,excerpt:r.excerpt,codepoints:[...r.excerpt.slice(0,start)].length,length:[...r.term].length},review:'provisional'}
    const a=document.createElement('a')
    a.href=URL.createObjectURL(new Blob([JSON.stringify(payload)],{type:'application/json'}));a.download='vox-expression.json';a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),3000)
    return
   }
   case 'rd-facet':case 'rd-all':{
    const w=study().widgets.find(x=>x.id===v)
    const list=entries(a==='rd-all'?state().filter(w):items.filter(x=>meta(x)[dim()]===v)).filter(x=>w?.type!=='correspondents'||x.speaker)
    return modal(a==='rd-all'?'Evidence · '+list.length:v,'<div class="rd-panel">'+list.map(r=>article(r,'correspondents')).join('')+'</div>','wide')
   }
  }
 }
 function pins(points,width){
  const clusters=[]
  points.forEach((p,i)=>{
   const x=+p.lon,y=-p.lat
   let c=clusters.find(c=>Math.hypot(c.x-x,c.y-y)<width/19)
   if(!c){c={x,y,members:[]};clusters.push(c)}
   c.members.push({p,i})
  })
  return clusters.map(({x,y,members})=>{
    const {p,i}=members[0],multi=members.length>1
    const title=members.map(m=>m.p.path).join(' · ')
    const ids=unique(members.map(m=>m.p.source))
    return `<g role="button" tabindex="0" data-act="a-point" data-val="${i}" data-source="${e(ids.join(','))}" aria-label="${e(title)}" transform="translate(${x} ${y}) scale(${width/42})"><title>${e(title)}</title><circle r=".98" stroke="white" stroke-width=".09" fill="${multi?'#17374b':marker(p)}"/><text text-anchor="middle" y=".32" font-size=".87" fill="white">${multi?'+'+members.length:i+1}</text></g>`
  }).join('')
 }
 function overlay(rows){
   const names=unique(rows.map(p=>record(p.source).subject)),s=(study().world?pack.worldSeries?.[study().world]:pack.series)?.find(x=>x.code==='SP.POP.TOTL')
   if(!s||!names.length)return ''
   return `<details class="rd-pop"><summary>Population · 2024 · national context</summary>${names.map(n=>e(n)+' · '+numeric(s.values[n]?.['2024'])).join('<br>')}<br>${href(s.url,'World Bank WDI')} · retrieved ${e(s.at)}</details>`
 }
 return {contributors,tags,pins,overlay,load,active,ribbon,body,editor,act,submit,mount,marker,places,routes,place}
}
