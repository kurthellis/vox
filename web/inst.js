// Institutions and Power. One institution at one moment: its offices, people, powers, places, money, relations and texts.
// Everything shown carries its basis. Nothing here adds a score: the six kinds of power stay apart.
// Amounts come from Historical Economics and Econoland, people from Biography, passages from Scriptorium, all read when shown.
import {reader,openers} from './instruments.js'
import {openMap,blank} from './mapkit.js'
import {yearText,amount} from './journey.js'
const VIEWS=[['dossier','Overview'],['structure','Offices and bodies'],['network','Relations'],['timeline','Changes over time'],['powers','Six kinds of power'],['map','Places'],['compare','Side by side'],['holders','Who held office in a year'],['people','People who served in several']]
const TABS=[['dossier','Overview'],['structure','Structure'],['people','People'],['powers','Power'],['map','Places'],['timeline','Time'],['money','Economy'],['network','Relations'],['texts','Ideas and texts'],['evidence','Evidence']]
const GROUP={authority:['#b4532a','','Authority'],money:['#1f7a5c','7 3','Money'],structure:['#3d74c9','','Structure and people'],change:['#7c8494','2 4','Origins'],outside:['#7a4fb5','2 3','Dealings'],people:['#a8761a','5 3','Office held']}
const MODE={present:['#3d74c9','#8fb0ec'],jurisdiction:['#b4532a','#e39a78'],activity:['#1f7a5c','#6fc0a3'],attested:['#a8761a','#e0b566'],claimed:['#7c8494','#aab4c4']}
const FAMILY={ancient:'#b4532a',bureaucracy:'#a8761a',knowledge:'#7a4fb5',commerce:'#1f7a5c',public:'#3d74c9',voluntary:'#7c6a58'}
const YEAR=/^-?\d{1,4}$/

export function institutions({state,api,btn,icon,e,link,modal,field,select,empty,queryString,dialog,save,notify}){
 const get=reader(api)
 const q=o=>String(queryString(Object.fromEntries(Object.entries(o).filter(([,v])=>v!==''&&v!=null))))
 const act=(a,html,v='',cls='textlink',tip='')=>btn('i-'+a,html,v,cls,tip)
 const local=new Map(),live=new Map(),trail=[],watched=new WeakSet()
 let space=null,meta=null,cat=null,all=null
 const S={q:'',family:'',lens:{},region:'',regionLabel:'',compare:[]}
 const schema=async()=>meta??=await get('inst-schema')
 const everything=async()=>all??=(await get('inst?limit=200')).items
 const st=k=>local.get(k),find=id=>(state().study?.widgets||[]).find(k=>k.id===id)
 const stage=k=>document.querySelector(`[data-in-stage="${CSS.escape(k)}"]`)
 const stateOf=n=>st(n?.closest('[data-in-stage]')?.dataset.inStage)
 // ---------------------------------------------------------------- shared pieces
 const span=(a,b)=>a==null&&b==null?'':a===b?yearText(a):a==null?'until '+yearText(b):b==null?'from '+yearText(a):yearText(a)+'–'+yearText(b)
 const life=d=>d.t0==null?(d.span||'Dates not established'):yearText(d.t0)+'–'+(d.t1==null?'today':yearText(d.t1))
 const lo=x=>x.t0!==undefined?x.t0:x.from??null,hi=x=>x.t1!==undefined?x.t1:x.to??null
 const on=(x,y)=>y==null||((lo(x)==null||lo(x)<=y)&&(hi(x)==null||hi(x)>=y))
 const sure=x=>`<span class="in-basis b-${e(x.basis)}" title="${e(meta.basis[x.basis])}">${e(x.basis)}</span>`
 const when=x=>{const t=span(lo(x),hi(x));return t?`<small class="in-when">${e(t)}</small>`:''}
 function src(x,d){
  const refs=x.evidence||[];if(!refs.length)return ''
  return `<details class="bio-src"><summary>${refs.length} source${refs.length>1?'s':''}</summary>${refs.map(r=>{const v=d.evidence?.[r.ref||r];return v?`<p>${v.url?link(v.url,v.title):e(v.title)} <small>${e([v.publisher,v.kind,v.published&&'published '+v.published,v.accessed&&'read '+v.accessed].filter(Boolean).join(' · '))}</small>${r.quote?`<q>${e(r.quote)}</q>`:''}</p>`:''}).join('')}</details>`
 }
 const foot=(x,d)=>`<div class="in-foot">${sure(x)}${when(x)}</div>${src(x,d)}`
 const inst=(key,name,cls='bio-ref')=>act('go',e(name),key,cls)
 const whom=(id,key,name,kind)=>key?inst(key,name):btn('l-bio',e(name),id,'bio-ref')
 const paras=t=>(t||'').split(/\n\s*\n/).map(p=>`<p>${e(p).replace(/\*([^*]+)\*/g,'<em>$1</em>')}</p>`).join('')
 const say=(t,a=true)=>{const x=meta.ties[t.kind];return a?x[0]:x[1]||x[0]}
 // ---------------------------------------------------------------- the year
 const bounds=d=>{const v=[d.t0,...d.changes.map(c=>+c.t),...d.tenures.map(t=>t.t0)].filter(x=>x!=null);return [d.t0??(v.length?Math.min(...v):1),d.t1??2026]}
 function clock(d,s){
  const [a,b]=bounds(d)
  return `<div class="in-clock"><label class="in-any"><input type="checkbox" data-in-any="${e(s.key)}" ${s.year==null?'checked':''}> All periods</label>
   <input type="range" min="${a}" max="${b}" value="${s.year??a}" data-in-year="${e(s.key)}" aria-label="Year" class="${s.year==null?'idle':''}"><output>${s.year==null?e(life(d)):e(yearText(s.year))}</output></div>`
 }
 const moment=(d,s)=>s.year==null?'':s.year<(d.t0??-9999)||s.year>(d.t1??9999)?`<p class="ec-warn">${e(d.title)} did not exist in ${e(yearText(s.year))}.</p>`:''
 // ---------------------------------------------------------------- overview
 function overview(d,s){
  const now=d.tenures.filter(t=>s.year!=null&&t.t0!=null&&on(t,s.year)),names=d.names||[]
  const by={};for(const t of d.traits.filter(t=>on(t,s.year)))(by[t.lens]??=[]).push(t)
  return `<div class="in-two"><div><p class="in-stand">${e(d.standfirst)}</p>${paras(d.body)}
    ${s.year!=null?`<h3>In ${e(yearText(s.year))}</h3>${now.length?`<div class="jy-people">${now.map(t=>person(t)).join('')}</div>`:'<p class="lg-hint">No holder is recorded here for this year.</p>'}`:''}
    <h3>What it could do</h3><ul class="in-list">${d.powers.filter(p=>on(p,s.year)&&p.basis!=='unknown').slice(0,5).map(p=>`<li><b>${e(p.title)}</b> <small>${e(meta.dimensions[p.dimension][0])}</small></li>`).join('')}</ul>${act('tab','All powers, with what limited them',s.key+'|powers')}
    ${d.changes.length?`<h3>Turning points</h3><ol class="in-turns">${d.changes.map(c=>`<li class="${s.year!=null&&+c.t>s.year?'later':''}">${act('year',e(yearText(c.t)),s.key+'|'+parseInt(c.t),'in-t')}<span>${e(c.title)}</span></li>`).join('')}</ol>`:''}</div>
   <aside class="in-side"><h3>Characteristics</h3>${Object.entries(by).map(([k,v])=>`<div class="in-lens"><small>${e(meta.lenses[k][0])}</small>${v.map(t=>act('lens',e(t.value)+(when(t)?` ${when(t)}`:''),k+'|'+t.value,'chip',meta.lenses[k][1][t.value]+'. Show others like this')).join('')}</div>`).join('')}
    <div class="in-lens"><small>Shape</small><span>${e(meta.shapes[d.shape])}</span></div>
    ${names.length?`<h3>Names</h3><table class="ha-names">${names.map(n=>`<tr class="${s.year!=null&&on(n,s.year)?'on':''}"><th>${e(n.name)}</th><td>${e(span(lo(n),hi(n)))}</td></tr>`).join('')}</table>`:''}
    ${d.continuity?`<h3>Is it one institution?</h3><p>${e(typeof d.continuity==='string'?d.continuity:d.continuity.text||'')}</p>`:''}
    <h3>What the sources cannot show</h3><p>${e(d.limits)}</p>
    ${d.studies.length||d.essays.length?`<h3>In Studies and essays</h3><div class="in-col">${d.studies.map(x=>btn('study',icon('time',13)+e(x.name),x.id,'textlink')).join('')}${d.essays.map(x=>btn('l-essay',icon('book',13)+e(x.title),x.id,'textlink')).join('')}</div>`:''}
    <h3>Elsewhere in Vox</h3><div class="in-col">${btn('b-open',icon('people',13)+'Biography record',d.entity,'textlink')}${d.atlas?btn('h-open',icon('globe',13)+e(d.atlas_title||'Historical Atlas'),d.atlas+(s.year!=null?'@'+s.year:''),'textlink'):''}</div></aside></div>`
 }
 // ---------------------------------------------------------------- structure
 const internal=(d,t)=>t.a===d.entity&&t.b===d.entity
 function structure(d,s){
  const parts=Object.entries(d.parts).filter(([,p])=>on(p,s.year)),gone=Object.entries(d.parts).filter(([,p])=>!on(p,s.year))
  if(!parts.length)return Object.keys(d.parts).length?`<p class="lg-hint">None of its recorded offices is dated to this year.</p>`:`<p class="ec-q">${e(meta.shapes[d.shape])}. No offices are recorded, because none is attested or because it had none.</p>${paras(d.limits)}`
  if(s.part&&!d.parts[s.part])s.part=''
  return `<p class="lg-hint">${e(meta.shapes[d.shape])}. ${d.shape==='hierarchy'?'Higher boxes stand above lower ones.':'Rows group offices of a similar standing. They do not mean that one row commands the next.'} Lines show recorded powers over one another. ${s.part?'':'Select an office to see what it did, who held it and what limited it.'}</p>
   <div class="in-org"><div class="in-chart" data-in-chart="${e(s.key)}"></div>${s.part?`<div class="in-detail" aria-live="polite">${office(d,s)}</div>`:''}</div>
   <div class="in-legend">${Object.entries(GROUP).filter(([g])=>['authority','money','structure'].includes(g)).map(([g,[c,dash,l]])=>`<span><svg width="26" height="8"><path d="M0 4H26" stroke="${c}" stroke-width="2" stroke-dasharray="${dash}"/></svg>${l}</span>`).join('')}<label><input type="checkbox" data-in-out="${e(s.key)}" ${s.outside!==false?'checked':''}> Bodies outside it that hold power over an office</label></div>
   ${gone.length?`<p class="lg-hint">Recorded for other periods: ${gone.map(([k,p])=>act('part',e(p.title)+' '+e(span(lo(p),hi(p))),s.key+'|'+k+'|'+(lo(p)??hi(p)??''))).join(' · ')}</p>`:''}`
 }
 function office(d,s){
  const k=s.part,p=d.parts[k],ties=d.ties.filter(t=>on(t,s.year)&&((t.a===d.entity&&t.part_a===k)||(t.b===d.entity&&t.part_b===k)))
  const line=t=>{const mine=t.a===d.entity&&t.part_a===k,o=mine?'b':'a',part=t[o+'_part'],same=t[o]===d.entity
   return `<li><span>${e(say(t,mine))}</span> ${same?act('part',e(part||d.title),s.key+'|'+t['part_'+o]):whom(t[o],t[o+'_key'],t[o+'_name'])+(part?` <small>${e(part)}</small>`:'')}${t.scope?` <small>${e(t.scope)}</small>`:''}${t.note?`<p>${e(t.note)}</p>`:''}${foot(t,d)}</li>`}
  const held=d.tenures.filter(t=>t.part===k&&on(t,s.year)),powers=d.powers.filter(x=>x.part===k&&on(x,s.year))
  return `<div class="row"><small class="lg-kind">${e(meta.parts[p.kind])}</small><span class="spacer"></span>${act('part','×',s.key+'|','iconbtn','Close this office')}</div><h3>${e(p.title)} ${p.native?`<span class="lg-o">${e(p.native)}</span>`:''}</h3><p>${e(p.duties)}</p>
   <dl class="in-dl">${[['Chosen',p.selection],['Term',p.term],['Seats',p.seats],['Limits',p.limits]].filter(x=>x[1]).map(([a,b])=>`<dt>${a}</dt><dd>${e(b)}</dd>`).join('')}</dl>${foot(p,d)}
   ${ties.length?`<h4>Its relations</h4><ul class="in-ties">${ties.map(line).join('')}</ul>`:''}${powers.length?`<h4>What it could do</h4>${powers.map(x=>power(x,d,s)).join('')}`:''}
   ${held.length?`<h4>Recorded holders${s.year!=null?' in '+e(yearText(s.year)):''}</h4><div class="in-holders">${held.map(t=>person(t)).join('')}</div>`:`<h4>Recorded holders</h4><p class="lg-hint">None in this library${s.year!=null?' for this year':''}.</p>`}`
 }
 // Boxes are ordinary buttons, so names wrap and the keyboard works. Lines are drawn behind them.
 function chart(node,d,s){
  const W=Math.max(300,node.clientWidth),parts=Object.entries(d.parts).filter(([,p])=>on(p,s.year)),B=Math.min(172,W-10),G=18,H=58,V=54
  const cols=Math.max(1,Math.floor((W+G)/(B+G))),at=new Map(),boxes=[]
  const ties=d.ties.filter(t=>on(t,s.year)&&t.kind!=='part_of'||internal(d,t)).filter(t=>on(t,s.year)&&['authority','money','structure'].includes(meta.ties[t.kind][2]))
  const mine=ties.filter(t=>internal(d,t)&&t.part_a&&t.part_b),out=s.outside===false?[]:ties.filter(t=>!internal(d,t)&&(t.a===d.entity?t.part_a:t.part_b))
  const levels=new Map();for(const x of parts){const l=x[1].level??1;levels.has(l)||levels.set(l,[]);levels.get(l).push(x)}
  let y=6;const bands=[]
  const row=(items,cls)=>{for(let i=0;i<items.length;i+=cols){const r=items.slice(i,i+cols),x0=(W-r.length*B-(r.length-1)*G)/2;bands.push({y,gaps:[...r.map((_,j)=>x0+j*(B+G)-G/2),x0+r.length*(B+G)-G/2]});r.forEach(([k,label,sub,data],j)=>{const b={k,x:x0+j*(B+G),y};at.set(k,b);boxes.push(`<button type="button" data-act="${data[0]}" data-val="${e(data[1])}" class="in-box ${cls} ${s.part===k?'on':''}" style="left:${b.x}px;top:${y}px;width:${B}px;height:${H}px" title="${e(label)}"><b>${e(label)}</b><small>${e(sub)}</small></button>`)});y+=H+(i+cols<items.length?20:V)}}
  const outer=[...new Map(out.map(t=>{const o=t.a===d.entity?'b':'a';return [t[o],[ 'x:'+t[o],t[o+'_name'],'Outside it',t[o+'_key']?['i-go',t[o+'_key']]:['l-bio',t[o]]]]})).values()].slice(0,cols*2)
  if(outer.length)row(outer,'out')
  for(const l of [...levels.keys()].sort((a,b)=>a-b))row(levels.get(l).map(([k,p])=>[k,p.title,[p.seats&&p.seats.length<22?p.seats:'',p.selection||meta.parts[p.kind]].filter(Boolean).join(' · '),['i-part',s.key+'|'+(s.part===k?'':k)]]),'')
  const seen=new Map(),paths=[],marks=[]
  for(const t of [...mine,...out]){
   const a=at.get(t.a===d.entity?t.part_a:'x:'+t.a),b=at.get(t.b===d.entity?t.part_b:'x:'+t.b);if(!a||!b||a===b)continue
   const pair=[a.k,b.k].sort().join('|'),n=seen.get(pair)||0;seen.set(pair,n+1)
   const g=meta.ties[t.kind][2],[c,dash]=GROUP[g],shift=(n%2?1:-1)*Math.ceil(n/2)*15,hot=s.part&&(a.k===s.part||b.k===s.part),dim=s.part&&!hot
   let path,mx,my
   if(a.y===b.y){const x1=a.x+B/2,x2=b.x+B/2,up=20+14*n+Math.min(18,Math.abs(x2-x1)/40);path=`M${x1} ${a.y+H}C${x1} ${a.y+H+up} ${x2} ${a.y+H+up} ${x2} ${a.y+H}`;mx=(x1+x2)/2;my=a.y+H+up*.75}
   else{   // A line that skips a row passes between its boxes, never behind one.
    const down=a.y<b.y,x1=a.x+B/2+shift,x2=b.x+B/2+shift,y1=down?a.y+H:a.y,y2=down?b.y:b.y+H,stops=[[x1,y1]]
    for(const row of down?bands:[...bands].reverse())if(down?row.y>a.y&&row.y<b.y:row.y<a.y&&row.y>b.y){const want=stops.at(-1)[0]+(x2-stops.at(-1)[0])*.5,x=row.gaps.reduce((m,g)=>Math.abs(g-want)<Math.abs(m-want)?g:m)+(n%3-1)*3;stops.push([x,down?row.y:row.y+H],[x,down?row.y+H:row.y])}
    stops.push([x2,y2]);path=`M${x1} ${y1}`
    for(let i=1;i<stops.length;i++){const [px,py]=stops[i-1],[qx,qy]=stops[i],k=(qy-py)*.45;path+=px===qx?`L${qx} ${qy}`:`C${px} ${py+k} ${qx} ${qy-k} ${qx} ${qy}`}
    mx=(stops[0][0]+stops[1][0])/2;my=(stops[0][1]+stops[1][1])/2}
   paths.push(`<path d="${path}" stroke="${c}" stroke-dasharray="${dash}" class="${dim?'dim':hot?'hot':''}" marker-end="url(#in-${s.key}-${g})"><title>${e((t.a===d.entity?t.a_part:t.a_name)+' · '+say(t)+' · '+(t.b===d.entity?t.b_part:t.b_name))}</title></path>`)
   if(hot||(!s.part&&mine.length+out.length<=9))marks.push(`<text x="${mx}" y="${my+3+(n%3)*11}" text-anchor="middle">${e(say(t).toLowerCase())}</text>`)
  }
  node.style.height=y-V+(mine.some(t=>at.get(t.part_a)?.y===at.get(t.part_b)?.y)?44:12)+'px'
  node.innerHTML=`<svg width="${W}" height="${y}" aria-hidden="true"><defs>${['authority','money','structure'].map(g=>`<marker id="in-${s.key}-${g}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="${GROUP[g][0]}"/></marker>`).join('')}</defs>${paths.join('')}${marks.join('')}</svg>${boxes.join('')}`
 }
 // ---------------------------------------------------------------- people
 const person=(t,extra='')=>`<div class="in-person">${btn('b-open',`<b>${e(t.name)}</b>`,t.person,'bio-ref')}<small>${e([t.title||t.part_title||meta.roles[t.role],t.chosen&&t.chosen!=='unknown'&&meta.chosen[t.chosen],span(t.t0,t.t1)].filter(Boolean).join(' · '))}</small>${extra}</div>`
 function people(d,s){
  const list=d.tenures.filter(t=>on(t,s.year)),known=new Set(d.tenures.map(t=>t.person)),rest=d.claims.filter(c=>!known.has(c.subject))
  const groups=new Map();for(const t of list){const k=t.part_title||'Without a named office';groups.has(k)||groups.set(k,[]);groups.get(k).push(t)}
  return `${[...groups].map(([k,v])=>`<h3>${e(k)}</h3><div class="in-cards">${v.map(t=>`<article>${person(t)}${t.note?`<p>${e(t.note)}</p>`:''}${foot(t,d)}</article>`).join('')}</div>`).join('')||`<p class="lg-hint">No person is recorded here${s.year!=null?' for this year':''}.</p>`}
   ${rest.length?`<h3>Also recorded in Biography</h3><div class="jy-people">${rest.slice(0,24).map(c=>btn('b-open',`<b>${e(c.other_name)}</b><small>${e([c.role,span(c.started&&parseInt(c.started),c.ended&&parseInt(c.ended))].filter(Boolean).join(' · ')||c.predicate.replace(/_/g,' '))}</small>`,c.subject,'jy-person')).join('')}</div>`:''}
   <div class="in-moved" data-in-moved="${e(d.id)}"></div><p class="lg-hint">These are the people this library has recorded, not the full list of those who served. Working in the same institution is not evidence of agreement.</p>`
 }
 async function moved(node){
  const r=await get('inst-people?'+q({id:node.dataset.inMoved}))
  node.innerHTML=r.items.length?`<h3>Also served elsewhere</h3>${movers(r)}`:''
 }
 const movers=r=>`<div class="in-rows">${r.items.map(p=>`<div>${btn('b-open',e(p.name),p.id,'bio-ref')}<span>${p.roles.map(x=>`${inst(x.key,x.title)} <small>${e([x.role,span(x.t0,x.t1)].filter(Boolean).join(' · '))}</small>`).join('<br>')}</span></div>`).join('')}</div>`
 // ---------------------------------------------------------------- power
 const power=(p,d,s)=>`<article class="in-power"><b>${e(p.title)}</b><p>${e(p.text)}</p>${p.limits?`<p class="in-limit"><b>Limited by</b> ${e(p.limits)}</p>`:''}${p.note?`<p class="lg-hint">${e(p.note)}</p>`:''}${p.part&&s?act('part',e(d.parts[p.part]?.title||p.part),s.key+'|'+p.part):''}${foot(p,d)}</article>`
 const powers=(d,s)=>{const all=Object.entries(meta.dimensions).map(([k,[l,what]])=>({l,what,v:d.powers.filter(p=>p.dimension===k&&on(p,s.year))})),none=all.filter(x=>!x.v.length)
  return `<p class="lg-hint">Six different questions. They are not added up, because a veto, a treasury and a reputation have no common unit.</p><div class="in-dims">${all.filter(x=>x.v.length).map(x=>`<section><h3>${e(x.l)}</h3><small>${e(x.what)}</small>${x.v.map(p=>power(p,d,s)).join('')}</section>`).join('')}</div>${none.length?`<p class="lg-hint in-none">Nothing is recorded${s.year!=null?' for this year':''} under ${none.map(x=>`<b>${e(x.l.toLowerCase())}</b>`).join(', ')}. That is a gap in this dossier, not a finding.</p>`:''}`}
 // ---------------------------------------------------------------- time
 function timeline(d,s){
  const [a,b]=bounds(d),W=1000,L=190,R=14,x=y=>L+(W-L-R)*(Math.max(a,Math.min(b,y))-a)/Math.max(1,b-a),H=21
  const rows=[];const push=(label,items,cls,go)=>rows.push({label,items,cls,go})
  push(d.title,[{a:d.t0??a,b:d.t1??b,t:life(d)}],'life')
  for(const n of d.names||[])push(n.name,[{a:lo(n)??a,b:hi(n)??b,t:n.name+' · '+span(lo(n),hi(n))}],'name')
  const dated=Object.entries(d.parts).filter(([,p])=>lo(p)!=null||hi(p)!=null)
  for(const [k,p] of dated)push(p.title,[{a:lo(p)??a,b:hi(p)??b,t:p.title+' · '+span(lo(p),hi(p))}],'part',['i-part',s.key+'|'+k])
  const by=new Map();for(const t of d.tenures.filter(t=>t.t0!=null||t.t1!=null)){by.has(t.person)||by.set(t.person,[]);by.get(t.person).push(t)}
  const folk=[...by.values()];for(const v of folk.slice(0,s.more?200:14))push(v[0].name,v.map(t=>({a:t.t0??t.t1,b:t.t1??t.t0,t:[t.name,t.title||t.part_title||meta.roles[t.role],span(t.t0,t.t1)].join(' · ')})),'who',['b-open',v[0].person])
  const base=rows.length*H+10,ticks=[],step=[10,20,25,50,100,200,250,500].find(k=>(b-a)/k<=9)||1000
  for(let y=Math.ceil(a/step)*step;y<=b;y+=step)ticks.push(y===0?1:y)
  const short=t=>t.length>27?t.slice(0,26)+'…':t
  return `<div class="in-scroll"><svg viewBox="0 0 ${W} ${base+24}" class="in-time" role="img" aria-label="Chronology of ${e(d.title)}">
   ${ticks.map(y=>`<path class="g" d="M${x(y)} 4V${base}"/><text class="t" x="${x(y)}" y="${base+15}" text-anchor="middle">${e(yearText(y))}</text>`).join('')}
   ${rows.map((r,i)=>`<g class="${r.cls}"><text ${r.go?`class="go" data-act="${r.go[0]}" data-val="${e(r.go[1])}"`:''} x="${L-9}" y="${i*H+18}" text-anchor="end">${e(short(r.label))}</text>${r.items.map(v=>`<rect x="${x(v.a)}" y="${i*H+7}" width="${Math.max(3,x(v.b)-x(v.a))}" height="${H-9}" rx="3"><title>${e(v.t)}</title></rect>`).join('')}</g>`).join('')}
   ${d.changes.map(c=>`<path class="c" d="M${x(parseInt(c.t))} 4V${base}" data-act="i-year" data-val="${e(s.key+'|'+parseInt(c.t))}"><title>${e(yearText(c.t)+' · '+c.title)}</title></path>`).join('')}
   ${s.year!=null?`<path class="now" d="M${x(s.year)} 2V${base+2}"/>`:''}</svg></div>
   ${folk.length>14&&!s.more?act('more',`Show all ${folk.length} people`,s.key):''}
   <h3>What changed</h3><ol class="in-changes">${d.changes.map(c=>`<li class="${s.year!=null&&+parseInt(c.t)>s.year?'later':''}">${act('year',e(yearText(c.t)),s.key+'|'+parseInt(c.t),'in-t','See the institution in this year')}<div><small class="lg-kind">${e(meta.changes[c.kind])}</small><b>${e(c.title)}</b><p>${e(c.text)}</p>${foot(c,d)}</div></li>`).join('')}</ol>
   ${d.chronology.length?`<h3>In the wider chronology</h3><ol class="jy-events mini">${d.chronology.map(v=>`<li><time>${e(yearText(v.t))}</time><div>${btn('h-open',e(v.title),v.id+'@'+v.t,'ha-ev')}</div></li>`).join('')}</ol>`:''}`
 }
 // ---------------------------------------------------------------- money
 function money(d){
  const facts=d.figures.filter(f=>f.kind==='fact'),groups=new Map()
  for(const f of facts){const k=f.item+'|'+f.unit+'|'+f.relation;groups.has(k)||groups.set(k,[]);groups.get(k).push(f)}
  const basis={record:'record',counted:'record',estimate:'estimate',claim:'claim'}
  const drawn=[...groups.values()].filter(v=>v.length>2),series=v=>openers.figure({title:v[0].item[0].toUpperCase()+v[0].item.slice(1),unit:v[0].unit,form:'line',join:v.length<5?'none':'',definition:v[0].title,caveat:[...new Set(v.map(f=>f.limits))].join(' '),series:[{label:d.title,points:v.map(f=>({t:f.t0,v:f.v,...(f.lo!=null?{lo:f.lo,hi:f.hi}:{}),basis:basis[f.status]||f.status})).sort((a,b)=>a.t-b.t)}]},{plain:true})
  const rows=r=>{const v=facts.filter(f=>f.relation===r);return v.length?`<h3>${e(meta.numbers[r])}</h3><div class="in-facts">${v.map(f=>`<div>${btn('e-fact',`<b>${amount(f.v)}${f.lo!=null?` <small>${amount(f.lo)}–${amount(f.hi)}</small>`:''} <small>${e(f.unit)}</small></b><span>${e(f.title)}</span><small>${e(span(f.t0,f.t1))} · ${e(f.status)}</small>`,f.fact,'in-fact')}${f.note?`<p>${e(f.note)}</p>`:''}</div>`).join('')}</div>`:''}
  const away=d.figures.filter(f=>f.kind==='series'),cmp=d.figures.filter(f=>f.kind==='cmp')
  if(!d.figures.length)return '<p class="lg-hint">No amount has been recorded for this institution. Many never published one.</p>'
  return `<p class="lg-hint">Amounts keep the unit of their source. Select one for its original words and limits.</p>${drawn.map(series).join('')}${rows('own')}${rows('proxy')}${rows('context')}
   ${cmp.length?`<h3>Comparisons with their working</h3><div class="row wrap">${cmp.map(f=>btn('e-compare',icon('chart',13)+e(f.title),f.cmp,'chip')).join('')}</div>`:''}
   ${away.length?`<h3>The economy around it, read from Econoland</h3>${away.map((f,i)=>openers.reference({id:`in-${d.id}-n${i}`,app:'econoland',kind:'numbers',recipe:f.recipe,relation:f.relation==='own'?'measures':f.relation,label:f.title,note:f.note,open:f.open||''})).join('')}`:''}`
 }
 const RELATION={constitutive:'contemporary',describes:'contemporary',ideal:'thematic',later:'later',thematic:'thematic'}
 const texts=d=>d.texts?.length?`<p class="lg-hint">Passages are read from Scriptorium. A philosopher’s ideal is not a description of how an institution worked.</p>${d.texts.map((t,i)=>openers.reference({id:`in-${d.id}-t${i}`,app:'scriptorium',kind:'passage',target:t.passage,beside:t.beside,relation:RELATION[t.relation],says:meta.texts[t.relation],label:t.title,note:t.note})).join('')}`:'<p class="lg-hint">No passage has been joined to this institution. Historical proximity alone is not a link.</p>'
 function evidence(d){
  const count={};for(const x of [...Object.values(d.parts),...d.powers,...d.traits,...d.changes,...d.ties.filter(t=>t.institution===d.id),...d.tenures,...d.places])count[x.basis]=(count[x.basis]||0)+1
  const sum=Object.values(count).reduce((a,b)=>a+b,0),v=Object.values(d.evidence)
  return `<h3>On what each statement rests</h3><table class="ec-table">${Object.entries(meta.basis).filter(([k])=>count[k]).map(([k,l])=>`<tr><th>${sure({basis:k})}</th><td>${e(l)}</td><td class="n">${count[k]}</td></tr>`).join('')}</table><p class="lg-hint">${sum} statements. The count describes this dossier, not the certainty of history.</p>
   <h3>What the sources cannot show</h3><p>${e(d.limits)}</p><h3>${v.length} sources</h3><ol class="in-sources">${v.map(x=>`<li>${x.url?link(x.url,x.title):e(x.title)} <small>${e([x.publisher,x.kind,x.language,x.published&&'published '+x.published,x.accessed&&'read '+x.accessed].filter(Boolean).join(' · '))}</small></li>`).join('')}</ol>`
 }
 // ---------------------------------------------------------------- relations
 function network(s){
  const g=s.groups||''
  return `<div class="in-tools">${[['','Every kind'],...Object.entries(meta.tie_groups)].map(([k,l])=>act('kinds',e(l),s.key+'|'+k,g===k?'lit':'')).join('')}</div>
   <div class="in-tools">${[[1,'Direct relations'],[2,'Two steps']].map(([n,l])=>act('depth',l,s.key+'|'+n,(s.depth||1)===n?'lit':'')).join('')}<label><input type="checkbox" data-in-folk="${e(s.key)}" ${s.folk?'checked':''}> People</label></div>
   <div class="in-net" data-in-net="${e(s.key)}"><div class="bio-wait">Reading…</div></div>`
 }
 async function drawNet(node,s){
  const r=await get('inst-network?'+q({id:s.id,depth:s.depth||1,kinds:s.groups,people:s.folk?1:'',year:s.year,limit:(s.depth||1)>1?60:44}))
  if(!node.isConnected)return
  const by=new Map(r.nodes.map(n=>[n.id,n])),me=by.get(r.start),near=r.nodes.filter(n=>n.step===1),far=r.nodes.filter(n=>n.step===2)
  if(!near.length){node.innerHTML=empty('No relation of this kind is recorded here.');return}
  const between=(a,b)=>r.edges.filter(x=>(x.a===a&&x.b===b)||(x.a===b&&x.b===a)),two=x=>meta.ties[x.kind]&&!meta.ties[x.kind][1]
  const side=n=>{const v=between(n.id,me.id),into=v.filter(x=>x.b===me.id&&!two(x)).length;return into>v.length-into||(into===v.length-into&&into)?'L':'R'}
  const order=Object.keys(GROUP),L=[],R=[]
  for(const n of near){n.side=side(n);n.g=between(n.id,me.id)[0].group;(n.side==='L'?L:R).push(n)}
  for(const v of [L,R])v.sort((a,b)=>order.indexOf(a.g)-order.indexOf(b.g)||a.name.localeCompare(b.name))
  // A one-sided picture is balanced only when nothing would then point the wrong way.
  const W=Math.max(node.clientWidth,far.length?900:320),slim=W<620,bw=far.length?W*.2:Math.min(270,W*(slim?.44:.31)),h=42,X=far.length?{LL:0,L:W*.225,C:W*.5,R:W*.575,RR:W-bw}:{L:0,C:W/2,R:W-bw}
  const LL=[],RR=[];for(const n of far){const p=near.find(m=>between(n.id,m.id).length);n.up=p;(p?.side==='L'?LL:RR).push(n)}
  for(const [v,base] of [[LL,L],[RR,R]])v.sort((a,b)=>base.indexOf(a.up)-base.indexOf(b.up))
  const tall=Math.max(L.length,R.length,LL.length,RR.length,3)*h+10,pos=new Map(),html=[]
  const caption=(n,o)=>{const v=between(n.id,o.id);return [...new Set(v.map(x=>x.kind==='role'?x.label:x.a===o.id?meta.ties[x.kind][1]||meta.ties[x.kind][0]:meta.ties[x.kind][0]))].map((t,i)=>i?t.toLowerCase():t).join(', ')}
  const lay=(v,k)=>v.forEach((n,i)=>{const y=(tall-v.length*h)/2+i*h+h/2;pos.set(n.id,{x:X[k],y,l:X[k],r:X[k]+bw});html.push(`<button type="button" data-act="i-pick" data-val="${e(s.key+'|'+n.id)}" class="in-node ${n.key?'':n.kind==='person'?'p':'x'} ${s.pick===n.id?'on':''}" style="left:${X[k]}px;top:${y-h/2+3}px;width:${bw}px;height:${h-6}px" title="${e(n.name)}"><b>${e(n.name)}</b><small>${e(caption(n,n.step===1?me:n.up||me))}</small></button>`)})
  lay(L,'L');lay(R,'R');lay(LL,'LL');lay(RR,'RR')
  const cw=far.length?W*.12:Math.min(190,W*(slim?.1:.24));pos.set(me.id,{x:X.C-cw/2,y:tall/2,l:far.length?W*.44:X.C-cw/2,r:far.length?W*.56:X.C+cw/2})
  const wire=x=>{const a=pos.get(x.a),b=pos.get(x.b);if(!a||!b)return ''
   const [c,dash]=GROUP[x.group],hot=s.pick&&(x.a===s.pick||x.b===s.pick),flank=Math.abs(a.l-b.l)<4
   const x1=flank?(a.l<W/2?a.r:a.l):a.l<b.l?a.r:a.l,x2=flank?(b.l<W/2?b.r:b.l):a.l<b.l?b.l:b.r,k=flank?(a.l<W/2?34:-34):(x2-x1)*.5
   return `<path d="M${x1} ${a.y}C${x1+k} ${a.y} ${flank?x2+k:x2-k} ${b.y} ${x2} ${b.y}" stroke="${c}" stroke-dasharray="${dash}" class="${s.pick&&!hot?'dim':hot?'hot':''}" ${two(x)||x.group==='people'?'':`marker-end="url(#net-${s.key}-${x.group})"`}/>`}
  const one=by.get(s.pick),v=one?r.edges.filter(x=>x.a===one.id||x.b===one.id):[]
  node.innerHTML=`<div class="in-scroll"><div class="in-web" style="height:${tall}px;width:${W}px"><svg width="${W}" height="${tall}" aria-hidden="true"><defs>${Object.entries(GROUP).map(([g,[c]])=>`<marker id="net-${s.key}-${g}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="${c}"/></marker>`).join('')}</defs>${r.edges.map(wire).join('')}</svg><div class="in-me ${slim?'slim':''}" style="left:${pos.get(me.id).l}px;width:${pos.get(me.id).r-pos.get(me.id).l}px;top:${slim?4:tall/2-24}px${slim?`;height:${tall-8}px`:''}" title="${e(me.name)}"><b>${e(me.name)}</b></div>${html.join('')}</div></div>
   <div class="in-legend">${Object.entries(GROUP).filter(([g])=>r.edges.some(x=>x.group===g)).map(([g,[c,dash,l]])=>`<span><svg width="26" height="8"><path d="M0 4H26" stroke="${c}" stroke-width="2" stroke-dasharray="${dash}"/></svg>${l}</span>`).join('')}</div>
   ${one?`<div class="in-detail"><h3>${e(one.name)}</h3><small>${e([one.role,one.t0!=null&&life(one)].filter(Boolean).join(' · '))}</small><div class="row wrap">${one.key?act('go','Open this institution',one.key,'outline'):btn('b-open','Open in Biography',one.id,'outline')}${act('centre','Put it in the middle',s.key+'|'+one.id,'outline')}</div><ul class="in-ties">${v.map(x=>{const fwd=x.a===one.id,o=by.get(fwd?x.b:x.a);return `<li><span>${e(x.kind==='role'?x.label:fwd?meta.ties[x.kind][0]:meta.ties[x.kind][1]||meta.ties[x.kind][0])}</span> <b>${e(o.name)}</b>${x.items.map(i=>`<p>${e([i.title||i.part_title,i.scope,i.note].filter(Boolean).join('. '))} ${sure(i)}${when(i)}</p>`).join('')}</li>`}).join('')}</ul><p class="lg-hint">${one.degree} recorded neighbour${one.degree===1?'':'s'} in this library.</p></div>`:'<p class="lg-hint">Left: bodies that act on it. Right: bodies it acts on or deals with. Select one for the evidence of the link.</p>'}
   ${r.hidden?`<p class="ec-warn">${r.hidden} further links are not drawn. Choose one kind of relation or one year.</p>`:''}<p class="lg-hint">${e(r.caution)}</p>`
 }
 // ---------------------------------------------------------------- places
 const placesHtml=(list,s,d)=>`<div class="in-geo"><div class="ha-map in-map" data-in-map="${e(s.key)}" aria-label="Map of recorded places"><div class="ct-wait">Map loads when it is in view</div></div>
   <div class="in-legend">${Object.entries(meta.modes).filter(([k])=>list.some(p=>p.mode===k)).map(([k,l])=>`<span><i style="background:${MODE[k][0]}"></i>${e(l)}</span>`).join('')}<span><i class="ring"></i>an area, marked at its reference point</span></div></div>
   ${Object.entries(meta.modes).map(([k,l])=>{const v=list.filter(p=>p.mode===k);return v.length?`<h3>${e(l)}</h3><ul class="in-ties">${v.map(p=>`<li>${p.place&&!p.place.startsWith('place:')?btn('c-region',e(p.name),p.place,'bio-ref'):p.place?btn('h-open',e(p.name),p.place+(p.t0!=null?'@'+Math.max(-200,p.t0):''),'bio-ref'):`<b>${e(p.name)}</b>`}${d?'':' '+inst(p.institution,p.title)}${p.lon==null?' <small>not drawn, position not established</small>':''}${p.note?`<p>${e(p.note)}</p>`:''}${d?foot(p,d):`<div class="in-foot">${sure(p)}${when(p)}</div>`}</li>`).join('')}</ul>`:''}).join('')||'<p class="lg-hint">No place is recorded for this moment.</p>'}
   <p class="lg-hint">Points show where something is recorded. Vox holds no borders before 1886, so none are drawn for earlier years. Coastlines and the faint country names are today’s.</p>`
 const features=list=>({type:'FeatureCollection',features:list.filter(p=>p.lon!=null).map(p=>({type:'Feature',properties:{name:p.name,mode:p.mode,ring:+!p.precise,who:p.institution,sort:Object.keys(MODE).indexOf(p.mode)},geometry:{type:'Point',coordinates:[p.lon,p.lat]}}))})
 async function drawMap(host){
  const s=stateOf(host)||st(host.dataset.inMap);if(!s||live.has(s.key)||host._busy)return
  host._busy=true
  const list=s.places||[],drawn=list.filter(p=>p.lon!=null),dark=document.documentElement.dataset.theme==='dark'
  try{
   cat??=await get('geo-catalog')
   while(live.size>1)drop(live.keys().next().value)
   const box=document.createElement('div');box.className='ct-canvas';host.append(box)
   const xs=drawn.map(p=>p.lon),ys=drawn.map(p=>p.lat),wide=drawn.length?Math.max(...xs)-Math.min(...xs):200
   const m=await openMap(box,{...blank(),view:{center:drawn.length?[(Math.max(...xs)+Math.min(...xs))/2,(Math.max(...ys)+Math.min(...ys))/2]:[20,25],zoom:drawn.length?wide>120?1:3:1,bearing:0,pitch:0},layers:s.year>=1886?[{id:'historic-borders',visible:true,opacity:.5,period:Math.min(2019,s.year)}]:[]},{catalog:cat,api:get,compact:true,on:{first:()=>host.querySelector('.ct-wait')?.remove(),error:x=>host.dataset.error=x}})
   if(!host.isConnected){m.destroy();return}
   const map=m.map,tone=['match',['get','mode'],...Object.entries(MODE).flatMap(([k,c])=>[k,c[+dark]]),'#888']
   for(const id of ['base-locality','base-region','l-adm1','l-adm2'])if(map.getLayer(id))map.setLayoutProperty(id,'visibility','none')
   // Today's borders behind a past institution would be read as its own.
   if(map.getLayer('l-country'))map.setLayoutProperty('l-country','visibility','none')
   if(map.getLayer('base-country'))map.setPaintProperty('base-country','text-opacity',.35)
   map.addSource('in',{type:'geojson',data:features(list)})
   map.addLayer({id:'in-ring',type:'circle',source:'in',filter:['==',['get','ring'],1],paint:{'circle-radius':14,'circle-color':tone,'circle-opacity':.12,'circle-stroke-color':tone,'circle-stroke-width':1.8}})
   map.addLayer({id:'in-dot',type:'circle',source:'in',filter:['==',['get','ring'],0],layout:{'circle-sort-key':['-',0,['get','sort']]},paint:{'circle-radius':6,'circle-color':tone,'circle-stroke-color':dark?'#10141d':'#fff','circle-stroke-width':1.5}})
   map.addLayer({id:'in-label',type:'symbol',source:'in',layout:{'text-font':['Segoe UI','sans-serif'],'text-field':['get','name'],'text-size':11.5,'text-variable-anchor':['top','bottom','left','right'],'text-radial-offset':.8,'text-optional':true},paint:{'text-color':dark?'#e8edf7':'#2a2f3a','text-halo-color':dark?'#121a26':'#fbfaf6','text-halo-width':1.6}})
   if(drawn.length>1&&wide<=200)map.fitBounds([[Math.min(...xs),Math.min(...ys)],[Math.max(...xs),Math.max(...ys)]],{padding:48,maxZoom:7,duration:0})
   live.set(s.key,{map:m,node:host,box});host.querySelector('.ct-wait')?.remove()
  }catch(err){host.innerHTML=`<div class="ct-wait">${e(/webgl/i.test(err.message||err)?'This browser could not start its map graphics. The list below has the same places.':'The map could not be opened. '+(err.message||err))}</div>`}
  finally{host._busy=false}
 }
 function drop(k){const x=live.get(k);if(!x)return;live.delete(k);x.map.destroy();x.box.remove();if(x.node.isConnected&&!x.node.querySelector('.ct-wait'))x.node.insertAdjacentHTML('beforeend','<div class="ct-wait">Map loads when it is in view</div>')}
 const inView=new IntersectionObserver(list=>{for(const x of list)if(x.isIntersecting)drawMap(x.target);else if(live.get(x.target.dataset.inMap)?.node===x.target)drop(x.target.dataset.inMap)},{rootMargin:'140px'})
 const resized=new ResizeObserver(list=>{for(const x of list){const n=x.target,w=Math.round(x.contentRect.width);if(n._w&&Math.abs(n._w-w)>6){n._w=w;const s=stateOf(n);if(s)n.dataset.inChart!=null?chart(n,s.d,s):drawNet(n,s)}else n._w=w}})
 // ---------------------------------------------------------------- comparison, office holders, paths
 function comparison(r){
  const head=`<thead><tr><th></th>${r.items.map(x=>`<th>${inst(x.id,x.title,'bio-title')}<small>${e(x.kind)} · ${e(life(x))}</small></th>`).join('')}</tr></thead>`,none='<span class="ec-none">nothing recorded</span>',band=t=>`<tr class="bio-band"><th colspan="${r.items.length+1}">${t}</th></tr>`
  const cell=v=>`<td>${v||none}</td>`
  return `${r.warnings.map(t=>`<p class="ec-warn">${e(t)}</p>`).join('')}<div class="bio-scroll"><table class="bio-compare">${head}<tbody>
   <tr><th>In short</th>${r.items.map(x=>cell(e(x.standfirst))).join('')}</tr><tr><th>Shape</th>${r.items.map(x=>cell(e(meta.shapes[x.shape]))).join('')}</tr>
   ${band('Characteristics')}${r.lenses.map(l=>`<tr><th>${e(l.label)}</th>${l.cells.map(c=>cell(c.map(t=>`<span class="chip ${l.shared.includes(t.value)?'same':''}" title="${e(t.note||meta.lenses[l.lens][1][t.value])}">${e(t.value)} ${when(t)}</span>`).join(''))).join('')}</tr>`).join('')}
   ${band('Six kinds of power')}${r.powers.map(p=>`<tr><th>${e(p.label)}</th>${p.cells.map(c=>cell(c.map(x=>`<p><b>${e(x.title)}</b> ${e(x.text)} ${sure(x)}</p>`).join(''))).join('')}</tr>`).join('')}
   ${band('Offices and how they are filled')}<tr><th>Offices</th>${r.offices.map(v=>cell(v.map(o=>`<p><b>${e(o.title)}</b> <small>${e([o.seats,o.selection,o.term].filter(Boolean).join(' · '))}</small></p>`).join(''))).join('')}</tr>
   ${r.numbers.length?band('Amounts with the same subject and unit'):''}${r.numbers.map(n=>`<tr><th>${e(n.item)}<br><small>${e(n.unit)}</small></th>${n.cells.map(c=>cell(c.map(f=>`<p>${btn('e-fact',`<b>${amount(f.v)}</b> ${e(span(f.t0,f.t1))}`,f.fact,'textlink')} <small>${e(f.status)}</small></p>`).join(''))).join('')}</tr>${n.apart>30?`<tr><td></td><td colspan="${r.items.length}"><span class="ec-warn">These years lie ${n.apart} apart. The gap may be time rather than the institutions.</span></td></tr>`:''}`).join('')}
   </tbody></table></div>${r.refused.length?`<h3>Not compared</h3>${r.refused.map(x=>`<p class="ec-why"><b>${e(x.topic)}.</b> ${e(x.reason)}</p>`).join('')}`:''}
   ${r.direct.length?`<h3>Recorded between them</h3><ul class="in-ties">${r.direct.map(t=>`<li><b>${e(t.a_name)}</b> ${e(say(t).toLowerCase())} <b>${e(t.b_name)}</b>${t.note?`<p>${e(t.note)}</p>`:''}<div class="in-foot">${sure(t)}${when(t)}</div></li>`).join('')}</ul>`:''}<p class="lg-hint">${e(r.caution)}</p>`
 }
 const pickOne=(name,v,label)=>`<label>${label}<select name="${name}"><option value="">Choose</option>${Object.entries(meta.families).map(([f,l])=>`<optgroup label="${e(l)}">${all.filter(x=>x.family===f).map(x=>`<option value="${e(x.id)}" ${v===x.id?'selected':''}>${e(x.title)}</option>`).join('')}</optgroup>`).join('')}</select></label>`
 async function toolCompare(s){
  await everything();const v=s.ids||S.compare
  const r=v.length>1?await get('inst-compare?'+q({ids:v.join(','),year:s.year})):null
  return `<h1>Side by side</h1><p class="ec-stand">Compare how institutions were ordered, who chose their leaders, what they could do and what they were paid. Amounts that do not share a unit are refused.</p>
   <form class="in-form" data-in-form="compare">${[0,1,2,3].map(i=>pickOne('i'+i,v[i],['First','Second','Third, if wanted','Fourth, if wanted'][i])).join('')}<label>In one year only<input name="year" inputmode="numeric" placeholder="any, or -100" value="${s.year??''}"></label><button class="primary">Compare</button></form>${r?comparison(r):''}${r&&state().study?act('pin','Add to Study',s.key+'|compare','outline'):''}`
 }
 async function toolHolders(s){
  await everything();const y=s.year??1700,r=await get('inst-holders?'+q({year:y,span:s.span||0})),by=new Map()
  for(const t of r.items){by.has(t.institution)||by.set(t.institution,[]);by.get(t.institution).push(t)}
  return `<h1>Who held office in ${e(yearText(y))}</h1><form class="in-form" data-in-form="holders"><label>Year<input name="year" inputmode="numeric" value="${y}"></label><label>And years either side<input name="span" inputmode="numeric" value="${s.span||0}"></label><button class="primary">Show</button></form>
   <div class="in-rows">${r.institutions.filter(x=>by.has(x.id)).map(x=>`<div>${inst(x.id,x.title)}<span>${by.get(x.id).map(t=>person(t)).join('')}</span></div>`).join('')||empty('No holder is recorded for this year.')}</div>
   ${r.silent.length?`<h3>Existed, but nobody is recorded for this year</h3><p>${r.institutions.filter(x=>r.silent.includes(x.id)).map(x=>inst(x.id,x.title)).join(' · ')}</p>`:''}<p class="lg-hint">${e(r.caution)}</p>`
 }
 async function toolPeople(){const r=await get('inst-people');return `<h1>People who served in several institutions</h1><p class="ec-stand">Careers connect institutions. ${r.items.length} of ${r.total} recorded people appear in more than one.</p>${movers(r)}<p class="lg-hint">${e(r.caution)}</p>`}
 async function toolPath(s){
  await everything();const r=s.a&&s.b?await get('inst-path?'+q({a:s.a,b:s.b})):null
  return `<h1>How two institutions are linked</h1><p class="ec-stand">The shortest chain of recorded relations and careers.</p><form class="in-form" data-in-form="path">${pickOne('a',s.a,'From')}${pickOne('b',s.b,'To')}<button class="primary">Find the chain</button></form>
   ${r?`<ol class="in-chain">${r.steps.map((x,i)=>`<li>${i?`<small>${e(x.label)}${x.t0!=null?' · '+e(span(x.t0,x.t1)):''}</small>`:''}${x.key?inst(x.key,x.name):btn('b-open',e(x.name),x.id,'bio-ref')}</li>`).join('')}</ol><p class="${r.apart?'ec-warn':'lg-hint'}">${e(r.note)}</p>`:''}`
 }
 async function toolWorld(s){
  await everything();const r=await get('inst-places?'+q({year:s.year,mode:s.mode,region:S.region}));s.places=r.items
  return `<h1>Where institutions acted</h1><p class="ec-stand">${r.items.length} recorded places of ${new Set(r.items.map(x=>x.institution)).size} institutions${s.year!=null?' in '+e(yearText(s.year)):''}. Being present, ruling, trading and claiming to rule are kept apart.</p>
   <form class="in-form" data-in-form="world"><label>Year<input name="year" inputmode="numeric" placeholder="any" value="${s.year??''}"></label><label>What they did there<select name="mode"><option value="">Anything</option>${Object.entries(meta.modes).map(([k,l])=>`<option value="${k}" ${s.mode===k?'selected':''}>${e(l)}</option>`).join('')}</select></label><button class="primary">Show</button></form>${placesHtml(r.items,s)}`
 }
 async function landing(s){
  const v=await everything(),A=-1000,B=2026,W=1000,L=236,x=y=>L+(W-L-10)*(Math.max(A,Math.min(B,y))-A)/(B-A),H=17
  let y=0;const rows=[];for(const [f,l] of Object.entries(meta.families)){const list=v.filter(i=>i.family===f);if(!list.length)continue;y+=9;rows.push(`<text class="f" x="0" y="${y+12}">${e(l)}</text>`);y+=H;for(const i of list){rows.push(`<g data-act="i-go" data-val="${e(i.id)}" tabindex="0" role="button" aria-label="${e(i.title+', '+life(i))}"><rect class="hit" x="0" y="${y}" width="${W}" height="${H}"/><text x="${L-9}" y="${y+12.5}" text-anchor="end">${e(i.title.length>36?i.title.slice(0,35)+'…':i.title)}</text><rect x="${x(i.t0??A)}" y="${y+4}" width="${Math.max(3,x(i.t1??B)-x(i.t0??A))}" height="${H-8}" rx="3" fill="${FAMILY[f]}" class="${i.t0==null?'soft':''}"><title>${e(i.title+' · '+life(i))}</title></rect></g>`);y+=H}}
  const h=meta.holds,studies=state().ws.studies.filter(k=>k.inst||/institution|power|authority|govern|corporation/i.test(k.name)&&!k.vault)
  return `<h1>Institutions and power</h1><p class="ec-stand">How people, offices, money, law and places are organized into something that can act, and how that changes.</p>
   <p class="lg-hint">${h.institutions} institutions, ${h.tenures} dated roles of ${h.people} people, ${h.ties} relations and ${h.areas} places. They were chosen to differ from each other. They are not a sample of all institutions, so counts across them describe this library only.</p>
   ${v.length?`<div class="in-scroll"><svg viewBox="0 0 ${W} ${y+22}" class="in-all" role="group" aria-label="Lifespans of ${v.length} institutions">${[-1000,-500,1,500,1000,1500,2000].map(k=>`<path class="g" d="M${x(k)} 0V${y}"/><text class="t" x="${x(k)}" y="${y+15}" text-anchor="middle">${e(yearText(k))}</text>`).join('')}${rows.join('')}</svg></div>`:empty('No institution has been recorded yet.')}
   ${studies.length?`<h3>Studies</h3><div class="ec-cards">${studies.map(k=>btn('study',`<b>${e(k.name)}</b><span>${e((k.description||'').slice(0,170))}</span>`,k.id,'ec-card')).join('')}</div>`:''}
   <h3>Six kinds of power, never added together</h3><dl class="in-dl">${Object.values(meta.dimensions).map(([l,t])=>`<dt>${e(l)}</dt><dd>${e(t)}</dd>`).join('')}</dl>`
 }
 const TOOL={compare:toolCompare,holders:toolHolders,moved:toolPeople,path:toolPath,world:toolWorld}
 // ---------------------------------------------------------------- drawing
 const bodyOf=(d,s)=>({dossier:overview,structure,people,powers,timeline,money,texts,evidence,network:(d,s)=>network(s),map:(d,s)=>placesHtml(s.places=d.places.filter(p=>on(p,s.year)),s,d)})[s.tab](d,s)
 function settle(root,s){
  openers.paint?.(root)
  for(const n of root.querySelectorAll('[data-in-chart]')){chart(n,s.d,s);resized.observe(n)}
  for(const n of root.querySelectorAll('[data-in-net]')){drawNet(n,s).catch(err=>n.innerHTML=empty(err.message));resized.observe(n)}
  for(const n of root.querySelectorAll('[data-in-map]'))inView.observe(n)
  for(const n of root.querySelectorAll('[data-in-moved]'))moved(n).catch(()=>{})
 }
 const front=(d,s)=>{const picked=S.compare.includes(d.id)
  return `<div class="in-head"><div><small class="lg-kind">${e(d.kind)} · ${e(meta.families[d.family])}</small><h1>${e(d.title)} ${d.native?`<span>${e(d.native)}</span>`:''}</h1></div><div class="row wrap">${act('choose',picked?'In comparison ✓':'Compare',d.id,'outline')}${state().study?act('pin','Add to Study',s.key,'outline'):''}</div></div>
   ${clock(d,s)}<div class="tabs bio-tabs in-tabs">${TABS.map(([k,l])=>act('tab',l,s.key+'|'+k,s.tab===k?'active':'')).join('')}</div>`}
 async function update(s,{keep=false,only=false}={}){
  const seq=s.seq=(s.seq||0)+1,node=stage(s.key);if(!node)return
  if(s.key==='space')history.replaceState(null,'',location.pathname+'#inst='+encodeURIComponent((s.tool?'~'+s.tool:s.id||'')+(s.year!=null?'@'+s.year:'')))
  await schema();drop(s.key)
  try{
   if(s.tool||!s.id){const html=await (s.tool?TOOL[s.tool](s):landing(s));if(s.seq===seq){node.innerHTML=html;settle(node,s);if(!keep)node.scrollTop=0}return}
   const d=s.d?.id===s.id?s.d:s.d=await get('inst-dossier?'+q({id:s.id}));if(s.seq!==seq)return
   s.id=d.id
   if(!only||!node.querySelector('.in-body'))node.innerHTML=front(d,s)+'<div class="in-body"></div>'
   const body=node.querySelector('.in-body');body.innerHTML=moment(d,s)+bodyOf(d,s);settle(body,s)
   const o=node.querySelector('.in-clock output');if(o)o.textContent=s.year==null?life(d):yearText(s.year)
   if(!keep)node.scrollTop=0
  }catch(err){if(s.seq===seq)node.innerHTML=empty(err.message)+act('home','Back to the start')}
 }
 // ---------------------------------------------------------------- the workspace
 async function directory(){
  const node=space?.querySelector('.in-dir');if(!node)return
  const ticket=S.ticket=Symbol(),r=await get('inst?'+q({q:S.q,family:S.family,region:S.region,...S.lens,limit:200}));if(ticket!==S.ticket)return
  const s=st('space')
  node.innerHTML=`<div class="in-fams">${Object.entries(meta.families).map(([k,l])=>act('family',`<i style="background:${FAMILY[k]}"></i>${e(l)}`,k,S.family===k?'lit':'')).join('')}</div>
   ${[...Object.entries(S.lens).map(([k,v])=>[k,meta.lenses[k][0]+' · '+v]),...(S.region?[['region','Place · '+(S.regionLabel||S.region)]]:[])].map(([k,l])=>`<div class="bio-follow">${e(l)} ${act('unlens','×',k,'textlink','Remove filter')}</div>`).join('')}
   <details class="bio-facet"><summary>Characteristics</summary>${Object.entries(r.facets).map(([k,v])=>`<div class="in-lens"><small>${e(meta.lenses[k][0])}</small>${Object.entries(v).map(([x,n])=>act('lens',`${e(x)} <b>${n}</b>`,k+'|'+x,'chip'+(S.lens[k]===x?' on':''),meta.lenses[k][1][x])).join('')}</div>`).join('')}</details>
   <small class="bio-count">${r.total} institution${r.total===1?'':'s'}</small>
   ${r.items.map(i=>`<button type="button" data-act="i-go" data-val="${e(i.id)}" class="in-row ${s?.id===i.id&&!s.tool?'on':''}" style="--c:${FAMILY[i.family]}"><b>${e(i.title)}</b><small>${e([i.kind,life(i)].join(' · '))}</small>${i.why?`<small>${e(i.why)}</small>`:''}</button>`).join('')||empty('Nothing matches. Remove a filter or try another word.')}`
 }
 const isOpen=()=>!!space&&!space.hidden,others='#bio-space,#carto-space,#lang-space,#econ-space,#atlas-space'
 function close(){if(!space)return;space.hidden=true;drop('space');document.body.classList.remove('lang-open');if(location.hash.startsWith('#inst='))history.replaceState(null,'',location.pathname)}
 function mount(){
  if(space)return
  space=document.createElement('section');space.id='inst-space';space.hidden=true;space.setAttribute('aria-label','Institutions and Power workspace');document.body.append(space)
  space.addEventListener('input',ev=>{if(ev.target.id==='inst-q'){clearTimeout(S.timer);S.timer=setTimeout(()=>{S.q=ev.target.value.trim();directory().catch(x=>notify(x.message,true))},170)}})
  document.addEventListener('keydown',ev=>{if(ev.key!=='Escape'||ev.defaultPrevented||!isOpen()||dialog.open)return
   if([...document.querySelectorAll(others)].some(x=>!x.hidden&&+x.style.zIndex>+space.style.zIndex))return
   ev.preventDefault();close()})
 }
 async function open(o={}){
  mount();if(dialog.open)dialog.close();await schema()
  const s=st('space')||{key:'space',id:'',year:null,tab:'dossier'}
  if(o.region!==undefined){S.region=o.region;S.regionLabel=o.regionLabel||'';delete o.region;delete o.regionLabel}
  if(o.id!==undefined&&o.id!==s.id)Object.assign(s,{part:'',pick:'',more:false,d:null,...(o.tab?{}:{tab:'dossier'}),...(o.year===undefined?{year:null}:{})})
  Object.assign(s,{tool:''},o);local.set('space',s)
  const back=[...document.querySelectorAll(others)].filter(x=>!x.hidden).length
  space.hidden=false;document.body.classList.add('lang-open');space.style.zIndex=Math.max(30,...[...document.querySelectorAll(others)].map(x=>+x.style.zIndex||0))+1
  const v=state()
  space.innerHTML=`<header class="bio-bar"><div><b>Institutions</b><span>Anatomy of power</span></div><label class="search">${icon('search',18)}<input id="inst-q" type="search" autocomplete="off" value="${e(S.q)}" placeholder="An institution, an office, a word" aria-label="Search institutions"></label>
   ${[['home','All'],['tool','Compare','compare'],['tool','Who held office','holders'],['tool','Careers','moved'],['tool','Links','path'],['tool','Map','world']].map(([a,l,x=''])=>act(a,l,x,'textlink in-toolbtn')).join('')}<div class="spacer"></div>${act('close',back?'← Back':v.view==='board'&&v.study?'← Back to '+e(v.study.name):'Close','','primary')}</header><div class="in-cols"><nav class="in-dir" aria-label="Institutions"></nav><main class="in-pane ec-w lg-w" data-in-stage="space" aria-live="polite"><div class="bio-wait">Reading…</div></main></div>`
  await Promise.all([directory(),update(s)])
 }
 async function go(key,extra={}){
  const s=st('space')
  if(!isOpen())return open({id:key,...extra})
  if(s.id!==key||s.tool)trail.push({id:s.id,year:s.year,tab:s.tab,tool:s.tool})
  Object.assign(s,{id:key,tool:'',part:'',pick:'',more:false,year:null,tab:s.tool?'dossier':s.tab||'dossier'},extra)
  space.querySelectorAll('.in-row').forEach(b=>b.classList.toggle('on',b.dataset.val===key))
  return update(s)
 }
 const parse=v=>{const [id,y]=decodeURIComponent(v).split('@'),year=y&&YEAR.test(y)?+y:null;return id.startsWith('~')&&TOOL[id.slice(1)]?{tool:id.slice(1),year}:{id:/^[\w:|.\-]{0,120}$/.test(id)?id:'',year}}
 addEventListener('hashchange',()=>{if(location.hash.startsWith('#inst='))open(parse(location.hash.slice(6)))})
 // ---------------------------------------------------------------- inside a Study
 function mine(w){let s=local.get(w.id);const mark=[w.view,w.inst,w.year,w.part,w.kinds,w.depth,w.people].join('~');if(!s||s.mark!==mark)local.set(w.id,s={key:w.id,mark,id:(w.inst||'').split(',')[0],ids:(w.inst||'').split(',').filter(Boolean),year:w.year?+w.year:null,tab:VIEWS.some(v=>v[0]===w.view)?w.view:'dossier',part:w.part||'',groups:w.kinds||'',depth:+(w.depth||1),folk:w.people==='1'});return s}
 const widget=w=>`<div class="bio-w lg-w ec-w in-w" data-in="${e(w.id)}"><div class="bio-wait">Loading…</div></div>`
 async function paint(node,w){
  const s=mine(w);await schema();drop(s.key)
  try{
   let html
   if(w.view==='compare')html=comparison(await get('inst-compare?'+q({ids:s.ids.join(','),year:s.year})))
   else if(w.view==='holders'){const r=await get('inst-holders?'+q({year:s.year,id:s.id}));html=`<div class="in-holders">${r.items.map(t=>person(t,s.id?'':`<small>${e(t.institution_title)}</small>`)).join('')||empty('No holder is recorded for this year.')}</div><p class="lg-hint">${e(r.caution)}</p>`}
   else if(w.view==='people'){const r=await get('inst-people?'+q({id:s.id}));html=(movers(r)||empty('Nobody recorded here served elsewhere.'))+`<p class="lg-hint">${e(r.caution)}</p>`}
   else if(w.view==='map'&&s.ids.length>1){s.places=(await get('inst-places?'+q({id:s.ids.join(','),year:s.year}))).items;html=placesHtml(s.places,s)}
   else{const d=s.d=await get('inst-dossier?'+q({id:s.id}));html=`<div class="row in-mini">${act('open',e(d.title),d.id+(s.year!=null?'@'+s.year:''),'bio-title')}<small>${e(d.kind)}</small></div>${['structure','timeline','powers','map','dossier'].includes(s.tab)?clock(d,s):''}<div class="in-body">${moment(d,s)}${bodyOf(d,s)}</div>`}
   node.innerHTML=`<div data-in-stage="${e(s.key)}">${w.note?`<p>${e(w.note)}</p>`:''}${html}</div>`;settle(node,s)
  }catch(err){node.innerHTML=empty(err.message)+btn('editwidget','Edit this widget',w.id,'textlink')}
 }
 function hydrate(root=document){
  for(const [k,x] of [...live])if(!x.node.isConnected){x.map.destroy();live.delete(k)}
  const eye=new IntersectionObserver((v,o)=>{for(const x of v)if(x.isIntersecting){o.unobserve(x.target);const w=find(x.target.dataset.in);if(w)paint(x.target,w)}},{rootMargin:'400px'})
  for(const n of root.querySelectorAll('[data-in]'))if(find(n.dataset.in))eye.observe(n)
 }
 const editor=w=>w.type!=='institution'?'':select('Show','view',VIEWS,w.view||'dossier',null)+field('Institution, or two to four with commas','inst',w.inst||'')+field('Year, or empty for all periods','year',w.year||'')+field('Office to open first','part',w.part||'')+select('Relations of one kind','kinds',Object.entries(meta?.tie_groups||{}),w.kinds||'','Every kind')+select('Steps','depth',[['1','Direct'],['2','Two steps']],w.depth||'1',null)+field('Note','note',w.note||'')
 async function pin(v){
  const st0=state();if(!st0.study)return
  const [key,what]=v.split('|'),s=st(key),w=what==='compare'?{type:'institution',view:'compare',inst:(s.ids||S.compare).join(','),title:'Side by side',size:3,density:'expanded'}:{type:'institution',view:VIEWS.some(x=>x[0]===s.tab)&&s.tab!=='people'?s.tab:'dossier',inst:s.id,title:s.d.title.slice(0,80),size:2,density:'expanded',...(s.tab==='network'?{kinds:s.groups||'',depth:String(s.depth||1),people:s.folk?'1':''}:{}),...(s.part?{part:s.part}:{})}
  if(s.year!=null)w.year=String(s.year)
  await save({...st0.study,widgets:[...st0.study.widgets,w]});notify('Added to '+st0.study.name)
 }
 // ---------------------------------------------------------------- the way in from other instruments
 openers.institution=(x,name='')=>{
  if(!x||(Array.isArray(x)&&!x.length))return ''
  const li=(id,t,sub)=>`<li>${act('open',e(t),id,'bio-ref')} <small>${e(sub)}</small></li>`,wrap=(t,h)=>`<section class="in-opener"><h3>${t}</h3>${h}</section>`
  if(Array.isArray(x))return wrap('Institutions here',`<ul class="ct-names">${x.map(i=>li(i.id,i.title,i.modes?i.modes.map(m=>m[1].toLowerCase()).join(', '):[i.kind,i.t0!=null&&life(i)].filter(Boolean).join(' · '))).join('')}</ul>`)
  if(x.kind==='institution'||x.id&&x.standfirst)return wrap('Institutions and power',`<p>${e(x.standfirst)}</p>${act('open',icon('layout',14)+' Offices, powers, places and changes',x.id,'outline')}`)
  if(x.kind==='mentioned')return wrap('In institutional dossiers',`<ul class="ct-names">${x.ties.map(t=>`<li>${e(t.label)} ${t.key?act('open',e(t.name),t.key,'bio-ref'):e(t.name)}</li>`).join('')}</ul>`)
  return wrap('Offices and roles',`<ul class="ct-names">${x.tenures.map(t=>li(t.institution+(t.t0!=null?'@'+t.t0:''),t.institution_title,[t.title||t.part_title||meta?.roles[t.role]||t.role,t.chosen&&t.chosen!=='unknown'?t.chosen:'',span(t.t0,t.t1),t.basis].filter(Boolean).join(' · '))).join('')}</ul>${x.beside.length?`<details class="bio-src"><summary>${x.beside.length} recorded in the same institutions at the same time</summary><ul class="ct-names">${x.beside.map(b=>`<li>${btn('b-open',e(b.name),b.person,'bio-ref')} <small>${e([b.title||b.part_title,b.institution_title,span(b.t0,b.t1)].filter(Boolean).join(' · '))}</small></li>`).join('')}</ul><small>Overlap in time is not evidence of cooperation or agreement.</small></details>`:''}`)
 }
 // ---------------------------------------------------------------- events
 document.addEventListener('input',ev=>{const k=ev.target.dataset?.inYear;if(!k)return;const s=st(k);s.year=+ev.target.value;ev.target.classList.remove('idle');const n=stage(k),any=n.querySelector('[data-in-any]');if(any)any.checked=false;n.querySelector('output').textContent=yearText(s.year);clearTimeout(s.yt);s.yt=setTimeout(()=>redraw(s),70)})
 const redraw=s=>{if(s.key==='space')return update(s,{keep:true,only:true})
  const n=stage(s.key),b=n?.querySelector('.in-body');if(!b)return;drop(s.key);b.innerHTML=moment(s.d,s)+bodyOf(s.d,s);settle(b,s);const o=n.querySelector('.in-clock output');if(o)o.textContent=s.year==null?life(s.d):yearText(s.year)}
 document.addEventListener('change',ev=>{const t=ev.target,k=t.dataset?.inAny||t.dataset?.inFolk||t.dataset?.inOut;if(!k)return;const s=st(k)
  if(t.dataset.inAny){s.year=t.checked?null:+stage(k).querySelector('[data-in-year]').value;stage(k).querySelector('[data-in-year]').classList.toggle('idle',t.checked)}else if(t.dataset.inFolk)s.folk=t.checked;else s.outside=t.checked
  redraw(s)})
 document.addEventListener('submit',ev=>{const f=ev.target;if(!f.matches?.('[data-in-form]'))return;ev.preventDefault();ev.stopPropagation()
  const s=stateOf(f),d=Object.fromEntries(new FormData(f)),y=(d.year||'').trim();if(y&&!YEAR.test(y))return notify('Write a year as a number, such as 1694 or -44.',true)
  if('year' in d)s.year=y?+y:null
  if(f.dataset.inForm==='compare'){S.compare=[...new Set([d.i0,d.i1,d.i2,d.i3].filter(Boolean))];s.ids=null;if(S.compare.length<2)return notify('Choose at least two.',true)}
  if(f.dataset.inForm==='holders')s.span=Math.min(100,Math.max(0,+d.span||0))
  if(f.dataset.inForm==='path')Object.assign(s,{a:d.a,b:d.b})
  if(f.dataset.inForm==='world')s.mode=d.mode
  update(s,{keep:true})},true)
 document.addEventListener('keydown',ev=>{if(['Enter',' '].includes(ev.key)&&ev.target.matches?.('g[data-act="i-go"]')){ev.preventDefault();ev.target.dispatchEvent(new MouseEvent('click',{bubbles:true}))}})
 async function handle(a,v,b){
  const [key,x='',y='']=v.split('|'),s=st(key)
  switch(a){
   case 'i-open':return open(v?parse(v):{})
   case 'i-close':return close()
   case 'i-home':S.q='';S.family='';S.lens={};S.region='';return open({id:'',year:null})
   case 'i-go':return go(v)
   case 'i-tool':return open({tool:v,year:null})
   case 'i-tab':if(s.key!=='space')return open({id:s.id,tab:x,year:s.year});s.tab=x;stage(key).querySelectorAll('.in-tabs button').forEach(n=>n.classList.toggle('active',n.dataset.val===v));return update(s,{only:true,keep:true})
   case 'i-year':s.year=+x;{const r=stage(key).querySelector('[data-in-year]'),n=stage(key).querySelector('[data-in-any]');if(r){r.value=x;r.classList.remove('idle')}if(n)n.checked=false}return redraw(s)
   case 'i-part':s.part=x;if(y)s.year=+y;if(s.tab!=='structure'){s.tab='structure';if(s.key!=='space')return open({id:s.id,tab:'structure',part:x,year:s.year});stage(key).querySelectorAll('.in-tabs button').forEach(n=>n.classList.toggle('active',n.dataset.val===key+'|structure'))}return redraw(s)
   case 'i-more':s.more=true;return redraw(s)
   case 'i-kinds':s.groups=x;s.pick='';return redraw(s)
   case 'i-depth':s.depth=+x;s.pick='';return redraw(s)
   case 'i-pick':s.pick=s.pick===x?'':x;return drawNet(stage(key).querySelector('[data-in-net]'),s)
   case 'i-centre':{const n=all?.find(i=>i.entity===x)||(await everything()).find(i=>i.entity===x);if(n)return go(n.id,{tab:'network'});return btnBio(x)}
   case 'i-family':S.family=S.family===v?'':v;return directory()
   case 'i-lens':S.lens={...S.lens,[key]:x};if(S.lens[key]!==x||b.classList.contains('on'))delete S.lens[key];return isOpen()?directory():open({id:''})
   case 'i-unlens':if(v==='region')S.region='';else delete S.lens[v];return directory()
   case 'i-choose':S.compare=S.compare.includes(v)?S.compare.filter(k=>k!==v):[...S.compare,v].slice(-4);if(S.compare.length>1){const t=st('space');t.ids=null;return open({tool:'compare',year:null})}b.textContent=S.compare.includes(v)?'In comparison ✓':'Compare';return notify('Choose another institution to compare it with.')
   case 'i-region':return open({tool:'world',region:key,regionLabel:x,year:null})
   case 'i-pin':return pin(v)
  }
 }
 const btnBio=id=>state().openBio(id)
 function theme(){for(const [k,x] of [...live]){const n=x.node;drop(k);drawMap(n)}}
 return {widget,hydrate,editor,open,close,isOpen,parse,theme,act:handle,prepare:schema,forget:()=>{all=null;meta=null},probe:()=>[...live].map(([k,x])=>({key:k,places:x.map.map.querySourceFeatures('in').length}))}
}
