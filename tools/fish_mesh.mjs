// Rebuild the indexed Drift geometry from our design's parametric builders.
import {readFileSync,writeFileSync} from 'node:fs'
const page=readFileSync(new URL('../design/screensavers.html',import.meta.url),'utf8')
const [kinds,models]=Function(`
const {cos,sin,abs,min,max,pow,exp,PI}=Math,TAU=2*PI
const yellowlineSeeds=[],kindSeeds=()=>[],mesh=a=>a
${page.slice(page.indexOf('const KINDS=['),page.indexOf('const WATER='))}
return [KINDS,KINDS.map(k=>k.mode==='fish'?makeFish(k)[0]:
 k.mode==='manta'?makeRay():k.mode==='turtle'?makeTurtle():makeJelly())]`)()
const grids={
 fish:[[26,18,6,6],[9,20,2,4],[26,4,3,1],[20,4,3,1],
       [10,4,2,1],[7,3,2,1],[10,4,2,1],[7,3,2,1]],
 manta:[[44,14,12,2],[44,14,12,2],[1,16,1,6],[1,6,1,3],[1,6,1,3]],
 jelly:[[20,32,4,8],...Array(8).fill([18,1,3,1])],
 turtle:[[16,24,4,7],[8,10,2,4],[10,14,3,4],...Array(4).fill([14,6,3,1])]
}
const out=['/* Rebuild with node tools/fish_mesh.mjs. */','#include "fish_mesh.h"']
function index(name,data){
 const unique=new Map(),indices=[]
 for(const v of data){
  const key=`{{${v.slice(0,3)}},{${v.slice(3,6)}},${v[6]}}`
  if(!unique.has(key))unique.set(key,unique.size)
  indices.push(unique.get(key))
 }
 out.push(`static const fish_vertex ${name}[] = {`,...Array.from(unique.keys(),k=>k+','),'};',
          `static const uint16_t ${name}_ix[] = {`)
 for(let i=0;i<indices.length;i+=24)out.push(indices.slice(i,i+24).join(',')+',')
 out.push('};')
 let adjacency='0'
 if(name.endsWith('_cpu')){
  // Join shared edges by position, including the seam around each ring.
  const edges=new Map(), opposite=indices.map(()=>255)
  for(let i=0;i<indices.length;i++){
   const base=i-i%3
   const point=j=>data[base+(i+j)%3].slice(0,3).join(',')
   const key=[point(1),point(2)].sort().join('/')
   if(edges.has(key)){
    const j=edges.get(key)
    opposite[i]=Math.floor(j/3)
    opposite[j]=Math.floor(i/3)
    edges.delete(key)
   }else edges.set(key,i)
  }
  adjacency=name+'_adj'
  out.push(`static const uint8_t ${adjacency}[] = {`)
  for(let i=0;i<opposite.length;i+=24)out.push(opposite.slice(i,i+24).join(',')+',')
  out.push('};')
 }
 return `{${name},${name}_ix,${unique.size},${indices.length/3},${adjacency}}`
}
const rows=models.map((attrs,id)=>{
 const k=kinds[id],a=Array.from({length:attrs[0][0].length/3},(_,i)=>{
  const v=attrs.flatMap(([p,d])=>p.slice(i*d,i*d+d))
  if(v.length===3)v.push(0,0,0,v[2])
  if(!v.every(Number.isFinite))throw Error(k.id)
  return v.map(x=>Math.round(Math.fround(x)*2**24))
 })
 let base=0
 const cpu=[]
 for(const [m,n,r,c] of grids[k.mode]){
  // Sample original cell corners, preserving seams and part boundaries.
  const at=(i,j)=>{
   let x=Math.round(i*m/r),y=Math.round(j*n/c)
   // Keep the leading peak of the dorsal and anal lobes.
   if((m===26||m===20)&&n===4) x=[0,Math.round(.16*m),Math.round(.42*m),m][i]
   const cell=Math.min(x,m-1)*n+Math.min(y,n-1)
   return a[base+6*cell+(x===m?(y===n?5:1):(y===n?2:0))]
  }
  for(let i=0;i<r;i++)for(let j=0;j<c;j++)
   cpu.push(at(i,j),at(i+1,j),at(i,j+1),at(i,j+1),at(i+1,j),at(i+1,j+1))
  base+=m*n*6
 }
 if(base!==a.length||cpu.length>360)throw Error(k.id)
 const rgb=v=>'{'+(v??[0]).map(x=>Math.round(x*65536))+'}'
 return `{${index(k.id,a)},${index(k.id+'_cpu',cpu)},${rgb(k.back)},${rgb(k.accent)},${rgb(k.look)},${Math.round((k.schools?.[0].form[3]??0)*65536)}},`
})
out.push('const anatomy kinds[SPECIES] = {',...rows,'};','')
writeFileSync(new URL('../engine/fish_mesh.c',import.meta.url),out.join('\n'))
