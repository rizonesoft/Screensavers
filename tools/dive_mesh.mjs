// Rebuild the dive's geometry from the design's builders: node tools/dive_mesh.mjs [out.c]
// The page's makeCast, makeRayLive, makeTurtleCast, makeJellyLive, makeCorals, makeGardenShapes and makeTiny are run as they stand, never copied.
// Each model gets its full mesh, as the page uploads it, and a reduced one for the CPU painter with its neighbours across each edge.
import {readFileSync,writeFileSync,renameSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
const page=readFileSync(new URL('../design/screensavers.html',import.meta.url),'utf8')
const cut=(from,to)=>{const a=page.indexOf(from),b=page.indexOf(to,a);if(a<0||b<0)throw Error('the page has no '+(a<0?from:to));return page.slice(a,b)}
const {CAST,models}=Function(`
const {cos,sin,abs,min,max,pow,exp,floor,sqrt,PI}=Math,TAU=2*PI,mesh=a=>a
${cut('const unit3=','const jellyLift=')}
${cut('function makeRayLive(){','const JELLY_VS=')}
${cut('// ---- The cast:','const CAST_FLEX')}
${cut('function makeCorals(lite){','const REEFLIGHT=')}
${cut('function makeTiny(){','let reef=null')}
${cut('function makeGardenShapes(){','// Three outcrops')}
${cut('const TSHELL','const TURTLE_VS=')}
const shape=s=>[[s.P,3],[s.N,3],null,[s.Q,3]],models=[]
for(const id in CAST)models.push([id,makeCast(CAST[id])])
models.push(['turtle',makeTurtleCast()],['manta',makeRayLive()],['jellyfish',makeJellyLive()])
const near=makeCorals(false)[0],far=makeCorals(true)[0],garden=makeGardenShapes();['table','staghorn','fan','barrel','whips','lettuce'].forEach((n,i)=>models.push([n,shape(near[i])],[n+'_far',shape(far[i])]))
;['anemone','grass','tubes','clam'].forEach((n,i)=>models.push([n,shape(garden[6+i])]))
models.push(['anthias',[[makeTiny()[0][0],3]]])
return {CAST,models}`)()
// Faces the CPU painter can afford: a schooling fish is drawn hundreds of times, a visitor once.
const SCHOOL=['amberjack','trevally','sardine','barracuda','bannerfish','tuna','fusilier','mahi','clownfish','chromis','remora']
const budget=id=>SCHOOL.includes(id)?120:id==='anthias'?10:CAST[id]?420:{turtle:520,manta:420,jellyfish:420,anemone:360}[id]??(id.endsWith('_far')?90:200)

const ONE=32767
const biggest=(a,k)=>a.reduce((m,v)=>k.reduce((n,i)=>Math.max(n,Math.abs(v[i])),m),0)||1
function points(attrs){const n=attrs[0][0].length/attrs[0][1],get=(s,i)=>attrs[s]?Array.from(attrs[s][0].slice(i*attrs[s][1],(i+1)*attrs[s][1])):[]
 return Array.from({length:n},(_,i)=>{const v=[...get(0,i),...(attrs[1]?get(1,i):[0,0,0]),attrs[2]?get(2,i)[0]:0,...(attrs[3]?[...get(3,i),0].slice(0,3):[0,0,0])]
  if(v.length!==10||!v.every(Number.isFinite))throw Error('a point is not a number');return v})}
// The reduced mesh: edges are folded away one at a time, the one that moves the surface least first (Garland and Heckbert's quadrics). A point only ever moves onto its
// neighbour, so every point left is one of the page's own and keeps its place on the sheet. An edge between two parts, or on an open rim, resists.
function reduce(v,target){
 const at=new Map(),pos=[],id=v.map(p=>{const k=p.slice(0,3).map(x=>Math.round(x*1e5)).join()+';'+Math.floor(p[6]+.05);if(!at.has(k)){at.set(k,pos.length);pos.push(p.slice(0,3))}return at.get(k)})
 let faces=[];for(let i=0;i<v.length;i+=3){const f=[id[i],id[i+1],id[i+2]];if(f[0]!==f[1]&&f[1]!==f[2]&&f[2]!==f[0])faces.push({p:f,c:[v[i],v[i+1],v[i+2]],on:true})}
 const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len=a=>Math.hypot(...a),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
 const Q=pos.map(()=>new Float64Array(10)),add=(q,n,d,w)=>{const p=[...n,d];let k=0;for(let i=0;i<4;i++)for(let j=i;j<4;j++)q[k++]+=w*p[i]*p[j]}
 const cost=(q,p)=>q[0]*p[0]*p[0]+2*q[1]*p[0]*p[1]+2*q[2]*p[0]*p[2]+2*q[3]*p[0]+q[4]*p[1]*p[1]+2*q[5]*p[1]*p[2]+2*q[6]*p[1]+q[7]*p[2]*p[2]+2*q[8]*p[2]+q[9]
 const of=pos.map(()=>new Set()),rim=new Map()
 faces.forEach((f,i)=>{const [a,b,c]=f.p.map(k=>pos[k]),n=cross(sub(b,a),sub(c,a)),l=len(n);f.p.forEach(k=>of[k].add(i));if(l>1e-14){const u=n.map(x=>x/l);for(const k of f.p)add(Q[k],u,-dot(u,a),l)}
  for(let e=0;e<3;e++){const x=f.p[e],y=f.p[(e+1)%3],k=x<y?x+','+y:y+','+x;rim.set(k,rim.has(k)?null:[x,y,n])}})
 for(const r of rim.values())if(r){const [x,y,n]=r,d=sub(pos[y],pos[x]),m=cross(d,n),l=len(m);if(l>1e-14){const u=m.map(q=>q/l);for(const k of [x,y])add(Q[k],u,-dot(u,pos[x]),4*dot(d,d))}}
 let live=faces.length;const stamp=new Uint32Array(pos.length),heap=[],up=(h,i)=>{while(i){const p=(i-1)>>1;if(h[p][0]<=h[i][0])break;[h[p],h[i]]=[h[i],h[p]];i=p}},push=x=>{heap.push(x);up(heap,heap.length-1)},pop=()=>{const r=heap[0],l=heap.pop();if(heap.length){heap[0]=l;let i=0;for(;;){let c=2*i+1;if(c>=heap.length)break;if(c+1<heap.length&&heap[c+1][0]<heap[c][0])c++;if(heap[i][0]<=heap[c][0])break;[heap[i],heap[c]]=[heap[c],heap[i]];i=c}}return r}
 const offer=(a,b)=>{const q=Q[a].map((x,i)=>x+Q[b][i]);push([Math.max(0,cost(q,pos[b]))+1e-12*len(sub(pos[a],pos[b])),a,b,stamp[a],stamp[b]])}
 faces.forEach(f=>{for(let e=0;e<3;e++){const x=f.p[e],y=f.p[(e+1)%3];offer(x,y);offer(y,x)}})
 while(live>target&&heap.length){const [,a,b,sa,sb]=pop();if(stamp[a]!==sa||stamp[b]!==sb||!of[a].size)continue
  // A fold that turns a face over is left alone.
  let turns=false;for(const i of of[a]){const f=faces[i];if(f.p.includes(b))continue;const p=f.p.map(k=>pos[k]),q=f.p.map(k=>pos[k===a?b:k]),n=cross(sub(p[1],p[0]),sub(p[2],p[0])),m=cross(sub(q[1],q[0]),sub(q[2],q[0]));if(dot(n,m)<.05*len(n)*len(m)){turns=true;break}}
  if(turns)continue
  const kept=[];for(const i of of[b])faces[i].p.forEach((k,j)=>{if(k===b)kept.push(faces[i].c[j])})
  for(const i of [...of[a]]){const f=faces[i];if(f.p.includes(b)){f.on=false;live--;f.p.forEach(k=>of[k].delete(i));continue}
   const j=f.p.indexOf(a),c=f.c[j];f.p[j]=b;f.c[j]=kept.reduce((m,x)=>{const d=[3,4,5,7,8,9].reduce((s,k)=>s+(x[k]-c[k])**2,0);return d<m[0]?[d,x]:m},[Infinity,kept[0]])[1];of[b].add(i)}
  of[a].clear();Q[b]=Q[a].map((x,i)=>x+Q[b][i]);stamp[a]++;stamp[b]++
  const around=new Set();for(const i of of[b])for(const k of faces[i].p)if(k!==b)around.add(k);for(const k of around){offer(k,b);offer(b,k)}}
 return faces.filter(f=>f.on).flatMap(f=>f.c)}

const out=['/* Rebuild with node tools/dive_mesh.mjs. */','#include "dive_mesh.h"'],stats=[]
function index(name,data,ps,qs,neighbours){
 const unique=new Map(),ix=[]
 for(const v of data){const k=`{{${v.slice(0,3).map(x=>Math.round(x/ps*ONE))}},{${v.slice(3,6).map(x=>Math.round(Math.max(-1,Math.min(1,x))*ONE))}},{${v.slice(7).map(x=>Math.round(x/qs*ONE))}},${Math.round(v[6]*10)}}`
  if(!unique.has(k))unique.set(k,unique.size);ix.push(unique.get(k))}
 if(unique.size>65535)throw Error(name+' has too many points for 16-bit indices')
 const rows=(t,n,a)=>{out.push(`static const ${t} ${n}[] = {`);for(let i=0;i<a.length;i+=24)out.push(a.slice(i,i+24).join(',')+',');out.push('};')}
 out.push(`static const dive_vertex ${name}[] = {`,...Array.from(unique.keys(),k=>k+','),'};');rows('uint16_t',name+'_ix',ix);let adj='0'
 if(neighbours){const edges=new Map(),across=ix.map(()=>65535);ix.forEach((_,i)=>{const b=i-i%3,p=j=>{const v=data[b+(i+j)%3];return v.slice(0,3).map(x=>Math.round(x*1e5)).join()+';'+Math.floor(v[6]+.05)},k=[p(1),p(2)].sort().join('/');if(edges.has(k)){const j=edges.get(k);across[i]=Math.floor(j/3);across[j]=Math.floor(i/3);edges.delete(k)}else edges.set(k,i)});adj=name+'_adj';rows('uint16_t',adj,across)}
 return [`{${name},${name}_ix,${adj},${unique.size},${ix.length/3}}`,unique.size,ix.length/3]}
const q16=v=>'{'+v.map(x=>Math.round(x*65536))+'}'
const rows=models.map(([id,attrs])=>{const a=points(attrs),ps=biggest(a,[0,1,2]),qs=biggest(a,[7,8,9]),less=reduce(a,budget(id)),D=CAST[id]
 const [full,n,f]=index(id+'_full',a,ps,qs,false),[cpu,m,g]=index(id+'_cpu',less,ps,qs,true);stats.push([id,n,f,m,g])
 return `{"${id}",${full},${cpu},${Math.round(ps*65536)},${Math.round(qs*65536)},${D?D.sp:-1},${D?Math.round((D.mode||0)*65536):0},${q16(D?[].concat(D.wave):[0])},${q16(D?D.eye.slice(0,3):[0,0,0])}},`})
out.push('const dive_model dive_models[DIVE_MODELS] = {',...rows,'};','')
const target=process.argv[2]??fileURLToPath(new URL('../engine/dive_mesh.c',import.meta.url))
writeFileSync(target+'.tmp',out.join('\n'));renameSync(target+'.tmp',target)
for(const s of stats)console.log(s[0].padEnd(14)+`full ${s[1]} points ${s[2]} faces, reduced ${s[3]} points ${s[4]} faces`)
