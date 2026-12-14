// Usage: node tests/web.cjs [--capture]
const {chromium}=require('playwright-core'),{pathToFileURL}=require('url'),assert=require('node:assert/strict')
const fs=require('node:fs'),p=require('node:path'),z=require('node:zlib')
const widget=fs.readFileSync('widgets/bauliere/orbita/widget.owl')
const file=pathToFileURL(p.resolve('docs/index.html')).href
const capture=process.argv.includes('--capture')
async function main(){
 const browser=await chromium.launch({channel:process.env.CHANNEL||'msedge',args:['--enable-unsafe-swiftshader']})
 try{
  const issues=[]
  const page=await browser.newPage({viewport:{width:1200,height:960},locale:'es-MX',timezoneId:'America/Mexico_City'})
  page.on('pageerror',e=>issues.push(e.message))
  await page.goto(file)
  await page.waitForFunction(()=>typeof draw==='function',null,{timeout:15000})
  assert.equal(await page.locator('#name').textContent(),'Tierra')
  assert.equal(await page.locator('#atlas button').count(),22)
  assert.equal(await page.locator('#events button').count(),12)
  assert.deepEqual(z.inflateRawSync(Buffer.from(await page.evaluate(()=>INTENT.split('owl1.')[1].split(';')[0]),'base64url')),widget)
  const target=page.locator('.tile')
  for(const i of [8,16,17,18,19,20,21]){
   await page.click('#browse')
   await page.locator('#atlas button').nth(i).click()
   await page.waitForFunction(targetTime=>arrival>targetTime,capture?1.92:.1)
   if(capture){
    await target.screenshot({path:'docs/'+i+'.png'})
   }
  }
  assert.equal(await page.locator('#name').textContent(),'Kepler-16b')
  await page.click('#counter')
  await page.click('#pin')
  await page.reload()
  await page.waitForFunction(()=>typeof draw==='function')
  assert.equal(await page.locator('#name').textContent(),'Kepler-16b')
  await page.click('#browse')
  await page.click('#resume')
  const deck=new Set(['Tierra'])
  for(let i=1;i<22;i++){await page.click('#nd');deck.add(await page.locator('#name').textContent())}
  assert.equal(deck.size,22)
  for(let i=0;i<12;i++){
   await page.selectOption('#effect',String(i))
   assert.equal(await page.evaluate(()=>eventId),i)
   assert.equal(await page.evaluate(()=>sky.getContext('webgl2').getError()),0)
  }
  await page.selectOption('#destination','17')
  assert.equal(await page.locator('#name').textContent(),'Magnetar')
  await page.click('#how')
  await page.keyboard.press('Escape')
  await page.click('#browse')
  await page.locator('nav button').nth(1).click()
  await page.locator('#events button').nth(10).click()
  assert.equal(await page.evaluate(()=>eventId),10)
  await page.click('#browse')
  await page.locator('nav button').nth(2).click()
  assert.equal(await page.locator('.logrow').count(),22)
  assert.deepEqual(issues,[])
  await page.close()
  for(const locale of ['es-MX','en-GB','de-DE']){
   const t=await browser.newPage({locale,viewport:{width:340,height:764},userAgent:'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/140.0.0.0 Mobile Safari/537.36'})
   await t.goto(file)
   assert.equal(await t.locator('#name').textContent(),locale==='es-MX'?'Tierra':'Earth')
   assert.ok((await t.locator('#get').getAttribute('href')).startsWith('intent:'))
   assert.equal(await t.evaluate(()=>document.documentElement.scrollWidth),340)
   await t.close()
  }
  console.log('Passed: Android payload round trip, locales, 22 destinations, pin, cycle, 12 events, log, mobile width.')
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
