// Clicks every affiliate link on the LIVE site (phone size) and checks where it goes, that nothing covers it, that the click
// is counted once per page and that the disclosure comes before the first link. Requests to the shops and to our own
// counters are stopped in the browser: no shop is contacted, no click is recorded. Stock and seller are NOT checked.
//   NODE_PATH=$(npm root -g) node tools/affiliate_click_check.js [part] [parts] [site folder]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const R=process.argv[4]||process.env.VICEREPLAY_SITE||path.join(__dirname,'../../vicereplay-site'),part=+(process.argv[2]||0),of=+(process.argv[3]||1);
let P=[];(function w(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){if(['.git','v','e','r'].includes(e.name)&&d==R)continue;const p=path.join(d,e.name);if(e.isDirectory())w(p);else if(e.name.endsWith('.html')&&/rel="sponsored/.test(fs.readFileSync(p,'utf8')))P.push('/'+path.relative(R,p).replace(/index\.html$/,''))}})(R);
P=P.sort().filter((_,i)=>i%of==part);(async()=>{const b=await chromium.launch();let n=0,bad=[],cnt=0,hid=0;
for(const u of P){const c=await b.newContext({viewport:{width:390,height:844},serviceWorkers:'block'});let ext=[],ev=[];
await c.route('**/*',r=>{const x=r.request().url();if(/amazon\.com|a9yw\.net/.test(x)){ext.push(x);return r.abort()}if(/vicereplay\.com\/e\/[a-z-]+/.test(x)){ev.push(x);return r.abort()}if(/youtube/.test(x))return r.abort();return r.continue()});
await c.route(/cloudflareinsights/,r=>r.abort());const p=await c.newPage();const res=await p.goto('https://vicereplay.com'+u,{waitUntil:'load'});if(res.status()!=200)bad.push([u,res.status()]);
const L=p.locator('a[rel~="sponsored"]');const k=await L.count();
for(let i=0;i<k;i++){const a=L.nth(i);const want=await a.getAttribute('href');const vis=await a.isVisible();if(!vis){hid++;continue}ext=[];
const covered=await a.evaluate(e=>{e.scrollIntoView({block:'center'});const r=e.getClientRects()[0];const t=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !(t&&(e.contains(t)||t.contains(e)))});if(covered)bad.push([u,'covered',want]);
await a.evaluate(e=>e.click());for(let t=0;t<20&&!ext.length;t++)await p.waitForTimeout(50);n++;if(ext[0]!==want)bad.push([u,want,ext[0]]);for(const q of c.pages())if(q!==p)await q.close();}
if(k&&!ev.length)bad.push([u,'no count sent']);else cnt+=ev.length;
const disc=await p.evaluate(()=>{const a=document.querySelector('a[rel~="sponsored"]');if(!a)return true;const r=document.createRange();r.setStart(document.body,0);r.setEndBefore(a);return /Amazon Associate|Afiliado de Amazon|afiliado|affiliate/i.test(r.toString())});if(!disc)bad.push([u,'disclosure is not before the first link']);await c.close()}
console.log(JSON.stringify({pages:P.length,clicked:n,hidden:hid,counts:cnt,bad},null,1));await b.close();process.exit(bad.length?1:0)})().catch(e=>{console.log('ERR',e.message.slice(0,300));process.exit(1)});
