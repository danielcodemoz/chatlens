const {chromium}=require("playwright-core");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const {createHash}=require("node:crypto");
const source="https://chatlens.danielpro.dev/";
(async()=>{
  const browser=await chromium.launch({channel:"msedge",headless:true});
  try {
    const page=await browser.newPage({acceptDownloads:true});
    const errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    await page.goto(source,{waitUntil:"domcontentloaded"});
    await page.getByRole('button',{name:'PT',exact:true}).click();
    await page.locator('#lens.ready').waitFor();
    assert.equal(await page.locator('#model .network svg').count(),2);
    const first=await page.locator('.rim').evaluate(el=>el.style.transform);
    await page.waitForFunction(old=>document.querySelector('.rim').style.transform!==old,first);
    console.log("Hero OK: animated lens and two source icons");
    await page.locator('a[href="#interface"]').first().click();
    const film=page.locator('#tour');
    for(const language of ["pt","en"]){
      if(language==="en")await page.locator('#en').click();
      await page.waitForFunction(lang=>{
        const v=document.querySelector('#tour');
        return v.currentSrc.endsWith('tour-'+lang+'.mp4') && !v.paused && v.loop && v.muted && v.videoWidth>=1280 && v.currentTime>.2;
      },language);
      console.log("Live video OK",language,await film.evaluate(v=>v.duration));
    }
    await film.evaluate(v=>v.currentTime=v.duration-.5);
    await page.waitForFunction(()=>document.querySelector('#tour').currentTime>21);
    await page.waitForFunction(()=>document.querySelector('#tour').currentTime<2);
    await page.locator('#tab-search').click();
    assert(await film.evaluate(v=>v.paused));
    await page.locator('.nav .brand').click();
    await page.locator('#pt').click();
    console.log("Playback OK: live loop and manual gallery");
    const link=page.getByRole('link',{name:'Descarregar para Windows',exact:true});
    const href=new URL(await link.getAttribute('href'),source);
    assert.equal(href.origin, new URL(source).origin);
    assert.match(href.pathname,/^\/windows\/v\d+\.\d+\.\d+\/ChatLens-Setup\.exe$/);
    const expected=fs.readFileSync('website/index.html','utf8').match(/SHA-256 · ([a-f0-9]{64})/)[1];
    const response=await page.request.get(href.href,{timeout:90000,maxRedirects:0});
    assert.equal(response.status(),200);
    const body=await response.body();
    const digest=data=>createHash("sha256").update(data).digest("hex");
    assert.equal(digest(body),expected);
    console.log("HTTPS OK",href.pathname,body.length,expected);
    const [download]=await Promise.all([page.waitForEvent("download",{timeout:45000}),link.click()]);
    await page.locator("#setup[open]").waitFor();
    await page.waitForFunction(()=>document.querySelector("#guide").currentTime>0);
    console.log("Video OK",await page.locator("#guide").evaluate(v=>v.duration));
    assert.equal(download.suggestedFilename(),"ChatLens-Setup.exe");
    assert.equal(digest(fs.readFileSync(await download.path())),expected);
    assert.equal(page.url().split("#")[0],source);
    await page.locator('#dismiss').click();
    await page.waitForFunction(()=>document.querySelector("#guide").paused);
    assert.deepEqual(errors,[]);
    console.log("Edge download OK",expected);
  } finally {await browser.close()}
})().catch(e=>{console.error(e.message.slice(0,280));process.exitCode=1});
