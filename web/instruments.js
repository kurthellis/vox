// Research instruments. An instrument is one capability with three presentations: a full workspace,
// a widget inside a Study, and a contextual tool opened from a person, place, tag or passage.
// Each one declares the canonical data it reads, the queries it runs and the selections it emits
// and accepts. docs/INSTRUMENTS.md describes the contracts.
export const instruments={
 biography:{title:'Biography',icon:'people',status:'instrument',
  summary:'Who a person or institution is, where their authority comes from and what the evidence says.',
  widgets:['biography'],workspace:'biography',context:['person','institution','tag','place'],
  reads:['entity','claim','evidence','tag','place_ref','appraisal','statement'],
  queries:['kb-entities','kb-entity','kb-network','kb-tag','kb-compare','kb-places'],
  accepts:['place','region','area','country','tag','entity'],emits:['entity','tag','place']},
 quant:{title:'Quant',icon:'chart',status:'first measures',
  summary:'Counts over the selected records with the denominator and the missing values stated.',
  widgets:['quant','heatmap','cohorts','coverage','balance','economy','markets','industry'],workspace:'observatory',context:['tag','statement'],
  reads:['entity','claim','tag','observation'],queries:['kb-quant','search','lab-run'],
  accepts:['place','region','area','country','tag','entity'],emits:['country','tag','entity']},
 cartography:{title:'Cartography',icon:'globe',status:'instrument',
  summary:'Maps of documented associations, indicators, terrain, water, infrastructure and land, from the shared geographic library.',
  widgets:['cartography','geo'],workspace:'cartography',context:['place','person','institution','tag'],
  reads:['place_ref','place_link','claim','study.places','geo-catalog'],
  queries:['geo-catalog','geo-associations','geo-links','geo-place','geo-values','geo-query','kb-quant'],
  accepts:['region','area','entity','tag','country','place'],emits:['region','area','tag']},
 journeys:{title:'Historical journeys',icon:'time',status:'instrument',
  summary:'One argued route through history: a map that changes with the period, a chronology, plates and passages in the original.',
  widgets:['journey'],workspace:null,context:['place'],
  reads:['journey','plate','entity','measure','lexeme','essay','evidence'],queries:['journeys','journey','plate','plates'],accepts:[],emits:[]},
 atlas:{title:'Historical atlas',icon:'globe',status:'instrument',
  summary:'One map and one clock over every journey, with series read from Econoland and passages read from Scriptorium.',
  widgets:['atlas'],workspace:'atlas',context:['place','person'],
  reads:['atlas_node','atlas_link','journey','econ_fact','entity','evidence'],queries:['atlas-world','atlas-node','atlas-find','atlas-context','partners','partner-numbers','partner-point','partner-holdings','partner-passage','partner-search','partner-ideas'],accepts:[],emits:[]},
 institutions:{title:'Institutions and power',icon:'layout',status:'instrument',
  summary:'How an institution is organized, who held its offices, what it could do, where it acted and how it changed.',
  widgets:['institution'],workspace:'institutions',context:['person','institution','place'],
  reads:['institution','institution_tie','institution_tenure','institution_area','entity','econ_fact','evidence'],queries:['inst-schema','inst','inst-dossier','inst-network','inst-path','inst-holders','inst-people','inst-person','inst-places','inst-compare','partner-numbers','partner-passage'],accepts:[],emits:[]},
 economics:{title:'Historical economics',icon:'chart',status:'instrument',
  summary:'Wages, prices, taxes and output in their original units, compared only through documented conversions, with the working shown.',
  widgets:['histecon'],workspace:'economics',context:['place'],
  reads:['econ_fact','econ_factor','econ_comparison','thread','journey','evidence'],queries:['econ','econ-fact','econ-factors','econ-comparisons','econ-compare','econ-afford','econ-derive','threads','thread'],accepts:[],emits:[]},
 newsfeed:{title:'Newsfeed',icon:'feed',status:'newsroom adapted',
  summary:'Reporting in its original language with translation, filtered by place, source, person or tag.',
  widgets:['news','discoveries','brief','dispatch','journal'],workspace:'news',context:['person','institution','place','tag'],
  reads:['dispatch','outlet','source','statement'],queries:['desk','search'],
  accepts:['place','region','area','country','tag','entity'],emits:['entity','place','tag']},
 chronology:{title:'Chronology',icon:'time',status:'widgets adapted',
  summary:'Dated claims, positions and publications in order, with undated records kept apart.',
  widgets:['timeline','chronicle','shifts','claims'],workspace:null,context:['person','institution','tag'],
  reads:['claim','observation','source'],queries:['kb-entity','search'],accepts:['entity','tag','place'],emits:['period','entity']},
 language:{title:'Language and culture',icon:'book',status:'instrument',
  summary:'What people say about work, money and home, in their own words, set beside what is measured.',
  widgets:['language','journal','vocabulary','glossary','pulse'],workspace:'language',context:['place','person','institution','tag','passage'],
  reads:['lexeme','measure','essay','concept','pulse_piece','evidence','statement','study.readings'],
  queries:['lang','lang-lexeme','lang-measure','lang-essay','lang-compare','lang-passages','lang-piece','lang-cases','pulse','word-lookup'],
  accepts:['place','region','area','country','tag','entity'],emits:['region','tag','entity']},
 network:{title:'Networks',icon:'link',status:'inside Biography',
  summary:'Direct documented relationships, with shared-institution context labelled as indirect.',
  widgets:['network','connections','correspondents'],workspace:'biography',context:['person','institution','tag'],
  reads:['claim','entity','citation'],queries:['kb-network','related'],accepts:['entity','tag'],emits:['entity']}
}
export const instrumentOf=type=>Object.entries(instruments).find(([,x])=>x.widgets[0]===type)?.[0]

// vox.selection/1 · one optional shared selection per open Study. A widget follows it only when its
// own "Follow selections in this Study" setting is on, so independent comparisons stay possible.
export const bus={
 current:null,listeners:new Set(),
 emit(selection,from=''){
  this.current=selection?{schema:'vox.selection/1',...selection,from}:null
  for(const fn of this.listeners)fn(this.current)
 },
 // A selection becomes extra vox.query/1 terms. Returns null when it does not apply.
 query(sel=this.current){
  if(!sel)return null
  return ({place:{place:sel.value},country:{country:sel.value},tag:{tag:sel.value},entity:{related:sel.value},region:{region:sel.value},area:{area:sel.value}})[sel.type]||null
 }
}

// One shared read cache for every widget on the page. A write clears it.
const cache=new Map()
export function reader(api){
 const get=path=>{
  if(!cache.has(path)){
   if(cache.size>120)cache.delete(cache.keys().next().value)
   cache.set(path,api(path).catch(err=>{cache.delete(path);throw err}))
  }
  return cache.get(path)
 }
 get.clear=()=>cache.clear()
 return get
}

// A small opener that another instrument shows when language research exists for its subject.
export const openers={}
export const opener=(info,type,value,label)=>openers.language?.(info,type,value,label)||''
