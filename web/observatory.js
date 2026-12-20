// Research plans are local. Only explicit actions contact the installed laboratory.
export function observatory(ui){
 const {api,btn,icon,e,link,date,form,field,select,ta,check,modal,notify,empty,queryString}=ui
 const $=sel=>document.querySelector('dialog '+sel)
 const localDate=v=>v?new Date(v).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'}):'Undated'
 const jump=data=>ui.go('observatory',data)
 const open=(id,revision)=>jump({id,revision})
 const b=(a,label,v='',cls='outline')=>btn('o-'+a,label,v,cls)
 const panel=(title,html,cls='')=>`<section class="o-box ${cls}"><h3>${e(title)}</h3>${html}</section>`
 const chip=v=>`<span class="o-chip">${e(v)}</span>`
 const entries=(obj,keys)=>`<dl>${Object.entries(keys).map(([k,label])=>obj[k]?`<dt>${e(label)}</dt><dd>${e(obj[k])}</dd>`:'').join('')}</dl>`
 const num=n=>Number(n).toLocaleString('en-US',{maximumSignificantDigits:5})
 const table=(head,rows)=>`<div class="o-table"><table><thead><tr>${head.map(x=>`<th>${e(x)}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
 const facts={population:'Population or geography',period:'Study period',frequency:'Observation frequency',assumptions:'Assumptions',confounders:'Potential confounders',method:'Method and benchmark'}
 const prediction={event:'Event or variable',direction:'Direction and magnitude',condition:'Conditions',horizon:'Horizon',expiry:'Expiry',criteria:'Resolution criteria',dataset:'Applicable data',resolution:'Review or resolution',reference:'Resolution source'}
 const fields={mechanism:'Proposed mechanism',...facts,missing:'Missing evidence',conclusion:'Current interpretation',limitations:'Limitations',next:'Open questions and next test',notes:'Private notes'}
 const methods={query:['line','table','bars'],distribution:['boxes','histogram','summary'],association:['heatmap','scatter'],ols:['coefficients','scatter','residuals','fitted'],rolling_r:['line','table'],window:['line','table'],offsets:['lags']}
 const titles={query:'Series comparison',distribution:'Distribution',association:'Correlation',ols:'Linear regression · response last',rolling_r:'Rolling correlation',window:'Trailing statistic',offsets:'Lead and lag'}
 let current,info,review
 const study=id=>/^std_[a-zA-Z0-9_]+$/.test(id)?link('http://127.0.0.1:9035/composer/#study='+id,'Open Study in Econoland'):e(id)
 const title=(s,t)=>`<div class="o-sky"><small>${e(s)}</small><h1>${e(t)}</h1></div>`
 function catalogue(d,f){
  const forecast=f.kind==='forecast'
  return title('Vox  /  Observatory','Research observatory')+
    `<div class="row wrap o-switch">${b('list','Questions · '+d.questions,'question',!forecast?'primary':'outline')}${b('list','Forecasts · '+d.forecasts,'forecast',forecast?'primary':'outline')}
     <small>${d.runs} laboratory returns</small><div class="spacer"></div>
     ${forecast?b('forecast','Track prediction'):b('start',icon('plus',15)+'New question')}</div>
     <form data-name="o-filter" class="row"><input type="hidden" name="kind" value="${forecast?'forecast':'question'}"><input aria-label="Find a research title" name="term" type="search" value="${e(f.term)}" placeholder="Find a title"><button class="outline">Find</button></form>
     ${forecast?'<p>Retrospective examples were selected after publication. Recorded probabilities require explicit source support. No rankings.</p>':''}
     <div class="o-grid">${d.items.map((r,i)=>`<article class="o-box">
      <div class="row wrap"><small>${String(i+1+d.offset).padStart(2,'0')} / ${e(r.timing||r.level)}</small><div class="spacer"></div>${chip(r.status)}</div>
      ${b('open',e(r.title),r.id,'o-head')}
      ${forecast?`<p>${e(r.speaker||'Unattributed')} · ${e(r.direction)}</p>${r.expiry?`<small>Horizon · ${date(r.expiry)}</small>`:''}${r.resolution?`<p>${e(r.resolution)}</p>`:''}`:''}
      ${r.finding?`<p>${e(r.finding)}</p>`:''}
      ${r.missing||r.next?`<small>Still needed</small><p>${e(r.missing||r.next)}</p>`:''}
      <footer>${r.sources} cited · ${r.runs} returned · v${r.revision} · ${localDate(r.updated)}</footer></article>`).join('')}</div>
     ${d.items.length?'':empty('Open a statement or select a source passage when creating a record.')}
     <div class="row">${d.offset?b('page','Previous',d.offset-40):''}${d.offset+40<d.total?b('page','Next',d.offset+40):''}</div>`
 }
 function detail(bundle){
  const {document:q,history,findings,evidence}=bundle
  const forecast=q.kind==='forecast', latest=q.revision===history[0].revision
  const citations=evidence.map(r=>`<div class="o-source">
    ${btn('evidence',e(r.headline)+' ↗',r.id,'textlink')}
    <div>“${e(r.quote)}”</div><small>${e(r.name||'Unattributed')}${r.uncertain?' ?':''} · ${e(r.published||'Undated')} · ${e(r.title)}</small>
    ${r.url&&/^https?:\/\//i.test(r.url)?link(r.url):''}<p>${e(r.explanation)}</p></div>`).join('')
  const received=findings.map(r=>`<div class="o-return"><div class="row wrap">${chip(r.level)} ${r.verdict?chip(r.verdict):''}<small>Plan v${r.revision}</small></div>
   <p>${e(r.finding)}</p><div class="row wrap">${b('result','Inspect results',r.id,'primary')} ${study(r.study)}</div></div>`).join('')
  const inventory=table(['Variable','Unit','Definition','Data and availability'],q.variables.map(v=>[e(v.name),e(v.unit),e(v.definition),e(v.dataset)+' · '+e(v.availability)+`<code>${e(v.series)}</code>`]))
  return `<div class="row wrap">${b('list','← '+(forecast?'Forecasts':'All questions'),q.kind,'textlink')}<div class="spacer"></div>
    ${latest?b('edit',forecast?'Review forecast':'Revise question',q.id):b('open','Current revision',q.id)}
    ${forecast?'':b('export','Research package')+b('import','Import result')}
    ${!forecast&&latest&&q.tests.length&&!findings.some(r=>r.revision===q.revision)?b('run',bundle.reuse?'Refresh data':'Run in Econoland','',bundle.reuse?'outline':'primary'):''}</div>
    ${title((forecast?q.timing+' forecast':'Research question')+' / revision '+q.revision,q.title)}
    <div class="row wrap">${chip(q.status)} ${chip(q.level)} <small>${localDate(q.at)}</small></div><p class="o-desc">${e(q.description)}</p>
    ${latest?'':'<p class="notice">Historical revision. Results below belong to plans up to this version and may have arrived later.</p>'}
    <div class="o-page"><div>
    ${forecast?panel('Original prediction',citations+`<p>Recorded ${e(q.recorded)} · ${q.probability==null?'No explicit probability recorded':e(q.probability*100)+'% stated probability'}</p>`+entries(q,prediction)):''}
    ${received?panel('Returned evidence',received,'o-findings'):''}
    ${q.hypotheses.length?panel('Competing explanations',q.hypotheses.map((h,i)=>`<div class="o-hyp"><b>H${i+1}</b><span>${e(h)}</span></div>`).join('')+entries(q,{mechanism:fields.mechanism})):entries(q,{mechanism:fields.mechanism})}
    ${forecast?'':panel('Design and measurement',entries(q,facts)+(q.variables.length?inventory:'')+
      q.tests.map((t,i)=>`<details><summary>${i+1} · ${e(t.title)}</summary><p>${e(t.description)}</p><code>${e(JSON.stringify(t,null,2))}</code></details>`).join(''))}
    ${forecast?'':panel('Source evidence · '+q.statements.length,citations)}
    </div><div>
    ${panel('Open issues',entries(q,{missing:fields.missing,limitations:fields.limitations,next:fields.next})+(!q.next&&!q.limitations&&!q.missing?'<small>None recorded</small>':''),'o-gaps')}
    ${(q.conclusion&&!findings.some(r=>r.finding===q.conclusion))||q.notes?panel('Research notes',entries(q,{conclusion:fields.conclusion,notes:fields.notes})):''}
    ${q.threads.length?panel('Original arguments',q.threads.map(t=>`<div class="o-source">${btn('m-open',e(t.explanation)+' →',t.map,'textlink')}<p>${e(t.question)}</p><small>${e(t.title)} · v${t.version}</small></div>`).join('')):''}
    ${panel('Revision history',history.map(h=>`<div class="o-history">${b('revision','v'+h.revision+' · '+e(h.status),h.revision,'textlink')}<small>${localDate(h.at)}</small><p>${e(h.reason||'Original record')}</p></div>`).join(''))}
    </div></div>`
 }
 async function view(f){
  const d=await api((f.id?'research?':'observatory?')+queryString(f.id?{id:f.id,revision:f.revision}:{kind:f.kind,q:f.term,offset:f.offset}))
  current=f.id?d:null
  if(!f.id)info={...d,filters:f}
  return `<div class="o">${f.id?detail(d):catalogue(d,f)}</div>`
 }

 function metrics(t){
  const warnings=t.warnings||[]
  return `<section class="o-source"><h3>${e(t.spec.title)}</h3><small>${e(t.instrument)} · n = ${e(t.n??'see Study')}</small>
   <p>${e(t.spec.description)}</p>${table(['Measure','Estimate','Unit','Interval'],t.metrics.map(m=>[
    e(m.label),num(m.value),e(m.unit),m.interval?m.interval.map(num).join(' to '):'—']))}
    ${warnings.length?`<details><summary>${warnings.length} laboratory cautions</summary>${warnings.map(x=>`<p>${e(x)}</p>`).join('')}</details>`:''}
    <details><summary>Calculation and inputs</summary><code>${e(JSON.stringify({...t,metrics:undefined,warnings:undefined},null,2))}</code></details></section>`
 }
 async function showResult(id){
  const [v,meta]=await Promise.all([api('result?id='+encodeURIComponent(id)),settings()])
  review=v
  const r=v.package
  modal('Laboratory return',`<div class="o"><div class="row wrap">${chip(r.level)} ${study(r.study)} ${b('download','Save result')}</div>
   <small>${e(r.investigation)} · ${e(r.run)} · Study v${e(r.study_version)} · ${localDate(r.completed)}</small>
   <p>${e(r.finding)}</p>${entries(r,{uncertainty:'Uncertainty',limitations:'Limits',scope:'Scope',operator:'Operator',laboratory:'Instrument library'})}
   ${v.reviews.length?`<details open><summary>Interpretation history · ${v.reviews.length}</summary>
   ${v.reviews.map(x=>`<p>${chip(x.verdict)} ${localDate(x.at)} · ${e(x.note)}</p>`).join('')}</details>`:''}
   <details><summary>Datasets and original sources · ${r.datasets.length}</summary>${r.datasets.map(d=>`<div class="o-source">${/^https?:\/\//i.test(d.source)?link(d.source,d.name):e(d.name)}<p>${e(d.description||d.transformation)}</p><code>${e(d.version)} ${e(d.retrieval)} ${e(d.series)}</code></div>`).join('')}</details>
   ${r.analyses.map(metrics).join('')}
   <h3>Append an interpretation</h3>
   ${form('o-review',select('Reading of the evidence','verdict',meta.verdicts,'inconclusive',null)+ta('Explain which claim this changes and why','note','',3,'required'),'Append interpretation')}</div>`,'wide')
 }
 async function download(path,name){
  // Keep the server's literal numbers. Parsing then serializing changes 1.0 to 1.
  const response=await fetch('/api/'+path)
  if(!response.ok)throw Error((await response.json()).error)
  const a=document.createElement('a')
  a.href=URL.createObjectURL(await response.blob())
  a.download=name+'.json';a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1200)
 }
 let draft,chosen,series
 const settings=()=>info||api('observatory')
 const wrap=(kind,html)=>`<fieldset class="o-${kind}">${html}${b('remove','Remove','','textlink')}</fieldset>`
 const variable=(v={})=>wrap('variable',field('Variable','name',v.name,'text','required')+
   field('Unit','unit',v.unit)+ta('Measurement definition','definition',v.definition,2)+
   field('Dataset','dataset',v.dataset)+field('Econoland series ID','series',v.series)+
   field('Availability','availability',v.availability||'needed'))
 const displays=method=>methods[method]||[]
 function instrument(t={}){
  const method=t.method||'query'
  return wrap('test',field('Test title','title',t.title,'text','required maxlength="140"')+
    select('Instrument','method',Object.entries(titles),method,null)+select('Display','display',displays(method),t.display,null)+
    field('Series IDs in order, separated by commas','items',t.items?.join(', '),'text','required')+
    field('From','from',t.from,'date')+field('Through','to',t.to,'date')+
    ta('Comparison and expected interpretation','description',t.description,2)+
    field('Optional settings as JSON','params',JSON.stringify(t.params||{}))+
    check('Use full width','wide',t.wide))
 }
 document.addEventListener('change',ev=>{
   const el=ev.target
   if(el.matches('.o-test select[name=method]')){
    el.closest('fieldset').querySelector('[name=display]').innerHTML=displays(el.value).map(k=>`<option>${k}</option>`).join('')
   }
 })
 const sourceRow=r=>`<label class="checkbox"><input type="checkbox" name="source" value="${e(r.id)}" checked><span>${e(r.headline)} · ${e(r.name)}<br>“${e(r.quote)}”</span></label>`
 const section=(label,html,on=false)=>`<details ${on?'open':''}><summary>${e(label)}</summary>${html}</details>`
 const groupFields=(q,labels)=>Object.entries(labels).map(([k,l])=>k==='expiry'?field(l,k,q[k],'date'):ta(l,k,q[k],2,['event','criteria'].includes(k)?'required':'')).join('')
 async function editor(q,sources=[]){
  const meta=await api('observatory')
  draft=q;chosen=[...(q.threads||[])]
  for(const t of meta.threads){
    if(!chosen.some(x=>x.map===t.map&&x.thread===t.thread))chosen.push(t)
  }
  const forecast=q.kind==='forecast'
  const sourcePicker=`<div id="o-origins">${sources.map(sourceRow).join('')}</div>
   <div class="row">${field('Find original statements','lookup')}${b('lookup','Search')}</div><div id="o-matches"></div>`
  modal(q.id?'Append revision':forecast?'Track a prediction':'Form a research question',
    form('o-save',`<div class="o o-editor">${field('Title','title',q.title,'text','required maxlength="200"')}
    ${forecast&&q.id?`<p>Original passage · “${e(sources[0].quote)}”</p>`:sourcePicker}
    ${ta('Description','description',q.description,2)}
    ${select('Status','status',forecast?meta.predictions:meta.states,q.status,null)}
    ${select('Evidence level','level',meta.levels,q.level||(forecast?'source assertion':'unresolved hypothesis'),null)}
    ${forecast?
      select('Recording','timing',q.id?[q.timing]:['retrospective','prospective'],q.timing,null)+
      groupFields(q,prediction)+field('Explicit probability from 0 to 1 · leave blank if unstated','probability',q.probability??'','number','min="0" max="1" step="any"')+
      check('The original percentage is an explicit event probability','confirmed',q.probability!=null):
      ta('Competing explanations · one per line','hypotheses',q.hypotheses?.join('\n'),3)+ta(fields.mechanism,'mechanism',q.mechanism,2)+
      section('Study design',groupFields(q,facts))+
      section('Variables and laboratory tests',`<p>Use existing Econoland series or describe a missing observation. Tests are optional.</p>
       <div class="row">${field('Find local Econoland series','seriesSearch')}${b('series','Look up')}</div><div id="o-series"></div>
       <div id="o-inventory">${(q.variables||[]).map(variable).join('')}</div>${b('variable','Add variable')}
       <p>Enter up to six IDs in each test. For correlation use {"metric":"spearman"} for ranks, or leave {} for defaults. Use {"window":12} for a trailing year of monthly data.</p>
       <div id="o-tests">${(q.tests||[]).map(instrument).join('')}</div>${b('test','Add test')}${b('use','Use listed series in last test')}`)}
    ${section('Connect to argument maps',chosen.map((x,i)=>`<label class="checkbox"><input type="checkbox" name="thread" value="${i}" ${i<(q.threads?.length||0)?'checked':''}>${e(x.map)} · ${e(x.name||x.explanation)} · v${x.version}</label>`).join(''))}
    ${section('Gaps, conclusions and notes',groupFields(q,{missing:fields.missing,limitations:fields.limitations,conclusion:fields.conclusion,next:fields.next,notes:fields.notes}))}
    ${q.id?ta('What changed?','reason','',2,'required'):''}</div>`,q.id?'Save revision':'Save record'),'wide')
 }
 function unpack(f){
  const data=new FormData(f),q={...draft}
  for(const k of ['title','status','level','description','timing','probability','reason',...Object.keys(fields),...Object.keys(prediction)]){
   const el=[...f.elements].find(x=>x.name===k&&!x.closest('fieldset'))
   if(el)q[k]=el.value.trim()
  }
  q.confirmed=data.has('confirmed')
  if(!q.id||q.kind!=='forecast')q.statements=data.getAll('source')
  q.threads=data.getAll('thread').map(i=>chosen[Number(i)])
  q.hypotheses=(data.get('hypotheses')||'').split('\n').map(v=>v.trim()).filter(Boolean)
  const fieldsOf=cls=>[...f.querySelectorAll(cls)].map(set=>Object.fromEntries([...set.querySelectorAll('[name]')].map(x=>[x.name,x.type==='checkbox'?x.checked:x.value.trim()])))
  q.variables=fieldsOf('.o-variable')
  q.tests=fieldsOf('.o-test').map(t=>({...t,items:t.items.split(',').map(x=>x.trim()).filter(Boolean),params:JSON.parse(t.params||'{}')}))
  return q
 }

 async function act(a,v,button){
  const q=current?.document
  switch(a){
   case 'o-list':return jump({kind:v})
   case 'o-page':return jump({...info.filters,offset:Number(v)})
   case 'o-open':return open(v)
   case 'o-revision':return open(q.id,v)
   case 'o-start':case 'o-forecast':{
    const r=v?await api('statement?id='+encodeURIComponent(v)):null
    return editor({kind:a==='o-start'?'question':'forecast',title:r?.headline||''},r?[r]:[])
   }
   case 'o-attach':{
    const index=await api('observatory')
    if(!index.items.length)return notify('Create a question before adding evidence.')
    modal('Add to a question',form('o-attach',select('Question','question',index.items.map(x=>[x.id,x.title]),'',null)+
      '<input name="origin" type="hidden" value="'+e(v)+'">'+ta('How does this source affect the argument?','reason','',3,'required'),'Append evidence'))
    return
   }
   case 'o-edit':return editor(q,current.evidence)
   case 'o-lookup':{
    const matches=$('#o-matches')
    const rows=await api('search?'+queryString({q:$('[name=lookup]').value,limit:12}))
    matches.innerHTML=rows.items.map(r=>b('choose',e(r.headline)+' · '+e(r.name),r.id,'textlink')).join('')||empty('No matching statements.')
    return
   }
   case 'o-choose':{
    const found=$('#o-origins')
    const r=await api('statement?id='+encodeURIComponent(v))
    if(draft.kind==='forecast')found.innerHTML=''
    const old=[...found.querySelectorAll('input')].find(x=>x.value===v)
    if(old)old.checked=true
    else found.insertAdjacentHTML('beforeend',sourceRow(r))
    $('#o-matches').innerHTML=''
    return
   }
   case 'o-remove':return button.closest('fieldset').remove()
   case 'o-variable':return $('#o-inventory').insertAdjacentHTML('beforeend',variable())
   case 'o-series':{
    const out=$('#o-series')
    button.disabled=true
    try{
     series=await api('lab-search',{q:$('[name=seriesSearch]').value})
     out.innerHTML=series.map((r,i)=>b('add',e(r.title)+' · '+e(r.frequency)+' · '+e(r.unit)+(r.synthetic?' · synthetic':''),i,'textlink')).join('')||empty('No local series found.')
    }finally{button.disabled=false}
    return
   }
   case 'o-add':{
    const r=series[v]
    $('#o-inventory').insertAdjacentHTML('beforeend',variable({name:r.title,unit:r.unit,definition:r.description?.slice(0,640),dataset:r.dataset_id,series:r.series_id,availability:(r.synthetic?'synthetic':'available')+' · '+r.first_period_end+' to '+r.last_period_end}))
    button.disabled=true
    return
   }
   case 'o-test':return $('#o-tests').insertAdjacentHTML('beforeend',instrument())
   case 'o-use':{
    const items=$('#o-tests fieldset:last-child [name=items]')
    if(!items)throw Error('Add a test first.')
    items.value=[...$('#o-inventory').querySelectorAll('[name=series]')].map(x=>x.value).filter(Boolean).join(', ')
    return
   }
   case 'o-export':return modal('Research package',form('o-export','<p>Includes the saved design, original references and test specifications. Private notes stay here. Review the contents before sharing.</p>'+check('Include exact excerpts where I have permission','quotes'),'Save plan'))
   case 'o-import':return modal('Attach a result',form('o-import','<p>Choose a local vox-result/1 file from a saved revision of this question. Verify its origin first.</p><input type="file" name="package" accept=".json" required>','Check and attach'))
   case 'o-run':return modal('Create a local investigation',form('o-run',`<p>Send v${q.revision} and ${q.tests.length} saved tests to the installed Econoland workspace. A new revision can create another Study. Existing returns stay available.</p>${current.reuse?`<p>Plan v${current.reuse.revision} already has these tests. Only refresh if the underlying data changed.</p>${check('I need a new data vintage','new_data')}`:''}${check('Create a Study and Investigation with these series','confirmed')}`,'Run tests'))
   case 'o-result':return showResult(v)
   case 'o-download':return download('result?file=1&id='+encodeURIComponent(review.id),review.id)
  }
 }
 async function submit(name,data,f){
  const q=current?.document
  if(name==='o-filter')return jump(data)
  if(name==='o-attach'){
   const {document:d}=await api('research?id='+encodeURIComponent(data.question))
   if(d.statements.includes(data.origin))return open(d.id)
   await api('research-save',{...d,statements:[...d.statements,data.origin],reason:data.reason})
   return open(d.id)
  }
  if(name==='o-save'){
   const row=await api('research-save',unpack(f))
   return open(row.id)
  }
  if(name==='o-review'){
   await api('result-review',{...data,id:review.id,revision:review.reviews.length})
   await open(q.id)
   return showResult(review.id)
  }
  const id=q.id,revision=q.revision
  if(name==='o-export'){
   await download('research-plan?'+queryString({id,revision,quotes:data.quotes?'1':''}),id+'-v'+revision)
   return document.querySelector('dialog').close()
  }
  let receipt
  if(name==='o-import'){
   if(data.package.size>1500000)throw Error('Choose a return under 1.5 MB.')
   const raw=await data.package.text()
   const r=JSON.parse(raw)
   if(r.research!==id)throw Error('This file belongs to another question.')
   const response=await fetch('/api/result-import',{method:'POST',headers:{'Content-Type':'application/json'},body:raw})
   receipt=await response.json()
   if(!response.ok)throw Error(receipt.error)
  }else{
   if(!data.confirmed)throw Error('Confirm creation in the local workspace first.')
   receipt=await api('lab-run',{id,revision,confirmed:true,new_data:!!data.new_data})
  }
  await open(id)
  return showResult(receipt.id)
 }
 return {view,act,submit}
}
