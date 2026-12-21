// The country pack is shared by Studies. The active comparison is local to this widget.
export function economy(pack,w,helpers,tab){
 const {e,href,source,button,numeric,hasMap}=helpers
 const d=pack.countries?.[w.country]
 if(!d)return '<p>Edit this widget to select a cached country. Missing countries require a dated observation pack.</p>'
 const sections=[...new Set(d.cards.map(c=>c.section)),'Companies']
 if(!sections.includes(tab))tab=sections[0]
 const cards=d.cards.filter(c=>c.section===tab)
 const bars=rows=>{
  const max=Math.max(...rows.map(r=>Math.abs(r[1])),1)
  return rows.map(([k,v])=>`<div class="ei-bar"><span>${e(k)}</span><i><b class="${v<0?'loss':''}" style="width:${100*Math.abs(v)/max}%"></b></i><strong>${numeric(v)}</strong></div>`).join('')
 }
 const cite=c=>{
  const [name,url,edition]=d.sources[c.source]
  return `<small>${href(url,name)} · ${e(edition)}</small>`
 }
 const chart=c=>`<section><h4>${e(c.title)}</h4><small>${e(c.period)} · ${e(c.unit)}</small>
  ${bars(c.rows)}<p>${e(c.note)}</p>${cite(c)}</section>`
 const history=cards.filter(c=>c.title==='Merchandise trade')
 function timeline(){
  const rows=history.map(c=>[c.period,c.rows[0][1]-c.rows[1][1]])
  return `<section><h4>Exports less imports</h4><small>${e(history[0].unit)} · derived</small>${bars(rows)}
   <p>Bars show magnitude. Negative balances indicate deficits.</p>
   <table><thead><tr><th>Period</th><th>Exports</th><th>Imports</th></tr></thead>
    <tbody>${history.map(c=>`<tr><td>${e(c.period)}</td><td>${numeric(c.rows[0][1])}</td><td>${numeric(c.rows[1][1])}</td></tr>`).join('')}</tbody></table></section>`
 }
 function firms(){
  const groups=new Map()
  for(const c of d.companies){
   if(!groups.has(c.place))groups.set(c.place,[])
   groups.get(c.place).push(c)
  }
  return `<p>${hasMap?button('map','Explore mapped evidence ↑'):''} Selected projects by place · group origin can differ from the immediate investor. Open a name for stage and disclosure.</p>
  <div class="ei-grid">${[...groups].sort(([a],[b])=>a.localeCompare(b)).map(([place,list])=>`
   <section><h4>${e(place)}</h4>${list.map(c=>`<details><summary>${e(c.name)} · ${e(c.origin)}</summary>
   <small>${e(c.parent)} · ${e(c.sector)}</small><p><b>${e(c.status)}</b> · ${e(c.date)}<br>${e(c.note)}</p>
   ${href(c.url,'Source disclosure')} · ${button('sector','Compare inflows',sections[0])}</details>`).join('')}</section>`).join('')}</div>`
 }
 const production=cards.filter(c=>c.title==='Production index')
 const trend=production.length?`<section><h4>Manufacturing production</h4>
  <small>Quarterly index · reported levels</small>
  ${bars(production.map(c=>[c.period,c.rows[0][1]]))}
  <p>${e(production[0].note)}</p>${cite(production[0])}</section>`:''
 const cpi=pack.series?.find(x=>x.code==='FP.CPI.TOTL.ZG')
 const inflation=Object.entries(cpi?.values[d.country]||{}).filter(x=>Number.isFinite(x[1])).at(-1)
 const fx=pack.fx?.[0]
 const kpis=d.cards.filter(c=>c.title==='Employment'||c.title==='Capacity utilization')
 const metric=(name,value,when,url)=>`<div><small>${e(name)}</small><strong>${numeric(value)}</strong>${href(url,when)}</div>`
 return `<div class="ei-head">
 ${fx?.values[d.currency]?metric(d.currency+' per USD',fx.values[d.currency],fx.day,fx.url):''}
 ${inflation?metric('CPI change · %',inflation[1],inflation[0],cpi.url):''}
 ${kpis.map(c=>metric(c.rows[0][0]+' · '+c.unit,c.rows[0][1],c.period,d.sources[c.source][1])).join('')}</div>
 <small>${e(d.country)} · historical snapshot · captured ${e(d.at)} · FX ${e(fx?.at)} · CPI ${e(cpi?.at)}</small>
 <div class="rd-controls">${sections.map(s=>button('sector',s,s,s===tab?'rd-on':'rd-link')).join('')}</div>
 ${tab==='Companies'?firms():`<div class="ei-grid">${tab==='History'&&history.length?timeline():''}${trend}${cards.filter(c=>!production.includes(c)).map(chart).join('')}</div>`}
 <div class="ei-links"><b>Read the evidence</b> ${d.refs.map(id=>button('place',source(id)?.title||'Source',id)).join(' · ')}</div>
 <small>${e(d.gaps)} Bars compare magnitudes within each panel.</small>`
}
