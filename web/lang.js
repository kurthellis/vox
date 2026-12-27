// Language and Culture. One implementation serves the Study widget, the full workspace and the panels that other
// instruments open. Every number and reading comes from stored records (lang-*). Nothing is generated on screen.
import {bus,reader,openers} from './instruments.js'
const TABS=[['read','Read'],['lexicon','Lexicon'],['compare','Compare voices'],['numbers','Numbers'],['texts','Text collections']]
const KINDS={essay:'Essay',briefing:'Regional briefing',finding:'Finding'}
// A country keeps one colour in every chart, whatever else is shown.
const SLOT={'United Kingdom':1,'South Korea':2,Japan:3,Brazil:4,Spain:5,China:6,Taiwan:2,Mexico:7}
const ORDER={time:'first in time',top:'most supported',threads:'across threads',spread:'evenly spread over time'}
const RTL=['ar','he','fa','ur']
export function language({ready,state,api,btn,icon,e,link,date,modal,form,field,select,notify,empty,queryString,save,go,dialog}){
 const get=reader(api),q=obj=>String(queryString(obj))
 let space=null
 const S={tab:'read',item:null,scope:{},lang:'',theme:'',words:'',cols:null,look:'themes',english:true,token:0,back:[]}
 const local=new Map(),charts=new Map(),forms=new Map()
 let serial=0
 const act=(a,title,v='',cls='textlink',tip='')=>btn('l-'+a,title,v,cls,tip)
 const num=(v,d=1)=>v==null?'–':Math.abs(v)>=1000?Math.round(v).toLocaleString('en'):String(+(+v).toFixed(Math.abs(v)<10?Math.max(d,1):d))
 const pct=v=>v==null?'–':v>0&&v<.01?'<1%':Math.round(v*100)+'%'
 const orig=(text,lang,cls='')=>`<span class="lg-o ${cls}" lang="${e(lang==='yue'?'zh-HK':lang)}" ${RTL.includes(lang)?'dir="rtl"':''}>${e(text)}</span>`
 const keep=v=>{const k='v'+ ++serial;forms.set(k,v);if(forms.size>4000)forms.delete(forms.keys().next().value);return k}
 const clean=o=>Object.fromEntries(Object.entries(o).filter(([k,v])=>v&&!k.endsWith('Label')))
 const places=list=>list.map(p=>act('place',e(p.name),p.id+'|'+p.name,'chip','Show the language research for this place')).join('')+(list.length===1?act('map','See on the map',list[0].id):'')
 const scopeNote=s=>s.note?`<p class="lg-note">${e(s.note)}</p>`:''
 // ---------------------------------------------------------------- figures
 const colour=(label,i,n)=>SLOT[label]&&n>1?SLOT[label]:i%7+1
 function figure(d,opts={}){
  const key='c'+ ++serial
  charts.set(key,{d,focus:opts.focus||''});if(charts.size>120)charts.delete(charts.keys().next().value)
  const counted=d.series.some(s=>s.points.some(p=>p.d&&p.n!=null))
  const src=Object.values(d.evidence||{})
  return `<figure class="lg-fig" data-chart="${key}"><figcaption>${opts.plain?`<b>${e(d.title)}</b>`:act('measure',e(d.title),d.id,'lg-figt')}<small>${e(d.unit)}</small></figcaption>
   ${d.series.length>1?`<div class="lg-legend">${d.series.map((s,i)=>`<button type="button" data-act="l-focus" data-val="${key}|${e(s.label)}" aria-pressed="false"><i class="s${colour(s.label,i,d.series.length)}"></i>${e(s.label)}</button>`).join('')}</div>`:''}
   <div class="lg-plot"></div>${d.says?`<p class="lg-says">${e(d.says)}</p>`:''}
   <details class="lg-more"><summary>Definition, limits and table</summary><p><b>What it is.</b> ${e(d.definition)}</p>${d.method?`<p><b>How it was counted.</b> ${e(d.method)}</p>`:''}<p><b>Limits.</b> ${e(d.caveat||'')}</p>
   ${counted?'<p>Bars and thin lines show a 95% interval for chance variation. They say nothing about who chose to write.</p>':''}
   <p>${src.map(v=>link(v.url,v.publisher+' · '+v.title)+` <small>published ${e(v.published||'date unknown')} · read ${e(v.accessed)}</small>`).join('<br>')}</p>${table(d)}</details></figure>`
 }
 function table(d){
  const ts=[...new Set(d.series.flatMap(s=>s.points.map(p=>p.t)))]
  const years=ts.every(isYear)
  if(years)ts.sort((a,b)=>a-b)
  return `<div class="bio-scroll"><table class="lg-table"><thead><tr><th></th>${d.series.map(s=>`<th>${e(s.label)}</th>`).join('')}</tr></thead><tbody>${ts.map(t=>`<tr><th>${e(years?(d.axis==='offset'?offsetLabel:yearLabel)(t):t)}</th>${d.series.map(s=>{
   const p=s.points.find(x=>x.t===t)
   return `<td>${p?num(p.v,2)+(p.n!=null&&p.d?` <small>${p.n.toLocaleString('en')} of ${p.d.toLocaleString('en')}</small>`:'')+(p.lo!=null?` <small>${num(p.lo,2)}–${num(p.hi,2)}</small>`:'')+(p.basis||p.by?` <small>${e([p.basis,p.by].filter(Boolean).join(' · '))}</small>`:''):''}</td>`}).join('')}</tr>`).join('')}</tbody></table></div>`
 }
 // A year may be before the common era (-150) or have fewer than four digits (742).
 const isYear=t=>/^-?\d{1,4}$/.test(t),yearLabel=t=>+t<0?-t+' BCE':String(+t)
 // Years counted from each country's own starting point are not dates.
 const offsetLabel=t=>(+t>0?'+':'')+t
 const nice=max=>{const p=10**Math.floor(Math.log10(max||1)),m=(max||1)/p;return (m<=1?1:m<=2?2:m<=2.5?2.5:m<=5?5:10)*p}
 const tick=v=>v>=10000?+(v/1000).toFixed(1)+'K':v>=1000?v.toLocaleString('en'):String(+v.toFixed(2))
 function draw(node){
  const c=charts.get(node.dataset.chart),plot=node.querySelector('.lg-plot')
  if(!c||!plot)return
  const {d,focus}=c,w=Math.max(260,plot.clientWidth||520),many=d.series.length
  const cls=(s,i)=>`s${colour(s.label,i,many)}${focus&&focus!==s.label&&d.series.some(x=>x.label===focus)?' dim':''}`
  for(const b of node.querySelectorAll('.lg-legend button'))b.setAttribute('aria-pressed',String(b.dataset.val.endsWith('|'+focus)&&!!focus))
  const all=d.series.flatMap(s=>s.points),ts=[...new Set(all.map(p=>p.t))],years=ts.every(isYear)
  if(years)ts.sort((a,b)=>a-b)
  const yearLabel=d.axis==='offset'?offsetLabel:t=>+t<0?-t+' BCE':String(+t)
  if(d.form==='bars'){
   const top=Math.max(...all.map(p=>p.hi??p.v)),label=Math.min(190,w*.36),bar=many>1?11:16,gap=many>1?16:12,room=w-label-Math.max(58,16+6.4*Math.max(...all.map(p=>num(p.v).length)))
   let y=4,out=''
   for(const t of ts){
    const inside=d.series.map((s,i)=>[s,i,s.points.find(p=>p.t===t)]).filter(x=>x[2])
    out+=`<text class="lg-cat" x="${label-9}" y="${y+inside.length*(bar+2)/2+3}" text-anchor="end">${e(t.length*6.2>label-9?t.slice(0,Math.floor((label-9)/6.4)-1)+'…':t)}</text>`
    for(const [s,i,p] of inside){
     const len=Math.max(2,room*p.v/top)
     out+=`<g class="lg-hit" data-tip="${e(JSON.stringify([t,[[s.label,tipValue(p),colour(s.label,i,many)]]]))}"><rect x="${label}" y="${y-1}" width="${room+50}" height="${bar+2}" fill="transparent"/>
      <path class="${cls(s,i)} f" d="M${label} ${y}h${Math.max(0,len-4)}q4 0 4 4v${bar-8}q0 4 -4 4h-${Math.max(0,len-4)}z"/>${p.hi!=null?`<path class="lg-ci" d="M${label+room*p.lo/top} ${y+bar/2}H${label+room*p.hi/top}"/>`:''}
      <text x="${label+Math.max(len,room*(p.hi||0)/top)+6}" y="${y+bar-(bar>12?3.5:1.5)}">${num(p.v)}</text></g>`
     y+=bar+2
    }
    y+=gap
   }
   plot.innerHTML=`<svg width="${w}" height="${y}" role="img" aria-label="${e(d.title+', '+d.unit)}">${out}</svg>`
   return
  }
  const h=Math.min(270,Math.max(180,w*.42)),L=42,R=14,T=10,B=24
  const high=Math.max(...all.map(p=>p.hi??p.v)),low=Math.min(...all.map(p=>p.lo??p.v)),zero=low>=0&&(low<high*.45||all.some(p=>p.d))
  const top=nice(high),step=nice((top-(zero?0:low))/5),y1=Math.ceil(high/step)*step,y0=zero?0:Math.floor(low/step)*step
  // A logarithmic scale is used only when the figure asks for it and every value is above zero.
  const log=d.scale==='log'&&low>0,l0=log&&Math.floor(Math.log10(low)),l1=log&&Math.ceil(Math.log10(high))
  const x=t=>years?L+(w-L-R)*(+t-+ts[0])/Math.max(1,+ts.at(-1)-+ts[0]):L+(w-L-R)*(ts.length>1?ts.indexOf(t)/(ts.length-1):.5),y=v=>log?T+(h-T-B)*(1-(Math.log10(v)-l0)/(l1-l0||1)):T+(h-T-B)*(1-(v-y0)/(y1-y0||1))
  let out=''
  if(log)for(let k=l0;k<=l1;k++)for(const m of l1-l0>3?[1]:[1,2,5]){const v=m*10**k;if(v<=10**l1)out+=`<path class="lg-grid" d="M${L} ${y(v)}H${w-R}"/><text x="${L-7}" y="${y(v)+4}" text-anchor="end">${tick(v)}</text>`}
  if(!log)for(let v=y0;v<=y1+step/9;v+=step)out+=`<path class="lg-grid${Math.abs(v)<1e-9?' zero':''}" d="M${L} ${y(v)}H${w-R}"/><text x="${L-7}" y="${y(v)+4}" text-anchor="end">${tick(v)}</text>`
  if(years)for(const k of d.marks||[])if(+k.t>=+ts[0]&&+k.t<=+ts.at(-1))out+=`<path class="lg-mark" d="M${x(k.t)} ${T}V${h-B}"/><text class="lg-marktext" x="${x(k.t)+(x(k.t)>w*.72?-4:4)}" y="${T+9}" text-anchor="${x(k.t)>w*.72?'end':'start'}">${e(k.label)}</text>`
  // Years far apart are labelled at round dates. Labels taken from the data would crowd where the data are dense.
  const reach=years?+ts.at(-1)-+ts[0]:0,round=years&&ts.length>16&&reach>=60?[10,20,25,50,100,200,250,500].find(k=>reach/k<=Math.max(2,(w-L)/70))||1000:0
  if(round)for(let k=Math.ceil(+ts[0]/round)*round;k<=+ts.at(-1);k+=round)out+=`<text x="${Math.min(w-R-2,x(k))}" y="${h-6}" text-anchor="${x(k)>w-R-16?'end':'middle'}">${e(yearLabel(k))}</text>`
  const every=Math.ceil(ts.length/Math.max(2,Math.floor((w-L)/(years?52:92))))
  if(!round)ts.forEach((t,i)=>{if((ts.length-1-i)%every===0)out+=`<text x="${Math.min(w-R-2,x(t))}" y="${h-6}" text-anchor="${i===ts.length-1?'end':i?'middle':'start'}">${e(years?yearLabel(t):t)}</text>`})
  const order=d.series.map((s,i)=>[s,i]).sort((a,b)=>(a[0].label===focus)-(b[0].label===focus))
  for(const [s,i] of order){
   const p=s.points,dots=ts.length<=16
   const ranged=p.filter(k=>k.hi!=null)
   // A run of ranges is a band. A few separate ranges are whiskers.
   if(ranged.length>1&&(d.ranges==='band'||!dots))out+=`<path class="lg-band ${cls(s,i)}" d="M${ranged.map(k=>x(k.t).toFixed(1)+' '+y(k.hi).toFixed(1)).join('L')}L${ranged.slice().reverse().map(k=>x(k.t).toFixed(1)+' '+y(k.lo).toFixed(1)).join('L')}Z"/>`
   else if(ranged.length&&dots)out+=ranged.map(k=>`<path class="lg-ci ${cls(s,i)}" d="M${x(k.t)} ${y(k.lo)}V${y(k.hi)}"/>`).join('')
   // A line stops where the dates stop: a gap much wider than the usual step is left open.
   const gaps=years?p.slice(1).map((k,j)=>+k.t-+p[j].t).sort((a,b)=>a-b):[],usual=gaps[gaps.length>>1]||1,far=usual*(usual===1?1:2.5)
   if(d.join!=='none')out+=`<path class="lg-line ${cls(s,i)}" d="${p.map((k,j)=>(j&&!(years&&+k.t-+p[j-1].t>far&&p.length>8)?'L':'M')+x(k.t).toFixed(1)+' '+y(k.v).toFixed(1)).join('')}"/>`
   // A lone observation in a long series would leave no line, so it gets its own mark.
   if(!dots&&years&&d.join!=='none')p.forEach((k,j)=>{if((!j||+k.t-+p[j-1].t>far)&&(j===p.length-1||+p[j+1].t-+k.t>far)&&j<p.length-1)out+=`<circle class="${cls(s,i)} f" cx="${x(k.t)}" cy="${y(k.v)}" r="2.5"/>`})
   for(const k of dots||d.join==='none'?p:[p.at(-1)])out+=`<circle class="${cls(s,i)} ${['estimate','claim'].includes(k.basis)?'hollow':'f'}" cx="${x(k.t)}" cy="${y(k.v)}" r="4"/>`
  }
  const wide=(w-L-R)/Math.max(1,ts.length)
  for(const t of ts)out+=`<rect class="lg-hit" x="${x(t)-wide/2}" y="${T}" width="${wide}" height="${h-T-B}" fill="transparent" data-x="${x(t)}" data-tip="${e(JSON.stringify([years?yearLabel(t):t,d.series.map((s,i)=>[s,i,s.points.find(p=>p.t===t)]).filter(k=>k[2]).sort((a,b)=>b[2].v-a[2].v).map(([s,i,p])=>[s.label,tipValue(p),colour(s.label,i,many)])]))}"/>`
  plot.innerHTML=`<svg width="${w}" height="${h}" role="img" aria-label="${e(d.title+', '+d.unit)}">${out}<path class="lg-cross" d=""/></svg>`
 }
 const tipValue=p=>num(p.v,1)+(p.lo!=null&&p.n==null?` (${num(p.lo,1)}–${num(p.hi,1)})`:'')+(p.by?' · '+p.by:p.basis?' · '+p.basis:'')+(p.n!=null&&p.d?` · ${p.n.toLocaleString('en')} of ${p.d.toLocaleString('en')}`:p.d?` · ${p.d.toLocaleString('en')} texts`:'')
 const tip=document.createElement('div');tip.id='lang-tip';tip.hidden=true
 document.addEventListener('pointermove',ev=>{
  const t=ev.target.closest?.('.lg-hit[data-tip]')
  if(!t){if(!tip.hidden){tip.hidden=true;document.querySelectorAll('.lg-cross').forEach(p=>p.setAttribute('d',''))}return}
  const [name,rows]=JSON.parse(t.dataset.tip)
  tip.innerHTML=`<b>${e(name)}</b>${rows.map(r=>`<span><i class="s${r[2]}"></i>${e(r[0])} <strong>${e(r[1])}</strong></span>`).join('')}`
  const host=t.closest('dialog')||document.body
  if(tip.parentNode!==host)host.append(tip)
  tip.hidden=false
  tip.style.left=Math.min(innerWidth-tip.offsetWidth-10,ev.clientX+14)+'px';tip.style.top=Math.max(8,ev.clientY-tip.offsetHeight-12)+'px'
  if(t.dataset.x)t.parentNode.querySelector('.lg-cross').setAttribute('d',`M${t.dataset.x} 10V${t.parentNode.clientHeight-24}`)
 })
 const seen=new ResizeObserver(list=>{for(const x of list){const f=x.target.closest('.lg-fig');if(f&&Math.abs((x.target._w||0)-x.contentRect.width)>8){x.target._w=x.contentRect.width;draw(f)}}})
 function paint(root){openers.embed?.(root);for(const f of root.querySelectorAll('.lg-fig[data-chart]'))if(!f._on){f._on=true;const p=f.querySelector('.lg-plot');p._w=p.clientWidth;draw(f);seen.observe(p)}}
 openers.figure=figure;openers.paint=paint
 // ---------------------------------------------------------------- written work
 // Links become openers. A paragraph holding only one link becomes the figure or the entry itself.
 function inline(text,d){
  const notes=Object.keys(d.evidence||{})
  return e(text).replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>').replace(/\*([^*]+)\*/g,'<em>$1</em>')
   .replace(/\[\[(lex|m|bio|case|essay|study|plate|journey|fact|cmp|thread|atlas|inst):([^\]|]+)(?:\|([^\]]+))?\]\]/g,(m,kind,ref,label)=>{
    const held=d.names?.[kind+':'+ref]
    if(kind==='plate')return btn('j-plate',label||e(held?.title||ref),ref,'lg-ref')
    if(kind==='journey')return label||e(held||ref)
    if(kind==='lex')return `<button type="button" class="lg-term" data-act="l-lexeme" data-val="${e(ref)}" title="${e(held?.gloss||'')}"><span lang="${e(held?.lang||'')}">${label||e(held?.term||ref)}</span></button>`
    return btn({m:'l-measure',bio:'l-bio',case:'l-case',essay:'l-essay',study:'study',fact:'e-fact',cmp:'e-compare',thread:'e-opent',atlas:'h-open',inst:'i-open'}[kind],label||e(held||ref),ref,'lg-ref')})
   .replace(/\[\^([\w.-]+)\]/g,(m,ref)=>`<sup><button type="button" data-act="l-cite" data-val="${e(ref)}" title="${e(d.evidence[ref]?.publisher+' · '+d.evidence[ref]?.title)}">${notes.indexOf(ref)+1}</button></sup>`)
 }
 async function prose(d){
  const blocks=d.body.split(/\n\s*\n/)
  const out=await Promise.all(blocks.map(async b=>{
   b=b.trim()
   let m=b.match(/^\[\[m:([^\]|]+)\]\]$/)
   if(m)return figure(await get('lang-measure?'+q({id:m[1]})))
   m=b.match(/^\[\[lex:([^\]|]+)\]\]$/)
   if(m){const x=await get('lang-lexeme?'+q({id:m[1]}));return `<div class="lg-show">${act('lexeme',orig(x.term,x.lang,'big'),x.id,'')}<div><em>${e(x.reading||'')}</em><b>${e(x.gloss)}</b>${x.literal?`<small>literally “${e(x.literal)}”</small>`:''}</div></div>`}
   m=b.match(/^\[\[plate:([^\]|]+)\]\]$/)
   if(m){const x=d.names?.['plate:'+m[1]];return x?btn('j-plate',`<img loading="lazy" decoding="async" src="/plate/${e(x.id)}" alt="${e(x.title)}"><span><b>${e(x.title)}</b> · ${e([x.creator,x.made].filter(Boolean).join(', '))}${['later representation','modern reconstruction','modern photograph'].includes(x.nature)?` · <em>${e(x.nature)}</em>`:''} · ${e(x.licence)}</span>`,x.id,'lg-plate','Open this plate'):''}
   m=b.match(/^\[\[(cmp|thread):([^\]|]+)\]\]$/)
   if(m)return `<div class="lg-fig ec-w" data-econ-embed="${m[1]}|${e(m[2])}"><div class="bio-wait">Loading…</div></div>`
   if(b.startsWith('## '))return `<h3>${inline(b.slice(3),d)}</h3>`
   m=b.match(/^> \{(\w+)(?: ([\w-]+):([\w-]+))?\} ([^|]+?)(?: \| ([\s\S]+?))?(?: \|\| ([\s\S]+))?$/)
   if(m)return `<blockquote class="lg-voice">${orig(m[4],m[1])}${m[5]?`<span>${inline(m[5],d)}</span>`:''}<footer>${m[6]?inline(m[6],d)+' · ':''}${m[2]?act('piece','original text',m[2]+'|'+m[3]):''}</footer></blockquote>`
   if(b.startsWith('- '))return '<ul>'+b.split('\n').map(x=>'<li>'+inline(x.replace(/^- /,''),d)+'</li>').join('')+'</ul>'
   return '<p>'+inline(b,d)+'</p>'}))
  return out.join('')
 }
 const notesOf=d=>{const v=Object.entries(d.evidence||{});return v.length?`<details class="lg-notes"><summary>${v.length} source${v.length>1?'s':''}</summary><ol>${v.map(([k,x])=>`<li data-note="${e(k)}">${x.url?link(x.url,x.title):e(x.title)} <small>${e([x.publisher,x.kind,x.language,x.published&&'published '+x.published,x.accessed&&'read '+x.accessed].filter(Boolean).join(' · '))}</small></li>`).join('')}</ol></details>`:''}
 async function essayHtml(d,{short=false}={}){
  return `<article class="lg-essay ${e(d.kind)}"><small class="lg-kind">${e(KINDS[d.kind])}${d.strength?' · support: '+e(d.strength):''}</small><h2>${e(d.title)}</h2><p class="lg-stand">${inline(d.standfirst,d)}</p>
   <small class="lg-by">Written by ${e(d.author)} · ${date(d.written)}. An interpretation of the linked evidence.</small>
   <div class="lg-body ${short?'folded':''}">${await prose(d)}</div>${short?act('unfold','Read on','','outline'):''}
   ${d.against?`<div class="lg-against"><b>What speaks against it</b><p>${inline(d.against,d)}</p></div>`:''}
   <details class="lg-doubt" ${d.kind==='essay'?'':'open'}><summary>What remains uncertain</summary><ul>${d.uncertainties.map(x=>'<li>'+inline(x,d)+'</li>').join('')}</ul></details>${notesOf(d)}
   ${d.studies.filter(s=>state().view!=='board'||s.id!==state().study?.id||isOpen()).length?`<p class="lg-hint">In your Studies · ${d.studies.map(s=>btn('study',e(s.name),s.id,'lg-ref')).join(' · ')}</p>`:''}
   <div class="row wrap">${places(d.places)}${d.tags.map(t=>btn('taginfo',e(t[1]),t[0],'chip')).join('')}</div></article>`
 }
 const essayRow=x=>`<button type="button" class="lg-row ${e(x.kind)}" data-act="l-essay" data-val="${e(x.id)}"><small>${e(KINDS[x.kind])}${x.places.length?' · '+e(x.places.map(p=>p.name).join(', ')):''}</small><b>${e(x.title)}</b><span>${e(x.standfirst.replace(/\[\[[^\]|]+\|?([^\]]*)\]\]/g,'$1'))}</span></button>`
 const lexCard=x=>`<button type="button" class="lg-card" data-act="l-lexeme" data-val="${e(x.id)}">${orig(x.term,x.lang)}<em>${e(x.reading||'')}</em><b>${e(x.gloss)}</b><small>${e([x.theme,...(x.places||[]).map(p=>p.name)].join(' · '))}</small></button>`
 // ---------------------------------------------------------------- one expression
 async function lexemeHtml(d){
  const inStudy=state().study&&!['biography','observatory'].includes(state().view)
  return `<article class="lg-entry"><div class="lg-head">${orig(d.term,d.lang,'huge')}<div><em>${e(d.reading||'')}</em><b>${e(d.gloss)}</b>${d.literal?`<small>literally “${e(d.literal)}”</small>`:''}<small>${e(d.language)} · ${e(d.theme)}${d.variants?.length?' · also '+d.variants.map(v=>orig(v,d.lang)).join(', '):''}</small></div></div>
   <p class="lg-explain">${inline(d.explanation,d)}</p><p class="lg-unsure"><b>Uncertain.</b> ${inline(d.uncertainty,d)}</p>
   <small class="lg-by">Explained by ${e(d.author)}. An attributed reading, not a dictionary definition.</small>
   ${d.usage?.length?`<h3>In use</h3>${d.usage.map(u=>`<blockquote class="lg-voice">${orig(u.text,d.lang)}${u.gloss?`<span>${e(u.gloss)}</span>`:''}<footer>${u.piece?act('piece','See it in the original text',u.case+'|'+u.piece):''}</footer></blockquote>`).join('')}`:''}
   ${d.counted.length?`<h3>Where it appears</h3><div class="lg-counts">${d.counted.slice(0,8).map(c=>`<span>${act('case',e(c.title),c.case)} <b>${c.n}</b> of ${c.of.toLocaleString('en')} texts</span>`).join('')}</div>${d.passages.length?`<details><summary>More passages</summary>${d.passages.map(p=>`<blockquote class="lg-voice">${orig(p.body,d.lang)}<footer>${e(p.credit)} · ${date(p.published)} · ${act('piece','Original text',p.corpus+'|'+p.id)}</footer></blockquote>`).join('')}</details>`:''}`:'<p class="lg-note">It does not occur in the text collections held here. The entry rests on its cited sources.</p>'}
   ${d.kin.length?`<h3>Set beside</h3><div class="lg-kin">${d.kin.map(k=>act('lexeme',orig(k.term,k.lang)+`<small>${e(k.gloss)}</small>`,k.id,'')).join('')}</div>`:''}
   ${Object.entries(d.names).some(([k,v])=>k.startsWith('bio:')&&v)?`<h3>People</h3><p>${Object.entries(d.names).filter(([k,v])=>k.startsWith('bio:')&&v).map(([k,v])=>btn('l-bio',e(v),k.slice(4),'lg-ref')).join(' · ')}</p>`:''}
   ${d.usedBy.length||d.studies.length?`<h3>Discussed in</h3><p>${[...d.usedBy.filter(x=>x.scope==='essay').map(x=>act('essay',e(x.title),x.id,'lg-ref')),...d.studies.map(s=>btn('study','Study · '+e(s.name),s.id,'lg-ref'))].join(' · ')}</p>`:''}
   ${notesOf(d)}<div class="row wrap">${places(d.places)}${d.tags.map(t=>btn('taginfo',e(t[1]),t[0],'chip')).join('')}</div>
   <div class="row wrap lg-acts">${act('save',d.saved?'In my lexicon ✓':'Save to my lexicon',d.id,'outline')}${inStudy?act('pin','Add to “'+e(state().study.name)+'”','lexeme|'+d.id,'outline'):''}</div></article>`
 }
 // ---------------------------------------------------------------- samples side by side
 function compareHtml(r,cols,look,english,where){
  const tabs=[['themes','Themes'],['distinct','Distinctive words'],['raw','Most used words'],['cloud','Word cloud']]
  const ids=cols.map(c=>keep(c)),one=r.columns.length>1&&new Set(r.columns.map(c=>c.case)).size===1&&r.columns.every(c=>c.group||c.period)
  const colName=c=>c.label||[one?'':c.title,c.group,c.period].filter(Boolean).join(' · ')
  const word=(x,i,key)=>`<button type="button" data-act="l-term" data-val="${ids[i]}|${e(x.unit)}|${e(x.term)}" title="${e([x.label,x.english,`${x.df} of ${r.columns[i].n} texts`].filter(Boolean).join(' · '))}">${orig(x.label,x.lang)}${english&&x.english?`<em>${e(x.english)}</em>`:''}${key==='cloud'?'':`<b>${pct(x.share)}</b>`}${x.lexeme?'<i title="Explained in the Lexicon">●</i>':''}</button>`
  const list=(key,n)=>r.columns.map((c,i)=>{const rows=c[key].slice(0,n);return `<div class="lg-words"><h4>${e(colName(c))}</h4>${rows.map(x=>word(x,i,key)).join('')||`<p class="lg-note">${key==='distinct'?(c.contrast?'Nothing sets this sample clearly apart.':'There is no second sample in this language to compare with.'):'No repeated words.'}</p>`}</div>`}).join('')
  const cloud=()=>r.columns.map((c,i)=>{const key=c.distinct.length>7?'distinct':'raw',rows=c[key].slice(0,34),max=Math.max(...rows.map(x=>x.share)),min=Math.min(...rows.map(x=>x.share))
   return `<div class="lg-cloud"><h4>${e(colName(c))} <small>${key==='distinct'?'distinctive':'most used'}</small></h4><div>${[...rows].sort((a,b)=>a.term<b.term?-1:1).map(x=>word(x,i,'cloud').replace('<button ',`<button style="font-size:${(13+17*Math.sqrt((x.share-min)/(max-min||1))).toFixed(1)}px" `)).join('')}</div></div>`}).join('')
  const themes=()=>`<div class="bio-scroll"><table class="lg-themes"><thead><tr><th></th>${r.columns.map(c=>`<th>${e(colName(c))}</th>`).join('')}</tr></thead><tbody>${r.concepts.filter((k,i)=>r.columns.some(c=>c.concepts[i].n)).map(k=>{const i=r.concepts.indexOf(k)
   return `<tr><th title="${e(k.definition)}">${e(k.label)}</th>${r.columns.map((c,j)=>{const x=c.concepts[i];return `<td>${x.share==null?'<small>no terms</small>':`<button type="button" class="lg-cell" data-act="l-concept" data-val="${ids[j]}|${e(k.id)}" title="${x.n} of ${c.n} texts · 95% interval ${pct(x.lo)} to ${pct(x.hi)}"><i style="width:${(x.share*100).toFixed(1)}%"></i><u style="left:${(x.lo*100).toFixed(1)}%;width:${((x.hi-x.lo)*100).toFixed(1)}%"></u><b>${pct(x.share)}</b></button>`}</td>`}).join('')}</tr>`}).join('')}</tbody></table></div><p class="lg-hint">Share of texts that use at least one word from the theme’s list. Open a cell to read them. The thin line is a 95% interval for chance.</p>`
  return `<div class="lg-cmp" data-cmp="${e(where)}">${one?`<h4>${e(r.columns[0].title)}</h4>`:''}<div class="lg-look">${tabs.map(([k,l])=>act('look',l,where+'|'+k,look===k?'lit':'')).join('')}${look==='themes'?'':act('english',english?'Hide English':'Show English',where,'')}</div>
   ${look==='themes'?themes():`<div class="lg-cols">${look==='cloud'?cloud():list(look,16)}</div>${look==='cloud'?'<p class="lg-hint">Size follows the share of texts that use the word. Position means nothing. Open a word for its evidence.</p>':look==='distinct'?'<p class="lg-hint">Words found in more texts here than in the other samples of the same language, strongest first (z above 1.96).</p>':''}`}
   ${r.notes.map(n=>`<p class="lg-note">${e(n)}</p>`).join('')}
   <details class="lg-more"><summary>Samples, sizes and word lists</summary><div class="bio-scroll"><table class="lg-table"><thead><tr><th></th>${r.columns.map(c=>`<th>${e(colName(c))}</th>`).join('')}</tr></thead><tbody>
    ${[['Collection',c=>act('case',e(c.title),c.case)],['Language',c=>e(c.language)],['Texts used',c=>`${c.n.toLocaleString('en')} of ${c.sample.available.toLocaleString('en')} ${e(c.unit)}`],['Drawn',c=>e(ORDER[c.sample.order])+(c.sample.limit?` · limit ${c.sample.limit}`:'')],['Dates',c=>e((c.sample.first||'').slice(0,10)+' to '+(c.sample.last||'').slice(0,10))],
     ['Words',c=>c.words.toLocaleString('en')+(c.segmented?' <small>dictionary segments</small>':'')],['Typical length',c=>c.median+' words'],['Variety of words',c=>c.diversity==null?'too short':c.diversity.toFixed(2)],['Separate threads',c=>c.concentration.threads+` <small>largest ${pct(c.concentration.topShare)}</small>`],['Exact repeats dropped',c=>c.sample.skipped]].map(([l,f])=>`<tr><th>${l}</th>${r.columns.map(c=>`<td>${f(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
    <p>Variety is the average share of different words in any run of 100 content words. It can be compared within a language only.</p>
    ${r.concepts.length?`<dl>${r.concepts.map(k=>`<dt>${e(k.label)}</dt><dd>${e(k.definition)}${Object.entries(k.terms).filter(([l])=>r.columns.some(c=>c.lang===l)).map(([l,t])=>`<span>${e(l)} · ${orig(t.join(', '),l)}</span>`).join('')}</dd>`).join('')}</dl>`:''}<small>${e(r.engine)}</small></details></div>`
 }
 async function passages(column,extra,offset=0,append=null){
  const r=await get('lang-passages?'+q({column:JSON.stringify(column),...extra,offset}))
  const mark=m=>{const t=Array.from(m.body);let out='',at=0,from=Math.max(0,(m.spans[0]?.[0]||0)-160),to=Math.min(t.length,(m.spans.at(-1)?.[1]||0)+260);to=Math.min(to,from+900)
   at=from;for(const [a,b] of m.spans){if(a<at||b>to)continue;out+=e(t.slice(at,a).join(''))+'<mark>'+e(t.slice(a,b).join(''))+'</mark>';at=b}
   return (from?'… ':'')+out+e(t.slice(at,to).join(''))+(to<t.length?' …':'')}
  const id=keep(column),what=JSON.stringify(extra),ex=keep(what)
  const items=r.matches.map(m=>`<article class="lg-pass"><p class="lg-o" lang="${e(m.lang)}">${mark(m)}</p>${m.english?`<p>${e(m.english)}</p>`:''}<small>${e(m.credit)} · ${date(m.published)}${m.score!=null?` · ${m.score.toLocaleString('en')} in support`:''} · ${link(m.url,'source')} · ${act('piece','whole text',m.case+'|'+m.id)} · ${e(m.rights)}</small></article>`).join('')
  const more=offset+12<r.total?act('morepass',`More · ${r.total-offset-12} left`,id+'|'+ex+'|'+(offset+12),'outline'):''
  if(append){append.insertAdjacentHTML('beforebegin',items+more);append.remove();return}
  const label=r.concept?r.concept.label:extra.term
  modal(label,`<div class="lg-passages"><div class="lg-head">${r.concept?'':orig(r.matches[0]?Array.from(r.matches[0].body).slice(...r.matches[0].spans[0]).join(''):extra.term,r.matches[0]?.lang||'','big')}<div>${r.entry.english?`<b>${e(r.entry.english)}</b>`:''}${r.entry.reading?`<em>${e(r.entry.reading)}</em>`:''}
    <small><b>${r.total}</b> of ${r.of.toLocaleString('en')} texts (${pct(r.of?r.total/r.of:0)}, chance interval ${pct(r.lo)}–${pct(r.hi)}) in ${e(r.title)}</small></div></div>
   ${r.concept?`<p>${e(r.concept.definition)}</p>`:r.entry.lexeme?act('lexeme','Read the cultural explanation',r.entry.lexeme,'primary'):''}
   ${r.forms.length>1?`<p class="lg-forms">${r.forms.map(([f,n])=>`<span>${orig(f,r.matches[0]?.lang||'')} ${n}</span>`).join('')}</p>`:''}
   ${r.near.length?`<details><summary>Words found near it more often than chance</summary><p class="lg-forms">${r.near.map(x=>`<span title="log-likelihood ${x.g}">${orig(x.term,r.matches[0]?.lang||'')}${x.english?` <em>${e(x.english)}</em>`:''} ${x.near}</span>`).join('')}</p></details>`:''}
   <p class="lg-hint">Passages are taken from across the whole period first.</p>${items||empty('No passages.')}${more}</div>`,'wide')
 }
 async function piece(corpus,id){
  const r=await get('lang-piece?'+q({case:corpus,id}))
  modal(r.topic,`<article class="lg-pass"><p class="lg-o full" lang="${e(r.lang)}">${e(r.body)}</p><small>${e(r.credit)} · ${date(r.published)}${r.score!=null?` · ${r.score.toLocaleString('en')} in support`:''} · ${link(r.url,'Open the source')} · ${e(r.rights)}<br>From the collection ${act('case',e(r.title),corpus)}</small></article>`,'wide')
 }
 const caseHtml=c=>`<article class="lg-case"><h3>${e(c.title)}</h3><p><b>${c.count.toLocaleString('en')}</b> ${e(c.unit)} · ${c.langs.map(l=>e(l)).join(', ')}${c.fixture?' · invented examples':''}</p><p>${e(c.scope)}</p>
  <details class="lg-more"><summary>How it was drawn, and what it misses</summary><p><b>Selection.</b> ${e(c.selection)}</p><p><b>Gaps.</b> ${e(c.gaps)}</p><table class="lg-table"><thead><tr><th>Group</th><th>Period</th><th>Texts</th><th>Threads</th><th>Dates</th></tr></thead><tbody>${c.cells.map(x=>`<tr><td>${e(c.groups[x.g]||x.g)}</td><td>${e(c.periods[x.p]?.label||x.p)}</td><td>${x.n}</td><td>${x.threads}</td><td>${e(x.first.slice(0,10))} – ${e(x.last.slice(0,10))}</td></tr>`).join('')}</tbody></table></details>
  <div class="row wrap">${places(c.places)}${act('usecase','Compare its parts',c.id,'outline')}${btn('l-pulse','Open in Public Pulse',c.id,'outline')}</div></article>`
 // The parts of a collection that differ: its periods when there are several, otherwise its groups.
 const parts=c=>{const p=Object.keys(c.periods),g=Object.keys(c.groups),by=p.length>1&&g.length<2?p.map(x=>({case:c.id,period:x})):g.length>1?g.map(x=>({case:c.id,group:x})):[{case:c.id}]
  return by.filter(x=>c.cells.some(k=>(!x.period||k.p===x.period)&&(!x.group||k.g===x.group))).slice(0,6)}
 // ---------------------------------------------------------------- Study widget
 const follows=w=>w.linked==='yes'
 const widget=w=>`<div class="bio-w lg-w" data-lang="${e(w.id)}"><div class="bio-wait">Loading…</div></div>`
 const picks=w=>{let own={};if(w.country)own.country=w.country;const sel=follows(w)&&bus.query();return {...own,...(sel||{}),...(sel&&bus.current.label?{label:bus.current.label}:{})}}
 async function paintWidget(node,w){
  const sel=follows(w)&&bus.query()?bus.current:null,held=local.get(w.id)||{},view=w.view||'overview',seq=node._seq=(node._seq||0)+1
  const chip=sel?`<div class="bio-follow">Following ${e(sel.type)} · <b>${e(sel.label||sel.value)}</b> ${btn('b-unfollow','Clear','','textlink')}</div>`:''
  const put=html=>{if(node._seq!==seq)return;node.innerHTML=html;paint(node)}
  try{
   if(view==='essay'&&w.item){const d=await get('lang-essay?'+q({id:w.item}));return put(await essayHtml(d,{short:w.fold==='yes'}))}
   if(view==='series'&&w.item){
    const ds=await Promise.all(w.item.split(',').map(id=>get('lang-measure?'+q({id}))));const name=sel?.label?.split('>').at(-1)?.trim()||''
    return put((sel&&ds.some(d=>d.series.some(s=>s.label===name))?chip:'')+`<div class="lg-figs n${ds.length}">${ds.map(d=>figure(d,{focus:name})).join('')}</div>`)
   }
   if(view==='compare'||view==='cloud'){
    if(!w.columns)return put(empty('Choose text samples for this widget.')+btn('editwidget','Edit this widget',w.id,'textlink'))
    const cols=JSON.parse(w.columns),r=await get('lang-compare?'+q({columns:w.columns,concepts:w.concepts}))
    held.cols=cols;held.look??=view==='cloud'?'cloud':'themes';held.english??=true;local.set(w.id,held)
    return put(compareHtml(r,cols,held.look,held.english,w.id)+`<div class="row bio-foot">${act('tospace','Change the samples ⤢',w.id,'outline')}</div>`)
   }
   const a={...picks(w),lang:w.lang,theme:w.theme},r=await get('lang?'+q(a))
   const foot=`<div class="row bio-foot">${act('browse','Open workspace ⤢',w.id,'outline')}</div>`
   if(view==='lexicon'){
    const only=w.item?w.item.split(','):null
    const rows=(only&&!sel?only.map(id=>r.lexemes.find(x=>x.id===id)).filter(Boolean):r.lexemes),n=held.all?rows.length:Math.min(rows.length,12)
    return put(chip+scopeNote(r.scope)+`<div class="lg-cards">${rows.slice(0,n).map(lexCard).join('')||empty('No expression matches this selection.')}</div>${rows.length>n?act('all',`All ${rows.length} expressions`,w.id,'outline'):''}`+foot)
   }
   if(view==='findings')return put(chip+scopeNote(r.scope)+(r.essays.filter(x=>x.kind==='finding'&&(!w.item||sel||w.item.split(',').includes(x.id))).map(essayRow).join('')||empty('No finding covers this selection.'))+foot)
   if(view==='overview'&&!sel&&!w.country&&follows(w))return put(`<p class="lg-hint">Select a place on a map, or choose one here. This panel then shows what the library holds about it: essays, expressions, numbers and texts.</p><div class="row wrap">${[...new Map([...r.essays,...r.lexemes].flatMap(x=>x.places).map(p=>[p.name,p.id]))].sort().map(([n,id])=>act('pick',e(n),id+'|'+n,'chip')).join('')}</div><h4>Recent findings</h4>${r.essays.filter(x=>x.kind==='finding').slice(0,3).map(essayRow).join('')}`+foot)
   if(view==='coverage')return put(chip+scopeNote(r.scope)+(r.cases.map(c=>`<div class="lg-line">${act('case',e(c.title),c.id,'bio-title')}<small>${c.count.toLocaleString('en')} ${e(c.unit)} · ${e(c.langs.join(', '))}${c.places.length?' · '+e(c.places.map(p=>p.name).join(', ')):''}</small></div>`).join('')||empty('No text collection covers this selection.'))+foot)
   put(chip+scopeNote(r.scope)+brief(r)+foot)
  }catch(err){put(empty(err.message)+btn('editwidget','Edit this widget',w.id,'textlink'))}
 }
 const brief=r=>{const s=[r.essays.length&&`<h4>To read</h4>${r.essays.slice(0,4).map(essayRow).join('')}`,r.lexemes.length&&`<h4>Expressions · ${r.lexemes.length}</h4><div class="lg-cards">${r.lexemes.slice(0,6).map(lexCard).join('')}</div>`,
   r.measures.length&&`<h4>Numbers · ${r.measures.length}</h4>${r.measures.slice(0,6).map(measureRow).join('')}`,r.cases.length&&`<h4>Texts</h4>${r.cases.slice(0,5).map(c=>`<div class="lg-line">${act('case',e(c.title),c.id,'')}<small>${c.count.toLocaleString('en')} ${e(c.unit)}</small></div>`).join('')}`].filter(Boolean).join('');return s||empty('Nothing recorded for this selection.')}
 const measureRow=x=>`<button type="button" class="lg-mrow" data-act="l-measure" data-val="${e(x.id)}"><b>${e(x.title)}</b><small>${e(x.says||x.unit)}</small></button>`
 function hydrate(root=document){
  const widgets=state().study?.widgets||[]
  const eye=new IntersectionObserver((list,o)=>{for(const x of list)if(x.isIntersecting){o.unobserve(x.target);const w=(state().study?.widgets||[]).find(k=>k.id===x.target.dataset.lang);if(w){x.target._drawn=true;paintWidget(x.target,w)}}},{rootMargin:'500px'})
  for(const node of root.querySelectorAll('[data-lang]'))if(widgets.some(x=>x.id===node.dataset.lang))eye.observe(node)
 }
 bus.listeners.add(()=>{for(const node of document.querySelectorAll('[data-lang]')){const w=(state().study?.widgets||[]).find(x=>x.id===node.dataset.lang);if(w&&node._drawn&&follows(w)&&!['essay','compare','cloud'].includes(w.view))paintWidget(node,w)}})
 const VIEWS=[['overview','What is known about a place, person or tag'],['essay','One essay, briefing or finding'],['lexicon','Expressions'],['compare','Voices compared by theme'],['cloud','Voices compared as word clouds'],['series','Charts of measures'],['findings','Findings'],['coverage','Text collections']]
 function editor(w){
  if(w.type!=='language')return ''
  return select('Show','view',VIEWS,w.view||'overview',null)+field('Record, or several separated by commas · filled by “Add to Study”','item',w.item||'')+select('Long text','fold',[['','Show all of it'],['yes','Show the start']],w.fold||'',null)+field('Country','country',w.country||'')+field('Language code','lang',w.lang||'')+field('Theme of expressions','theme',w.theme||'')+
   field('Text samples · set in the workspace under Compare voices','columns',w.columns||'')+field('Themes to compare · keys separated by commas','concepts',w.concepts||'')+select('Follow selections in this Study','linked',[['yes','Yes · a map, person or tag selection filters it'],['no','No · keep it independent']],w.linked||'no',null)
 }
 // ---------------------------------------------------------------- full workspace
 function mount(){
  if(space)return
  space=document.createElement('section');space.id='lang-space';space.hidden=true;space.setAttribute('aria-label','Language and Culture workspace')
  document.body.append(space)
  space.addEventListener('input',ev=>{if(ev.target.id==='lang-q'){clearTimeout(S.timer);S.timer=setTimeout(()=>{S.words=ev.target.value.trim();S.item=null;if(['compare','texts'].includes(S.tab)){S.tab='lexicon';tabs()}pane()},170)}})
  space.addEventListener('change',ev=>{const t=ev.target;if(t.dataset.col!==undefined){const c={...S.cols[+t.dataset.col]};if(t.value)c[t.name]=t.name==='limit'?+t.value:t.value;else delete c[t.name];if(t.name==='case'){delete c.group;delete c.period;delete c.label}S.cols=S.cols.map((x,i)=>i===+t.dataset.col?c:x);pane()}})
  document.addEventListener('keydown',ev=>{
   if(ev.key!=='Escape'||ev.defaultPrevented||!isOpen()||dialog.open)return
   if(covered())return
   ev.preventDefault();close()})
 }
 const isOpen=()=>!!space&&!space.hidden
 const covered=()=>[...document.querySelectorAll('#bio-space:not([hidden]),#carto-space:not([hidden]),#econ-space:not([hidden]),#atlas-space:not([hidden]),#inst-space:not([hidden])')].some(x=>+x.style.zIndex>+space.style.zIndex)
 const onTop=()=>isOpen()&&!dialog.open&&!covered()
 function close(){if(!space)return;space.hidden=true;document.body.classList.remove('lang-open');if(location.hash.startsWith('#lang'))history.replaceState(null,'',location.pathname)}
 async function open(t={}){
  mount();if(dialog.open)dialog.close()
  if(isOpen()&&S.item&&t.item)S.back.push({tab:S.tab,item:S.item});else if(!isOpen())S.back=[]
  S.tab=t.tab||(t.item?{essay:'read',lexeme:'lexicon',measure:'numbers',case:'texts'}[t.item[0]]:S.tab)
  S.item=t.item||null
  if(t.scope)S.scope=t.scope
  if(t.cols)S.cols=t.cols
  if(t.lang!==undefined)S.lang=t.lang
  if(t.theme!==undefined)S.theme=t.theme
  space.hidden=false;document.body.classList.add('lang-open')
  space.style.zIndex=Math.max(30,...[...document.querySelectorAll('#bio-space,#carto-space,#econ-space,#atlas-space,#inst-space')].map(x=>+x.style.zIndex||0))+1
  const st=state()
  space.innerHTML=`<header class="bio-bar"><div><b>Language and Culture</b><span>What people say, and what they mean</span></div><label class="search">${icon('search',18)}<input id="lang-q" type="search" autocomplete="off" placeholder="Search words and essays" aria-label="Search language research" value="${e(S.words)}"></label>
   <nav class="lg-tabs"></nav><div class="spacer"></div>${act('close',st.view==='board'&&st.study?'← Back to '+e(st.study.name):'Close','','primary')}</header><div class="lg-scope"></div><main class="lg-pane" aria-live="polite"></main>`
  tabs();await pane()
 }
 const tabs=()=>{space.querySelector('.lg-tabs').innerHTML=TABS.map(([k,l])=>act('tab',l,k,S.tab===k?'lit':'')).join('')}
 const scopeArgs=()=>({...clean(S.scope),label:S.scope.label})
 async function pane(){
  const node=space.querySelector('.lg-pane'),bar=space.querySelector('.lg-scope'),seq=++S.token
  const done=html=>{if(seq!==S.token)return;node.innerHTML=html;node.scrollTop=0;paint(node)}
  try{
   const all=await get('lang'),r=await get('lang?'+q({...scopeArgs(),lang:S.lang,theme:S.theme,q:S.words}))
   if(seq!==S.token)return
   const seen=new Map();for(const x of [...all.essays,...all.lexemes,...all.cases])for(const p of x.places)seen.set(p.name,p.id)
   const on=S.scope.label||''
   bar.innerHTML=`${act('place','Everywhere','','chip'+(on?'':' on'))}${[...seen].sort().map(([n,id])=>act('place',e(n.split(' > ').at(-1)),id+'|'+n,'chip'+(n===on?' on':''))).join('')}${on&&!seen.has(on)?`<span class="chip on">${e(on)}</span>`:''}<span class="spacer"></span>${on&&S.scope.region?act('map','See on the map',S.scope.region,'textlink'):''}`
   history.replaceState(null,'',location.pathname+'#lang='+encodeURIComponent(S.item?S.item[0]+':'+S.item[1]:S.tab))
   const back=S.item?`<div class="lg-back">${act('back',S.back.length?'← Back':'← '+{read:'All writing',lexicon:'The whole lexicon',numbers:'All numbers',texts:'All collections',compare:'Compare voices'}[S.tab],'','textlink')}</div>`:''
   if(S.item){
    const [kind,id]=S.item,inStudy=state().study&&state().view==='board'
    if(kind==='essay')return done(back+await essayHtml(await get('lang-essay?'+q({id})))+(inStudy?act('pin','Add to “'+e(state().study.name)+'”','essay|'+id,'outline'):''))
    if(kind==='lexeme')return done(back+await lexemeHtml(await get('lang-lexeme?'+q({id}))))
    if(kind==='measure'){const d=await get('lang-measure?'+q({id}));return done(back+`<div class="lg-one">${figure(d,{plain:true})}${d.usedBy.length?`<p>Discussed in ${d.usedBy.map(x=>act(x.scope,e(x.title),x.id,'lg-ref')).join(' · ')}</p>`:''}<div class="row wrap">${places(d.places)}${inStudy?act('pin','Add to “'+e(state().study.name)+'”','series|'+id,'outline'):''}</div></div>`)}
    if(kind==='case'){const c=(await get('lang-cases')).items.find(x=>x.id===id);return done(back+(c?caseHtml(c):empty('This collection is not in the library.')))}
   }
   const note=scopeNote(r.scope)
   if(S.tab==='read'){
    const by=k=>r.essays.filter(x=>x.kind===k)
    return done(note+(r.essays.length?`<div class="lg-front"><section>${by('essay').map(essayRow).join('')}${by('briefing').length?'<h3>Regional briefings</h3>'+by('briefing').map(essayRow).join(''):''}</section><section><h3>Findings</h3><p class="lg-hint">Each one names what speaks against it.</p>${by('finding').map(essayRow).join('')||'<p class="lg-hint">None for this selection.</p>'}${S.scope.label&&r.lexemes.length?`<h3>Expressions · ${r.lexemes.length}</h3><div class="lg-cards">${r.lexemes.slice(0,8).map(lexCard).join('')}</div>`:''}</section></div>`:empty('Nothing written about this selection yet.')))
   }
   if(S.tab==='lexicon'){
    const names=all.names
    return done(note+`<div class="lg-filter">${act('lang','All languages','','chip'+(S.lang?'':' on'))}${all.languages.map(l=>act('lang',e(names[l.id]||l.id)+' <b>'+l.n+'</b>',l.id,'chip'+(S.lang===l.id?' on':''))).join('')}</div><div class="lg-filter">${act('theme','All themes','','chip'+(S.theme?'':' on'))}${Object.entries(all.themes).map(([t,n])=>act('theme',e(t)+' <b>'+n+'</b>',t,'chip'+(S.theme===t?' on':''))).join('')}</div>
     <div class="lg-cards wide">${r.lexemes.map(lexCard).join('')||empty('No expression matches.')}</div>`)
   }
   if(S.tab==='numbers')return done(note+['economic','linguistic'].map(k=>{const rows=r.measures.filter(x=>x.kind===k);return rows.length?`<h3>${k==='economic'?'What official statistics measure':'What the texts say, counted'}</h3><div class="lg-mgrid">${rows.map(measureRow).join('')}</div>`:''}).join('')||note+empty('No measure matches.'))
   const cs=(await get('lang-cases')).items
   if(S.tab==='texts'){const ids=new Set(r.cases.map(c=>c.id));return done(note+`<p class="lg-hint">Bounded samples taken once. None is a survey, and none stands for a population.</p>`+cs.filter(c=>ids.has(c.id)).map(caseHtml).join('')||empty('No collection.'))}
   const usable=cs.filter(c=>c.count>=10)
   if(!S.cols){const c=usable.find(x=>r.cases.some(k=>k.id===x.id));S.cols=c?parts(c):[]}
   const opt=(list,v,blank)=>(blank?`<option value="">${blank}</option>`:'')+list.map(([k,l])=>`<option value="${e(k)}" ${k===v?'selected':''}>${e(l)}</option>`).join('')
   const picker=S.cols.map((c,i)=>{const m=cs.find(x=>x.id===c.case);return `<div class="lg-pick"><select name="case" data-col="${i}" aria-label="Collection">${opt(usable.map(x=>[x.id,x.title]),c.case)}</select>
     ${m&&Object.keys(m.groups).length>1?`<select name="group" data-col="${i}" aria-label="Group">${opt(Object.entries(m.groups),c.group,'All groups')}</select>`:''}${m&&Object.keys(m.periods).length>1?`<select name="period" data-col="${i}" aria-label="Period">${opt(Object.entries(m.periods).map(([k,p])=>[k,p.label||k]),c.period,'All periods')}</select>`:''}
     <div class="row"><select name="order" data-col="${i}" aria-label="Order">${opt([['time','First in time'],...(m?.top?[['top','Most supported']]:[]),['spread','Evenly spread'],['threads','Across threads']],c.order||'time')}</select><select name="limit" data-col="${i}" aria-label="Limit">${opt([50,100,150,300,600].map(n=>[String(n),n+' texts']),String(c.limit||''),'All texts')}</select>${S.cols.length>1?act('dropcol','×',i,'','Remove this sample'):''}</div></div>`}).join('')
   const r2=S.cols.length?await get('lang-compare?'+q({columns:JSON.stringify(S.cols)})).catch(err=>err):null
   done(`<div class="lg-pickers">${picker}${S.cols.length<6?act('addcol','+ Sample','','outline'):''}</div>${r2 instanceof Error?empty(r2.message):r2?compareHtml(r2,S.cols,S.look,S.english,'space'):empty('Choose a collection.')}${r2&&!(r2 instanceof Error)&&state().study&&state().view==='board'?`<p>${act("pin","Add this comparison to “"+e(state().study.name)+"”","compare|","outline")}</p>`:''}`)
  }catch(err){done(empty(err.message))}
 }
 // ---------------------------------------------------------------- actions
 async function handle(a,v,b){
  const st=state()
  switch(a){
   case 'l-open':return open({tab:v||'read',scope:{}})
   case 'l-pick':{const [value,label]=v.split('|');return bus.emit({type:'region',value,label},'language')}
   case 'l-close':return close()
   case 'l-tab':S.item=null;S.back=[];S.tab=v;tabs();return pane()
   case 'l-back':{const p=S.back.pop();S.item=p?.item||null;if(p)S.tab=p.tab;tabs();return pane()}
   case 'l-place':{const [id,name]=v.split('|');if(!onTop())return open({tab:'read',scope:id?{region:id,label:name}:{}});S.scope=id?{region:id,label:name}:{};S.item=null;S.back=[];S.cols=null;return pane()}
   case 'l-about':{const [type,value,label]=v.split('|');return open({tab:'lexicon',lang:'',theme:'',scope:{[type]:value,label}}).then(()=>get('lang?'+q(scopeArgs()))).then(r=>{if(r.essays.length){S.tab='read';tabs();return pane()}})}
   case 'l-lang':S.lang=v;return pane()
   case 'l-theme':S.theme=v;return pane()
   case 'l-essay':return open({item:['essay',v]})
   case 'l-lexeme':return open({item:['lexeme',v]})
   case 'l-measure':return open({item:['measure',v]})
   case 'l-case':return open({item:['case',v]})
   case 'l-bio':return st.openBio(v)
   case 'l-map':return st.openMap(v)
   case 'l-pulse':close();dialog.close();return go('pulse',{case:v})
   case 'l-piece':{const [c,id]=v.split('|');return piece(c,id)}
   case 'l-term':{const [col,unit,...t]=v.split('|');return passages(forms.get(col),{term:t.join('|'),unit})}
   case 'l-concept':{const [col,concept]=v.split('|');return passages(forms.get(col),{concept})}
   case 'l-morepass':{const [col,ex,n]=v.split('|');return passages(forms.get(col),JSON.parse(forms.get(ex)),+n,b)}
   case 'l-focus':{const [key,label]=v.split('|'),c=charts.get(key);c.focus=c.focus===label?'':label;return draw(b.closest('.lg-fig'))}
   case 'l-cite':{const box=b.closest('article').querySelector('.lg-notes');box.open=true;const li=box.querySelector(`[data-note="${CSS.escape(v)}"]`);li.scrollIntoView({block:'center',behavior:'smooth'});li.classList.add('on');setTimeout(()=>li.classList.remove('on'),1800);return}
   case 'l-unfold':b.previousElementSibling.classList.remove('folded');return b.remove()
   case 'l-look':case 'l-english':{
    const [where,k]=v.split('|')
    if(where==='space'){if(k)S.look=k;else S.english=!S.english}else{const h=local.get(where);if(k)h.look=k;else h.english=!h.english}
    const h=where==='space'?{look:S.look,english:S.english,cols:S.cols}:local.get(where),w=st.study?.widgets.find(x=>x.id===where)
    const r=await get('lang-compare?'+q({columns:where==='space'?JSON.stringify(S.cols):w.columns,concepts:w?.concepts}))
    b.closest('.lg-cmp').outerHTML=compareHtml(r,h.cols,h.look,h.english,where);return
   }
   case 'l-all':local.set(v,{...local.get(v),all:true});return paintWidget(b.closest('[data-lang]'),st.study.widgets.find(x=>x.id===v))
   case 'l-browse':{const w=st.study.widgets.find(x=>x.id===v),p=picks(w),name=p.label||p.country||p.place||'';return open({tab:{lexicon:'lexicon',coverage:'texts'}[w.view]||'read',lang:w.lang||'',theme:w.theme||'',scope:Object.keys(p).length?{...p,label:name.split('>').at(-1).trim()}:{}})}
   case 'l-tospace':{const w=st.study.widgets.find(x=>x.id===v);S.look=local.get(v)?.look||'themes';return open({tab:'compare',cols:JSON.parse(w.columns)})}
   case 'l-usecase':{const c=(await get('lang-cases')).items.find(x=>x.id===v);return open({tab:'compare',cols:parts(c)})}
   case 'l-addcol':S.cols=[...S.cols,{...(S.cols.at(-1)||{case:(await get('lang-cases')).items[0].id})}];return pane()
   case 'l-dropcol':S.cols=S.cols.filter((x,i)=>i!==+v);return pane()
   case 'l-save':await api('lang-save',{id:v});get.clear();b.textContent='In my lexicon ✓';return notify('Saved to your Cultural Lexicon')
   case 'l-pin':{
    const [kind,id]=v.split('|'),w={type:'language',linked:'no',size:kind==='lexeme'||kind==='series'?1:3}
    if(kind==='compare')Object.assign(w,{view:S.look==='cloud'?'cloud':'compare',columns:JSON.stringify(S.cols),title:'Voices compared'})
    else{const d=await get(`lang-${{essay:'essay',lexeme:'lexeme',series:'measure'}[kind]}?`+q({id}));Object.assign(w,{view:{essay:'essay',lexeme:'lexicon',series:'series'}[kind],item:id,title:(d.title||d.term).slice(0,80)})}
    await save({...st.study,widgets:[...st.study.widgets,w]});return notify('Added to '+st.study.name)
   }
  }
 }
 // A small opener for other instruments. It appears only when there is something to open.
 openers.language=(info,type,value,label)=>info?.total?`<div class="lg-opener">${act('about',icon('book',15)+' Language and culture',type+'|'+value+'|'+label,'outline')}<small>${[[info.essay,'reading'],[info.lexeme,'expression'],[info.measure,'measure'],[info.case,'text collection']].filter(x=>x[0]).map(([n,l])=>n+' '+l+(n>1?'s':'')).join(' · ')}${info.scope.note?' · '+e(info.scope.note):''}</small></div>`:''
 return {widget,hydrate,editor,open,close,isOpen,act:handle,clear:()=>get.clear()}
}
