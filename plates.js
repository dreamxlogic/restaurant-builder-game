// Finished plates. Each sauce was photographed with its food; every garnish and cooking style is its own cut-out layer,
// with its shadow, so any of them can be combined.
const PACK={},LAYERS=(m,v)=>{PACK[m]=v};
const Dish=(()=>{
  const W=1500,H=940,XW=2100,CY=.49,K=W/1360,cv=document.getElementById('dish'),hl=document.getElementById('hl'),store={},maps={};
  const CX={scallops:.37,beef:.41,duck:.40,salmon:.40,shrimp:.375,pasta:.35,risotto:.36,soup:.385,lobster:.40,wagyu:.41,burrata:.375,cauli:.375,ravioli:.385,chicken:.39,lamb:.39,octopus:.38,cod:.39,tuna:.385};
  // all garnishes and cooking styles of one main arrive in one file
  const packs={},pack=m=>packs[m]=packs[m]||new Promise((ok,no)=>{const s=document.createElement('script');s.src=`lay/${m}.js`;s.onload=()=>PACK[m]?ok(PACK[m]):no(new Error(m));s.onerror=()=>{delete packs[m];s.remove();no(new Error(m))};document.head.append(s)});
  const load=async k=>{if(!k.startsWith('lay/'))return Room.img(k);const[,m,n]=k.match(/^lay\/(\w+)\.(.+)\.webp$/);return Room.img('data:image/webp;base64,'+(await pack(m))[n])};
  const get=k=>store[k]=store[k]||load(k).catch(e=>{delete store[k];throw e}),mapOf=k=>maps[k]=maps[k]||Room.img(MAPS[k]);
  const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c},calm=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
  // only sauces that have been photographed with a main are offered on it
  const body=m=>m==='wagyu'?'beef':m;for(const m in FOR)FOR[m].sauce=FOR[m].sauce.filter(k=>MAPS[`${body(m)}.${k}`]);
  const own=(m,n)=>LAY[m]?.[n]?m:LAY[body(m)]?.[n]?body(m):null,PHOTO={p_white:'white',p_charcoal:'stone'},
    // other plates are their own photograph, and the food is lifted onto them with its shadow
    alt=d=>d.plate&&!PHOTO[d.plate]&&plateOk(d.main,d.sauce,d.plate),plateOk=(m,k,p)=>!!PHOTO[p]||PLATED.includes((m==='soup'?'soup_':'')+p.slice(2))&&!!own(m,`p_${k}`),base=d=>alt(d)?`img/pl_${d.main==='soup'?'soup_':''}${d.plate.slice(2)}.jpg`:`plates/${body(d.main)}.${d.sauce}.${d.plate==='p_charcoal'?'stone':'white'}.jpg`;
  const has=(m,n)=>!!own(m,n),cookLayer=d=>{const c=d.cook||'classic';if(LOOK[d.main]===c)return null;return[`c_${c}`,`c_${c}.${d.sauce}`].find(n=>has(d.main,n))||null};
  const layersOf=d=>[cookLayer(d),d.accent,d.side,d.top].filter(n=>n&&has(d.main,n)).map(n=>({n,m:own(d.main,n),b:LAY[own(d.main,n)][n],src:`lay/${own(d.main,n)}.${n}.webp`,cook:n.startsWith('c_')}));
  const rgb=c=>`rgb(${c.join(',')})`;
  // shade: sauces and meat darken toward their own color, the plate toward black
  function shade(d,map){const c=mk(340,213),g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingEnabled=false;g.drawImage(map,0,0);const im=g.getImageData(0,0,340,213),a=im.data,s=TINT[`${body(d.main)}.${d.sauce}`]||[0,0,0],m=TINT[d.main]||[0,0,0];for(let i=0;i<a.length;i+=4){const z=Math.round(a[i]/50),t=z===2?s:z===1?m:[0,0,0];a[i]=t[0];a[i+1]=t[1];a[i+2]=t[2];a[i+3]=255}g.putImageData(im,0,0);return c}
  // draw a dish, or just a part of it. r = the part in 1360 by 852 space, w by h = the picture wanted
  async function compose(d,r=[0,0,1360,852],w=W,h=H){
    const L=layersOf(d);if(alt(d)){const o=own(d.main,`p_${d.sauce}`);L.unshift({n:'p_',m:o,b:LAY[o][`p_${d.sauce}`],src:`lay/${o}.p_${d.sauce}.webp`,food:1})}const[im,mp,...pics]=await Promise.all([get(base(d)),L.length?mapOf(`${body(d.main)}.${d.sauce}`):null,...L.map(l=>get(l.src))]),c=mk(w,h),g=c.getContext('2d'),sx=w/r[2],sy=h/r[3];
    g.imageSmoothingQuality='high';g.setTransform(sx,0,0,sy,-r[0]*sx,-r[1]*sy);g.drawImage(im,0,0,1360,852);if(!L.length)return c;const sh=shade(d,mp);
    L.forEach((l,i)=>{const[x,y,a,b]=l.b,p=pics[i];if(!l.cook){const hh=Math.ceil(b/2),t=mk(Math.ceil(a/2),hh),q=t.getContext('2d');q.imageSmoothingQuality='high';if(l.food){q.fillStyle='#1c1410';q.fillRect(0,0,t.width,hh)}else q.drawImage(sh,x/4,y/4,a/4,b/4,0,0,t.width,hh);q.globalCompositeOperation='destination-in';q.drawImage(p,0,b,t.width,hh,0,0,t.width,hh);g.globalCompositeOperation='multiply';g.drawImage(t,x,y,t.width*2,hh*2);g.globalCompositeOperation='source-over'}
      g.drawImage(p,0,0,a,b,x,y,a,b)});return c;
  }
  const wideOf=im=>{const c=mk(XW,H),g=c.getContext('2d');g.drawImage(im,0,0);g.setTransform(-1,0,0,1,2*W,0);g.drawImage(im,0,0);return c};
  // a close look at one choice, on the dish being made
  const tiles={};function tile(d,slot,id,ratio=4/3){
    const e={...d,[slot]:id};if(slot==='main'){e.cook=null;e.top=e.accent=e.side=null;if(!FOR[id].sauce.includes(e.sauce))e.sauce=FOR[id].sauce[0]}if(slot==='sauce'||slot==='cook')e.top=e.accent=e.side=null;if(slot==='cook')e.cook=id;const k=[e.main,e.cook,e.sauce,e.top,e.accent,e.side,e.plate,slot].join();
    return tiles[k]=tiles[k]||(async()=>{let r;const m=e.main,cx=CX[m]*1360;if(slot==='top'||slot==='accent'||slot==='side'){const b=LAY[own(m,id)]?.[id];if(!b)return'';let w=Math.max(b[2]*(slot==='side'?.92:1),230),h=w/ratio;if(h<b[3]*.9){h=b[3]*.9;w=h*ratio}r=[b[0]+b[2]/2-w/2-(slot==='top'?10:20),b[1]+b[3]/2-h/2-(slot==='top'?0:14),w,h]}
      else if(slot==='sauce'){const h=m==='soup'?470:330;r=[cx-h*ratio/2,m==='soup'?190:m==='pasta'||m==='risotto'?330:410,h*ratio,h]}else if(slot==='cook'){const h=m==='soup'?430:m==='pasta'?470:400;r=[cx-h*ratio/2,m==='soup'?210:m==='pasta'?70:150,h*ratio,h]}else{const h=560;r=[cx-h*ratio/2,130,h*ratio,h]}
      r[0]=Math.max(0,Math.min(1360-r[2],r[0]));r[1]=Math.max(0,Math.min(852-r[3],r[1]));return(await compose(e,r,340,Math.round(340/ratio))).toDataURL('image/jpeg',.86)})().catch(x=>{delete tiles[k];throw x});
  }
  let was=null,run=0,zone=null;const key=d=>[base(d),d.main,d.sauce,...layersOf(d).map(l=>l.src)].join();
  async function show(d,quick){
    d={...d};const g=cv.getContext('2d'),n=++run,prev=was,im=wideOf(await compose(d));if(n!==run)return;was=d;zones(d);if(cv.width!==XW){cv.width=XW;cv.height=H}
    const end=()=>{g.globalAlpha=1;g.drawImage(im,0,0)};if(quick||!prev||calm()){end();return}
    const old=mk(XW,H);old.getContext('2d').drawImage(cv,0,0);const lay=mk(XW,H),l=lay.getContext('2d'),flow=prev.sauce!==d.sauce&&prev.main===d.main&&prev.plate===d.plate,ms=flow?900:380,t0=performance.now();
    (function step(){if(n!==run)return;const t=Math.min(1,(performance.now()-t0)/ms),e=t*t*(3-2*t);g.globalAlpha=1;g.drawImage(old,0,0);
      if(flow){l.globalCompositeOperation='copy';l.drawImage(im,0,0);l.globalCompositeOperation='destination-in';const r=40+e*1700,k=l.createRadialGradient(W*.38,H*.60,Math.max(0,r-150),W*.38,H*.60,r);k.addColorStop(0,'#000');k.addColorStop(1,'transparent');l.fillStyle=k;l.fillRect(0,0,XW,H);g.drawImage(lay,0,0)}
      else{g.globalAlpha=e;g.drawImage(im,0,0);g.globalAlpha=1}
      t<1?requestAnimationFrame(step):end()})();
  }
  // which part of the plate is under the finger
  const AW=375,AH=235,KIND=['','main','sauce','top','plate','side','accent'];
  async function zones(d){zone=null;const L=layersOf(d).filter(l=>!l.cook),[mp,...pics]=await Promise.all([mapOf(`${body(d.main)}.${d.sauce}`),...L.map(l=>get(l.src))]);if(!was||key(was)!==key(d))return;const c=mk(AW,AH),x=c.getContext('2d',{willReadFrequently:true});x.imageSmoothingEnabled=false;x.drawImage(mp,0,0,AW,AH);let a=x.getImageData(0,0,AW,AH).data;const z=new Uint8Array(AW*AH);for(let p=0;p<z.length;p++)z[p]=Math.round(a[p*4]/50);
    L.forEach((l,i)=>{x.clearRect(0,0,AW,AH);const s=AW/1360,q=AH/852;x.drawImage(pics[i],0,0,l.b[2],l.b[3],l.b[0]*s,l.b[1]*q,l.b[2]*s,l.b[3]*q);a=x.getImageData(0,0,AW,AH).data;const k=l.n[0]==='t'?3:l.n[0]==='s'?5:6;for(let p=0;p<z.length;p++)if(a[p*4+3]>110)z[p]=k});zone=z}
  function pick(u,v){const x=u*AW|0,y=v*AH|0;if(!zone||x<0||y<0||x>=AW||y>=AH||!was)return null;return KIND[zone[y*AW+x]]||null}
  let hot=null;function hover(k){if(k===hot)return;hot=k;const g=hl.getContext('2d');hl.width=AW;hl.height=AH;if(!k||!zone||!was)return;const n=KIND.indexOf(k);if(n<1)return;const o=g.createImageData(AW,AH),m=i=>zone[i]===n;
    for(let y=1;y<AH-1;y++)for(let x=1;x<AW-1;x++){const i=y*AW+x,e=m(i)?0:(m(i-1)||m(i+1)||m(i-AW)||m(i+AW));o.data.set([255,252,244,m(i)?26:e?230:0],i*4)}g.putImageData(o,0,0)}
  // steam: soft puffs that rise off hot food, sway and thin out
  const SW=325,SH=232,sc=document.getElementById('steam'),sg=sc.getContext('2d'),puff=mk(64,64);{const q=puff.getContext('2d'),k=q.createRadialGradient(32,32,0,32,32,32);k.addColorStop(0,'rgba(255,253,250,1)');k.addColorStop(.5,'rgba(255,253,250,.35)');k.addColorStop(1,'rgba(255,253,250,0)');q.fillStyle=k;q.fillRect(0,0,64,64)}
  let lt=0;const N=14;(function steam(t){requestAnimationFrame(steam);if(cv.hidden||document.hidden||calm()||t-lt<50)return;lt=t;sg.clearRect(0,0,SW,SH);if(!was||['salmon','tuna','burrata'].includes(was.main)&&was.cook!=='hard')return;const s=t/1000,x0=CX[was.main]*W/K/1360*SW*1.0;
    for(let i=0;i<N;i++){const r=Math.sin(i*91.7)*.5+.5,q=(s/(4.6+r*2.4)+i*.618)%1,x=x0+SW*(.18*r-.06)+Math.sin(q*5+i*2.1)*9*q+Math.sin(s*.6+i)*3,y=SH*.42-q*SH*.46,w=16+q*46;sg.globalAlpha=.070*Math.sin(Math.PI*Math.min(1,q*1.15))*(1-q*.5);sg.save();sg.translate(x,y);sg.rotate(Math.sin(i+q*2)*.6);sg.drawImage(puff,-w*.32,-w*.7,w*.64,w*1.4);sg.restore()}})(0);
  const clear=()=>{was=null;zone=null;run++;hover(null);sg.clearRect(0,0,SW,SH)};
  // only offer what has been photographed
  const ready=m=>FOR[m].sauce.length>0&&['gentle','classic','hard'].every(c=>LOOK[m]===c||LAY[m]?.[`c_${c}`]||LAY[m]?.[`c_${c}.${FOR[m].sauce[0]}`]),any=id=>Object.keys(FOR).some(m=>ready(m)&&(id.includes('@')?id.startsWith(m+'@'):F_[id]?.slot==='sauce'?FOR[m].sauce.includes(id):id===m||has(m,id)))||!!PLATES[id]&&(!!PHOTO[id]||PLATED.includes(id.slice(2)));
  return{compose,tile,show,pick,hover,clear,ready,has,any,plateOk,W,H,XW,CX,CY};
})();
