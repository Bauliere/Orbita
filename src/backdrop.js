// A static pixel landscape. The little dome watches the eastern ridge.
;(() => {
  const canvas = document.getElementById("peaks");
  if (!canvas) return;
  const ctx = canvas.getContext("2d", { alpha: false });
  let drawn = false;
  const paint = () => {
    const px = Math.max(2, Math.min(5, Math.round(innerHeight / 305)));
    const w = Math.ceil(innerWidth / px), h = Math.ceil(innerHeight / px);
    if (drawn && canvas.width === w && canvas.height === h) return;
    drawn = true;
    canvas.width = w;
    canvas.height = h;
    let seed = 61462;
    const rand = () => ((seed = (Math.imul(seed,1664525) + 1013904223) >>> 0) / 4294967296);
    const round = Math.round, abs = Math.abs, min = Math.min, max = Math.max;
    function rect(x, y, width, height, ink) {
      ctx.fillStyle = ink;
      ctx.fillRect(round(x),round(y),width,height);
    }
    const dot = (x,y,ink) => rect(x,y,1,1,ink);
    const sky = ctx.createLinearGradient(0,0,0,h);
    for (const [p,color] of [[0,"#090d24"],[0.45,"#161937"],[0.72,"#292455"],
                            [0.855,"#5a4284"],[0.92,"#aa73a3"],[1,"#78568e"]]) {
      sky.addColorStop(p,color);
    }
    rect(0,0,w,h,sky);
    const flare = ctx.createRadialGradient(0.16*w,0.91*h,0,0.16*w,0.91*h,h*0.54);
    flare.addColorStop(0,"#fc939846");
    flare.addColorStop(1,"#ad85fb00");
    rect(0,0,w,h,flare);

    // A few bright points and a fine field of fainter, cooler stars.
    const compact = innerWidth < 790;
    for (let i = 0; i < w*h/289; i++) {
      const x = round(rand()*w), y = round(rand()*h*0.89);
      const magnitude = rand(), warm = rand()<0.18;
      const edge = min(x,w-x) < w*0.125 || y < h*0.15;
      ctx.globalAlpha = (edge ? 1 : compact ? 0.42 : 0.50)*(0.21+0.68*magnitude);
      if (magnitude > 0.974 && edge) {
        rect(x-1,y,3,1,"#9594e4");
        rect(x,y-1,1,3,"#9594e4");
        if (magnitude>0.992) {
          dot(x,y-2,"#55538b");
          dot(x,y+2,"#55538b");
        }
      }
      dot(x,y,warm?"#ffdca9":"#cdd9ff");
    }
    for (const [sx,sy,span,slope] of [[0.012,0.48,0.057,0.56],[0.865,0.116,0.12,0.43],[0.785,0.69,0.06,0.4]]) {
      if (compact && sy>0.6) continue;
      const length = min(53,round(w*span));
      for (let i=0; i<length; i++) {
        ctx.globalAlpha = (1-i/length)**2 * (compact ? 0.45 : 0.8);
        dot(w*sx+i,h*sy-i*slope,i===0?"#fff2e8":"#c3b3ff");
      }
    }
    ctx.globalAlpha = 1;
    // Interpolated mountain silhouettes. Ridge shadows are cast toward the
    // right, leaving the warm facets on the side facing the horizon glow.
    const terrain = (span,amplitude) => {
      const knots = Array.from({length:Math.ceil(w/span)+2},()=>rand()*amplitude);
      return x => {
        const b = x/span, i = Math.floor(b), f = b-i;
        return knots[i]*(1-f)+knots[i+1]*f;
      };
    };
    const floor = (y,area,ink) => {
      for (let x=0; x<w; x++) rect(x,y[x],1,area,ink);
    };
    for (const [layer,base,far,near,slope,rim] of [
      [0,0.917,"#604784","#82619e","#9e78ae","#d099b5"],
      [1,0.952,"#3a3566","#4e427c","#74619e","#a486bd"],
      [2,0.978,"#222348","#313059","#50477f","#7464a3"]
    ]) {
      const main = terrain(h*(0.147+layer*0.037),h*0.060);
      const small = terrain(9+layer*3,h*0.019);
      const rock = terrain(2.4,h*0.006);
      const y = Array.from({length:w},(_,x) => round(h*base-main(x)-small(x)-rock(x)));
      floor(y,h,far);
      let shade = h;
      for (let x=0; x<w; x++) {
        const local = (y[max(0,x-5)]-y[min(w-1,x+5)])*0.1;
        shade = min(shade+0.31,y[x]);
        const gap = y[x]-shade;
        const count = round(2+max(-2,local*12)+rand()*3-gap*2);
        if (count>0) rect(x,y[x],1,count,near);
        if (count>2) rect(x,y[x],1,round(count*0.55),slope);
        if (gap<0.65 && (local>0.14 || rand()>0.77)) dot(x,y[x],rim);
        if (count>5 && rand()>0.48) dot(x,y[x]+count+1,near);
      }
    }
    const dome = w - round(max(16,min(w*0.122,max(19,(w-1126/px)/4))));
    const level = round(h*0.915);
    const rubble = terrain(4,2.4);
    const ridge = Array.from({length:w},(_,x)=>{
      const rise = max(0,abs(x-dome)-17);
      const ground = 0.992*h - 0.057*h*max(0,1-x/(0.22*w));
      return round(min(ground,level+rise*0.43)-rubble(x));
    });
    floor(ridge,h,"#13162f");
    for (let x=0;x<w;x++) {
      rect(x,ridge[x],1,round(2+rand()*2),"#2f2e58");
      if (rand()<0.85) dot(x,ridge[x],"#65568a");
      if (rand()<0.22) dot(x,ridge[x]+4,"#3d355e");
    }
    function pit(x,y,rx,ry) {
      for (let u=-rx;u<=rx;u++) {
        const v = round(Math.sqrt(1-u*u/(rx*rx))*ry);
        rect(x+u,y-v,1,2*v+1,"#080d24");
        dot(x+u,y-v,"#413760");
        if (u>=-rx*0.5) dot(x+u,y+v,"#62507f");
        if (u>0 && v>1) dot(x+u,y+v-1,"#312954");
      }
    }
    if (w>125 && h>175) {
      pit(13,h-6,9,2);
      pit(w-18,h-9,13,3);
      pit(w-36,h-4,4,1);
    }
    // Open dome, telescope, access stair, amber windows and a beacon.
    const monument = [
      "         kk               ",
      "        krrk              ",
      "       krrrsk             ",
      "        ksisk             ",
      "         ksisklllll       ",
      "          ksikkrrrksl     ",
      "          llkikssskssl    ",
      "         lrrrkisssksssl   ",
      "        lrrrsskkssskssk   ",
      "        lrrrssskssskssk   ",
      "        lrrsssskksskskk   ",
      "       lrrrrrrrsksssskkk  ",
      "       kkkkkkkkkkkkkkkkk  ",
      "        rsrsssskkkkkskk   ",
      "     lrllrrsssyyksssykk   ",
      "   lrrrsssrsssyyksssykk   ",
      "   rskkkssrsssskkssskkk   ",
      "  lssykyssrskkkkyksskkkl  ",
      "  ksskssssrskkkksksskkkk  ",
      " lrrsskkssrskkkksksssskkk ",
      "kkkkkkkkkkkkkkkkkkkkkkkkkk"
    ];
    const inks = {k:"#11142e",r:"#9483b7",s:"#453d71",i:"#6f649c",l:"#e1c6e9",y:"#ffd39c"};
    const base = level - monument.length;
    for (let y=0;y<monument.length;y++) {
      for(let x=0;x<monument[y].length;x++) {
        const ink = inks[monument[y][x]];
        if(ink) dot(dome-13+x,base+y,ink);
      }
    }
    rect(dome+13,base+7,1,14,inks.k);
    dot(dome+13,base+6,"#fa7d8f");
    rect(dome-12,level,26,1,inks.k);
    // Keep the foreground text readable, including when it scrolls over the hills.
    const shade = ctx.createLinearGradient(0,0,w,0);
    const edge = compact ? 0.32 : 0.04;
    const fade = compact ? 0.66 : 0.62;
    for (const [x,f] of [[0,edge],[0.13,fade],[0.8,fade],[1,edge]])
      shade.addColorStop(x,"rgba(5,8,28,"+f+")");
    rect(0,0,w,h,shade);
  };
  paint();
  window.addEventListener("resize",paint);
})();
