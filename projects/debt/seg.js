// B1: разбиение words.json на шоты-фразы
module.exports=function seg(words){
 const end=w=>!/^(Ms|Mr|Mrs|Dr)\.$/.test(w.word)&&/[.!?…]["”]?$/.test(w.word);
 // 1) атомарные фразы: пауза>=0.25 или конец предложения
 let ph=[],cur=[];
 words.forEach((w,i)=>{cur.push(i);const nx=words[i+1];const gap=nx?nx.start-w.end:9;if(!nx||gap>=0.25||end(w)){ph.push(cur);cur=[]}});
 const T0=p=>words[p[0]].start,T1=p=>words[p[p.length-1]].end,L=p=>T1(p)-T0(p);
 // 2) разбить длинные > 4.6 по самой большой паузе/запятой
 const split=p=>{if(L(p)<=4.6||p.length<6)return[p];let best=-1,bs=-1;for(let k=2;k<p.length-2;k++){const a=words[p[k-1]],b=words[p[k]];const s=(b.start-a.end)+(/,$/.test(a.word)?.5:0)-Math.abs(k-p.length/2)*.01;if(s>bs){bs=s;best=k}}return[...split(p.slice(0,best)),...split(p.slice(best))]};
 ph=ph.flatMap(split);
 // 3) склеить короткие < 1.5 с с соседом (если вместе <= 5.0)
 let out=[];
 for(const p of ph){const last=out[out.length-1];if(last&&(L(last)<1.5||L(p)<1.2)&&(T1(p)-T0(last))<=4.8&&!(end(words[last[last.length-1]])&&L(last)>=1.1&&L(p)>=1.1)){out[out.length-1]=last.concat(p)}else out.push(p)}
 return out.map(p=>({w:p[0],i0:p[0],i1:p[p.length-1],t0:T0(p),t1:T1(p),text:p.map(i=>words[i].word).join(' ')}));
};
