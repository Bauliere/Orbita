const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)]
const uiLang=new URLSearchParams(location.search).get('lang')||navigator.language
const locale=/^es($|[-_])/i.test(uiLang)?'es':'en', L=DATA[locale]
document.documentElement.lang=locale
document.title=L.title+' · Bauliere'
for(const n of all('[data-i]'))n.textContent=L[n.dataset.i]
if(/Android/i.test(navigator.userAgent)){
 $('#get').href=INTENT
 $('#get span').textContent=L.openIn
 $('#backup').hidden=false
}
const es=locale==='es'
$('#sub').textContent=es?'Un cielo distinto cada mañana. Gira los astros con el dedo y descubre los 25 destinos de tu observatorio.':'A different sky each morning. Spin each world with a touch and discover all 25 destinations in your observatory.'
$('#browse span').textContent=L.atlas+' + '+L.backdrop
$('#how span').textContent=$('#guide h2').textContent=es?'Cómo explorar':'How to explore'
$('#instructions').textContent=es?'Elige un astro o un fenómeno en los selectores. Abre el atlas para elegir un fondo, mezclar el cielo y el destino o fijar un astro. Las simulaciones no cuentan como avistamientos.':'Choose a destination or a phenomenon below. Open the atlas to choose a sky, shuffle both or pin your destination. Simulations do not count as sightings.'
$('#how').onclick=()=>{$('#guide').showModal();$('#guide').scrollTop=0}
for(const b of all('.close')){
 b.setAttribute('aria-label',es?'Cerrar':'Close')
 b.onclick=()=>b.closest('dialog').close()
}
for(const dialog of all('dialog'))dialog.onclick=e=>{
 if(e.target!==dialog)return
 const r=dialog.getBoundingClientRect()
 if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()
}
for(const b of all('.language button')){
 b.setAttribute('aria-pressed',b.lang===locale)
 b.onclick=()=>{const u=new URL(location.href);u.searchParams.set('lang',b.lang);location.href=u}
}
function pixelTitle(){
 const cv=$('#logo'),ctx=cv.getContext('2d')
 $('h1').setAttribute('aria-label',L.title)
 const glyphs=[
 [62,99,99,99,99,99,62],[126,99,99,126,108,102,99],[126,99,99,126,99,99,126],[63,12,12,12,12,12,63],[255,24,24,24,24,24,24],[28,54,99,99,127,99,99]]
 const cells=[]
 let x=0
 glyphs.forEach((rows,i)=>{
   const w=[7,7,7,6,8,7][i]
   rows.forEach((v,y)=>{for(let j=0;j<w;j++)if(v&(1<<(w-1-j)))cells.push([x+j,y+3])})
   x+=w+1
 })
 if(es)cells.push([4,0],[5,0],[3,1],[4,1])
 cv.height=es?13:11
 if(!es)ctx.translate(0,-2)
 for(const [dx,dy,h,tint] of [[1,2,1,'#0e1028'],[0,1,2,'#0e1028'],[0,1,1,'#ac6573'],[0,0,1,'#fff0cf']]){
   for(const [u,v] of cells){
    ctx.fillStyle=dy===0&&v>=8?'#ffc581':dy===0&&v===7?'#ffdf9a':tint
    ctx.fillRect(u+dx,v+dy,1,h)
   }
 }
}
pixelTitle()
const atlasDialog=$('#explore')
function openAtlas(){setTab(0);atlasDialog.showModal();atlasDialog.scrollTop=0}
$('#browse').onclick=openAtlas
$('#destination').setAttribute('aria-label',es?'Destino':'Destination')
$('#effect').setAttribute('aria-label',L.events)

L.names.forEach((label,i)=>$('#destination').add(new Option(label,i)))
$('#destination').onchange=e=>pick(+e.target.value)
$('#effect').onchange=e=>{if(+e.target.value>=0)play(+e.target.value,true);e.target.value='-1'}
for(const i of [3,8,16,22,15]){
 const el=document.createElement('button'),im=new Image()
 el.title=L.names[i];el.dataset.index=i
 im.src='data:image/png;base64,'+DATA.thumbs[i];im.alt=el.title;el.append(im)
 el.onclick=()=>pick(i);$('#looks').append(el)
}
const key='bauliere.orbita.05'
const ids=DATA.cards.map((_,i)=>i)
const pad=n=>String(n).padStart(2,'0'), day=d=>Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/86400000-(d.getHours()<5?1:0)
function shuffle(order){
 for(let i=order.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[order[i],order[j]]=[order[j],order[i]]}
 return order
}
const state={route:3,queue:shuffle(ids.filter(i=>i!==3)),date:day(new Date()),pin:-1,pick:-1,visits:{},events:{},cycles:0,skies:[...DATA.homeSky],mixSkies:false,rollSky:-1,skyOwner:-1,skyDay:-1,edition:ids.length}
try{const old=JSON.parse(localStorage.getItem(key));if(old&&ids.includes(old.route)){
 Object.assign(state,old)
 if(!old.edition)state.queue.unshift(...shuffle(ids.slice(22)))
}}catch{}
function save(){try{localStorage.setItem(key,JSON.stringify(state))}catch{}}
const sky=$('#sky'),text=$('#title'),motion=matchMedia('(prefers-reduced-motion: reduce)')
let id=3,skyIndex=DATA.homeSky[3],tab=0,last=0,angle=0,pitch=0,spin=0,arrival=0,elapsed=0,eventId=-1,phase=0,demo=false,delay=13,draw,failed=false,impulse=0,drag=null,tipUntil=0
const dateText=d=>[pad(d.getDate()),pad(d.getMonth()+1),pad(d.getFullYear()%100)].join('/')
function nextDay(){
 if(state.pin>=0)return
 if(!state.queue.length){
   state.queue=shuffle(ids.slice());state.cycles++
   if(state.queue[0]===state.route)state.queue.push(state.queue.shift())
 }
 state.route=state.queue.shift();state.pick=-1
 change(state.route)
}
function checkDate(){
 const today=day(new Date())
 if(today!==state.date){state.date=today;if(state.pin<0)nextDay();else{syncSky();refresh()}save()}
}
function logbook(){
 const box=$('#log');box.replaceChildren()
 const group=(heading,obj,labels)=>{
   const h=document.createElement('h2');h.textContent=heading+' · '+Object.keys(obj).length+' / '+labels.length;box.append(h)
   for(const [key,date] of Object.entries(obj)){
     const el=document.createElement('button'),value=document.createElement('span')
     el.className='logrow';value.textContent=date
     el.disabled=obj===state.events&&!DATA.event[id].includes(+key)
     el.append(labels[key],value);el.onclick=()=>obj===state.visits?pick(+key):play(+key,true);box.append(el)
   }
 }
 group(L.visits,state.visits,L.names);group(L.phen,state.events,L.labels)
 const t=document.createElement('h2');t.textContent=L.cycles+' · '+(state.cycles+(!state.queue.length?1:0));box.append(t)
}
function setTab(n){
 tab=n;['atlas','events','log','skies'].forEach((name,i)=>{$('#'+name).hidden=i!==n;all('nav button')[i].setAttribute('aria-pressed',i===n)})
 $('#desc').textContent=[L.guide,locale==='es'?'Elige un fenómeno para simularlo. La bitácora solo registra los que aparecen por sí solos.':'Pick a phenomenon to simulate it. Only spontaneous sightings go in the logbook.',L.data,''][n]
 $('#details').hidden=$('#pairing').hidden=n!==0
 $('#desc').hidden=n===3
 if(n===2)logbook()
}
function intoView(){atlasDialog.close();if(innerWidth<=800&&$('.tile').getBoundingClientRect().top<0)$('.machine').scrollIntoView({block:'start'})}
function pick(i){state.pin=-1;state.pick=i;change(i);intoView()}
function syncSky(force=false){
 if(state.mixSkies&&(force||state.skyOwner!==id||state.skyDay!==state.date||state.rollSky<0)){
   state.rollSky=(skyIndex+1+Math.floor(Math.random()*(DATA.backs.length-1)))%DATA.backs.length
   state.skyOwner=id;state.skyDay=state.date
 }
 skyIndex=state.mixSkies?state.rollSky:state.skies[id]
}
function chooseSky(i){
 state.mixSkies=false;state.skies[id]=i;syncSky();save();refresh();intoView()
}
function skyURL(i){return 'url(data:image/png;base64,'+DATA.backs[i]+')'}
function refresh(){
 const card=DATA.cards[id],name=L.names[id],line=state.cycles%2?L.alt[id]:L.cap[id]
 $('#counter span').textContent=pad(id+1)+' / '+ids.length
 $('#counter').title=L.touch
 $('#name').textContent=$('#title strong').textContent=name
 $('#title strong').className=name.length>18?'wide':name.length>12?'long':''
 $('#title span').textContent=line
 $('#fact').textContent=state.cycles%2?L.cap[id]:L.alt[id]
 $('#source').href=card.ref;$('#source').hidden=!card.ref
 sky.setAttribute('aria-label',name+' · '+line)
 $('.viewport').style.backgroundImage='url(data:image/png;base64,'+DATA.thumbs[id]+'),'+skyURL(skyIndex)
 $('#currentSky').textContent=L.skies[skyIndex]+' ↗'
 $('#currentSky').title=L.backdrop
 $('#skyName').textContent=L.skies[skyIndex]+' · '+(state.mixSkies?L.randSky:name)
 $('#randomSky').setAttribute('aria-pressed',state.mixSkies)
 all('#skylist button').forEach((b,i)=>b.setAttribute('aria-pressed',skyIndex===i))
 const available=DATA.event[id]
 $('#effect').replaceChildren(new Option(L.events,'-1'),...available.map(i=>new Option(L.labels[i],i)))
 all('#events button').forEach((b,i)=>b.hidden=!available.includes(i))
 all('#looks button,#atlas button').forEach(b=>{
   const i=+b.dataset.index
   b.firstChild.style.backgroundImage=skyURL(i===id?skyIndex:state.skies[i])
 })
 $('#diam').replaceChildren()
 if(card.diam){
  const ratio=parseInt(card.diam.replaceAll(' ',''),10)/12742
  for(const size of [22*Math.min(1,ratio),22*Math.min(1,1/ratio)])if(size>=1){
   const disk=document.createElement('i');disk.style.width=disk.style.height=size+'px';$('#diam').append(disk)
  }
  $('#diam').append('ø '+card.diam+' · '+L.earth+' × '+ratio.toLocaleString(locale,{maximumFractionDigits:2}))
 }
 $('#pin span').textContent=state.pin>=0?L.unpin:L.pin
 $('#nd').title=state.pin>=0?L.unpin:L.next
 $('#resume').hidden=state.pin<0&&state.pick<0
 $('#destination').value=String(id)
 $('#nd span').textContent=state.pin>=0?L.unpin:L.next
 all('#looks button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.index===id))
 all('#atlas button').forEach((b,i)=>b.setAttribute('aria-pressed',i===id))
 if(tab===2)logbook()
 notice()
}
function notice(){
 if(performance.now()<tipUntil)return
 $('#stat').textContent=failed?L.lite:eventId>=0?L.labels[eventId].toUpperCase():'OMA · '+L.names[id].toUpperCase()
 all('#events button').forEach((b,i)=>b.setAttribute('aria-pressed',eventId===i))
}
function change(i){
 id=i;syncSky();angle=pitch=spin=elapsed=phase=0;arrival=motion.matches?2:0;eventId=-1;delay=13;tipUntil=0
 if(!state.visits[i])state.visits[i]=dateText(new Date())
 save();refresh()
}
function play(i,manual){
 if(!DATA.event[id].includes(i))return
 eventId=i;phase=0;demo=manual;arrival=5;tipUntil=0;notice()
 if(manual)intoView()
}
L.names.forEach((name,i)=>{
 const b=document.createElement('button'),img=new Image()
 b.dataset.index=i;img.alt='';img.src='data:image/png;base64,'+DATA.thumbs[i];b.append(img,name);b.onclick=()=>pick(i);$('#atlas').append(b)
})
L.labels.forEach((label,i)=>{
 const b=document.createElement('button')
 b.innerHTML='<svg viewBox="0 0 24 24"><path d="M7 4l13 8-13 8z"/></svg>'
 b.append(label);b.onclick=()=>play(i,true);$('#events').append(b)
})
all('nav button').forEach((b,i)=>b.onclick=()=>setTab(i))
L.skies.forEach((name,i)=>{
 const button=document.createElement('button'),img=new Image()
 img.alt='';img.src='data:image/png;base64,'+DATA.backs[i]
 button.append(img,name);button.onclick=()=>chooseSky(i);$('#skylist').append(button)
})
$('#currentSky').onclick=()=>{setTab(3);$('#randomSky').focus()}
$('#resetSky').onclick=()=>chooseSky(DATA.homeSky[id])
$('#randomSky').onclick=()=>{
 state.mixSkies=!state.mixSkies;syncSky(true);save();refresh()
}
$('#mixPair').onclick=()=>{
 state.mixSkies=true
 pick((id+1+Math.floor(Math.random()*(ids.length-1)))%ids.length)
}
$('#counter').onclick=openAtlas
$('#nd').onclick=()=>{if(state.pin>=0){$('#pin').click();return}nextDay();intoView()}
$('#resume').onclick=()=>{state.pin=state.pick=-1;change(state.route);intoView()}


$('#replay').onclick=()=>{change(id);arrival=0;intoView()}
$('#pin').onclick=()=>{if(state.pin>=0){state.pick=state.pin;state.pin=-1}else state.pin=id;save();refresh();intoView()}
sky.onpointerdown=e=>{if(!e.isPrimary)return;sky.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,at:performance.now(),dist:0};spin=0;impulse=1}
sky.onpointermove=e=>{
 if(!drag||!e.isPrimary)return
 const dx=e.clientX-drag.x,dy=e.clientY-drag.y,at=performance.now()
 angle-=dx*3.6/sky.clientWidth;pitch=Math.max(-1.32,Math.min(1.32,pitch+dy*3.6/sky.clientWidth))
 spin=Math.max(-4,Math.min(4,-dx*3600/sky.clientWidth/Math.max(12,at-drag.at)))
 drag={x:e.clientX,y:e.clientY,at,dist:drag.dist+Math.abs(dx)+Math.abs(dy)}
}
sky.onpointerup=e=>{if(drag&&drag.dist<4){angle=pitch=spin=0;impulse=1}drag=null}
sky.onpointercancel=sky.onlostpointercapture=()=>{drag=null}
const glyphs=['111101101101111','010110010010111','111001111100111','111001111001111','101101111001001','111100111001111','111100111101111','111001001001001','111101111101111','111101111001111','000010000010000','001001010100100','010101010000000']
function strip(){
 let d=new Date(),tm=pad(d.getHours())+':'+pad(d.getMinutes()),date=dateText(d)
 all('#strip canvas').forEach((c,i)=>{
  const str=[tm,'19°',date][i],button=c.parentElement
  button.title=[L.local,L.preview,L.calendar][i]+' · '+str;button.setAttribute('aria-label',button.title)
  button.onclick=()=>{tipUntil=performance.now()+2300;$('#stat').textContent=button.title}
  const ctx=c.getContext('2d');c.width=[210,150,240][i];c.height=100
  const u=[9,8,7][i];let offset=Math.round((c.width-(str.length*4-1)*u)/2)
  ctx.fillStyle=['#f6f7ff','#abc9ff','#cdd8fa'][i]
  for(const ch of str){
   const g=glyphs['0123456789:/°'.indexOf(ch)]
   for(let j=0;j<15;j++)if(g[j]==='1')ctx.fillRect(offset+j%3*u,Math.floor((100-u*5)/2)+Math.floor(j/3)*u,u,u)
   offset+=u*4
  }
 })
}
const rad=Math.PI/180
function light(d){
 const n=d.getTime()/86400000-10957.5,g=(357.528+.9856003*n)*rad,lam=(280.46+.9856474*n+1.915*Math.sin(g)+.02*Math.sin(g*2))*rad,eps=(23.439-.0000004*n)*rad
 return [Math.atan2(Math.cos(eps)*Math.sin(lam),Math.cos(lam))-(280.46061837+360.98564736629*n)%360*rad,Math.asin(Math.sin(eps)*Math.sin(lam)),(d.getTime()/1000-947182440)/2551442.88%1*2*Math.PI,d.getHours()<6||d.getHours()>18?1:0]
}
const clamp=x=>Math.min(1,Math.max(0,x))
let visible=true
new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;last=0}).observe(sky)
function frame(at){
 requestAnimationFrame(frame)
 if(document.hidden||!visible||atlasDialog.open||$('#guide').open||(!draw&&!failed)){last=0;return}
 if(last&&at-last<(drag||Math.abs(spin)>.2||arrival<5||eventId>=0?32:78))return
 const dt=last?Math.min(.12,(at-last)/1000):0;last=at
 if(tipUntil&&at>=tipUntil){tipUntil=0;notice()}
 checkDate()
 if(!motion.matches||eventId>=0)elapsed+=dt
 if(!drag){angle+=dt*(spin+(motion.matches?0:DATA.spin[id]));spin*=Math.pow(.18,dt)}
 impulse=Math.max(0,impulse-dt*1.38)
 if(eventId>=0){
  phase+=dt/8
  if(!demo&&phase>=.18&&!state.events[eventId]){state.events[eventId]=dateText(new Date());save();if(tab===2)logbook()}
  if(phase>=1){eventId=-1;delay=18+Math.random()*24;phase=0;notice()}
 }else if(!motion.matches&&!failed&&(delay-=dt)<=0){
  const x=Math.random(),allowed=DATA.event[id]
  const pool=allowed.filter(i=>(i===10||i===11)===(x>=.94))
  play(x<.48?allowed[0]:pool[Math.floor(Math.random()*pool.length)],false)
 }
 arrival=Math.min(5,arrival+dt)
 text.style.opacity=clamp((4.4-arrival)*1.6)
 $('#title strong').style.opacity=clamp((arrival-.45)*2)
 $('#title span').style.opacity=clamp((arrival-1.15)*2)
 const now=new Date(),lon=angle-(id===3?now.getTimezoneOffset()/4*rad:0),lat=Math.min(1.36,Math.max(-1.36,pitch+(id===3?16*rad:0)))
 if(draw)draw([id,DATA.r[id],lon,lat],[elapsed,arrival,eventId,phase],light(now),[0,3,0,impulse],skyIndex)
}
setTab(0);strip();setInterval(strip,10000)
checkDate();change(state.pin>=0?state.pin:state.pick>=0?state.pick:state.route)
requestAnimationFrame(frame)
createOrbit(sky).then(fn=>{draw=fn}).catch(err=>{console.warn(err);failed=true;sky.style.opacity=0;notice()})
sky.addEventListener('webglcontextlost',e=>{e.preventDefault();draw=null;failed=true;sky.style.opacity=0;notice()})
sky.addEventListener('webglcontextrestored',()=>location.reload())
