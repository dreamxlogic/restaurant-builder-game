// Draws the dining room. Blender photographed each room once per light source, with every lamp, picture and plant.
// The shader adds the lights together, lays the floor, rug and wallpaper, tints fabric, wood and metal, and develops the picture.
const Room=(()=>{
  const cv=document.getElementById('room');let gl,pr,U={},cur=null,anim=0,want=null,small=false,aniso=null;const cache={};let on='';
  const VS='attribute vec2 p;varying vec2 u,q;uniform vec4 r;void main(){q=p*.5+.5;q.y=1.-q.y;u=r.xy+q*r.zw;gl_Position=vec4(p,0.,1.);}';
  const FS=`#extension GL_OES_standard_derivatives : enable
  precision highp float;varying vec2 u,q;uniform sampler2D A,B,C,G,M,N,Z,FA,FN,RG,WP,VW;uniform vec4 K,rg;uniform vec3 IW,I0,I1,I2,I3,wp,wd,we,wb,cw,cc,cb,cl,co,cm,rc,ri,EC,EF,ER,EU,pc;uniform vec4 fl;uniform vec3 pp;uniform vec2 par;uniform float ex,hv,sd,fx,rug,rk;
  vec2 at(vec2 p,vec2 c){return(clamp(p,vec2(.0006),vec2(.9994))+c)*.5;}
  vec2 a3(vec2 p,vec2 c){return(clamp(p,vec2(.0006),vec2(.9994))+c)/vec2(2.,3.);}
  vec2 gl3(vec2 p,vec2 c){return(p+c)/vec2(2.,3.);}
  vec3 dec(vec3 e){e*=e;return e/(1.004-e);}
  vec3 lit(sampler2D T,vec2 p){return dec(texture2D(T,at(p,vec2(0.,0.))).rgb)*I0+dec(texture2D(T,at(p,vec2(1.,0.))).rgb)*I1+dec(texture2D(T,at(p,vec2(0.,1.))).rgb)*I2+dec(texture2D(T,at(p,vec2(1.,1.))).rgb)*I3;}
  vec3 lin(vec3 c){return c*(c*(c*.305306011+.682171111)+.012522878);}
  float reg(vec2 p){if(rk<.5)return dot(texture2D(M,at(p,rg.xy)).rgb,rc);if(rk<1.5)return dot(texture2D(N,a3(p,rg.xy)).rgb,rc);if(rk<2.5){float v=dot(texture2D(N,a3(p,vec2(0.,1.))).rgb,ri);return 1.-smoothstep(.10,.16,abs(v-rg.z));}return dot(texture2D(Z,p).rgb,rc);}
  vec3 agx(vec3 c){c=mat3(.842479,.0423282,.0423757,.0784336,.8784686,.0784336,.0792237,.0791661,.879143)*c;c=clamp((log2(max(c,vec3(1e-10)))+12.47393)/16.5,0.,1.);vec3 x=c*c,y=x*x;c=15.5*y*x-40.14*y*c+31.96*y-6.868*x*c+.4298*x+.1191*c-.00232;c=pow(max(c,vec3(0.)),vec3(1.18));float l=dot(c,vec3(.2126,.7152,.0722));c=l+1.06*(c-l);return clamp(mat3(1.196879,-.0528969,-.0529716,-.0980209,1.151903,-.0980435,-.0990297,-.0989612,1.151074)*c,0.,1.);}
  void main(){vec2 p=u;if(fx>0.){float z=texture2D(Z,u).r;p+=par*(z-.28);}
    vec3 sw=texture2D(M,at(p,vec2(0.,1.))).rgb,W=vec3(1.,0.,0.);W=mix(W,we,sw.b);W=mix(W,wd,sw.g);W=mix(W,wp,sw.r);
    vec3 n1=texture2D(N,a3(p,vec2(0.,0.))).rgb;float f=n1.r,cov=n1.b;
    vec3 D=EF+ER*(p.x-.5)+EU*(.5-p.y);
    // floor: where on it, which pattern, and what it mirrors
    vec3 alb=vec3(.3),spec=vec3(0.);vec2 pt=EC.xy-D.xy*(EC.z/min(D.z,-.02));vec2 fp=vec2(pt.x*fl.y+pt.y*fl.z,-pt.x*fl.z+pt.y*fl.y)*fl.x;
    vec3 fa=lin(texture2D(FA,fp).rgb),fn=texture2D(FN,fp).rgb;vec2 ruv=vec2((pt.y-.25)/2.3+.5,(pt.x-.35)/3.45+.5);vec4 ra=texture2D(RG,clamp(ruv,0.,1.));
    float gloss=fn.r;alb=fa;vec2 bend=(fn.gb-.5)*.030;
    if(rug>.5){vec2 o=abs(ruv-.5);float inn=step(max(o.x,o.y),.5),k=ra.a*inn;vec2 e=max(o-.5,0.)*vec2(2.3,3.45);float sh=1.-.38*(1.-smoothstep(0.,.05,length(e)))*(1.-inn);alb*=sh;alb=mix(alb,lin(ra.rgb),k);gloss=mix(gloss,.04,k);bend*=1.-k;}
    vec3 a=lit(A,p),b=vec3(0.),c=vec3(0.);
    if(W.y>.003)b=lit(B,p);if(W.z>.003)c=lit(C,p);
    if(cov>.004){vec3 s1=lit(B,p+bend),s2=lit(C,p);spec=mix(s1,s2,fl.w)*gloss*1.15;}
    vec3 o=a*W.x+b*W.y+c*W.z,k1=texture2D(M,at(p,vec2(0.,0.))).rgb*W.x;if(W.y>.003)k1+=texture2D(N,a3(p,vec2(1.,0.))).rgb*W.y;if(W.z>.003)k1+=texture2D(N,a3(p,vec2(1.,1.))).rgb*W.z;
    vec3 k2=texture2D(M,at(p,vec2(1.,0.))).rgb*W.x;if(W.y>.003)k2+=texture2D(N,a3(p,vec2(0.,2.))).rgb*W.y;if(W.z>.003)k2+=texture2D(N,a3(p,vec2(1.,2.))).rgb*W.z;
    // walls: paint, then paper above the rail
    vec3 wc=cw;if(k1.r>.01){float tb=(5.2-EC.y)/max(D.y,.001),tl=(-4.-EC.x)/min(D.x,-.0001),yl=EC.y+tl*D.y;bool L=D.x<-.0001&&yl<5.2;vec2 w=L?vec2(yl,EC.z+tl*D.z):vec2(EC.x+tb*D.x,EC.z+tb*D.z);if(p.x>.72&&!(tb*D.x+EC.x<4.))w=vec2(0.,0.);
      vec3 t=texture2D(WP,vec2(w.x,-w.y)*pp.x).rgb;float ab=smoothstep(1.182,1.19,w.y)*(1.-smoothstep(3.50,3.51,w.y))*pp.y;vec3 se=clamp(cw*1.75+.035,0.,1.);wc=mix(cw,mix(cw,se,t.r*pp.z)*t.g*1.07,ab);}
    vec3 pre=o;o=max(pre*(1.+k1.r*(wc/.60-1.)+k1.g*(co/.26-1.)+k1.b*(cm/.76-1.)+k2.r*(cc/.60-1.)+k2.g*(cb/.60-1.)+k2.b*(cl/.70-1.)),pre*f);
    o=o-pre*f+a*f*alb*2.+spec;float mx=max(cw.r,max(cw.g,cw.b));o*=mix(vec3(1.),cw/mx,.10*(1.-k1.r));
    // the street outside
    float see=dot(texture2D(M,at(p,vec2(1.,1.))).rgb,W);if(see>.004){float tv=(10.5-EC.x)/max(D.x,.001);vec2 s=vec2(1.-(EC.y+tv*D.y-1.2)/28.8,1.-(EC.z+tv*D.z+2.6)/12.2);o+=see*lin(texture2D(VW,clamp(s,0.,1.)).rgb)*IW;}
    vec2 gp=clamp(p,vec2(.003),vec2(.997));vec3 gw=dec(texture2D(G,gl3(gp,vec2(0.,0.))).rgb)*I0+(dec(texture2D(G,gl3(gp,vec2(1.,0.))).rgb)+dot(dec(texture2D(G,gl3(gp,vec2(0.,2.))).rgb),wp)*pc)*I1+dec(texture2D(G,gl3(gp,vec2(0.,1.))).rgb)*I2+dec(texture2D(G,gl3(gp,vec2(1.,1.))).rgb)*I3;o+=gw*.125;
    vec2 e=q-.5;if(fx>0.)o*=1.-.36*dot(e,e)-.35*dot(e,e)*dot(e,e);
    o=agx(o*ex*wb);
    if(hv>.001){float h=reg(p),d=.0013,m=max(max(reg(p+vec2(d,0.)),reg(p-vec2(d,0.))),max(reg(p+vec2(0.,d*1.78)),reg(p-vec2(0.,d*1.78))));float g=clamp(m-h,0.,1.);o=mix(o,o+(1.-o)*.15,h*hv);o=mix(o,vec3(1.,.97,.9),g*hv*.85);}
    float g=fract(sin(dot(q*vec2(1613.,911.)+sd,vec2(12.9898,78.233)))*43758.5453);o+=(g-.5)*(fx>0.?.012:.004);gl_FragColor=vec4(o,1.);}`;
  const lin=h=>[1,3,5].map(i=>{const v=parseInt(h.slice(i,i+2),16)/255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4});
  // where each thing lives in the masks: [which map, corner, channel]
  const REG={wall:[0,[0,0],[1,0,0]],wood:[0,[0,0],[0,1,0]],metal:[0,[0,0],[0,0,1]],chair:[0,[1,0],[1,0,0]],banq:[0,[1,0],[0,1,0]],linen:[0,[1,0],[0,0,1]],floor:[1,[0,0],[0,0,1]],l0:[1,[0,0],[0,1,0]],pend:[2,.33],decor:[2,.66],extra:[2,1],l2:[3,[0,0],[0,1,0]],l3:[3,[0,0],[0,0,1]]};
  const TEX=['A','B','C','G','M','N','Z','FA','FN','RG','WP','VW'];
  function init(){
    small=Math.min(innerWidth,innerHeight)<600;const d=Math.min(2,devicePixelRatio||1),big=!small&&innerWidth*d>1900;cv.width=small?1760:big?2560:1920;cv.height=cv.width*9/16;gl=cv.getContext('webgl',{antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});if(!gl)return false;
    if(gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS)<13){gl=null;return false}gl.getExtension('OES_standard_derivatives');aniso=gl.getExtension('EXT_texture_filter_anisotropic');
    const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(x));return x};
    pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS)){console.error(gl.getProgramInfoLog(pr));gl=null;return false}
    gl.useProgram(pr);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);const a=gl.getAttribLocation(pr,'p');gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
    for(const k of['r','rg','IW','I0','I1','I2','I3','wp','wd','we','wb','cw','cc','cb','cl','co','cm','rc','ri','EC','EF','ER','EU','pc','fl','pp','par','ex','hv','sd','fx','rug','rk'])U[k]=gl.getUniformLocation(pr,k);TEX.forEach((k,i)=>{gl.uniform1i(gl.getUniformLocation(pr,k),i);gl.activeTexture(gl.TEXTURE0+i);const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([128,128,128,255]))});return true;
  }
  cv.addEventListener('webglcontextlost',e=>{e.preventDefault();for(const k in cache)delete cache[k].tex;for(const k in laid)delete laid[k]});
  cv.addEventListener('webglcontextrestored',()=>{fb=null;init();if(on)use(on).then(()=>want&&show(null,true))});
  const img=src=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(new Error(src));i.src=src});
  function up(i,rep,max){const t=gl.createTexture();gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,t);const w=rep?gl.REPEAT:gl.CLAMP_TO_EDGE;for(const[k,v]of[[gl.TEXTURE_WRAP_S,w],[gl.TEXTURE_WRAP_T,w],[gl.TEXTURE_MIN_FILTER,rep?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,v);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    const mx=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),max||9999),f=Math.min(1,mx/Math.max(i.width,i.height));if(f<1){const c=document.createElement('canvas');c.width=Math.round(i.width*f);c.height=Math.round(i.height*f);const x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(i,0,0,c.width,c.height);i=c}gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,i);if(rep){gl.generateMipmap(gl.TEXTURE_2D);aniso&&gl.texParameterf(gl.TEXTURE_2D,aniso.TEXTURE_MAX_ANISOTROPY_EXT,small?4:8)}return t}
  async function use(st){
    on=st;const first=!gl;if(first&&!init()){const x=cv.getContext('2d');x&&x.drawImage(await img(`img/card_${st}.jpg`),0,0,cv.width,cv.height);return}
    const c=cache[st]=cache[st]||{},z=small?'s':'l';
    if(!c.pk){const[m,n,d]=await Promise.all(['m','n','z'].map(x=>img(`img/q_${st}_${x}${x==='z'?'':'_'+z}.webp`)));c.im=[m,n,d];const rd=(i,w,h)=>{const g=document.createElement('canvas');g.width=w;g.height=h;const x=g.getContext('2d',{willReadFrequently:true});x.drawImage(i,0,0,w,h);return x.getImageData(0,0,w,h).data};c.pk=[rd(m,800,450),rd(n,800,675),rd(d,400,225)]}
    if(!c.tex){const[a,b,k,g]=await Promise.all([`a_${z}`,`b_${z}`,`c_${z}`,'g'].map(x=>img(`img/q_${st}_${x}.webp`)));if(on!==st)return;for(const o in cache)if(o!==st&&cache[o].tex){cache[o].tex.forEach(t=>gl.deleteTexture(t));delete cache[o].tex}const[m,n,d]=c.im;c.tex=[a,b,k,g,m,n,d].map(i=>up(i))}
    if(on!==st)return;c.tex.forEach((t,i)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t)});cur=null;
  }
  // floors, rugs, papers and the street are fetched when first needed
  const laid={},SLOT={fl:7,fn:8,rug:9,wp:10,vw:11};
  async function lay(kind,name,rep,max){const k=kind+name;if(!laid[k])laid[k]=img(`img/${kind}_${name}.webp`).then(i=>up(i,rep,max)).catch(e=>{delete laid[k];throw e});const t=await laid[k];return[SLOT[kind],t]}
  const fetchFor=d=>Promise.all([lay('fl',d.floor,true,small?1024:2048),lay('fn',d.floor,true,small?512:1024),lay('wp',d.paper==='plain'?'lime':d.paper,true,1024),lay('vw',timeOf(d,on),false),...(d.rug&&d.rug!=='none'?[lay('rug',d.rug,false,1024)]:[])]);
  const bind=a=>a.forEach(([i,t])=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t)});
  const dye=(h,s=.80)=>{const c=lin(h),l=c[0]*.2126+c[1]*.7152+c[2]*.0722;return c.map(v=>v*s+l*(1-s)+.003)};
  const SUN={velvet:{day:[15,11.5,8.2],dusk:[12,6,3],night:[1,1,1]},airy:{day:[1,1,1],dusk:[1.05,.62,.34],night:[.016,.026,.055]},bistro:{day:[.80,1.12,1.75],dusk:[1,1,1],night:[.012,.020,.045]}},OUT={day:3.3,dusk:2.0,night:1.1},LAMP={velvet:{day:[.8,.9,.8],dusk:[1,1,1],night:[1,1,1]},airy:{day:[1,1,1],dusk:[1.5,1.4,1.4],night:[2.3,1.0,2.6]},bistro:{day:[.8,.9,.8],dusk:[1,1,1],night:[1.05,1.15,1.4]}};
  const one=i=>[0,1,2].map(k=>k===i?1:0);
  const val=d=>{const s=STYLES[on],t=timeOf(d,on),v=lightOf(d).map((x,i)=>power(x)*s.base[i]),k=ROOMS[on].k,f=FLOORS.find(x=>x.id===d.floor)||FLOORS[0],a=f.turn*Math.PI/180,sun=SUN[on][t],lp=LAMP[on][t],bulb=on==='airy'&&t!=='day'?t==='night'?[1.22,.90,.60]:[1.1,.95,.8]:[1,1,1];return{
    wp:one(d.pend),wd:one(d.decor),we:one(d.extra),I0:sun.map(x=>x*v[0]/k[0]),I1:bulb.map(x=>x*lp[0]*v[1]/k[1]),I2:bulb.map(x=>x*lp[1]*v[2]/k[2]),I3:[1,1,1].map(x=>x*lp[2]*v[3]/k[3]),IW:[1,1,1].map(x=>x*OUT[t]*(.45+.55*Math.min(1.4,power(lightOf(d)[0])))),
    cw:dye(hexOf('wall',d.wall),.76),cc:dye(hexOf('chair',d.chair)),cb:dye(hexOf('banq',d.banq)),cl:dye(hexOf('linen',d.linen)),co:dye(hexOf('wood',d.wood||s.wood),.86),cm:dye(hexOf('metal',d.metal||s.metal),.95),
    fl:[1/f.size,Math.cos(a),Math.sin(a),f.matte],pp:d.paper==='plain'?[.42,.75,.10]:[d.paper==='lime'?.42:.9,1,d.paper==='lime'?.55:d.paper==='grass'?.35:.62],rug:[d.rug&&d.rug!=='none'?1:0],ex:[adapt(d)*2**ROOMS[on].ex]}};
  // the eye adapts: a dim room is exposed a little longer, a bright one a little less
  const adapt=d=>{const b=mood(d,on).b;return Math.min(1.45,Math.max(.72,Math.pow(Math.max(b,.03),-.34)))};
  let hov=null,hv=0,par=[0,0],tgt=[0,0],tick=0,flick=1;
  function put(v,r,fx){
    const R=ROOMS[on];gl.uniform4fv(U.r,r);gl.uniform3fv(U.wb,STYLES[on].wb);gl.uniform1f(U.fx,fx);for(const k of['EC','EF','ER','EU','pc'])gl.uniform3fv(U[k],R[k]);for(const k of['wp','wd','we','I0','I1','I2','IW','cw','cc','cb','cl','co','cm','pp'])gl.uniform3fv(U[k],v[k]);gl.uniform3fv(U.I3,fx?v.I3.map(x=>x*flick):v.I3);gl.uniform4fv(U.fl,v.fl);gl.uniform1f(U.rug,v.rug[0]);gl.uniform1f(U.ex,v.ex[0]);
    const h=hov&&REG[hov];gl.uniform1f(U.hv,fx&&h?hv:0);if(h){gl.uniform1f(U.rk,h[0]);if(h[0]===2){gl.uniform4f(U.rg,0,0,h[1],0);gl.uniform3fv(U.ri,{pend:v.wp,decor:v.wd,extra:v.we}[hov])}else{gl.uniform4f(U.rg,h[1][0],h[1][1],0,0);gl.uniform3fv(U.rc,h[2])}}gl.uniform2f(U.par,par[0],par[1]);gl.uniform1f(U.sd,fx?tick%97:1);
  }
  function paint(){if(!gl||!cur)return;gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,cv.width,cv.height);put(cur,[0,0,1,1],1);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
  const calm=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
  let turn=0,said=null;
  async function show(d,quick){
    if(d)said={...d};if(!gl||!said)return;const me=++turn,st=on,t=await fetchFor(said);if(me!==turn||st!==on||!cache[st]?.tex)return;bind(t);want=val(said);cancelAnimationFrame(anim);if(!cur||quick||calm()){anim=0;cur=want;paint();return}
    const a=cur,b=want,t0=performance.now();const mix=(x,y,k)=>x.map((v,i)=>v+(y[i]-v)*k);
    const step=t=>{const k=Math.max(0,Math.min(1,(t-t0)/420)),e=k*k*(3-2*k);cur={};for(const n in b)cur[n]=n==='fl'||n==='pp'||n==='rug'?b[n]:mix(a[n],b[n],e);paint();if(k<1)anim=requestAnimationFrame(step);else{cur=b;anim=0}};anim=requestAnimationFrame(step);
  }
  // candles flicker, and the room shifts slightly in depth as the pointer moves
  let last=0,cost=0;function live(t){requestAnimationFrame(live);if(!gl||!cur||anim||cv.hidden||document.hidden||calm()||t-last<Math.max(small?66:40,cost*3))return;last=t;tick++;
    const mv=Math.abs(tgt[0]-par[0])+Math.abs(tgt[1]-par[1])>2e-5,hh=hov?1:0,hm=Math.abs(hh-hv)>.01;par=par.map((v,i)=>v+(tgt[i]-v)*.18);hv+=(hh-hv)*.35;const s=t/1000;flick=1+.055*Math.sin(s*9.1+Math.sin(s*3.7)*2)+.035*Math.sin(s*23.3)+.03*Math.sin(s*4.3);if(mv||hm||cur.I3[0]>.02){const n=performance.now();paint();cost=cost*.8+(performance.now()-n)*.2}}
  requestAnimationFrame(live);
  const look=(x,y)=>{tgt=[(x-.5)*-.020,(y-.5)*-.012]};
  const hover=k=>{if(hov===k)return;if(k&&REG[k]){hov=k;hv=.35}else{hov=null;hv=0}paint()};
  function pick(u,v){
    const c=cache[on];if(!c?.pk||!said||u<0||v<0||u>1||v>1)return null;const x=Math.min(399,u*400|0),y=Math.min(224,v*225|0),[m,n,z]=c.pk,M=(cx,cy,ch)=>m[((y+cy*225)*800+x+cx*400)*4+ch],Q=(cx,cy,ch)=>n[((y+cy*225)*800+x+cx*400)*4+ch],L=ch=>z[(y*400+x)*4+ch],is=(k,id)=>Math.abs(Q(0,1,said[k])/255-id)<.14;
    if(L(2)>90)return'l3';if(is('pend',.33))return'pend';if(L(1)>70)return'l2';if(is('decor',.66))return'decor';if(is('extra',1))return'extra';
    if(M(1,0,2)>120)return'linen';if(M(1,0,0)>120)return'chair';if(M(1,0,1)>120)return'banq';if(M(0,0,2)>120)return'metal';if(M(0,0,1)>120)return'wood';if(M(0,0,0)>120)return'wall';if(Q(0,0,1)>90)return'l0';if(Q(0,0,2)>120)return'floor';return null;
  }
  // small pictures of each choice, drawn from this very room
  let fb,ft;const W=220;
  function thumb(d,crop,ratio=1){
    if(!gl||!cur)return'';const H=Math.round(W/ratio);let[x,y,w,h]=crop;const a=(w*1920)/(h*1080);if(a>ratio){const n=h*1080*ratio/1920;x+=(w-n)/2;w=n}else{const n=w*1920/ratio/1080;y+=(h-n)/2;h=n}
    if(!fb){fb=gl.createFramebuffer();ft=gl.createTexture()}gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D,ft);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,W,H,0,gl.RGBA,gl.UNSIGNED_BYTE,null);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,ft,0);gl.viewport(0,0,W,H);put(val(d),[x,y,w,h],0);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
    const px=new Uint8ClampedArray(W*H*4);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,px);gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    const c=document.createElement('canvas');c.width=W;c.height=H;const o=c.getContext('2d'),q=o.createImageData(W,H);for(let j=0;j<H;j++)q.data.set(px.subarray((H-1-j)*W*4,(H-j)*W*4),j*W*4);for(let i=3;i<q.data.length;i+=4)q.data[i]=255;o.putImageData(q,0,0);return c.toDataURL('image/jpeg',.88);
  }
  return{use,show,thumb,img,pick,hover,look,ready:()=>!!cur};
})();
