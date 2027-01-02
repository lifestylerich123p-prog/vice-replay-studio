// Storage calculator, console choice and deals pages in a real browser (EN + ES, two phone widths, no JavaScript).
//   NODE_PATH=$(npm root -g) node tools/advisor_check.js [site folder]
// Serves the built site itself; nothing outside is contacted and nothing is counted. The five parts run side by side.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.resolve(process.argv[2]||process.env.VICEREPLAY_SITE||path.join(__dirname,'../../vicereplay-site'));
const TYPE={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml'};
const srv=http.createServer((q,a)=>{let f=path.join(ROOT,decodeURIComponent(q.url.split(/[?#]/)[0]));if(!f.startsWith(ROOT)){a.writeHead(404);return a.end()}
if(f.endsWith('/'))f+='index.html';fs.readFile(f,(e,b)=>{a.writeHead(e?404:200,{'content-type':TYPE[path.extname(f)]||'application/octet-stream'});a.end(b)})});
(async()=>{await new Promise(r=>srv.listen(0,'127.0.0.1',r));const B='http://127.0.0.1:'+srv.address().port;const b=await chromium.launch();let bad=0,n0=0;const jobs=[];const ok=(n,c,x='')=>{if(!c)bad++;if(!c)console.log('FAIL',n,x);n0++};
for(const [lang,U,fits,D] of [['en','/gear/','fits','/guides/gta-6-deals/'],['es','/es/equipo/','alcanza','/es/guias/ofertas-gta-6/']]){for(const w of [390,320])jobs.push((async()=>{
const c=await b.newContext({viewport:{width:w,height:844},serviceWorkers:'block'});const p=await c.newPage();const errs=[],ext=[];p.on('pageerror',e=>errs.push(e.message));
await c.route('**/*',r=>{const u=r.request().url();if(u.startsWith(B+'/'))return r.continue();ext.push(u);r.abort()});
await c.route(/cloudflareinsights/,r=>r.abort());await c.route(/\/e\/[a-z-]+/,r=>{ext.push(r.request().url());r.abort()});   // never counted as a visitor
await p.goto(B+U+'#ps5');
const out=()=>p.textContent('#vr-calc-out');const fill=async o=>{for(const[k,v]of Object.entries(o))await p.fill('#'+k,String(v));return out()};
const vis=()=>p.$$eval('#vr-advisor .vrcat',x=>x.filter(e=>!e.hidden).map(e=>e.id));
let t=await fill({'vr-free':250,'vr-game':200});ok(lang+w+' installed left out -> fits 50',/50/.test(t)&&t.includes(fits),t);
ok(lang+w+' no product link when it fits',await p.$$eval('#vr-calc-next a',a=>a.length)===0);
t=await fill({'vr-n':2,'vr-avg':50});ok(lang+w+' two more downloads: 50 short, free first',/50/.test(t)&&/free-fix|qu%C3%A9-ocupa|qué-ocupa/.test(await p.getAttribute('#vr-calc-next a','href')),t);
ok(lang+w+' asks what can be freed',await p.isVisible('#vr-freeable'));
t=await fill({'vr-freeable':20});ok(lang+w+' still 30 short -> compare storage',/30/.test(t)&&await p.getAttribute('#vr-calc-next a','href')==='#vr-cat-storage',t);
await p.focus('#vr-freeable');await p.keyboard.press('End');await p.keyboard.press('Backspace');await p.keyboard.type('1');await p.evaluate(()=>document.querySelector('#vr-calc-next').scrollIntoView({block:'center'}));
const box=await p.locator('#vr-calc-next a').boundingBox();await p.mouse.click(box.x+box.width/2,box.y+box.height/2);await p.waitForTimeout(80);
ok(lang+w+' first tap on compare reaches the card',await p.evaluate(()=>document.activeElement.id==='vr-cat-storage'&&Math.abs(document.activeElement.getBoundingClientRect().top)<200));
t=await fill({'vr-freeable':-3});ok(lang+w+' negative explained, field stays',await p.isVisible('#vr-freeable')&&!/\d{2}/.test(t),t);
await fill({'vr-freeable':20});await p.selectOption('#vr-calc-platform','xsx');let v=await vis();ok(lang+w+' select changes cards',v.includes('vr-cat-storage_xbox')&&!v.includes('vr-cat-storage'),v);
ok(lang+w+' compare follows console',await p.getAttribute('#vr-calc-next a','href')==='#vr-cat-storage_xbox');
const st=()=>p.evaluate(()=>[document.querySelector('#vr-calc-platform').value,[...document.querySelectorAll('#vr-advisor .vrcat')].filter(e=>!e.hidden).length,localStorage.getItem('vr-gear-platform')]);
await p.reload();ok(lang+w+' reload keeps the picked console',(await st())[0]==='xsx',await st());
await p.goto(B+U+'#xss');await p.click('[data-pick="ps5"]');await p.reload();ok(lang+w+' button choice survives reload',(await st())[0]==='ps5',await st());
await p.click('[data-showall]');await p.reload();ok(lang+w+' show all survives reload',(await st())[0]===''&&(await st())[1]===7,await st());
await fill({'vr-free':250,'vr-game':200});await p.goto(B+D);await p.goBack();await p.waitForTimeout(150);
ok(lang+w+' after Back the answer matches the restored numbers',(await p.inputValue('#vr-free'))===''||/50/.test(await out()),await out());
await p.selectOption('#vr-calc-platform','xsx');
t=await fill({'vr-free':45.6,'vr-game':61.2});await p.fill('#vr-freeable','15.6');t=await out();ok(lang+w+' decimals: freeing exactly enough sells nothing',!(await p.getAttribute('#vr-calc-next a','href')).startsWith('#'),t);
await p.goto('about:blank');await p.goto(B+U+'#vr-advisor');ok(lang+w+' saved console kept',await p.$eval('#vr-calc-platform',e=>e.value)==='xsx'&&(await vis()).includes('vr-cat-storage_xbox'));
await p.evaluate(()=>{location.hash='ps5pro'});await p.waitForTimeout(100);ok(lang+w+' hash on same page',await p.$eval('#vr-calc-platform',e=>e.value)==='ps5pro');
await p.click('[data-showall]');ok(lang+w+' show all clears',await p.$eval('#vr-calc-platform',e=>e.value)===''&&(await vis()).length===7);
ok(lang+w+' nothing typed is sent',!ext.some(u=>/250|200/.test(u)));
ok(lang+w+' no sideways scroll',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
await p.focus('#vr-free');await p.keyboard.press('Tab');ok(lang+w+' tab order',await p.evaluate(()=>document.activeElement.id)==='vr-game');
await p.goto(B+D);const order=await p.evaluate(()=>{const y=s=>{const e=document.querySelector(s);return e?e.getBoundingClientRect().top+scrollY:-1};return [y('.lede'),y('#buy-the-game,#comprar-el-juego'),y('#out-of-space,#sin-espacio'),y('main h2, h2[id]'),y('#quick-answer')]});
ok(lang+w+' deals order',order.every((v,i)=>v>0&&(!i||v>order[i-1])),order);
await p.click('#out-of-space summary,#sin-espacio summary');await p.click('#out-of-space a[href$="#xss"],#sin-espacio a[href$="#xss"]');await p.waitForLoadState();
ok(lang+w+' question opens the advisor on that console',await p.$eval('#vr-calc-platform',e=>e.value)==='xss'&&p.url().includes(U));
ok(lang+w+' deals no sideways scroll',await p.goto(B+D).then(()=>p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)));
ok(lang+w+' no script errors',!errs.length,errs);await c.close()})());
jobs.push((async()=>{const c=await b.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});const p=await c.newPage();await c.route(/cloudflareinsights/,r=>r.abort());await p.goto(B+U);ok(lang+' without JavaScript: note + cards',await p.locator('#vr-advisor noscript p').isVisible()&&await p.locator('.vrcat').count()===7);await c.close()})())}
await Promise.all(jobs);await b.close();srv.close();console.log(JSON.stringify({checks:n0,bad}));process.exit(bad?1:0)})().catch(e=>{console.log('ERR',e.message.slice(0,400));process.exit(2)})
