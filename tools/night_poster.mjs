// Makes the night clock's pictures again from our own scene (Dec 27, 2026): node tools/night_poster.mjs
// site/assets/night/poster.webp (the page before the scene runs), card.webp (home pages) and og-en.jpg / og-es.jpg.
// Runs offline; the results are committed, so the site build needs no browser.
import {createRequire} from "node:module";
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
const {chromium} = createRequire(import.meta.url)("playwright");
const A = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "site", "assets"), OUT = path.join(A, "night");
const data = JSON.parse(fs.readFileSync(path.join(A, "..", "night.json"), "utf8")), js = f => fs.readFileSync(path.join(A, f), "utf8"), font = f => fs.readFileSync(path.join(A, "fonts", f)).toString("base64");
const SIGN = {en: ["12:06 AM", "Leonida<br>After Dark", "Which GTA 6 night secrets are out right now"], es: ["12:06 AM", "Leonida<br>de noche", "Qué secretos nocturnos de GTA 6 puedes ver ahora"]};
fs.mkdirSync(OUT, {recursive: true});
const browser = await chromium.launch();
async function shot(w, h, minute, x, over = "") {   // the scene at an hour, looking at x, with a line of text over it
  const p = await browser.newPage({viewport: {width: w, height: h}});
  await p.setContent(`<style>@font-face{font-family:Anton;src:url(data:font/woff2;base64,${font("anton-latin.woff2")})}@font-face{font-family:Montserrat;font-weight:100 900;src:url(data:font/woff2;base64,${font("montserrat-latin.woff2")})}
    body{margin:0;color:#fff}#s,canvas{position:absolute;inset:0;width:100%;height:100%;display:block}#o{position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,2,20,.88),rgba(5,2,20,.55) 48%,rgba(5,2,20,0) 74%);padding:44px 56px}
    b{display:block;font:400 34px/1 Anton}b i{font-style:normal;color:#00e5d2}h1{font:400 92px/1.12 Anton;margin:92px 0 18px;max-width:640px}h1 span{color:#ff6db5;display:block;font-size:64px;line-height:1.25}p{font:800 32px/1.3 Montserrat;margin:0;max-width:560px}small{position:absolute;left:56px;bottom:34px;font:700 24px Montserrat}</style><div id="s"><canvas></canvas></div>${over}<span style="font:20px Anton;opacity:0">x</span>`);
  await p.addScriptTag({content: js("vr-night-core.js")}); await p.addScriptTag({content: js("vr-night-scene.js")});
  await p.evaluate(async ([minute, x, S]) => { const on = {}; for (const s of S) { const k = VRNight.state(s, minute, 360).k; on[s.id] = k === "good" ? 1 : k === "maybe" ? .45 : 0; } VRNightScene.on(on); await VRNightScene.start(document.querySelector("canvas"), {minute, at: x}); }, [minute, x, data.secrets]);
  await p.waitForTimeout(900); return p;
}
async function webp(p, w, h, quality) {   // Chromium's own encoder, so no extra tool is needed
  const png = (await p.screenshot({type: "png"})).toString("base64");
  return Buffer.from(await p.evaluate(async ([png, w, h, q]) => { const i = new Image(); i.src = "data:image/png;base64," + png; await i.decode(); const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(i, 0, 0, w, h); return c.toDataURL("image/webp", q).split(",")[1]; }, [png, w, h, quality]), "base64");
}
let p = await shot(1040, 664, 60, 1700); fs.writeFileSync(path.join(OUT, "poster.webp"), await webp(p, 1040, 664, .8)); await p.close();
p = await shot(960, 504, 3, 1640); fs.writeFileSync(path.join(OUT, "card.webp"), await webp(p, 480, 252, .8)); await p.close();
for (const [lang, [time, title, line]] of Object.entries(SIGN)) {
  p = await shot(1200, 630, 6, 1340, `<div id="o"><b>VICE <i>REPLAY</i></b><h1>${title}<span>${time}</span></h1><p>${line}</p><small>vicereplay.com</small></div>`);
  await p.screenshot({path: path.join(OUT, `og-${lang}.jpg`), type: "jpeg", quality: 84}); await p.close();
}
await browser.close();
for (const f of fs.readdirSync(OUT)) console.log(f, fs.statSync(path.join(OUT, f)).size);
