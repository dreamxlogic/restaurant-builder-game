// What a kitchen can use, and how it earns the rest. U = the saved record: had (yours from before), open (earned), made (tables each main has pleased)
const TIER={pasta:1,soup:1,salmon:1,beef:1,chicken:2,burrata:2,risotto:2,shrimp:2,lamb:3,octopus:3,cauli:3,scallops:3,duck:3,cod:4,tuna:4,ravioli:4};
const START=['t_cress','t_thyme','t_parm','t_crouton','a_oil','a_garlic','s_asparagus','s_tomato','s_carrots','p_white'];
// the market opens up as you earn stars
const SHOP={2:['t_basil','t_dill','a_chili','s_mush','s_cucumber','p_charcoal'],3:['t_smoke','a_seeds','s_citrus','a_currant'],4:['t_caviar','s_kumquat']};
// please enough tables with the same main and it teaches you: a way to cook it, a private sauce, a garnish, a plate
const LADDER={scallops:['gentle','brownbutter','t_pancetta','p_gold'],beef:['gentle','peppercorn','t_shallots','p_copper'],duck:['gentle','cherry','s_fig','p_copper'],salmon:['gentle','miso','t_chives','p_glass'],shrimp:['hard','romesco','s_lemon','p_clay'],pasta:['gentle','pesto','t_crumbs','p_bowl'],risotto:['hard','saffron','t_pancetta','p_bowl'],soup:['hard','beet','t_sage','p_bowl'],
  chicken:['gentle','romesco','s_potato','p_copper'],lamb:['gentle','chimi','a_pom','p_copper'],octopus:['hard','chimi','t_crumbs','p_clay'],cod:['hard','dashi','s_radish','p_bowl'],tuna:['classic','orange','t_roe','p_glass'],burrata:['classic','tomato','s_fig','p_glass'],cauli:['hard','brownbutter','a_hazel','p_clay'],ravioli:['classic','parm','t_sage','p_bowl']},RUNGS=[4,10,18,28],RUNG=['a new way to cook it','a private sauce','a showpiece garnish','a signature plate'];
// sauces that have to be learned before a main can use them. learned once, they work everywhere they suit
const LEARN={scallops:['brownbutter'],beef:['peppercorn','chimi'],wagyu:['peppercorn'],duck:['cherry'],salmon:['miso'],shrimp:['romesco','chimi'],pasta:['pesto'],risotto:['saffron'],soup:['beet'],chicken:['romesco'],lamb:['chimi'],octopus:['chimi'],cod:['dashi'],tuna:['orange'],burrata:['tomato'],cauli:['brownbutter'],ravioli:['parm']};
const STRANGE=['a_bgarlic','t_roe','a_pom','p_glass','s_fig','a_hazel','t_pancetta'];
// two things only one restaurant can have. the other is gone until next year
const EXCLUSIVE=[
  [{id:'x_lamb',main:'lamb',name:'Salt-marsh lamb',tag:'Salt-marsh',line:'From a flock that grazes by the sea.'},{id:'x_burrata',main:'burrata',name:'Burrata made this morning',tag:'This morning\u2019s',line:'Driven over before you open.'}],
  [{id:'x_tuna',main:'tuna',name:'Line-caught tuna',tag:'Line-caught',line:'One fish, one fisherman, one buyer.'},{id:'x_octopus',main:'octopus',name:'Octopus off the night boat',tag:'Night boat',line:'It never saw a freezer.'}],
  [{id:'x_beef',main:'beef',name:'Dry-aged beef',tag:'Dry-aged',line:'Forty-five days on the bone.'},{id:'x_scallops',main:'scallops',name:'Day-boat scallops',tag:'Day-boat',line:'Out at four, in your kitchen by noon.'}],
  [{id:'x_cod',main:'cod',name:'Winter black cod',tag:'Winter-caught',line:'Fattest in the coldest water.'},{id:'x_chicken',main:'chicken',name:'Blue-legged chicken',tag:'Blue-legged',line:'The farm sells to two restaurants. One is in Lyon.'}]
];
const OLDKIT=['scallops','beef','duck','salmon','shrimp','pasta','risotto','soup','butter','pea','carrot','jus','orange','saffron','tomato','pesto','parm','pumpkin','beet','t_caviar','t_cress','t_basil','t_dill','t_thyme','t_parm','t_crouton','t_smoke','a_currant','a_chili','a_seeds','a_oil','a_garlic','s_asparagus','s_carrots','s_mush','s_tomato','s_citrus','s_kumquat','s_cucumber','p_white','p_charcoal',...['scallops','beef','duck','salmon','shrimp','pasta','risotto','soup'].flatMap(m=>['gentle','classic','hard'].map(c=>`${m}@${c}`))];
const newKit=(old,best=1)=>({had:old?[...OLDKIT]:[],open:[],made:{},best,given:0,ex:null,fresh:[],paid:[]});
const friendsOf=regs=>REGULARS.filter(r=>r.brings&&regs?.[r.id]&&!regs[r.id].gone&&regs[r.id].mood>=2);
// is this open? m = the main it would go on, for sauces and cooking
function isOpen(U,id,m,regs){
  if(!U)return true;if(U.had.includes(id)||U.open.includes(id))return true;const x=F_[id];
  if(id.includes('@')){const[a,c]=id.split('@');return!LADDER[a]||LADDER[a][0]!==c}
  if(x?.slot==='main')return!!x.rare||TIER[id]<=U.best||U.ex?.main===id;
  if(x?.slot==='sauce')return!(LEARN[m]||[]).includes(id);
  return!!(x?.rare||x?.gift)||START.includes(id)||Object.entries(SHOP).some(([n,l])=>U.best>=n&&l.includes(id))||friendsOf(regs).some(r=>r.brings===id);
}
const rungsOf=(U,m)=>(LADDER[m]||[]).map((id,i)=>({id:i?id:`${m}@${id}`,i})).filter(r=>!U.had.includes(r.id)).map((r,n)=>({...r,at:RUNGS[n],done:(U.made[m]||0)>=RUNGS[n]}));
const nextRung=(U,m)=>rungsOf(U,m).find(r=>!r.done)||null;
const nameOf=id=>id.includes('@')?`${F_[id.split('@')[0]].short}, ${lower(COOKS[id.split('@')[0]][id.split('@')[1]].name)}`:PLATES[id]?.name||F_[id]?.name||id;
// open something for good. says nothing if it was already yours
function grant(U,id,why,regs){if(U.had.includes(id)||U.open.includes(id)||id.includes('@')===false&&F_[id]?.slot!=='sauce'&&isOpen(U,id,null,{}))return null;U.open.push(id);const n={id,why};U.fresh.push(n);return n}
// after a night: add up what was served and hand out what that earned. have(id) = the pictures for it exist
function afterNight(U,count,book,stars_,regs,have=()=>true){
  const out=[],extra=[],add=g=>g&&out.push(g);for(const[m,n]of Object.entries(count))if(LADDER[m])U.made[m]=(U.made[m]||0)+n;
  for(const m of Object.keys(U.made))for(const r of rungsOf(U,m))if(r.done&&!U.paid.includes(m+r.i)&&have(r.id)){U.paid.push(m+r.i);const g=grant(U,r.id,`From pleasing ${r.at} tables with ${lower(F_[m].name)}`,regs);g?out.push(g):extra.push(m)}
  while(U.given<Math.floor(book/3)){const id=STRANGE.find(i=>have(i)&&!isOpen(U,i,null,{}));if(!id)break;U.given++;add(grant(U,id,`For finding ${U.given*3} secret pairings`,regs))}
  if(stars_>U.best){const b=U.best;U.best=stars_;for(let n=b+1;n<=stars_;n++)for(const id of[...Object.keys(TIER).filter(m=>TIER[m]===n),...(SHOP[n]||[])])if(have(id)&&!U.had.includes(id)&&!U.open.includes(id)){const g={id,why:`${['','','Two','Three','Four','Five'][n]} stars opened this`};U.fresh.push(g);out.push(g)}}
  return{out,extra};
}
// how to get something, in one line
function howTo(U,id,regs){
  const x=F_[id];if(id.includes('@')){const m=id.split('@')[0];return`Please ${RUNGS[rungsOf(U,m).findIndex(r=>r.id===id)]??4} tables with ${lower(F_[m].name)}`}
  if(x?.slot==='main')return x.rare?'Now and then, someone brings it to your door':`Opens at ${['','one star','two stars','three stars','four stars'][TIER[id]]}`;
  if(x?.gift)return id==='t_gold'?'Win over an actor who is watching his figure':'Surprise a chef who has eaten everything';if(x?.rare)return'Now and then, someone brings it to your door';
  const n=Object.keys(SHOP).find(n=>SHOP[n].includes(id));if(n)return`The market sells it once you have ${['','','two','three','four'][n]} stars`;
  const L=[],lad=Object.keys(LADDER).filter(m=>LADDER[m].includes(id)&&rungsOf(U,m).some(r=>r.id===id)).sort((a,b)=>isOpen(U,b,null,regs)-isOpen(U,a,null,regs)||TIER[a]-TIER[b])[0],reg=REGULARS.find(r=>r.brings===id),com=COMMISSIONS.find(c=>c.brings===id);
  if(id==='p_gold')return'Earn one great review from a critic';if(id==='a_bgarlic')return'Find three secret pairings';
  if(reg&&!regs?.[reg.id]?.gone)L.push(`${reg.name.split(/[,]/)[0].replace(/ from the.*/,'')} ${reg.id==='alvarez'?'bring':'brings'} it to places ${reg.id==='alvarez'?'they love':'worth coming back to'}`);if(com&&!L.length)L.push(`${com.who.split(',')[0]} could get you some`);if(lad)L.push(`please ${rungsOf(U,lad).find(r=>r.id===id).at} tables with ${lower(F_[lad].name)}`);
  return upper(L.join(', or '));
}
