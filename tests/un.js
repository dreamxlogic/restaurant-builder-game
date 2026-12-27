// unlocking: node un.js phone|desk new|old
const fs=require('fs'),ph=process.argv[2]==='phone',old=process.argv[3]==='old';require('./play.js')(ph?{width:390,height:780}:{width:1440,height:900},async p=>{const w=t=>p.waitForTimeout(t),n0=`${ph?'p':'d'}${old?'o':'n'}`,s=n=>p.screenshot({path:`/tmp/U${n0}_${n}.jpg`,type:'jpeg',quality:84});
if(old){const o=JSON.parse(fs.readFileSync('/tmp/hersave.json','utf8'));o.places[0].rep=76;o.cash=5200;o.day=(o.t0||1)+3;await p.evaluate(j=>localStorage.setItem('restaurant-builder-1',j),JSON.stringify(o));await p.reload()}
else{await p.waitForSelector('#goform');await p.fill('#pname','Test');await p.click('#goform button[type=submit]')}
await p.waitForFunction(()=>document.querySelector('#load')?.hidden===true,null,{timeout:120000});await w(500);await s('today');
await p.click('[data-a=pantry]');await w(500);await s('wall');await p.click('#cover [data-a=close]');
await p.evaluate(()=>document.querySelector('[data-a=view][data-v=menu]').click());await w(300);await s('menu');await p.evaluate(()=>(document.querySelector('[data-a=new]')).click());await w(3500);await s('main');
await p.evaluate(()=>{const b=document.querySelector('#panel .body');b.scrollTop=9999});await w(300);await s('main2');
for(const k of['cook','sauce','top','plate']){await p.click(`[data-a=kind][data-v=${k}]`);await w(1500);await p.evaluate(()=>{const b=document.querySelector('#panel .body');b.scrollTop=9999});await w(200);await s(k)}
await p.evaluate(()=>document.querySelector('.more[data-a=pantry]')?.click());await w(300);await s('more');
console.log(await p.evaluate(()=>{const o=[...document.querySelectorAll('#panel *,#cover *')].filter(e=>e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflowX==='visible'&&e.clientWidth>0).map(e=>e.className||e.tagName);return JSON.stringify(o.slice(0,8))}));
})
