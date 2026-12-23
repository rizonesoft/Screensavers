// Generate tests/scene_vectors.h in scratch. JavaScript doubles are the
// reference for shader equations. Execute only the trusted design checkout.
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
const page=readFileSync(new URL('../design/screensavers.html',import.meta.url),'utf8')
function slice(begin,end){
  const i=page.indexOf(begin),j=page.indexOf(end,i)
  if(i<0||j<0)throw Error(begin)
  return page.slice(i,j)
}
const {cos,sin,sqrt,hypot,PI}=Math, TAU=PI*2
const ref=runInNewContext([
  // The approved scenes: the living clouds, the dive and the second look are off, so Starfield's flight and Drift's eye are the approved ones.
  'const {cos,sin,sqrt,pow,PI,min,max}=Math,TAU=2*PI,starLive=0,driftLive=0,secondLook=0',
  slice('let seed=12345','let g,W,H,S'),
  slice('const seeds=n=>','\n'),
  'for(let i=0;i<65536;i++)rand()',
  slice('const skySeeds=','\n'),
  slice('const TILE=18,spectrum=', 'let sea,fishMesh'),
  slice('function kindSeeds','function makeFish'),
  'function flight(t,w,h){const wr=TAU/46;',
  slice('const pulse=.5-.5*cos(wr*t)','cloudNoise??='),
  'return [dist,speed,roll,cx*w/h,cy,w/h]}',
  'function view(t,w,h){const fov=.6,aspect=w/h;',
  slice('const dive=driftLive&&HDR','seaMap(t)\n'),
  'return [...eye,...F,...R,...U,...sunW,...sunA,...cam.lens]}',
  ';({skySeeds,yellowlineSeeds,snowSeeds,starSeeds,kindSeeds,spectrum,KINDS,chooseCompany,flight,view})'
].join('\n'),{},{timeout:2000})
const unit=v=>v.map(x=>x/hypot(...v))
const scale=(v,s)=>v.map(x=>x*s)
const add=(...vs)=>vs.reduce((a,b)=>a.map((x,i)=>x+b[i]))
const cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u]
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const axis=unit([.25,.8,.55])
const q=x=>Math.round(x*2**40)
if(process.argv[2]==='--transitions'){
  const moments=[]
  for(let minute=1;minute<=9;minute++)for(const delta of [-1,0,1]){
    const ms=60000*minute+delta,t=ms/1000,cam=ref.view(t,960,540)
    const rows=ref.chooseCompany(t).flatMap(({kind,age})=>animals(kind,t,age).map((v,i)=>{
      const p=v.slice(0,3).map((a,j)=>a-cam[j]),depth=dot(p,cam.slice(3,6))
      const x=480+450*dot(p,cam.slice(6,9))/depth,y=270-450*dot(p,cam.slice(9,12))/depth
      return [ref.KINDS.indexOf(kind),i,...v.slice(0,3),x,y,depth,v[7]]
    }))
    moments.push([ms,rows])
  }
  await new Promise(resolve=>process.stdout.write(JSON.stringify(moments),resolve))
  process.exit(0)
}
const row=(...values)=>console.log('    {'+values.join(',')+'},')
const table=(name,width)=>console.log('};\nstatic const int64_t '+name+'[]['+width+'] = {')
console.log('/* Reference outputs from tools/scene_reference.mjs */')
console.log('static const int64_t cameras[][33] = {')
const times=[0,1,3000,38000,45999,46000,59999,60000,140000,345000,490000,539999,540000,540001,
             1234567,4567890,7777777,12222222,18000000,23456789,28800000,32768000,35999999,36000000]
for(const [i,ms] of times.entries()){
  const t=ms/1000,[w,h]=[[7680,1],[1,4320],[1,1],[7680,4320],[960,540]][i%5]
  row(ms,w,h,...[...ref.flight(t,w,h),...ref.view(t,w,h),.235,.56*w/h,.56,t*.0022].map(q))
}
table('water',9)
for(const ms of [...times,12345678]){
  for(const e of ref.spectrum){
    row(ms,e.kx,e.kz,...[e.k,e.a,e.w,ref.spectrum.focus,(e.p+e.w*ms/1000)%TAU,(e.p+e.w*ms*.0008)%TAU].map(q))
  }
}
table('folds',5)
for(let k=0;k<3;k++)for(let i=0;i<=100;i++){
  const x=-13+26*i/100,ms=times[i%times.length],s=ms/1000*(.03+.006*k)
  const z=1.75+k*1.55+k*k*.42+(.55+.20*k)*sin(x*.62+k*2.3+s*1.7)
    +.30*sin(x*1.45-k*1.1-s*2.9+.8*sin(x*.5+s))+.105*sin(x*3.6+s*6.1+k)+.034*sin(x*8.3-s*9.7+1.3*sin(x*2.1))
  row(ms,k,q(x),q(s),q(z))
}
// Rotate the basis independently so every star can be checked at every time.
table('rotations',10)
for(const ms of times){
  const a=ms*.0022/1000
  row(ms,...[[1,0,0],[0,1,0],[0,0,1]].flatMap(d=>
    add(scale(d,cos(a)),scale(cross(axis,d),sin(a)),scale(axis,dot(axis,d)*(1-cos(a)))).map(q)))
}
table('sky_vectors',3)
const stars=Float32Array.from(ref.skySeeds)
for(let i=0;i<2600;i++){
  const y=stars[8*i]*2-1,f=stars[8*i+1]*6.2831853,r=sqrt(1-y*y)
  row(...[r*cos(f),y,r*sin(f)].map(q))
}
function smooth(x){x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)}
function fish(t,age,sc,v){
  const {form,crowd,span,lane}=sc,r=v.slice(0,4),e=v.slice(4)
  const sink=26*(1-smooth(age/12)*smooth((180-age)/12))
  const path=s=>[lane[0]*sin(s*span[0]+span[3]),lane[1]-sink+span[1]*sin(s*span[0]*1.37+span[3]*2.1),
                 lane[2]+lane[3]*sin(s*span[0]*.73+span[3]*1.7)]
  const s=t-crowd[0]*r[0],fw=unit(add(path(s+.25),scale(path(s-.25),-1)))
  const sd=unit(cross(fw,[0,1,0])),up=cross(sd,fw)
  const [dx,dy]=[0,1].map(i=>(r[i+1]+e[i+2]-1)*crowd[i+1]*(.8+.3*sin(s*.21))+
                                  .22*form[0]*sin(t*(i?.57:.71)+e[i]*40))
  const c=add(path(s),scale(sd,dx),[0,dy,0],scale(fw,(r[3]-.5)*crowd[3]))
  const dir=unit(add(fw,scale(sd,.1*sin(t*.6+e[1]*30)),scale(up,.05*sin(t*.5+e[0]*50))))
  const cover=.7*smooth((dy/(crowd[2]+.001)+.75)/1.55)+.3*smooth((Math.abs(dx/(crowd[1]+.001))-.1)/.7)
  return [...c,...dir,t*form[1]*(.85+.3*e[1])+e[2]*60,form[0]*(.86+.28*e[0]),
          form[2]*(.91+.18*e[1]),.16*sin(t*.83+e[1]*44)+.1*sin(t*1.7+e[0]*31),e[2],e[1],cover,.70+.60*e[0]]
}
function animals(k,t,age){
  if(k.schools){
    const n=k.schools.reduce((sum,a)=>sum+a.n,0)
    const seeds=k.id==='yellowline'?Float32Array.from(ref.yellowlineSeeds):ref.kindSeeds(n,k.seed)
    let i=0
    return k.schools.flatMap(sc=>Array.from({length:sc.n},()=>fish(t,age,sc,seeds.slice(i*8,++i*8))))
  }
  if(k.mode==='manta'){
    const s=(age-16)/19-1
    if(Math.abs(s)>1)return []
    return [[-19*s,-6.6-1.1*cos(s*2.2),-10.5-2.2*s*s,...unit([-19,2.42*sin(s*2.2),-4.4*s]),t*1.45,k.size,1,0,0,0]]
  }
  if(k.mode==='turtle'){
    const s=age/90-1
    return [[18*s,-8.6+.45*sin(t*.35),-9.6-2.2*s*s,...unit([18,.2*cos(t*.35),-4.4*s]),t*1.15,k.size,1,.22,0,0]]
  }
  const offset=(age<90?-1:1)*(1-smooth(age/18)*smooth((180-age)/18))*16.5
  return k.pods.map(([x,y,z,p,size])=>{
    const cyc=t*1.65+p
    return [x+.35*sin(t*.22+p),y+offset+.22*sin(cyc-.7)+.08*sin(2*cyc-1.2),z+.25*cos(t*.19+p),
            0,1,0,.5+.5*sin(cyc),size*k.size,1,0,0,0]
  })
}
const groups=[],swimmers=[]
for(const ms of [0,3000,15999,16000,38000,54000,54001,59999,60000,120000,129000,140000,215000,291000,299999,300000,345000,490000,539999,540000,36000000]){
  const t=ms/1000
  for(const [slot,{kind,age}] of ref.chooseCompany(t).entries()){
    const rows=animals(kind,t,age)
    groups.push([ms,slot,ref.KINDS.indexOf(kind),q(age),rows.length])
    if([3000,38000,129000,140000,291000,345000,490000,36000000].includes(ms))
      rows.forEach((v,i)=>swimmers.push([ms,slot,i,...v.map(q)]))
    else if(rows.length) swimmers.push([ms,slot,0,...rows[0].map(q)])
  }
}
table('groups',5)
for(const r of groups)row(...r)
table('swimmers',17)
for(const r of swimmers)row(...r)
console.log('};')
