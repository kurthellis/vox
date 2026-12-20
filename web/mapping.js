// Shared rendering and editing for research notebooks and Study instruments.
export const instruments = {
 arguments:['debate','Competing explanations'],tests:['question','Questions and tests'],
 balance:['layout','Support and challenges'],coverage:['people','Source coverage'],
 connections:['link','Concept connections'],claims:['time','Claim timeline'],
 shifts:['chart','Documented changes'],discoveries:['detail','Overlooked connections']
}

export function mapping(ui) {
 const {state,api,btn,tool,icon,e,text,modal,select,ta,field,form,check,queryString,notify,
        group,empty,drill,tagLabel,issue,date,link,who,pin,list,matrix,timeline,go,reload}=ui
 const catalog=()=>state().ws.mapping
 const scoped=()=>catalog().maps.filter(m=>m.studies.includes(state().study.id))
 const get=id=>api('map?id='+encodeURIComponent(id))
 const open=(id,label='Explore map')=>btn('m-open',e(label)+' '+icon('arrow',15),id,'map-open')
 const jump=(id,name)=>btn('evidence',e(name),id,'headline')
 const mapOpts=()=>catalog().maps.map(m=>[m.id,m.title])
 const rubric=v=>catalog().dimensions.find(d=>d.id===v.dimension&&d.version===v.version)
 const options=(m)=>m.threads.map(t=>[t.id,t.title])
 const dot=name=>`<i class="sign ${e(name)}"></i>${e(name)}`
 const story=(r)=>`<div class="map-story">${jump(r.id,r.headline)}<small>${e(r.name||'Unattributed')} · ${date(r.published)}</small></div>`
 const labels=(v)=>v.map(d=>`<div class="dimension"><b>${e(rubric(d)?.label)} · v${d.version}</b>
   ${e(d.value)}<small>${e(rubric(d)?.prompt)}</small></div>`).join('')
 const number=(n,label)=>n+' '+label+(n===1?'':'s')
 const allRows=(refs,rows)=>{const ids=new Set(refs.map(c=>c.statement));return rows.filter(r=>ids.has(r.id))}
 const section=(title,html,show=false)=>`<details class="fold" ${show?'open':''}><summary>${e(title)}</summary>${html}</details>`
 function subset(m,rows) {
   const ids=new Set(rows.map(r=>r.id))
   const citations=m.citations.filter(c=>ids.has(c.statement))
   const threads=m.threads.filter(t=>citations.some(c=>c.thread===t.id))
   return {...m,threads,citations}
 }
 const counts=(m,rows)=>catalog().stances.map(stance=>{
   const refs=m.citations.filter(c=>c.stance===stance)
   return refs.length?drill(dot(stance)+' <b>'+refs.length+'</b>',allRows(refs,rows),'stance',stance+' · links to explanations'):''
 }).join('')
 function changeList(rows) {
   const series=new Map()
   for(const r of rows)if(r.published&&r.speaker&&!r.uncertain)for(const o of r.observations){
     if(o.status!=='expressed')continue
     const key=[r.speaker,o.issue,o.version].join('|')
     if(!series.has(key))series.set(key,[])
     series.get(key).push({r,o})
   }
   const out=[]
   for(const points of series.values()){
     points.sort((a,b)=>a.r.published.localeCompare(b.r.published))
     const days=group(points.map(p=>p.r.published.slice(0,10)))
     if(days.length<2)continue
     const {o,r}=points[0]
     const q=issue(o.issue,o.version)
     out.push(`<article class="shift">${who(r)}${btn('rubric',e(q.proposition)+' · v'+o.version,o.issue+'|'+o.version,'textlink')}
       <div class="trail">${points.map(p=>btn('obs',`<small>${date(p.r.published)}</small><b>${p.o.score>0?'+':''}${p.o.score}${p.o.review==='candidate'?' *':''}</b> ${e(q.rubric[p.o.score])}`,p.o.id,'point')).join('')}</div></article>`)
   }
   return out.join('')||empty('No repeated, dated positions on the same rubric in this selection. Gaps do not imply a change.')
 }
 function coverage(rows){
   const sources=group(rows.map(r=>r.source)), cats=group(rows.map(r=>r.category))
   const named=rows.filter(r=>r.speaker&&!r.uncertain)
   const identities=group(named.map(r=>r.speaker))
   const known=rows.filter(r=>r.published), missing=rows.filter(r=>!r.published)
   return `<div class="measures">${[[sources.length,'sources',rows],[identities.length,'identities',named],[known.length,'dated claims',known]].map(([n,label,rs])=>drill(`<b>${n}</b>${label}`,rs,'measure',label)).join('')}</div>
     <small>Distinct sources by type · ${rows.length} statements. Shared publishers may repeat.</small>
     ${cats.map(name=>{const rs=rows.filter(r=>r.category===name);return {name,rs,n:group(rs.map(r=>r.source)).length}})
       .sort((a,b)=>b.n-a.n).map(({name,n,rs})=>drill(`<span>${e(name)}</span><i style="width:${100*n/sources.length}%"></i><b>${n}</b>`,rs,'coveragebar',name+' · distinct sources')).join('')}
     ${missing.length?drill('Missing dates · '+missing.length,missing,'textlink','Undated claims'):''}`
 }
 function network(rows){
   const hubs=new Map()
   for(const r of rows)for(const t of r.tags){if(!hubs.has(t))hubs.set(t,[]);hubs.get(t).push(r)}
   const [hub,rs]=[...hubs].sort((a,b)=>b[1].length-a[1].length)[0]||[]
   if(!hub)return empty('No shared topics yet.')
   const branches=[...hubs].filter(([id])=>id!==hub).map(([id,other])=>[id,other.filter(r=>r.tags.includes(hub))])
    .filter(([,hits])=>hits.length).sort((a,b)=>b[1].length-a[1].length).slice(0,6)
   return `<div class="tree">${drill(e(tagLabel(hub))+' · '+rs.length,rs,'rootnode',tagLabel(hub))}
     <div>${branches.map(([id,other])=>drill(e(tagLabel(id))+' <b>'+other.length+'</b>',other,'branch',tagLabel(hub)+' × '+tagLabel(id))).join('')}</div></div>
     <small>Shared statements with the most frequent topic. Co-occurrence alone does not explain why.</small>`
 }
 function discoveries(rows){
   const rest=rows.filter(r=>r.minor)
   const first=new Set(), leaders=[], others=[]
   for(const r of rest){const id=r.speaker||r.source;(first.has(id)?others:leaders).push(r);first.add(id)}
   return [...leaders,...others].slice(0,4).map(r=>{
     const ids=state().ws.sources.find(s=>s.id===r.source)?.studies?.split(',')||[]
     const studies=state().ws.studies.filter(s=>ids.includes(s.id)&&s.id!==state().study.id)
     return `<article class="finding">${story(r)}${studies.map(s=>btn('study',e(s.name),s.id,'nextstudy')).join('')}</article>`
   }).join('')+(rest.length?drill('All '+rest.length+' details',rest,'textlink','Overlooked evidence'):empty('No incidental details in this selection.'))
 }
 function balance(links,hits){
   const entries=catalog().stances.map(stance=>[stance,links.filter(c=>c.stance===stance)]).filter(([,list])=>list.length)
   const objection=links.find(c=>c.stance==='challenges')||links.find(c=>c.stance==='qualifies')
   const point=objection&&hits.find(r=>r.id===objection.statement)
   return `<div class="support-bar">${entries.map(([stance,refs])=>
     `<div style="flex:${refs.length}">${drill(`<span>${refs.length}</span>`,allRows(refs,hits),'segment '+stance,stance+' · '+refs.length)} </div>`).join('')}</div>
     <div class="bar-key">${entries.map(([stance,refs])=>`<span>${dot(stance)} ${refs.length}</span>`).join('')}</div>
     ${point?`<div class="bar-lead"><small>${objection.stance==='challenges'?'Challenge':'Qualification'}</small> ${jump(point.id,point.headline)}</div>`:''}`
 }
 function widget(w,rows){
   if(!rows.length)return empty('No statements match this selection.')
   const matches=state().results.maps.filter(m=>w.map?m.id===w.map:m.studies.includes(state().study.id))
     .map(m=>subset({...m,citations:m.citations.filter(c=>(!w.stance||w.stance===c.stance)&&(!w.assessment||w.assessment===c.review)&&(!w.role||w.role===c.kind))},rows)).filter(m=>m.citations.length)
   if(w.map)rows=allRows(matches.flatMap(m=>m.citations),rows)
   if(!rows.length)return empty('No linked evidence matches these filters.')
   switch(w.type){
    case 'claims':return `<div class="chronicle">${rows.slice().sort((a,b)=>(a.published||'9999').localeCompare(b.published||'9999')).slice(0,24).map(r=>`<article><small>${e(r.kind)}</small>${story(r)}</article>`).join('')}</div>`+drill('All '+rows.length+' statements',rows,'textlink','Selected claims')
    case 'shifts':return changeList(rows)
    case 'coverage':return coverage(rows)
    case 'connections':return network(rows)
    case 'discoveries':return discoveries(rows)
   }
   if(!matches.length)return empty('No mapped evidence in this selection.')+btn('view','Go to maps','maps','textlink')
   return matches.map(m=>`<div class="mini-map">${open(m.id,w.type==='balance'&&w.map?'See full map':m.title)}
    ${m.threads.map(t=>{
      const citations=m.citations.filter(c=>c.thread===t.id)
      const hits=allRows(citations,rows)
      if(w.type==='tests')return t.question?`<article><b>${e(t.question)}</b><p>${e(t.test)}</p><small>${e(t.variables)}</small>${drill('Evidence',hits,'textlink',t.title)}</article>`:''
      return `<article>${drill(e(t.title),hits,'thread-name',t.title)}
        ${w.type==='balance'?balance(citations,hits):`<p>${e(t.body)}</p><div class="stances">${counts({citations},hits)}</div>`}</article>`
    }).join('')}<small>Interpretive links by role. One statement may appear under several explanations.</small></div>`).join('')
 }
 function filters(v,isWidget){
   return select('Research map','map',!isWidget&&state().view==='maps'?scoped().map(m=>[m.id,m.title]):mapOpts(),v.map)+select('Interpretation','assessment',['candidate','reviewed'],v.assessment)
    +select('Argument role','role',catalog().roles,v.role)+select('Relationship','stance',catalog().stances,v.stance)
    +select('Evidence focus','minor',[['1','Incidental only']],v.minor)
 }
 function strip(){
   const ms=scoped()
   return ms.length?`<div class="map-strip">${icon('link',17)}<b>Research map</b>${open(ms[0].id,ms[0].title)}${ms.length>1?btn('view','All '+ms.length,'maps','more-maps'):''}</div>`:''
 }

 function citation(c,rows,id){
   const r=rows.find(r=>r.id===c.statement)
   if(!r)return ''
   const peer=c.counterpart&&rows.find(other=>other.id===c.counterpart)
   return `<article class="evidence-card ${e(c.stance)}">
    <div class="row wrap"><span class="stance">${dot(c.stance)}</span><small>${e(c.kind)} · ${e(c.review)}</small><div class="spacer"></div>${pin(r)}</div>
    ${jump(r.id,r.headline)}
    <div class="row wrap">${who(r)}<small>${date(r.published)}</small></div>
    <p class="why"><b>Reading</b> ${e(c.why)}</p>
    ${peer?`<div class="peer">${icon('link',14)} ${e(c.tie)} ${jump(peer.id,peer.headline)}</div>`:c.outside_selection?'<small>Linked statement outside selection</small>':''}
    ${section('Evidence & dimensions',`<q>${e(r.excerpt)}</q><p>${e(r.explanation)}</p>${link(r.url,r.title)}
      ${r.observations.map(o=>btn('obs',e(issue(o.issue,o.version)?.proposition)+' · '+e(o.score??o.status)+' · v'+o.version,o.id,'textlink')).join('')}
      ${labels(c.values)}`)}
    ${btn('m-cite','Edit reading',id+'|'+c.id+'|'+r.id,'edit-reading')}</article>`
 }
 function view(doc,rows,result,filters) {
   const ms=scoped()
   const m=result.maps.find(a=>a.id===doc?.id)
   const refs=m?.citations||[]
   const hits=allRows(refs,rows)
   const full=!!filters.whole
   const narrowed=Object.keys(filters).some(k=>!['whole','map'].includes(k))||result.partial
   const tabs=`<div class="m-nav row wrap">${ms.map(a=>btn('m-open',e(a.title),a.id,a.id===doc?.id?'map-tab selected':'map-tab')).join('')}
   ${btn('m-new',icon('plus',15)+'New map','','outline')}${btn('m-dims','Dimensions','','outline')}</div>`
   if(!doc)return tabs+empty('Create a research question, then connect statements from this Study.')
   const attributed=hits.filter(r=>r.speaker&&!r.uncertain)
   const hidden=group(doc.citations.map(c=>c.statement)).length-hits.length
   const lanes=doc.threads.filter(t=>!narrowed||refs.some(c=>c.thread===t.id))
   const query=queryString({...filters,format:'map',map:doc.id,study:full?'':state().study.id})
   return tabs+`<section class="map-cover"><div class="weave" aria-hidden="true">${weave()}</div>
    <div class="overline">Argument map · ${full?'Across studies':'This study'} · Revision ${doc.revision}</div>
    <h2>${e(doc.title)}</h2><p>${e(doc.summary)}</p>
    ${doc.research?.length?`<div class="o-returns"><strong>Observatory · ${doc.research.length} linked</strong>${doc.research.map(r=>`<div>${btn('o-open',e(r.title)+' →',r.id,'textlink')} <small>${e(r.status)} · ${r.runs} returns</small>${r.finding?`<p>${e(r.finding)}</p>`:''}</div>`).join('')}</div>`:''}
    <div class="map-counts">${drill(number(hits.length,'statement'),hits,'',doc.title)}
     ${drill(number(group(hits.map(r=>r.source)).length,'source'),hits,'','Distinct sources')}
     ${drill(number(group(attributed.map(r=>r.speaker)).length,'contributor'),attributed,'','Contributing identities')}
    </div></section>
    <div class="map-controls row wrap">
    ${btn('m-scope',full?'Only this Study':hidden&&!narrowed?'Across Studies · '+hidden+' more':'Across Studies',doc.id,'outline')}
    ${btn('m-explain',icon('plus',15)+'Explanation',doc.id,'outline')}
    ${btn('m-pick',icon('link',15)+'Connect evidence',doc.id,'primary')}
    ${btn('m-edit','Edit map & notes',doc.id,'outline')}
    ${tool('m-log','time','Map revisions',doc.id)}
    ${hits.length?`<a download class="map-download" href="/api/export?${e(query)}">${icon('download',15)}Export selection</a>`:''}
    </div>
    ${doc.notes?`<div class="map-notes">${section('Research notebook',`<p>${text(doc.notes)}</p>${btn('m-edit','Edit notebook',doc.id,'textlink')}`)}</div>`:''}
    <div class="map-hint">Explanations and links are interpretations. Open a headline for the original passage. Counts overlap when evidence informs several explanations. Filters narrow evidence and leave the notebook intact.</div>
    ${lanes.length?`<div class="lanes">${lanes.map(t=>{
       const links=refs.filter(c=>c.thread===t.id)
       return `<section class="lane">
         <div class="lane-head"><div class="row"><div class="overline">Explanation</div><div class="spacer"></div>${tool('m-explain','more','Edit explanation',doc.id+'|'+t.id)}</div>
         <h3>${e(t.title)}</h3><p>${text(t.body)}</p>
         ${t.assumption?`<div class="assume"><b>Assumes</b> ${e(t.assumption)}</div>`:''}
         ${t.test||t.question?section('Open question & test',`<strong>${e(t.question)}</strong><p>${text(t.test)}</p><small>${e(t.variables)}</small>`):''}
         <div class="stances">${counts({citations:links},hits)}</div></div>
         ${links.map(c=>citation(c,hits,doc.id)).join('')||empty('No linked evidence in this view.')}
         ${btn('m-pick',icon('plus',15)+'Connect evidence',doc.id+'|'+t.id,'textlink')}
       </section>`
    }).join('')}</div>`:empty(doc.threads.length?'No mapped statements meet these filters.':'Use + Explanation to write the first hypothesis.')}
    ${hits.length?`<div class="map-lower"><div>${section('Source coverage',coverage(hits))}</div><div>${section('Claims over time',widget({type:'claims'},hits))}</div></div>`:''}`
 }
 function weave(){
   return `<svg viewBox="0 0 360 200" fill="none" stroke="currentColor">${[0,1,2,3,4,5,6,7,8].map((_,i)=>`<path d="M0 ${19*i+15} C145 ${35-i*4} 175 ${270-i*15} 360 ${18*i+15}" opacity="${.34+i*.06}"/>`).join('')}
   ${[[59,39],[134,85],[246,126],[304,77],[233,46]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="15" opacity=".4"/><circle cx="${x}" cy="${y}" r="4" fill="currentColor"/>`).join('')}</svg>`
 }
 function related(r,out){
   return `<div class="map-related">
     <div class="row wrap">${btn('m-start',icon('link',16)+'Connect to map',r.id,'primary')}
      <a download href="/api/export?format=map&id=${encodeURIComponent(r.id)}" class="map-download">Export claim</a></div>
     ${out.interpretations.map(c=>`<article>${open(c.inquiry,c.title)}
       <p>${c.statement!==r.id?'<small>Linked claim · </small>':''}${dot(c.stance)} <b>${e(c.explanation)}</b> · ${e(c.review)}</p><p>${e(c.why)}</p>
       ${c.other?`<div class="peer">${e(c.statement===r.id?c.tie:'Incoming · '+c.tie)} ${jump(c.other,c.other_title)}</div>`:''}
       ${c.statement===r.id?labels(c.values)+btn('m-cite','Edit reading',c.inquiry+'|'+c.id+'|'+r.id,'textlink'):''}</article>`).join('')}
     ${out.related.length?section('Across the library · shared topics',`<small>Suggestions from shared tags. No support or disagreement is implied.</small>`+
       out.related.map(t=>`<div class="neighbor">${jump(t.id,t.headline)}<small>${e(t.name)} · ${t.tags.map(k=>e(tagLabel(k))).join(' · ')}</small></div>`).join('')):''}
   </div>`
 }
 async function profile(id,question=''){
    const ticket=ui.activity()
    const result=await api('search?person='+encodeURIComponent(id)),rows=result.items
    if(ticket!==ui.activity()||!rows.length)return
    const r=rows.find(x=>x.organization)||rows[0]
    const positions=rows.flatMap(x=>x.observations)
    const qs=group(positions.map(o=>o.issue+'|'+o.version))
    const mine=question||qs[0]
    const peers=mine?await api('search?'+queryString({issue:mine.split('|')[0],version:mine.split('|')[1]})):null
    if(ticket!==ui.activity())return
    const sources=group(rows.map(r=>r.source))
    const ideas=result.maps.map(m=>`<article>${open(m.id,m.title)}
      ${m.citations.map(c=>`<p>${dot(c.stance)} ${e(m.threads.find(t=>t.id===c.thread).title)} · ${e(c.review)}</p>
         ${jump(c.statement,rows.find(r=>r.id===c.statement).headline)}${labels(c.values.filter(v=>v.dimension==='mechanism'))}`).join('')}</article>`).join('')
    const forecasts=rows.filter(x=>x.kind==='forecast'||result.maps.some(m=>m.citations.some(c=>c.statement===x.id&&c.kind.includes('prediction'))))
    const roles=group(rows.map(x=>x.kind))
    modal(r.name||'Unattributed',`<div class="intellectual">
      <small>Across the library · ${r.role?e(r.role)+' · '+e(r.organization)+' · '+date(r.published)+' '+link(r.evidence,'Context'):'Recorded statements only'}</small>
      <div class="profile-tally">${rows.length} statements · ${sources.length} sources · ${positions.length} issue observations${result.partial?' · first page only':''}</div>
      ${sources.length<2||positions.length<2?'<p class="notice">Sparse record. Missing statements imply no position. A professional role does not verify a claim.</p>':''}
      ${section('Subjects and claim types',network(rows)+roles.map(k=>{
       const rs=rows.filter(x=>x.kind===k)
       return drill(`<span>${e(k)}</span><i style="width:${rs.length/rows.length*100}%"></i><b>${rs.length}</b>`,rs,'coveragebar',k)
      }).join(''),true)}
      ${section('Public positions in this corpus',matrix(rows)+timeline(rows),!!positions.length)}
      ${peers?section('Compare on one question',qs.map(q=>btn('m-compare',e(issue(...q.split('|')).proposition)+' · v'+q.split('|')[1],id+'|'+q,q===mine?'primary':'outline')).join('')+matrix(peers.items)+(peers.partial?'<small>First page only</small>':''),!!question):''}
      ${section('Documented changes',changeList(rows))}
      ${section('Explanations and mechanisms',ideas||empty('No map readings for this identity.'))}
      ${section('Predictions · '+forecasts.length,list(forecasts,true))}
      ${section('Incidental observations',discoveries(rows))}
      ${section('All statements · '+result.total,list(rows))}
    </div>`,'wide')
    if(question)document.querySelector('dialog [data-act="m-compare"].primary')?.scrollIntoView({block:'center'})
 }

 let draft=null, picker=0
 const remembered=()=>localStorage.getItem('map.'+state().study.id)
 function choose(){
   const ms=scoped()
   const id=state().filters.map||remembered()
   return ms.find(m=>m.id===id)?.id||ms[0]?.id
 }
 async function loadDoc(){
   const id=choose()
   if(!id)return null
   const [doc,research]=await Promise.all([get(id),api('research-links?map='+encodeURIComponent(id))])
   return {...doc,research}
 }
 async function navigate(id,scope){
   const m=catalog().maps.find(m=>m.id===id)
   if(!m)return notify('Map unavailable. Reload the workspace.',true)
   const sid=m.studies.includes(state().study.id)?state().study.id:m.studies[0]
   localStorage.setItem('map.'+sid,id)
   const current=state()
   const {map,offset,...keep}=['maps','board'].includes(current.view)&&sid===current.study.id?current.filters:{}
   if(scope===true)keep.whole='1'
   if(scope===false)delete keep.whole
   await ui.openStudy(sid,keep)
 }
 function editMap(m,sid){
    draft={m,sid}
    modal(m.id?'Edit map & research notebook':'New research map',form('m-map',
      field('Research question','title',m.title,'text','required maxlength="200"')+ta('Working synthesis · interpretation','summary',m.summary)+
      (!m.id?field('First explanation','idea','','text','required maxlength="180"'):'')+
      ta('Research notebook · private, excluded from exports','notes',m.notes,6)+
      `<fieldset class="destinations"><legend>Studies</legend>${state().ws.studies.map(s=>check(s.name,'dest',m.studies.includes(s.id)).replace('type="checkbox"',`type="checkbox" value="${e(s.id)}"`)).join('')}</fieldset>`,
      'Save map'),'wide')
 }
 function explain(m,tid){
    const t=m.threads.find(t=>t.id===tid)||{}
    draft={m,tid}
    modal(tid?'Edit explanation':'Add explanation',form('m-thread',
      field('Explanation','title',t.title,'text','required maxlength="180"')+ta('How could this work?','body',t.body)+
      ta('Assumptions · researcher interpretation','assumption',t.assumption,2)+ta('Open research question','question',t.question,2)+
      ta('Possible test and alternative explanations','test',t.test,3)+field('Relevant variables and units','variables',t.variables),
      'Save explanation'),'wide')
 }
 function dims(d={}){
   draft={d}
   const latest=new Map()
   for(const v of catalog().dimensions)if(!latest.has(v.id))latest.set(v.id,v)
   modal('Analytical dimensions',`<p>Describe one assertion at a time. Leave anything unexpressed blank. Use the issue registry for ordinal positions.</p>
     ${form('m-dimension',field('Dimension name','label',d.label,'text','required maxlength="90"')+ta('Definition and interpretation rule','prompt',d.prompt,2)+
      ta('Choices · one per line, leave empty for text','choices',d.choices?.join('\n'),3),d.id?'Append version '+(d.version+1):'Add dimension')}
     ${[...latest.values()].map(v=>section(v.label+' · v'+v.version,`<p>${e(v.prompt)}</p><small>${e(v.choices.join(' · '))}</small>${btn('m-version','New version',v.id,'textlink')}`)).join('')}`,'wide')
 }
 async function cite(m,cid,sid,tid){
   if(!m.threads.length)return explain(m)
   const c=m.citations.find(x=>x.id===cid)||{}
   const row=await api('statement?id='+encodeURIComponent(sid))
   const others=group(m.citations.map(l=>l.statement)).filter(k=>k!==sid)
   const titles=others.length?(await api('map-evidence?id='+encodeURIComponent(m.id))).filter(r=>others.includes(r.id)):[]
   draft={m,sid,cid,source:row.source}
   const values=new Map((c.values||[]).map(v=>[v.dimension,v]))
   const instruments=new Map()
   for(const d of catalog().dimensions)if(!instruments.has(d.id)){
     const v=values.get(d.id)
     instruments.set(d.id,v?rubric(v):d)
   }
   const controls=[...instruments.values()].map(d=>{
     const value=values.get(d.id)?.value,key='dim:'+d.id+':'+d.version
     return `<div>${d.choices.length?select(d.label,key,d.choices,value,'Unrecorded'):field(d.label,key,value)}
         <small>v${d.version} · ${e(d.prompt)}</small></div>`
   }).join('')
   modal(cid?'Edit interpretation':'Connect evidence',`<h3>${e(row.headline)}</h3><p>${e(row.name)} · ${date(row.published)} · ${link(row.url)}</p><blockquote>${e(row.quote)}</blockquote>
    ${form('m-citation',select('Explanation','thread',options(m),c.thread||tid,null)+
     `<div class="columns">${select('Relation to explanation','stance',catalog().stances,c.stance||'context',null)}
        ${select('Role of the claim','kind',catalog().roles,c.kind||'observation',null)}</div>`+
     ta('Why does this statement matter?','why',c.why,3,'required')+
     `<div class="columns">${select('Link to another statement','tie',catalog().ties,c.tie,'None')}
      ${select('Other mapped claim','counterpart',titles.map(o=>[o.id,o.headline]),c.counterpart,'None')}</div>`+
     section('Dimensions · conditions, timing and scope',`<div class="columns">${controls}</div>`,!!values.size)+
     check('I reviewed this interpretation against the original passage','reviewed',c.review==='reviewed'),
     'Save reading')}
     ${cid?btn('m-detach','Remove this link',m.id+'|'+cid,'danger'):''}`,'wide')
 }
 async function pick(id,tid){
    const m=await get(id)
    if(!m.threads.length)return explain(m)
    modal('Find evidence',`<p>${e(m.title)} · Search across the library.</p>
      <input type="search" id="map-search" placeholder="Search a topic or phrase" aria-label="Find evidence">
      <div id="map-results" data-map="${e(id)}" data-thread="${e(tid||'')}"></div>`,'wide')
    await search('')
 }
 async function search(q){
    const ticket=++picker
    const box=document.querySelector('#map-results')
    const out=await api('search?'+queryString({q,limit:25}))
    if(!box||ticket!==picker)return
    box.innerHTML=`<small>${out.total} matches · up to 25 shown</small>`+out.items.map(r=>
     `<div class="map-pick">${btn('m-cite',e(r.headline),[box.dataset.map,'',r.id,box.dataset.thread].join('|'),'headline')}
      <small>${e(r.name)} · ${date(r.published)} · ${e(r.kind)}</small></div>`).join('')
 }
 async function saveMap(m,follow='',source=''){
    const saved=await api('map',m)
    const sid=saved.studies.includes(state().study.id)?state().study.id:saved.studies[0]
    localStorage.setItem('map.'+sid,saved.id)
    const outside=source&&!state().ws.sources.find(s=>s.id===source)?.studies?.split(',').includes(sid)
    const whole=outside||state().filters.whole
    await ui.refreshMap(sid,whole)
    if(follow)await cite(saved,'',follow)
    else notify('Map saved · revision '+saved.revision)
 }
 async function act(a,v){
    const [key,tid,sid,thread]=v.split('|')
    switch(a){
     case 'm-open':return navigate(v)
     case 'm-scope':return navigate(v,!state().filters.whole)
     case 'm-new':return editMap({studies:[state().study.id],threads:[],citations:[]},v)
     case 'm-edit':return editMap(await get(key))
     case 'm-log':{
       const log=await api('map-history?id='+encodeURIComponent(key))
       return modal('Notebook history',log.map(h=>btn('m-revision','Revision '+h.revision+' · '+date(h.updated),key+'|'+h.revision,'textlink')).join(''))
     }
     case 'm-revision':{
       const old=await api('map?id='+encodeURIComponent(key)+'&revision='+tid)
       return modal('Saved revision '+old.revision,`<h3>${e(old.title)}</h3><p>${text(old.summary)}</p><p>${text(old.notes)}</p>
         ${old.threads.map(t=>section(t.title,`<p>${text(t.body)}</p><p>${text(t.test)}</p>`)).join('')}
         ${section('All fields',`<pre>${e(JSON.stringify(old,null,2))}</pre>`)}`,'wide')
     }
     case 'm-explain':return explain(await get(key),tid)
     case 'm-dims':return dims()
     case 'm-version':return dims(catalog().dimensions.find(d=>d.id===key))
     case 'm-pick':return pick(key,tid)
     case 'm-start':return modal('Choose a research question',mapOpts().map(([id,name])=>btn('m-cite',e(name),id+'||'+key,'map-select')).join('')+btn('m-new','Create a map',key,'primary'))
     case 'm-cite':return cite(await get(key),tid,sid,thread)
     case 'm-detach':{
       const {m}=draft
       return modal('Remove interpretation?',form('m-remove','<p>The statement stays in the library and earlier revisions remain available.</p>','Remove interpretation'))
     }
     case 'm-compare':return profile(key,tid+'|'+sid)
    }
 }
 async function submit(name,data,f){
   const {m,tid,sid,cid,d}=draft
   if(name==='m-dimension'){
     const {choices,...rest}=data
     await api('dimension',{...rest,choices:choices.split('\n').map(s=>s.trim()).filter(Boolean),...(d.id?{id:d.id,version:d.version+1}:{})})
     await reload()
     return dims()
   }
   const next=structuredClone(m)
   if(name==='m-map'){
     const {title,summary,notes,idea}=data
     Object.assign(next,{title,summary,notes,studies:new FormData(f).getAll('dest')})
     if(!m.id)next.threads.push({title:idea})
     return saveMap(next,sid)
   }
   if(name==='m-thread'){
     if(tid)Object.assign(next.threads.find(t=>t.id===tid),data)
     else next.threads.push(data)
   }
   if(name==='m-citation'){
     const {thread,stance,kind,why,counterpart,tie}=data
     const values=Object.entries(data).filter(([k,v])=>k.startsWith('dim:')&&v.trim()).map(([k,value])=>{
       const [,dimension,version]=k.split(':')
       return {dimension,version:+version,value}
     })
     const ref={statement:sid,thread,stance,kind,why,counterpart,tie,values,review:data.reviewed?'reviewed':'candidate'}
     if(cid)Object.assign(next.citations.find(c=>c.id===cid),ref)
     else next.citations.push(ref)
   }
   if(name==='m-remove')next.citations=next.citations.filter(c=>c.id!==cid)
   return saveMap(next,'',name==='m-citation'?draft.source:'')
 }
 return {view,filters,widget,strip,loadDoc,profile,related,act,submit,search,choose}
}
