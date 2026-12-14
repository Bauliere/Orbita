// Generate the store gallery from the interactive preview's actual tiles.
// The WebGL renderer shares the widget's shader. No Android hardware is required.
const {chromium}=require('playwright-core')
const {createCanvas,loadImage}=require('@napi-rs/canvas')
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url')
const themes=require('./themes.json')
const dest=path.resolve(__dirname,'../widgets/bauliere/orbita')
const ids=[3,8,5,6,20,23]
const pageURL=pathToFileURL(path.resolve(__dirname,'../docs/index.html')).href
const size=420
async function run(){
 const browser=await chromium.launch({channel:process.env.CHANNEL||'msedge',args:['--enable-unsafe-swiftshader']})
 try{
  const page=await browser.newPage({viewport:{width:size,height:size},locale:'en-US',timezoneId:'America/Mexico_City'})
  await page.clock.setFixedTime(new Date('2026-12-14T16:15:00Z'))
  await page.goto(pageURL)
  await page.waitForFunction(()=>typeof draw==='function',null,{timeout:30000})
  await page.addStyleTag({content:'.tile{position:fixed;inset:0;z-index:10;border-radius:0}#counter{font-size:15px}#title{padding-bottom:4%}'})
  await page.evaluate(()=>{document.body.append($('.tile'));visible=false})
  const encoder=createCanvas(size,size)
  const recipe=['# Pixel skies in the daily tour. Each preview stays on the tile.']
  for(const [n,i] of ids.entries()){
   const folder=path.join(dest,n===0?'previews':'screens/'+(n+1))
   fs.mkdirSync(folder,{recursive:true})
   recipe.push('pinned = '+i+'; arrival = 2.2; elapsed = 1.9; kind = -1')
   await page.evaluate(i=>{
     change(i);visible=false
     const lon=i===3?-1.45:.25,lat=i===3?.28:.06
     draw([i,DATA.r[i],lon,lat],[1.9,2.2,-1,0],light(new Date()),[0,3,0,0],DATA.homeSky[i])
     for(const label of all('#title,#title strong,#title span'))label.style.opacity=1
   },i)
   for(const [name,colours] of Object.entries(themes)){
    await page.evaluate(([bg,accent,fg])=>{
     const blend=(a,b,f)=>'color-mix(in srgb, '+a+' '+(100-f)+'%, '+b+')'
     $('#strip').style.background=bg
     $('#strip').style.borderColor=blend(accent,bg,44)
     strip()
     all('#strip canvas').forEach((c,k)=>{
       const ctx=c.getContext('2d')
       ctx.globalCompositeOperation='source-in'
       ctx.fillStyle=[fg,accent,blend(fg,accent,34)][k]
       ctx.fillRect(0,0,c.width,c.height)
     })
    },colours)
    const png=await page.screenshot()
    if(n===0&&name==='tokyo-night'){
      if(png.length>307200)throw Error('Oversize PNG')
      fs.writeFileSync(path.join(dest,'preview.png'),png)
    }
    encoder.getContext('2d').drawImage(await loadImage(png),0,0)
    const data=encoder.toBuffer('image/webp',92)
    if(data.length>102400)throw Error('Oversize WebP')
    fs.writeFileSync(path.join(folder,name+'.webp'),data)
   }
   console.log(i,Object.keys(themes).length,'themes')
  }
  fs.writeFileSync(path.join(dest,'screens.txt'),recipe.join('\n')+'\n')
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
