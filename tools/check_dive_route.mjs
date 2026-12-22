// Measure the dive's way from the design page: node tools/check_dive_route.mjs [seconds] [seed ...]
// The page's own functions are run as they stand. It fails when the viewer jolts, turns fast, nears rock, or a place comes twice.
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const page=readFileSync(new URL('../design/screensavers.html',import.meta.url),'utf8')
const cut=(from,to)=>{const a=page.indexOf(from),b=page.indexOf(to,a);if(a<0||b<0)throw Error('the page has no '+(a<0?from:to));return page.slice(a,b)}
// Metres a second, metres a second squared, degrees a second, metres to an outcrop, metres left to the wall when its relief stands as high as it can: 2.2 on rock, a quarter of that on sand.
export const BOUNDS={speed:1.3,jolt:.5,turn:6,outcrop:.9,wall:0}
export const dive=Function(`const {floor,sin,cos,sqrt,abs,min,max,exp,pow,PI}=Math,TAU=2*PI,location={hash:''}
${cut('const ease01=','const JELLYBEAT=')}
${cut('// ---- The dive.','// ---- What each animal does')}
${cut('const FLAT=','let outcropSheet=null')}
const pw=(a,b)=>pow(max(0,a),b),mix=(a,b,f)=>a+(b-a)*f
function form(F,X){const u=(X-F.form0)/75,i=min(3,max(0,floor(u))),f=ease01(.2,.8,u-i),m=(A,j)=>mix(A[i*4+j],A[i*4+4+j],f);return {A:[0,1,2,3].map(j=>m(F.formA,j)),sand:m(F.formB,3),two:ease01(.05,.55,mix(F.farSide[i],i<3?F.farSide[i+1]:0,f))}}
function knoll(F,X){const u=(X-F.form0)/75,c=min(4,max(0,floor(u+.5)));let h=0;for(let i=max(0,c-1);i<=min(4,c+1);i++){const b=F.formB.slice(i*4,i*4+4),d=(X-F.form0-75*i-b[1])/max(1,b[2]);h+=b[0]*exp(-d*d)}return h}
// The page's wall() in numbers of double precision.
function wall(F,X0,v,side){const {A,sand,two}=form(F,X0),p0=ease01(.02,.8,A[0]+.1*sin(X0*.19+F.phase)),r=side<0?p0*two:p0,X=X0+F.phase+(side<0?211:0),gr=pow(.5+.5*sin(X*.55+1.3*sin(X*.19)),2)*A[3],q=ease01(6,8,A[2])
 let zc=-17.2-3.6*sin(X*.047+1)-1.4*sin(X*.13)-2.4*gr-9*(1-r)+A[2];const top=mix(-44,-9.6+1.2*sin(X*.071)+.8*sin(X*.23)-1.4*gr+A[1]+knoll(F,X0)*(side<0?.5:1)+(.34*sin(X*1.31+2*sin(X*.37))+.24*sin(X*2.63+1))*(1-sand),r)
 zc=mix(zc,-8.5-1.4*sin(X*.11+1)-.8*sin(X*.31)-1.1*gr-14*(1-r),q);let p
 if(v<.6){const g=v/.6,y=mix(top-19,top,1-pw(1-g,1.25)),b=1-g;p=[X0,y,zc+mix(mix(6.6,2.6,q)*pw(b,1.5),16*pw(b,.55),ease01(.5,1,sand))+1.5*sin(y*.55+X*.21)*b+.9*sin(y*1.3-X*.37)*(1-g*g)]}
 else{const h=(v-.6)/.4,z=zc-34*pw(h,1.55);p=[X0,top-1.1*sin(3.14159*min(1,h*2.4))*.6+.7*sin(X*.31+z*.4)*min(1,h*6)*(1-.7*sand)+.035*(zc-z),z]}
 if(side<0)p[2]=-p[2];return p}
return {
 route(seed,seconds){driftSeed=seed;const d=.25,o={speed:0,jolt:0,turn:0,outcrop:99,wall:99};let p0,v0,y0
  for(let t=0;t<seconds;t+=d){const c=diveCam(t),e=[c.eye[0]+c.base,c.eye[1],c.eye[2]]
   if(p0){const v=e.map((x,i)=>(x-p0[i])/d);o.speed=max(o.speed,Math.hypot(...v));if(v0)o.jolt=max(o.jolt,Math.hypot(...v.map((x,i)=>(x-v0[i])/d)));o.turn=max(o.turn,abs(c.yaw-y0)/d*180/PI);v0=v}p0=e;y0=c.yaw
   for(const {s,ox} of inSight(c,t))if(s.outcrop){const [wx,wz]=WIDE[s.outcrop],G=outcropPlan(s);for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++){const x=c.eye[0]-ox+i*.35,z=c.eye[2]-s.z+j*.35,u=x/wx,w=z<0?z/wx/wz:z/wx;if(abs(u)>9||w<-4.7||w>5.8)continue
    const y=s.top+gardenHeight(u,w,G.g,G.flat),gap=c.eye[1]>y?Math.hypot(i*.35,j*.35,y-c.eye[1]):c.eye[1]-y;o.outcrop=min(o.outcrop,gap)}}
   if(t%2===0){const F=formsAt(c);for(const side of F.two?[1,-1]:[1])for(let i=-5;i<=5;i++)for(let v=0;v<=1;v+=.025)o.wall=min(o.wall,Math.hypot(...wall(F,c.eye[0]+i,v,side).map((x,j)=>x-c.eye[j]))-2.2*(1-.75*form(F,c.eye[0]+i).sand))}}
  return o},
 places(seed,count){driftSeed=seed;const seen=new Set(),kinds={};let twice=0,before='';for(let k=0;k<count;k++){const s=sceneOf(k);seen.add(JSON.stringify([s.habitat,s.homes,s.guest,s.way,s.a,s.b,s.side,s.x]));if(s.habitat===before&&s.habitat!=='blue')twice++;before=s.habitat;kinds[s.habitat]=(kinds[s.habitat]||0)+1}return {count,different:seen.size,twice,kinds}},
 scene:(seed,k)=>{driftSeed=seed;return sceneOf(k)},cam:(seed,t)=>{driftSeed=seed;return diveCam(t)}}`)()
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const seconds=Number(process.argv[2]??5400),seeds=process.argv.slice(3).map(Number);let bad=0
 for(const seed of seeds.length?seeds:[12345,7,99,2026]){const r=dive.route(seed,seconds),p=dive.places(seed,2000),wrong=[]
  for(const k of ['speed','jolt','turn'])if(r[k]>BOUNDS[k])wrong.push(k);for(const k of ['outcrop','wall'])if(r[k]<BOUNDS[k])wrong.push(k);if(p.different!==p.count)wrong.push('a place came twice');if(p.twice)wrong.push('one kind of place twice running')
  bad+=wrong.length;console.log(`seed ${seed}: `+Object.entries(r).map(([k,v])=>k+' '+v.toFixed(2)).join(', ')+`; ${p.different} of ${p.count} places different`+(wrong.length?'; WRONG: '+wrong.join(', '):''))}
 process.exitCode=bad?1:0}
