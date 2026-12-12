const {app,BrowserWindow}=require('electron');
const assert=require('node:assert/strict'), fs=require('node:fs'), os=require('node:os'), path=require('node:path');
const root=path.resolve(__dirname,'..'),out=process.env.CHATLENS_QA_OUTPUT||fs.mkdtempSync(path.join(os.tmpdir(),'chatlens-site-'));
fs.mkdirSync(out,{recursive:true});app.setPath('userData',fs.mkdtempSync(path.join(os.tmpdir(),'chatlens-qa-')));app.disableHardwareAcceleration();app.on('window-all-closed',()=>{});
app.whenReady().then(async()=>{let checks=0;
for(const [width,height] of [[2048,679],[1920,1080],[1638,543],[1366,768],[1440,900],[1024,768],[768,1024],[390,844],[320,740]]){
const win=new BrowserWindow({width,height,show:false,useContentSize:true,webPreferences:{offscreen:true,contextIsolation:true,nodeIntegration:false,sandbox:true,partition:'cl-test-'+width}});
win.webContents.session.webRequest.onBeforeRequest((d,cb)=>cb({cancel:/^https?:/.test(d.url)}));const errors=[];win.webContents.on('console-message',(e,x)=>{if(typeof x==='object'&&x.level==='error')errors.push(x.message)});
await win.loadFile(process.env.CHATLENS_HTML||path.join(root,'index.html'));const run=js=>win.webContents.executeJavaScript(js),pause=ms=>new Promise(r=>setTimeout(r,ms));await pause(100);
assert.equal(await run('document.documentElement.lang'),'pt-MZ');checks++;
for(const lang of ['pt','en']){await run("document.getElementById('"+lang+"').click()");assert.equal(await run('document.documentElement.lang'),lang==='pt'?'pt-MZ':'en');checks++;
for(const theme of ['light','dark']){await run("if(document.documentElement.dataset.theme!=='"+theme+"')document.getElementById('theme').click();window.scrollTo({top:0,behavior:'instant'})");await pause(100);assert.equal(await run('document.documentElement.dataset.theme'),theme);
assert.equal(await run('document.documentElement.scrollWidth>innerWidth'),false,width+' overflow '+lang+'/'+theme);
assert.equal(await run('Array.from(document.images).filter(i=>i.complete&&i.naturalWidth===0).length'),0);
assert.equal(await run('Array.from(document.querySelectorAll(\'[href^="#"]\')).filter(a=>!document.getElementById(a.getAttribute("href").slice(1))).length'),0);
assert.equal(await run('document.querySelector("meta[name=robots]").content'),'noindex,nofollow');checks+=5;
if(width>=1366){const bounds=await run(`(()=>{const d=s=>document.querySelector(s).getBoundingClientRect();return {gap:d('.hero-copy').top-d('.header').bottom,total:d('.signal').bottom}})()`);assert.ok(bounds.gap>=0&&bounds.gap<32,JSON.stringify(bounds));assert.ok(bounds.total<=height+10,'hero overflow '+width+' '+lang+' '+theme+' '+JSON.stringify(bounds));checks+=2;}
if([2048,1638,1440,390].includes(width)&&((theme==='light'&&lang==='pt')||(theme==='dark'&&lang==='en'))){fs.writeFileSync(path.join(out,'hero-'+width+'-'+theme+'.png'),(await win.webContents.capturePage()).toPNG());if(width===1440){for(const id of ['interface','evidence','privacy']){await run("window.scrollTo({top:document.getElementById('"+id+"').offsetTop-70,behavior:'instant'})");await pause(150);fs.writeFileSync(path.join(out,id+'-'+theme+'.png'),(await win.webContents.capturePage()).toPNG())}}}
}}
for(const id of ['home','import','search','ask','visual']){await run("document.getElementById('tab-"+id+"').click()");assert.equal(await run("document.getElementById('tab-"+id+"').getAttribute('aria-selected')"),'true');await pause(50);assert.ok(await run("document.getElementById('galleryShot').naturalWidth===1440"));checks+=2;}
await run("document.getElementById('tab-visual').dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}))");assert.equal(await run("document.getElementById('tab-home').getAttribute('aria-selected')"),'true');checks++;
await run("document.getElementById('expandGallery').click()");assert.equal(await run("document.getElementById('lightbox').open"),true);await run("document.getElementById('close').click()");assert.equal(await run("document.getElementById('lightbox').open"),false);checks+=2;
await run("document.querySelector('details summary').click()");assert.equal(await run("document.querySelector('details').open"),true);checks++;
if(width<=700){await run("document.getElementById('menu').click()");assert.equal(await run("document.getElementById('menu').getAttribute('aria-expanded')"),'true');await run("document.getElementById('navlinks').querySelector('a').click()");assert.equal(await run("document.getElementById('menu').getAttribute('aria-expanded')"),'false');checks+=2;}
const loaded=new Promise(resolve=>win.webContents.once('did-finish-load',resolve));win.webContents.reload();await loaded;await pause(100);assert.equal(await run('document.documentElement.lang'),'en');assert.equal(await run('document.documentElement.dataset.theme'),'dark');assert.deepEqual(errors,[]);checks+=3;
console.log('PASS',width,height);win.destroy();
}
console.log('TOTAL',checks);app.exit(0);
}).catch(e=>{console.error(e);app.exit(1)});
