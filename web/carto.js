// Cartography · the Cartographic Observatory. One implementation serves the Study widget, the full
// workspace and the contextual openings. The map itself is web/mapkit.js; people, claims and Studies come
// from the shared knowledge queries; everything geographic comes from the shared library catalogue.
import {bus,reader,opener,openers} from './instruments.js'
import {openMap,blank,classes,number,sphere,ROLE_COLOR} from './mapkit.js'
export {blank}
const LIVE=2   // Live maps kept inside a Study. Older ones become still pictures.
export function cartography({ready,state,api,btn,icon,e,link,date,modal,form,field,select,notify,empty,queryString,save,go,dialog,bio}){
 const get=reader(api),q=o=>String(queryString(o))
 const act=(a,title,v='',cls='textlink',tip='')=>btn('c-'+a,title,v,cls,tip)
 let cat=null,space=null
 const live=new Map()          // widget id → {map,node}
 // The workspace edits S.docs[S.side]. A second document exists only while two maps are compared.
 const S={docs:[blank()],maps:[],side:0,left:'layers',right:null,pick:null,tab:'overview',from:null,saved:null,query:null,browse:null,token:0,dirty:false,region:null,history:[]}
 const catalog=async()=>cat??=await get('geo-catalog')
 const doc=()=>S.docs[S.side]
 const findLayer=id=>{for(const d of cat.datasets){const l=d.layers?.find(l=>l.id===id);if(l)return {d,l}}return null}
 const indicators=async()=>S.ind??=(await get('geo-values')).indicators
 const isOpen=()=>!!space&&!space.hidden
 const size=n=>n>=1e9?(n/1e9).toFixed(2)+' GB':n>=1e6?(n/1e6).toFixed(1)+' MB':Math.max(1,Math.round(n/1e3))+' KB'
 const clean=f=>Object.fromEntries(Object.entries(f||{}).filter(([k,v])=>v&&!k.endsWith('Label')))
 const kindName={country:'Country',disputed:'Disputed area',adm1:'First-level division',adm2:'Second-level division',city:'Populated place'}
 // ---------------------------------------------------------------- legends
 const unit=u=>u?' <small>'+e(u)+'</small>':''
 const plain=x=>x.toLocaleString('en-US',{maximumFractionDigits:2})
 function legend(l){
  const s=l.style||{}
  if(s.kind==='steps')return `<div class="ct-legend">${s.stops.map(([a,c],i)=>`<span><i style="background:${c}"></i>${i+1<s.stops.length?(i?plain(a)+'–'+plain(s.stops[i+1][0]):'under '+plain(s.stops[1][0])):plain(a)+' or more'}</span>`).join('')}${s.unit?`<small>${e(s.unit)}</small>`:''}</div>`
  if(s.kind==='category')return `<div class="ct-legend">${s.classes.slice(0,18).map(([v,c,label])=>`<span><i style="background:${c}"></i>${e(label||v)}</span>`).join('')}${s.other?`<span><i style="background:${s.other}"></i>Other or not recorded</span>`:''}</div>`
  if(l.geometry==='elevation')return `<div class="ct-legend ramp"><i style="background:linear-gradient(90deg,${s.stops.map(x=>x[1]).join(',')})"></i><small>${number(s.stops[0][0])} to ${number(s.stops.at(-1)[0])} m</small></div>`
  return s.color?`<div class="ct-legend"><span><i style="background:${s.color}"></i>${e(l.title)}</span></div>`:''
 }
 function statLegend(d){
  if(!d)return ''
  const i=d.indicator,n=Object.keys(d.values).length
  const body=i.form==='total'?`<span><i class="ct-dot"></i>Circle area is proportional · largest ${number(d.max,i.unit)}</span>`:
   d.colors.map((c,k)=>`<span><i style="background:${c}"></i>${k===0?(d.stops.length?'under '+number(d.stops[0],i.unit):'all values'):k===d.stops.length?number(d.stops[k-1],i.unit)+' or more':number(d.stops[k-1],i.unit)+' – '+number(d.stops[k],i.unit)}</span>`).join('')
  return `<div class="ct-legend">${body}<span><i class="ct-none"></i>No value</span></div><small>${e(d.period)} · ${n} places · ${e(i.unit||'')}</small>`
 }
 // ---------------------------------------------------------------- Study widget
 function widget(w){
  return `<div class="ct-w" data-carto="${e(w.id)}"><div class="ct-map" aria-label="Map"><div class="ct-wait">Map loads when it is in view</div></div><div class="ct-foot"></div></div>`
 }
 const widgetDoc=w=>w.map?.schema?w.map:{...blank(),assoc:{filter:{},roles:[]}}
 const seen=new IntersectionObserver(list=>{for(const x of list)if(x.isIntersecting)start(x.target);else pause(x.target)},{rootMargin:'120px'})
 const widgetOf=node=>(state().study?.widgets||[]).find(x=>x.id===node.closest('[data-carto]')?.dataset.carto)
 async function start(node){
  const w=widgetOf(node)
  if(!w||live.has(w.id)||isOpen()||node.dataset.busy)return
  node.dataset.busy='1'
  try{
   await catalog()
   if(!node.isConnected)return
   while(live.size>=LIVE)await freeze(live.keys().next().value)
   const canvas=node.querySelector('.ct-map'),still=canvas.querySelector('canvas.ct-still')
   const box=document.createElement('div');box.className='ct-canvas';canvas.append(box)
   const linked=w.linked!=='no'
   const base=widgetDoc(w),d=follow(w,base)
   const m=await openMap(box,d,{catalog:cat,api:get,compact:true,on:{
    first:()=>{still?.remove();canvas.querySelector('.ct-wait')?.remove()},
    pick:p=>widgetPick(w,p),hover:h=>tip(node,h,m),data:()=>foot(node,w),
    error:msg=>node.dataset.error=msg}})
   if(!node.isConnected||isOpen()){m.destroy();box.remove();return}
   live.set(w.id,{map:m,node,box,base,linked});foot(node,w)
   canvas.querySelector('.ct-wait')?.remove()
  }catch(err){node.querySelector('.ct-map').innerHTML=`<div class="ct-wait">${e(webgl(err))}</div>`}
  finally{delete node.dataset.busy}
 }
 const webgl=err=>/webgl/i.test(err.message||err)?'This browser could not start its map graphics. The list below the map still works.':'The map could not be opened. '+(err.message||err)
 async function freeze(id){
  const x=live.get(id);if(!x)return
  live.delete(id)
  const pic=x.node.isConnected&&await x.map.still()
  x.map.destroy();x.box.remove()
  if(pic&&x.node.isConnected){pic.className='ct-still';x.node.querySelector('.ct-map').prepend(pic)}
 }
 function pause(node){const id=node.dataset.carto;if(live.has(id))freeze(id)}
 // A followed selection narrows the associations and outlines the region. It never moves another widget's map.
 function follow(w,base){
  const sel=w.linked!=='no'&&bus.current,extra=sel&&bus.query(sel)
  if(!extra)return base
  const d=structuredClone(base)
  if(sel.type==='region'){d.select=sel;return d}
  if(d.assoc)d.assoc.filter={...clean(d.assoc.filter),...extra}
  return d
 }
 function foot(node,w){
  const m=live.get(w.id)?.map,d=widgetDoc(w),box=node.querySelector('.ct-foot');if(!box)return
  const a=m?.data.assoc,on=d.layers.filter(x=>x.visible!==false).map(x=>findLayer(x.id)?.l).filter(Boolean),keyed=on.filter(l=>l.style?.kind).slice(0,2),names=on.filter(l=>!keyed.includes(l)).map(l=>l.title)
  const sel=w.linked!=='no'&&bus.current
  box.innerHTML=`${sel&&['region','area'].includes(sel.type)?`<div class="bio-follow">Selected · <b>${e(sel.label)}</b> ${act('clear','Clear')} ${sel.type==='region'?act('dossier','Open place',sel.value):''}</div>`:''}
   ${m?.data.stat?`<b>${e(m.data.stat.indicator.name)}</b>${statLegend(m.data.stat)}`:''}
   ${keyed.map(l=>`<b>${e(l.title)}</b>${legend(l)}`).join('')}
   <div class="ct-line"><small>${[a&&`${a.placed} of ${a.total} records have a recorded place`,names.length&&names.join(' · ')].filter(Boolean).map(e).join(' — ')||(keyed.length?'':'Select a place on the map')}</small>${act('open','Open workspace ⤢',w.id,'outline')}</div>`
 }
 function tip(node,h,m){
  let t=node.querySelector('.ct-tip')
  if(!h){t?.remove();return}
  if(!t){t=document.createElement('div');t.className='ct-tip';node.querySelector('.ct-map,.ct-stage')?.append(t)}
  const i=m?.data.stat?.indicator
  t.innerHTML=`<b>${e(h.name)}</b>${i?` ${h.value==null?'no value':number(h.value,i.unit)}${unit(i.unit&&!i.unit.startsWith('%')?i.unit:'')}`:''}`
 }
 function widgetPick(w,p){
  if(p.type==='assoc')return modal(p.name,assocList(p.items))
  if(p.type==='link')return linkDetail(p,clean(widgetDoc(w).assoc?.filter),true)
  const one=p.features[0]
  if(one&&!p.region)return modal(findLayer(one.layer)?.l.title||'Feature',featureCard(one))
  if(p.region)bus.emit(bus.current?.value===p.region.id?null:{type:'region',value:p.region.id,label:p.region.name},w.id)
 }
 bus.listeners.add(()=>{
  for(const [id,x] of live){const w=widgetOf(x.node);if(w&&x.linked){x.map.set(follow(w,x.base)).then(()=>foot(x.node,w))}}
 })
 function hydrate(root=document){
  for(const [id,x] of [...live])if(!x.node.isConnected){x.map.destroy();live.delete(id)}
  for(const node of root.querySelectorAll('[data-carto]')){seen.observe(node);const w=widgetOf(node);if(w)catalog().then(()=>foot(node,w))}
 }
 function editor(w){
  const d=widgetDoc(w)
  return `<p>Choose what this map shows in the workspace: layers, an indicator, a region and which people or institutions appear. Then use “Save to widget”.</p>
   <p>${d.layers.length} thematic layer${d.layers.length===1?'':'s'}${d.stat?' · one indicator':''}${d.assoc?' · recorded associations':''}</p>
   ${act('open','Open this map in the workspace ⤢',w.id,'outline')}
   ${select('Follow selections in this Study','linked',[['yes','Yes · a person, tag or place selected elsewhere filters this map'],['no','No · keep this map independent']],w.linked||'yes',null)}`
 }
 // ---------------------------------------------------------------- shared pieces
 const roleDot=r=>`<i class="ct-role" style="background:${ROLE_COLOR[r]||'#64748b'}"></i>`
 function assocList(items){
  const roles=items.length&&S.roles||{}
  return `<div class="ct-assoc">${items.map(x=>`<p>${roleDot(x.role)}<span>${act('person',e(x.name),x.entity,'bio-ref')} <small>${e(ROLE[x.role]||x.role)}${x.via?' · '+e(x.via_name):''}${x.started?' · '+e(x.started):''}</small>
    <small class="ct-how">${e(x.path)} · ${e(x.certainty)} · ${x.evidence} source${x.evidence===1?'':'s'}${x.match==='candidate'?' · place match not confirmed':''}${x.basis==='gazetteer position'?' · position from the gazetteer':''}</small></span></p>`).join('')}</div>`
 }
 const ROLE={birthplace:'Birthplace',residence:'Residence',professional:'Professional location',jurisdiction:'Jurisdiction or constituency',seat:'Institutional headquarters',event:'Historical activity or event',subject:'Territory discussed',education:'Education · at the institution’s seat',employment:'Employment · at the institution’s seat',office:'Office held · at the institution’s seat',affiliation:'Affiliation · at the institution’s seat'}
 function fieldValue(f,v){
  if(v===null||v===undefined||v==='')return '<span class="muted">not recorded</span>'
  if(f.type==='flag')return v===1||v===true?'Yes':v===0||v===false?'No':'not recorded'
  if(f.type==='number')return f.unit&&/^US\$/.test(f.unit)?'$'+Math.round(v).toLocaleString('en-US')+(f.unit.length>3?' '+e(f.unit.slice(4)):''):(f.name==='year_built'?v:(+v).toLocaleString('en-US',{maximumFractionDigits:+v<10?2:1}))+(f.unit&&f.unit!=='count'?' '+e(f.unit.replace('% of parcel','% of the parcel')):'')
  return e(v)
 }
 function featureCard(f,open=false){
  const {d,l}=findLayer(f.layer)||{};if(!l)return ''
  const p=f.properties,known=(l.fields||[]).filter(x=>p[x.name]!==undefined&&p[x.name]!==''&&p[x.name]!==-1)
  const title=p[l.label]||l.title
  return `<section class="ct-feature"><h4>${e(title)} <small>${e(l.title)}</small></h4>
   <dl>${known.filter(x=>x.name!==l.label).map(x=>`<dt>${e(x.label)}</dt><dd>${fieldValue(x,p[x.name])}</dd>`).join('')}</dl>
   ${l.feature&&p[l.feature]!==undefined?act('feature','Full record',d.id+'|'+p[l.feature],'outline'):''}
   ${l.note?`<p class="ct-note">${e(l.note)}</p>`:''}<small>${e(d.publisher)} · ${e(d.coverage.period||'')} ${act('about','Source and limitations',d.id)}</small></section>`
 }
 // ---------------------------------------------------------------- workspace
 function mount(){
  if(space)return
  space=document.createElement('section');space.id='carto-space';space.hidden=true;space.setAttribute('aria-label','Cartography workspace')
  document.body.append(space)
  space.addEventListener('input',ev=>{
   const t=ev.target
   if(t.id==='ct-q'){clearTimeout(S.timer);S.timer=setTimeout(()=>suggest(t.value.trim()),120)}
   if(t.dataset.opacity){const x=doc().layers.find(x=>x.id===t.dataset.opacity);x.opacity=+t.value;later()}
   if(t.dataset.period){const x=doc().layers.find(x=>x.id===t.dataset.period);x.period=+t.value;t.nextElementSibling.textContent=t.value;later()}
   if(t.dataset.stat==='opacity'){doc().stat.opacity=+t.value;const m=S.maps[S.side]?.map;if(m?.getLayer('s-fill'))m.setPaintProperty('s-fill','fill-opacity',+t.value)}
   if(t.dataset.stat==='year'){const ps=S.maps[S.side].data.stat.periods;t.nextElementSibling.textContent=ps[+t.value].period;clearTimeout(S.year);S.year=setTimeout(()=>{doc().stat.period=ps[+t.value].period;apply()},140)}
   if(t.dataset.where)filterSoon(t.closest('.ct-filter').dataset.layer)
   if(t.id==='ct-lib'){clearTimeout(S.timer);S.timer=setTimeout(()=>{S.browse={...S.browse,q:t.value};libraryList()},120)}
  })
  dialog.addEventListener('input',ev=>{if(ev.target.id==='ct-ind'){const v=ev.target.value.toLowerCase();for(const b of dialog.querySelectorAll('.ct-inds button'))b.hidden=!b.textContent.toLowerCase().includes(v)}})
  space.addEventListener('change',ev=>{
   const t=ev.target
   if(t.matches('input[data-act]'))handle(t.dataset.act,'',t).catch(x=>notify(x.message,true))
   if(t.dataset.role){const a=doc().assoc,all=Object.keys(ROLE);let r=a.roles?.length?a.roles:all;r=t.checked?[...r,t.dataset.role]:r.filter(x=>x!==t.dataset.role);a.roles=r.length===all.length?[]:r.length?r:[t.dataset.role];apply();left()}
   if(t.dataset.level){doc().level=t.value;apply()}
   if(t.dataset.where)filterSoon(t.closest('.ct-filter').dataset.layer)
  })
  space.addEventListener('pointerdown',ev=>{if(!ev.target.closest('.ct-find'))space.querySelector('.ct-suggest').hidden=true})
  space.addEventListener('dragstart',ev=>{const c=ev.target.closest?.('[data-layer-card]');if(c){S.drag=c.dataset.layerCard;ev.dataTransfer.effectAllowed='move'}})
  space.addEventListener('dragover',ev=>{if(S.drag&&ev.target.closest?.('[data-layer-card]'))ev.preventDefault()})
  space.addEventListener('drop',ev=>{const c=ev.target.closest?.('[data-layer-card]');if(!S.drag||!c)return;ev.preventDefault();move(S.drag,doc().layers.findIndex(x=>x.id===c.dataset.layerCard));S.drag=null})
  document.addEventListener('keydown',ev=>{
   if(!isOpen()||ev.defaultPrevented||dialog.open||[...document.querySelectorAll('#bio-space:not([hidden]),#lang-space:not([hidden]),#econ-space:not([hidden]),#atlas-space:not([hidden]),#inst-space:not([hidden])')].some(x=>+x.style.zIndex>+space.style.zIndex))return
   if(ev.key==='Escape'){if(S.toolName){useTool(null)}else if(space.querySelector('.ct-suggest:not([hidden])'))space.querySelector('.ct-suggest').hidden=true;else close();ev.preventDefault()}
   if(ev.key==='Enter'&&S.toolName==='area'&&!ev.target.closest('input,button'))finishArea()
   if(ev.key==='Backspace'&&S.toolName&&!ev.target.closest('input')){S.maps[S.side].undo();ev.preventDefault()}
  })
 }
 // target: {widget}, {map (saved document)}, {region}, {entity,name}, {doc}, {place path}
 async function open(target={}){
  mount();await catalog()
  if(dialog.open)dialog.close()
  const st=state()
  if(target.widget){S.docs=[structuredClone(widgetDoc(target.widget))];S.from=target.widget.id;S.saved=null}
  else if(target.map){S.docs=[target.map.document];S.saved={id:target.map.id,name:target.map.name,revision:target.map.revision};S.from=null}
  else if(target.doc){S.docs=[{...blank(),...target.doc}];S.saved=null;S.from=null}
  else if(!isOpen()&&!S.used)S.docs=[{...blank(),assoc:{filter:{},roles:[]}}]
  S.used=true
  if(target.entity){S.docs[0].assoc={filter:{ids:target.entity,idsLabel:target.name},roles:[]};S.docs[0].links=false}
  S.side=0;S.docs.length=target.keep?S.docs.length:1;S.toolName=null
  for(const id of [...live.keys()])await freeze(id)
  space.hidden=false;document.body.classList.add('carto-open')
  space.style.zIndex=Math.max(30,...[...document.querySelectorAll('#bio-space,#lang-space,#econ-space,#atlas-space,#inst-space')].map(x=>+x.style.zIndex||0))+1
  frame();left();await maps()
  if(target.entity)await frameEntity()
  if(target.region)await choose({id:target.region},{fit:true})
  else if(doc().select?.type==='region')await choose({id:doc().select.value,name:doc().select.label},{fit:false})
  else if(!target.entity){S.right=null;right()}
 }
 async function frameEntity(){
  const m=S.maps[0];if(!m)return
  await m.set(doc())
  const items=(m.data.assoc?.items||[]).filter(x=>x.lon!=null),pts=items.filter(x=>x.precise)
  if(pts.length){const xs=pts.map(p=>p.lon),ys=pts.map(p=>p.lat);m.fit([Math.min(...xs)-.6,Math.min(...ys)-.4,Math.max(...xs)+.6,Math.max(...ys)+.4],{maxZoom:7})}
  S.right='entity';S.pick={items:m.data.assoc?.items||[],name:doc().assoc.filter.idsLabel};right()
 }
 async function maps(){
  for(const m of S.maps)m?.destroy();S.maps=[]
  const stage=space.querySelector('.ct-stages')
  stage.innerHTML=S.docs.map((_,i)=>`<div class="ct-stage" data-side="${i}">${S.docs.length>1?`<span class="ct-side">${'AB'[i]}</span>`:''}<div class="ct-canvas"></div></div>`).join('')
  const ticket=++S.token
  for(const [i,d] of S.docs.entries()){
   const node=stage.children[i]
   node.addEventListener('pointerdown',()=>{if(S.side!==i){S.side=i;for(const s of stage.children)s.classList.toggle('on',+s.dataset.side===S.side);left()}},true)
   node.classList.toggle('on',i===S.side&&S.docs.length>1)
   try{
    const m=await openMap(node.querySelector('.ct-canvas'),d,{catalog:cat,api:get,on:{
     pick:p=>picked(p,i),hover:h=>tip(node,h,S.maps[i]),error:m=>{S.error=m},
     view:v=>{if(i===S.side&&Math.floor(v.zoom)!==Math.floor(S.docs[i].view?.zoom??-1))leftSoon();S.docs[i].view=v;S.docs.forEach((x,k)=>{if(k!==i){x.view=v;S.maps[k]?.jump(v)}});dirty()},
     data:()=>{if(i===S.side&&!S.painting)leftSoon()},first:t=>{S.first=t},measure:measureBox,area:areaDrawn}})
    if(ticket!==S.token||!isOpen()){m.destroy();return}
    S.maps[i]=m
   }catch(err){node.innerHTML=`<div class="ct-wait">${e(webgl(err))}</div>`}
  }
  left()
 }
 const dirty=()=>{S.dirty=true}
 const later=()=>{clearTimeout(S.later);S.later=setTimeout(()=>apply(),45)}
 const leftSoon=()=>{clearTimeout(S.leftTimer);S.leftTimer=setTimeout(left,60)}
 async function apply(){
  const m=S.maps[S.side];if(!m)return
  dirty();S.painting=true
  try{await m.set(doc())}finally{S.painting=false}
  if(S.docs.length>1){const o=S.docs[1-S.side];for(const k of ['select','area','compare'])o[k]=doc()[k];await S.maps[1-S.side]?.set(o)}
  leftSoon()
 }
 function close(){
  if(!space||space.hidden)return
  for(const m of S.maps)m?.destroy()
  S.maps=[];space.hidden=true;document.body.classList.remove('carto-open')
  if(location.hash.startsWith('#map'))history.replaceState(null,'',location.pathname)
  for(const node of document.querySelectorAll('[data-carto]')){seen.unobserve(node);seen.observe(node)}
 }
 function frame(){
  const st=state(),study=st.view!=='library'&&st.study
  space.innerHTML=`<header class="bio-bar ct-bar"><div><b>Cartography</b><span>Cartographic Observatory</span></div>
   <div class="ct-find"><label class="search">${icon('search',18)}<input id="ct-q" type="search" autocomplete="off" placeholder="Find a country, region or city" aria-label="Find a place"></label><div class="ct-suggest" hidden></div></div>
   <div class="ct-tools" role="toolbar" aria-label="Map tools">${act('panel','Layers','layers','outline')}${act('panel','Library','library','outline')}${act('tool','Draw area','area','outline','Select everything recorded inside a drawn area')}${act('tool','Measure','line','outline','Distance and area')}${act('split','Two maps','','outline','Compare two maps side by side')}${act('panel','Saved maps','saved','outline')}</div>
   <div class="spacer"></div><span class="ct-name">${S.saved?e(S.saved.name):''}</span>${act('save','Save map','','outline')}
   ${act('close',study?'← '+e(study.name.length>28?study.name.slice(0,27)+'…':study.name):'Close','','primary','Return to the Study')}</header>
   <div class="ct-body"><nav class="ct-left" aria-label="Map contents"></nav><div class="ct-stages"></div><article class="ct-right" aria-live="polite" hidden></article><div class="ct-hint" hidden></div></div>`
 }
 // ---- left panel
 function left(){
  const node=space?.querySelector('.ct-left');if(!node)return
  for(const b of space.querySelectorAll('.ct-tools button')){b.classList.toggle('lit',b.dataset.act==='c-panel'&&b.dataset.val===S.left||b.dataset.act==='c-tool'&&b.dataset.val===S.toolName||b.dataset.act==='c-split'&&S.docs.length>1)}
  node.hidden=!S.left
  if(S.left==='layers')return layersPanel(node)
  if(S.left==='library')return libraryPanel(node)
  if(S.left==='saved')return savedPanel(node)
 }
 function layersPanel(node){
  const d=doc(),m=S.maps[S.side],stat=m?.data.stat,a=m?.data.assoc,k=m?.data.links,zoom=m?.map.getZoom()??d.view.zoom,keep=node.scrollTop
  const f=clean(d.assoc?.filter)
  node.innerHTML=`${S.docs.length>1?`<div class="bio-modes">${act('side','Map A','0',S.side===0?'lit':'')}${act('side','Map B','1',S.side===1?'lit':'')}</div>`:''}
   <section class="ct-card"><header><b>People and institutions</b>${act('assoc',d.assoc?'Hide':'Show','','textlink')}</header>
    ${d.assoc?`${Object.keys(f).length?`<div class="bio-follow">${e(d.assoc.filter.idsLabel||d.assoc.filter.tagLabel||d.assoc.filter.relatedLabel||Object.values(f)[0])} ${act('unfilter','Show all')}</div>`:''}
     ${a?`<small>${a.placed} of ${a.total} records have a recorded place. ${a.without} do not and stay off the map. Circles count recorded associations, so one person can appear in several places.</small>
     <details class="ct-roles"><summary>Kinds of association</summary>${Object.entries(ROLE).map(([r,l])=>{const n=new Set(a.items.filter(x=>x.role===r).map(x=>x.entity)).size,on=!d.assoc.roles?.length||d.assoc.roles.includes(r);return `<label><input type="checkbox" data-role="${r}" ${on?'checked':''}>${roleDot(r)}<span>${e(l)}</span><b>${n||''}</b></label>`}).join('')}</details>`:'<small>Reading…</small>'}`:''}
    <label class="ct-check"><input type="checkbox" data-act="c-links" ${d.links?'checked':''}> Connections between countries${k&&d.links?` <small>${k.items.length} pairs · ${k.items.reduce((s,x)=>s+x.n,0)} claims</small>`:''}</label></section>
   <section class="ct-card"><header><b>Indicator</b>${act('indicator',d.stat?'Change':'Choose','','textlink')}</header>
    ${d.stat&&stat?`<p>${e(stat.indicator.name)}</p>${statLegend(stat)}${stat.periods.length>1?`<label class="ct-range"><input type="range" data-stat="year" min="0" max="${stat.periods.length-1}" value="${stat.periods.findIndex(p=>p.period===stat.period)}" aria-label="Year"><output>${e(stat.period)}</output></label>`:''}
     ${stat.indicator.form!=='total'?`<label class="ct-range"><input type="range" data-stat="opacity" min="0" max="1" step=".05" value="${d.stat.opacity??.78}" aria-label="Indicator opacity"><output>opacity</output></label>`:''}
     <div class="row wrap">${act('rank','Ranked list','','textlink')}${act('statinfo','Definition and source')}${act('unstat','Remove')}</div>`:d.stat?'<small>Reading…</small>':'<small>Shade countries, US counties or Ohio census tracts by one measure.</small>'}</section>
   <section class="ct-card"><header><b>Thematic layers</b>${act('panel','+ Add','library')}</header>
    ${d.layers.map((x,i)=>layerCard(x,i,d.layers.length,zoom)).join('')||'<small>None. The library holds water, terrain, geology, infrastructure, land records and more.</small>'}</section>
   <section class="ct-card"><header><b>Base map</b></header><label class="ct-check"><input type="checkbox" data-act="c-relief" ${d.relief?'checked':''}> Shaded relief</label>
    <label>Boundary level when selecting<select data-level="1">${[['auto','Follows the zoom'],['country','Countries'],['adm1','Provinces and states'],['adm2','Municipalities, counties and districts']].map(([v,l])=>`<option value="${v}" ${d.level===v?'selected':''}>${l}</option>`).join('')}</select></label></section>`
  node.scrollTop=keep
 }
 function layerCard(x,i,n,zoom){
  const f=findLayer(x.id)
  if(!f)return `<div class="ct-layer"><b>${e(x.id)}</b><small>No longer in the library. ${act('remove','Remove',x.id)}</small></div>`
  const {d,l}=f,on=x.visible!==false,open=S.unfold===x.id,low=l.minzoom&&zoom<l.minzoom-.02
  return `<div class="ct-layer ${on?'':'off'}" draggable="true" data-layer-card="${e(x.id)}"><header>${btn('c-eye',on?'●':'○',x.id,'ct-eye',on?'Hide':'Show')}<button type="button" data-act="c-unfold" data-val="${e(x.id)}" class="ct-title" aria-expanded="${open}">${e(l.title)}</button>
    ${i?btn('c-up','↑',x.id,'ct-mini','Move up'):''}${i<n-1?btn('c-down','↓',x.id,'ct-mini','Move down'):''}</header>
   ${!d.held?'<small class="ct-warn">Listed in the library but not on this computer.</small>':on&&low?`<small class="ct-warn">Drawn from zoom ${l.minzoom}. ${act('zoomto','Zoom in',x.id)}</small>`:on&&l.partial&&zoom<l.partial.zoom?`<small class="ct-warn">${e(l.partial.note)}</small>`:''}
   ${open||n<4&&on?legend(l):''}
   ${l.time&&on?`<label class="ct-range"><input type="range" data-period="${e(x.id)}" min="${l.time.min}" max="${l.time.max}" value="${x.period??l.time.max}" aria-label="${e(l.time.label||'Year')}"><output>${x.period??(l.time.field?'all years':l.time.max)}</output></label>${x.period!=null&&l.time.field?act('alltime','All years',x.id):''}`:''}
   ${open?`<label class="ct-range"><input type="range" data-opacity="${e(x.id)}" min="0" max="1" step=".05" value="${x.opacity??l.opacity??.8}" aria-label="Opacity"><output>opacity</output></label>
    ${l.note?`<p class="ct-note">${e(l.note)}</p>`:''}<div class="row wrap">${l.filters?act('filter',x.where?.length?'Edit filter · '+x.where.length:'Filter',x.id):''}${act('zoomto','Go to its area',x.id)}${act('about','Source, dates and limits',d.id)}${act('remove','Remove',x.id)}</div>`:x.where?.length?`<small>${act('filter',x.where.length+' filter'+(x.where.length>1?'s':''),x.id)}</small>`:''}</div>`
 }
 const CATS=()=>[...new Set(cat.datasets.flatMap(d=>d.categories))].sort()
 function libraryPanel(node){
  S.browse??={}
  node.innerHTML=`<label class="search">${icon('search',16)}<input id="ct-lib" type="search" placeholder="Search layers" aria-label="Search layers" value="${e(S.browse.q||'')}"></label>
   <div class="row wrap ct-cats">${CATS().map(c=>act('cat',e(c),c,'chip'+(S.browse.cat===c?' on':''))).join('')}${act('here','Covers this view','','chip'+(S.browse.here?' on':''))}</div><div class="ct-list"></div>
   <p class="ct-note">${cat.available?`Shared geographic library · ${cat.datasets.length} datasets · ${size(cat.datasets.reduce((s,d)=>s+d.size.stored,0))} · version ${e(cat.version)}. ${act('storage','Contents and storage')}`:'The shared geographic library was not found on this computer. Recorded places and Studies still work.'}</p>`
  libraryList()
 }
 function libraryList(){
  const node=space.querySelector('.ct-list');if(!node)return
  const {q='',cat:c,here}=S.browse,words=q.toLowerCase().split(/\s+/).filter(Boolean),b=here&&S.maps[S.side]?.bounds(),on=new Set(doc().layers.map(x=>x.id))
  const hit=cat.datasets.filter(d=>d.layers?.length&&(!c||d.categories.includes(c))&&(!b||!(d.coverage.bbox[0]>b[2]||d.coverage.bbox[2]<b[0]||d.coverage.bbox[1]>b[3]||d.coverage.bbox[3]<b[1])))
  node.innerHTML=hit.map(d=>{
   const text=(d.title+' '+d.description+' '+d.tags.join(' ')).toLowerCase(),ls=d.layers.filter(l=>!l.hidden&&words.every(w=>text.includes(w)||(l.title+' '+(l.note||'')).toLowerCase().includes(w)))
   return ls.length?`<section><header><b>${e(d.title)}</b>${act('about','About',d.id)}</header><small>${e(d.publisher)} · ${e(d.coverage.name)} · ${e(d.coverage.period||'')}</small>
    ${ls.map(l=>`<div class="ct-add">${act('add',on.has(l.id)?'✓ '+e(l.title):'+ '+e(l.title),l.id,on.has(l.id)?'on':'')}${d.held?'':'<small>not on this computer</small>'}</div>`).join('')}</section>`:''}).join('')||empty('No layer matches.')
 }
 async function savedPanel(node){
  const r=await api('geo-maps')
  node.innerHTML=`<h3>Saved maps</h3><p class="ct-note">A saved map keeps its position, layers, filters, indicator and selection. Reuse it in any Study.</p>
   ${r.items.map(m=>`<div class="ct-layer"><header>${act('load',e(m.name),m.id,'ct-title')}${btn('c-forget','×',m.id,'ct-mini','Remove')}</header><small>${m.layers.length} layer${m.layers.length===1?'':'s'} · ${date(m.updated)}</small></div>`).join('')||empty('No saved maps yet.')}`
 }
 // ---- right panel
 function right(){
  const node=space?.querySelector('.ct-right');if(!node)return
  node.hidden=!S.right
  if(!S.right)return
  const head=(t,sub='')=>`<header class="ct-rhead"><div><h2>${t}</h2>${sub}</div>${act('unright','×','','ct-x','Close panel')}</header>`
  if(S.right==='entity'){
   const by={};for(const x of S.pick.items)(by[x.role]??=[]).push(x)
   node.innerHTML=head(e(S.pick.name||'Associations'),`<small>Recorded geographic associations</small>`)+Object.keys(ROLE).filter(r=>by[r]).map(r=>`<h3>${roleDot(r)} ${e(ROLE[r])}</h3>${by[r].map(x=>`<div class="bio-claim"><div>${x.lon!=null&&x.precise?act('fly',e(x.path),x.lon+'|'+x.lat,'bio-ref'):`<span>${e(x.path)}</span>`}</div><div class="bio-meta"><small>${x.via?e(x.via_name)+' · ':''}${e(x.started||'date not recorded')} · ${x.evidence} source${x.evidence===1?'':'s'}</small><span class="bio-sure ${e(x.certainty)}">${e(x.certainty)}</span></div>${x.precise?'':'<small>Recorded for the whole area, so it is not drawn as a point.</small>'}</div>`).join('')}`).join('')+
    (S.pick.items.length?'':empty('No place is recorded for this record. Nothing is inferred from a name or a language.'))+`<div class="row wrap">${act('unfilter','Show everyone','','outline')}</div>`
   return
  }
  if(S.right==='assoc'){node.innerHTML=head(e(S.pick.name),`<small>${S.pick.items.length} recorded association${S.pick.items.length===1?'':'s'}</small>`)+assocList(S.pick.items)+(S.pick.items[0]?.place?act('dossier','Open the place dossier',S.pick.items[0].place,'outline'):'');return}
  if(S.right==='link'){node.innerHTML=head(e(S.pick.a)+' ↔ '+e(S.pick.b),'<small>Documented connections</small>')+'<div class="ct-links">Reading…</div>';linkDetail(S.pick,clean(doc().assoc?.filter));return}
  if(S.right==='features'){node.innerHTML=head('At this point',`<small>${S.pick.at.map(n=>n.toFixed(4)).reverse().join(', ')}</small>`)+S.pick.features.map(f=>featureCard(f)).join('')+(S.pick.region?act('dossier','Open '+e(S.pick.region.name),S.pick.region.id,'outline'):'');return}
  if(S.right==='feature')return void (node.innerHTML=head(S.pick.title,S.pick.sub)+S.pick.html)
  if(S.right==='filter')return filterPanel(node,head)
  if(S.right==='area')return areaPanel(node,head)
  if(S.right==='compare')return comparePanel(node,head)
  if(S.right==='place')return placePanel(node,head)
 }
 async function linkDetail(p,filter,inModal=false){
  const r=await get('geo-links?'+q({...filter,between:p.a+'|'+p.b}))
  const html=`<p class="ct-note">${e(r.caution)}</p>${r.detail.map(c=>`<div class="bio-claim"><div>${act('person',e(c.subject_name),c.subject,'bio-ref')} <small>${e(c.subject_country)}</small> <b>${e(c.label)}</b> ${act('person',e(c.object_name),c.object,'bio-ref')} <small>${e(c.object_country)}</small></div>
   <div class="bio-meta"><small>${e([c.role||c.value,c.started].filter(Boolean).join(' · '))}</small><span class="bio-sure ${e(c.certainty)}">${e(c.certainty)}</span><small>${c.evidence} source${c.evidence===1?'':'s'}</small></div></div>`).join('')}`
  if(inModal)return modal(p.a+' ↔ '+p.b,html)
  const node=space.querySelector('.ct-links');if(node)node.innerHTML=html
 }
 // ---- place dossier: one view over shared data, each value with its own date and source
 const TABS=[['overview','Overview'],['people','People and institutions'],['figures','Figures'],['land','Land and infrastructure'],['related','Studies']]
 async function choose(region,{fit=false}={}){
  const d=doc();d.select={type:'region',value:region.id,label:region.name||''}
  S.right='place';S.region={id:region.id,loading:true,name:region.name};right()
  const ticket=S.ticket=Symbol()
  const r=await get('geo-place?'+q({id:region.id}))
  if(ticket!==S.ticket)return
  S.region=r;region.id=d.select.value=r.place.id;d.select.label=r.place.name
  bus.emit({type:'region',value:region.id,label:r.place.name},'cartography')
  if(fit)S.maps[S.side]?.fit(r.place.bbox,r.place.kind==='city'?{maxZoom:10.5}:{})
  right();await apply()
 }
 function placePanel(node,head){
  const r=S.region
  if(r.loading){node.innerHTML=head(e(r.name||'Place'))+'<p class="ct-note">Reading…</p>';return}
  const p=r.place,comp=doc().compare||[],k=r.knowledge,people=new Set(k.groups.flatMap(g=>g.items.map(x=>x.entity)))
  const crumbs=r.chain.slice(1).map(c=>act('dossier',e(c.name),c.id)).join(' · ')
  const val=id=>r.profile.find(x=>x.id===id),show=x=>`<dt>${e(x.name)}</dt><dd>${number(x.value,x.unit)}${x.moe!=null?` <small>± ${number(x.moe)}</small>`:''} <small>${e(x.period)}</small></dd>`
  const body={
   overview:()=>`<dl class="ct-facts"><dt>Kind</dt><dd>${e(p.codes?.type||kindName[p.kind]||p.kind)}</dd>${p.population?`<dt>Population</dt><dd>${number(p.population)} <small>GeoNames, ${e(p.codes?.modified||'')}</small></dd>`:''}${p.area_km2?`<dt>Area</dt><dd>${number(p.area_km2)} km² <small>from the boundary file, approximate</small></dd>`:''}
     ${['wdi:SP.POP.TOTL','wdi:NY.GDP.PCAP.PP.CD','wdi:SP.DYN.LE00.IN','wdi:SP.URB.TOTL.IN.ZS','acs:B01003_001:county','acs:B19013_001:county','acs:B25077_001:county'].map(val).filter(Boolean).map(show).join('')}</dl>
     ${r.context?`<p class="ct-note">This library holds no statistics for ${e(p.name)} itself. The Figures tab shows ${e(r.context.name)}, the area around it.</p>`:''}
     <p>${people.size?`<b>${people.size}</b> record${people.size===1?'':'s'} in Vox with a documented place here`:'No record in Vox has a documented place here'}${k.country.length?` · <b>${k.country.length}</b> with this country of public activity`:''}</p>
     ${openers.institution?.(r.institutions)||''}${opener(r.language,'region',p.id,p.name)}
     ${k.groups.slice(0,3).map(g=>group(g,4)).join('')}
     ${r.cities.length?`<h3>Largest populated places</h3><p>${r.cities.slice(0,8).map(c=>act('dossier',e(c.name),c.id)+` <small>${number(c.population)}</small>`).join(' · ')}</p>`:''}
     <h3>Identity</h3><p class="ct-note">${e(p.id)}${p.codes?.iso_3166_2?' · ISO 3166-2 '+e(p.codes.iso_3166_2):''}${p.codes?.geoid?' · Census GEOID '+e(p.codes.geoid):''} · boundary from ${e(p.source||'')}. Boundaries are for reference and take no position on disputed areas.</p>`,
   people:()=>`${k.groups.map(g=>group(g,60)).join('')||empty('No documented associations in this library.')}
     ${k.country.length?`<h3>Country of public activity</h3><p>${k.country.map(x=>act('person',e(x.name),x.entity,'bio-ref')).join(' · ')}</p>`:''}<div class="ct-quant"></div><p class="ct-note">${e(r.caution)}</p>
     <div class="row wrap">${act('directory','Open these in Biography',p.id+'|'+p.name,'outline')}</div>`,
   figures:()=>{const src=r.profile.length?r.profile:r.context?.profile||[],by={};for(const x of src)(by[x.topic]??=[]).push(x)
     return `${!r.profile.length&&r.context?`<p class="ct-warn">Figures for ${e(r.context.name)}, not for ${e(p.name)}.</p>`:''}${Object.entries(by).map(([t,l])=>`<h3>${e(t)}</h3><dl class="ct-facts">${l.map(x=>`<dt>${act('shade',e(x.name),x.id,'','Shade the map by this')}</dt><dd>${number(x.value,x.unit)}${x.moe!=null?` <small>± ${number(x.moe)}</small>`:''} <small>${e(x.period)}</small></dd>`).join('')}</dl>`).join('')||empty('No figures are held for this place.')}
      <p class="ct-note">Each value is the latest held and shows its own year. World Bank World Development Indicators (CC BY 4.0) and US Census Bureau.</p>`},
   land:()=>`${r.points.map(g=>`<h3>${e(g.layer)} <small>${g.n}</small></h3><ul class="ct-names">${g.top.map(x=>`<li>${act('fly',e(x.name),x.lon+'|'+x.lat)}${x.mw?`<small>${number(x.mw)} MW ${e(x.fuel||'')}</small>`:x.commodity?`<small>${e(x.commodity)}</small>`:''}</li>`).join('')}</ul>${g.n>g.top.length?`<p class="ct-note">The ${g.top.length} first of ${number(g.n)}. Add the layer to see all.</p>`:''}`).join('')||empty('No mapped infrastructure is listed here.')}
     <h3>Layers that cover this area</h3><p>${cat.datasets.filter(d=>d.layers?.length&&p.bbox&&!(d.coverage.bbox[0]>p.bbox[2]||d.coverage.bbox[2]<p.bbox[0]||d.coverage.bbox[1]>p.bbox[3]||d.coverage.bbox[3]<p.bbox[1])).flatMap(d=>d.layers.filter(l=>!l.hidden).map(l=>act('add','+ '+e(l.title),l.id,'chip'))).join(' ')}</p>
     <p class="ct-note">Lists come from published global databases with uneven coverage. A place with nothing listed may still have such sites. Language points mark a reference location, not the area where a language is spoken.</p>`,
   related:()=>`${r.studies.map(s=>`<div class="bio-claim">${btn('study',e(s.name),s.id,'bio-ref')} <small>${s.places?s.places+' recorded place'+(s.places>1?'s':''):''}${s.maps?' · map':''}</small></div>`).join('')||empty('No Study records this place yet.')}
     ${state().study?act('towidget','Add this map to “'+e(state().study.name)+'”','','outline'):''}`}
  node.innerHTML=head(e(p.name),`<small>${crumbs}</small>`)+`<div class="row wrap ct-actions">${act('fit','Zoom to it',p.id,'outline')}${act('compare',comp.includes(p.id)?'In comparison ✓':'Compare',p.id,'outline')}${comp.length?act('showcompare','Comparison · '+comp.length,'','outline'):''}${r.divisions.length?act('divisions',r.divisions.length+' divisions','','outline'):''}</div>
   <div class="tabs bio-tabs ct-tabs">${TABS.map(([v,l])=>act('tab',l,v,S.tab===v?'active':'')).join('')}</div><div class="ct-pane">${body[S.tab]()}</div>`
  if(S.tab==='people')regionQuant(p.id)
 }
 // One line per person or institution, with every place or institution recorded for this kind of association.
 const group=(g,max)=>{
  const by=new Map()
  for(const x of g.items){const y=by.get(x.entity)||by.set(x.entity,{...x,at:[]}).get(x.entity),t=(x.via_name||x.path.split(' > ').at(-1))+(x.certainty!=='documented'?' · '+x.certainty:'');if(!y.at.includes(t))y.at.push(t)}
  const l=[...by.values()]
  return `<h3>${roleDot(g.role)} ${e(g.label)} <small>${l.length}</small></h3><ul class="ct-names">${l.slice(0,max).map(x=>`<li>${act('person',e(x.name),x.entity,'bio-ref')} <small>${x.at.map(e).join('; ')}</small></li>`).join('')}${l.length>max?`<li>${act('tab',l.length-max+' more','people')}</li>`:''}</ul>`
 }
 // Quant, filtered by the same region through the same query.
 async function regionQuant(id){
  const r=await get('kb-quant?'+q({region:id,by:'tag'})),node=space.querySelector('.ct-quant');if(!node||!r.rows.length)return
  const top=r.rows[0].n
  node.innerHTML=`<h3>Quant · tags on these records</h3><div class="bio-bars">${r.rows.slice(0,8).map(x=>`<button type="button" data-act="c-tagged" data-val="${e(x.key+'|'+x.label)}" title="Show only these on the map"><span>${e(x.label)}</span><i style="width:${Math.round(x.n/top*100)}%"></i><b>${x.n}</b></button>`).join('')}</div><p class="ct-note">${r.population} records selected · ${r.covered} carry a tag · ${r.missing} do not.</p>`
 }
 // ---- comparison of up to four places
 async function comparePanel(node,head){
  const ids=doc().compare||[]
  if(ids.length<2){node.innerHTML=head('Compare places')+`<p class="ct-note">Choose two to four places. Select one on the map and press “Compare”.</p>${ids.map(i=>act('compare','Remove '+e(i),i)).join('<br>')}`;return}
  node.innerHTML=head('Compare places')+'<p class="ct-note">Reading…</p>'
  const r=await get('geo-compare?'+q({ids:ids.join(',')}))
  if(S.right!=='compare')return
  const cell=(it,i)=>{const v=it.profile[i.id];return v?`${number(v.value,i.unit)} <small>${e(v.period)}</small>`:'<small class="muted">no value</small>'}
  let topic=''
  node.innerHTML=head('Compare places',`<small>${e(r.caution)}</small>`)+`<div class="bio-scroll"><table class="bio-compare ct-compare"><thead><tr><th></th>${r.items.map(it=>`<th>${act('dossier',e(it.place.name),it.place.id,'bio-title')}<small>${e(kindName[it.place.kind])}</small>${act('compare','Remove',it.place.id)}</th>`).join('')}</tr></thead><tbody>
   <tr class="bio-band"><th colspan="${r.items.length+1}">Records in Vox</th></tr><tr><th>Country of public activity</th>${r.items.map(it=>`<td>${it.country_records}</td>`).join('')}</tr>
   ${Object.keys(ROLE).filter(k=>r.items.some(it=>it.people[k])).map(k=>`<tr><th>${e(ROLE[k])}</th>${r.items.map(it=>`<td>${it.people[k]||0}</td>`).join('')}</tr>`).join('')}
   ${r.indicators.map(i=>`${i.topic!==topic?(topic=i.topic,`<tr class="bio-band"><th colspan="${r.items.length+1}">${e(i.topic)}</th></tr>`):''}<tr><th>${act('shade',e(i.name),i.id)}</th>${r.items.map(it=>`<td>${cell(it,i)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
 }
 // ---- feature filters over an indexed table, with an exact count
 function filterPanel(node,head){
  const {d,l}=findLayer(S.query.layer),x=doc().layers.find(x=>x.id===S.query.layer)
  if(!x){S.right=null;return right()}
  const had=(f,op)=>x.where?.find(w=>w[0]===f&&w[1]===op)?.[2]
  node.innerHTML=head('Filter · '+e(l.title),`<small>${e(d.publisher)}</small>`)+`<div class="ct-filter" data-layer="${e(l.id)}">${l.filters.map(f=>{
    const m=l.fields.find(k=>k.name===f.field)
    if(f.kind==='range')return `<label>${e(f.label||m.label)}${unit(m.unit)}<span class="ct-pair"><input type="number" step="any" data-where="${f.field}|>=" placeholder="from" value="${e(had(f.field,'>=')??'')}"><input type="number" step="any" data-where="${f.field}|<=" placeholder="to" value="${e(had(f.field,'<=')??'')}"></span></label>`
    if(f.kind==='choice')return `<label>${e(f.label||m.label)}<select data-where="${f.field}|="><option value="">Any</option>${f.options.map(o=>`<option ${had(f.field,'=')===o?'selected':''}>${e(o)}</option>`).join('')}</select></label>`
    return `<label class="ct-check"><input type="checkbox" data-where="${f.field}|=|${f.value}" ${had(f.field,'=')===f.value?'checked':''}> ${e(f.label)}</label>`}).join('')}</div>
   <div class="row wrap">${act('unwhere','Clear filters',l.id,'outline')}${doc().area?act('unarea','Drop the drawn area','','outline'):act('tool','Limit to a drawn area','area','outline')}</div><div class="ct-results"></div>
   <p class="ct-note">${e(l.filter_note||'These are screening indicators from public data. Missing values never match a filter.')}</p>`
  results()
 }
 const filterSoon=id=>{clearTimeout(S.filterTimer);S.filterTimer=setTimeout(()=>readFilter(id),220)}
 async function readFilter(id){
  const x=doc().layers.find(x=>x.id===id),box=space.querySelector('.ct-filter');if(!x||!box)return
  x.where=[...box.querySelectorAll('[data-where]')].flatMap(i=>{
   const [f,op,v]=i.dataset.where.split('|')
   if(i.type==='checkbox')return i.checked?[[f,op,+v]]:[]
   return i.value===''?[]:[[f,op,i.type==='number'?+i.value:i.value]]
  })
  await Promise.all([apply(),results()])
 }
 async function results(){
  const box=space.querySelector('.ct-results');if(!box||!S.query)return
  const {d,l}=findLayer(S.query.layer),x=doc().layers.find(x=>x.id===S.query.layer),ticket=S.resultTicket=Symbol(),t=performance.now()
  const area=doc().area&&[doc().area.split(',').map(p=>p.trim().split(' ').map(Number))]
  const r=await api('geo-query',{dataset:l.table,where:x.where||[],...(area?{polygon:area}:{}),order:S.query.order||l.order,limit:40,fields:l.columns.map(c=>c.replace('-','')),sum:l.sum||[],group:l.group})
  if(ticket!==S.resultTicket)return
  S.queryMs=performance.now()-t
  const f=n=>l.fields.find(k=>k.name===n)||{name:n,label:n,type:'number'},all=[...(l.table_fields||[]),...l.fields],g=n=>all.find(k=>k.name===n)||f(n)
  box.innerHTML=`<p><b>${r.total.toLocaleString('en-US')}</b> ${e(l.noun||'features')}${area?' in the drawn area':''}${Object.entries(r.sums).map(([k,v])=>` · ${Math.round(v.sum||0).toLocaleString('en-US')} ${e(g(k).unit||g(k).label.toLowerCase())}`).join('')}</p>
   ${r.groups?.length?`<div class="bio-bars">${r.groups.slice(0,7).map(y=>`<button type="button" disabled><span>${e(y.value??'Not recorded')}</span><i style="width:${Math.round(y.n/r.groups[0].n*100)}%"></i><b>${number(y.n)}</b></button>`).join('')}</div>`:''}
   <div class="bio-scroll"><table class="ct-table"><thead><tr>${l.columns.map(c=>`<th>${act('order',e(g(c).label),c)}</th>`).join('')}</tr></thead><tbody>${r.items.map(i=>`<tr>${l.columns.map((c,n)=>`<td>${n?fieldValue(g(c),i[c]):act('feature',e(i[c]||'Record'),d.id+'|'+i.id)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>${r.total>40?'<small>First 40 shown.</small>':''}`
 }
 async function areaPanel(node,head){
  const a=doc().area,r=await get('kb-entities?'+q({...clean(doc().assoc?.filter),area:a,limit:40}))
  if(S.right!=='area')return
  const table=doc().layers.map(x=>findLayer(x.id)).find(f=>f?.l.table)
  node.innerHTML=head('Drawn area',`<small>${number(areaKm(a))} km²</small>`)+`<p><b>${r.total}</b> record${r.total===1?'':'s'} with a town- or site-level place inside this area.</p>
   ${r.items.map(c=>`<div class="bio-claim">${act('person',e(c.name),c.id,'bio-ref')} <small>${e([c.role,c.country].filter(Boolean).join(' · '))}</small></div>`).join('')}
   <p class="ct-note">Records known only by country or province are left out, because they have no position inside a drawn line.</p>
   <div class="row wrap">${table?act('filter','Query '+e(table.l.title.toLowerCase())+' here',table.l.id,'outline'):''}${act('unarea','Clear area','','outline')}</div>`
 }
 const areaKm=a=>{const p=a.split(',').map(x=>x.trim().split(' ').map(Number)),r=Math.PI/180;let s=0;for(let i=0;i<p.length;i++){const u=p[i],v=p[(i+1)%p.length];s+=(v[0]-u[0])*r*(2+Math.sin(u[1]*r)+Math.sin(v[1]*r))}return Math.abs(s*6371.0088**2/2)}
 // ---- one land record, composed from the shared table
 async function feature(dataset,id){
  const r=await get('geo-feature?'+q({dataset,id})),i=r.item,by=(b)=>r.fields.filter(f=>f.basis===b)
  const F=(f)=>`<dt title="${e(f.note)}">${e(f.label)}</dt><dd>${fieldValue(f,i[f.name])}</dd>`,sec=(t,basis,note='')=>`<h3>${t}</h3><dl class="ct-facts">${by(basis).filter(f=>f.name!=='address'&&f.name!=='parcel'&&!(i[f.name]===null&&f.basis!=='screening')).map(F).join('')}</dl>${note?`<p class="ct-note">${note}</p>`:''}`
  const feet=v=>v==null?'—':(+v).toLocaleString('en-US',{maximumFractionDigits:1})+' ft'
  S.pick={title:e(i.address||i.parcel),sub:`<small>Parcel ${e(i.parcel)} · ${e(i.district||'')}</small>`,html:`<div class="row wrap">${act('fly','Zoom to it',i.lon+'|'+i.lat+'|16','outline')}${act('about','Source and limitations',dataset,'outline')}</div>
   ${sec('Recorded by the county or city','recorded')}${sec('Computed from public geometry','computed')}
   ${sec('Screening indicators','screening','Indicators to check, not findings. They do not establish access, title, a wetland or flood determination, or whether land can be developed.')}
   ${sec('Modelled terrain, soil and land cover','modelled',i.sampled?'This parcel is smaller than one grid cell, so terrain and hazard values were read at a single interior point.':'')}
   ${r.related.sales?.length?`<h3>Recorded sales in the county’s sales file</h3>${r.related.sales.map(s=>`<p>${e(s.date)} · ${s.price?'$'+Math.round(s.price).toLocaleString('en-US'):'no price'} <small>${e([s.kind,s.parcels>1&&s.parcels+' parcels in this sale',s.valid&&'valid sale: '+s.valid].filter(Boolean).join(' · '))}</small></p>`).join('')}`:''}
   ${r.related.soils?.length?`<h3>Soils</h3>${r.related.soils.map(s=>`<p><b>${Math.round(s.share*100)} %</b> ${e(s.name)} <small>${e(s.drainage||'')}${s.seasonal_water_cm?` · survey estimate of seasonal water table ${s.seasonal_water_cm} cm below the surface`:''} · hydric components ${e(s.hydric_pct||'0')} %</small></p>`).join('')}<p class="ct-note">A soil-survey estimate describes a typical year for a map unit. It is not a measurement at this parcel.</p>`:''}
   ${r.wells.length?`<h3>Nearest measured groundwater levels · USGS</h3>${r.wells.map(w=>`<p>${act('fly',w.km+' km away',w.lon+'|'+w.lat)} · <b>${feet(w.level_ft)}</b> below land surface on ${e(w.measured)} <small>${w.readings} reading${w.readings===1?'':'s'} · datum ${e(w.datum||'not stated')} · ${e(w.approval||'')}</small></p>`).join('')}`:''}
   ${r.logs.length?`<h3>Water wells drilled nearby · state well logs</h3>${r.logs.map(w=>`<p>${w.km} km · drilled ${e(w.drilled||'date not recorded')} · depth ${feet(w.depth_ft)} · water at ${feet(w.level_ft)} when drilled <small>${e(w.aquifer||'')} · located by ${e(w.located||'unknown method')}</small></p>`).join('')}`:''}
   <p class="ct-note">Well levels are measurements at those wells on those dates. No groundwater surface is drawn between them, and the depth to water at this parcel is not known from them.</p>`}
  S.right='feature';right()
 }
 // ---- tools
 function useTool(t){
  S.toolName=t;for(const m of S.maps)m?.tool(null)
  S.maps[S.side]?.tool(t)
  const h=space.querySelector('.ct-hint');h.hidden=!t
  if(t)h.innerHTML=t==='area'?`Click to place corners. ${act('finish','Finish area','','outline')}${act('tool','Cancel','','textlink')}`:`Click to measure. ${act('tool','Done','','outline')}`
  left()
 }
 function measureBox(m){
  const h=space.querySelector('.ct-hint'),mi=m.km*.621371
  h.innerHTML=S.toolName==='area'?`${m.points} corner${m.points===1?'':'s'}${m.km2?' · '+number(m.km2)+' km²':''} ${m.points>2?act('finish','Finish area','','outline'):''}${act('tool','Cancel')}`:
   `<b>${m.km<1?Math.round(m.km*1000)+' m':number(m.km)+' km'}</b> · ${mi<.2?Math.round(mi*5280)+' ft':number(mi)+' mi'}${m.km2?` · enclosed ${m.km2<1?number(m.km2*247.105)+' acres':number(m.km2)+' km²'}`:''} ${act('tool','Done','','outline')}`
 }
 const finishArea=()=>S.maps[S.side].finish()
 function areaDrawn(a){doc().area=a;S.toolName=null;space.querySelector('.ct-hint').hidden=true;bus.emit({type:'area',value:a,label:'Drawn area'},'cartography');if(S.right==='filter'){right()}else{S.right='area';right()}apply()}
 function picked(p,i){
  if(S.side!==i){S.side=i}
  if(p.type==='assoc'||p.type==='link'){S.pick=p;S.right=p.type;return right()}
  if(p.features.length){
   const only=p.features.length===1&&findLayer(p.features[0].layer),l=only?.l
   S.pick=p;S.right='features';right()
   if(l?.feature&&l.table)feature(only.d.id,p.features[0].properties[l.feature])
   return
  }
  if(p.region)return choose(p.region)
 }
 function move(id,to){const l=doc().layers,i=l.findIndex(x=>x.id===id);if(i<0||to<0||to>=l.length)return;l.splice(to,0,...l.splice(i,1));apply();left()}
 async function suggest(v){
  const box=space.querySelector('.ct-suggest')
  if(v.length<2){box.hidden=true;return}
  const ticket=S.suggest=Symbol(),r=await get('geo-search?'+q({q:v,limit:9}));if(ticket!==S.suggest)return
  box.hidden=false
  box.innerHTML=r.items.map(p=>act('goto',`<b>${e(p.name)}</b><small>${e(kindName[p.kind])}${p.within?' · '+e(p.within):''}${p.population?' · '+number(p.population):''}</small>`,p.id)).join('')||`<small>${r.available?'No place with this name.':'The geographic library is not on this computer.'}</small>`
 }
 async function about(id){
  const d=cat.datasets.find(x=>x.id===id),row=(l,v)=>v?`<dt>${l}</dt><dd>${v}</dd>`:''
  modal(d.title,`<p>${e(d.description)}</p><dl class="ct-facts wide">${row('Publisher',e(d.publisher))}${row('Source',d.source_urls.map(u=>link(u,u.replace(/^https?:\/\//,'').slice(0,70))).join('<br>'))}${row('Licence',e(d.licence.name)+' · '+e(d.licence.redistribution))}${row('Attribution',e(d.attribution))}
   ${row('Covers',e(d.coverage.name))}${row('Period',e(d.coverage.period))}${row('Source date',e(d.source_date))}${row('Acquired',e(d.acquired))}${row('Version',e(d.version))}${row('Coordinates',e(d.crs))}${row('Resolution',e(d.resolution))}${row('Accuracy',e(d.accuracy))}${row('How it was processed',e(d.processing))}
   ${row('Kind of information',e(d.basis))}${row('Size',size(d.size.stored)+' in the library · '+size(d.size.original)+' downloaded')}${row('Storage',e({local:'On this computer',staged:'On this computer, prepared for the owner’s cloud storage',published:'On this computer and in the owner’s cloud storage',referenced:'Held by another application',proposed:'Listed only, not acquired'}[d.status]))}${row('Verification',e(d.verification))}</dl>
   <h3>Limitations</h3><ul>${d.limitations.map(x=>`<li>${e(x)}</li>`).join('')}</ul>`,'wide')
 }
 async function saveTo(name,study){
  const d=structuredClone(doc())
  const w={type:'cartography',size:3,linked:'yes',title:name||'',map:d}
  await save({...study,widgets:[...study.widgets,w]})
 }
 // ---------------------------------------------------------------- actions
 async function handle(a,v,b){
  await catalog()
  const st=state(),d=doc(),m=S.maps[S.side]
  switch(a){
   case 'c-open':{const w=v&&st.study?.widgets.find(x=>x.id===v);if(dialog.open)dialog.close();return open(w?{widget:w}:{})}
   case 'c-close':return close()
   case 'c-region':return open({region:v})
   case 'c-entity':{const [id,...n]=v.split('|');return open({entity:id,name:n.join('|')})}
   case 'c-query':return open({doc:{assoc:{filter:JSON.parse(v),roles:[]}},world:true})
   case 'c-dossier':return isOpen()?choose({id:v},{fit:true}):open({region:v,doc:{assoc:{filter:{},roles:[]}}})
   case 'c-goto':space.querySelector('.ct-suggest').hidden=true;space.querySelector('#ct-q').value='';return choose({id:v},{fit:true})
   case 'c-clear':return bus.emit(null)
   case 'c-person':if(dialog.open)dialog.close();return bio.open({id:v})
   case 'c-directory':{const [id,...n]=v.split('|');return bio.open({filter:{region:id,regionLabel:n.join('|')}})}
   case 'c-panel':S.left=S.left===v&&!b.closest('.ct-left')?null:v;return left()
   case 'c-side':S.side=+v;for(const s of space.querySelectorAll('.ct-stage'))s.classList.toggle('on',+s.dataset.side===S.side);return left()
   case 'c-assoc':d.assoc=d.assoc?null:{filter:{},roles:[]};await apply();return left()
   case 'c-unfilter':d.assoc={filter:{},roles:d.assoc?.roles||[]};if(S.right==='entity')S.right=null;right();await apply();return left()
   case 'c-tagged':{const [id,label]=v.split('|');d.assoc={filter:{tag:id,tagLabel:label},roles:d.assoc?.roles||[]};bus.emit({type:'tag',value:id,label},'cartography');await apply();return left()}
   case 'c-links':d.links=b.checked;return apply()
   case 'c-relief':d.relief=b.checked;return apply()
   case 'c-indicator':{const list=await indicators(),by={};for(const i of list)(by[i.topic+(i.level==='country'?'':' · United States')]??=[]).push(i)
    return modal('Choose an indicator',`<label class="search">${icon('search',16)}<input id="ct-ind" type="search" placeholder="Search indicators" autocomplete="off"></label><div class="ct-inds">${Object.entries(by).map(([t,l])=>`<h3>${e(t)}</h3>${l.map(i=>act('shade',`<span>${e(i.name)}</span><small>${e({country:'countries',state:'US states',county:'US counties',tract:'Ohio tracts'}[i.level])} · ${e(i.first===i.last?i.last:i.first+'–'+i.last)}</small>`,i.id)).join('')}`).join('')}</div>`,'wide')}
   case 'c-shade':if(dialog.open)dialog.close();d.stat={indicator:v};await apply();if(!isOpen())return;S.left??='layers';if(/:county$|:tract$/.test(v)&&m.map.getZoom()<3.2)m.fit(/tract/.test(v)?[-84.9,38.3,-80.4,42.1]:[-125,24,-66,50]);return left()
   case 'c-unstat':d.stat=null;await apply();return left()
   case 'c-statinfo':{const i=m.data.stat.indicator;return modal(i.name,`<p>${e(i.definition)}</p><dl class="ct-facts wide"><dt>Unit</dt><dd>${e(i.unit||'as named')}</dd><dt>Source</dt><dd>${e(i.source)}</dd><dt>Licence</dt><dd>${e(i.licence)}</dd><dt>Release</dt><dd>${e(i.release)}</dd><dt>Held</dt><dd>${e(i.first)}–${e(i.last)} · ${i.n.toLocaleString('en-US')} values</dd></dl><p class="ct-note">Classes hold roughly equal numbers of places. Colour shows the value for a whole area, not conditions inside it.</p>`)}
   case 'c-rank':{const s=m.data.stat,l=Object.entries(s.values).sort((x,y)=>y[1]-x[1]);return modal(s.indicator.name+' · '+s.period,`<p class="ct-note">${l.length} places with a value. Places without one are not ranked.</p><table class="ct-table"><tbody>${l.slice(0,300).map(([id,n],i)=>`<tr><td>${i+1}</td><td>${act('rankgo',e(s.at?.[id]?.[2]||id),id)}</td><td>${number(n,s.indicator.unit)}</td></tr>`).join('')}</tbody></table>`)}
   case 'c-rankgo':dialog.close();return choose({id:v},{fit:true})
   case 'c-cat':S.browse.cat=S.browse.cat===v?null:v;return libraryPanel(space.querySelector('.ct-left'))
   case 'c-here':S.browse.here=!S.browse.here;return libraryPanel(space.querySelector('.ct-left'))
   case 'c-add':{
    const f=findLayer(v);if(d.layers.some(x=>x.id===v)){d.layers=d.layers.filter(x=>x.id!==v);await apply();return S.left==='library'?libraryList():left()}
    if(!f.d.held)return notify('This dataset is listed but its files are not on this computer')
    d.layers.unshift({id:v,visible:true,...(f.l.time&&!f.l.time.field?{period:f.l.time.max}:{})})
    if(!m)return apply()
    const c=f.d.coverage.bbox,w=m.bounds(),off=c[0]>w[2]||c[2]<w[0]||c[1]>w[3]||c[3]<w[1],low=f.l.minzoom&&m.map.getZoom()<f.l.minzoom
    if(off||low&&c[2]-c[0]<20)handle('c-zoomto',v)
    await apply();if(S.left==='library')libraryList();return}
   case 'c-eye':{const x=d.layers.find(x=>x.id===v);x.visible=x.visible===false;await apply();return left()}
   case 'c-unfold':S.unfold=S.unfold===v?null:v;return left()
   case 'c-up':return move(v,d.layers.findIndex(x=>x.id===v)-1)
   case 'c-down':return move(v,d.layers.findIndex(x=>x.id===v)+1)
   case 'c-remove':d.layers=d.layers.filter(x=>x.id!==v);if(S.query?.layer===v&&S.right==='filter'){S.right=null;right()}await apply();return left()
   case 'c-alltime':delete d.layers.find(x=>x.id===v).period;await apply();return left()
   case 'c-zoomto':{const f=findLayer(v),c=f.l.focus||f.d.coverage.bbox,z=f.l.minzoom||0
    if(f.l.start)return m.fly(f.l.start.slice(0,2),f.l.start[2])
    if(z&&m.map.cameraForBounds([[c[0],c[1]],[c[2],c[3]]])?.zoom<z)return m.fly([(c[0]+c[2])/2,(c[1]+c[3])/2],z+.3);return m.fit(c)}
   case 'c-filter':S.query={layer:v};S.right='filter';return right()
   case 'c-order':S.query.order=S.query.order==='-'+v?v:'-'+v;return results()
   case 'c-unwhere':d.layers.find(x=>x.id===v).where=[];await apply();return right()
   case 'c-feature':{const [ds,...k]=v.split('|'),i=k.join('|');if(b.closest('.ct-table')){const r=await get('geo-feature?'+q({dataset:ds,id:i}));m.fly([r.item.lon,r.item.lat],Math.max(m.map.getZoom(),15))}if(!isOpen())return;return feature(ds,i)}
   case 'c-fly':{const [x,y,z]=v.split('|').map(Number);return isOpen()&&m.fly([x,y],z||undefined)}
   case 'c-tool':return useTool(v&&S.toolName!==v?v:null)
   case 'c-finish':return finishArea()
   case 'c-unarea':d.area=null;if(bus.current?.type==='area')bus.emit(null);if(S.right==='area')S.right=null;right();return apply()
   case 'c-unright':S.right=null;if(d.select){d.select=null;if(bus.current?.type==='region')bus.emit(null);apply()}return right()
   case 'c-tab':S.tab=v;return right()
   case 'c-fit':return m.fit(S.region.place.bbox)
   case 'c-divisions':return modal('Inside '+S.region.place.name,`<p>${S.region.divisions.map(x=>act('rankgo',e(x.name),x.id)).join(' · ')}</p>`)
   case 'c-compare':{d.compare=(d.compare||[]).includes(v)?d.compare.filter(x=>x!==v):[...(d.compare||[]),v].slice(-4);await apply();if(d.compare.length>1||S.right==='compare')S.right='compare';return right()}
   case 'c-showcompare':S.right='compare';return right()
   case 'c-split':if(S.docs.length>1){S.docs=[S.docs[S.side]];S.side=0}else{S.docs=[S.docs[0],structuredClone(S.docs[0])];S.side=1}await maps();S.left='layers';return left()
   case 'c-about':return about(v)
   case 'c-storage':{const by={};for(const x of cat.datasets)for(const c of x.categories.slice(0,1))(by[c]??=[]).push(x)
    return modal('Shared geographic library',`<p>Version ${e(cat.version)} · ${e(cat.root)}</p><p class="ct-note">The library belongs to Omni, not to Vox. Other applications read the same files.</p>${Object.entries(by).map(([c,l])=>`<h3>${e(c)} <small>${size(l.reduce((s,x)=>s+x.size.stored,0))}</small></h3>${l.map(x=>`<p>${act('about',e(x.title),x.id)} <small>${size(x.size.stored)} · ${e({local:'on this computer',staged:'on this computer, prepared for cloud storage',published:'on this computer and in cloud storage',referenced:'held by '+(x.held_by||'another application'),proposed:'listed only'}[x.status])}</small></p>`).join('')}`).join('')}`,'wide')}
   case 'c-save':return modal('Save this map',form('c-save',field('Name','name',S.saved?.name||doc().select?.label||'','text','required maxlength="90"')+
     `<label class="ct-check"><input type="radio" name="where" value="library" checked> In the map library, for any Study</label>${S.from&&st.study?.widgets.some(w=>w.id===S.from)?`<label class="ct-check"><input type="radio" name="where" value="widget"> Update the widget this map came from</label>`:''}${st.study?`<label class="ct-check"><input type="radio" name="where" value="study"> As a new widget in “${e(st.study.name)}”</label>`:''}`,'Save'))
   case 'c-towidget':await saveTo(d.select?.label,st.study);return notify('Added to '+st.study.name)
   case 'c-load':{const r=await api('geo-map?id='+encodeURIComponent(v));S.right=null;return open({map:r})}
   case 'c-forget':await api('geo-map-remove',{id:v});if(S.saved?.id===v)S.saved=null;return left()
  }
 }
 async function submit(name,data){
  if(name!=='c-save')return
  const st=state(),d=structuredClone(doc())
  if(data.where==='widget'){await save({...st.study,widgets:st.study.widgets.map(w=>w.id===S.from?{...w,title:data.name,map:d}:w)});dialog.close();S.dirty=false;return notify('Widget updated')}
  if(data.where==='study'){await saveTo(data.name,st.study);dialog.close();S.dirty=false;return notify('Added to '+st.study.name)}
  const keep=S.saved&&S.saved.name===data.name
  const r=await api('geo-map-save',{name:data.name,document:d,...(keep?{id:S.saved.id,revision:S.saved.revision}:{})})
  S.saved={id:r.id,name:data.name,revision:r.revision};S.dirty=false
  dialog.close();space.querySelector('.ct-name').textContent=data.name;get.clear();left();return notify('Map saved')
 }
 // The theme changes the base map as well.
 function theme(){for(const x of live.values())x.map.restyle();for(const m of S.maps)m?.restyle()}
 return {widget,hydrate,editor,open,close,isOpen,act:handle,submit,theme,probe:()=>({S,live})}
}
