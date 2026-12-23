import land from './land.js'

export const instruments={voices:['people','Who Said What'],geo:['globe','Geographic overview'],image:['book','Image'],divider:['layout','Section divider'],glossary:['book','Cultural Lexicon']}
export const modes=['original','reading','romaji','english','combined']
export function display(original,r={},mode='combined'){
 const reading=r.reading||r.candidates
 return ({original,reading,romaji:r.romaji||reading,english:r.english,
   combined:[...new Set([original,reading,r.romaji,r.english].filter(Boolean))].join(' · ')})[mode]||original
}
const levels=['International','Region','National','Administrative','Metropolitan','Municipal','Locality']
const fields=['Publication','Event','Subject','Community','Birthplace','Residence','Jurisdiction','Contributor','Industrial centre','Port','Corridor','Infrastructure']
const status=['Reported','Confirmed','Approximate','Unknown']
const path=p=>p.path.split('>').map(x=>x.trim()).filter(Boolean)
const host=url=>{try{return new URL(url).hostname.replace(/^www\./,'')}catch{return 'Publication unknown'}}
const safe=url=>/^https?:\/\//i.test(url||'')
export function atlas({region,api,e,btn,field,select,form,modal,link,face,time,date,state,save}){
 const current=()=>state().study
 const pages=new Map()
 const branches=new WeakMap()
 const mode=()=>current().mode||'combined'
 const read=(value,id='')=>{
   const r=current().readings?.find(x=>x.original===value&&x.statement===id)||
           current().readings?.find(x=>x.original===value&&!x.statement)
   return r?display(value,r,mode()):value
 }
 const button=(act,title,v='')=>btn(act,e(title),v,'textlink')
 function ribbon(){
   const s=current()
   return '<div class="atlas-bar">'+button('a-pin',s.favorite?'★ Unpin':'☆ Pin Study')+
    button('a-place','+ Place')+button('a-read','+ Reading')+button('a-records','Annotations')+
    '<span class="spacer"></span>'+modes.map(m=>btn('a-mode',m==='romaji'?'Latin script':m,m,m===mode()?'lit':'')).join('')+'</div>'
 }
 function voice(r){
   const s=current(), original=r.excerpt||r.headline
   const a=s.readings?.find(x=>x.statement===r.id&&x.original===original)||s.readings?.find(x=>!x.statement&&x.original===original)
   const shown=read(original,r.id)
   const label=shown!==original?(mode()==='english'?a?.wording||'Translation':mode()==='combined'?'Original + '+(a?.english?a.wording||'translation':'reading'):'Reading'):
     r.excerpt?'Exact excerpt from stored text':'Editorial interpretation'
   const by=r.speaker?btn('person',face(r)+'<b>'+e(read(r.name,r.id))+(r.uncertain?' ?':'')+'</b>',r.speaker,'who'):
     '<b>Speaker unassigned</b>'
   const places=(s.places||[]).filter(p=>p.statement?p.statement===r.id:p.source===r.source)
   return `<article class="atlas-voice"><div class="row wrap">${by}
    <small>${e([r.role,r.organization].filter(Boolean).join(' · ')|| (r.speaker?(r.name===r.author?'Credited contributor · '+r.category:'Affiliation unrecorded'):'Source author · '+(r.author||'unknown')))}</small></div>
    <h4>${button('evidence',r.headline,r.id)}</h4>
    ${r.explanation?'<p class="atlas-summary"><small>Editorial interpretation · </small>'+e(r.explanation)+'</p>':''}
    <div class="atlas-line" lang="${e(r.language)}" dir="auto">${e(shown)}</div>
    <small>${e(label)}${a?' · '+e(a.method)+' · '+e(a.certainty||'unverified'):''}</small>
    <footer>${safe(r.url)?link(r.url,host(r.url)):e(r.title)} · ${date(r.published)} · ${button('evidence',r.start_ms!=null?time(r.start_ms):'Passage '+r.seq,r.id)}
    <div>${e(r.title)}</div>${places.map(p=>e(p.field+' · '+p.level+' · '+p.path+' ('+p.status+')')).join('<br>')}
    ${r.portrait&&state().ws.media[r.portrait]?.retrieved?button('credit','Portrait credit',r.portrait):''}</footer></article>`
 }
 function map(root='',layer='',reuse=false){
   const all=region.places(current().places||[]),prefix=root?root.split('>'):[]
   const rows=all.filter(p=>(!layer||p.field===layer)&&prefix.every((v,i)=>path(p)[i]===v))
   const children=[...new Set(rows.map(p=>path(p)[prefix.length]).filter(Boolean))]
   const coverage=new Set(rows.map(p=>p.source).filter(Boolean)).size
   const points=rows.filter(p=>p.status!=='Unknown'&&p.lon&&p.lat)
   const xs=points.map(p=>+p.lon),ys=points.map(p=>-p.lat)
   const bounds=a=>[(Math.min(...a)+Math.max(...a))/2,Math.max(...a)-Math.min(...a)]
   const [x,dx]=bounds(xs),[y,dy]=bounds(ys)
   const width=points.length?Math.min(380,Math.max(14,dx*1.4,dy*2.8)):380
   const box=points.length?[x-width/2,y-width/4,width,width/2]:[-190,-95,380,190]
   const nav=(label,p)=>button('a-zoom',label,p)
   return `<div class="atlas-map" data-layer="${e(layer)}" data-root="${e(root)}">
    <div class="row wrap atlas-layers">${['',...fields.filter(f=>!region.active()||all.some(p=>p.field===f))].map(f=>btn('a-layer',f||'All places',f,f===layer?'lit':'')).join('')}</div>
    <small>${coverage} linked sources in view · ${rows.length} location records</small>
    <div class="row wrap">${nav('World','')} ${prefix.map((v,i)=>' / '+nav(v,prefix.slice(0,i+1).join('>'))).join('')}</div>
    <svg role="group" aria-label="Place index, numbered in the list below" viewBox="${box.join(' ')}"><path fill="#9cc9bb" d="${reuse?'':land}"/>${region.routes(points,width)}
    ${region.active()?region.pins(points,width):points.map((p,i)=>`<g data-act="a-point" data-source="${e(p.source)}" data-val="${i}" role="button" tabindex="0" aria-label="${e(p.path)}" transform="translate(${xs[i]} ${ys[i]}) scale(${width/44})"><circle r=".92" fill="${region.marker(p)}" stroke="white" stroke-width=".1"/><text text-anchor="middle" y=".32" font-size="1" fill="white">${i+1}</text></g>`).join('')}</svg>
    <small>Natural Earth · 1:110m · orientation only. ${region.active()?'Select a point for evidence. + counts nearby records.':'Rust marks events.'} Numbers index records, including shared points.</small>
    <div class="row wrap">${children.map(v=>nav(read(v)+' ›',[...prefix,v].join('>'))).join('')}</div>
    ${region.active()?region.overlay(rows):''}
    ${rows.map(p=>`<p data-point="${points.indexOf(p)}"><b>${points.includes(p)?points.indexOf(p)+1+' · ':''}${e(read(path(p).at(-1),p.statement))}</b> · ${e(p.field+' / '+p.level+' / '+p.status)}<br>${e(p.note)}
    ${p.entity?button('b-open','Biography dossier',p.entity):''}${p.statement?button('evidence','Passage',p.statement):p.source?button('source',region.active()?'Inspect source':state().ws.sources.find(s=>s.id===p.source)?.title||'Source',p.source):''}</p>`).join('')||'Use + Place to locate evidence.'}
    <small>Discussion scope does not establish residence.</small></div>`
 }
 function body(w,rows){
   if(w.type==='geo')return map(w.localRoot||'')
   if(w.type==='divider')return '<hr>'
   if(w.type==='image'){
     const m=state().ws.media[w.image]
     return m?.retrieved?`<img class="atlas-photo" src="/media/${e(w.image)}" alt="${e(w.caption)}"><p>${e(w.caption)}</p>${button('credit',m.credit,w.image)}`:'Edit to select a credited local image.'
   }
   if(w.type==='glossary')return (current().readings||[]).map(r=>`<p><b dir="auto">${e(display(r.original,r,mode()))}</b><br>${e(r.note)} <small>${e([r.lang,r.method,r.certainty,r.candidates].filter(Boolean).join(' · '))}</small> ${r.statement?button('evidence','Evidence',r.statement):''}</p>`).join('')+button('p-book','Open saved Cultural Lexicon')
   const seen=new Set(),lead=[],rest=[]
   const annotated=new Set(current().readings?.map(x=>x.statement).filter(Boolean))
   const rank=r=>Number(!!r.speaker)+2*Number(annotated.has(r.id))
   for(const r of [...rows].sort((a,b)=>rank(b)-rank(a))){
     const k=r.speaker||r.source
     if(seen.has(k)||lead.length>=3)rest.push(r)
     else{lead.push(r);seen.add(k)}
   }
   pages.set(w.id,rest)
   return lead.length?'<div class="atlas-lead">'+lead.map(voice).join('')+'</div>'+
    (rest.length?'<div class="atlas-more">'+button('a-more','More statements · '+rest.length,w.id)+'</div>':''):'Link sources or widen the filters.'
 }
 function annotate(key,i){
   const {items,study,ws}=state(), r=study[key]?.[i]||{}
   const pick=(label,k,list)=>select(label,k,list,r[k],null)
   const input=(label,k,req=false)=>field(label,k,r[k],'text',req?'required':'')
   modal(key==='places'?'Geographic context':'Language annotation',form('a-entry',
    field('','key',key,'hidden')+field('','index',i,'hidden')+
    select('Passage','statement',items.map(x=>[x.id,x.headline]),r.statement,'Study-wide')+
    (key==='places'?select('Source','source',ws.sources.filter(s=>s.studies?.split(',').includes(study.id)).map(s=>[s.id,s.title]),r.source,'Study-wide')+
     input('Path · region > country > locality','path',true)+pick('Relationship','field',fields)+pick('Scale','level',levels)+pick('Location','status',status)+input('Latitude','lat')+input('Longitude','lon'):
     input('Original text or name · blank uses selected excerpt','original')+input('Language tag · e.g. ja, zh, yue','lang',true)+'<label class="checkbox"><input type="checkbox" name="difficult" '+(r.difficult?'checked':'')+'>Difficult passage</label><label class="checkbox"><input type="checkbox" name="consequential" '+(r.consequential?'checked':'')+'>Consequential ambiguity</label>'+button('a-suggest','Look up offline')+'<p role="status"></p>'+input('Reading in context','reading')+input('Possible dictionary readings','candidates')+input('Latin transcription','romaji')+input('English','english')+pick('English wording','wording',['Translation','Paraphrase','Interpretation'])+input('Method or resource','method',true)+input('Uncertainty','certainty'))+
    input('Context and citation','note'),'Save annotation'))
 }
 async function act(a,v,b){
   const s=current()
   if(a==='a-more'){
     const rows=pages.get(v),batch=rows.splice(0,12)
     b.insertAdjacentHTML('beforebegin',batch.map(voice).join(''))
     if(rows.length)b.textContent='More statements · '+rows.length
     else b.remove()
     return
   }
   if(a==='a-point'){
     if(region.active()&&b.dataset.source)return region.place(b.dataset.source)
     const node=b.closest('.atlas-map').querySelector('p[data-point="'+Number(v)+'"]')
     node.scrollIntoView({block:'nearest'})
     node.animate([{background:'#dba83080'},{background:'transparent'}],1800)
     return
   }
   if(a==='a-suggest'){
     const f=b.form.elements,original=f.original.value||state().items.find(x=>x.id===f.statement.value)?.excerpt
     if(!original||!f.lang.value)throw Error('Enter the language and text or choose a passage.')
     const hint=await api('atlas-reading?'+new URLSearchParams({text:original,lang:f.lang.value,difficult:f.difficult.checked?'1':'0',consequential:f.consequential.checked?'1':'0'}))
     for(const k of ['candidates','method','romaji','certainty','note','english'])if(!f[k].value)f[k].value=hint[k]
     b.nextElementSibling.textContent=(hint.candidates?'Candidate · '+hint.candidates:'No local candidate')+' · Suggested translator: '+hint.route+' (offline advice only)'
     return
   }
   if(a==='a-pin')return save({...s,favorite:!s.favorite})
   if(a==='a-mode')return save({...s,mode:v})
   if(a==='a-zoom'||a==='a-layer'){
     const node=b.closest('.atlas-map')
     // Keep the parsed coastline across branch and layer changes.
     const cache=branches.get(node)||new Map()
     const layer=a==='a-layer'?v:node.dataset.layer,root=a==='a-layer'?'':v
     const key=JSON.stringify([root,layer])
     if(root===node.dataset.root&&layer===node.dataset.layer)return
     let next=cache.get(key)
     if(!next){
       const template=document.createElement('template')
       template.innerHTML=map(root,layer,true)
       next=template.content.firstElementChild
     }
     cache.delete(key)
     cache.set(JSON.stringify([node.dataset.root,node.dataset.layer]),node)
     if(cache.size>5)cache.delete(cache.keys().next().value)
     branches.set(next,cache)
     const old=node.querySelector('svg path'),path=next.querySelector('svg path')
     const keyboard=b.matches(':focus-visible')
     old.replaceWith(document.createElementNS(old.namespaceURI,'path'))
     path.replaceWith(old)
     node.replaceWith(next)
     if(keyboard)next.querySelector('[data-act="a-zoom"]').focus({preventScroll:true})
     return
   }
   if(a==='a-place'||a==='a-read')return annotate(a==='a-place'?'places':'readings','')
   if(a==='a-records')return modal('Study annotations',['places','readings'].map(k=>'<h3>'+k+'</h3>'+(s[k]||[]).map((r,i)=>'<p>'+button('a-edit',r.path||r.original,k+':'+i)+' · '+button('a-delete','Remove',k+':'+i)+'</p>').join('')).join(''))
   const [key,i]=v.split(':')
   if(a==='a-edit')return annotate(key,i)
   if(a==='a-delete')return save({...s,[key]:s[key].filter((_,j)=>j!==+i)})
 }
 function submit({key,index,...r}){
   const s=current(),list=[...(s[key]||[])],item=state().items.find(x=>x.id===r.statement)
   if(key==='readings'&&!r.original)r.original=item?.excerpt||item?.headline
   if(key==='places'&&item)r.source=item.source
   list[index===''?list.length:+index]=r
   return save({...s,[key]:list})
 }
 return {body,ribbon,act,submit}
}
