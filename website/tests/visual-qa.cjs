const {app,BrowserWindow}=require('electron');
const assert=require('node:assert/strict'), fs=require('node:fs'), os=require('node:os'), path=require('node:path');
const root=path.resolve(__dirname,'..'),out=process.env.CHATLENS_QA_OUTPUT||fs.mkdtempSync(path.join(os.tmpdir(),'chatlens-site-'));
fs.mkdirSync(out,{recursive:true});app.setPath('userData',fs.mkdtempSync(path.join(os.tmpdir(),'chatlens-qa-')));app.disableHardwareAcceleration();app.on('window-all-closed',()=>{});
app.whenReady().then(async()=>{let checks=0;
for(const [width,height] of [[1440,900],[1024,768],[390,844],[320,740]]){
const win=new BrowserWindow({width,height,show:false,useContentSize:true,webPreferences:{offscreen:true,contextIsolation:true,nodeIntegration:false,sandbox:true,partition:'cl-test-'+width}});
win.webContents.session.webRequest.onBeforeRequest((d,cb)=>cb({cancel:/^https?:/.test(d.url)}));const errors=[];win.webContents.on('console-message',(e,x)=>{if(typeof x==='object'&&x.level==='error')errors.push(x.message)});
await win.loadFile(process.env.CHATLENS_HTML||path.join(root,'index.html'));const run=js=>win.webContents.executeJavaScript(js),pause=ms=>new Promise(r=>setTimeout(r,ms));await pause(120);
assert.equal(await run('document.documentElement.lang'),'pt-MZ');checks++;
for(const lang of ['pt','en']){await run("document.getElementById('"+lang+"').click()");assert.equal(await run('document.documentElement.lang'),lang==='pt'?'pt-MZ':'en');checks++;
for(const theme of ['light','dark']){await run("if(document.documentElement.dataset.theme!=='"+theme+"')document.getElementById('theme').click();window.scrollTo({top:0,behavior:'instant'})");await pause(80);assert.equal(await run('document.documentElement.dataset.theme'),theme);
assert.equal(await run('document.documentElement.scrollWidth>innerWidth'),false,width+' overflow '+lang+'/'+theme);
assert.equal(await run('Array.from(document.images).filter(i=>i.complete&&i.naturalWidth===0).length'),0);
assert.equal(await run('Array.from(document.querySelectorAll(\'[href^="#"]\')).filter(a=>!document.getElementById(a.getAttribute("href").slice(1))).length'),0);
assert.ok(await run('document.body.innerText.includes("100% Open Source")||document.body.innerText.includes("100% OPEN SOURCE")'));
assert.ok(await run('Array.from(document.querySelectorAll("a[href]")).some(a=>a.getAttribute("href")==="https://github.com/danielcodemoz/chatlens")'));
assert.ok(await run('Array.from(document.querySelectorAll("a[href]")).some(a=>a.getAttribute("href")==="https://github.com/danielcodemoz/chatlens/releases/download/v0.1.2/ChatLens-Setup.exe")'));
assert.ok(await run('Array.from(document.querySelectorAll("a[href]")).some(a=>a.getAttribute("href")==="https://danielpro.dev/apoiar/")'));
assert.equal(await run('/private preview|pré-visualização interna|repositório privado|internal site preview/i.test(document.body.innerText)'),false);checks+=9;
if(width===1440&&theme==='light'&&lang==='pt'){fs.writeFileSync(path.join(out,'hero-1440-light.png'),(await win.webContents.capturePage()).toPNG());}
if(width===1440&&theme==='dark'&&lang==='en'){fs.writeFileSync(path.join(out,'hero-1440-dark.png'),(await win.webContents.capturePage()).toPNG());}
if(width===390&&theme==='light'&&lang==='pt'){fs.writeFileSync(path.join(out,'hero-390-light.png'),(await win.webContents.capturePage()).toPNG());}
}}
for(const id of ['home','import','search','ask','visual','archive']){await run("document.getElementById('tab-"+id+"').click()");assert.equal(await run("document.getElementById('tab-"+id+"').getAttribute('aria-selected')"),'true');await pause(40);assert.ok(await run("document.getElementById('galleryShot').naturalWidth>0"));checks+=2;}
await run("document.getElementById('expandGallery').click()");assert.equal(await run("document.getElementById('lightbox').open"),true);await run("document.getElementById('close').click()");assert.equal(await run("document.getElementById('lightbox').open"),false);checks+=2;
await run("document.querySelector('details summary').click()");assert.equal(await run("document.querySelector('details').open"),true);checks++;
if(width<=700){await run("document.getElementById('menu').click()");assert.equal(await run("document.getElementById('menu').getAttribute('aria-expanded')"),'true');await run("document.getElementById('navlinks').querySelector('a').click()");assert.equal(await run("document.getElementById('menu').getAttribute('aria-expanded')"),'false');checks+=2;}
assert.deepEqual(errors,[]);checks++;
console.log('PASS',width,height);win.destroy();
}
console.log('TOTAL',checks);app.exit(0);
}).catch(e=>{console.error(e);app.exit(1)});
