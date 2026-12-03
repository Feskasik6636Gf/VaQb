// IYA2D «tube» — персонажи как у конкурента: чёрный глянцевый шар-голова с большими белыми глазами,
// трубчатые руки и ноги, кисти-шары (без пальцев), одежда-капсула. Включается: project.style='tube' или actor.style='tube'.
const OL='#0d0a12';let UID=0;const uid=p=>p+(++UID);
const fx=v=>v.toFixed(1);
function tube(d,w,col,colL,colS){ // трубка: контур + заливка + блик слева + тень справа
 const sk=(c,wd,op=1,dx=0)=>`<path d="${d}" stroke="${c}" stroke-width="${wd}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="${op}"${dx?` transform="translate(${dx},0)"`:''}/>`;
 return sk(OL,w+5)+sk(col,w)+sk(colS,w*.34,.55,w*.28)+sk(colL,w*.26,.7,-w*.2);}
function ball(x,y,r,col='#17141d'){return `<circle cx="${fx(x)}" cy="${fx(y)}" r="${fx(r+2)}" fill="${OL}"/><circle cx="${fx(x)}" cy="${fx(y)}" r="${fx(r)}" fill="${col}"/><path d="M${fx(x-r*.62)},${fx(y-r*.1)} A${fx(r*.66)},${fx(r*.66)} 0 0 1 ${fx(x-r*.05)},${fx(y-r*.66)}" stroke="#fff" stroke-width="${fx(Math.max(1.6,r*.14))}" fill="none" stroke-linecap="round" opacity=".6"/>`;}
function face(x,y,s,h){
 const mood=({laugh:'joy',cry:'sad',fear:'shock',disgust:'tired',evil:'angry',worry:'sad',wow:'shock',sleepy:'tired',wink:'smug'})[h.mood]||h.mood||'calm';
 const talk=h.talk||0,bl=h.blink?1:0,lk=(h.look||0)*1.4*s;
 const ex=27*s,ey=y-6*s,er=(mood==='shock'?19:mood==='tired'?15:17)*s,pr=(mood==='shock'?5.5:8.5)*s;
 let o='';
 for(const sx of [-1,1]){const cx=x+sx*ex;
  if(bl||mood==='tired'&&!talk){o+=`<path d="M${fx(cx-er)},${fx(ey)} Q${fx(cx)},${fx(ey+er*.5)} ${fx(cx+er)},${fx(ey)}" stroke="#f4f4f4" stroke-width="${fx(3.2*s)}" fill="none" stroke-linecap="round"/>`;continue;}
  const sq=mood==='joy'?.8:mood==='smug'||mood==='angry'?.88:1;
  o+=`<ellipse cx="${fx(cx)}" cy="${fx(ey)}" rx="${fx(er)}" ry="${fx(er*sq)}" fill="#fff" stroke="${OL}" stroke-width="${fx(1.6*s)}"/>`;
  const px=cx+Math.max(-er*.4,Math.min(er*.4,lk))+(mood==='sad'?0:0),py=ey+(mood==='sad'?er*.12:mood==='tired'?er*.2:0);
  o+=`<circle cx="${fx(px)}" cy="${fx(py)}" r="${fx(pr)}" fill="#0a0810"/><circle cx="${fx(px-pr*.35)}" cy="${fx(py-pr*.4)}" r="${fx(pr*.32)}" fill="#fff"/>`;
  if(mood==='angry'||mood==='smug'||mood==='tired')o+=`<path d="M${fx(cx-er*1.1)},${fx(ey-er*(mood==='angry'?(sx>0?.2:1.05):.55))} L${fx(cx+er*1.1)},${fx(ey-er*(mood==='angry'?(sx>0?1.05:.2):.55))}" stroke="#0a0810" stroke-width="${fx(3.4*s)}" stroke-linecap="round" opacity=".0"/>`;
  const by=ey-er*1.45-(h.browBop||0)*s,bt=mood==='angry'?(sx>0?3:-3):mood==='sad'?(sx>0?-6:6):mood==='shock'?-4:0;
  o+=`<path d="M${fx(cx-er*.8)},${fx(by+bt*s*.5*sx*(mood==='angry'?-1:mood==='sad'?-1:0))} Q${fx(cx)},${fx(by-3*s)} ${fx(cx+er*.8)},${fx(by-bt*s*.5*sx*(mood==='angry'?-1:mood==='sad'?-1:0))}" stroke="#f1eef4" stroke-width="${fx(3*s)}" fill="none" stroke-linecap="round" opacity=".85"/>`;}
 for(const sx of [-1,1])o+=`<ellipse cx="${fx(x+sx*47*s)}" cy="${fx(y+17*s)}" rx="${fx(11*s)}" ry="${fx(7.5*s)}" fill="#e8607e" opacity="${mood==='shy'||mood==='love'?.95:.75}"/>`;
 const my=y+27*s;
 if(talk>.15||mood==='shock'||mood==='joy'){const ow=(mood==='shock'?9:12+talk*6)*s,oh=(mood==='shock'?13:5+talk*11+(mood==='joy'?5:0))*s;
  o+=`<path d="M${fx(x-ow)},${fx(my-2*s)} Q${fx(x)},${fx(my+oh*1.6)} ${fx(x+ow)},${fx(my-2*s)} Z" fill="#7a1230" stroke="#f4f4f4" stroke-width="${fx(2.2*s)}" stroke-linejoin="round"/><ellipse cx="${fx(x)}" cy="${fx(my+oh*.75)}" rx="${fx(ow*.5)}" ry="${fx(oh*.3)}" fill="#e8607e"/>`;}
 else if(mood==='sad'||mood==='shy'&&0)o+=`<path d="M${fx(x-12*s)},${fx(my+6*s)} Q${fx(x)},${fx(my-4*s)} ${fx(x+12*s)},${fx(my+6*s)}" stroke="#f4f4f4" stroke-width="${fx(3.2*s)}" fill="none" stroke-linecap="round"/>`;
 else if(mood==='angry')o+=`<path d="M${fx(x-14*s)},${fx(my+4*s)} L${fx(x+14*s)},${fx(my+4*s)}" stroke="#f4f4f4" stroke-width="${fx(3.2*s)}" stroke-linecap="round"/>`;
 else o+=`<path d="M${fx(x-15*s)},${fx(my-1*s)} Q${fx(x)},${fx(my+(mood==='smug'?10:13)*s)} ${fx(x+15*s)},${fx(my-(mood==='smug'?4:1)*s)}" stroke="#f4f4f4" stroke-width="${fx(3.2*s)}" fill="none" stroke-linecap="round"/>`;
 if(h.mood==='cry'||mood==='sad'&&h.mood==='cry')for(const sx of [-1,1])o+=`<path d="M${fx(x+sx*ex)},${fx(ey+er)} q${fx(sx*3*s)},${fx(24*s)} 0,${fx(40*s)}" stroke="#bfe6ff" stroke-width="${fx(5*s)}" fill="none" stroke-linecap="round" opacity=".85"/>`;
 return o;}
function head(x,y,s,h,back,rim){
 const r=72*s,g=uid('tg');let o=`<defs><radialGradient id="${g}" cx=".36" cy=".3" r=".85"><stop offset="0" stop-color="#3a3548"/><stop offset=".5" stop-color="#17141f"/><stop offset="1" stop-color="#0a0810"/></radialGradient></defs>`;
 if(h.hairBack)o+=h.hairBack(x,y,s);
 o+=`<circle cx="${fx(x)}" cy="${fx(y)}" r="${fx(r+2.5*s)}" fill="${OL}"/><circle cx="${fx(x)}" cy="${fx(y)}" r="${fx(r)}" fill="url(#${g})"/>`;
 // контровой свет по краю + глянцевые блики
 o+=`<path d="M${fx(x+r*.5)},${fx(y-r*.82)} A${fx(r*.97)},${fx(r*.97)} 0 0 1 ${fx(x+r*.92)},${fx(y+r*.3)}" stroke="${rim||'#ffb27a'}" stroke-width="${fx(5*s)}" fill="none" stroke-linecap="round" opacity=".55"/>`;
 o+=`<path d="M${fx(x-r*.72)},${fx(y-r*.32)} A${fx(r*.8)},${fx(r*.8)} 0 0 1 ${fx(x-r*.22)},${fx(y-r*.82)}" stroke="#fff" stroke-width="${fx(7*s)}" fill="none" stroke-linecap="round" opacity=".5"/><circle cx="${fx(x-r*.8)}" cy="${fx(y+r*.05)}" r="${fx(3*s)}" fill="#fff" opacity=".55"/>`;
 if(!back)o+=face(x,y,s,h);
 if(h.hair)o+=h.hair(x,y,s);if(h.acc)o+=h.acc(x,y,s);if(h.hat)o+=h.hat(x,y,s);
 return o;}
function body(o){
 const s=o.s??1,X=o.x,G=o.y,c=o.c,h=o.h||{};let out='';const blur=uid('tb');
 const sit=o.sit,hipY=sit==='floor'?G-30*s:sit==='chair'?G-120*s*(o.legL??1)*.62:G-120*s*(o.legL??1);
 const sh=hipY-112*s*(o.torsoL??1),wf=o.wide??1,tw=(o.baggy?44:38)*wf*(o.fsh??1)*(o.fig==='girl'?.9:o.fig==='chubby'?1.25:o.fig==='muscle'?1.3:1)*s;
 const LW=(o.fig==='chubby'?36:o.fig==='girl'?27:30)*(o.limb??1)*s,AWD=LW*.92,L=o.legs??[0,0],lift=o.lift??[0,0];
 out+=`<defs><filter id="${blur}"><feGaussianBlur stdDeviation="${5*s}"/></filter></defs><ellipse cx="${X}" cy="${G+2*s}" rx="${70*s}" ry="${10*s}" fill="#1a0e18" opacity=".45" filter="url(#${blur})"/>`;
 const PL=c.pantsL,PS=c.pantsS??c.pants;
 // ноги
 for(const sx of [-1,1]){const i=sx<0?0:1,hx=X+sx*tw*.5,fx_=X+sx*(tw*.62)+(L[i]||0)*s*.7,fy=G-12*s-(lift[i]||0)*s;
  const kx=sit==='chair'?hx+sx*4*s+22*s:(hx+fx_)/2,ky=sit==='chair'?hipY+8*s:(hipY+fy)/2;
  const d=sit==='chair'?`M${fx(hx)},${fx(hipY)} L${fx(hx+60*s)},${fx(hipY+6*s)} L${fx(hx+62*s)},${fx(G-16*s)}`:sit==='floor'?`M${fx(hx)},${fx(hipY)} L${fx(hx+sx*70*s)},${fx(G-14*s)}`:`M${fx(hx)},${fx(hipY)} L${fx(fx_)},${fx(fy)}`;
  out+=tube(d,LW,c.pants,PL,PS);
  const sx2=sit==='chair'?hx+62*s:sit==='floor'?hx+sx*70*s:fx_,sy2=sit==='chair'?G-16*s:sit==='floor'?G-14*s:fy;
  out+=`<path d="M${fx(sx2-LW*.78)},${fx(sy2+4*s)} Q${fx(sx2-LW*.78)},${fx(sy2-LW*.7)} ${fx(sx2)},${fx(sy2-LW*.68)} Q${fx(sx2+LW*.8+7*s*(sx2>X?1:-1))},${fx(sy2-LW*.62)} ${fx(sx2+LW*.9)},${fx(sy2+4*s)} Z" fill="${c.shoe}" stroke="${OL}" stroke-width="${fx(2.4*s)}" stroke-linejoin="round"/><path d="M${fx(sx2-LW*.8)},${fx(sy2+4*s)} L${fx(sx2+LW*.95)},${fx(sy2+4*s)}" stroke="${c.sole||'#f2f0ec'}" stroke-width="${fx(4*s)}" stroke-linecap="round"/>`;}
 // рука: функция
 const A=o.arms??[[0,0],[0,0]];
 const arm=sx=>{const a=A[sx<0?0:1]||[0,0,0,0,0];const x0=X+sx*(tw-6*s),y0=sh+22*s;
  let ex=x0+sx*(16+a[0])*s,ey=y0+(54+a[1])*s,hx=x0+sx*(10+a[2])*s,hy=y0+(104+a[3])*s;
  const reach=150*(o.torsoL??1)*s,dx=hx-x0,dy=hy-y0,dl=Math.hypot(dx,dy);if(dl>reach){hx=x0+dx*reach/dl;hy=y0+dy*reach/dl;}
  return tube(`M${fx(x0)},${fx(y0)} Q${fx(ex)},${fx(ey)} ${fx(hx)},${fx(hy)}`,AWD,c.top,c.topL,c.topS)+(o.prop&&o.prop.side===sx?o.prop.svg(hx,hy+8*s,s):'')+ball(hx,hy+4*s,AWD*.62);};
 const backArm=o.back?'':arm(-1);
 out+=backArm;
 // торс-капсула
 const tg=uid('tt'),R=tw,top=sh,bot=hipY+14*s;
 out+=`<defs><linearGradient id="${tg}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${c.topL}"/><stop offset=".45" stop-color="${c.top}"/><stop offset="1" stop-color="${c.topS}"/></linearGradient></defs>`;
 out+=`<path d="M${fx(X-R)},${fx(top+R*.5)} Q${fx(X-R)},${fx(top)} ${fx(X-R*.45)},${fx(top)} L${fx(X+R*.45)},${fx(top)} Q${fx(X+R)},${fx(top)} ${fx(X+R)},${fx(top+R*.5)} L${fx(X+R*1.04)},${fx(bot-14*s)} Q${fx(X+R*1.04)},${fx(bot)} ${fx(X+R*.7)},${fx(bot)} L${fx(X-R*.7)},${fx(bot)} Q${fx(X-R*1.04)},${fx(bot)} ${fx(X-R*1.04)},${fx(bot-14*s)} Z" fill="url(#${tg})" stroke="${OL}" stroke-width="${fx(3*s)}" stroke-linejoin="round"/>`;
 out+=`<path d="M${fx(X-R*.7)},${fx(top+8*s)} Q${fx(X-R*.8)},${fx(top+60*s)} ${fx(X-R*.72)},${fx(bot-8*s)}" stroke="#fff" stroke-width="${fx(5*s)}" fill="none" stroke-linecap="round" opacity=".18"/>`;
 if(o.backpack)out+=`<path d="M${fx(X-R*.6)},${fx(top+2*s)} L${fx(X-R*.45)},${fx(bot-20*s)} M${fx(X+R*.6)},${fx(top+2*s)} L${fx(X+R*.45)},${fx(bot-20*s)}" stroke="${o.backpack}" stroke-width="${fx(7*s)}" stroke-linecap="round"/>`;
 out+=o.back?arm(-1):'';out+=arm(1);
 // голова
 const hs=(o.headS??1)*1.22,TILT={smug:4,sad:-5,shy:-7,love:6,tired:5,cry:-6,worry:-4,evil:3,wink:6,laugh:-3,sleepy:9,fear:-2,joy:2};
 const tl=(o.headTilt??TILT[h.mood]??0)+(o.headBob??0),hxx=X+(o.lean??0)*s,hyy=sh-58*s*hs+(o.stoop??0)*s;
 out+=`<g transform="rotate(${tl.toFixed(2)} ${fx(hxx)} ${fx(hyy+60*s*hs)})">`+head(hxx,hyy,s*hs,h,o.back,o.rim)+`</g>`;
 return out;}
module.exports={body,head};
