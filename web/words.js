// Resolve only the neighbourhood under the pointer. No article-wide token decoration.
export function definitions({api,e,modal,btn}){
 const selector='.lg-voice .lg-o,.lg-pass .lg-o,.rd-panel p[lang],.rd-script,.pp-copy,.atlas-line,blockquote mark,.modalbody pre,.passage q'
 const bubble=document.createElement('div')
 bubble.className='word-tip'
 bubble.setAttribute('role','dialog')
 bubble.setAttribute('aria-label','Local definitions')
 bubble.hidden=true
 let timer,serial=0,pinned=false,last,active
 const cache=new Map(),breakers=new Map()
 const delay=()=>Number(localStorage.getItem('vox-delay')??350)
 function close(){
  clearTimeout(timer)
  serial++
  pinned=false
  last=null
  active=null
  bubble.hidden=true
  CSS.highlights?.delete('vox-word')
 }
 function language(el,text){
  const given=el.closest('[lang]:not(html)')?.lang
  if(given&&/^[a-z]{2,3}(-[a-z0-9]+)*$/i.test(given))return given.toLowerCase().split('-')[0]
  return /[ก-๛]/.test(text)?'th':/[ぁ-ヿ]/.test(text)?'ja':/[一-鿿]/.test(text)?'zh':'en'
 }
 function target(node,index){
  const el=node.parentElement.closest(selector)
  if(!el||!node.length)return
  const text=node.data,lang=language(el,text.slice(Math.max(0,index-50),index+50))
  if(!breakers.has(lang)){
   if(breakers.size>=20)breakers.clear()
   breakers.set(lang,new Intl.Segmenter(lang,{granularity:'word'}))
  }
  let base=Math.max(0,index-55)
  if(base&&/[\uDC00-\uDFFF]/.test(text[base]))base--
  const part=text.slice(base,index+56)
  const word=breakers.get(lang).segment(part).containing(index-base)
  if(!word?.isWordLike)return
  const offset=n=>Array.from(part.slice(0,n)).length
  const data={lang,text:part,at:offset(index-base),start:offset(word.index),end:offset(word.index+word.segment.length)}
  return {el,node,base,index,data,from:base+word.index,to:base+word.index+word.segment.length}
 }
 function position(r){
  const box=r.getBoundingClientRect(),height=bubble.offsetHeight
  bubble.style.left=Math.max(8,Math.min(innerWidth-bubble.offsetWidth-8,box.left))+'px'
  bubble.style.top=Math.max(6,Math.min(innerHeight-height-6,box.bottom+height+8<innerHeight?box.bottom+5:box.top-height-5))+'px'
 }
 async function show(t,lock){
  const ticket=++serial
  pinned=lock
  const {el,node,base,data,index}=t
  const key=JSON.stringify(data)
  let matches=cache.get(key)
  if(!matches){
   try{matches=await api('word-lookup',data)}catch{if(ticket===serial)close();return}
   if(cache.size>=128)cache.delete(cache.keys().next().value)
   cache.set(key,matches)
  }
  if(ticket!==serial||!node.isConnected)return
  const {term,reading,meaning,context,statement}=el.dataset
  const start=term?node.data.lastIndexOf(term,index):-1
  const local=start>=0&&start+term.length>index
  const units=i=>base+Array.from(data.text).slice(0,i).join('').length
  const r=new Range(),m=matches[0]
  r.setStart(node,local?start:units(m.start))
  r.setEnd(node,local?start+term.length:units(m.end))
  if(CSS.highlights)CSS.highlights.set('vox-word',new Highlight(r))
  active=t
  const items=local?[{term,reading,english:meaning,context,statement},...matches.filter(x=>x.term!==term||x.resource)]:matches
  const item=(x,i,full=false)=>`<section><b dir="auto">${e(x.term)}</b> <em>${e(x.reading)}</em>
    <div>${e(x.english||(x.senses?.length?'Dictionary senses':'No cached definition'))}</div>
    ${x.context?'<p>'+e(x.context)+'</p>':''}
    ${x.senses?.length?'<div>'+e(x.senses.slice(0,full?12:2).join(' · '))+'</div>':''}
    <small>${e(x.statement?'Passage interpretation · provisional':[x.resource,x.license,x.basis].filter(Boolean).join(' · ')||'Segmentation only')}</small>
    ${full?e(x.ref):`<button type="button" data-save="${i}">Save</button>${x.lexeme?btn('l-lexeme','Read the cultural explanation',x.lexeme,'rd-link'):''}`}</section>`
  bubble.innerHTML=`<div><small>${e(data.lang)} · verify reading and sense</small><button type="button" data-dismiss>Close</button></div>
    ${items.map((x,i)=>item(x,i)).join('')}
    <footer><button type="button" data-detail>Full definition</button>${btn('p-book','Cultural Lexicon','','rd-link')}</footer>`
  ;(el.closest('dialog')||document.body).append(bubble)
  bubble.hidden=false
  position(r)
  bubble.onclick=async ev=>{
   const b=ev.target.closest('button')
   pinned=true
   if(!b)return
   if(b.hasAttribute('data-dismiss'))return close()
   if(b.hasAttribute('data-detail')){
    close()
    if(local)return el.closest('.rd-copy').querySelector('.rd-word').click()
    return modal('Local dictionary',items.map((x,i)=>item(x,i,true)).join('')+'<p>Candidate senses · verify against this passage.</p>'+btn('p-book','Cultural Lexicon','','outline'))
   }
   if(b.dataset.save!==undefined){
    const x=items[+b.dataset.save]
    try{
     await (x.lexeme?api('lang-save',{id:x.lexeme}):x.statement?api('regional-save',{id:x.statement}):api('word-save',{term:x.term,lang:data.lang}))
     b.textContent='Saved'
    }catch{b.textContent='Retry'}
   }else close()
  }
 }
 function locate(ev){
  const r=document.caretRangeFromPoint?.(ev.clientX,ev.clientY)
  const p=r?null:document.caretPositionFromPoint?.(ev.clientX,ev.clientY)
  const node=r?.startContainer||p?.offsetNode
  if(node?.nodeType!==3)return
  return target(node,Math.min(node.length-1,r?.startOffset??p.offset))
 }
 document.addEventListener('pointermove',ev=>{
  if(pinned||ev.pointerType==='touch'||bubble.contains(ev.target)||delay()<0)return
  const t=ev.target.closest(selector)&&locate(ev)
  if(t&&last?.node===t.node&&last.from===t.from&&(!['ja','zh','yue'].includes(t.data.lang)||last.index===t.index))return
  if(!t&&!last)return
  clearTimeout(timer)
  last=t
  serial++
  timer=t?setTimeout(()=>show(t,false),delay()):setTimeout(close,180)
 })
 bubble.onpointerenter=()=>clearTimeout(timer)
 bubble.onpointerleave=()=>{if(!pinned){last=null;timer=setTimeout(close,230)}}
 document.addEventListener('click',ev=>{
  if(bubble.contains(ev.target))return
  const t=ev.target.closest(selector)&&locate(ev)
  close()
  if(t){
   ev.stopPropagation()
   const selected=window.getSelection()
   if(!selected.isCollapsed&&selected.anchorNode===t.node&&selected.focusNode===t.node&&selected.toString().length<=128){
    const text=selected.toString(),from=Math.min(selected.anchorOffset,selected.focusOffset)
    Object.assign(t,{base:from,from,to:from+text.length,index:from,data:{text,at:0,start:0,end:Array.from(text).length,lang:t.data.lang}})
   }
   show(t,true)
  }
 },true)
 document.addEventListener('keydown',ev=>{
  if(ev.key==='Escape'&&!bubble.hidden){
   ev.preventDefault()
   ev.stopPropagation()
   const el=active?.el
   close()
   el?.focus({preventScroll:true})
   return
  }
  if(!ev.target.matches(selector))return
  if(ev.key==='Tab'&&active&&pinned&&!ev.shiftKey){ev.preventDefault();bubble.querySelector('button').focus();return}
  if(!['Enter','ArrowRight','ArrowLeft'].includes(ev.key))return
  ev.preventDefault()
  const walk=document.createTreeWalker(ev.target,NodeFilter.SHOW_TEXT)
  const nodes=[]
  while(walk.nextNode())nodes.push(walk.currentNode)
  const prev=active?.el===ev.target?active:null,back=ev.key==='ArrowLeft'
  if(back)nodes.reverse()
  for(const node of nodes.slice(prev?nodes.indexOf(prev.node):0)){
   const first=node===prev?.node?(back?prev.from-1:prev.to):back?node.length-1:0
   for(let i=first;i>=0&&i<node.length;i+=back?-1:1){
    const t=target(node,i)
    if(t){close();show(t,true);return}
   }
  }
 })
 document.addEventListener('scroll',ev=>{if(!bubble.contains(ev.target))close()},true)
 window.addEventListener('resize',close)
 document.querySelector('dialog').addEventListener('close',close)
 const prepare=node=>{
  if(node.nodeType!==1||node.classList.contains('atlas-map')||bubble.contains(node))return
  for(const el of [node,...node.querySelectorAll(selector)]){
   if(el.matches(selector)&&!el.closest('button,a')){
    el.tabIndex=0
    el.setAttribute('aria-keyshortcuts','Enter ArrowRight ArrowLeft')
   }
  }
 }
 new MutationObserver(records=>records.forEach(r=>r.addedNodes.forEach(prepare))).observe(document.body,{childList:true,subtree:true})
 prepare(document.body)
 document.addEventListener('change',ev=>{
  if(ev.target.name==='word-delay')localStorage.setItem('vox-delay',ev.target.value)
 })
}
