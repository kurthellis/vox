// Historical journeys. One journey is an argued route through places and periods. Its widgets (map,
// chronology, plates, places, passages) share one choice of period and place, so choosing a city on the
// map changes what the chronology, the plates and the passages show. People, figures, expressions and
// essays are never copied here: a journey names them and the other instruments open them.
import {reader} from './instruments.js'
import {openMap,blank} from './mapkit.js'
const KIND={sea:['#2a6f97','Sea route'],lake:['#2a6f97','Lake route'],river:['#3f86c4','River route'],canal:['#0f766e','Canal'],aqueduct:['#3f86c4','Aqueduct'],road:['#8a5a2b','Road'],caravan:['#b7791f','Caravan route'],rail:['#5b5670','Railway']}
const BASIS={census:['●','Census'],measured:['●','Measured'],register:['◆','Register of the time'],estimate:['○','Modern estimate'],claim:['△','Contemporary claim']}
const EVENT={politics:'Politics',trade:'Trade',technology:'Technology',disaster:'Disaster',ideas:'Ideas',war:'War',building:'Building',labour:'Labour'}
const VIEWS=[['map','Map with periods and a place dossier'],['timeline','Chronology'],['gallery','Plates'],['plate','One plate'],['places','Places compared'],['passages','Passages in the original']]
const RTL=['ar','fa','he','ur','ota','syr']
const LIVE=2   // Live journey maps kept inside a Study. Older ones become still pictures.
const yr=t=>parseInt(t,10)
export const yearText=t=>{const y=yr(t);return y<0?`${-y} BCE`:String(t).length>5?String(t):y<1000?`${y} CE`:String(y)}
const span=p=>p.from==null?'':`${p.from<0?-p.from+' BCE':p.from}–${p.to<0?-p.to+' BCE':p.to}`
export const amount=v=>v>=1e9?+(v/1e9).toFixed(2)+' bn':v>=1e6?+(v/1e6).toFixed(v>=1e7?1:2)+' M':v>=1e4?Math.round(v).toLocaleString('en'):v>=100?Math.round(v).toLocaleString('en'):String(+(+v).toFixed(2))

export function journeys({state,api,btn,e,link,modal,field,select,empty,queryString}){
 const get=reader(api),q=o=>String(queryString(o))
 const act=(a,html,v='',cls='textlink',tip='')=>btn('j-'+a,html,v,cls,tip)
 const shared=new Map(),live=new Map()
 let cat=null,list=null
 const st=id=>{if(!shared.has(id))shared.set(id,{period:'',place:'',route:''});return shared.get(id)}
 const widgetOf=node=>(state().study?.widgets||[]).find(x=>x.id===node.closest('[data-journey]')?.dataset.journey)
 const follows=w=>w.linked!=='no'
 const own=new Map()   // widget id → its own choice, when it does not follow the Study
 const choice=w=>follows(w)?st(w.journey):(own.has(w.id)?own.get(w.id):own.set(w.id,{period:w.period||'',place:'',route:''}).get(w.id))
 const periodOf=(j,s)=>j.periods.find(p=>p.id===s.period)||null
 const inSpan=(x,p)=>!p||((x.from??-1e9)<=p.to&&(x.to??1e9)>=p.from)
 const figureAt=(pl,p)=>{const f=(pl.pop||[]).filter(x=>!p||(yr(x.t)>=p.from&&yr(x.t)<=p.to));return f.length?f.reduce((a,b)=>b.v>a.v?b:a):null}
 const top=j=>j._top??=Math.max(1,...Object.values(j.places).flatMap(x=>(x.pop||[]).map(f=>f.v)))
 // ---------------------------------------------------------------- small parts
 const cite=(j,ref)=>{const v=j.evidence[ref];return v?link(v.url,v.publisher||v.title):''}
 const sources=(j,refs)=>{
  const v=[...new Set((refs||[]).map(r=>typeof r==='string'?r:r.ref))].map(r=>j.evidence[r]).filter(Boolean)
  return v.length?`<details class="lg-notes"><summary>${v.length} source${v.length>1?'s':''}</summary><ol>${v.map(x=>`<li>${x.url?link(x.url,x.title):e(x.title)} <small>${e([x.publisher,x.kind,x.language,x.published&&'published '+x.published,x.accessed&&'read '+x.accessed].filter(Boolean).join(' · '))}</small></li>`).join('')}</ol></details>`:''
 }
 const badge=p=>['later representation','modern reconstruction','modern photograph'].includes(p.nature)?` · <em>${e(p.nature)}</em>`:''
 const thumb=p=>act('plate',`<img loading="lazy" decoding="async" src="/plate/${e(p.id)}${p.thumb?'.t':''}" alt=""><span>${e(p.title)}<small>${e(p.made)}${badge(p)}</small></span>`,p.id,'jy-thumb',p.title)
 const thumbs=(j,ids,cls='')=>{const v=(ids||[]).map(k=>j.names['plate:'+k]).filter(Boolean);return v.length?`<div class="jy-thumbs ${cls}">${v.map(thumb).join('')}</div>`:''}
 const people=(j,ids)=>{const v=(ids||[]).map(k=>j.names['bio:'+k]).filter(Boolean);return v.length?`<h4>People and institutions</h4><div class="jy-people">${v.map(p=>btn('l-bio',`<b>${e(p.name)}</b><small>${e(p.role)}</small>`,p.id,'jy-person')).join('')}</div>`:''}
 const measures=(j,ids)=>{const v=(ids||[]).filter(k=>j.names['m:'+k]);return v.length?`<h4>Figures</h4>${v.map(k=>btn('l-measure',`<b>${e(j.names['m:'+k].title)}</b><small>${e(j.names['m:'+k].unit)}</small>`,k,'lg-mrow')).join('')}`:''}
 const words=(j,ids)=>{const v=(ids||[]).filter(k=>j.names['lex:'+k]);return v.length?`<h4>Words</h4><div class="jy-words">${v.map(k=>{const x=j.names['lex:'+k];return btn('l-lexeme',`<span class="lg-o" lang="${e(x.lang)}">${e(x.term)}</span><small>${e(x.reading?x.reading+' · ':'')}${e(x.gloss)}</small>`,k,'jy-word')}).join('')}</div>`:''}
 const passage=(j,x,place='')=>`<blockquote class="lg-voice"><span class="lg-o" lang="${e(x.lang)}" ${RTL.includes(x.lang)?'dir="rtl"':''}>${e(x.original)}</span>${x.english?`<span>${e(x.english)}</span>`:''}<footer>${e([x.author,x.work,x.date].filter(Boolean).join(' · '))}${x.english?' · English: '+e(x.translator):''}${place?' · '+act('place',e(j.places[place].name),j.id+'|'+place):''} · ${cite(j,x.ref)}${x.note?`<br>${e(x.note)}`:''}</footer></blockquote>`
 function figures(pl){
  const f=[...(pl.pop||[])].sort((a,b)=>yr(a.t)-yr(b.t));if(!f.length)return ''
  const max=Math.max(...f.map(x=>x.hi??x.v))
  return `<h4>Population · ${f.length} figure${f.length>1?'s':''}</h4><table class="jy-pop">${f.map(x=>`<tr title="${e(BASIS[x.basis][1]+(x.by?' · '+x.by:''))}"><th>${e(yearText(x.t))}</th><td class="jy-b ${e(x.basis)}"><i style="left:${x.lo!=null?(x.lo/max*100).toFixed(1):0}%;width:${(((x.hi??x.v)-(x.lo??0))/max*100).toFixed(1)}%"></i>${x.lo!=null?`<u style="left:${(x.v/max*100).toFixed(1)}%"></u>`:''}</td><td><b>${amount(x.v)}</b>${x.lo!=null?` <small>${amount(x.lo)}–${amount(x.hi)}</small>`:''}</td><td><small>${BASIS[x.basis][0]} ${e(x.by||BASIS[x.basis][1])}</small></td></tr>`).join('')}</table><small class="jy-key">● counted · ◆ register of the time · ○ modern estimate · △ contemporary claim. A pale band is a stated range.</small>`
 }
 const eventRow=(j,v,full=true,s={})=>`<li class="k-${e(v.kind)}${s.place&&v.place===s.place?' at':''}"><time>${e(yearText(v.t))}${v.end?'–'+e(yearText(v.end)):''}</time><div><b>${e(v.title)}</b><small class="jy-kind">${e(EVENT[v.kind])}</small>${full?`<p>${e(v.text)}</p>`:''}
  <span class="jy-meta">${[v.place&&full&&act('place',e(j.places[v.place].name),j.id+'|'+v.place),...(v.people||[]).map(k=>j.names['bio:'+k]).filter(Boolean).map(p=>btn('l-bio',e(p.name),p.id,'textlink')),...[...new Set((v.evidence||[]).map(r=>typeof r==='string'?r:r.ref))].slice(0,2).map(r=>cite(j,r))].filter(Boolean).join(' · ')}</span></div>${full&&v.plate&&j.names['plate:'+v.plate]?act('plate',`<img loading="lazy" decoding="async" src="/plate/${e(v.plate)}${j.names['plate:'+v.plate].thumb?'.t':''}" alt="">`,v.plate,'jy-evimg',j.names['plate:'+v.plate].title):''}</li>`
 const chips=(j,s,w)=>`<div class="jy-bar" role="group" aria-label="Period">${act('period','All periods',w.id+'|','chip'+(s.period?'':' on'))}${j.periods.map(p=>act('period',`${e(p.label)} <i>${span(p)}</i>`,w.id+'|'+p.id,'chip'+(s.period===p.id?' on':''),p.note||'')).join('')}</div>`
 // Economic observations recorded at a place, and the subjects that connect this journey with others.
 const money=(j,id)=>{const v=j.economy?.facts?.[id]||[];return v.length?`<h4>Prices, wages and quantities · ${v.length}</h4><div class="ec-here">${v.slice(0,10).map(f=>btn('e-fact',`<span>${e(f.title)} <small>${e(yearText(String(f.t)))}</small></span><b>${amount(f.v)} <small>${e(f.unit)}</small></b>`,f.id,'')).join('')}</div>`:''}
 const threads=j=>{const v=j.economy?.threads||[];return v.length?`<h4>Subjects that lead to other journeys</h4><div class="row wrap">${v.map(t=>btn('e-opent',e(t.title)+' <b>'+t.stops+'</b>',t.id,'chip')).join('')}</div>`:''}
 // ---------------------------------------------------------------- the dossier beside the map
 function side(j,s,w){
  const p=periodOf(j,s)
  if(s.place&&j.places[s.place]){
   const id=s.place,x=j.places[id],ev=(j.events||[]).filter(v=>v.place===id).sort((a,b)=>yr(a.t)-yr(b.t)),through=(j.routes||[]).filter(r=>(r.stops||[]).includes(id))
   return `<article class="jy-place"><small class="lg-kind">${e(x.kind)}${x.modern?' · today '+e(x.modern):''}${x.from!=null?' · in this story '+span(x):''}</small>
    <h3>${e(x.name)}${x.native?` <span class="lg-o" lang="${e(x.lang||'')}">${e(x.native)}</span>`:''}</h3><p>${e(x.role)}</p>
    ${thumbs(j,x.plates)}${figures(x)}${money(j,id)}${ev.length?`<h4>What happened here</h4><ol class="jy-events mini">${ev.map(v=>eventRow(j,v,false)).join('')}</ol>`:''}
    ${(x.passages||[]).map(k=>passage(j,k)).join('')}${people(j,x.people)}${measures(j,x.measures)}${words(j,x.lexemes)}
    ${through.length?`<h4>Routes through it</h4><div class="row wrap">${through.map(r=>act('route',e(r.name),w.id+'|'+r.id,'chip')).join('')}</div>`:''}
    ${sources(j,[...(x.evidence||[]),...(x.pop||[]).map(f=>f.ref).filter(Boolean)])}<div class="row">${act('place','← All places',w.id+'|')}</div></article>`
  }
  if(s.route){
   const r=(j.routes||[]).find(x=>x.id===s.route)
   if(r)return `<article class="jy-place"><small class="lg-kind">${e(KIND[r.kind][1])}${r.from!=null?' · '+span(r):''}</small><h3>${e(r.name)}</h3>
    <p class="jy-facts">${[r.length_km&&`<b>${amount(r.length_km)}</b> km`,r.days&&`<b>${e(String(r.days))}</b> days`].filter(Boolean).join(' · ')}</p><p>${e(r.note||'')}</p>
    <p class="lg-note">${r.certainty==='schematic'?'The line is schematic. It joins the recorded stopping places and does not trace the track that was sailed or walked.':r.certainty==='surveyed'?'The line follows a surveyed course.':'The stages are documented. The line between them is drawn straight.'}</p>
    ${(r.stops||[]).length?`<h4>Stages</h4><div class="row wrap">${r.stops.map(k=>act('place',e(j.places[k].name),w.id+'|'+k,'chip')).join('')}</div>`:''}${sources(j,r.evidence)}<div class="row">${act('place','← All places',w.id+'|')}</div></article>`
  }
  const here=Object.entries(j.places).filter(([,x])=>inSpan(x,p)).map(([id,x])=>[id,x,figureAt(x,p)]).sort((a,b)=>(b[2]?.v||0)-(a[2]?.v||0)||a[1].name.localeCompare(b[1].name))
  const kinds=[...new Set((j.routes||[]).filter(r=>inSpan(r,p)).map(r=>r.kind))]
  return `<article class="jy-place"><small class="lg-kind">${p?e(p.label)+' · '+span(p):'The whole journey · '+span({from:Math.min(...j.periods.map(x=>x.from)),to:Math.max(...j.periods.map(x=>x.to))})}</small>
   <h3 class="jy-q">${e(p?.title||j.question)}</h3><p>${e(p?.note||j.standfirst)}</p>
   ${kinds.length?`<p class="jy-legend">${kinds.map(k=>`<span><i style="background:${KIND[k][0]}"></i>${e(KIND[k][1])}</span>`).join('')}<span><i class="dash"></i>schematic line</span><span><i class="dot"></i>circle area follows population where a figure exists</span></p>`:''}
   <h4>${here.length} place${here.length===1?'':'s'}${p?' in this period':''}</h4><div class="jy-list">${here.map(([id,x,f])=>act('place',`<b>${e(x.name)}</b><small>${e(x.kind)}${f?` · ${BASIS[f.basis][0]} ${amount(f.v)} in ${e(yearText(f.t))}`:''}</small>`,w.id+'|'+id,'jy-row')).join('')}</div>
   ${p?'':threads(j)+people(j,j.people)+measures(j,j.measures)}</article>`
 }
 // ---------------------------------------------------------------- the map
 const catalog=async()=>cat??=await get('geo-catalog')
 const mapDoc=(j,s,w)=>{
  const p=periodOf(j,s),mid=p?Math.round((p.from+p.to)/2):null,v=j.frames?.[w?.frame]||j.view
  return {...blank(),view:{center:v.center,zoom:v.zoom,bearing:0,pitch:0},relief:!!j.relief,
   layers:(j.layers||[]).map(l=>typeof l==='string'?{id:l}:l).filter(l=>l.from==null||(!v.plain&&p&&l.from<=p.to&&(l.to??1e9)>=p.from)).map(l=>({id:l.id,visible:true,opacity:l.opacity??.6,...(l.period==='auto'?{period:Math.max(l.min??-1e9,Math.min(l.max??1e9,mid??l.max??2019))}:l.period!=null?{period:l.period}:{})}))}
 }
 function features(j,s){
  const p=periodOf(j,s),t=top(j),out=[]
  for(const g of j.regions||[])out.push({type:'Feature',properties:{t:'region',id:g.id,name:g.name,on:+inSpan(g,p)},geometry:{type:'Polygon',coordinates:[[...g.ring,g.ring[0]]]}})
  for(const r of j.routes||[])out.push({type:'Feature',properties:{t:'route',id:r.id,name:r.name,kind:r.kind,sch:+(r.certainty==='schematic'),on:+inSpan(r,p),sel:+(s.route===r.id)},geometry:{type:'LineString',coordinates:r.path}})
  for(const [id,x] of Object.entries(j.places)){const f=figureAt(x,p);out.push({type:'Feature',properties:{t:'place',id,name:x.name,on:+inSpan(x,p),sel:+(s.place===id),r:f?4.5+Math.sqrt(f.v/t)*17:5,n:+!!f},geometry:{type:'Point',coordinates:[x.lon,x.lat]}})}
  return {type:'FeatureCollection',features:out}
 }
 function dress(m,j,s,node,w){
  const map=m.map,dark=document.documentElement.dataset.theme==='dark',on=['==',['get','on'],1],sel=['==',['get','sel'],1]
  const colour=['match',['get','kind'],...Object.entries(KIND).flatMap(([k,v])=>[k,v[0]]),'#64748b']
  // Today's towns and provinces are hidden: the journey draws its own places. Coastlines, rivers and country outlines stay as today's.
  for(const id of ['base-locality','base-region','l-adm1','l-adm2'])if(map.getLayer(id))map.setLayoutProperty(id,'visibility','none')
  if(map.getLayer('l-country'))map.setPaintProperty('l-country','line-opacity',.28)
  if(map.getLayer('base-country'))map.setPaintProperty('base-country','text-opacity',.45)
  map.addSource('jy',{type:'geojson',data:features(j,s)})
  const add=l=>map.addLayer({source:'jy',...l})
  add({id:'jy-region',type:'fill',filter:['==',['get','t'],'region'],paint:{'fill-color':'#c9a35f','fill-opacity':['case',on,.17,0]}})
  add({id:'jy-region-line',type:'line',filter:['==',['get','t'],'region'],paint:{'line-color':dark?'#d9b877':'#7d5526','line-width':1.1,'line-dasharray':[3,2],'line-opacity':['case',on,.75,0]}})
  for(const [id,sch] of [['jy-route',0],['jy-route-s',1]])add({id,type:'line',filter:['all',['==',['get','t'],'route'],['==',['get','sch'],sch]],layout:{'line-cap':'round','line-join':'round'},paint:{'line-color':colour,'line-width':['case',sel,4.4,2.3],'line-opacity':['case',on,.9,.12],...(sch?{'line-dasharray':[1.6,1.9]}:{})}})
  add({id:'jy-route-hit',type:'line',filter:['==',['get','t'],'route'],paint:{'line-color':'#000','line-opacity':.001,'line-width':14}})
  add({id:'jy-place',type:'circle',filter:['==',['get','t'],'place'],paint:{'circle-radius':['case',on,['get','r'],3],'circle-color':['case',sel,'#b4532a',['==',['get','n'],1],'#e09a76','#f6e7d8'],'circle-opacity':['case',on,.86,.3],'circle-stroke-color':['case',sel,dark?'#fff':'#3a1d10','#b4532a'],'circle-stroke-width':['case',sel,2.8,1.2],'circle-stroke-opacity':['case',on,1,.3]}})
  add({id:'jy-label',type:'symbol',filter:['all',['==',['get','t'],'place'],on],layout:{'text-font':['Segoe UI','sans-serif'],'text-field':['get','name'],'text-size':['case',sel,13,11.5],'text-variable-anchor':['top','bottom','left','right'],'text-radial-offset':['+',.35,['/',['get','r'],11]],'text-optional':true,'symbol-sort-key':['-',0,['+',['get','r'],['*',40,['get','sel']]]]},paint:{'text-color':dark?'#e8edf7':'#2a2f3a','text-halo-color':dark?'#121a26':'#fbfaf6','text-halo-width':1.7}})
  const hit=pt=>{const b=[[pt.x-6,pt.y-6],[pt.x+6,pt.y+6]];return map.queryRenderedFeatures(b,{layers:['jy-place']})[0]||map.queryRenderedFeatures(b,{layers:['jy-route-hit']})[0]}
  map.on('click',ev=>{const f=hit(ev.point)?.properties;set(w,f?f.t==='place'?{place:f.id,route:''}:{route:f.id,place:''}:{place:'',route:''},'map')})
  let tip=null
  map.on('mousemove',ev=>{
   const f=hit(ev.point)?.properties
   map.getCanvas().style.cursor=f?'pointer':''
   if(!f){tip?.remove();tip=null;return}
   if(!tip){tip=document.createElement('div');tip.className='ct-tip jy-tip';node.querySelector('.jy-map').append(tip)}
   const x=f.t==='place'&&j.places[f.id],g=x&&figureAt(x,periodOf(j,choice(w)))
   tip.innerHTML=`<b>${e(f.name)}</b>${x?` ${e(x.kind)}${g?' · '+amount(g.v)+' in '+e(yearText(g.t)):''}`:' '+e(KIND[f.kind]?.[1]||'')}`
   tip.style.left=Math.min(ev.point.x+12,map.getCanvas().clientWidth-190)+'px';tip.style.top=Math.max(4,ev.point.y-34)+'px'
  })
  map.on('mouseout',()=>{tip?.remove();tip=null})
 }
 async function start(node){
  const w=widgetOf(node),j=node._j
  if(!w||!j||live.has(w.id)||node.dataset.busy||(w.view||'map')!=='map')return
  node.dataset.busy='1'
  try{
   await catalog()
   if(!node.isConnected)return
   while(live.size>=LIVE)await freeze(live.keys().next().value)
   const canvas=node.querySelector('.jy-map'),still=canvas.querySelector('canvas.ct-still'),s=choice(w)
   const box=document.createElement('div');box.className='ct-canvas';canvas.append(box)
   const m=await openMap(box,mapDoc(j,s,w),{catalog:cat,api:get,compact:true,on:{first:()=>{still?.remove();canvas.querySelector('.ct-wait')?.remove()},error:msg=>node.dataset.error=msg}})
   if(!node.isConnected){m.destroy();box.remove();return}
   const held=node._view;if(held)m.jump(held)
   dress(m,j,s,node,w)
   live.set(w.id,{map:m,node,box,j});canvas.querySelector('.ct-wait')?.remove()
  }catch(err){node.querySelector('.jy-map').innerHTML=`<div class="ct-wait">${e(/webgl/i.test(err.message||err)?'This browser could not start its map graphics. The panel beside the map still works.':'The map could not be opened. '+(err.message||err))}</div>`}
  finally{delete node.dataset.busy}
 }
 async function freeze(id){
  const x=live.get(id);if(!x)return
  live.delete(id)
  const c=x.map.map.getCenter();x.node._view={center:[c.lng,c.lat],zoom:x.map.map.getZoom()}
  const pic=x.node.isConnected&&await x.map.still()
  x.map.destroy();x.box.remove()
  if(pic&&x.node.isConnected){pic.className='ct-still';x.node.querySelector('.jy-map')?.prepend(pic)}
 }
 const seen=new IntersectionObserver(list=>{for(const x of list)if(x.isIntersecting)start(x.target);else if(live.has(x.target.dataset.journey))freeze(x.target.dataset.journey)},{rootMargin:'140px'})
 // ---------------------------------------------------------------- the other views
 function timeline(j,s,w){
  const p=periodOf(j,s),all=(j.events||[]).slice().sort((a,b)=>yr(a.t)-yr(b.t)),ev=all.filter(v=>!p||(yr(v.t)>=p.from&&yr(v.t)<=p.to))
  const a=Math.min(...j.periods.map(x=>x.from)),b=Math.max(...j.periods.map(x=>x.to)),at=t=>((yr(t)-a)/Math.max(1,b-a)*100).toFixed(2)
  return `<div class="jy-ribbon" aria-hidden="true">${j.periods.map(x=>`<span class="${s.period===x.id?'on':''}" style="left:${at(x.from)}%;width:${(at(x.to)-at(x.from)).toFixed(2)}%" title="${e(x.label)}"><small>${e(x.label)}</small></span>`).join('')}${all.map(v=>`<i class="k-${e(v.kind)}${p&&!ev.includes(v)?' off':''}" style="left:${at(v.t)}%" title="${e(yearText(v.t)+' · '+v.title)}"></i>`).join('')}<em style="left:0">${e(yearText(a))}</em><em style="right:0">${e(yearText(b))}</em></div>
   ${chips(j,s,w)}<ol class="jy-events">${ev.map(v=>eventRow(j,v,true,s)).join('')||'<li>'+empty('No dated event in this period.')+'</li>'}</ol>`
 }
 const gallery=(j,s,w)=>{
  const ids=j.plates?.length?j.plates:Object.keys(j.names).filter(k=>k.startsWith('plate:')).map(k=>k.slice(6)),at=s.place&&j.places[s.place]
  const first=at?(at.plates||[]):[],rest=ids.filter(k=>!first.includes(k))
  return `${at&&first.length?`<div class="bio-follow">Plates of <b>${e(at.name)}</b> first ${act('place','Clear',w.id+'|')}</div>`:''}${thumbs(j,[...first,...rest],'grid')||empty('This journey has no plates yet.')}`
 }
 const hero=(j,w)=>{const p=j.names['plate:'+(w.item||j.plate)];return p?act('plate',`<img loading="lazy" decoding="async" src="/plate/${e(p.id)}" alt="${e(p.title)}"><span><b>${e(p.title)}</b><small>${e([p.creator,p.made].filter(Boolean).join(', '))}${badge(p)}</small></span>`,p.id,'jy-hero',p.title):empty('Choose a plate for this widget.')}
 function places(j,s,w){
  const rows=Object.entries(j.places).filter(([,x])=>(x.pop||[]).length).map(([id,x])=>[id,x,Math.max(...x.pop.map(f=>f.v))]).sort((a,b)=>b[2]-a[2]),t=top(j)
  if(!rows.length)return empty('No population figure is recorded for the places of this journey.')
  return `<div class="bio-scroll"><table class="jy-cmp"><thead><tr><th></th>${j.periods.map(p=>`<th class="${s.period===p.id?'on':''}">${act('period',e(p.label)+`<small>${span(p)}</small>`,w.id+'|'+(s.period===p.id?'':p.id),'')}</th>`).join('')}</tr></thead><tbody>${rows.map(([id,x])=>`<tr class="${s.place===id?'on':''}"><th>${act('place',e(x.name),w.id+'|'+(s.place===id?'':id),'')}</th>${j.periods.map(p=>{const f=figureAt(x,p);return f?`<td title="${e(yearText(f.t)+' · '+BASIS[f.basis][1]+(f.by?' · '+f.by:''))}"><i style="width:${Math.max(2,Math.sqrt(f.v/t)*100).toFixed(1)}%"></i><b>${amount(f.v)}</b> <small>${BASIS[f.basis][0]}${f.lo!=null?' '+amount(f.lo)+'–'+amount(f.hi):''}</small></td>`:'<td class="none">·</td>'}).join('')}</tr>`).join('')}</tbody></table></div>
   <small class="jy-key">The largest figure recorded for each place within each period. ● counted · ◆ register of the time · ○ modern estimate · △ contemporary claim. Bars follow the square root, so a city four times larger has a bar twice as long. An empty cell means no figure is recorded, not that nobody lived there.</small>`
 }
 function passages(j,s,w){
  const all=[...(j.passages||[]).map(x=>[x,x.place||'']),...Object.entries(j.places).flatMap(([id,x])=>(x.passages||[]).map(k=>[k,id]))]
  const at=s.place&&all.some(x=>x[1]===s.place)?s.place:''
  return `${at?`<div class="bio-follow">Passages about <b>${e(j.places[at].name)}</b> ${act('place','Show all',w.id+'|')}</div>`:''}${all.filter(x=>!at||x[1]===at).map(([x,id])=>passage(j,x,id)).join('')||empty('No passage is recorded.')}`
 }
 // ---------------------------------------------------------------- drawing and following
 async function paint(node,w){
  const seq=node._seq=(node._seq||0)+1
  try{
   if(!w.journey){node.innerHTML=empty('Choose a journey for this widget.')+btn('editwidget','Edit this widget',w.id,'textlink');return}
   const j=node._j=await get('journey?'+q({id:w.journey})),s=choice(w),view=w.view||'map'
   if(node._seq!==seq)return
   if(view==='map'){
    if(!node.querySelector('.jy-map'))node.innerHTML=`<div class="jy-top"></div><div class="jy-split"><div class="jy-map" aria-label="Map of ${e(j.title)}"><div class="ct-wait">Map loads when it is in view</div></div><div class="jy-side"></div></div><small class="jy-key">Coastlines, rivers and country outlines are today’s. Places and routes are drawn from the cited sources for the period chosen.</small>`
    node.querySelector('.jy-top').innerHTML=chips(j,s,w)
    const box=node.querySelector('.jy-side');box.innerHTML=side(j,s,w);box.scrollTop=0
    const x=live.get(w.id)
    if(x){x.map.map.getSource('jy')?.setData(features(j,s));x.map.set(mapDoc(j,s,w))}
    seen.observe(node)
    return
   }
   node.innerHTML=view==='timeline'?timeline(j,s,w):view==='gallery'?gallery(j,s,w):view==='plate'?hero(j,w):view==='places'?places(j,s,w):passages(j,s,w)
  }catch(err){if(node._seq===seq)node.innerHTML=empty(err.message)+btn('editwidget','Edit this widget',w.id,'textlink')}
 }
 // A choice made in one widget reaches every widget of the same journey that follows the Study.
 function set(w,patch,from=''){
  Object.assign(choice(w),patch)
  for(const node of document.querySelectorAll('[data-journey]')){
   const k=widgetOf(node)
   if(!k||!node._drawn||(k.id!==w.id&&!(follows(w)&&follows(k)&&k.journey===w.journey)))continue
   paint(node,k).then(()=>{
    const x=live.get(k.id),s=choice(k),at=s.place&&x?.j.places[s.place]
    if(at&&from!=='map'&&!x.map.map.getBounds().contains([at.lon,at.lat]))x.map.map.easeTo({center:[at.lon,at.lat],duration:600})
   })
  }
 }
 const widget=w=>`<div class="bio-w lg-w jy-w jy-${e(w.view||'map')}" data-journey="${e(w.id)}"><div class="bio-wait">Loading…</div></div>`
 function hydrate(root=document){
  for(const [id,x] of [...live])if(!x.node.isConnected){x.map.destroy();live.delete(id)}
  const eye=new IntersectionObserver((seenList,o)=>{for(const x of seenList)if(x.isIntersecting){o.unobserve(x.target);const w=widgetOf(x.target);if(w){x.target._drawn=true;paint(x.target,w)}}},{rootMargin:'500px'})
  for(const node of root.querySelectorAll('[data-journey]'))if(widgetOf(node))eye.observe(node)
  if(root.querySelector('[data-journey]')&&!list)get('journeys').then(r=>list=r.items).catch(()=>{})
 }
 function editor(w){
  if(w.type!=='journey')return ''
  return (list?select('Journey','journey',list.map(x=>[x.id,x.title]),w.journey||'',null):field('Journey','journey',w.journey||''))+select('Show','view',VIEWS,w.view||'map',null)+field('Map frame, if the journey names several','frame',w.frame||'')+field('Plate, for the one-plate view','item',w.item||'')+
   select('Follow the period and place chosen in this Study','linked',[['yes','Yes · it changes with the map and the chronology'],['no','No · keep it independent']],w.linked||'yes',null)
 }
 async function light(id){
  const p=await get('plate?'+q({id}))
  modal(p.title,`<figure class="jy-light"><img src="/plate/${e(p.id)}" alt="${e(p.title)}"><figcaption><p>${e(p.depicts)}</p>
   <dl><dt>Made</dt><dd>${e([p.creator,p.made].filter(Boolean).join(', '))}</dd><dt>What it is</dt><dd>${e(p.nature[0].toUpperCase()+p.nature.slice(1))}${p.gap?'. '+e(p.gap):''}</dd>${p.institution?`<dt>Held by</dt><dd>${e(p.institution)}</dd>`:''}<dt>Licence</dt><dd>${p.licence_url?link(p.licence_url,p.licence):e(p.licence)}</dd><dt>Credit</dt><dd>${e(p.credit)}</dd></dl>
   ${link(p.page,'Open the holding page')}</figcaption></figure>`,'wide jy-dialog')
 }
 async function index(){
  const r=await get('journeys');list=r.items
  modal('Journeys',r.items.length?`<p>Each journey is a Study: a map that changes with the period, a chronology, plates, figures, people, words and an essay that argues one question.</p><div class="jy-index">${r.items.map(x=>x.studies[0]?btn('study',`${x.plate?`<img loading="lazy" src="/plate/${e(x.plate)}.t" alt="">`:''}<span><b>${e(x.title)}</b><em>${e(x.question)}</em><small>${span({from:x.span[0],to:x.span[1]})} · ${x.places} places · ${x.routes} routes · ${x.events} dated events</small></span>`,x.studies[0].id,'jy-card'):'').join('')}</div>`:empty('No journey has been loaded yet.'),'wide')
 }
 function handle(a,v,b){
  const [x,y='']=v.split('|'),w=(state().study?.widgets||[]).find(k=>k.id===x)
  switch(a){
   case 'j-period':return w&&set(w,{period:y})
   case 'j-place':return w&&set(w,{place:y,route:''})
   case 'j-route':return w&&set(w,{route:y,place:''})
   case 'j-plate':return light(v)
   case 'j-index':return index()
  }
 }
 function theme(){for(const [id,x] of [...live]){const node=x.node;x.map.destroy();x.box.remove();live.delete(id);start(node)}}
 return {widget,hydrate,editor,act:handle,index,theme,probe:()=>({live:[...live.entries()].map(([id,x])=>({id,layers:x.map.map.getStyle().layers.filter(l=>l.id.startsWith('jy-')).map(l=>l.id),features:x.map.map.querySourceFeatures('jy').length,rendered:x.map.map.queryRenderedFeatures({layers:['jy-place']}).length})),shared:Object.fromEntries(shared)})}
}
