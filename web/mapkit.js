// The shared map engine. One serializable state (geo.map/1) goes in, one map comes out. The Study
// widget, the workspace and every contextual opening use it. MapLibre is loaded the first time a map
// is shown, a layer's files are read only while that layer is visible, and a hidden map is released.
let kit=null
export const ready=()=>kit??=Promise.all([
 import('./vendor/maplibre-gl.mjs'),
 window.pmtiles||new Promise((ok,no)=>{const s=document.createElement('script');s.src='/vendor/pmtiles.js';s.onload=ok;s.onerror=no;document.head.append(s)}),
 new Promise(ok=>{const l=document.createElement('link');l.rel='stylesheet';l.href='/vendor/maplibre-gl.css';l.onload=l.onerror=ok;document.head.append(l)})
]).then(([gl])=>{
 gl.setWorkerUrl(new URL('./vendor/maplibre-gl-worker.mjs',import.meta.url).href)
 gl.setWorkerCount?.(Math.min(3,Math.max(1,(navigator.hardwareConcurrency||4)>>1)))
 const protocol=new window.pmtiles.Protocol({metadata:false})
 gl.addProtocol('pmtiles',protocol.tile)
 return gl
}).catch(err=>{kit=null;throw err})

export const blank=()=>({schema:'geo.map/1',view:{center:[18,14],zoom:1.35,bearing:0,pitch:0},base:'quiet',relief:false,level:'auto',layers:[],stat:null,assoc:null,links:false,select:null,area:null,compare:[]})
export const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const FILE=(d,f)=>`${location.origin}/geo/${d}/${f}`
const NONE={type:'FeatureCollection',features:[]}
const dark=()=>document.documentElement.dataset.theme==='dark'
const INK=()=>dark()?{bg:'#0f1722',water:'#182a3d',land:'#1b2330',green:'#1c2b2a',road:'#2f3b4d',major:'#43526a',line:'#61718c',text:'#c9d4e6',halo:'#121a26',water_text:'#7fa3c7',building:'#263142',urban:'#202a39'}
 :{bg:'#dfe9f0',water:'#cfe0ea',land:'#f7f6f1',green:'#e5eedc',road:'#e2ddd1',major:'#e8cfa0',line:'#9aa0b0',text:'#3c4558',halo:'#fbfaf6',water_text:'#5b85a6',building:'#e6e0d5',urban:'#efece5'}
export const ROLE_COLOR={birthplace:'#b4532a',residence:'#7a559f',professional:'#247758',jurisdiction:'#1f5b8f',seat:'#0f766e',event:'#b7791f',subject:'#64748b',education:'#4f63c9',employment:'#4d8a3c',office:'#9d3f63',affiliation:'#7c8494'}
export const RAMP=['#e9f0ef','#c0dbd8','#8dbfc0','#569ea6','#2f7787','#1c4e63']
const DIVERGE=['#a6432f','#d98f6f','#f2d9c6','#d3e2e6','#7fb0bf','#2d6d86']
export const sphere=(a,b)=>{const r=Math.PI/180,h=Math.sin((b[1]-a[1])*r/2)**2+Math.cos(a[1]*r)*Math.cos(b[1]*r)*Math.sin((b[0]-a[0])*r/2)**2;return 12742.0176*Math.asin(Math.min(1,Math.sqrt(h)))}
export const ringArea=pts=>{let s=0;const r=Math.PI/180;for(let i=0;i<pts.length;i++){const a=pts[i],b=pts[(i+1)%pts.length];s+=(b[0]-a[0])*r*(2+Math.sin(a[1]*r)+Math.sin(b[1]*r))}return Math.abs(s*6371.0088**2/2)}
// A great-circle line, split where it crosses the 180° meridian.
function arc(a,b){
 const r=Math.PI/180,xyz=([x,y])=>[Math.cos(y*r)*Math.cos(x*r),Math.cos(y*r)*Math.sin(x*r),Math.sin(y*r)],p=xyz(a),q=xyz(b)
 const w=Math.acos(Math.min(1,Math.max(-1,p[0]*q[0]+p[1]*q[1]+p[2]*q[2])))
 if(w<1e-6)return [[a,b]]
 const out=[[]]
 for(let i=0;i<=48;i++){
  const s=Math.sin(w*(1-i/48))/Math.sin(w),t=Math.sin(w*i/48)/Math.sin(w),v=p.map((n,k)=>s*n+t*q[k])
  const pt=[Math.atan2(v[1],v[0])/r,Math.asin(Math.max(-1,Math.min(1,v[2])))/r],last=out.at(-1).at(-1)
  if(last&&Math.abs(last[0]-pt[0])>180)out.push([])
  out.at(-1).push(pt)
 }
 return out
}
// Quantile classes over the values shown, with rounded limits so that the legend can be read.
export function classes(values,form){
 const v=values.filter(Number.isFinite).sort((a,b)=>a-b)
 if(!v.length)return {stops:[],colors:[]}
 const nice=x=>{if(!x)return 0;const m=10**(Math.floor(Math.log10(Math.abs(x)))-1);return Math.round(x/m)*m}
 if(form==='diverging'){
  const m=nice(Math.max(Math.abs(v[Math.floor(v.length*.06)]),Math.abs(v[Math.floor(v.length*.94)]))||1)
  return {stops:[-m*.5,-m*.15,0,m*.15,m*.5].map(x=>+x.toPrecision(3)),colors:DIVERGE}
 }
 const stops=[...new Set([1,2,3,4,5].map(i=>nice(v[Math.min(v.length-1,Math.floor(v.length*i/6))])))].filter(x=>x>v[0])
 return {stops,colors:RAMP.slice(RAMP.length-stops.length-1)}
}
export const number=(n,unit='')=>{
 if(n==null||!Number.isFinite(+n))return '—'
 n=+n;const a=Math.abs(n)
 const s=a>=1e12?(n/1e12).toFixed(2)+' tn':a>=1e9?(n/1e9).toFixed(a>=1e11?0:1)+' bn':a>=1e6?(n/1e6).toFixed(a>=1e8?0:1)+' M':a>=1000?Math.round(n).toLocaleString('en-US'):a>=100?n.toFixed(0):a>=10?n.toFixed(1):n.toFixed(2).replace(/\.?0+$/,'')
 return unit==='%'||unit.startsWith('% ')?s+' %':s
}

// ---------------------------------------------------------------- base map
function baseStyle(state,has){
 const c=INK(),src={},layers=[{id:'bg',type:'background',paint:{'background-color':has.world?c.bg:c.land}}]
 const font=['Segoe UI','Noto Sans SC','sans-serif'],name=['coalesce',['get','name:en'],['get','name']]
 const area=has.ohio&&[[-84.90234375,38.34165619],[-80.33203125,38.34165619],[-80.33203125,42.03297433],[-84.90234375,42.03297433],[-84.90234375,38.34165619]]
 const out=area?['any',['<',['zoom'],11],['!',['within',{type:'Polygon',coordinates:[area]}]]]:true
 const part=(s,min)=>{
  const o=min?{minzoom:min}:{},id=n=>s+'-'+n,l=(n,type,layer,paint,extra={})=>layers.push({id:id(n),type,source:s,'source-layer':layer,paint,...o,...extra,...(extra.minzoom&&min?{minzoom:Math.max(min,extra.minzoom)}:{})})
  l('earth','fill','earth',{'fill-color':c.land})
  l('landcover','fill','landcover',{'fill-color':c.green,'fill-opacity':.55},{filter:['in',['get','kind'],['literal',['forest','grassland','farmland']]],maxzoom:8})
  l('urban','fill','landuse',{'fill-color':c.urban},{filter:['in',['get','kind'],['literal',['residential','industrial','commercial']]],minzoom:7})
  l('park','fill','landuse',{'fill-color':c.green},{filter:['in',['get','kind'],['literal',['national_park','park','nature_reserve','forest','protected_area','wood','golf_course','cemetery']]],minzoom:5})
  l('water','fill','water',{'fill-color':c.water},{filter:['==',['geometry-type'],'Polygon']})
  l('river','line','water',{'line-color':c.water,'line-width':['interpolate',['linear'],['zoom'],8,.6,14,2]},{filter:['==',['geometry-type'],'LineString'],minzoom:8})
  if(min)l('building','fill','buildings',{'fill-color':c.building},{minzoom:14})
  l('minor','line','roads',{'line-color':c.road,'line-width':['interpolate',['exponential',1.6],['zoom'],10,.4,14,2,18,14]},{filter:['in',['get','kind'],['literal',['minor_road','other']]],minzoom:11})
  l('major','line','roads',{'line-color':c.road,'line-width':['interpolate',['exponential',1.6],['zoom'],7,.5,12,1.8,18,18]},{filter:['==',['get','kind'],'major_road'],minzoom:7})
  l('highway','line','roads',{'line-color':c.major,'line-width':['interpolate',['exponential',1.6],['zoom'],4,.4,9,1.4,13,3.2,18,20]},{filter:['==',['get','kind'],'highway'],minzoom:4})
 }
 if(has.world){src.base={type:'vector',url:'pmtiles://'+FILE(...has.world),attribution:'© OpenStreetMap contributors · Protomaps'};part('base')}
 if(has.ohio){
  src.local={type:'vector',url:'pmtiles://'+FILE(...has.ohio)}
  src.cover={type:'geojson',data:{type:'Feature',properties:{},geometry:{type:'Polygon',coordinates:[area]}}}
  layers.push({id:'cover',type:'fill',source:'cover',minzoom:11,paint:{'fill-color':c.water}})
  part('local',11)
 }
 layers.push({id:'slot-relief',type:'background',layout:{visibility:'none'}},{id:'slot-data',type:'background',layout:{visibility:'none'}})
 const label=(s,o,f)=>{
  const id=n=>s+'-'+n,add=(n,layer,filter,layout,paint,extra={})=>layers.push({id:id(n),type:'symbol',source:s,'source-layer':layer,filter:f===true?filter:['all',filter,f],layout:{'text-font':font,'text-field':name,...layout},paint:{'text-color':c.text,'text-halo-color':c.halo,'text-halo-width':1.3,...paint},...o,...extra})
  if(s==='local')add('road-name','roads',['in',['get','kind'],['literal',['major_road','minor_road','highway']]],{'symbol-placement':'line','text-size':10.5},{'text-opacity':.8},{minzoom:13})
  add('locality','places',['==',['get','kind'],'locality'],{'text-size':['interpolate',['linear'],['zoom'],3,['interpolate',['linear'],['coalesce',['get','population_rank'],0],6,9,13,12],10,['interpolate',['linear'],['coalesce',['get','population_rank'],0],4,10.5,13,18]],'symbol-sort-key':['-',0,['coalesce',['get','population_rank'],0]],'text-max-width':7,'text-padding':4},{},{minzoom:Math.max(o.minzoom||0,3)})
  if(s==='base'){
   add('region','places',['==',['get','kind'],'region'],{'text-size':10.5,'text-letter-spacing':.09,'text-transform':'uppercase'},{'text-opacity':.62},{minzoom:4,maxzoom:8})
   add('country','places',['==',['get','kind'],'country'],{'text-size':['interpolate',['linear'],['zoom'],1,9.5,5,15],'text-max-width':6,'text-letter-spacing':.03},{'text-color':c.text,'text-opacity':.9},{maxzoom:8})
   add('sea','water',['in',['get','kind'],['literal',['ocean','sea']]],{'text-size':10.5,'text-letter-spacing':.12,'text-max-width':6},{'text-color':c.water_text,'text-halo-width':0},{maxzoom:7})
  }
 }
 if(has.world)label('base',{},out)
 if(has.ohio)label('local',{minzoom:11},true)
 return {version:8,sources:src,layers}
}

// ---------------------------------------------------------------- one map
export async function openMap(node,state,{catalog,api,compact=false,on={}}){
 const t0=performance.now(),gl=await ready()
 const file=(d,role)=>{const x=catalog.datasets.find(x=>x.id===d&&x.held);const f=x?.files.find(f=>f.role===role);return f&&[d,f.name]}
 const has={world:file('basemap-world','tiles'),ohio:file('basemap-ohio','tiles'),admin:file('world-boundaries','tiles'),us:file('us-areas','tiles'),reliefWorld:file('terrain-world','tiles'),reliefOhio:file('terrain-ohio','tiles')}
 const layerOf=id=>{for(const d of catalog.datasets){const l=d.layers?.find(l=>l.id===id);if(l)return {d,l}}return null}
 let S=structuredClone(state),dead=false,data={stat:null,assoc:null,links:null},hover=null,tool=null,quiet=false
 const map=new gl.Map({container:node,style:baseStyle(S,has),center:S.view.center,zoom:S.view.zoom,bearing:S.view.bearing||0,pitch:S.view.pitch||0,
  attributionControl:false,dragRotate:!compact,pitchWithRotate:!compact,fadeDuration:0,maxPitch:60,maxTileCacheZoomLevels:2,cooperativeGestures:compact,refreshExpiredTiles:false,
  locale:{'CooperativeGesturesHandler.WindowsHelpText':'Hold Ctrl while scrolling to zoom the map'},pixelRatio:Math.min(devicePixelRatio||1,compact?1:1.5),validateStyle:false})
 const timing={created:performance.now()-t0}
 map.once('load',()=>{timing.load=performance.now()-t0})
 map.once('idle',()=>{timing.idle=performance.now()-t0;on.first?.(timing)})
 map.on('error',ev=>{const m=String(ev.error?.message||ev.error||'');if(!/abort/i.test(m))on.error?.(m)})
 map.keyboard.enable();map.touchZoomRotate.disableRotation()
 if(!compact)map.addControl(new gl.ScaleControl({maxWidth:110}),'bottom-left')
 const loaded=()=>map.isStyleLoaded()||map.style?._loaded?Promise.resolve():new Promise(ok=>map.once('load',ok))
 const src=(id,spec)=>{if(!map.getSource(id))map.addSource(id,spec)}
 const drop=ids=>{for(const id of ids)if(map.getLayer(id))map.removeLayer(id)}
 const TOP=()=>map.getLayer('base-locality')?'base-locality':map.getLayer('local-road-name')?'local-road-name':undefined

 // Boundaries are one always-present, almost invisible layer: they carry hover, selection and choropleth.
 const LEVEL={country:['admin','country'],adm1:['admin','adm1'],adm2:['admin','adm2'],state:['us','state'],county:['us','county'],tract:['us','tract']}
 const levelNow=()=>S.level!=='auto'?S.level:data.stat&&LEVEL[data.stat.indicator.level]?data.stat.indicator.level:map.getZoom()<4?'country':map.getZoom()<6.6?'adm1':'adm2'
 function boundaries(){
  const c=INK()
  if(has.admin)src('admin',{type:'vector',url:'pmtiles://'+FILE(...has.admin),promoteId:'id',attribution:'geoBoundaries'})
  if(!has.admin)return
  const line=(id,layer,w,o,min)=>map.addLayer({id,type:'line',source:'admin','source-layer':layer,minzoom:min,paint:{'line-color':c.line,'line-width':w,'line-opacity':o}},TOP())
  line('l-adm2','adm2',.5,['interpolate',['linear'],['zoom'],6,0,7.5,.45],6);line('l-adm1','adm1',.7,['interpolate',['linear'],['zoom'],2.5,0,4,.5],2.5);line('l-country','country',['interpolate',['linear'],['zoom'],1,.5,6,1.4],.85,0)
  map.addSource('pick',{type:'geojson',data:NONE})
 }
 let shown=null
 function pickLayers(){
  // Hover and selection outlines exist only for the level in use.
  const lv=levelNow(),spec=LEVEL[lv]
  if(!spec||!(spec[0]==='admin'?has.admin:has.us))return
  if(shown===lv)return
  drop(['p-fill','p-line']);shown=lv
  if(spec[0]==='us')src('us',{type:'vector',url:'pmtiles://'+FILE(...has.us),promoteId:'id',attribution:'US Census Bureau'})
  map.addLayer({id:'p-fill',type:'fill',source:spec[0],'source-layer':spec[1],paint:{'fill-color':'#2d5bd1','fill-opacity':['interpolate',['linear'],['zoom'],8,['case',['boolean',['feature-state','hover'],false],.12,0],10,0]}},TOP())
  outline()
 }
 function outline(){
  drop(['p-line','p-lineadm1','p-lineadm2'])
  const id=S.select?.type==='region'&&S.select.value
  const ids=[...new Set([id,...(S.compare||[])].filter(Boolean))]
  if(!ids.length||!has.admin)return
  for(const lv of ['country','adm1','adm2']){
   const l='p-line'+(lv==='country'?'':lv)
   drop([l]);map.addLayer({id:l,type:'line',source:'admin','source-layer':lv,filter:['in',['get','id'],['literal',ids]],layout:{'line-join':'round'},paint:{'line-color':dark()?'#8fb0ff':'#2349b8','line-width':2.4}},TOP())
  }
 }

 // ---- thematic layers from the catalogue
 const paintOf=(l,o)=>{
  const s=l.style||{},base=s.color||'#4d7ea8'
  if(!s.by)return base
  const v=['get',s.by]
  if(s.kind==='steps'){const [first,...rest]=s.stops;return ['case',['!',['has',s.by]],s.other||'rgba(130,140,155,.35)',['step',['to-number',v],first[1],...rest.flatMap(([a,c])=>[a,c])]]}
  return ['match',['to-string',v],...s.classes.flatMap(([value,c])=>[value,c]),s.other||'#a5adba']
 }
 const filterOf=(l,x)=>{
  const f=['all']
  if(l.filter)f.push(l.filter)
  if(l.time&&x.period!=null){if(l.time.field)f.push(['==',['get',l.time.field],+x.period]);else f.push(['<=',['get',l.time.start],+x.period],['>=',['get',l.time.end],+x.period])}
  for(const [k,op,v] of x.where||[]){
   if(op==='in')f.push(['in',['to-string',['get',k]],['literal',v.map(String)]])
   else if(['>','>=','<','<=','=','!='].includes(op))f.push(['has',k],typeof v==='number'?[op==='='?'==':op,['to-number',['get',k]],v]:[op==='='?'==':op,['to-string',['get',k]],String(v)])
  }
  return f.length>1?f:null
 }
 const mounted=new Map()
 function layers(){
  const want=S.layers.filter(x=>x.visible!==false&&layerOf(x.id)?.d.held)
  const key=x=>JSON.stringify([x.id,x.where,x.period])
  for(const [id,m] of mounted)if(!want.some(x=>x.id===id&&key(x)===m.key)){drop(m.ids);mounted.delete(id)}
  // The list runs from top to bottom, so layers are added in reverse.
  let above=null
  for(const x of want){
   const {d,l}=layerOf(x.id),sid='d-'+d.id+'-'+l.file,before=above||(map.getLayer('l-adm2')?'l-adm2':TOP()),o=x.opacity??l.opacity??.8
   if(!mounted.has(x.id)){
    const url='pmtiles://'+FILE(d.id,l.file),ids=[]
    const add=spec=>{map.addLayer({source:sid,...(l.source_layer?{'source-layer':l.source_layer}:{}),...(l.minzoom?{minzoom:l.minzoom}:{}),...(filterOf(l,x)?{filter:filterOf(l,x)}:{}),...spec},before);ids.push(spec.id)}
    if(l.geometry==='raster'){src(sid,{type:'raster',url,tileSize:512,attribution:d.attribution});add({id:'t:'+x.id,type:'raster',paint:{'raster-opacity':o,'raster-fade-duration':0,'raster-resampling':'nearest'}})}
    else if(l.geometry==='elevation'){
     src(sid,{type:'raster-dem',url,tileSize:512,encoding:'terrarium',attribution:d.attribution})
     add({id:'t:'+x.id,type:'color-relief',paint:{'color-relief-opacity':o,'color-relief-color':['interpolate',['linear'],['elevation'],...l.style.stops.flat()]}})
    }else{
     src(sid,{type:'vector',url,attribution:d.attribution,...(l.key?{promoteId:l.key}:{})})
     const color=paintOf(l,o),z=['zoom']
     if(l.geometry==='polygon'){
      add({id:'t:'+x.id,type:'fill',paint:{'fill-color':color,'fill-opacity':o,'fill-antialias':false}})
      if(l.style?.outline!==false)add({id:'t2:'+x.id,type:'line',paint:{'line-color':l.style?.outline||color,'line-width':['interpolate',['linear'],z,6,.2,12,.5,16,1.3],'line-opacity':Math.min(1,o+.1)}})
     }else if(l.geometry==='line')add({id:'t:'+x.id,type:'line',layout:{'line-cap':'round'},paint:{'line-color':color,'line-opacity':o,'line-width':l.style?.width?['interpolate',['linear'],['to-number',['get',l.style.width.by]],...l.style.width.stops.flat()]:['interpolate',['linear'],z,5,.5,10,1.1,15,2.6]}})
     else add({id:'t:'+x.id,type:'circle',paint:{'circle-color':color,'circle-opacity':o,'circle-stroke-color':dark()?'#101722':'#fff','circle-stroke-width':['interpolate',['linear'],z,5,.2,10,.8],'circle-radius':l.style?.size?['interpolate',['linear'],['sqrt',['max',0,['to-number',['get',l.style.size.by],0]]],...l.style.size.stops.flat()]:['interpolate',['linear'],z,2,1.4,8,2.6,13,5]}})
    }
    mounted.set(x.id,{ids,key:key(x),sid,o})
   }else{
    const m=mounted.get(x.id)
    if(m.o!==o){m.o=o;for(const id of m.ids){const t=map.getLayer(id).type;map.setPaintProperty(id,{raster:'raster-opacity','color-relief':'color-relief-opacity',fill:'fill-opacity',line:'line-opacity',circle:'circle-opacity'}[t],o)}}
    for(const id of m.ids)map.moveLayer(id,before)
   }
   above=mounted.get(x.id).ids[0]
  }
  // Release a file once no visible layer reads it.
  const used=new Set([...mounted.values()].map(m=>m.sid))
  for(const id of Object.keys(map.getStyle().sources))if(id.startsWith('d-')&&!used.has(id))map.removeSource(id)
 }
 function relief(){
  drop(['r-world','r-ohio'])
  for(const [id,f] of [['rw',has.reliefWorld],['ro',has.reliefOhio]])if(map.getSource(id)&&!S.relief)map.removeSource(id)
  if(!S.relief)return
  const add=(id,s,f,o)=>{if(!f)return;src(s,{type:'raster-dem',url:'pmtiles://'+FILE(...f),tileSize:512,encoding:'terrarium',attribution:'Mapterhorn'})
   map.addLayer({id,type:'hillshade',source:s,paint:{'hillshade-exaggeration':.38,'hillshade-shadow-color':dark()?'#000':'#4a4336','hillshade-highlight-color':dark()?'#3b4a60':'#fff'},...o},'slot-relief')}
  add('r-world','rw',has.reliefWorld,{maxzoom:9.5});add('r-ohio','ro',has.reliefOhio,{minzoom:9.5})
 }

 // ---- choropleth or proportional symbols from the statistics table
 let stated=[]
 async function stat(){
  const q=S.stat,want=q&&q.indicator+'|'+(q.period||'')
  if(!want){clearStat();data.stat=null;return}
  if(data.stat?.want===want)return
  const v=await api('geo-values?indicator='+encodeURIComponent(q.indicator)+(q.period?'&period='+encodeURIComponent(q.period):''))
  if(dead||S.stat!==q&&JSON.stringify(S.stat)!==JSON.stringify(q))return
  const form=v.indicator.form,cls=classes(Object.values(v.values),form),spec=LEVEL[v.indicator.level]
  const changed=data.stat?.indicator.id!==v.indicator.id
  data.stat={...v,want,...cls}
  if(changed)clearStat()
  if(form==='total'){
   const max=Math.max(...Object.values(v.values),1),features=Object.entries(v.values).filter(([id])=>v.at?.[id]).map(([id,n])=>({type:'Feature',properties:{id,name:v.at[id][2],v:n,r:Math.sqrt(Math.max(0,n)/max)},geometry:{type:'Point',coordinates:v.at[id].slice(0,2)}}))
   data.stat.max=max
   if(map.getSource('stat'))map.getSource('stat').setData({type:'FeatureCollection',features})
   else{map.addSource('stat',{type:'geojson',data:{type:'FeatureCollection',features}})
    map.addLayer({id:'s-total',type:'circle',source:'stat',paint:{'circle-color':RAMP[3],'circle-opacity':.55,'circle-stroke-color':RAMP[5],'circle-stroke-width':.8,'circle-radius':['interpolate',['linear'],['zoom'],1,['*',34,['get','r']],6,['*',90,['get','r']]]}},TOP())}
  }else{
   if(!(spec[0]==='admin'?has.admin:has.us))return
   if(spec[0]==='us')src('us',{type:'vector',url:'pmtiles://'+FILE(...has.us),promoteId:'id',attribution:'US Census Bureau'})
   const seen=new Set(Object.keys(v.values))
   for(const [s,l,id] of stated)if(!seen.has(id))map.removeFeatureState({source:s,sourceLayer:l,id},'v')
   stated=Object.entries(v.values).map(([id,n])=>{map.setFeatureState({source:spec[0],sourceLayer:spec[1],id},{v:n});return [spec[0],spec[1],id]})
   const color=['case',['==',['typeof',['feature-state','v']],'number'],cls.stops.length?['step',['to-number',['feature-state','v'],0],cls.colors[0],...cls.stops.flatMap((s,i)=>[s,cls.colors[i+1]])]:cls.colors[0]||RAMP[2],dark()?'rgba(120,130,150,.12)':'rgba(120,130,150,.1)']
   if(map.getLayer('s-fill'))map.setPaintProperty('s-fill','fill-color',color)
   else map.addLayer({id:'s-fill',type:'fill',source:spec[0],'source-layer':spec[1],paint:{'fill-color':color,'fill-opacity':S.stat.opacity??.78,'fill-antialias':false}},[...map.getStyle().layers].find(l=>l.id.startsWith('t:')||l.id==='l-adm2')?.id)
  }
  pickLayers();on.data?.('stat',data.stat)
 }
 function clearStat(){
  drop(['s-fill','s-total']);if(map.getSource('stat'))map.removeSource('stat')
  for(const [s,l,id] of stated)if(map.getSource(s))map.removeFeatureState({source:s,sourceLayer:l,id},'v')
  stated=[]
 }

 // ---- documented associations and connections
 const query=o=>new URLSearchParams(Object.entries(o||{}).filter(([k,v])=>v!==''&&v!=null&&!k.endsWith('Label'))).toString()
 async function assoc(){
  const q=S.assoc,want=q&&JSON.stringify(q)
  if(!q){drop(['a-cluster','a-n','a-point','a-label']);if(map.getSource('assoc'))map.removeSource('assoc');data.assoc=null;return}
  if(data.assoc?.want===want)return
  const r=await api('geo-associations?'+query({...q.filter,roles:(q.roles||[]).join(',')}))
  if(dead||JSON.stringify(S.assoc)!==want)return
  const places={}
  for(const x of r.items){
   if(x.lon==null||!x.precise)continue
   const k=x.lon+'|'+x.lat,p=places[k]??={type:'Feature',properties:{key:k,name:x.place_name||x.path.split(' > ').at(-1),n:0,role:x.role},geometry:{type:'Point',coordinates:[x.lon,x.lat]},who:new Set()}
   p.who.add(x.entity);if(p.properties.role!==x.role)p.properties.role='several'
  }
  const features=Object.values(places).map(p=>{p.properties.n=p.who.size;delete p.who;return p})
  data.assoc={...r,want}
  const fc={type:'FeatureCollection',features}
  if(map.getSource('assoc'))map.getSource('assoc').setData(fc)
  else{
   map.addSource('assoc',{type:'geojson',data:fc,cluster:true,clusterRadius:30,clusterMaxZoom:9,clusterProperties:{people:['+',['get','n']]}})
   const color=['match',['get','role'],...Object.entries(ROLE_COLOR).flat(),'#33415c'],n=['coalesce',['get','people'],['get','n']]
   map.addLayer({id:'a-point',type:'circle',source:'assoc',paint:{'circle-color':['case',['has','point_count'],'#33415c',color],'circle-radius':['interpolate',['linear'],n,1,7,10,12,60,20],'circle-stroke-color':'#fff','circle-stroke-width':1.8}})
   map.addLayer({id:'a-n',type:'symbol',source:'assoc',layout:{'text-font':['Segoe UI','sans-serif'],'text-field':['to-string',n],'text-size':11,'text-allow-overlap':true,'text-ignore-placement':true},paint:{'text-color':'#fff'}})
   map.addLayer({id:'a-label',type:'symbol',source:'assoc',minzoom:4,filter:['!',['has','point_count']],layout:{'text-font':['Segoe UI','sans-serif'],'text-field':['get','name'],'text-size':12,'text-offset':[0,1.35],'text-anchor':'top','text-optional':true},paint:{'text-color':INK().text,'text-halo-color':INK().halo,'text-halo-width':1.6}})
  }
  on.data?.('assoc',r)
 }
 async function links(){
  const want=S.links&&JSON.stringify(S.assoc?.filter||{})
  if(!want){drop(['k-line','k-hit']);if(map.getSource('links'))map.removeSource('links');data.links=null;return}
  if(data.links?.want===want)return
  const r=await api('geo-links?'+query(S.assoc?.filter))
  if(dead||!S.links)return
  data.links={...r,want}
  const fc={type:'FeatureCollection',features:r.items.map(p=>({type:'Feature',properties:{a:p.a,b:p.b,n:p.n},geometry:{type:'MultiLineString',coordinates:arc(p.a_xy,p.b_xy)}}))}
  if(map.getSource('links'))map.getSource('links').setData(fc)
  else{
   map.addSource('links',{type:'geojson',data:fc})
   const under=map.getLayer('a-point')?'a-point':undefined
   map.addLayer({id:'k-line',type:'line',source:'links',layout:{'line-cap':'round'},paint:{'line-color':dark()?'#e0a95c':'#a4632a','line-opacity':.72,'line-width':['interpolate',['linear'],['get','n'],1,1.1,5,2.6,20,6]}},under)
   map.addLayer({id:'k-hit',type:'line',source:'links',paint:{'line-color':'#000','line-opacity':.001,'line-width':12}},under)
  }
  on.data?.('links',r)
 }

 // ---- drawn area and measurement
 const sketch={points:[],closed:false}
 function drawSketch(){
  const pts=sketch.points,f=[]
  const add=(type,coordinates,kind)=>f.push({type:'Feature',properties:{kind},geometry:{type,coordinates}})
  if(S.area&&!tool){const r=S.area.split(',').map(p=>p.trim().split(' ').map(Number));add('Polygon',[[...r,r[0]]],'area')}
  if(tool&&pts.length){if((tool==='area'||tool==='surface')&&pts.length>2)add('Polygon',[[...pts,pts[0]]],'area');else if(pts.length>1)add('LineString',pts,'line');for(const p of pts)add('Point',p,'dot')}
  const fc={type:'FeatureCollection',features:f}
  if(!map.getSource('sketch')){
   if(!f.length)return
   map.addSource('sketch',{type:'geojson',data:fc})
   map.addLayer({id:'z-fill',type:'fill',source:'sketch',filter:['==',['get','kind'],'area'],paint:{'fill-color':'#d08a1d','fill-opacity':.13}})
   map.addLayer({id:'z-line',type:'line',source:'sketch',paint:{'line-color':'#b8740f','line-width':2,'line-dasharray':[2,1.4]}})
   map.addLayer({id:'z-dot',type:'circle',source:'sketch',filter:['==',['get','kind'],'dot'],paint:{'circle-radius':4,'circle-color':'#fff','circle-stroke-color':'#b8740f','circle-stroke-width':2}})
  }else map.getSource('sketch').setData(fc)
 }
 const measured=()=>{const p=sketch.points;let km=0;for(let i=1;i<p.length;i++)km+=sphere(p[i-1],p[i]);return {points:p.length,km,km2:p.length>2?ringArea(p):0}}
 function setTool(t){tool=t;sketch.points=[];map.getCanvas().style.cursor=t?'crosshair':'';map.doubleClickZoom[t?'disable':'enable']();drawSketch()}
 function finish(){
  if(tool!=='area'||sketch.points.length<3)return false
  S.area=sketch.points.map(p=>p.map(n=>+n.toFixed(5)).join(' ')).join(',');setTool(null);on.area?.(S.area);return true
 }

 // ---- interaction
 let frame=0
 map.on('mousemove',ev=>{
  if(tool||frame)return
  frame=requestAnimationFrame(()=>{
   frame=0
   if(dead||!map.getLayer('p-fill')||map.isMoving())return
   const f=map.queryRenderedFeatures(ev.point,{layers:['p-fill']})[0],id=f?.id
   if(hover?.id===id)return
   if(hover)map.setFeatureState(hover,{hover:false})
   hover=f?{source:f.source,sourceLayer:f.sourceLayer,id}:null
   if(hover)map.setFeatureState(hover,{hover:true})
   on.hover?.(f?{id,name:f.properties.name,value:data.stat?.values[id]}:null)
   map.getCanvas().style.cursor=f?'pointer':''
  })
 })
 map.on('mouseout',()=>{if(hover&&map.getSource(hover.source))map.setFeatureState(hover,{hover:false});hover=null;on.hover?.(null)})
 map.on('click',async ev=>{
  if(tool){sketch.points.push([ev.lngLat.lng,ev.lngLat.lat]);drawSketch();on.measure?.(measured());return}
  const box=[[ev.point.x-5,ev.point.y-5],[ev.point.x+5,ev.point.y+5]],hit=(ids,b=box)=>{const l=ids.filter(i=>map.getLayer(i));return l.length?map.queryRenderedFeatures(b,{layers:l}):[]}
  const a=hit(['a-point'])[0]
  if(a){
   if(a.properties.cluster){
    const s=map.getSource('assoc'),z=await s.getClusterExpansionZoom(a.properties.cluster_id)
    return map.easeTo({center:a.geometry.coordinates,zoom:Math.min(z+.3,10)})
   }
   return on.pick?.({type:'assoc',key:a.properties.key,name:a.properties.name,items:data.assoc.items.filter(x=>x.lon+'|'+x.lat===a.properties.key)})
  }
  const k=hit(['k-hit'])[0]
  if(k)return on.pick?.({type:'link',a:k.properties.a,b:k.properties.b,n:k.properties.n})
  const thematic=hit([...mounted.values()].flatMap(m=>m.ids).filter(i=>i.startsWith('t:')&&!['raster','color-relief'].includes(map.getLayer(i)?.type)))
  const seen=new Set(),features=[]
  for(const f of thematic){const id=f.layer.id.slice(2),q=id+JSON.stringify(f.properties);if(!seen.has(q)&&features.length<12){seen.add(q);features.push({layer:id,properties:f.properties})}}
  const total=hit(['s-total'])[0],r=map.getLayer('p-fill')&&map.queryRenderedFeatures(ev.point,{layers:['p-fill']})[0]
  on.pick?.({type:'place',at:[ev.lngLat.lng,ev.lngLat.lat],features,region:total?{id:total.properties.id,name:total.properties.name}:r?{id:r.id,name:r.properties.name}:null})
 })
 map.on('dblclick',ev=>{if(tool==='area'){ev.preventDefault();finish()}})
 map.on('moveend',()=>{if(dead)return;const c=map.getCenter();S.view={center:[+c.lng.toFixed(5),+c.lat.toFixed(5)],zoom:+map.getZoom().toFixed(3),bearing:+map.getBearing().toFixed(1),pitch:+map.getPitch().toFixed(1)};pickLayers();if(!quiet)on.view?.(S.view)})

 async function paint(wait=true){
  await loaded();if(dead)return
  if(!map.getLayer('l-country'))boundaries()
  relief();layers();pickLayers();outline();drawSketch()
  // Data requests run together; a slow one never holds back the others.
  const work=Promise.all([stat(),assoc(),links()].map(p=>p.catch(err=>on.error?.(err.message))))
  if(wait)await work
 }
 const api_={
  map,timing,data,get state(){return structuredClone(S)},layerOf,
  async set(next){const old=S;S=structuredClone(next);if(old.base!==S.base)return api_.restyle();await paint()},
  async restyle(){mounted.clear();shown=null;stated=[];data.stat=data.assoc=data.links=null;map.setStyle(baseStyle(S,has),{diff:false});await new Promise(ok=>map.once('style.load',ok));await paint()},
  fit(b,o={}){if(!b)return;let [w,s,e,n]=b;if(e-w>300){w=-170;e=190}map.fitBounds([[w,s],[e,n]],{padding:compact?16:{top:40,bottom:40,left:40,right:40},maxZoom:o.maxZoom??12,duration:o.instant?0:650})},
  fly(center,zoom){map.easeTo({center,zoom:zoom??Math.max(map.getZoom(),9),duration:650})},
  jump(v){quiet=true;map.jumpTo(v);quiet=false},
  tool:setTool,finish,undo(){sketch.points.pop();drawSketch();on.measure?.(measured())},measured,
  bounds(){const b=map.getBounds();return [b.getWest(),b.getSouth(),b.getEast(),b.getNorth()]},
  settled:()=>new Promise(ok=>map.loaded()&&!map.isMoving()?ok():map.once('idle',ok)),
  // A released map leaves a still picture in its place, so a Study keeps its appearance without a live map.
  still(){return new Promise(ok=>{const timer=setTimeout(()=>ok(null),400);map.once('render',()=>{clearTimeout(timer);const a=map.getCanvas(),c=document.createElement('canvas');c.width=a.width;c.height=a.height;try{c.getContext('2d').drawImage(a,0,0)}catch{}ok(c)});map.triggerRepaint()})},
  destroy(){dead=true;cancelAnimationFrame(frame);map.remove()}
 }
 await paint(false)
 return api_
}
