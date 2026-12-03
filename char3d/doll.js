// «Бумажная кукла»: большая голова-яйцо, маленькое лицо снизу, слоистые волосы, толстый контур, минимум деталей.
const INK='#1b2347',SW=6;
const sh=(c,k)=>{const n=parseInt(c.slice(1),16);const f=v=>Math.max(0,Math.min(255,Math.round(v*k)));return '#'+[(n>>16)&255,(n>>8)&255,n&255].map(f).map(v=>v.toString(16).padStart(2,'0')).join('')};
const P=(d,fill,extra='')=>`<path d="${d}" fill="${fill}" stroke="${INK}" stroke-width="${SW}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
const L=(d,c=INK,w=4,o=1)=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity="${o}"/>`;
const skinOf='#f6efe3';
function face(o){const m=o.mood||'calm',ey=200;let s='';
 for(const sx of [-1,1]){const x=200+sx*38;
  if(m==='calm'||m==='joy'||m==='smug'){s+=L(`M${x-14},${ey} Q${x},${ey+(m==='joy'?-14:12)} ${x+14},${ey}`,INK,5);if(o.lash)s+=L(`M${x+sx*14},${ey} l${sx*9},-6`,INK,4);}
  else{s+=`<ellipse cx="${x}" cy="${ey}" rx="${m==='shock'?15:12}" ry="${m==='shock'?19:15}" fill="#fff" stroke="${INK}" stroke-width="4"/><circle cx="${x}" cy="${ey+2}" r="${m==='shock'?5:8}" fill="${o.iris||'#5a3a52'}"/><circle cx="${x-3}" cy="${ey-3}" r="3" fill="#fff"/>`;if(o.lash)s+=L(`M${x+sx*12},${ey-8} l${sx*10},-8`,INK,4);}
  const by=ey-32-(m==='shock'?8:0),tilt=m==='sad'?-sx*8:m==='angry'?sx*8:m==='smug'?sx*3:0;
  s+=L(`M${x-14},${by+tilt} Q${x},${by-5} ${x+14},${by-tilt}`,INK,5);
  s+=`<g stroke="#e9806e" stroke-width="3.5" stroke-linecap="round" opacity=".8"><path d="M${x+sx*20-4},${ey+30} l-4,9"/><path d="M${x+sx*20+4},${ey+30} l-4,9"/><path d="M${x+sx*20+12},${ey+30} l-4,9"/></g>`;}
 if(m==='joy'||m==='shock')s+=`<path d="M184,236 Q200,${m==='shock'?270:262} 216,236 Z" fill="#c4263e" stroke="${INK}" stroke-width="4" stroke-linejoin="round"/>`;
 else if(m==='sad')s+=L('M188,244 Q200,234 212,244',INK,5);
 else if(m==='smug')s+=L('M186,238 Q202,252 218,232',INK,5);
 else s+=L('M188,238 Q200,248 212,238',INK,5);
 if(o.sweat)s+=`<path d="M300,150 q10,18 0,28 q-10,-10 0,-28z" fill="#bfe6ff" stroke="${INK}" stroke-width="3"/>`;
 return s;}
const HAIRS={
 messy:(c)=>({back:P('M95,150 Q90,40 200,38 Q312,40 305,150 Q300,100 200,96 Q100,100 95,150Z',sh(c,.8)),
  front:P('M98,160 Q92,60 200,52 Q310,60 302,160 L284,118 L262,146 L240,106 L214,142 L190,104 L168,142 L140,112 L124,150 L112,128Z',c)+L('M150,80 Q170,70 190,82 M230,74 Q250,72 268,92',sh(c,1.35),5,.9)+L('M170,110 l8,22 M236,112 l-6,22',sh(c,.7),4)}),
 bun:(c)=>({back:P('M92,170 Q80,60 200,44 Q320,60 308,170 L300,330 Q280,340 270,300 L262,160 L138,160 L130,300 Q118,340 100,330Z',sh(c,.8))+P('M232,30 a32,30 0 1,1 .1,0Z',c),
  front:P('M96,166 Q92,64 200,56 Q308,64 304,166 Q290,112 250,120 Q226,96 200,126 Q174,96 150,120 Q110,112 96,166Z',c)+L('M140,86 Q170,66 206,76 M240,80 Q262,84 278,100',sh(c,1.4),5,.9)}),
 bob:(c)=>({back:P('M92,170 Q84,56 200,44 Q316,56 308,170 L312,250 Q300,276 270,262 L262,160 L138,160 L130,262 Q100,276 88,250Z',sh(c,.8)),
  front:P('M94,168 Q92,62 200,54 Q308,62 306,168 Q280,110 236,128 Q200,92 164,128 Q120,110 94,168Z',c)+L('M138,86 Q170,66 206,78',sh(c,1.4),5,.9)}),
 bald:(c)=>({back:'',front:P('M104,118 Q110,70 200,64 Q290,70 296,118 Q250,92 200,96 Q150,92 104,118Z',c)}),
 beanie:(c,hc)=>({back:P('M100,150 Q94,60 200,48 Q306,60 300,150Z',sh(hc,.8)),
  front:P('M100,168 L112,146 L128,170 L150,138 L170,160 L230,160 L252,136 L272,168 L290,144 L300,168 Q306,70 200,54 Q94,70 100,168Z',hc)+P('M92,128 Q92,34 200,30 Q308,34 308,128Z',c)+P('M88,134 Q88,104 96,100 L304,100 Q312,104 312,134Z',sh(c,.9))+`<g stroke="${sh(c,.6)}" stroke-width="3" opacity=".8">`+[0,1,2,3,4,5,6,7].map(i=>`<path d="M${112+i*25},104 v28"/>`).join('')+`</g>`})
};
function doll(o){
 const sk=o.skin||skinOf,top=o.top||'#e3a82e',pant=o.pants||'#46546e',shoe=o.shoe||'#f4f1ec',hc=o.hair||'#4a3340';
 const mood=o.mood||'calm';let s='';
 const hs=(HAIRS[o.hairStyle||'messy'])(o.hairStyle==='beanie'?o.beanie:hc,hc);
 // ноги
 for(const sx of [-1,1]){const x=200+sx*34;
  s+=P(`M${x-24},520 L${x-20},792 L${x+20},792 L${x+24},520Z`,pant)+`<path d="M${x+sx*6},530 L${x+sx*6+(sx>0?12:-12)},790 L${x+(sx>0?20:-20)},790 L${x+(sx>0?24:-24)},530Z" fill="${sh(pant,.78)}" opacity=".7"/>`;
  s+=P(`M${x-24},786 Q${x-28},826 ${x+sx*8},830 Q${x+sx*54},832 ${x+sx*60},812 Q${x+sx*50},796 ${x+24},786Z`,shoe)+`<path d="M${x-22},818 Q${x+sx*20},826 ${x+sx*56},818" stroke="${INK}" stroke-width="4" fill="none"/>`;}
 // руки сзади/торс
 const arm=(sx,lift)=>{const sxp=200+sx*98,syp=330;const ang=lift?(-150*sx):(sx*14);const g=`<g transform="rotate(${lift?(sx>0?-170:170):sx*12},${sxp},${syp})">`;
  return g+P(`M${sxp-27},${syp} Q${sxp-30},${syp+130} ${sxp-20},${syp+190} L${sxp+20},${syp+190} Q${sxp+30},${syp+130} ${sxp+27},${syp} Q${sxp},${syp-30} ${sxp-27},${syp}Z`,top)+`<path d="M${sxp+10},${syp+10} Q${sxp+22},${syp+130} ${sxp+16},${syp+186} L${sxp+20},${syp+190} Q${sxp+30},${syp+130} ${sxp+27},${syp}Z" fill="${sh(top,.8)}" opacity=".75"/>`+L(`M${sxp-20},${syp+176} h40`,sh(top,.6),4)+P(`M${sxp-20},${syp+190} q0,34 20,34 q20,0 20,-34Z`,sk)+`</g>`;};
 s+=arm(-1,0);if(o.wave)s+=''; 
 // торс (толстовка/топ)
 const w=o.top2==='offshoulder'?160:176;
 s+=P(`M${200-w/2},330 Q${200-w/2-6},430 ${200-w/2+8},530 Q200,548 ${200+w/2-8},530 Q${200+w/2+6},430 ${200+w/2},330 Q200,300 ${200-w/2},330Z`,top);
 s+=`<path d="M${200+10},320 Q${200+w/2+4},430 ${200+w/2-8},528 Q${200+30},540 ${200+20},530Z" fill="${sh(top,.8)}" opacity=".75"/>`;
 s+=L(`M${200-w/2+22},350 Q${200-w/2+14},430 ${200-w/2+26},510`,sh(top,1.3),6,.8);
 if(o.top2!=='offshoulder'){s+=P('M150,455 h100 q10,0 10,10 v40 q0,8 -8,8 h-104 q-8,0 -8,-8 v-40 q0,-10 10,-10Z',sh(top,1.12));s+=`<path d="M184,332 v70 M216,332 v70" stroke="#f6efe3" stroke-width="5" stroke-linecap="round"/>`;s+=P('M156,322 Q200,372 244,322 Q244,308 200,306 Q156,308 156,322Z',sh(top,.85));}
 else s+=P('M150,322 Q200,350 250,322 Q250,300 200,300 Q150,300 150,322Z',sk);
 s+=arm(1,o.wave);
 // шея + голова
 s+=P('M184,262 h32 v50 q-16,10 -32,0Z',sk)+`<path d="M184,296 q16,10 32,0 v-10 q-16,12 -32,0Z" fill="#000" opacity=".1"/>`;
 s+=hs.back;
 s+=P('M200,50 C300,50 308,150 296,206 C284,260 244,278 200,278 C156,278 116,260 104,206 C92,150 100,50 200,50Z',sk);
 s+=`<path d="M262,70 C300,110 304,190 280,240 C268,262 248,274 232,276 C282,240 290,140 262,70Z" fill="#d9c9b0" opacity=".55"/>`;
 s+=`<path d="M126,100 Q112,150 120,196" stroke="#fff" stroke-width="8" stroke-linecap="round" fill="none" opacity=".6"/>`;
 s+=face({...o,mood});
 s+=hs.front;
 if(o.glasses)s+=`<g fill="rgba(255,255,255,.25)" stroke="${INK}" stroke-width="5"><circle cx="162" cy="200" r="28"/><circle cx="238" cy="200" r="28"/></g>`+L('M190,198 h20 M134,196 l-14,-6 M266,196 l14,-6',INK,5);
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -30 400 890" width="400" height="890">${s}</svg>`;}
module.exports={doll};
