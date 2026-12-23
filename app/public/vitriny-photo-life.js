import * as THREE from '/vendor/three/three.module.js';

const PEOPLE=[
{src:'/assets/pessoa-1.png',h:1.7},
{src:'/assets/pessoa-2.png',h:1.74},
{src:'/assets/pessoa-3.png',h:1.68},
{src:'/assets/pessoa-4.png',h:1.72}
];
const AGENTS=[
{src:'/assets/agente-1.png',label:'VENDAS'},
{src:'/assets/agente-2.png',label:'SUPORTE AO LOJISTA'},
{src:'/assets/agente-3.png',label:'CONTEUDO'},
{src:'/assets/agente-4.png',label:'TRAFEGO E ADS'}
];
// Avenida central: asfalto z=93..107 (centro z=100); faixas z=96.4 e z=103.6, uma por sentido; calcadas z=87.5..93 e z=107..112.5. Todos os carros circulam so no asfalto, no eixo X.
const CARS=[
{src:'/assets/carro-1.png',axis:'x',lane:103.6,dir:1,start:-120},
{src:'/assets/carro-2.png',axis:'x',lane:96.4,dir:-1,start:120},
{src:'/assets/carro-3.png',axis:'x',lane:96.4,dir:-1,start:-40}
];

function makeLabel(text){
const c=document.createElement('canvas');
c.width=512;c.height=128;
const ctx=c.getContext('2d');
ctx.fillStyle='rgba(8,14,26,0.82)';
ctx.beginPath();
if(ctx.roundRect){ctx.roundRect(6,22,500,84,34);}else{ctx.rect(6,22,500,84);}
ctx.fill();
ctx.font='700 42px system-ui, sans-serif';
ctx.textAlign='center';ctx.textBaseline='middle';
ctx.fillStyle='#ffffff';
ctx.fillText(text,256,66);
const tex=new THREE.CanvasTexture(c);
tex.colorSpace=THREE.SRGBColorSpace;
return tex;
}

export function mountPhotoLife({scene}){
const group=new THREE.Group();
group.name='photo-life';
scene.add(group);
const loader=new THREE.TextureLoader();
const walkers=[];
for(let i=0;i<8;i++){
const def=PEOPLE[i%PEOPLE.length];
const mat=new THREE.SpriteMaterial({transparent:true,alphaTest:0.05});
const sp=new THREE.Sprite(mat);
loader.load(def.src,function(tex){
tex.colorSpace=THREE.SRGBColorSpace;
mat.map=tex;mat.needsUpdate=true;
const aspect=tex.image.width/tex.image.height;
sp.scale.set(def.h*aspect,def.h,1);
});
sp.position.y=def.h/2+0.18;
group.add(sp);
walkers.push({sp:sp,h:def.h,phase:i*2.399963,radius:36+(i%3)*2,speed:0.20+(i%4)*0.012});
}
AGENTS.forEach(function(def,i){
const mat=new THREE.SpriteMaterial({transparent:true,alphaTest:0.05});
const sp=new THREE.Sprite(mat);
const h=1.76;
loader.load(def.src,function(tex){
tex.colorSpace=THREE.SRGBColorSpace;
mat.map=tex;mat.needsUpdate=true;
const a=tex.image.width/tex.image.height;
sp.scale.set(h*a,h,1);
});
const ang=Math.PI*(0.15+i*0.12);
const r=58;
sp.position.set(Math.sin(ang)*r,h/2+0.18,Math.cos(ang)*r);
group.add(sp);
const lm=new THREE.SpriteMaterial({map:makeLabel(def.label),transparent:true,depthWrite:false});
const ls=new THREE.Sprite(lm);
ls.scale.set(3.4,0.85,1);
ls.position.set(sp.position.x,h+0.55,sp.position.z);
group.add(ls);
});
const carMeshes=[];
CARS.forEach(function(def){
const mat=new THREE.MeshBasicMaterial({transparent:true,alphaTest:0.05,side:THREE.DoubleSide});
const mesh=new THREE.Mesh(new THREE.PlaneGeometry(4.6,1.8),mat);
loader.load(def.src,function(tex){
tex.colorSpace=THREE.SRGBColorSpace;
mat.map=tex;mat.needsUpdate=true;
});
if(def.axis==='x'){
mesh.rotation.y=def.dir>0?Math.PI:0;
mesh.position.set(def.start,1.34,def.lane);
}else{
mesh.rotation.y=Math.PI/2;
mesh.position.set(def.lane,0.95,def.start);
}
group.add(mesh);
carMeshes.push({mesh:mesh,axis:def.axis,dir:def.dir,pos:def.start});
});
let last=performance.now();
let elapsed=0;
function loop(now){
requestAnimationFrame(loop);
const dt=Math.min(0.05,(now-last)/1000);last=now;
if(document.hidden)return;
elapsed+=dt;
for(const w of walkers){
const a=elapsed*w.speed+w.phase;
w.sp.position.x=Math.sin(a)*w.radius;
w.sp.position.z=Math.cos(a)*w.radius;
w.sp.position.y=w.h/2+0.18+Math.abs(Math.sin(elapsed*2.1+w.phase))*0.045;
}
for(const c of carMeshes){
c.pos+=c.dir*12*dt;
if(c.axis==='x'){
if(c.pos>312)c.pos=-312;
if(c.pos<-312)c.pos=312;
c.mesh.position.x=c.pos;
}else{
if(c.pos>290)c.pos=-290;
if(c.pos<-292)c.pos=288;
c.mesh.position.z=c.pos;
}
}
}
requestAnimationFrame(loop);
return{group:group,dispose:function(){scene.remove(group);}};
}
