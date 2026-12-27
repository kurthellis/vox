import {definitions} from './words.js'
import {regional,kinds as regionalTypes} from './regional.js'
import {atlas,instruments as atlasTypes} from './atlas.js'
import {publicPulse} from './pulse.js'
import {observatory} from './observatory.js'
import {newsroom} from './newsroom.js'
import {mapping,instruments} from './mapping.js'
import {biography} from './bio.js'
import {cartography} from './carto.js'
import {language} from './lang.js'
import {journeys} from './journey.js'
import {economics} from './economy.js'
import {historicalAtlas} from './histatlas.js'
import {institutions} from './inst.js'
import {instruments as suite,instrumentOf,bus} from './instruments.js'
const $ = (sel,root=document) => root.querySelector(sel)
const dialog = $('dialog'), area = $('#content')
const e = v => String(v??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]))
const paths = {
 globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2c-6 6-6 14 0 20 6-6 6-14 0-20',
 chip:'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3',
 chart:'M3 3v18h18M6 15l5-6 4 3 6-8M16 4h5v5',
 book:'M3 4h6l3 2 3-2h6v15h-6l-3 2-3-2H3zM12 6v15',
 library:'M4 4v16M8 4v16m5-16v16m3-15 5 14', pin:'M6 3h12l-2 2v5l4 4H4l4-4V5zM12 14v8',
 tag:'M3 3h9l10 10-9 9L3 12zM8 7a1 1 0 1 0 0 2 1 1 0 1 0 0-2',
 plus:'M5 12h14M12 5v14',search:'M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0M16 16l6 6',
 more:'M5 12a.65.65 0 1 0 .1 0m7 0a.65.65 0 1 0 .1 0m7 0a.65.65 0 1 0 .1 0',
 layout:'M3 3h8v8H3zM15 3h6v8h-6zM3 15h8v6H3zM15 15h6v6h-6z',
 sliders:'M3 7h5m4 0h9M3 17h11m4 0h3M8 4h4v6H8zM14 14h4v6h-4z',
 moon:'M21 14a9 9 0 0 1-11-11A9.5 9.5 0 1 0 21 14Z',sun:'M17 12a5 5 0 1 0-10 0 5 5 0 1 0 10 0M3 12H1m22 0h-2M12 1v2m0 18v2M4 4l2 2m12 12 2 2M20 4l-2 2M6 18l-2 2',
 arrow:'M5 12h14m-6-6 6 6-6 6',next:'m9 6 6 6-6 6',back:'m15 6-6 6 6 6',
 insight:'M3 5h7v8l-5 6H3l3-7H3zM14 5h7v8l-5 6h-2l3-7h-3z',
 detail:'M9 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2zM19 2v5m-2.5-2.5h5M18 15v6m-3-3h6',
 feed:'M3 4h14v14a2 2 0 0 0 4 0V8h-4M3 4v14q0 2 2 2h14M7 8h6m-6 4h6m-6 4h3',
 note:'M5 3h14v12l-6 6H5zM13 21v-6h6M9 8h6M9 11h5',close:'M5 5l14 14M19 5 5 19',
 question:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M9 9a3 3 0 1 1 4 3l-1 2m0 3v.1',
 time:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2',
 db:'M3 6a9 3 0 1 0 18 0 9 3 0 1 0-18 0M3 6v12a9 3 0 1 0 18 0V6M3 12a9 3 0 1 0 18 0',
 check:'m4 12 5 5L20 6',edit:'M4 16 17 3l4 4L8 20l-5 1zM14 6l4 4',
 link:'M14 4h6v6M20 4 9 15M10 5H4v15h15v-6',
 upload:'M12 16V3m-5 5 5-5 5 5M3 15v5h18v-5',download:'M12 3v13m-5-5 5 5 5-5M3 16v5h18v-5',
 menu:'M3 6h18M3 12h18M3 18h18',debate:'M3 7h18l-4-4m4 14H3l4 4',
 people:'M15 21v-2a6 6 0 0 0-12 0v2M13 7a4 4 0 1 0-8 0 4 4 0 1 0 8 0M17 4q6 3 0 7m0 3q5 1 5 7',
 grip:'M8 5h.2m0 7H8m0 7h.2M16 5h.2m0 7H16m0 7h.2'
}
const icon=(k,size=18)=>`<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${['grip','more'].includes(k)?3:1.75}" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[k]||paths.book}"/></svg>`
const btn=(action,html,val='',cls='',title='')=>`<button type="button" data-act="${action}" data-val="${e(val)}" class="${cls}" ${title?`aria-label="${e(title)}" title="${e(title)}"`:''}>${html}</button>`
const tool=(a,i,title,v='',cls='')=>btn(a,icon(i),v,"tool "+cls,title)
const group=arr=>[...new Set(arr.filter(Boolean))]
const amount=(n,unit)=>n+' '+unit+(n===1?'':'s')
const date=s=>s?new Date(s.slice(0,10)+'T12:00:00Z').toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'}):'Date unknown'
const time=ms=>ms==null?'':new Date(ms).toISOString().slice(11,23)
const queryString=obj=>new URLSearchParams(Object.entries(obj).filter(([,v])=>v!==undefined&&v!==null&&v!==''))
// Records that live in another local application open at its present address, not at the port of the day they were cited.
const LOCAL=[[/^http:\/\/127\.0\.0\.1:9171\/#?(.*)$/,'scriptorium'],[/^http:\/\/127\.0\.0\.1:90\d\d\/(?:composer\/)?#?(.*)$/,'econoland']]
const home=url=>{for(const [re,app] of LOCAL){const m=url.match(re);if(m)return '/open/'+app+'?to='+encodeURIComponent(decodeURIComponent(m[1]))}return url}
const link=(url,title='Original source')=>url?`<a href="${e(home(url))}" target="_blank" rel="noreferrer">${e(title)} ${icon('link',14)}</a>`:''
const empty=msg=>`<div class="empty">${e(msg)}</div>`
const text=(str)=>e(str).replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>').replace(/\*([^*]+)\*/g,'<em>$1</em>').replace(/\n/g,'<br>')
const headings={biography:['people','Biography'],cartography:['globe','Cartography'],language:['book','Language and culture'],journey:['globe','Historical journey'],histecon:['chart','Historical economics'],atlas:['globe','Historical atlas'],institution:['layout','Institutions and power'],quant:['chart','Quant · counts with denominators'],...regionalTypes,...atlasTypes,...instruments,pulse:['globe','Living word cloud'],sources:['feed','Source spotlight'],insights:['insight','Expert insights'],heatmap:['layout','Issue heatmap'],details:['detail','Overlooked details'],tags:['tag','Explore topics'],timeline:['chart','Position timeline'],notes:['note','Research notes'],questions:['question','Open questions'],pairs:['link','Topics together'],cohorts:['people','Compare sources'],news:['feed','News feeds'],evidence:['book','Original passages'],debate:['debate','Competing arguments']}
const shortIssue={tpp:'Pacific trade pact',industry:'Domestic investment',separation:'US–China decoupling',controls:'Targeted restrictions',navy:'Naval priority',order:'2023 AI order',testing:'Pre-release testing',rules:'Safety reporting','ai-use':'Federal AI adoption',tight:'Longer restraint',target:'2% target',wait:'Wait for data',rates:'Rate increase',care:'Public care funding'}
let ws,study,results,items=[],filters={},view='news',timer,request=0,spot={},messageTimer,activeTab='board',draft,drag,selectedObs,editId
const side=$('aside')
const issue=(id,v)=>ws.issues.find(q=>q.id===id&&(!v||q.version==v))
const tag=id=>ws.tags.find(t=>t.id===id)
const source=id=>ws.sources.find(s=>s.id===id)
const sources=()=>ws.sources.filter(s=>s.studies?.split(',').includes(study.id))
const profileName=r=>r.name||'Unattributed'
const studyIcon=s=>({asia:'globe',macro:'chart',tech:'chip'}[s.id]||'book')
const isGlobal=()=>['news','observatory','pulse','library','pinned','vocabulary'].includes(view)
async function api(path,data) {
 const res=await fetch('/api/'+path,data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
 const obj=await res.json()
 if(!res.ok)throw Error(obj.error||'Request failed')
 return obj
}
function notify(msg,error=false){
 const el=$('#toast'); el.hidden=false; el.textContent=msg
 if(dialog.open&&error){let err=$('.error',dialog);err.textContent=msg;err.scrollIntoView({block:'nearest'});el.hidden=true}
 clearTimeout(messageTimer);messageTimer=setTimeout(()=>el.hidden=true,4200)
}
function modal(title,html,cls=''){
 dialog.className=cls
 dialog.innerHTML=`<div class="modalheader"><h2>${e(title)}</h2>${tool('close','close','Close')}</div><div class="modalbody">${html}<div role="alert" class="error"></div></div>`
 if(!dialog.open)dialog.showModal()
 dialog.scrollTop=0
}
function nav(){
 side.innerHTML=`<div class="brand"><img src="/mark.svg" alt="">Vox ${tool('menu','close','Close sidebar','','mobile')}</div>
 <div class="navgroup">${[['news','feed','Newsroom'],['biography','people','Biography'],['institutions','layout','Institutions'],['cartography','globe','Cartography'],['atlas','globe','Historical Atlas'],['journeys','time','Journeys'],['economics','chart','Historical Economics'],['language','book','Language'],['observatory','chart','Observatory'],['pulse','globe','Public Pulse'],['posts','feed','Listening Posts'],['library','library','Source library'],['pinned','pin','Pinned evidence'],['vocabulary','tag','Tag explorer']].map(([id,i,l])=>btn('view',icon(i)+l,id,view===id?'chosen':'')).join('')}</div>
 <div class="section">Studies ${tool('newstudy','plus','New Study')}</div>
 <nav>${ws.studies.filter(s=>!s.vault).sort((a,b)=>Number(!!b.favorite)-Number(!!a.favorite)).map(s=>btn('study',`<span class="tile ${studyIcon(s)}">${icon(studyIcon(s),16)}</span><span>${s.favorite?"★ ":""}${e(s.name)}</span>`,s.id,!isGlobal()&&s.id===study.id?'chosen':'')).join('')}</nav>
 ${ws.studies.some(s=>s.vault&&!s.layoutOnly)?btn('vault','Vault · '+ws.studies.filter(s=>s.vault&&!s.layoutOnly).length,'','muted'):''}
 ${btn('newstudy',icon('plus')+'New Study','','muted')}
 <div class="bottom"><div class="navgroup">${btn('data',icon('db')+'Workspace data')}${btn('theme',icon(ws.theme==='dark'?'sun':'moon')+(ws.theme==='dark'?'Light theme':'Dark theme'))}</div>
 <div class="status"><i></i> Local workspace</div></div>`
 $('header').innerHTML=`${tool('menu','menu','Open sidebar','','mobile')}<label class="search">${icon('search',20)}<input type="search" autocomplete="off" placeholder="Search all sources, speakers and ideas" aria-label="Search all sources" value="${e(filters.q)}"><kbd>Ctrl K</kbd></label><div class="spacer"></div>${btn('import',icon('plus')+'Import source','','primary')}`
}
async function openDesk(){
 const snap=new URLSearchParams(location.hash.slice(1)).get('pulse')
 if(snap){view='pulse';filters={case:snap}}
 const target=new URLSearchParams(location.hash.slice(1)).get('research')
 if(target&&/^question_[a-f0-9]{16}$/.test(target)){view='observatory';filters={id:target}}
 ws=await api('opening')
 study=ws.studies.find(x=>x.id===localStorage.study)||ws.studies[0]
 document.documentElement.dataset.theme=ws.theme
 nav();await render()
 const dossier=new URLSearchParams(location.hash.slice(1)).get('bio')
 if(dossier&&/^[\w:-]{1,80}$/.test(dossier)){await libraryReady();await bio.open({id:dossier})}
 const map=new URLSearchParams(location.hash.slice(1)).get('map')
 if(map!==null)await (/^map_[a-f0-9]{8,40}$/.test(map)?carto.act('c-load',map):/^[\w:-]{2,80}$/.test(map)?carto.open({region:map}):carto.open({}))
 const body=new URLSearchParams(location.hash.slice(1)).get('inst')
 if(body!==null)await power.open(power.parse(encodeURIComponent(body)))
 const where=new URLSearchParams(location.hash.slice(1)).get('atlas')
 if(where!==null)await hist.open(hist.parse(encodeURIComponent(where)))
 const cost=new URLSearchParams(location.hash.slice(1)).get('econ')
 if(cost!==null){const [tab,item='']=cost.split(':');await econ.open(['overview','compare','afford','facts','thread','factors'].includes(tab)?{tab,item}:{})}
 const said=new URLSearchParams(location.hash.slice(1)).get('lang')
 if(said!==null){const [kind,id]=said.split(':');await lang.open(id&&['essay','lexeme','measure','case'].includes(kind)?{item:[kind,id]}:['read','lexicon','compare','numbers','texts'].includes(kind)?{tab:kind}:{})}
}
let pending
async function libraryReady(){
 if(!ws.partial)return
 const initial=ws
 try{
  pending??=api('workspace')
  const library=await pending
  if(initial===ws){
   ws={...library,desk:initial.desk}
   study=ws.studies.find(x=>x.id===study.id)||ws.studies[0]
  }
 }finally{pending=null}
}
async function reload(sid=study?.id||localStorage.study){
 const [library,desk]=await Promise.all([api('workspace'),api('desk')])
 ws={...library,desk}
 study=ws.studies.find(x=>x.id===sid)||ws.studies[0]
 document.documentElement.dataset.theme=ws.theme
 nav(); await render()
}
async function go(next,data={}){
 dialog.close();bio.close();lang.close();econ.close();hist.close();power.close();side.classList.remove('visible');view=next;filters=data;spot={};window.scrollTo(0,0)
 nav();await render()
}
const face=r=>`<span class="face">${e((r.name||'?').split(/ +/).filter(x=>!x.endsWith('.')).slice(0,2).map(x=>x[0]).join(''))}${r.portrait&&ws.media[r.portrait]?.retrieved?`<img loading="lazy" src="/media/${e(r.portrait)}" alt="">`:''}</span>`
const who=r=>r.speaker?btn('person',face(r)+e(r.name)+(r.uncertain?' ?':''),r.speaker,'who','Public positions for '+r.name):'<small>Unattributed</small>'
const tagLabel=id=>tag(id)?.label||id
const chips=r=>r.tags.map(t=>btn('tag',e(tagLabel(t)),t,'chip')).join('')
const pin=r=>tool('pin','pin',ws.pins.includes(r.id)?'Unpin statement':'Pin statement',r.id,ws.pins.includes(r.id)?'selected':'')
function tile(r,compact=false){
 return `<article class="entry"><div class="row">${who(r)}<small>${e([r.role,r.organization].filter(Boolean).join(" · "))} · ${date(r.published)}</small><div class="spacer"></div>${pin(r)}</div>
 ${btn('evidence',e(r.headline),r.id,'headline')}
 ${r.explanation?`<p>${e(r.explanation)}</p>`:''}
 ${compact?'':`<div class="row wrap">${chips(r)}${r.observations.map(badge).join('')}</div>`}</article>`
}
function list(rows,compact=false){return rows.map(r=>tile(r,compact)).join('')||empty('No matching statements. Try a wider filter or import a source.')}
function filterRows(w){
 const linked=w.map||w.assessment||w.stance||w.role
 const ids=linked?new Set(results.maps.filter(m=>!w.map||m.id===w.map).flatMap(m=>m.citations)
   .filter(c=>(!w.assessment||c.review===w.assessment)&&(!w.role||w.role===c.kind)&&(!w.stance||w.stance===c.stance)).map(c=>c.statement)):null
 const matches=(o)=>(!w.issue||o.issue===w.issue)&&(!w.status||w.status===o.status)&&(!w.review||w.review===o.review)
 const topic=t=>{const seen=new Set();while(t&&!seen.has(t)){if(t===w.tag)return true;seen.add(t);t=tag(t)?.parent}return false}
 const obs=w.issue||w.status||w.review
 const scoped=items.filter(r=>(!ids||ids.has(r.id))&&(!w.minor||r.minor)&&(!w.category||w.category===r.category)&&(!w.kind||w.kind===r.kind)&&(!w.source||w.source===r.source)&&(!w.tag||r.tags.some(topic))
 &&(!w.after||r.published?.slice(0,10)>=w.after)&&(!w.before||r.published?.slice(0,10)<=w.before)
 &&(!obs||r.observations.some(matches)))
 return obs?scoped.map(r=>({...r,observations:r.observations.filter(matches)})):scoped
}
function showDeck(w,rows,seen) {
 const choices=group(rows.map(r=>r.source)).map(id=>rows.find(r=>r.source===id&&!r.minor)||rows.find(r=>r.source===id))
 const first=seen?choices.findIndex(r=>!seen.has('source:'+r.source)&&!seen.has('statement:'+r.id)):0
 if(first<0&&spot[w.id]==null)return empty('This selection already appears in the journal.')
 const idx=((spot[w.id]??first)%choices.length+choices.length)%choices.length,r=choices[idx]
 if(r&&seen){
  seen.add('statement:'+r.id)
  seen.add('source:'+r.source)
  spot[w.id]=idx
 }
 if(!r)return empty("No matching passages. Add a source to this Study.")
 const image=r.visual&&ws.media[r.visual]?.retrieved?r.visual:null
 return `${image?`<img class="cover ${e(image)}" src="/media/${e(image)}" alt="">`:''}<div class="shade"></div>
 <div class="deck"><div class="eyebrow">${icon('feed',16)} ${e(w.title||'Source spotlight')}</div>
 <div class="spacer"></div>${btn('evidence',e(r.headline),r.id,'featuretitle')}<p>${e(r.explanation||r.excerpt)}</p>
 <div class="row byline">${who(r)}<span>·</span> ${date(r.published)} <span class="kind">${e(r.category)}</span></div>
 <div class="row foot">${choices.slice(0,10).map((r,i)=>btn('slide','',w.id+'|'+i,'dot '+(i===idx?'on':''),'Show source '+(i+1))).join('')}<div class="spacer"></div>${image?btn('credit','Image credit',image,'tiny'):''}${tool('prev','back','Previous source',w.id)}${tool('next','next','Next source',w.id)}</div></div>`
}
const pointRefs=new Map()
const drill=(html,rows,cls='',title='',ids=null)=>{
 const key=String(pointRefs.size)
 pointRefs.set(key,{rows,ids,title})
 return btn('drill',html,key,cls,title)
}
function badge(o){
 const t=o.status==='expressed'?(o.score>0?'+':'')+o.score:o.status
 return btn('obs',e(t)+(o.review==='candidate'?' *':''),o.id,'badge '+(o.score==null?'other':'c'+(o.score+2)),issue(o.issue,o.version)?.proposition+' · '+o.rationale)
}
function matrix(rows,axis='speaker',selected=null){
 const points=rows.flatMap(r=>r.observations.filter(o=>!selected||o.issue===selected).map(o=>({r,o})))
 const axes=group(points.map(({r})=>r[axis]))
 const issues=group(points.map(({o})=>o.issue+'|'+o.version))
 if(!issues.length||!axes.length)return empty('No documented positions for this selection.')
 const abbreviate=r=>axis==='speaker'?profileName(r):axis==='source'?r.title:r[axis]
 const cell=(k,x)=>{
  const found=points.filter(({r,o})=>r[axis]===k&&x===o.issue+'|'+o.version)
  if(!found.length)return '<td><span class="blank" title="No evidence">—</span></td>'
  const values=group(found.map(({o})=>o.score===null?o.status:String(o.score)))
  const score=found[0].o.score, many=values.length>1
  const label=many?'Multiple recorded positions':score==null?values[0]:issue(...x.split('|')).rubric[score]
  const title=label+' · '+found.length+' observation(s)'
  return `<td>${drill((many?'var.':score==null?e(values[0].slice(0,4)):((score>0?'+':'')+score))+(found.length>1?' ×'+found.length:'')+(found.some(p=>p.o.review==='candidate')?' *':''),group(found.map(p=>p.r)), 'cell '+(many?'mixed':score==null?'other':'c'+(score+2)),title,found.map(p=>p.o.id))}</td>`
 }
 return `<div class="mx"><div class="mx-tools">
 <label>Topic<select data-mx="issue"><option value="">All topics</option>${issues.map((x,i)=>`<option value="${i+1}">${e(issue(...x.split('|')).proposition)}</option>`).join('')}</select></label>
 <label>Contributor or group<input type="search" data-mx="who" placeholder="Filter rows"></label>
 <label><input type="checkbox" data-mx="focus"> Evidence only</label>
 <button type="button" data-mx="reset">Full matrix</button></div>
 <small aria-live="polite" class="mx-count"></small><div class="scroll"><table class="matrix"><thead><tr><th>${e(axis)}</th>${issues.map(x=>{let [id,v]=x.split('|'),q=issue(id,v);return `<th>${btn('rubric',e(shortIssue[id]||(q.proposition.length>35?q.proposition.slice(0,32)+'…':q.proposition))+(v>1?' v'+v:''),x,'',q.proposition)}</th>`}).join('')}</tr></thead>
 <tbody>${axes.map(k=>{const r=rows.find(a=>a[axis]===k);return `<tr><th>${axis==='speaker'?who(r):e(abbreviate(r))}</th>${issues.map(x=>cell(k,x)).join('')}</tr>`}).join('')}</tbody></table></div>
 <div class="legend"><span class="sw c0"></span> Oppose <span class="sw c2"></span> Neutral <span class="sw c4"></span> Support <span>— No evidence</span> ${points.some(p=>p.o.review==='candidate')?'* Candidate':''}</div>
 <small>${points.filter(p=>p.r[axis]).length} of ${amount(points.length,"observation")} · ${amount(group(points.map(p=>p.r.speaker)).length,"speaker")} · ${amount(group(points.map(p=>p.r.source)).length,"source")} · ${amount(group(points.map(p=>p.r.published?.slice(0,10))).length,"publication date")}</small></div>`
}


function focusMatrix(ev){
 const mode=ev.target.dataset.mx
 if(!mode||((ev.type==='click')!==(mode==='reset')))return
 const root=ev.target.closest('.mx')
 if(!root)return
 const topic=root.querySelector('select'),query=root.querySelector('[type=search]'),focus=root.querySelector('[type=checkbox]')
 if(mode==='reset'){topic.value=query.value='';focus.checked=false}
 const table=root.querySelector('table'),rows=[...table.tBodies[0].rows]
 const col=Number(topic.value)
 for(const tr of rows)tr.hidden=!tr.cells[0].textContent.toLowerCase().includes(query.value.toLowerCase())||
   (focus.checked&&col>0&&!!tr.cells[col].querySelector('.blank'))
 const visible=rows.filter(r=>!r.hidden)
 for(let i=1;i<table.rows[0].cells.length;i++){
  const hide=col?i!==col:focus.checked&&!visible.some(r=>!r.cells[i].querySelector('.blank'))
  for(const tr of table.rows)tr.cells[i].hidden=hide
 }
 root.querySelector('.mx-count').textContent=visible.length+' of '+rows.length+' rows · — no recorded evidence'
 root.querySelector('.scroll').scrollTo(0,0)
}
document.addEventListener('input',focusMatrix)
document.addEventListener('click',focusMatrix)
const currentRows=(rows,id)=>rows.filter(r=>r.observations.some(o=>o.id===id))
function timeline(rows){
 const points=rows.flatMap(r=>r.observations.map(o=>({r,o}))).sort((a,b)=>(a.r.published||'9999').localeCompare(b.r.published||'9999'))
 return `<div class="timeline">${points.map(({r,o})=>`<div class="event"><small>${date(r.published)}</small>${badge(o)}<div>${btn('evidence',e(r.headline),r.id,'headline')}<small>${e(profileName(r))} · ${e(shortIssue[o.issue]||issue(o.issue,o.version).proposition)} v${o.version}</small></div></div>`).join('')||empty('No positions yet.')}</div>`
}
function feedList(){
 const feeds=ws.feeds.filter(f=>f.study===study.id)
 return feeds.map(f=>`<div class="row"><b>${e(f.title)}</b>${tool('refresh','time','Refresh feed',f.id)}${tool('unfeed','close','Disconnect feed',f.id)}</div><small>${e(f.error||f.refreshed||'Ready for first refresh')}</small>
 ${ws.headlines.filter(a=>a.feed===f.id).map(a=>`<p>${link(a.url,a.title)} ${tool('clip','plus','Save link',ws.headlines.indexOf(a))}<small>${date(a.published)}</small></p>`).join('')}`).join('')+
 (!feeds.length?'<p>Connect a permitted RSS or Atom feed. Headlines update only when you refresh.</p>':'')+btn('feed',icon('plus')+'Add feed','','outline')
}
function widgetBody(w,rows,seen){
 const t=w.type
 if(t==='biography')return bio.widget(w)
 if(t==='quant')return bio.quantWidget(w)
 if(t==='cartography')return carto.widget(w)
 if(t==='language')return lang.widget(w)
 if(t==='journey')return jour.widget(w)
 if(t==='histecon')return econ.widget(w)
 if(t==='atlas')return hist.widget(w)
 if(t==='institution')return power.widget(w)
 if(regionalTypes[t])return region.body(w,rows,seen)
 if(t==='geo'&&w.localRoot)return '<div class="rd-lazy" aria-label="Loading local map"></div>'
 if(atlasTypes[t])return deskAtlas.body(w,rows)
 if(t==='pulse')return w.pulse?.case?pulse.widget(w):btn('a-cloud','Choose a Public Pulse sample',w.id,'outline')
 if(instruments[t])return maps.widget(w,rows)
 if(t==='sources')return showDeck(w,rows,seen)
 if(t==='news')return feedList()
 if(t==='heatmap'||t==='cohorts')return matrix(rows,w.axis||(t==='cohorts'?'category':'speaker'),w.issue)
 if(t==='timeline')return timeline(rows)
 if(t==='details'){
  let side=rows.filter(r=>r.minor)
  return `<div class="observed">${side.slice(0,3).map(r=>`<article>${btn('evidence',e(r.headline),r.id,'headline')}<small>${e(profileName(r))} <span>·</span> ${date(r.published)}</small></article>`).join('')||empty('Mark a statement as overlooked to collect it here.')}</div>${side.length?drill('View all '+side.length+' details '+icon('arrow',16),side,'textlink','Overlooked details'):''}`
 }
 if(t==='insights'){
  let ideas=rows.filter(r=>!r.minor&&r.kind!=='unclassified')
  // Prefer additional voices over repeating the front page.
  if(ideas.length>2)ideas=ideas.slice(1).concat(ideas[0])
  const seen=new Set()
  ideas=ideas.map(r=>{const repeat=seen.has(r.speaker);seen.add(r.speaker);return {r,repeat}}).sort((a,b)=>a.repeat-b.repeat).map(o=>o.r)
  return list(ideas.slice(0,3),true)+(ideas.length>3?drill('All insights '+icon('arrow',16),ideas,'textlink','Expert insights'):'')
 }
 if(t==='debate'){
  const sorted=[...rows].sort((a,b)=>(a.observations[0]?.score??0)-(b.observations[0]?.score??0))
  const chosen=group([sorted[0],sorted.at(-1)])
  return (w.issue?`<small>${e(issue(w.issue)?.proposition)}</small>`:'')+list(chosen,true)
 }
 if(t==='notes'||t==='questions')return `<div class="notes">${t==='questions'?(w.body||'').split('\n').filter(Boolean).map(s=>`<p>${text(s)}</p>`).join(''):text(w.body||'')}</div>${/^https?:\/\//i.test(w.url||'')?link(w.url,'Reference'):''}${btn('editwidget',icon('edit',15)+'Edit '+(t==='notes'?'notes':'questions'),w.id,'textlink')}`
 if(t==='tags'){
  const counts={}
  for(const r of rows)for(const tid of r.tags)counts[tid]=(counts[tid]||0)+1
  return `<div class="cloud">${Object.entries(counts).sort((a,b)=>b[1]-a[1]).slice(0,18).map(([id,n])=>btn('tag',e(tagLabel(id))+' <b>'+n+'</b>',id,'chip')).join('')||empty('No topics yet.')}</div>`
 }
 if(t==='pairs'){
  const ids=new Set(rows.map(r=>r.id))
  const pairs=results.analysis.pairs.map(p=>({...p,ids:p.ids.filter(id=>ids.has(id))})).filter(p=>p.ids.length).sort((a,b)=>b.ids.length-a.ids.length).slice(0,8)
  return `<small>Shared statements out of ${rows.length}</small>${pairs.map(p=>drill(`<span>${e(tagLabel(p.a))} <i>×</i> ${e(tagLabel(p.b))}</span><b>${p.ids.length}</b>`,rows.filter(r=>p.ids.includes(r.id)),'pair','Shared statements')).join('')||empty('No co-occurring tags.')}`
 }
 return rows.slice(0,9).map(r=>btn('evidence',`<q>${e(r.excerpt)}</q><small>${e(profileName(r))} · ${e(r.title)}</small>`,r.id,'passage')).join('')||empty('No passages here yet.')
}
// Editors choose the sequence. The renderer only pairs adjacent, explicitly related blocks.
function compose(widgets){
 const ordered=widgets.filter(w=>view!=='notes'||['questions','notes'].includes(w.type))
  .sort((a,b)=>Number(!!b.pinned)-Number(!!a.pinned))
 if(view!=='board'||!ordered.some(w=>w.section))return ordered.map(w=>widget(w)).join('')
 const bands=[],seen=new Set()
 for(const w of ordered){
  const title=w.section||''
  let band=bands.at(-1)
  if(!band||band.title!==title||!!w.pinned!==band.pin){
   band={title,pin:!!w.pinned,rows:[]}
   bands.push(band)
  }
  band.rows.push(w)
 }
 return bands.map(({title,rows},i)=>{
  let html='',main='',rail=''
  const flush=()=>{
   if(main||rail)html+=main&&rail?`<div class="ed-pair"><div class="ed-main">${main}</div><div class="ed-rail">${rail}</div></div>`:
    `<div class="ed-solo ${main?'':'ed-short'}">${main||rail}</div>`
   main=rail=''
  }
  for(const w of rows){
   const card=widget(w,seen)
   if(w.size===3){flush();html+=card}
   else if(w.size===1)rail+=card
   else main+=card
  }
  flush()
  return `<div class="ed-band">${title?`<h2><span>${String(i+1).padStart(2,'0')}</span>${e(title)}</h2>`:''}${html}</div>`
 }).join('')
}
function widget(w,seen){

 let [symbol,title]=headings[w.type],feature=w.type==='sources'&&!w.collapsed
 let rows=filterRows(w)
 const color=/^#[a-f0-9]{6}$/i.test(w.color)?w.color:''
 const dark=color&&[1,3,5].reduce((sum,i,j)=>{
   const v=parseInt(color.slice(i,i+2),16)/255
   return sum+[.2126,.7152,.0722][j]*(v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
 },0)<.179
 return `<section ${color?'style="--paper:'+color+';background:var(--paper)"':''} class="widget ${color?(dark?'tint night':'tint day'):''} ${e(w.density||'')} w${w.size||1} ${w.type} ${feature&&rows.length?'feature':''}" data-widget="${e(w.id)}" data-unit="${e(w.footprint||'')}">
 <div class="widgettitle" draggable="true">
 ${feature&&rows.length?'':`<h3>${icon(symbol)}${e(w.title||title)}${w.pinned?icon('pin',14):''}</h3>`}
 <div class="spacer"></div>${['heatmap','cohorts'].includes(w.type)?btn('axis',e(w.axis||(w.type==='heatmap'?'speaker':'category'))+' ⌄',w.id,'axis'):''}
 ${instrumentOf(w.type)&&suite[instrumentOf(w.type)].workspace?btn('instrument','⤢',w.id,'tool','Open the '+suite[instrumentOf(w.type)].title+' workspace'):''}${w.section&&!w.collapsed&&['1','4','16'].includes(w.footprint)?btn('unpack','↗',w.id,'tool','Expand in place'):''}${btn('fold',w.collapsed?'＋':'−',w.id,'tool',w.collapsed?'Expand':'Collapse')}<span class="handle">${icon('grip',16)}</span>${tool('editwidget','more','Edit '+(w.title||title),w.id)}</div>
 ${w.collapsed?'':'<div class="widgetbody">'+widgetBody(w,rows,seen)+'</div>'}</section>`
}
function sourceCard(s){
 const isNew=Date.now()-Date.parse(s.ingested)<86400000
 return `<div class="srcrow">${s.visual&&ws.media[s.visual]?.retrieved?`<img src="/media/${e(s.visual)}" alt="">`:`<span class="fileicon">${icon('book',25)}</span>`}
 <div><small>${e(s.category)} · ${date(s.published)} ${isNew?'<b class="new">New</b>':''}</small>${btn('source',e(s.title),s.id,'headline')}
 <p>${e(s.synopsis)}</p><small>${e(s.author||'Unknown author')} · ${s.passages} passages · Recorded ${date(s.ingested)}</small></div>${tool('source','next','Open source',s.id)}</div>`
}
function library(){
 const selected=group(items.map(r=>r.source))
 const matches=items.filter(r=>view!=='pinned'||ws.pins.includes(r.id))
 if(view==='pinned'||filters.q)return `<div class="panel">${list(matches)}${results.metadata?.length?`<h3>Source matches</h3>${results.metadata.map(source).filter(Boolean).map(sourceCard).join('')}`:''}</div>`
 let all=view==='library'?ws.sources:sources()
 if(Object.keys(filters).length)all=all.filter(s=>selected.includes(s.id)||!s.passages&&s.id===filters.source)
 return `<div class="panel">${all.map(sourceCard).join('')||empty('No matching sources. Import a transcript or link.')}</div>`
}
function explorer(){
 return `<div class="panel"><div class="row wrap"><input class="grow" id="findtag" placeholder="Find a tag or alias" autocomplete="off">${btn('candidates','Proposals · '+ws.pending.length,'','outline')}${btn('issues','Issue registry','','outline')}</div><div id="tagtree">${tagTree('')}</div></div>`
}
function tagTree(q){
 return ws.tags.filter(t=>t.kind==='domain').map(root=>{
  let families=ws.tags.filter(t=>t.parent===root.id).map(f=>{
   let topics=ws.tags.filter(t=>t.parent===f.id)
   let filtered=topics.filter(t=>[root,f,t].some(x=>(x.label+' '+x.aliases.join(' ')).toLowerCase().includes(q)))
   if(q&&!filtered.length)return ''
   return `<div class="family">${btn('taginfo',e(f.label),f.id,'headline')}<div class="cloud">${filtered.map(t=>btn('taginfo',e(t.label)+' <b>'+(results.tags[t.id]||0)+'</b>',t.id,'chip')).join('')}</div></div>`
  }).join('')
  return families?`<details ${q?'open':''}><summary>${e(root.label)}</summary>${btn('taginfo','Explore domain',root.id,'textlink')}${families}</details>`:''
 }).join('')||empty('No matching topics.')
}
async function render(){
 if(!['news','observatory'].includes(view))await libraryReady()
 const hash=view==='pulse'&&filters.case?'#pulse='+encodeURIComponent(filters.case):view==='observatory'&&filters.id?'#research='+encodeURIComponent(filters.id):''
 if(location.hash!==hash&&!/^#(bio|map|lang|econ|atlas|inst)=/.test(location.hash))history.replaceState(null,'',location.pathname+hash)
 const seq=++request, global=isGlobal(),focus=view==='pinned'?{pinned:1}:global?{}:view==='maps'&&filters.whole?{map:maps.choose()}:{study:study.id}
 for(const b of side.querySelectorAll('[data-act=view],[data-act=study]'))b.classList.toggle('chosen',b.dataset.act==='study'?!global&&b.dataset.val===study.id:b.dataset.val===view)
 if(view==='pulse'){
  document.title='Public Pulse · Vox'
  const html=await pulse.view(filters)
  if(seq===request){items=[];pointRefs.clear();area.innerHTML=html;pulse.paint(area)}
  return
 }
 if(view==='observatory'){
  document.title='Observatory · Vox'
  const html=await scope.view(filters)
  if(seq===request){items=[];pointRefs.clear();area.innerHTML=html}
  return
 }
 if(view==='news'){
  document.title='Newsroom · Vox'
  const html=await news.view(filters)
  if(seq===request){items=[];pointRefs.clear();area.innerHTML=html}
  return
 }
 const [result,doc]=await Promise.all([api('search?'+queryString({...focus,...filters})),view==='maps'?maps.loadDoc():null,view==="board"&&study.widgets.some(w=>regionalTypes[w.type])?region.load():null])
 if(request!==seq)return
 results=result;items=result.items;pointRefs.clear()
 const counts=results.analysis.coverage
 const [title,desc]=global?({library:['Source library',filters.q?result.total+' matching statements':ws.sources.length+' sources across all Studies'],pinned:['Pinned evidence','Your saved statements across Studies.'],vocabulary:['Tag explorer',ws.tags.length+' approved terms · Select a topic to explore its relationships.']})[view]:[study.name,study.description]
 document.title=title+' · Vox'
 const tabs=[['board','Study'],['maps','Maps'],['sources','Sources',sources().length],['positions','Positions',counts.n],['notes','Notes']]
 const editing=['board','notes'].includes(view)
 const filterCount=Object.values(filters).filter(Boolean).length
 const content=view==='maps'?maps.view(doc,items,result,filters):editing?`${view==='board'?deskAtlas.ribbon()+region.ribbon()+(region.active()?'':news.activity(study)+maps.strip()):''}<div class="grid ${e(study.typeface||"")} ${study.contrast?"bold-ink":""}">${compose(study.widgets)||empty('Add a widget to start this Study.')}</div>`:
 view==='positions'?`<div class="panel"><div class="row wrap"><h3>Public positions in this corpus</h3><div class="spacer"></div>${btn('issues','Issue registry','','outline')}${btn('export',icon('download')+'Export','','outline')}</div>
 <p>Each observation belongs to one statement. Scores follow the issue’s rubric. Cells with multiple positions retain each point. Select a cell to see the passages.</p>${matrix(items)}<h3>Position timeline</h3>${timeline(items)}<h3>Source categories</h3>${matrix(items,'category')}<h3>Documented organizations</h3>${matrix(items,'organization')}<p>Based on the selected corpus. Organizations require explicit source context. This collection emphasizes US public institutions and does not measure public opinion.</p></div>`:view==='vocabulary'?explorer():library()
 area.innerHTML=`<div class="heading"><div><h1>${e(title)}${global?'':tool('editor','more','Study settings')}</h1><p>${e(desc)}</p></div>
 <div class="actions">${global?'':tool('history','time','Study history','','outline')}${editing?btn('addwidget',icon('plus',17)+'Add widget','','outline'):view==='library'?btn('export',icon('download')+'Export','','outline'):''}</div></div>
 ${global&&view==='vocabulary'?'':`<div class="tabs">${global?'<b>'+e(filters.q?'Search results':filters.tag?tagLabel(filters.tag):'All sources')+'</b>':tabs.map(([id,label,n])=>btn('view',label+(n!==undefined?' <span>'+n+'</span>':''),id,id===view?'active':'')).join('')}<div class="spacer"></div>
 ${filterCount?btn('clear','Clear '+filterCount,'','textlink'):''}${tool('filters','sliders','Filters','','filter '+(filterCount?'selected':''))}${btn('filters','Filters','','labelBtn')}</div>`}
 ${results.partial?`<p class="notice">Showing ${items.length} of ${result.total} statements. Charts describe this page. ${btn('morepage','Next page')} ${btn('clear','Reset filters')}</p>`:''}${content}`
 if(view==='board'){pulse.hydrate(area);region.mount(area,deskAtlas);bio.hydrate(area);carto.hydrate(area);lang.hydrate(area);jour.hydrate(area);econ.hydrate(area);hist.hydrate(area);power.hydrate(area)}
}


const field=(label,name,value='',type='text',extra='')=>`<label>${e(label)}<input name="${name}" type="${type}" value="${e(value)}" ${extra}></label>`
const ta=(label,name,value='',rows=4,extra='')=>`<label>${e(label)}<textarea rows="${rows}" name="${name}" ${extra}>${e(value)}</textarea></label>`
const check=(title,name,on=false)=>`<label class="checkbox"><input type="checkbox" name="${name}" ${on?'checked':''}>${e(title)}</label>`
const select=(label,name,opts,value='',blank='Any')=>`<label>${e(label)}<select name="${name}">${blank===null?'':`<option value="">${e(blank)}</option>`}${opts.map(o=>{let [v,t]=Array.isArray(o)?o:[o,o];return `<option value="${e(v)}" ${String(v)===String(value)?'selected':''}>${e(t)}</option>`}).join('')}</select></label>`
const form=(name,content,label='Save')=>`<form data-name="${name}">${content}<div class="row actions"><button class="primary">${e(label)}</button>${btn('close','Cancel','','outline')}</div></form>`
const allTags=()=>ws.tags.map(t=>[t.id,t.label])
const issueOpts=()=>ws.issues.map(q=>[q.id+'|'+q.version,q.proposition+' · v'+q.version])
const studyOpts=()=>ws.studies.map(s=>[s.id,s.name])
const fields=(v,isWidget=false)=>`<div class="columns">
 ${select('Topic','tag',allTags(),v.tag)}${select('Statement type','kind',ws.kinds,v.kind)}
 ${select('Source','source',((isGlobal()||view==='maps'&&filters.whole)&&!isWidget?ws.sources:sources()).map(s=>[s.id,s.title]),v.source)}
 ${select('Issue','issue',ws.issues.map(q=>[q.id,q.proposition]),v.issue)}
 ${field('Published from','after',v.after,'date')}${field('Through','before',v.before,'date')}
 ${select('Category','category',group(ws.sources.map(s=>s.category)),v.category)}${select('Issue review','review',['candidate','reviewed'],v.review)}
 ${select('Issue status','status',ws.statuses,v.status)}${maps.filters(v,isWidget)}</div>`
function observationFields(o={}){
 return `<div class="obsfields">${select('Issue and rubric','rubric',issueOpts(),o.issue?o.issue+'|'+o.version:'','No observation')}
 <div id="scope"></div><div class="columns">${select('Status','status',ws.statuses,o.status||'abstain',null)}
 ${select('Ordinal','score',Object.entries(issue('care').rubric),o.score??'','Unscored')}</div>
 ${field('Conditions or qualifications','qualifier',o.qualifier)}${ta('Evidence-based rationale','rationale',o.rationale,2)}</div>`
}
function syncRubric(){
 let select=$('[name=rubric]',dialog)
 if(!select)return
 const q=select.value&&issue(...select.value.split('|'))
 $('#scope').textContent=q?q.scope:''
 const score=$('[name=score]',dialog)
 score.disabled=$('[name=status]',dialog).value!=='expressed'
 if(q)for(const opt of score.options)if(opt.value)opt.textContent=opt.value+' · '+q.rubric[opt.value]
}
function getObservation(d){
 if(!d.rubric)return null
 const [issue,version]=d.rubric.split('|')
 return {issue,version:+version,status:d.status,score:d.status==='expressed'?d.score:null,rationale:d.rationale,qualifier:d.qualifier}
}
function position(o,editable=true){
 const q=issue(o.issue,o.version)
 return `<div class="position"><div class="row">${badge(o)}<b>${e(q.proposition)}</b></div>
 <p>${e(o.rationale)}</p>${o.qualifier?`<p>Conditions · ${e(o.qualifier)}</p>`:''}
 <small>${e(o.review)} · v${o.version} · ${e(o.method)} · ${date(o.extracted)}</small>
 ${btn('rubric','Read rubric',o.issue+'|'+o.version,'textlink')} ${editable?btn('correct','Review or correct',o.id,'textlink'):''}</div>`
}
let current=null
let interaction=0
dialog.addEventListener('cancel',()=>{interaction++})
async function evidence(id){
 const ticket=++interaction
 await region.load()
 const [r,related,research]=await Promise.all([api('statement?id='+encodeURIComponent(id)),api('related?id='+encodeURIComponent(id)),api('research-links?statement='+encodeURIComponent(id))])
 if(ticket!==interaction)return
 current=r
 const a=r.passages.find(p=>p.id===r.passage)
 const before=a.body.slice(0,[...a.body].slice(0,r.offset).join('').length)
 const after=a.body.slice(before.length+r.quote.length)
 const old=r.history.filter(o=>!r.observations.some(x=>x.id===o.id))
 modal('Evidence',`<small>${e(r.kind)} · ${r.minor?'Overlooked · ':''}${date(r.published)} ${pin(r)}</small>
 <h2 class="serif">${e(r.headline)}</h2><p>${e(r.explanation)}</p>
 <div class="row">${who(r)} ${link(r.url)}</div>${region.contributors(r)}
 ${r.uncertain?`<p class="notice">Unverified speaker or automated attribution. ${btn('confirm','Confirm speaker',r.id,'textlink')}</p>`:''}
 <blockquote lang="${e(r.language)}"><small>${e(r.title)} · Passage ${r.seq} ${a.start_ms==null?'':time(a.start_ms)+' – '+time(a.end_ms)}</small>${e(before)}<mark>${e(r.quote)}</mark>${e(after)}</blockquote>
 <div class="row wrap">${btn('o-start','Ask a question',id,'outline')}${btn('o-attach','Add to question',id,'outline')}${btn('o-forecast','Track prediction',id,'outline')}${research.map(q=>btn('o-open',e(q.title),q.id,'textlink')).join('')}</div>
 <small>${e(r.meta.origin)} · ${e(r.meta.availability)} · ${e(r.caveat||'Attributed statement. Verification is separate.')}</small>
 <div class="row wrap">${chips(r)}</div>
 ${r.observations.map(o=>position(o)).join('')}
 ${maps.related(r,related)}
 ${old.length?`<details><summary>Superseded observations · ${old.length}</summary>${old.map(o=>position(o,false)).join('')}</details>`:''}
 ${r.links.map(l=>btn('evidence',e(l.a===id?l.relation:'Incoming · '+l.relation)+' · '+e(l.headline),l.id,'textlink')).join('')}
 <div class="row wrap">${btn('annotate',icon('plus')+'Add statement',id,'outline')}${btn('source','Open source',r.source,'outline')}${btn('transcript','Read local text',r.source,'outline')}</div>
 <details><summary>Adjacent passages</summary>${r.passages.map(p=>`<p><b>${e(p.name)}</b> ${e(p.body)}</p>`).join('')}</details>
 <details><summary>Provenance and original labels</summary><pre>${e(JSON.stringify({...r,passages:undefined},null,2))}</pre></details>
 <div class="row wrap">${[r.visual,r.portrait].filter(Boolean).map(i=>btn('credit',e(ws.media[i]?.credit),i,'tiny')).join('')}</div>`,'wide')
}
async function showSource(id){
 const s=source(id), rr=await api('search?'+queryString({source:id,limit:500}))
 modal('Source',`<h2 class="serif">${e(s.title)}</h2><p>${e(s.synopsis)}</p><small>${e(s.author)} · ${e(s.category)} · ${date(s.published)} · Recorded ${date(s.ingested)}</small><p>${e(s.rights)} · ${e(s.availability)}</p>
 <div class="row wrap">${link(s.url)} ${btn('transcript','Local text',id,'outline')}${btn('package','Original package',id,'outline')}${btn('linkstudy','Link to Study',id,'outline')}</div>
 ${!s.passages?btn('importlink','Add transcript',id,'primary'):''}
 <details><summary>Source details</summary><pre>${e(JSON.stringify(s,null,2))}</pre></details>
 ${rr.partial?'First 500 statements. Use search to narrow.':''}${list(rr.items)}`,'wide')
}
function editor(w){
 editId=w.id
 const notes=['notes','questions'].includes(w.type)
 modal('Edit '+headings[w.type][1],form('widget',
 field('Widget title','title',w.title||headings[w.type][1])+region.editor(w)+(w.type==='cartography'?carto.editor(w):w.type==='language'?lang.editor(w):w.type==='journey'?jour.editor(w):w.type==='histecon'?econ.editor(w):w.type==='atlas'?hist.editor(w):w.type==='institution'?power.editor(w):bio.editor(w))+
 field('Editorial section','section',w.section||'')+
 select('Footprint','footprint',[['1','Scalar'],['4','Brief'],['16','Panel'],['feature','Feature']],w.footprint,'Default')+
 select('Display','density',['normal','compact','expanded'],w.density,null)+
 field('Background','color',w.color||'#e1f1ed','color')+check('Use custom background','tint',!!w.color)+
 (w.type==='image'?select('Credited image','image',Object.entries(ws.media).filter(([,m])=>m.retrieved).map(([id,m])=>[id,m.credit]),w.image,'Choose image')+field('Caption','caption',w.caption):
 ['geo','divider','glossary','industry','biography','quant','cartography','language','journey','histecon','atlas','institution'].includes(w.type)?'':notes?ta('One paragraph per line · **bold** or *italic*','body',w.body,7)+field('Reference URL','url',w.url,'url'):fields(w,true))+
 `<div class="columns">${select('Width','size',[[1,'One column'],[2,'Two columns'],[3,'Full width']],w.size||1,null)}
 ${select('Position','index',study.widgets.map((a,i)=>[i,(i+1)+' · '+(a.title||headings[a.type][1])]),study.widgets.indexOf(w),null)}</div>
 ${check('Pin at the top','pinned',w.pinned)}`,'Save widget')+btn('remove','Remove widget',w.id,'danger'))
}
async function save(doc){
 const next=await api('study',doc)
 dialog.close();await reload(next.id);notify('Study saved')
}
function openImport(mode='text',s={}){
 draft=null
 const tabs=[['text','Text or subtitles'],['url','Source URL'],['json','Agent package'],['feed','RSS / Atom']]
 let top=`<div class="tabs smalltabs">${tabs.map(([id,label])=>btn('import',label,id,mode===id?'active':'')).join('')}</div>`
 const json=mode==='json'
 const file=`<label class="file">${icon('upload')} Choose a ${json?'JSON':'TXT, MD, SRT or VTT'} file<input type="file" id="upload" accept="${json?'.json':'.txt,.md,.srt,.vtt'}"></label>`
 const assist=`<div class="row wrap">${btn('example','Load Powell example','','outline')}${btn('template','Copy template','','outline')} ${link('/protocol','Protocol')}</div>`
 const meta=field('Source title','title',s.title,'text','required')+`<div class="columns">${field('Author or channel','author',s.author)}${field('Publication date','published',s.published?.slice(0,10),'date')}</div>`+
 field('Source URL','url',s.url,'url',mode==='url'?'required':'')+`<details><summary>Attribution, language and rights</summary><div class="columns">${field('Category','category',s.category||'Transcript')}${field('Language','language','en')}${field('Transcript origin','origin',s.origin||'Owner supplied')}${field('Availability','availability')}${field('Rights','rights',s.rights||'Local only')}${field('Retrieval date','retrieved','','date')}</div>${ta('Synopsis','synopsis',s.synopsis,2)}${field('Source tags','tags','','text','list="terms"')}</details>`
 const inputs=mode==='feed'?field('Feed name','title','','text','required')+field('HTTPS feed','url','','url','required')+check('I have permission to use this feed. Refresh manually.','permitted'):
 json?file+ta('Paste a Vox package','raw','',9,'required')+assist:
 mode==='url'?'<p>Save the original link and metadata. Paste permitted text below to enable passage search. Vox does not scrape the site.</p>'+meta+ta('Optional transcript','raw','',4):
 file+ta('Paste transcript or text','raw','',5,'required placeholder="Speaker: What I noticed was…"')+meta+field('Default speaker for unlabeled lines','speaker')
 modal('Import source',top+form('import',`<input type="hidden" name="mode" value="${mode}"><input type="hidden" name="format" value="txt">${select('Add to Study','study',studyOpts(),study.id,null)}${inputs}<div id="preview"></div>`,mode==='feed'?'Save feed':'Preview import'),'wide')
}
async function submitImport(d,f){
 const {mode,study:sid,format,raw,...meta}=d
 if(mode==='feed'){await api('feed',{...meta,study:sid,permitted:!!meta.permitted});dialog.close();await reload(sid);return notify('Feed saved. Use News feeds to refresh.')}
 const box=$('#preview')
 if(draft){
  const result=await api('import',draft)
  dialog.close();view='sources';filters={};await reload(sid)
  notify(result.duplicate?'Already in library · linked to Study':'Source imported')
  await showSource(result.id);return
 }
 const data=mode==='json'?JSON.parse(raw.trim().replace(/^~~~(?:json)?|~~~$/gi,'').replace(/^\x60{3}(?:json)?|\x60{3}$/gi,'')):{source:meta,format,transcript:raw}
 data.studies=[sid]
 const p=await api('preview',data)
 draft=data
 box.innerHTML=`<div class="preview"><h3>${e(p.title)}</h3>${p.duplicate?'':`<p>${p.passages} passages · ${p.statements} statements · ${p.observations} candidate observations</p><b>${e(p.tags.join(' · '))}</b>${p.proposals.length?`<p>Needs review · ${e(p.proposals.join(', '))}</p>`:''}${p.preview.map(a=>`<p>${e(a.speaker||'Unknown')} ${time(a.start_ms)} — ${e(a.text)}</p>`).join('')}`}
 ${p.warnings.map(x=>`<p class="notice">${e(x)}</p>`).join('')}</div>`
 $('button.primary',f).textContent=p.duplicate?'Link existing source':'Confirm import'
 box.scrollIntoView({block:'center'})
}


function showTag(id){
 const t=tag(id)
 modal(t.label,`<p>${e(t.definition)}</p><small>${e(t.kind)} · ${e(t.aliases.join(' · '))}</small>
 <div class="row wrap">${btn('tag','Search this topic',id,'primary')}${btn('b-tag','People and institutions with this tag',id,'outline')}${btn('l-about','Language and culture','tag|'+id+'|'+t.label,'outline')}
 ${t.parent?btn('taginfo','↑ '+e(tagLabel(t.parent)),t.parent,'outline'):''}</div>
 ${t.related.map(([rel,other])=>btn('taginfo',e(rel+' · '+tagLabel(other)),other,'chip')).join('')}
 <details><summary>Edit tag</summary>${form('tag',field('Tag ID','id',id,'text','readonly')+ta('Definition','definition',t.definition,2)+field('Additional aliases, comma separated','aliases'))}</details>
 <details><summary>Merge and redirect</summary><p>Move evidence to the destination. The old name becomes an alias. Back up first.</p>${form('merge',field('Tag ID','id',id,'text','readonly')+select('Destination','target',allTags().filter(([i])=>i!==id),'','Select a tag')+check('Redirect this topic permanently','confirm'),'Merge tags')}</details>`)
}
const maps=mapping({activity:()=>interaction,state:()=>({ws,study,view,results,filters}),api,btn,tool,icon,e,text,modal,select,ta,field,form,check,queryString,notify,
 group,empty,drill,tagLabel,issue,date,link,who,pin,list,matrix,timeline,go,reload,
 openStudy:async (id,data)=>{study=ws.studies.find(x=>x.id===id);localStorage.study=id;await go('maps',data)},
 refreshMap:async (id,whole)=>{dialog.close();view='maps';filters=whole?{whole:'1'}:{};localStorage.study=id;await reload(id)}
})
const region=regional({state:()=>({ws,study,items,filter:filterRows}),api,btn,link,e,field,form,modal,select,save,face,date})
const deskAtlas=atlas({region,api,e,btn,field,select,form,modal,link,face,time,date,state:()=>({study,items,ws}),save})
const pulse=publicPulse({api,go,reload,notify,queryString,modal,btn,form,field,check,select,ta,e,icon,link,empty,dialog,btnEvidence:evidence,state:()=>({ws,study,filters,view})})
const news=newsroom({state:()=>({ws,study,filters}),api,btn,tool,icon,e,link,date,form,field,select,ta,check,modal,notify,empty,queryString,go,reload,activity:()=>interaction})
const bio=biography({ready:libraryReady,state:()=>({ws,study,view}),api,btn,tool,icon,e,text,link,date,modal,form,field,select,ta,check,notify,empty,queryString,save,go,list,dialog})
const carto=cartography({ready:libraryReady,state:()=>({ws,study,view}),api,btn,icon,e,link,date,modal,form,field,select,notify,empty,queryString,save,go,dialog,bio})
window.voxCarto=carto
const lang=language({ready:libraryReady,state:()=>({ws,study,view,openBio:id=>bio.open({id}),openMap:id=>carto.open({region:id,doc:{assoc:{filter:{},roles:[]}}})}),api,btn,icon,e,link,date,modal,form,field,select,notify,empty,queryString,save,go,dialog})
const jour=journeys({state:()=>({ws,study,view}),api,btn,e,link,modal,field,select,empty,queryString})
window.voxJourney=jour
const hist=historicalAtlas({state:()=>({ws,study,view}),api,btn,icon,e,link,modal,field,select,empty,queryString,dialog,save,notify})
const power=institutions({state:()=>({ws,study,view,openBio:id=>bio.open({id})}),api,btn,icon,e,link,modal,field,select,empty,queryString,dialog,save,notify})
const econ=economics({state:()=>({ws,study,view}),api,btn,icon,e,link,modal,field,select,empty,queryString,dialog,save,notify})
const scope=observatory({api,btn,icon,e,link,date,form,field,select,ta,check,modal,notify,empty,queryString,go})
async function action(a,v,b){
 if(a.startsWith('o-'))return scope.act(a,v,b)
 if(!['close','menu'].includes(a)&&!(a==='view'&&['observatory','biography','cartography','language'].includes(v))&&!a.startsWith('j-')&&(!a.startsWith('e-')||a==='e-pin')&&!(a==='view'&&['journeys','economics','institutions'].includes(v))&&(!a.startsWith('i-')||a==='i-pin')&&(!a.startsWith('l-')||a==='l-pin')&&(!a.startsWith('c-')||['c-person','c-directory','c-save','c-towidget'].includes(a))&&!['b-open','b-tag','b-tab','b-mode','b-country','b-more','b-pane','b-drop','b-close','b-compare','b-deep'].includes(a))await libraryReady()
 if(a.startsWith('b-'))return bio.act(a,v,b)
 if(a.startsWith('c-'))return carto.act(a,v,b)
 if(a.startsWith('l-'))return lang.act(a,v,b)
 if(a.startsWith('j-'))return jour.act(a,v,b)
 if(a.startsWith('e-'))return econ.act(a,v,b)
 if(a.startsWith('h-'))return hist.act(a,v,b)
 if(a.startsWith('i-'))return power.act(a,v,b)
 if(a==='instrument'){
  const w=study.widgets.find(x=>x.id===v),kind=suite[instrumentOf(w.type)]
  if(kind.workspace==='cartography')return carto.act('c-open',w.type==='cartography'?w.id:'',b)
  if(kind.workspace==='economics')return econ.open({})
  if(kind.workspace==='atlas')return hist.open({})
  if(kind.workspace==='institutions')return power.open({id:(w.inst||'').split(',')[0],year:w.year?+w.year:null})
  if(kind.workspace==='language')return w.type==='language'?lang.act('l-browse',w.id,b):lang.open({scope:{}})
  if(kind.workspace!=='biography')return go(kind.workspace)
  return w.type==='biography'&&w.subject?bio.open({id:w.subject}):bio.act('b-browse',v,b)
 }
 // A branch chosen on the map becomes the optional shared selection for this Study.
 if(a==='a-zoom')bus.emit(v?{type:'place',value:v,label:v.split('>').at(-1)}:null,'map')
 if(a.startsWith('rd-'))return region.act(a,v,b)
 if(a==='a-cloud'){
   const idx=await api('pulse')
   return modal('Choose sample',form('a-cloud',field('','widget',v,'hidden')+select('Public Pulse','case',idx.cases.map(c=>[c.id,c.title]),'',null)))
 }
 if(a.startsWith('a-'))return deskAtlas.act(a,v,b)
 if(a==='unpack'){
  const open=b.closest('.widget').toggleAttribute('data-open')
  b.textContent=open?'↙':'↗'
  b.title=open?'Restore footprint':'Expand in place'
  b.setAttribute('aria-label',b.title)
  return
 }
 if(a==='fold')return save({...study,widgets:study.widgets.map(w=>w.id===v?{...w,collapsed:!w.collapsed}:w)})
 if(a==='p-book'&&view!=='pulse')return pulse.book()
 if(a.startsWith('p-'))return pulse.act(a,v,b)
 if(a.startsWith('n-'))return news.act(a,v)
 if(a.startsWith('m-'))return maps.act(a,v)
 const widget=study.widgets.find(w=>w.id===v)
 switch(a){
 case 'close':dialog.close();break
 case 'menu':side.classList.toggle('visible');break
 case 'vault':return modal('Vault','<p>Open any saved Study. To return it to navigation, clear Keep in Vault in Study settings.</p>'+ws.studies.filter(s=>s.vault&&!s.layoutOnly).map(s=>'<p>'+btn('study',e(s.name),s.id,'outline')+'</p>').join(''))
 case 'study':bio.close();carto.close();lang.close();econ.close();hist.close();power.close();bus.emit(null);study=ws.studies.find(x=>x.id===v);localStorage.study=v;await go('board');break
 case 'view':if(v==='posts')return pulse.posts();if(v==='journeys'){side.classList.remove('visible');return jour.index()}if(v==='atlas'){side.classList.remove('visible');return hist.open({id:''})}if(v==='institutions'){side.classList.remove('visible');return power.open({})}if(v==='economics'){side.classList.remove('visible');return econ.open({})}if(v==='biography'){side.classList.remove('visible');return bio.open({})}if(v==='cartography'){side.classList.remove('visible');return carto.open({})}if(v==='language'){side.classList.remove('visible');return lang.open({scope:{}})}bio.close();await go(v);break
 case 'clear':await go(view);break
 case 'morepage':await go(view,{...filters,offset:(results.offset+items.length)%results.total});break
 case 'theme':await api('theme',{value:ws.theme==='dark'?'light':'dark'});await reload();carto.theme();jour.theme();hist.theme();power.theme();break
 case 'import':openImport(v||'text');break
 case 'importlink':openImport('text',source(v));break
 case 'clip':openImport('url',ws.headlines[+v]);break
 case 'feed':openImport('feed');break
 case 'refresh':{
  b.disabled=true
  const res=await api('refresh',{id:v});await reload();notify(res.problem||res.count+' headlines');break
 }
 case 'unfeed':await api('unfeed',{id:v});await reload();break
 case 'example':{
  const txt=await (await fetch('/example')).text()
  $('[name=raw]',dialog).value=txt;invalidate();break
 }
 case 'template':{
  const txt=await (await fetch('/template')).text()
  try{await navigator.clipboard.writeText(txt);b.textContent='Copied'}catch{$('[name=raw]',dialog).value=txt;invalidate()}
  break
 }
 case 'newstudy':case 'editor':{
  const s=a==='newstudy'?{}:study
  modal(s.id?'Study settings':'New Study',form(s.id?'editor':'newstudy',field('Name','name',s.name,'text','required maxlength="90"')+ta('Description','description',s.description,2)+field('Topics, comma separated','tags',s.tags?.join(', '))+
   (s.id?'':select('Start from a template or saved arrangement','template',[...Object.keys(ws.templates),...ws.studies.filter(x=>x.layoutOnly&&!Object.hasOwn(ws.templates,x.name)).map(x=>[x.id,x.name]),...ws.studies.filter(x=>!x.layoutOnly).map(x=>[x.id,'Layout · '+x.name])],'','Classic'))+
   select('Typography','typeface',['standard','literary','large'],s.typeface,null)+check('High contrast','contrast',s.contrast)+(s.id?check('Keep in Vault','vault',s.vault):''),s.id?'Save Study':'Create Study'));break
 }
 case 'filters':modal('Filter this view',form('filters',fields(filters)+field('Search words','q',filters.q),'Apply filters'),'wide');break
 case 'history':{
  const revisions=await api('history?study='+study.id)
  modal('Study history',`<p>Restore a layout, title and notes as a new revision. Library sources stay linked.</p>${revisions.map((rev,i)=>`<div class="srcrow"><div><b>${e(JSON.parse(rev.document).name)}</b><small>${e(rev.edited)}</small></div>${i?btn('restore','Restore',rev.id,'outline'):'Current'}</div>`).join('')}`);break
 }
 case 'restore':await api('restore-study',{id:study.id,revision:study.revision,from:v});dialog.close();await reload();break
 case 'addwidget':modal('Add widget',`<h3>Research instruments</h3><p>Each opens as a widget here and as a full workspace. They share one library of people, institutions, places, tags and evidence.</p><div class="chooser instruments">${Object.entries(suite).filter(([,x])=>ws.widgets.includes(x.widgets[0])).map(([,x])=>btn('add',icon(x.icon)+'<span><b>'+e(x.title)+'</b><small>'+e(x.summary)+'</small></span>',x.widgets[0],'outline')).join('')}</div><h3>Widgets</h3><div class="chooser">${ws.widgets.map(t=>btn('add',icon(headings[t][0])+headings[t][1],t,'outline')).join('')}</div>`,'wide');break
 case 'add':{
  if(v==='pulse')return go('pulse',{pin:true})
  const w={type:v,size:['sources','heatmap','cohorts'].includes(v)?2:1}
  if(v==='biography'||v==='quant')Object.assign(w,{linked:'yes',display:'compact'})
  if(v==='cartography'||v==='language')Object.assign(w,{linked:'yes',size:2})
  if(v==='histecon')Object.assign(w,{size:3,view:'coverage'})
  if(v==='atlas')Object.assign(w,{size:3,view:'world',year:'1100',density:'expanded'})
  if(v==='institution')Object.assign(w,{size:2,view:'dossier',inst:'',density:'expanded'})
  if(v==='journey')Object.assign(w,{linked:'yes',size:3,view:'map',density:'expanded'})
  if(view==='notes'&&!['notes','questions'].includes(v))view='board'
  await save({...study,widgets:[...study.widgets,w]});area.lastElementChild.lastElementChild?.scrollIntoView({block:'center'});break
 }
 case 'editwidget':if(widget.type==='institution')await power.prepare();editor(widget);break
 case 'remove':await save({...study,widgets:study.widgets.filter(w=>w.id!==v)});break
 case 'axis':editId=v;modal('Compare by',form('axis',select('Rows','axis',['speaker','category','organization','source'],widget.axis||(widget.type==='heatmap'?'speaker':'category'),null)));break
 case 'prev':case 'next':case 'slide':{
  const [key,index]=v.split('|');spot[key]=a==='slide'?+index:(spot[key]||0)+(a==='prev'?-1:1)
  const w=study.widgets.find(x=>x.id===key)
  $('.widgetbody',b.closest('section')).innerHTML=showDeck(w,filterRows(w));break
 }
 case 'data':modal('Workspace data',`<p>Saved locally in SQLite. Backups contain your research and notes. Media is cached separately.</p>
 <div class="row wrap">${btn('backup',icon('db')+'Create backup','','primary')}${btn('export','Export selection','','outline')}${btn('issues','Issue registry','','outline')}</div>
 <p id="saved"></p><details><summary>Demonstration corpus</summary><p>The starting collection emphasizes US public institutions. Selected speeches, interviews and documents illustrate distinct views and technical details. All excerpts have original links. Coverage is incomplete.</p></details>
 <details><summary>Illustrations and portraits</summary>${Object.entries(ws.media).map(([id,m])=>btn('credit',e(m.credit),id,'textlink')).join('<br>')}</details>
 <details><summary>Recovery</summary><p>Close Vox before restoring. From the checkout use python -m vox restore followed by the quoted backup path. A rollback copy is made first.</p></details>`);break
 case 'backup':$('#saved').textContent='Saved to '+(await api('backup',{})).saved;break
 case 'export':modal('Export observations',`<p>Current Study or library selection, across all result pages. Exports contain local text. Check rights before sharing.</p>${[['map','Argument map · JSON'],['json','JSON including lineage'],['csv','Observations CSV'],['summary','Summary CSV'],['pairs','Tag pairs CSV']].map(([format,l])=>`<a class="download" download href="/api/export?${e(queryString({...filters,study:isGlobal()?'':study.id,pinned:view==='pinned'?1:'',format}))}">${icon('download')} ${l}</a>`).join('')}`);break
 case 'credit':{
  const m=ws.media[v];modal('Visual credit',`<p>${e(m.credit)}</p><p>${e(m.license)}</p>${link(m.page,'Attribution')} · ${link(m.url,'Image')}<p>Retrieved · ${e(m.retrieved||'Not cached')}</p>`);break
 }
 case 'source':await showSource(v);break
 case 'linkstudy':editId=v;modal('Link to another Study',form('link',select('Study','study',studyOpts(),study.id,null),'Link source'));break
 case 'package':case 'transcript':{
  const data=await api(a+'?source='+v)
  modal(a==='package'?'Original import':'Original text',`<pre>${e(a==='package'?JSON.stringify(data,null,2):data.body||'Link only. Add a permitted transcript to inspect text.')}</pre>`,'wide');break
 }
 case 'drill':{
  const {rows,ids,title}=pointRefs.get(v)
  modal(title,`<p>${ids?ids.length+' observations · ':''}${rows.length} statements · ${group(rows.map(r=>r.source)).length} sources</p>${rows.map(r=>tile(r,true)+(ids?r.observations.filter(o=>ids.includes(o.id)).map(o=>position(o)).join(''):'')).join('')}`,'wide');break
 }
 case 'obs':{
  const r=currentRows(items,v)[0]
  if(r)await evidence(r.id)
  else await evidence((await api('search?observation='+v)).items[0].id)
  break
 }
 case 'evidence':await evidence(v);break
 case 'pin':await api('pin',{id:v,value:!ws.pins.includes(v)});await reload();if(dialog.open)await evidence(v);break
 case 'person':{
  const [known]=await Promise.all([bio.resolve('speaker:'+v),maps.profile(v)])
  $('.modalbody',dialog).insertAdjacentHTML('afterbegin',(known?btn('b-open','Biography dossier ⤢',known.id,'outline'):'')+btn('p-profile','Professional history',v,'outline'));break
 }
 case 'confirm':modal('Confirm attribution',form('confirm',field('Speaker name','name',current.name,'text','required')+select('Use an existing identity only if verified','speaker_id',ws.people.map(p=>[p.identity_key,p.name+' · '+p.identity_key]),'','New identity')));break
 case 'annotate':{
  const r=current
  modal('Add a statement',form('annotate',ta('Exact quote from this passage','quote',r.passages.find(x=>x.id===r.passage).body,4,'required')+
   field('Headline','headline','','text','required')+ta('Explanation','explanation','',2)+select('Evidence type','kind',ws.kinds,'reported observation',null)+field('Caveat','caveat')+
   field('Topics, comma separated','tags',r.tags.map(tagLabel).join(', '),'text','list="terms"')+`<datalist id="terms">${ws.tags.map(t=>`<option value="${e(t.label)}">`).join('')}</datalist>`+
   check('Overlooked detail','minor')+select('Relation to original statement','relation',['supports','qualifies','contradicts','corrects','related'],'','None')+observationFields(),'Save statement'),'wide');syncRubric();break
 }
 case 'correct':{
  let o=current?.history.find(x=>x.id===v)
  if(!o){const hit=(await api('search?observation='+v)).items[0];current=await api('statement?id='+hit.id);o=current.history.find(x=>x.id===v)}
  selectedObs=o
  modal('Review observation',form('correct',`<blockquote>${e(current.quote)}</blockquote><p>This preserves the previous record. Select abstain to withdraw an unsupported score.</p>${observationFields(o)}`,'Save reviewed observation'));syncRubric();break
 }
 case 'tag':bio.close();lang.close();econ.close();hist.close();power.close();await go('library',{tag:v});break
 case 'taginfo':showTag(v);break
 case 'candidates':modal('Proposed topics',ws.pending.map(c=>btn('approve',e(c.raw),c.term,'outline')).join('')||empty('No proposals awaiting review.'));break
 case 'approve':editId=v;modal('Review proposal',form('approve',field('Name','label',ws.pending.find(c=>c.term===v).raw)+ta('Definition','definition','',2)+select('Parent','parent',allTags())+select('Or map to an existing term','target',allTags(),'','Create new term'),'Approve'));break
 case 'issues':modal('Issue registry',btn('newissue',icon('plus')+'Define issue','','outline')+ws.issues.map(q=>btn('rubric',e(q.proposition)+' · v'+q.version,q.id+'|'+q.version,'download')).join(''));break
 case 'rubric':{
  const q=issue(...v.split('|'))
  modal('Issue rubric',`<small>${e(q.domain)} · ${e(q.id)} · v${q.version}</small><h2>${e(q.proposition)}</h2><p>${e(q.scope)}</p>${[-2,-1,0,1,2].map(n=>`<p><span class="badge c${n+2}">${n}</span> ${e(q.rubric[n])}</p>`).join('')}<p>Conditional, ambiguous, quoted, sarcastic, contradictory, unknown and abstained records have no numeric score.</p>${btn('newissue','New rubric version',v,'outline')}`);break
 }
 case 'newissue':{
  const q=v?issue(...v.split('|')):{rubric:issue('care').rubric}
  modal('Define an issue',form('issue',field('Stable ID','id',q.id,'text',v?'readonly':'required')+field('Question or proposition','proposition',q.proposition,'text','required')+field('Domain','domain',q.domain)+ta('Scope and exclusions','scope',q.scope,2)+field('Language aliases','aliases',q.aliases?.join(', '))+[-2,-1,0,1,2].map(n=>field('Level '+n,'level'+n,q.rubric[n])).join('')+field('Valid from','valid_from',q.valid_from,'date')+field('Through','valid_to',q.valid_to,'date'),'Save new version'));break
 }
 }
}

async function submit(f,submitter){
 const data=Object.fromEntries(new FormData(f)),name=f.getAttribute('data-name')
 if(name.startsWith('b-'))return bio.submit(name,data,f)
 if(name.startsWith('c-'))return carto.submit(name,data)
 if(name==='rd-tags')return region.tags(data)
 if(name==='rd-palette')return region.submit(data)
 if(name==='a-cloud')return save({...study,widgets:study.widgets.map(w=>w.id===data.widget?{...w,pulse:{case:data.case}}:w)})
 if(name==='a-entry')return deskAtlas.submit(data)
 if(name.startsWith('p-'))return pulse.submit(name,data,f)
 if(name.startsWith('o-'))return scope.submit(name,data,f)
 if(name.startsWith('n-'))return news.submit(name,data,f,submitter)
 if(name.startsWith('m-'))return maps.submit(name,data,f)
 if(name==='import')return submitImport(data,f)
 if(name==='filters'){
  if(view==='maps'&&filters.whole)data.whole='1'
  return go(view,Object.fromEntries(Object.entries(data).filter(([,v])=>v)))
 }
 if(name==='newstudy'||name==='editor'){
  const doc={...data,vault:!!data.vault,contrast:!!data.contrast,tags:data.tags.split(',').map(t=>t.trim()).filter(Boolean)}
  if(name==='editor')return save({...study,...doc})
  const next=await api('study',{...doc,widgets:[{type:'sources',size:2},{type:'details'},{type:'insights'},{type:'heatmap',size:2},{type:'notes'},{type:'timeline',size:2}]})
  view='board';filters={};localStorage.study=next.id;dialog.close();return reload(next.id)
 }
 if(name==='widget'||name==='axis'){
  const widgets=structuredClone(study.widgets),index=widgets.findIndex(w=>w.id===editId)
  if(name==='axis')widgets[index].axis=data.axis
  else{
   const {index:to,size,pinned,tint,color,...rest}=data
   const [w]=widgets.splice(index,1)
   widgets.splice(+to,0,{...w,...rest,color:tint?color:"",size:+size,pinned:!!pinned})
  }
  return save({...study,widgets})
 }
 if(name==='link')await api('link',{...data,source:editId})
 if(name==='confirm'){await api('profile',{...data,passage:current.passage});await reload();return evidence(current.id)}
 if(name==='annotate'){
  const obs=getObservation(data)
  const result=await api('statement',{...data,minor:!!data.minor,passage:current.passage,related:data.relation?current.id:null,observations:obs?[obs]:[]})
  await reload();return evidence(result.id)
 }
 if(name==='correct'){await api('correct',{...getObservation(data),supersedes:selectedObs.id});await reload();return evidence(current.id)}
 if(name==='tag'||name==='approve'||name==='merge'){
  if(name==='merge'&&(!data.target||!data.confirm))throw Error('Select a destination and confirm the redirect.')
  if(name==='approve'&&!data.target&&!data.definition.trim())throw Error('Write a definition for the new term.')
  await api('tag',name==='approve'?{...data,id:editId,approve:true}:data)
 }
 if(name==='issue')await api('issue',{...data,aliases:data.aliases.split(',').filter(Boolean),rubric:Object.fromEntries([-2,-1,0,1,2].map(n=>[n,data['level'+n]]))})
 dialog.close();await reload();notify('Saved')
}
function invalidate(){
 if(!draft)return
 draft=null
 $('#preview').innerHTML=''
 $('form button.primary',dialog).textContent='Preview import'
}
document.addEventListener('click',ev=>{
 const b=ev.target.closest('button[data-act],g[data-act="a-point"],g[data-act="e-stop"]')
 if(!b)return
 interaction++
 clearTimeout(timer)
 action(b.dataset.act,b.dataset.val,b).catch(x=>notify(x.message,true))
})
document.addEventListener('error',ev=>{if(ev.target.tagName==='IMG')ev.target.hidden=true},true)
document.addEventListener('submit',async ev=>{
 ev.preventDefault()
 if(ev.submitter)ev.submitter.disabled=true
 try{await submit(ev.target,ev.submitter)}catch(x){notify(x.message,true)}finally{if(ev.submitter)ev.submitter.disabled=false}
})
document.addEventListener('input',ev=>{
 const el=ev.target
 if(el.id==='map-search'){clearTimeout(timer);timer=setTimeout(()=>maps.search(el.value).catch(x=>notify(x.message,true)),160)}
 if(el.matches('.search input')&&!el.closest('#bio-space,#carto-space,#lang-space,#econ-space,#atlas-space,#inst-space,dialog')){
  clearTimeout(timer)
  const q=el.value
  timer=setTimeout(()=>{view='library';filters=q?{q}:{};render().catch(x=>notify(x.message,true))},180)
 }
 if(el.id==='findtag')$('#tagtree').innerHTML=tagTree(el.value.toLowerCase())
 if(el.closest('[data-name=import]'))invalidate()
 if(el.name==='status'||el.name==='rubric')syncRubric()
})
document.addEventListener('change',async ev=>{
 if(ev.target.id!=='upload')return
 const file=ev.target.files[0]
 if(!file)return
 if(file.size>10000000)return notify('Choose a file under 10 MB.',true)
 const f=ev.target.form
 f.elements.raw.value=await file.text()
 f.elements.format.value=file.name.split('.').pop().toLowerCase()
 if(f.elements.namedItem('title')&&!f.elements.namedItem('title').value)f.elements.namedItem('title').value=file.name.replace(/\.[^.]+$/,'')
 invalidate()
})
document.addEventListener('keydown',ev=>{
 if(ev.target.matches('g[data-act="a-point"],g[data-act="e-stop"]')&&['Enter',' '].includes(ev.key)){ev.preventDefault();ev.target.dispatchEvent(new MouseEvent('click',{bubbles:true}))}
 if((ev.ctrlKey||ev.metaKey)&&ev.key.toLowerCase()==='k'&&!dialog.open){ev.preventDefault();$(power.isOpen()?'#inst-q':econ.isOpen()?'#econ-q':hist.isOpen()?'#atlas-q':lang.isOpen()?'#lang-q':carto.isOpen()?'#ct-q':'.search input').focus()}
 if(ev.key==='Escape')side.classList.remove('visible')
})
area.addEventListener('dragstart',ev=>{
 drag=ev.target.closest('.widgettitle')?.parentElement.dataset.widget
 if(drag)ev.dataTransfer.setData('text/plain',drag)
})
area.addEventListener('dragover',ev=>{
 const target=ev.target.closest('.widget')
 if(!drag||!target)return
 ev.preventDefault();$('.over')?.classList.remove('over');target.classList.add('over')
})
area.addEventListener('dragend',()=>{drag=null;$('.over')?.classList.remove('over')})
area.addEventListener('drop',ev=>{
 ev.preventDefault()
 const dest=ev.target.closest('.widget')?.dataset.widget
 if(!drag||!dest||dest===drag)return
 const widgets=structuredClone(study.widgets)
 const i=widgets.findIndex(w=>w.id===dest)
 const [w]=widgets.splice(widgets.findIndex(w=>w.id===drag),1)
 w.section=study.widgets[i].section||'';w.pinned=study.widgets[i].pinned;widgets.splice(i,0,w)
 save({...study,widgets}).catch(x=>notify(x.message,true))
})
openDesk().catch(err=>{area.textContent='Unable to open workspace. '+err.message})

definitions({api,e,modal,btn})
