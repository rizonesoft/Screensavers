// Rebuild the living Drift's geometry from the design's builders: node tools/living_mesh.mjs [out.c]
// The page's makeFishLive, makeRayLive, makeTurtleLive and makeJellyLive are run as they stand, never copied.
// Each kind gets its full mesh, as the page uploads it, and a reduced one for the CPU painter with its neighbours across each edge.
import {readFileSync,writeFileSync,renameSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
const page=readFileSync(new URL('../design/screensavers.html',import.meta.url),'utf8')
const cut=(from,to)=>{const a=page.indexOf(from),b=page.indexOf(to,a);if(a<0||b<0)throw Error('the page has no '+(a<0?from:to));return page.slice(a,b)}
const [kinds,live,models]=Function(`
const {cos,sin,abs,min,max,pow,exp,floor,sqrt,PI}=Math,TAU=2*PI
const yellowlineSeeds=[],kindSeeds=()=>[],mesh=a=>a
${cut('const KINDS=[','const WATER=')}
${cut('const STATIONS=[','const LIVEFISH_VS=')}
${cut('let liveSlow=null','const MANTA_VS=')}
return [KINDS,LIVE,KINDS.map(k=>k.mode==='fish'?makeFishLive(k)[0]:
 k.mode==='manta'?makeRayLive():k.mode==='turtle'?makeTurtleLive():makeJellyLive())]`)()
// The page's grids in the order its builders write them, each [cells along, cells across, reduced along, reduced across].
// rows, where given, are the page rows the reduced mesh keeps, so that a fin keeps its peak.
// A fin that curls back, the bannerfish's pennant, has 14 cells across in the page so that the curl stays smooth.
const fins=m=>m.map((f,no)=>({grid:[22,f[8]&&!no?14:5,3,1],rows:[0,Math.round(f[4]*22),Math.round((f[4]+.45*(1-f[4]))*22),22]}))
// A schooling kind with three fins on its midline keeps to the approved 360 points by a coarser tail; the bannerfish's is nearly straight.
const tail=k=>({grid:[10,24,2,k.group==='school'&&live[k.id].med.length>2?3:4]})
const grids=k=>k.mode==='fish'?[{grid:[34,22,6,6]},tail(k),...fins(live[k.id].med),
  ...Array(2*live[k.id].finlets).fill({grid:[3,2,1,1]}),{grid:[10,4,2,1]},{grid:[6,3,2,1]},{grid:[10,4,2,1]},{grid:[6,3,2,1]}]:
 k.mode==='manta'?[{grid:[72,24,12,3]},{grid:[72,24,12,3]},{grid:[6,24,3,6]},{grid:[16,12,3,3]},{grid:[16,12,3,3]}]:
 // The turtle's flippers have thickness: on each side an upper and a lower skin for the front flipper and for the hind one, then the tail.
 k.mode==='turtle'?[{grid:[44,30,6,6]},{grid:[30,20,4,4]},{grid:[20,18,4,6]},
  ...Array(4).fill([{grid:[22,8,4,1]},{grid:[12,6,2,1]}]).flat(),{grid:[6,8,2,4]}]:
 [{grid:[26,48,5,8]},{grid:[26,48,5,8]},...Array(4).fill({grid:[44,6,6,1]}),...Array(24).fill({grid:[36,1,4,1]})]
const out=['/* Rebuild with node tools/living_mesh.mjs. */','#include "living_mesh.h"']
function index(name,data,reduced){
 const unique=new Map(),indices=[]
 for(const v of data){
  const key=`{{${v.slice(0,3)}},{${v.slice(3,6)}},${v[6]},{${v.slice(7,9)}}}`
  if(!unique.has(key))unique.set(key,unique.size)
  indices.push(unique.get(key))
 }
 if(unique.size>65535)throw Error(name+' has too many points for 16-bit indices')
 out.push(`static const living_vertex ${name}[] = {`,...Array.from(unique.keys(),k=>k+','),'};',
          `static const uint16_t ${name}_ix[] = {`)
 for(let i=0;i<indices.length;i+=24)out.push(indices.slice(i,i+24).join(',')+',')
 out.push('};')
 let adjacency='0'
 if(reduced){
  // Join shared edges by position and place on the sheet, including the seam around each ring. 65535 is an open edge.
  const edges=new Map(),opposite=indices.map(()=>65535)
  for(let i=0;i<indices.length;i++){
   const base=i-i%3
   // The part is in the key: the painter places a flipper or an arm from its part and sheet place, so two parts can share a position.
   const point=j=>{const v=data[base+(i+j)%3];return v.slice(0,3).join(',')+';'+v[6]+';'+v.slice(7,9).join(',')}
   const key=[point(1),point(2)].sort().join('/')
   if(edges.has(key)){
    const j=edges.get(key)
    opposite[i]=Math.floor(j/3)
    opposite[j]=Math.floor(i/3)
    edges.delete(key)
   }else edges.set(key,i)
  }
  adjacency=name+'_adj'
  out.push(`static const uint16_t ${adjacency}[] = {`)
  for(let i=0;i<opposite.length;i+=24)out.push(opposite.slice(i,i+24).join(',')+',')
  out.push('};')
 }
 return `{${name},${name}_ix,${unique.size},${indices.length/3},${adjacency}}`
}
const q16=v=>'{'+(v??[0]).map(x=>Math.round(x*65536))+'}'
const rows=models.map((attrs,id)=>{
 const k=kinds[id],n=attrs[0][0].length/3
 // Every point becomes position, normal, part and place on the sheet. The ray carries (u, v, part) alone, as the page's does.
 const a=Array.from({length:n},(_,i)=>{
  const get=(s,d)=>attrs[s]?Array.from(attrs[s][0].slice(i*d,i*d+d)):Array(d).fill(0)
  const p=get(0,3),v=attrs.length===1?[...p,0,0,0,p[2],0,0]:[...p,...get(1,3),...get(2,1),...get(3,2)]
  if(!v.every(Number.isFinite))throw Error(k.id)
  return v.map(x=>Math.round(Math.fround(x)*2**24))
 })
 let base=0
 const cpu=[]
 for(const {grid:[m,c,r,s],rows:keep} of grids(k)){
  // Sample the page's cell corners, keeping seams and the borders between parts.
  const at=(i,j)=>{
   const x=keep?keep[i]:Math.round(i*m/r),y=Math.round(j*c/s)
   const cell=Math.min(x,m-1)*c+Math.min(y,c-1)
   return a[base+6*cell+(x===m?(y===c?5:1):(y===c?2:0))]
  }
  for(let i=0;i<r;i++)for(let j=0;j<s;j++)
   cpu.push(at(i,j),at(i+1,j),at(i,j+1),at(i,j+1),at(i+1,j),at(i+1,j+1))
  base+=m*c*6
 }
 if(base!==a.length)throw Error(k.id+': the grids no longer match the page, '+base+' against '+a.length)
 // A schooling kind is drawn hundreds of times, so its reduced mesh keeps to the approved 360 points.
 if(k.group==='school'&&cpu.length>360)throw Error(k.id+' is too heavy for a school')
 const d=live[k.id]
 return `{${index(k.id+'_living',a,false)},${index(k.id+'_living_cpu',cpu,true)},${q16(k.back)},${q16(k.accent)},${q16(k.look??[0,0,0,0])},`+
  `${q16(d?d.eye:[0,0,0])},${q16(d?d.swim:[0,0,0,0])},${Math.round((d?Math.max(...d.top):0)*65536)},${Math.round((k.group==='hunter'?1.5:1)*65536)}},`
})
out.push('const living_anatomy living_kinds[SPECIES] = {',...rows,'};','')
const target=process.argv[2]??fileURLToPath(new URL('../engine/living_mesh.c',import.meta.url))
writeFileSync(target+'.tmp',out.join('\n'))
renameSync(target+'.tmp',target)
