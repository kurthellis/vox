// The desk is a projection of the same sources, maps and passages as the Study boards.
export function newsroom(ui){
 const {state,api,btn,tool,icon,e,link,date,form,field,select,ta,check,modal,notify,empty,queryString}=ui
 const ws=()=>state().ws
 const desk=()=>ws().desk
 const current=()=>state().filters
 const go=(tab='today',data={})=>ui.go('news',{tab,...data})
 const jump=(key,label,cls='textlink')=>btn('n-tab',label,key,cls)
 const lead=(r,label,cls='story-title')=>btn('n-item',e(label),r.id,cls)
 const studyName=id=>ws().studies.find(s=>s.id===id)?.name||id
 const people=id=>ws().people.find(p=>p.id===id)?.name||id
 const mapName=id=>ws().mapping.maps.find(m=>m.id===id)?.title||id
 const tagName=id=>ws().tags.find(t=>t.id===id)?.label||id
 const byId=id=>desk().channels.find(o=>o.id===id)
 const tick=v=>v?new Date(v).toLocaleString('en-US',{month:'short',day:'numeric',year:'numeric',hour:'numeric',minute:'2-digit'}):'Never'
 const day=v=>v?date(v):'Date unknown'
 const scopeNames={evidence:'Extracted observations',challenges:'Challenges & qualifications',overlooked:'The Overlooked',
   questions:'Questions to investigate',interviews:'Interviews & podcasts',leads:'New discoveries',updates:'Updates & corrections',
   queue:'Awaiting review',archive:'Rejected or inaccessible',all:'All records',active:'Active items'}
 const stages=['link','metadata','inspection','text','extracted','reviewed','linked','inaccessible','rejected']
 const factors={topics:'Study subjects and semantic tags',contributors:'Named contributors',channels:'Channel topics',maps:'Existing map statements',questions:'Questions and test variables'}
 const scopeLink=(id,label)=>btn('n-scope',e(label)+' '+icon('arrow',13),id,'desk-more')
 const channelOpts=()=>desk().channels.map(o=>[o.id,o.name])
 const studyOpts=()=>ws().studies.map(s=>[s.id,s.name])
 const watchOpts=()=>desk().watches.filter(o=>o.enabled).map(o=>[o.id,o.name])
 const onList=(key,label,vals,selected=[])=>`<fieldset class="desk-options"><legend>${e(label)}</legend>${vals.map(([id,label])=>
   `<label class="checkbox"><input type="checkbox" name="${e(key)}" value="${e(id)}" ${selected.includes(id)?'checked':''}>${e(label)}</label>`).join('')}</fieldset>`
 const sep=s=>(s||'').split(',').map(x=>x.trim()).filter(Boolean)
 const panel=(label,body,open=false)=>`<details class="fold" ${open?'open':''}><summary>${e(label)}</summary>${body}</details>`
 const query=opts=>api('queue?'+queryString(opts))
 let draft={},busy=false
 const status=r=>{
   if(['corrected','updated','source revision'].includes(r.event))return r.event
   if(r.event==='interpretation'&&['linked','reviewed'].includes(r.stage))return 'New reading'
   if(!r.published)return 'New to Vox'
   const lag=Date.parse(r.discovered)-Date.parse(r.published)
   return lag<0?'Publication dated ahead':lag>7*86400000?'From the archive':'Newly published'
 }
 const meta=r=>`<div class="desk-by">${e(r.publisher)} · ${e(day(r.published))}</div>`
 function trail(r){
    const topics=r.related.tags.slice(0,4).map(id=>btn('tag',e(tagName(id)),id,'chip')).join('')
    const linked=r.placements?.length
    const destinations=(linked?r.placements:r.suggested||[]).slice(0,3)
    const boards=destinations.map(id=>btn('study',e(studyName(id)),id,'desk-study')).join('')
    return `<div class="desk-trail">${topics}${boards?`<div class="study-links"><small>${linked?'In':'Suggested'}</small>${boards}</div>`:''}</div>`
 }
 function article(r,compact=false,scope=''){
   const c=r.claim
   const main=c?.headline||r.title
   const why=(scope==='questions'?r.related.maps.find(m=>m.question.length):null)
   return `<article class="dispatch">
     <div class="desk-line"><span class="desk-kind ${c?'has-text':''}">${e(status(r))}</span><small>${e(r.stage)}</small></div>
     ${lead(r,main)}${meta(r)}
     ${!compact&&c?.explanation?`<p>${e(c.explanation)}</p>`:!compact&&r.summary?`<p>${e(r.summary)}</p>`:''}
     ${why?btn('m-open',e(why.prompt||mapName(why.map)),why.map,'question-match'):''}
     ${!compact?trail(r):''}
     <div class="desk-line desk-foot"><small>${e(r.inspection)}${c?.review?' · '+e(c.review)+' reading':r.stage==='extracted'?' · awaiting review':''}</small>
      ${c?btn('evidence','Passage '+icon('arrow',12),c.id,'textlink'):lead(r,'Inspect','textlink')}</div>
     </article>`
 }
 function mast(tab){
   const info=desk(),tabs=[['today','Overview'],['inbox','Review queue'],['network','Sources'],['watch','Watchlists'],['brief','Briefings'],['history','Activity']]
   return `<div class="desk-heading"><div><div class="desk-kicker">${e(new Date().toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'}))}</div><h1>Newsroom</h1></div>
      <div class="row wrap">${tool('n-options','sliders','Newsroom preferences','','outline')}${btn('n-new',icon('plus',15)+'Add link','','outline')}${btn('n-refresh',icon('feed',15)+'Manual check','','primary')}</div></div>
    <div class="desk-nav">${tabs.map(([id,t])=>jump(id,t,id===tab?'current':'')).join('')}</div>
    <div class="desk-status">${icon('time',14)} Manual only <span>·</span> Last success ${e(tick(info.last))} <span>·</span> ${info.channels.filter(c=>c.enabled).length} active sources</div>`
 }
 async function overview(){
   const info=desk()
   const loads=ws().front||await Promise.all(info.prefs.sections.map(scope=>query({scope,sort:scope==='leads'?'':'relevance',limit:9})))
   delete ws().front
   const sections=info.prefs.sections.map((scope,i)=>({scope,...loads[i]}))
   const top=sections.find(s=>s.items.length)?.items[0]
   const used=new Set(top?[top.id]:[])
   const rows=sections.map(s=>{
     const rs=s.items.filter(i=>!used.has(i.id)).slice(0,2)
     for(const r of rs)used.add(r.id)
     if(!rs.length)return ''
     return `<section class="desk-section"><div class="desk-line"><h3>${e(scopeNames[s.scope])}</h3>${scopeLink(s.scope,'All '+s.total)}</div>
       ${rs.map(r=>article(r,false,s.scope)).join('')}</section>`
   }).join('')
   const watch=info.watches.filter(w=>w.enabled)
   const counts=Object.fromEntries(info.counts.map(r=>[r.stage,r.n]))
   const sidebar=`<section class="desk-sidebar"><div class="desk-line"><h3>On watch</h3>${jump('watch','Manage')}</div>
    ${watch.slice(0,6).map(w=>btn('n-watchopen',icon('arrow',14)+e(w.name),w.id,'watchlink')).join('')||btn('n-watch','Create a watchlist','','textlink')}
    <div class="desk-line desk-subhead"><h3>Review desk</h3>${scopeLink('queue','Open')}</div>
    <div class="desk-meters">${[['metadata','Leads'],['extracted','Extracted'],['reviewed','Accepted']].map(([s,n])=>btn('n-stage',`<b>${counts[s]||0}</b>${n}`,s,'desk-meter')).join('')}</div></section>`
   let hero=''
   if(top){
     hero=`<section class="desk-hero"><div class="desk-kicker">${icon('insight',15)} ${top.claim?'From the evidence':'Discovery lead'} · ${e(status(top))}</div>
       ${lead(top,top.claim?.headline||top.title,'lead-title')}
       <p>${e(top.claim?.explanation||top.summary||'Metadata only. Inspect the original before drawing conclusions.')}</p>
       <div class="row wrap"><b>${e(top.claim?.name||top.byline||top.publisher)}</b> ${e(day(top.published))}</div>
       <div class="desk-line"><span>${e(top.inspection)} ${top.claim?.review?'· '+e(top.claim.review)+' reading':''}</span>
       ${lead(top,'Inspect source →','lead-go')}</div></section>`
   }else{
     const sample=await api('search?minor=1&limit=1')
     hero=`<section class="desk-hero"><div class="desk-kicker">Existing library</div>
      ${sample.items.length?btn('evidence',e(sample.items[0].headline),sample.items[0].id,'lead-title'):btn('n-new','Start with a promising source','','lead-title')}
      <p>No discoveries in these sections yet. Follow a permitted feed or bring a source to the review queue.</p>${jump('network','Choose sources →','lead-go')}</section>`
   }
   const themes=info.stories.slice(0,5).map(s=>btn('n-story',e(s),s,'story-pill')).join('')
   return `<div class="front-page">${hero}${sidebar}</div>
      ${themes?`<div class="story-ribbon"><b>Following</b>${themes}${scopeLink('updates','Updates')}</div>`:''}
      <div class="desk-grid">${rows}</div>`
 }
 function prefs(){
   const p=desk().prefs
   const sections=[...p.sections,...Object.keys(scopeNames).slice(0,6).filter(k=>!p.sections.includes(k))]
   modal('Newsroom preferences',form('n-options',`<h3>Overview widgets</h3><p>Show the sections you use and set their order.</p>
    ${sections.map((k,i)=>`<div class="desk-line">${check(scopeNames[k],'show:'+k,p.sections.includes(k))}
        ${select('Position','order:'+k,sections.map((_,n)=>[n,n+1]),i,null)}</div>`).join('')}
    <h3>Relevance signals</h3>${Object.entries(factors).map(([k,t])=>check(t,k,p[k])).join('')}
    <p>Matches are research leads. Only an explicit interpretation can support or challenge a claim.</p>
    ${onList('quiet','Hide the activity strip in these Studies',studyOpts(),p.quiet)}`,'Save preferences')+
    btn('n-index','Recompute suggestions from the current library','','textlink'),'wide')
 }
 function activity(study){
   const stats=desk().activity.find(s=>s.study===study.id)
   if(desk().prefs.quiet.includes(study.id))return ''
   return `<div class="desk-activity">${btn('n-study',icon('feed',14)+' '+(stats?stats.items+' linked sources · last activity '+day(stats.latest):'See suggested additions'),study.id,'textlink')}
      ${btn('n-hide','Hide',study.id,'textlink')}</div>`
 }
 function choices(f){
   return `<div class="columns">${select('Selection','scope',Object.entries(scopeNames),f.scope||'queue',null)}
     ${select('Related Study','study',studyOpts(),f.study)}${select('Watchlist','watch',watchOpts(),f.watch)}
     ${select('Channel','channel',channelOpts(),f.channel)}${select('Editorial stage','stage',stages,f.stage)}
     ${select('Story','story',desk().stories,f.story)}${select('Activity window','days',[[1,'Day'],[7,'Week'],[30,'Month']],f.days,'Any time')}
     ${select('Order','sort',[['recent','Last activity'],['publication','Publication date'],['relevance','Relevance']],f.sort,null)}</div>`
 }
 async function inbox(f){
    const opts={scope:'queue',limit:12,...f}
    const result=await query(opts)
    const label=f.watch?desk().watches.find(w=>w.id===f.watch)?.name:f.story||scopeNames[opts.scope]
    return `<div class="desk-line"><h2>${e(label)} · ${result.total}</h2>${jump('inbox','Reset')}</div>
     <form class="desk-search" data-name="n-filters">${field('Search records','q',f.q,'search','placeholder="Title, summary, publisher…"')}
      ${panel('Filters · Study, story, watchlist and date',choices(opts))}
      <button class="primary">Apply</button></form>
     <div class="desk-grid">${result.items.map(r=>article(r,false,opts.scope)).join('')}</div>
     ${!result.items.length?empty('No matches. Change the filters or check a source.'):''}
     <div class="row wrap">${result.offset?btn('n-page','Previous',Math.max(0,result.offset-12),'outline'):''}
      ${result.offset+12<result.total?btn('n-page','Next',result.offset+12,'outline'):''}</div>`
 }

 async function inspect(id){
    const ticket=ui.activity()
    const [d,research]=await Promise.all([api('dispatch?id='+encodeURIComponent(id)),api('research-links?item='+encodeURIComponent(id))])
    if(ticket!==ui.activity())return
    draft={d}
    const r=d.related,o=byId(d.channel),p=desk().prefs
    const proposed=new Set()
    const reasons=Object.entries(r.subjects).map(([s,v])=>{
      const why=[...(p.topics?v.tags.map(tagName):[]),...(p.contributors?v.people.map(people):[]),
        ...(p.channels?v.channel.map(t=>'Channel · '+tagName(t)):[])]
      if(!why.length)return ''
      proposed.add(s)
      return `<p>${btn('study',e(studyName(s)),s,'textlink')} · ${e(why.join(', '))}</p>`
    }).join('')
    const ms=r.maps.map(m=>{
      if(!(p.maps&&(m.terms.length||m.anchors.length)||p.questions&&m.question.length))return ''
      if(m.studies.length===1&&m.strength>=4)proposed.add(m.studies[0])
      return `<article class="match">${btn('m-open',e(mapName(m.map)),m.map,'textlink')}
        ${p.maps&&m.terms.length?`<small>Shared terms · ${e(m.terms.join(', '))}</small>`:''}
        ${p.questions&&m.question.length?`<small>${e(m.prompt)}<br>Question or test · ${e(m.question.join(', '))}</small>`:''}
        ${p.maps?m.anchors.map(a=>btn('evidence',e(a.kind)+' · '+e(d.anchors[a.statement]),a.statement,'desk-ref')).join(''):''}</article>`
    }).join('')
    const ready=['extracted','reviewed','linked'].includes(d.stage)&&d.claims.some(c=>!c.method?.startsWith('verbatim / lexical'))
    modal('Source inspection',`<div class="review-sheet">
     <div class="desk-line"><span class="desk-kind">${e(d.stage)}</span>${link(d.url,'Open original')}</div>
     <h2>${e(d.title)}</h2>
     <p>${e(d.byline||d.claims[0]?.name||o?.credit||o?.name||'Attribution unavailable')} · ${e(o?.category||'Manual source')}</p>
     <small>Published ${e(d.published||'date unknown')}<br>Discovered ${e(tick(d.discovered))} · Updated ${e(tick(d.changed))}</small>
     <p>${e(d.summary)}</p>${d.story?btn('n-story',e(d.story),d.story,'story-pill'):''}${d.note?`<p>${e(d.note)}</p>`:''}
     <p class="notice">${e(d.inspection)} · ${e(d.limitation||'Check text availability')}<br>${e(o?.rights||'Check the original source rights before reuse.')}</p>
     <div class="row wrap">${!d.source?d.stage==='inspection'?'':btn('n-inspect','Start inspection',id,'outline'):btn('source','Library source',d.source,'outline')}
        ${btn('n-text',d.source?'Supply extraction or revision':'Supply permitted text',id,'primary')}
        ${btn('n-correct','Correct record',id,'outline')}</div>
     ${d.claims.length?`<h3>Passages and observations</h3>${d.claims.map(c=>`<div class="desk-claim">
       <small>${c.minor?'Overlooked · ':''}${e(c.name||'Unattributed')}${c.uncertain?' · attribution uncertain':''} · ${e(c.method)}</small>
       ${btn('evidence',e(c.headline),c.id,'headline')}<p>${e(c.explanation)}</p>
       ${d.links.filter(x=>x.statement===c.id).map(l=>`<div>${btn('m-cite',e(l.stance)+' · '+e(l.review)+' · '+e(l.title),[l.inquiry,l.id,c.id].join('|'),'textlink')}</div>`).join('')}
       ${btn('m-start','Connect to a map',c.id,'textlink')}</div>`).join('')}`:''}
     ${research.length?panel('Related research',research.map(x=>`<p>${btn('o-open',e(x.title)+' →',x.id,'textlink')} · ${x.runs} returns</p>`).join(''),true):''}
     ${panel('Why this surfaced',`<p>Shared topics and words suggest where to look. They cannot establish support or disagreement.</p>${reasons}${ms}${!ms&&!reasons?'No match under current settings.':''}`,!d.source)}
     ${ready?form('n-accept',onList('dest','Include in Studies',studyOpts(),d.placements.length?d.placements:[...proposed])+
       '<p>Acceptance records your selection. Each interpretation and issue position retains its own review status.</p>','Accept into Studies'):''}
     <div class="row wrap">${['inaccessible','rejected'].includes(d.stage)?btn('n-reopen','Return to queue',id,'outline'):
     btn('n-reject','Reject from queue',id,'outline')+(!d.source?btn('n-inaccessible','Mark inaccessible',id,'outline'):'')}</div>
     ${panel('Revision history and copies',d.history.map(h=>`<article><b>${e(h.event)} · v${h.version}</b><small> ${e(tick(h.at))}</small>
       <p>${e(h.detail.title)} ${e(h.detail.note)}</p>${h.detail.source?btn('source','Inspect saved source',h.detail.source,'textlink'):''}</article>`).join('')+
       d.copies.map(c=>`<p>Possible duplicate · ${link(c.original)} · ${e(tick(c.found))}</p>`).join(''))}
     </div>`,'wide')
 }
 function editRecord(d={}){
    draft={d}
    modal(d.id?'Correct discovery metadata':'Add a discovery',form('n-record',
     (d.id?'<p>Corrections retain the earlier record. Supply a source revision to change the evidence.</p>':
     select('Channel','channel',channelOpts(),null,'Manual')+field('Original URL','url','','url','required'))+
     field('Title','title',d.title,'text','required')+field('Byline or institution','byline',d.byline||'')+
     field('Publication day or ISO timestamp with offset','published',d.published||'')+
     ta('Description','summary',d.summary||'',3)+field('Story · use the same name to group entries','story',d.story||'')+
     ta('Editorial note or access limitation','note',d.note||'',2),d.id?'Save correction':'Add to queue'),'wide')
 }
 function supply(){
    const d=draft.d
    modal('Acquire permitted material',`<h3>${e(d.title)}</h3><p>Paste authorized text, subtitles or a structured agent extraction. ${link('/protocol','Extraction protocol')}</p>`+
      form('n-acquire',select('Format','format',['vox/1','txt','srt','vtt'],null,null)+
        ta('Text or JSON package','body','',7,'required')+field('Speaker for unlabeled text','speaker')+
        field('Rights for plain text or subtitles','rights','Local use only')+
        select('Inspection level','inspection',['Supplied text','Excerpt inspected','Full source inspected'],null,null)+
        check('I have permission to retain this material','permitted')+
        (d.source?check('Keep a new version if the supplied text differs','revision_confirmed'):''),
        'Acquire and inspect'),'wide')
 }
 function network(){
   return `<div class="desk-line"><h2>Source network · ${desk().channels.length}</h2>${btn('n-channel',icon('plus',15)+'Follow source','','primary')}</div>
    <div class="desk-grid">${desk().channels.map(c=>`<article class="dispatch">
     <div class="desk-line"><span class="desk-kind">${e(c.category)}</span>${tool('n-channel','edit','Edit channel',c.id)}</div>
     <h3>${e(c.name)}</h3><small>${e(c.region)} · ${e(c.method)} · ${c.enabled?'Enabled':'Paused'}</small>
     ${c.latest?btn('n-channelitems',e(c.latest),c.id,'desk-ref'):''}
     <small>Last success · ${e(tick(c.success))}</small>
     ${c.problem?`<p class="notice">${e(c.problem)}</p>`:''}
     ${panel('Source details',`<p>${e(c.credit)} · ${e(c.topics.join(', '))}</p><p>${e(c.notes)}</p><p>${e(c.rights)}</p>
       ${link(c.site,'Website')} ${link(c.endpoint,'Endpoint')}<p>${c.cap} items · ${c.minutes} min minimum<br>Next eligible · ${c.retry?e(tick(c.retry)):'Manual'}</p>`)}
     <div class="row wrap">${btn('n-toggle',c.enabled?'Pause':'Enable',c.id,'outline')}
      ${c.due?btn('n-check','Check now',c.id,'primary'):''}${btn('n-channelitems',c.items+' items',c.id,'textlink')}</div></article>`).join('')}</div>`
 }
 function editChannel(c={}){
   draft={c}
   modal(c.id?'Edit source':'Follow a source',form('n-channel',
    field('Name','name',c.name,'text','required')+field('Type · individual, institution, podcast or other','category',c.category||'Publication','text','required')+
    select('Named contributor · leave blank for a channel','person',ws().people.map(p=>[p.id,p.name]),c.person,'No individual')+
    field('Website','site',c.site||'','url')+select('Discovery method','method',['Manual','RSS / Atom','JSON Feed'],c.method,null)+
    field('HTTPS feed endpoint','endpoint',c.endpoint||'','url')+
    field('Public credit','credit',c.credit||'')+field('Geographical coverage','region',c.region||'')+
    field('Topics · comma separated','topics',c.topics?.join(', '))+
    ta('Editorial notes','notes',c.notes||'',2)+ta('Rights and limits','rights',c.rights||'Metadata only. Check rights for text.',2,'required')+
    `<div class="columns">${field('Minimum minutes between checks','minutes',c.minutes||1440,'number','min="15" required')}
    ${field('Items per manual check','cap',c.cap||4,'number','min="1" max="25" required')}</div>`+
    check('Enabled for manual use','enabled',c.enabled!==0)+check('I have permission to read this feed','permitted',!!c.endpoint),'Save source'),'wide')
 }
 function refreshPanel(){
   const due=desk().channels.filter(c=>c.due)
   modal('Manual check',`<p>Choose up to six eligible endpoints for one request each. Only feed metadata is retained. No page scraping, scheduled requests or model calls.</p>`+
    (due.length?form('n-refresh',onList('channel','Available now',due.map(o=>[o.id,o.name])),'Run once'):
      empty('No enabled endpoints are due. Check Sources for the next eligible time.')),'wide')
 }
 async function run(keys){
    if(busy)return
    if(!keys.length||keys.length>6)throw Error('Select one to six channels.')
    busy=true
    const out=[]
    try{
      modal('Checking feeds',`<p>One bounded request per selected source. Closing this window does not repeat a check.</p><div id="progress"></div>`)
      const pending=keys.slice()
      async function worker(){
        while(pending.length){
          const key=pending.shift()
          try{
            const d=await api('check-channel',{id:key})
            out.push([key,d.problem||d.outcome+' · '+d.added+' added, '+d.updated+' updated, '+d.skipped+' repeat · '+d.bytes+' bytes'])
          }catch(err){out.push([key,err.message])}
          const el=document.querySelector('#progress')
          if(el)el.textContent=out.length+' of '+keys.length+' finished'
        }
      }
      await Promise.all([worker(),worker()])
      await ui.reload()
      if(document.querySelector('dialog[open] #progress'))modal('Check complete',out.map(([k,v])=>`<p>${e(byId(k)?.name)} · ${e(v)}</p>`).join('')+jump('inbox','Open queue'))
    }finally{busy=false}
 }

 function watch(){
    return `<div class="desk-line"><h2>Research interests</h2>${btn('n-watch','New watchlist','','primary')}</div>
     <p>Watchlists filter the local collection. Checking a feed is always a separate action.</p>
     <div class="desk-grid">${desk().watches.map(w=>`<article class="dispatch">
      <div class="desk-line"><span class="desk-kind">${w.enabled?'Active':'Paused'}</span>${tool('n-watch','edit','Edit watchlist',w.id)}</div>
      <h3>${e(w.name)}</h3>
      ${Object.entries(w.body).filter(([,v])=>v.length).map(([k,v])=>`<p><b>${e(k)}</b> · ${e(v.map(({tags:tagName,people,channels:id=>byId(id)?.name,maps:mapName,questions:id=>desk().questions.find(q=>q.key===id)?.label||id,studies:studyName})[k]||(v=>v)).join(', '))}</p>`).join('')}
      <div class="row wrap">${w.enabled?btn('n-watchopen','See matches',w.id,'primary'):''}${btn('n-pause',w.enabled?'Pause':'Resume',w.id,'outline')}</div>
     </article>`).join('')}</div>`
 }
 function editWatch(w={}){
   draft={w}
   const rule=w.body||{}
   const values=[['studies',studyOpts()],['maps',ws().mapping.maps.map(m=>[m.id,m.title])],['questions',desk().questions.map(q=>[q.key,q.label])],
      ['channels',channelOpts()],['categories',[...new Set(desk().channels.map(c=>c.category))].map(c=>[c,c])],
      ['people',ws().people.map(p=>[p.id,p.name])],['tags',ws().tags.map(t=>[t.id,t.label])]]
   modal('Watchlist',form('n-watch',field('Name','name',w.name,'text','required')+
    '<p>Match every group you use, with at least one alternative per group. Leave unused groups empty.</p>'+
    field('Phrases · comma separated','terms',rule.terms?.join(', '))+
    values.map(([k,opts])=>panel(k.charAt(0).toUpperCase()+k.slice(1)+' · '+(rule[k]?.length||0),
     onList(k,'Select any',opts,rule[k]))).join('')+check('Active','enabled',w.enabled!==0),'Save watchlist'),'wide')
 }
 async function brief(f){
   const chosen=f.id?await api('brief?id='+encodeURIComponent(f.id)):null
   const spec=chosen?.body||{scope:'evidence',limit:5,sort:'relevance',...f}
   const load=chosen?.snapshot||(await query(spec)).items
   return `<div class="desk-line"><h2>${e(chosen?.name||'Build a briefing')}</h2>${chosen?jump('brief','New briefing'):''}</div>
    <div class="story-ribbon">${desk().briefs.map(b=>btn('n-openbrief',e(b.name),b.id,'story-pill')).join('')}</div>
    ${chosen?`<p>Saved selection · ${e(tick(chosen.updated))} · Revision ${chosen.revision}. Open a headline for the current source record.</p>
       ${btn('n-rebrief','Reuse settings with current evidence',chosen.id,'outline')}`:
     `<form class="brief-form" data-name="n-brief">${choices(spec)}
       <div class="columns">${field('Number of items','limit',spec.limit,'number','min="1" max="30" required')}
       ${field('Save as','name',spec.name||'','text','maxlength="120"')}</div>
       <div class="row"><button class="outline" value="preview">Preview</button><button class="primary" value="save">Save briefing</button></div></form>`}
    <p>Ordered from the available records. Descriptions and readings come from the source record or supplied extraction. Open a passage to see its method.</p>
    <div class="desk-grid">${load.map(r=>article(r,false,spec.scope)).join('')||empty('No matching items. Adjust the window or selection.')}</div>`
 }
 async function history(){
    const records=await api('checks')
    return `<div class="desk-line"><h2>Acquisition activity</h2>${btn('n-recover','Recover interrupted checks','','outline')}</div>
     <p>Latest 100 attempts · Metadata only · No automated model calls</p>
     <section class="desk-section">${records.map(r=>`<div class="run-line">
       <div><b>${e(r.name)}</b><small>${e(tick(r.started))} · ${e(r.outcome)}</small></div>
       <div>${r.seen||0} seen · ${r.added||0} added · ${r.updated||0} updates · ${r.skipped||0} repeated
       <small>${r.elapsed??'—'} ms · ${r.bytes??'—'} bytes received${r.reason?' · '+e(r.reason):''}</small></div></div>`).join('')||empty('No checks yet.')}</section>`
 }
 async function view(f){
    const tab=f.tab||'today'
    const body=await ({today:overview,inbox,network,watch,brief,history})[tab](f)
    return `<div class="newsroom">${mast(tab)}${body}</div>`
 }
 async function rerender(){
    document.querySelector('dialog').close()
    await ui.reload()
 }
 async function review(action,extra={}){
    const d=draft.d
    await api('triage',{id:d.id,version:d.version,action,...extra})
    await rerender()
    notify('Saved · '+action)
 }
 async function act(a,v){
   switch(a){
    case 'n-tab':return go(v)
    case 'n-scope':return go('inbox',{scope:v})
    case 'n-watchopen':return go('inbox',{scope:'active',watch:v,sort:'relevance'})
    case 'n-channelitems':return go('inbox',{scope:'all',channel:v})
    case 'n-study':return go('inbox',{scope:'active',study:v,sort:'relevance'})
    case 'n-story':return go('inbox',{scope:'active',story:v,sort:'publication'})
    case 'n-stage':return go('inbox',{scope:'all',stage:v})
    case 'n-page':return go('inbox',{...current(),offset:+v})
    case 'n-options':return prefs()
    case 'n-hide':await api('desk-prefs',{quiet:[...desk().prefs.quiet,v]});return ui.reload()
    case 'n-item':return inspect(v)
    case 'n-new':return editRecord()
    case 'n-correct':return editRecord(draft.d)
    case 'n-text':return supply()
    case 'n-inspect':document.querySelector('dialog').close();await review('inspect');return inspect(v)
    case 'n-reject':return review('reject')
    case 'n-inaccessible':return review('inaccessible')
    case 'n-reopen':return review('reopen')
    case 'n-channel':return editChannel(byId(v))
    case 'n-toggle':{
      const o=byId(v)
      await api('channel',{...o,enabled:!o.enabled,permitted:true,endpoint:o.endpoint||'',notes:o.notes||'',credit:o.credit||'',region:o.region||''})
      return rerender()
    }
    case 'n-refresh':return refreshPanel()
    case 'n-check':return run([v])
    case 'n-recover':{const out=await api('desk-recover',{});await rerender();return notify(out.recovered+' checks recovered')}
    case 'n-index':{
       let offset=0
       for(let n=0;n<100;n++){
         const result=await api('reindex',{offset})
         offset+=result.count
         if(result.count<100)break
       }
       await rerender();return notify('Updated '+offset+' local suggestions')
    }
    case 'n-watch':return editWatch(desk().watches.find(o=>o.id===v))
    case 'n-pause':{
       const w=desk().watches.find(o=>o.id===v)
       await api('desk-save',{...w,enabled:!w.enabled});return rerender()
    }
    case 'n-openbrief':return go('brief',{id:v})
    case 'n-rebrief':{const b=await api('brief?id='+encodeURIComponent(v));return go('brief',{...b.body,name:b.name+' · update'})}
   }
 }
 async function submit(name,d,f,submitter){
    const raw=new FormData(f)
    const collect=k=>raw.getAll(k)
    if(name==='n-filters')return go('inbox',d)
    if(name==='n-brief'){
       const {name:title,...body}=d
       if(submitter?.value!=='save')return go('brief',d)
       if(!title.trim())throw Error('Name the saved briefing.')
       const saved=await api('desk-save',{name:title,kind:'brief',body})
       await ui.reload()
       return go('brief',{id:saved.id})
    }
    if(name==='n-acquire'){
       const row=draft.d
       const pack=d.format==='vox/1'?JSON.parse(d.body):{source:{title:row.title,author:row.byline,rights:d.rights,
         origin:'Owner supplied',speaker:d.speaker,category:'Transcript'},transcript:d.body,format:d.format}
       const res=await api('acquire',{id:row.id,version:row.version,package:pack,inspection:d.inspection,
          permitted:!!d.permitted,revision_confirmed:!!d.revision_confirmed})
       await rerender()
       await inspect(row.id)
       return notify(res.duplicate?'Matching source found':'Material acquired')
    }
    if(name==='n-record'){
      if(draft.d.id)return review('corrected',d)
      const r=await api('discover',d)
      await rerender()
      return inspect(r.id)
    }
    if(name==='n-accept')return review('accept',{studies:collect('dest')})
    if(name==='n-refresh')return run(collect('channel'))
    if(name==='n-channel'){
       const {id,revision}=draft.c
       await api('channel',{id,revision,...d,topics:sep(d.topics),enabled:!!d.enabled,permitted:!!d.permitted})
    }
    if(name==='n-watch'){
       const {id,revision}=draft.w
       const body=Object.fromEntries(['tags','studies','categories','people','channels','maps','questions'].map(k=>[k,collect(k)]))
       await api('desk-save',{id,revision,kind:'watch',name:d.name,enabled:!!d.enabled,body:{...body,terms:sep(d.terms)}})
    }
    if(name==='n-options'){
       const sections=Object.keys(d).filter(k=>k.startsWith('show:')).map(k=>k.slice(5))
       sections.sort((a,b)=>+d['order:'+a]-d['order:'+b])
       await api('desk-prefs',{sections,quiet:collect('quiet'),...Object.fromEntries(Object.keys(factors).map(k=>[k,!!d[k]]))})
    }
    await rerender()
 }
 return {view,act,submit,activity}
}
