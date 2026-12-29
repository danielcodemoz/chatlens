const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const fs = require('node:fs');
(async () => {
  fs.mkdirSync('preview',{recursive:true});
  const browser = await chromium.launch({ channel:'chrome', headless:true });
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(18000);
    const errors = [];
    page.on('pageerror', e=>errors.push(e.message));
    page.on('response', r=>{if(r.status()>=400) errors.push(r.status()+' '+r.url())});
    await page.goto('http://127.0.0.1:8056/');
    await page.evaluate(()=>document.fonts.ready);
    const click = s=>page.locator(s).first().click();
    for (const w of [1440,1024,905,768,701,390,320]) {
      await page.setViewportSize({width:w,height:900});
      for(const locale of ['pt','en']){
        await click('#'+locale);
        for(const mode of ['light','dark']){
          if(await page.getAttribute('html','data-theme')!==mode) await click('#theme');
          await page.evaluate(async()=>Promise.all([...document.images].map(img=>img.decode())));
          const overflow = await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
          assert(overflow<=0, JSON.stringify({w,locale,mode,overflow}));
          assert((await page.getAttribute('#heroShot','src')).includes(locale+'.webp'));
          if([1440,390].includes(w)) await page.screenshot({path:'preview/'+w+'-'+locale+'-'+mode+'.png'});
        }
      }
      console.log('Layout OK',w);
    }
    await click('#menu');
    await click('.support');
    await click('#supportPanel button');
    await click('#lens');await click('#back');await click('#lens');await click('#toSearch');
    assert.equal(await page.getAttribute('#tab-search','aria-selected'),'true');
    await page.setViewportSize({width:1366,height:820});
    for(const tab of ['home','import','search','archive','ask','visual']){
      await click('#tab-'+tab);
      await page.evaluate(()=>document.getElementById('galleryShot').decode());
      await click('#expandGallery');await click('#close');
    }
    await click('.support');
    await page.locator('#supportPanel[open]').waitFor();
    assert.equal(await page.getAttribute('#supportPanel a','href'),'https://danielpro.dev/apoiar/');
    await click('#supportPanel button');
    const links = page.locator('[data-setup]');
    assert.equal(await links.count(),4);
    const hash=require('node:crypto').createHash;
    const digest=await page.locator('.digest').textContent();
    for (const locale of ['pt','en']) {
      await click('#'+locale);
      for (let i=0;i<4;i++){
        const link=links.nth(i);
        assert((await link.getAttribute('href')).startsWith('windows/v'));
        assert.equal(await link.getAttribute('download'),'ChatLens-Setup.exe');
        const [download]=await Promise.all([page.waitForEvent('download'),link.evaluate(a=>a.click())]);
        assert.equal(download.suggestedFilename(),'ChatLens-Setup.exe');
        const file=await download.path();
        assert(digest.includes(hash('sha256').update(fs.readFileSync(file)).digest('hex')));
        assert.equal(new URL(page.url()).origin,'http://127.0.0.1:8056');
        await download.delete();
        await page.waitForFunction(()=>document.getElementById('guide').currentTime>0);
        assert((await page.getAttribute('#guide','src')).includes(locale+'.mp4'));
        await click('#dismiss');
        await page.waitForFunction(()=>{
          const video=document.querySelector('#guide');
          return !document.querySelector('#setup').open && video.paused && !video.hasAttribute('src');
        });
      }
    }
    await page.goto('http://127.0.0.1:8056/?desktop=1#apoiar');
    await page.locator('#supportPanel[open]').waitFor();
    assert.deepEqual(errors,[]);
    console.log('Passed: gallery, support, deep link, PT/EN downloads and playback');
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
