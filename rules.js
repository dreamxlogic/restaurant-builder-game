// The game's rules, with no drawing code, so they can be tested on their own.
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),lower=s=>s[0].toLowerCase()+s.slice(1),upper=s=>s[0].toUpperCase()+s.slice(1);
const F_=Object.fromEntries(FOOD.map(x=>[x.id,x])),SLOTS=['main','sauce','top','accent','side'];
const stars=rep=>clamp(rep>=90?5:rep>=72?4:rep>=54?3:rep>=36?2:1,1,5);
const word=s=>s<35?'Awful':s<50?'Poor':s<63?'Okay':s<75?'Good':s<88?'Great':'Superb';
const pick=(a,r)=>a[Math.min(a.length-1,Math.floor(r*a.length))];
function lab(hex){
  const f=i=>{const v=parseInt(hex.slice(i,i+2),16)/255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4},r=f(1),g=f(3),b=f(5);
  const l=Math.cbrt(.4122*r+.5363*g+.0515*b),m=Math.cbrt(.2119*r+.6807*g+.1074*b),s=Math.cbrt(.0883*r+.2817*g+.63*b);
  const A=1.978*l-2.4286*m+.4506*s,B=.0259*l+.7828*m-.8087*s;
  return{L:.2105*l+.7936*m-.0041*s,C:Math.hypot(A,B),h:Math.atan2(B,A)*180/Math.PI};
}
const hexOf=(cat,id)=>COLORS[cat].find(c=>c.id===id).hex;
const lightOf=d=>Array.isArray(d.light)&&d.light.length===4?d.light:LIGHT0;
const power=v=>v<=.02?0:Math.pow(v/.65,1.7);
// how much daylight comes in, compared with the hour the room was built for
const SKY={velvet:{day:5.2,dusk:3,night:1},airy:{day:1,dusk:.72,night:.10},bistro:{day:1.25,dusk:1,night:.12}};
const timeOf=(d,style)=>d.time||STYLES[style].time,sky=(d,style)=>SKY[style][timeOf(d,style)];
function mood(d,style){
  const v=lightOf(d),sh=STYLES[style].share,b=v.reduce((a,x,i)=>a+sh[i]*power(x)*(i?1:sky(d,style)),0);
  return{b,word:b<.13?'Dark':b<.62?'Intimate':b<1.25?'Balanced':b<1.75?'Bright':'Glaring',candles:v[3]>.35};
}
function roomScore(d,style='airy'){
  const w=lab(hexOf('wall',d.wall)),c=lab(hexOf('chair',d.chair)),b=lab(hexOf('banq',d.banq)),l=lab(hexOf('linen',d.linen));
  let s=31,tip='';const gap=(a,b)=>{const x=Math.abs(a.h-b.h)%360;return x>180?360-x:x};
  const hues=[];for(const x of[w,c,b,l])if(x.C>.045&&!hues.some(y=>gap(x,y)<28))hues.push(x);
  const deep=[w,c,b].filter(x=>x.L<.6);
  if(hues.length===0&&deep.length)s+=deep.some(x=>x.C>.03)?14:10;
  else if(hues.length===0){s+=2;tip='Everything is pale. Give the room one strong color.'}
  else if(hues.length===1)s+=14;
  else if(hues.length===2){const g=gap(hues[0],hues[1]);if(g<75||g>125)s+=18;else{s+=6;tip='Two of your colors pull against each other.'}}
  else{s-=8;tip='Too many colors at once. Repeat one instead.'}
  const dl=Math.abs(w.L-c.L);if(dl>.10||w.C>.03&&c.C>.045&&gap(w,c)>55)s+=9;else{s-=2;if(!tip)tip='The chairs disappear against the walls.'}
  if(d.chair===d.banq)s+=5;else if(gap(c,b)<40||c.C<.045||b.C<.045)s+=4;
  if(l.L>c.L+.08)s+=3;
  const lux=(L,id)=>(L.find(x=>x.id===id)||{lux:0}).lux,fl=lux(FLOORS,d.floor),pa=lux(PAPERS,d.paper),ru=lux(RUGS,d.rug);s+=fl+pa+ru;
  if(!tip&&fl<4)tip='A better floor would lift the whole room.';
  for(const[k,v,t]of[['pend',4,'New lamps would change the whole mood.'],['decor',4,'The long wall could use something new.'],['extra',3,'Different greenery would freshen it up.']])if(d[k]!==1)s+=v;else if(!tip)tip=t;
  if(!tip&&!pa)tip='Wallpaper or limewash would give the walls some depth.';if(!tip&&!ru)tip='A rug would warm up the middle of the room.';
  const m=mood(d,style);if(m.word==='Dark'){s-=10;tip='It is too dark to read the menu.'}else if(m.word==='Glaring'){s-=7;tip='The light is harsh. Dim something.'}else if(m.candles&&m.word!=='Bright')s+=3;
  s=clamp(s,0,100);return{score:s,mood:m.word,candles:m.candles,word:s<48?'Unfinished':s<60?'Okay':s<74?'Good':s<87?'Great':'Beautiful',tip:tip||'Everything here belongs together.'};
}
/* ---------- a room changes how people behave ---------- */
const HARD=['terrazzo','cement','hex','check','verde','carrara'];
function roomEffects(d,style){
  const m=mood(d,style),w=lab(hexOf('wall',d.wall)),loud=HARD.includes(d.floor)&&d.rug==='none',quiet=!HARD.includes(d.floor)&&d.rug!=='none',warm=w.C>.045&&(w.h>-20&&w.h<85),cool=w.C>.03&&(w.h>120||w.h<-60),L=[];let tables=0,spend=1,calm=0;
  if(m.word==='Intimate'){tables-=1;spend+=.10;L.push(['Low light','couples stay longer and spend more, so you seat one table fewer'])}
  if(m.word==='Bright'){tables+=1;spend-=.04;L.push(['Bright light','people eat and go, so you fit one more table'])}
  if(loud)L.push(['Hard floor, no rug','it gets loud. Neighbors enjoy that, couples and food lovers don\u2019t']);
  if(quiet)L.push(['Soft floor','it stays quiet enough to talk']);
  if(warm){spend+=.04;L.push(['Warm walls','people order a little more'])}
  if(cool){calm=.35;L.push(['Cool walls','guests are more patient when they have to wait'])}
  if(!L.length)L.push(['A neutral room','nothing here pushes guests one way or another']);
  return{tables,spend,calm,loud,quiet,warm,cool,mood:m.word,lines:L};
}
/* ---------- a dish ---------- */
const partsOf=d=>SLOTS.map(k=>d[k]).filter(Boolean),dkey=d=>[d.main,d.cook,d.sauce,d.top,d.accent,d.side,d.grade].map(x=>x||'').join('|'),isVeg=d=>partsOf(d).every(i=>F_[i].veg);
const seasonOf=day=>Math.floor((day-1)/SEASON_DAYS)%4,inSeason=(id,se)=>{const x=F_[id];return x.peak===se?1:x.off===se?-1:0};
function costOf(d,se=-1){return partsOf(d).reduce((a,i)=>{const x=F_[i],s=se<0?0:inSeason(i,se);return a+x.cost*(x.slot==='main'&&!x.rare?GRADES[d.grade||'market'].mult:1)*(s>0?.8:s<0?1.4:1)},0)}
const costOne=(id,se,grade)=>costOf({[F_[id].slot]:id,grade},se);
function tasteOf(d){const v=[0,0,0,0,0];for(const i of partsOf(d))F_[i].t.forEach((x,k)=>v[k]+=x);if(d.main&&d.cook)COOKS[d.main][d.cook].t.forEach((x,k)=>v[k]+=x);return v.map(x=>Math.max(0,x))}
const hasNeed=(d,n)=>Object.entries(n).every(([k,v])=>d[k]===v),secretOf=d=>SECRETS.find(s=>hasNeed(d,s.need))||null;
const plateOf=d=>PLATES[d.plate]||PLATES.p_white;
function judge(d,se=-1){
  if(!d.main)return null;const g=GRADES[F_[d.main].rare?'farm':d.grade||'market'],hurt=d.grade==='prized'&&!F_[d.main].rare?1.35:1,v=tasteOf(d),ids=partsOf(d),L=[],secret=secretOf(d);let s=46;const add=(k,n,t)=>{if(n){L.push({k,n:Math.round(n),t});s+=n}};
  // five tastes, each with a comfortable place to land
  let even=0;v.forEach((x,i)=>{const[a,b]=ZONE[i];if(x>b)add('taste',-Math.min(20,(3.2*(x-b)+2.4*(x-b)**2)*hurt),`It was ${TOO[i]}.`);else if(x<a)add('taste',-Math.min(12,(3.4*(a-x)+1*(a-x)**2)*hurt),`It was ${LACK[i]}.`);else even++});
  add('even',even*6.4,even===5?'Every taste was in balance.':`${even} of the five tastes were right.`);
  const c=COOKS[d.main][d.cook||'classic'];if(!(secret&&c.fit<0))add('cook',c.fit<0?c.fit*hurt:c.fit,c.fit<0?c.why:`${c.name} suits the ${lower(F_[d.main].name)}.`);
  const love=ids.filter(i=>i!==d.main&&LOVES[d.main].includes(i)),hate=secret?[]:ids.filter(i=>i!==d.main&&HATES[d.main].includes(i)),fight=secret?[]:FIGHTS.filter(([a,b])=>ids.includes(a)&&ids.includes(b));
  love.forEach(i=>add('love',4,`${F_[i].name} and ${lower(F_[d.main].name)} belong together.`));hate.forEach(i=>add('hate',-12*hurt,`${F_[i].name} fought with the ${lower(F_[d.main].name)}.`));fight.forEach(([a,b])=>add('fight',-10*hurt,`${F_[a].name} and ${lower(F_[b].name)} got in each other\u2019s way.`));
  const pl=plateOf(d),warmSalmon=d.main==='salmon'&&d.cook==='hard',up_=pl.up?.includes(d.main)&&!(warmSalmon&&d.plate==='p_glass'),dn_=pl.down?.includes(d.main)&&!(warmSalmon&&d.plate==='p_copper')||warmSalmon&&d.plate==='p_glass';if(up_)add('plate',pl.n+(d.plate==='p_glass'&&se===1?2:0),pl.why[0]);else if(dn_)add('plate',-pl.n*1.4,pl.why[1]);
  if(secret)add('secret',18,`${secret.name}: nobody has ever had this before.`);
  const n=[d.top,d.accent,d.side].filter(Boolean).length;if(d.main!=='soup'?n===0:!d.top&&!d.accent)add('bare',-8,'It looked unfinished.');if(n===3&&love.length+(secret?3:0)<3)add('muddle',-7,'Too many ideas on one plate.');
  if(!F_[d.main].rare||d.grade)add('grade',F_[d.main].rare?0:g.add,g.add>0?`${g.name} ingredients came through.`:'The ingredients were ordinary.');if(F_[d.main].rare)add('rare',9,`${F_[d.main].name} is a rare treat.`);if(d.top==='t_truffle')add('rare',6,'Fresh truffle does that to a room.');
  if(se>=0){const p=ids.reduce((a,i)=>a+inSeason(i,se)*(F_[i].slot==='main'?2:1),0);add('season',clamp(p*2.5,-9,9),p>0?'Everything tasted of the season.':'Some of it was out of season.')}
  s=clamp(Math.round(s),4,100);const cost=costOf(d,se);
  return{score:s,cost,v,L,love,hate,fight,secret,even,veg:isVeg(d),fair:Math.round(cost*1.15+s*.17+5),glam:ids.some(i=>F_[i].glam)||!!F_[d.main].rare||!!pl.glam,rare:ids.filter(i=>F_[i].rare),work:1+(F_[d.main].work||0)+(d.cook==='classic'||LOOK[d.main]===d.cook&&TIER[d.main]>1?0:1)+n*.75+(pl.work||0),worst:[...L].filter(x=>x.n<0).sort((a,b)=>a.n-b.n)[0]||null,best:[...L].filter(x=>x.n>0&&x.k!=='even').sort((a,b)=>b.n-a.n)[0]||null};
}
// what a cook would say before anyone has tasted it
function hunch(d){const v=tasteOf(d),n=[d.top,d.accent,d.side].filter(Boolean).length,o=v.map((x,i)=>x>ZONE[i][1]?x-ZONE[i][1]:0),u=v.map((x,i)=>x<ZONE[i][0]?ZONE[i][0]-x:0),a=o.indexOf(Math.max(...o)),b=u.indexOf(Math.max(...u));return o[a]?`${upper(TOO[a])}.`:!n?'It needs something on top or beside it.':u[b]?`${upper(LACK[b])}.`:'All five tastes are in balance. Whether it works together is another matter.'}
const priceWord=(p,fair)=>{const r=p/fair;return r<.88?'A bargain':r<=1.06?'Fair price':r<=1.25?'A stretch':'Too much'};
/* ---------- signature cuisine and reputation ---------- */
const cooks=d=>Object.keys(CUISINES).filter(k=>CUISINES[k].mains.includes(d.main));
const cuisineCount=menu=>Object.fromEntries(Object.keys(CUISINES).map(k=>[k,new Set(menu.filter(d=>CUISINES[k].mains.includes(d.main)).map(d=>d.main)).size]));
function signature(menu){const n=cuisineCount(menu),k=Object.keys(n).sort((a,b)=>n[b]-n[a])[0];return n[k]>=3?k:null}
const FAMES={value:{name:'Value',line:'More tables come, but they flinch at high prices.',grow:'fair and low prices'},romance:{name:'Romance',line:'Couples seek you out and tip well.',grow:'happy couples in low light'},adventure:{name:'Adventure',line:'Food lovers travel to you and forgive a miss.',grow:'secret pairings, rare finds and unusual plates'}};
function fameOf(f){if(!f)return null;const k=Object.keys(FAMES).sort((a,b)=>f[b]-f[a]);return f[k[0]]>=7&&f[k[0]]>=f[k[1]]*1.25?k[0]:null}
/* ---------- the city's appetite ---------- */
const TRENDS=[
  {id:'acid',name:'Sharp and sour',hint:'Grocers say lemons are going faster than they can stack them.',fits:(d,v)=>v[1]>=3},{id:'crunch',name:'Loud textures',hint:'A food writer admits she now judges a plate with her eyes closed, by ear.',fits:(d,v)=>v[4]>=3},{id:'sea',name:'Everything from the water',hint:'The fish hall has asked for a second parking lot.',fits:d=>F_[d.main].from==='sea'},{id:'comfort',name:'Comfort',hint:'Sweater sales are up, and so are orders for anything eaten with a spoon.',fits:d=>['pasta','risotto','soup','ravioli','chicken'].includes(d.main)},{id:'green',name:'Meatless nights',hint:'Two butchers on Alder Street have started selling vegetables.',fits:d=>isVeg(d)},{id:'smoke',name:'Smoke and char',hint:'Firewood is suddenly hard to find downtown.',fits:d=>d.top==='t_smoke'||d.cook==='hard'||['salmon','burrata'].includes(d.main)&&d.cook==='classic'},{id:'sweet',name:'Sweet with savory',hint:'Someone put jam on a steak at the mayor\u2019s party, and everyone asked for more.',fits:(d,v)=>v[3]>=3}
];
const trendOf=id=>TRENDS.find(t=>t.id===id);
/* ---------- who comes to dinner ---------- */
const PACES={quick:{name:'Quick',line:'More tables, less time each',tables:1.25,spend:.92,strain:1.15,mood:{date:-7,food:-6,critic:-5,neighbors:3}},steady:{name:'Steady',line:'A normal night',tables:1,spend:1,strain:1,mood:{}},linger:{name:'Linger',line:'Fewer tables that stay and spend',tables:.76,spend:1.2,strain:.8,mood:{date:7,food:4,critic:4,neighbors:-3}}};
const REGULARS=[
  {id:'noor',name:'Noor, the florist',g:'light',from:3,every:3,loves:1,hates:2,note:'Wants something bright. Heavy food makes her sleepy.',brings:'a_pom'},{id:'desmond',name:'Desmond, a retired pilot',g:'neighbors',from:4,every:3,loves:2,hates:1,note:'Rich food, no fuss. Pulls a face at anything sour.',brings:'t_horseradish'},{id:'yuki',name:'Yuki, a cellist',g:'food',from:6,every:4,loves:4,hates:3,note:'Listens to her food. Doesn\u2019t like dinner to taste of dessert.',brings:'s_radish'},{id:'alvarez',name:'The Alvarez twins',g:'date',from:8,every:4,loves:3,hates:0,note:'Sweet tooth, both of them. Easy on the salt.',brings:'s_fig'},{id:'margot',name:'Margot from the bookshop',g:'veg',from:10,every:3,loves:0,hates:4,note:'No meat. Likes it savory and hates chewing loudly.',brings:'t_sage'},
  {id:'bram',name:'Bram, a potter',g:'neighbors',from:5,every:4,loves:2,hates:3,note:'Looks at the plate before the food. Can\u2019t stand sweet dinners.',brings:'p_clay'}
];
const regularsOn=(day,st)=>REGULARS.filter(r=>{const q=st?.[r.id];return day>=r.from&&(day-r.from)%r.every===0&&!(q&&q.gone)});
const rnd1=(a,b)=>{const x=Math.sin(a*12.9898+b*78.233)*43758.5453;return x-Math.floor(x)};
function crowdFor(day){
  if(day===1)return['neighbors','date'];if(day===2)return['neighbors','light'];if(day===3)return['veg','date'];
  const pool=['neighbors','date','veg','light','food'],a=pool.splice(Math.floor(rnd1(day,1)*pool.length),1)[0],b=pool.splice(Math.floor(rnd1(day,2)*pool.length),1)[0];return[a,b];
}
const incognito=day=>day%6===5;
const CLUES=['Dines alone and orders for two','Writes in a small notebook under the table','Asks how long the sauce took','Tastes everything twice, says nothing','Turns the plate to look at the underside'],DECOY=['Takes photos of everything','Laughs a lot','Arrived with flowers','Asks for more bread','Keeps checking the time','Knows the bartender','Reads the menu out loud','Shares every plate'];
/* ---------- one evening ---------- */
const CAP=rep=>27+rep*.27; // how much work the kitchen can put out in a night
const GROUPS=['neighbors','date','veg','light','food'];
function service(place,opt={},rnd=Math.random){
  const day=opt.day||1,se=opt.season??-1,room=roomScore(place.design,place.style),fx=roomEffects(place.design,place.style),pace=PACES[opt.pace||'steady'],buzz=opt.buzz||{},fame=fameOf(opt.fame),trend=opt.trend?trendOf(opt.trend):null,sig=signature(place.menu),stock={...(opt.pantry||{})};
  const menu=place.menu.map(d=>({d,j:judge(d,se),sold:0})),base=opt.crowd||crowdFor(day);let weights=Object.fromEntries(GROUPS.map(g=>[g,0]));base.forEach(g=>weights[g]+=3);GROUPS.forEach(g=>weights[g]+=buzz[g]||0);if(sig)weights[CUISINES[sig].draws]+=1.5;if(fame==='romance')weights.date+=1.5;if(fame==='adventure')weights.food+=1.5;if(fame==='value')weights.neighbors+=1.5;GROUPS.forEach(g=>weights[g]=Math.max(0,weights[g]));if(!Object.values(weights).some(x=>x))weights[base[0]]=1;
  const raw=6+place.rep*.09+Object.values(buzz).reduce((a,b)=>a+b,0)*.8+fx.tables+(opt.extra||0)+(fame==='value'?1:0),n=clamp(Math.round(raw*pace.tables),4,20),tables=[],tot=Object.values(weights).reduce((a,b)=>a+b,0);
  // seat the groups in proportion, then shuffle
  let seats=[];const share=GROUPS.map(g=>[g,weights[g]/tot*n]);share.forEach(([g,x])=>{for(let i=0;i<Math.floor(x);i++)seats.push(g)});share.sort((a,b)=>b[1]%1-a[1]%1).forEach(([g])=>seats.length<n&&seats.push(g));while(seats.length<n)seats.push(base[0]);for(let i=seats.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[seats[i],seats[j]]=[seats[j],seats[i]]}
  const regs=(opt.regulars||[]).slice(0,2);regs.forEach((r,i)=>{seats[1+i*3]={reg:r}});let spy=-1;if(opt.spy){const free=seats.map((s,i)=>i).filter(i=>i>0&&!seats[i].reg);spy=free[Math.floor(rnd()*free.length)]}
  const cap=opt.kitchen?CAP(place.rep):1e9;let load=0;
  seats.forEach((s,i)=>{const r=s.reg,gid=r?r.g:s,g=GUESTS[gid],t={i,g:gid,reg:r?.id||null,spy:i===spy,f:[],sat:0,care:0};let best=null;
    for(const m of menu){
      if(g.need==='veg'&&!m.j.veg)continue;if(m.j.rare.some(x=>(stock[x]||0)<1))continue;const over=m.d.price/(m.j.fair*(1+(plateOf(m.d).pay?.[gid]||0)))-1,fit=fitOf(gid,m.j,r);
      const ap=m.j.score*.72+fit.n*1.6-Math.max(0,over-.06)*100*g.price*(fame==='value'?1.2:1)+(trend?.fits(m.d,m.j.v)?7:0)-m.sold*1.6+(rnd()-.5)*16;if(!best||ap>best.ap)best={m,ap,over,fit};
    }
    if(!best||best.ap<16){const why=!best&&g.need?'nothing':!best?'soldout':best.over>.2?'price':'nothing';t.sat=16;t.why=why;t.f=[{k:why,n:-50,t:why==='price'?'They looked at the prices and left.':why==='soldout'?'What they came for had run out.':g.need?'There was nothing without meat or fish.':'Nothing on the menu spoke to them.'}];tables.push(t);return}
    const{m,over,fit}=best;m.sold++;m.j.rare.forEach(x=>stock[x]--);t.dish=m.d;t.j=m.j;t.spend=fx.spend*pace.spend;load+=m.j.work*pace.strain;const late=Math.max(0,load-cap);t.wait=Math.round(12+m.j.work*2+late*1.7+(rnd()*4));
    score(t,{g,gid,room,fx,pace,over,fit,late,trend:!!trend?.fits(m.d,m.j.v),sig:sig&&cooks(m.d).includes(sig)?sig:null,fame,rnd});tables.push(t)});
  if(spy>=0)tables[spy].clue=pick(CLUES,rnd());tables.forEach(t=>{if(!t.clue)t.clue=pick(DECOY,rnd())});
  return finish(place,{tables,room,fx,pace:opt.pace||'steady',sig,trend:trend?.id||null,cap,load,stock,menu:menu.map(m=>({id:m.d.id,sold:m.sold})),cash:0,notes:[]});
}
// how a dish suits one kind of guest
const PALATE={neighbors:{up:[2,3],down:[1]},date:{up:[2],down:[],glam:1},veg:{up:[1,4],down:[]},light:{up:[1,4],down:[2]},food:{up:[],down:[],odd:1},critic:{up:[],down:[]}};
function fitOf(g,j,reg){const p=PALATE[g];let n=0,t='';p.up.forEach(k=>{if(j.v[k]>=3){n+=4;t=t||`${TASTE_NAME[k]} is what they come out for.`}});p.down.forEach(k=>{if(j.v[k]>=(k===2?4:4)){n-=7;t=`More ${lower(TASTE_NAME[k])} than they like.`}});if(p.glam&&j.glam){n+=5;t='It felt like an occasion.'}if(p.odd){if(j.secret){n+=8;t='They had never tasted anything like it.'}else if(j.rare.length){n+=5;t='They came for something rare and got it.'}}
  if(reg){if(j.v[reg.loves]>=3){n+=8;t=`Exactly how ${reg.name.split(/[ ,]/)[0]==='The'?'the twins like':reg.name.split(/[ ,]/)[0]+' likes'} it.`}if(j.v[reg.hates]>=3){n-=11;t=`Too much ${lower(TASTE_NAME[reg.hates])} for ${reg.name.split(/[ ,]/)[0]==='The'?'the twins':reg.name.split(/[ ,]/)[0]}.`}}
  return{n,t}}
function score(t,c){
  const{g,gid,room,fx,pace,over,fit,late,fame}=c,j=t.j,push=(k,n,x)=>{n=Math.round(n);if(n)t.f.push({k,n,t:x})};
  const fw=gid==='food'?.86:gid==='date'?.60:.72;const good=j.L.filter(x=>x.n>0&&!['grade','season'].includes(x.k)),said=good.find(x=>x.k==='secret')||good[(t.i+(t.dish.id||0))%Math.max(1,good.length)];push('food',(j.score-58)*fw,j.score>=58?(said?.k==='even'?'The balance was lovely.':said?.t||'A well-made plate.'):(j.worst?.t||'The dish didn\u2019t come together.'));
  push('room',(room.score-56)*(gid==='date'?.42:gid==='food'?.12:.24),room.score>=56?'The room is a pleasure to sit in.':'The room feels unfinished.');
  push('fit',fit.n,fit.t);const pl=plateOf(t.dish),pg=pl.guests?.[gid]||0;push('plate',pg,pg>0?(t.dish.plate==='p_gold'?'The gold rim made it feel like an occasion.':t.dish.plate==='p_clay'?'The handmade plate felt like home.':t.dish.plate==='p_copper'?'It was served from the pan at their table.':'The dark plate made the food glow.'):'The gold rim felt a bit much.');if(over<-.1)push('price',Math.min(9,-over*22*g.price),'It felt like a bargain.');else if(over>.06)push('price',-Math.min(24,(over-.06)*70*g.price*(fame==='value'?1.3:1)),'It cost more than it was worth.');
  const gl=(g.glow||{})[room.mood]||0;push('light',gl,gl>0?`${room.mood} light, just how they like it.`:`${room.mood} light put them off.`);const pm=pace.mood[gid]||0;push('pace',pm,pm>0?(pace===PACES.quick?'In and out, as they wanted.':'Nobody rushed them.'):(pace===PACES.quick?'They felt hurried.':'It all took a while.'));
  if(fx.loud)push('noise',gid==='neighbors'?3:gid==='date'||gid==='food'?-6:-2,gid==='neighbors'?'They like a noisy room.':'They had to shout across the table.');else if(fx.quiet&&(gid==='date'||gid==='food'))push('noise',3,'Quiet enough to talk.');
  if(late>0)push('wait',-Math.min(22,late*1.15*(1-fx.calm)*(pl.warm?.5:1)),`They waited ${t.wait} minutes.`);const old=staleOf(t.dish);if(old)push('stale',-old,'They\u2019ve seen this dish here a few times now.');if(c.trend)push('trend',6,'It\u2019s what the whole city wants right now.');if(c.sig)push('sig',4,`${CUISINES[c.sig].name} cooking is what you\u2019re known for.`);if(fame==='adventure'&&j.score<50)push('fame',6,'They came for adventure and forgave the miss.');
  push('luck',(c.rnd()-.5)*6,'');settle(t);
}
// even a great dish gets familiar. changing anything about it starts the count again
const staleOf=d=>d.run&&d.run.k===dkey(d)?clamp(Math.round((d.run.n-3)*2.2),0,18):0,served=d=>{const k=dkey(d);d.run=d.run&&d.run.k===k?{k,n:d.run.n+1}:{k,n:1}};
const settle=t=>{t.sat=clamp(51+t.f.reduce((a,x)=>a+x.n,0),2,100);return t};
const bump=(t,k,n,x)=>{t.f.push({k,n,t:x});settle(t)};
const guestLow=t=>t.reg?REGULARS.find(r=>r.id===t.reg).name:lower(GUESTS[t.g].name),guestName=t=>t.reg?REGULARS.find(r=>r.id===t.reg).name:GUESTS[t.g].name;
// add up the evening. word gets around: happy and unhappy tables change who comes tomorrow
function finish(place,r){
  const fed=r.tables.filter(t=>t.dish),bill=t=>t.free?0:t.dish.price*2*(t.spend||1),sales=Math.round(fed.reduce((a,t)=>a+bill(t),0)),food=Math.round(fed.reduce((a,t)=>a+t.j.cost*2+(t.extraCost||0),0)),tips=Math.round(fed.reduce((a,t)=>a+bill(t)*clamp((t.sat-58)/120,0,.3)*(t.g==='date'?1.15:1),0)),avg=r.tables.reduce((a,t)=>a+t.sat,0)/Math.max(1,r.tables.length);
  const word_={};r.tables.forEach(t=>{t.talk=t.sat>=88?1:t.sat<42?-1:0;if(t.talk)word_[t.g]=(word_[t.g]||0)+t.talk});Object.keys(word_).forEach(g=>word_[g]=clamp(word_[g],-3,3));
  let dr=clamp((avg-(40+place.rep*.47))*.21,-7,7);const spy=r.tables.find(t=>t.spy);if(spy){r.spyDr=spy.sat>=78?6:spy.sat>=62?1:-5;dr+=r.spyDr}
  return Object.assign(r,{sales,food,tips,net:sales+tips-food+Math.round(r.cash||0),guests:fed.length*2,avg,dr,word:word_});
}
/* ---------- why it happened, one step at a time ---------- */
function chain(t){
  const out=[],nm=guestName(t);if(!t.dish){out.push(t.f[0].t);out.push('They stood up and left before ordering.')}
  else{const big=[...t.f].filter(x=>x.t&&x.k!=='luck').sort((a,b)=>Math.abs(b.n)-Math.abs(a.n)),dir=t.sat>=60?1:-1,main=big.filter(x=>Math.sign(x.n)===dir).slice(0,2),but=big.find(x=>Math.sign(x.n)===-dir&&Math.abs(x.n)>=5);
    out.push(`Ordered the ${lower(t.dish.name)} for $${t.dish.price}.`);main.forEach(x=>out.push(x.t));if(!main.length)out.push('Nothing was wrong with it. Nothing was memorable either.');if(but)out.push(`${dir>0?'Still':'On the bright side'}: ${lower(but.t)}`);
    out.push(t.sat>=88?'Cleaned the plate and asked who was cooking.':t.sat>=76?'Left a good tip.':t.sat>=62?'Finished it, and left content.':t.sat>=42?'Left some of it and skipped dessert.':'Left most of it.')}
  if(t.spy)out.push('This was the undercover critic.');out.push(t.talk>0?`Told friends. That brings one more table of ${lower(GUESTS[t.g].many)} tomorrow.`:t.talk<0?`Told friends. That costs you a table of ${lower(GUESTS[t.g].many)} tomorrow.`:'Kept it to themselves.');return out;
}
/* ---------- requests: critics, special guests, commissions and big nights ---------- */
const COND={
  main:(d,a)=>a.v.includes(d.main),cook:(d,a)=>d.cook===a.v,veg:d=>isVeg(d),max:(d,a)=>tasteOf(d)[a.k]<=a.v,min:(d,a)=>tasteOf(d)[a.k]>=a.v,cost:(d,a,c)=>costOf(d,c.season)<=a.v,has:(d,a)=>partsOf(d).includes(a.v),not:(d,a)=>!partsOf(d).some(x=>a.v.includes(x)),from:(d,a)=>F_[d.main].from===a.v,full:d=>[d.top,d.accent,d.side].filter(Boolean).length===3,simple:d=>[d.top,d.accent,d.side].filter(Boolean).length<=1,glam:d=>partsOf(d).some(i=>F_[i].glam)||!!F_[d.main].rare,grade:(d,a)=>d.grade===a.v||!!F_[d.main].rare,secret:d=>!!secretOf(d),even:(d,a)=>tasteOf(d).filter((x,i)=>x>=ZONE[i][0]&&x<=ZONE[i][1]).length>=a.v
};
const ROOM_COND={mood:(p,a)=>a.v.includes(mood(p.design,p.style).word),candles:p=>mood(p.design,p.style).candles,linen:(p,a)=>a.v.includes(p.design.linen),extra:(p,a)=>p.design.extra===a.v,quiet:p=>!roomEffects(p.design,p.style).loud,time:(p,a)=>a.v.includes(timeOf(p.design,p.style)),room:(p,a)=>roomScore(p.design,p.style).score>=a.v};
const isRoom=c=>c.c in ROOM_COND,meets=(c,d,p,x)=>isRoom(c)?ROOM_COND[c.c](p,c):!!(d&&d.main&&COND[c.c](d,c,x));
const few=['','one','two','three','four','five'];
const say_=c=>c.t;
const CRITICS=[{name:'Ines Okafor',paper:'The Courier',love:1,hate:3,main:['scallops','salmon','shrimp','lobster','octopus','tuna'],clues:['Her last review praised \u201ca plate with some lemon in its voice.\u201d','She once sent back a carrot puree: \u201cDinner, not dessert.\u201d','People say she only finishes fish.']},{name:'Bastien Roux',paper:'Le Couvert',love:2,hate:4,main:['duck','beef','risotto','wagyu','lamb','ravioli'],clues:['He writes about butter the way other people write about weather.','He called crisp garnishes \u201cgravel.\u201d','He was seen ordering duck twice in one week.']},{name:'Priya Lindqvist',paper:'Night Table',love:4,hate:2,main:['pasta','soup','shrimp','tuna','cauli'],clues:['Her column is called \u201cBite.\u201d She means it literally.','She left a restaurant because the cream \u201csat on her chest.\u201d','She grew up over a noodle shop.']},{name:'Tomas Adeyemi',paper:'The Long Table',love:0,hate:1,main:['beef','wagyu','risotto','lamb','cod'],clues:['He salts his food before tasting it. Beat him to it.','He thinks vinegar is for windows.','He judges a kitchen by how it treats beef or rice.']}];
const COMMISSIONS=[
  {brings:'t_crumbs',who:'Mr. Whitlock, next door',title:'An anniversary dinner',say:'\u201cShe loves pasta. Nothing sour, please, and I\u2019m not a rich man.\u201d',conds:[{c:'main',v:['pasta'],t:'Pasta'},{c:'max',k:1,v:2,t:'Acid at 2 or less'},{c:'cost',v:9,t:'$9 or less to make'}],cash:260},
  {brings:'a_capers',who:'The harbor office',title:'Lunch for the inspectors',say:'\u201cSomething from the sea. Not sweet. They\u2019ll say it\u2019s fine whatever you do.\u201d',conds:[{c:'from',v:'sea',t:'From the sea'},{c:'max',k:3,v:2,t:'Sweetness at 2 or less'},{c:'min',k:4,v:2,t:'Crunch at 2 or more'}],cash:340},
  {brings:'a_hazel',who:'A nervous groom',title:'Dinner with her parents',say:'\u201cDuck. Her father hates sweet food and I can spend twelve dollars.\u201d',conds:[{c:'main',v:['duck'],t:'Duck leg'},{c:'max',k:3,v:1,t:'Sweetness at 1 or less'},{c:'cost',v:16,t:'$16 or less to make'}],cash:420},
  {brings:'t_chives',who:'The yoga studio',title:'After class',say:'\u201cNo meat, light, and we want to hear it crunch.\u201d',conds:[{c:'veg',t:'No meat or fish'},{c:'max',k:2,v:2,t:'Richness at 2 or less'},{c:'min',k:4,v:3,t:'Crunch at 3 or more'}],cash:380},
  {brings:'t_roe',who:'A visiting surgeon',title:'One perfect plate',say:'\u201cI don\u2019t care what it is. I care that nothing on it is wrong.\u201d',conds:[{c:'even',v:5,t:'All five tastes in balance'},{c:'grade',v:'prized',t:'Prized ingredients'}],cash:620},
  {brings:'t_shallots',who:'The theater bar',title:'Between acts',say:'\u201cBeef, sharp enough to wake up the second half.\u201d',conds:[{c:'main',v:['beef'],t:'Beef fillet'},{c:'min',k:1,v:3,t:'Acid at 3 or more'},{c:'full',t:'All three garnishes'}],cash:460}
];
const SPECIALS=[
  {who:'Chef Amara Voss',title:'She has eaten everything',say:'\u201cSurprise me. I want a combination I\u2019ve never had, or don\u2019t bother.\u201d',conds:[{c:'secret',t:'A secret pairing'}],reward:'a_pearls',rep:7},
  {who:'Julian Hart, the actor',title:'Between films',say:'\u201cMy trainer is watching. Light, please. But it should still look like money.\u201d',conds:[{c:'max',k:2,v:2,t:'Richness at 2 or less'},{c:'glam',t:'Something glamorous on it'}],reward:'t_gold',rep:6},
  {who:'Odile Marchetti, food writer',title:'A chapter on restraint',say:'\u201cOne garnish at most. Show me the cook, not the garden.\u201d',conds:[{c:'simple',t:'One garnish at most'},{c:'even',v:4,t:'At least four tastes in balance'}],reward:'clue',rep:6},
  {who:'Captain Rosalind Teach',title:'Forty years at sea',say:'\u201cAnything but fish. And give me something I can chew.\u201d',conds:[{c:'not',v:['scallops','salmon','shrimp','lobster','octopus','cod','tuna','t_caviar','t_roe'],t:'Nothing from the sea'},{c:'min',k:4,v:3,t:'Crunch at 3 or more'},{c:'min',k:2,v:3,t:'Richness at 3 or more'}],reward:'clue',rep:6}
];
const NIGHTS=[
  {who:'Theo',title:'A proposal',say:'\u201cShe said this room, at this hour, by candlelight. I\u2019ll need a dish worth remembering.\u201d',conds:[{c:'mood',v:['Intimate'],t:'Intimate light'},{c:'candles',t:'Candles lit'},{c:'min',k:3,v:2,t:'Sweetness at 2 or more'},{c:'grade',v:'farm',t:'Farm ingredients',any:1}],cash:700,rep:4},
  {who:'The Bell family',title:'A 70th birthday',say:'\u201cThree generations. Bright enough for photos, and Grandpa wants comfort food.\u201d',conds:[{c:'mood',v:['Balanced','Bright'],t:'Balanced or bright light'},{c:'main',v:['pasta','risotto','soup','beef'],t:'Pasta, risotto, soup or beef'},{c:'min',k:2,v:3,t:'Richness at 3 or more'}],cash:820,rep:4},
  {who:'Sana and Elliot',title:'A wedding supper',say:'\u201cWhite cloths and blossom. Half our friends don\u2019t eat meat.\u201d',conds:[{c:'linen',v:['white'],t:'White tablecloths'},{c:'extra',v:2,t:'Blossom branches'},{c:'veg',t:'No meat or fish'},{c:'full',t:'All three garnishes'}],cash:1200,rep:5}
];
COND.grade=(d,a)=>F_[d.main].rare||d.grade===a.v||d.grade==='season'||a.any&&d.grade==='prized';
// how a made-to-order dish goes down on the night
function serveRequest(q,d,place,ctx){
  const j=d&&judge(d,ctx.season),miss=q.conds.filter(c=>!meets(c,d,place,ctx)),out=[];let s=j?j.score:0;
  if(!j)return{s:0,ok:false,lines:['Nothing was ready for them. They waited, then left.'],miss:q.conds.map(c=>c.t)};
  out.push(`You served ${lower(d.name)}.`);if(q.kind==='critic'){const c=CRITICS[q.n],v=j.v;if(v[c.love]>=3){s+=9;out.push(`The ${lower(TASTE_NAME[c.love])} won them over.`)}else{s-=7;out.push(`They were looking for more ${lower(TASTE_NAME[c.love])}.`)}if(v[c.hate]>=3){s-=16;out.push(`There was far too much ${lower(TASTE_NAME[c.hate])} for this critic.`)}const pc=plateOf(d).guests?.critic||0;if(pc){s+=pc;out.push('They noticed the gold rim, and sat up a little.')}if(c.main.includes(d.main)){s+=6;out.push(`Choosing ${lower(F_[d.main].name)} helped.`)}const r=roomScore(place.design,place.style).score;s+=(r-62)*.22;if(r<56)out.push('The review mentions the room, and not kindly.')}
  miss.forEach(c=>{s-=22;out.push(`They had asked for this: ${lower(c.t)}.`)});if(j.worst&&j.worst.n<=-8&&!(q.kind==='critic'&&j.worst.t.includes(TOO[CRITICS[q.n].love])))out.push(j.worst.t);else if(j.best)out.push(j.best.t);s=clamp(Math.round(s),0,100);return{s,ok:s>=66&&!miss.length,great:s>=84&&!miss.length,lines:out,miss:miss.map(c=>c.t),j};
}
/* ---------- moments during service. each option changes real tables ---------- */
const later_=(x,n=99)=>x.tables.slice(x.i).filter(t=>t.dish).slice(0,n);
const EVENTS=[
  {id:'out',when:x=>{const m=later_(x),c={};m.forEach(t=>c[t.dish.id]=(c[t.dish.id]||0)+1);const k=Object.keys(c).sort((a,b)=>c[b]-c[a])[0];return c[k]>=3?{dish:m.find(t=>t.dish.id===+k).dish}:null},text:c=>`You\u2019re running low on the ${lower(c.dish.name)}, and more tables want it.`,opts:c=>[
    {t:'Stretch the portions',go:x=>{later_(x).filter(t=>t.dish.id===c.dish.id).forEach(t=>bump(t,'event',-6,'The portion was small.'));return'Everyone got some. Everyone noticed.'}},
    {t:'Sell it until it\u2019s gone',go:x=>{const l=later_(x).filter(t=>t.dish.id===c.dish.id).slice(-2);l.forEach(t=>bump(t,'event',-15,'They were told it had just sold out.'));return'The last two tables had to order something else.'}},
    {t:'Send for more, $45',go:x=>{x.cash-=45;return'It came in a taxi, just in time.'}}]},
  {id:'wait',when:x=>{const t=later_(x,3).sort((a,b)=>b.wait-a.wait)[0];return t?{t}:null},text:c=>`${guestName(c.t)} have been waiting too long.`.replace(/^(Noor|Desmond|Yuki|Margot|Bram)(.*?) have/,'$1$2 has'),opts:c=>[
    {t:'Send warm bread, $12',go:x=>{x.cash-=12;bump(c.t,'event',4,'Warm bread arrived while they waited.');return'The bread bought you ten minutes.'}},
    {t:'Rush their plates',go:x=>{const n=later_(x).filter(t=>t!==c.t).slice(0,2);bump(c.t,'event',7,'Their food suddenly appeared.');n.forEach(t=>bump(t,'event',-6,'Their plate looked rushed.'));return'They\u2019re happy. The next two plates went out untidy.'}},
    {t:'Leave them',go:()=>{bump(c.t,'event',-11,'They waited and nobody said a word.');return'They noticed.'}}]},
  {id:'back',when:x=>{const t=later_(x,5).filter(t=>t.j.worst&&t.j.worst.n<=-6).sort((a,b)=>a.sat-b.sat)[0];return t?{t}:null},text:c=>`A plate comes back from ${guestLow(c.t)}. ${c.t.j.worst.t}`,opts:c=>[
    {t:'Cook them something else',go:x=>{c.t.extraCost=c.t.j.cost*2;bump(c.t,'event',19,'The kitchen made it right without arguing.');return'It cost you a second plate, and saved the table.'}},
    {t:'Take it off the bill',go:()=>{c.t.free=true;bump(c.t,'event',13,'They didn\u2019t have to pay for it.');return'They left for free, and left friends.'}},
    {t:'Stand by the dish',go:()=>{bump(c.t,'event',-12,'They were told the dish was meant to be that way.');return'You were firm. So were they.'}}]},
  {id:'six',when:x=>later_(x).length>=3?{}:null,text:()=>'A party of six walks in without a booking.',opts:()=>[
    {t:'Squeeze them in',go:x=>{const p=Math.round(later_(x,1)[0].dish.price*6*.95);x.cash+=Math.round(p*.62);later_(x).forEach(t=>bump(t,'event',-5,'The room got crowded.'));return`They spent $${p}. Everyone else moved over.`}},
    {t:'Offer them the bar',go:x=>{x.cash+=55;return'Drinks and olives. Not a bad outcome.'}},
    {t:'Turn them away',go:x=>{x.turned=1;return'They won\u2019t be back this week. Tomorrow has one table of neighbors fewer.'}}]},
  {id:'power',when:x=>x.night?{}:null,text:()=>'The lights flicker, then go out.',opts:()=>[
    {t:'Light every candle, $15',go:x=>{x.cash-=15;later_(x).forEach(t=>bump(t,'event',t.g==='date'?9:t.g==='neighbors'?-2:2,t.g==='date'?'The candlelight was better than the lamps.':'They ate by candlelight.'));return'Couples lean in. Someone starts to hum.'}},
    {t:'Fix the fuse first',go:x=>{later_(x,3).forEach(t=>bump(t,'event',-7,'They sat in the dark.'));return'Eight dark minutes. You could hear the forks stop.'}}]},
  {id:'loud',when:x=>{const t=later_(x).find(t=>t.g==='date'||t.g==='food');return t&&x.tables.slice(x.i).some(q=>q.g==='neighbors')?{t}:null},text:c=>`A birthday table is singing next to ${c.t.reg?guestName(c.t):c.t.g==='date'?'a couple':'a quiet food lover'}.`,opts:c=>[
    {t:'Move the quiet table',go:x=>{const n=later_(x).filter(t=>t!==c.t)[0];bump(c.t,'event',6,'You found them a better table.');if(n)bump(n,'event',-7,'Their table was given away.');return'They\u2019re grateful. The next table waits for a seat.'}},
    {t:'Send both dessert, $24',go:x=>{x.cash-=24;bump(c.t,'event',4,'Dessert arrived with an apology.');return'Sugar solves most things.'}},
    {t:'Let them sing',go:()=>{bump(c.t,'event',-13,'Someone sang in their ear all evening.');return'The song had many verses.'}}]},
  {id:'film',when:x=>x.i>1?{}:null,text:()=>'A guest asks to film the kitchen for her channel.',opts:()=>[
    {t:'Let her in',go:x=>{x.filmed=1;later_(x,3).forEach(t=>bump(t,'event',-4,'The kitchen was distracted.'));return'She loved it. More food lovers are coming tomorrow, and three plates went out late.'}},
    {t:'Not tonight',go:()=>'She films her dinner instead.'}]},
  {id:'without',when:x=>{const t=later_(x,5).find(t=>t.dish.top&&!F_[t.dish.top].rare);return t?{t}:null},text:c=>`${guestName(c.t)}: \u201cCould we have it without the ${F_[c.t.dish.top].short}?\u201d`,opts:c=>[
    {t:'Of course',go:x=>{const d={...c.t.dish,top:null},j=judge(d,x.season),n=clamp(Math.round((j.score-c.t.j.score)*.7),-14,14);bump(c.t,'event',n+3,n>=0?'It was better their way.':'It wasn\u2019t the same dish without it.');return n>=0?'They were right. It\u2019s better without it.':'They got what they asked for. It wasn\u2019t as good.'}},
    {t:'It comes as it is',go:()=>{bump(c.t,'event',-7,'You wouldn\u2019t change the dish for them.');return'You kept the dish. They kept their opinion.'}}]},
  {id:'toast',when:x=>{const t=later_(x).find(t=>t.reg);return t?{t}:null},text:c=>`${guestName(c.t)}: it\u2019s been one year since the first visit to this street.`,opts:c=>[
    {t:'Dessert on the house, $14',go:x=>{x.cash-=14;bump(c.t,'event',14,'You remembered, and brought dessert.');return'That will be remembered for a long time.'}},
    {t:'Say congratulations',go:()=>{bump(c.t,'event',2,'You stopped to say something kind.');return'A nod and a smile.'}}]},
  {id:'behind',when:x=>x.load>x.cap*.9?{}:null,text:()=>'The kitchen is falling behind.',opts:()=>[
    {t:'Plate everything simpler',go:x=>{later_(x).forEach(t=>{const w=t.f.find(f=>f.k==='wait');if(w)w.n=Math.round(w.n*.3);bump(t,'event',-4,'The plate looked plainer than the menu promised.')});return'The food moves again, with less on it.'}},
    {t:'Keep the standard',go:x=>{later_(x).forEach(t=>bump(t,'event',-3,'It took even longer than expected.'));return'Every plate is right. Every plate is late.'}},
    {t:'Step in and cook, $0',go:x=>{later_(x,4).forEach(t=>{const w=t.f.find(f=>f.k==='wait');if(w)w.n=0;settle(t)});x.nohost=1;later_(x).slice(4).forEach(t=>bump(t,'event',-5,'Nobody was at the door to greet them.'));return'Four plates fly out. The front of the house looks around for you.'}}]}
];
/* ---------- turning points: two offers, one answer ---------- */
const TURNS=[
  {id:'press',title:'Two calls in one morning',a:{who:'Leaf & Table magazine',t:'\u201cServe a menu with no meat or fish for three nights and you\u2019re on our cover.\u201d',goal:{k:'veg',n:3,of:3,text:'Three nights with a meatless menu'},win:'Your room is on the cover.',rep:9,cash:0},b:{who:'Mr. Pell, an investor',t:'\u201cShow me $1,600 profit in four nights and I\u2019ll add $1,200.\u201d',goal:{k:'net',n:1600,of:4,text:'$1,600 profit in four nights'},win:'Mr. Pell writes a check.',rep:0,cash:1200}},
  {id:'crowd',title:'Who is this place for?',a:{who:'The neighborhood council',t:'\u201cThree nights with nothing over $30, and we\u2019ll send everyone.\u201d',goal:{k:'cheap',n:3,of:3,text:'Three nights with every dish at $30 or less'},win:'The neighborhood has adopted you.',perk:'neighbors',rep:3,cash:0},b:{who:'The Orchid Club',t:'\u201cThree slow nights, low light, nothing under $32. Our members will do the rest.\u201d',goal:{k:'posh',n:3,of:3,text:'Three nights on Linger, intimate light, every dish $32 or more'},win:'The Orchid Club has a standing reservation.',perk:'date',rep:3,cash:0}},
  {id:'screen',title:'A book or a camera',a:{who:'A cookbook publisher',t:'\u201cFind two new secret pairings in six days and there\u2019s a book in it.\u201d',goal:{k:'secret',n:2,of:6,text:'Two new secret pairings in six days'},win:'The book sells out twice.',rep:4,cash:1100},b:{who:'A television crew',t:'\u201cThree nights in a row with guests at 76 or happier, and we\u2019ll film a series.\u201d',goal:{k:'happy',n:3,of:5,text:'Three nights with guests at 76 or happier, in five days'},win:'The first episode airs on a Sunday.',rep:9,cash:300}}
];
function goalStep(g,x){ // called after each night
  const one={veg:()=>x.menu.every(isVeg)?1:0,net:()=>Math.max(0,x.net),cheap:()=>x.menu.every(d=>d.price<=30)?1:0,posh:()=>x.pace==='linger'&&x.mood==='Intimate'&&x.menu.every(d=>d.price>=32)?1:0,secret:()=>x.newSecrets,happy:()=>x.avg>=76?1:0}[g.k]();g.got=(g.got||0)+one;g.used=(g.used||0)+1;return g.got>=g.n?'won':g.used>=g.of||(['veg','cheap','posh'].includes(g.k)&&g.of-g.used<g.n-g.got)?'lost':'on';
}
/* ---------- rare finds ---------- */
const RARES=[{id:'t_truffle',name:'Black truffle',n:3,each:15,keep:5,from:'A man with a small dog and a paper bag'},{id:'wagyu',name:'Wagyu',n:3,each:27,keep:3,from:'The butcher has set something aside'},{id:'lobster',name:'Live lobster',n:4,each:22,keep:2,from:'A boat came in early'}];
function rareFor(sd){if(sd<3||![3,5,8,10,13,15,18].includes(sd%20||20)&&sd%5!==0)return null;return RARES[(sd*7+3)%3]}
if(typeof module!=='undefined')module.exports={judge};
