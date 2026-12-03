// IYA2D plan — автораскладка ролика «как у конкурента» по озвучке.
// node plan.js <words.json> <plan.json> > project.js
// plan.json: {"title":"..","cast":[{"id":"hero","char":"тема"},{"id":"g","char":"ая"}],"locations":["hallway","kitchen",...],"hero":"hero","style":"tube","music":[[60,90,"tense"]]}
// Правила (из разбора ролика конкурента): шот ≈3.2 с по смысловым фразам; ритм «общий → средний → крупный → через плечо»;
// камера движется в каждом шоте; смена локации каждые ~7 шотов и не повторяется 3 мин; эмоции по словам; числа → счётчик;
// начало и конец на одной локации (закольцовка); плашка подписки в конце.
const fs=require('fs');const [,,wf,pf]=process.argv;
const W=JSON.parse(fs.readFileSync(wf,'utf8')),words=W.words||W,P=JSON.parse(fs.readFileSync(pf,'utf8'));
const cast=P.cast,hero=P.hero||cast[0].id,locs=P.locations;
const MOOD=[[/страш|испуг|ужас|вздрогн/i,'shock'],[/плак|слёз|слез|грустн|печал|умер/i,'sad'],[/люб|нрав|влюб|сердц|поцел/i,'love'],[/смех|смея|рассмея|весел|ура/i,'joy'],[/зл|ярост|крич|ссор/i,'angry'],[/стесн|смущ|покрасн/i,'shy'],[/ух?мыл|хитр|подмиг/i,'smug'],[/устал|сон|спат|зевн/i,'tired']];
const NUM=/^\d{3,}$|миллион|тысяч|подписчик|просмотр/i;
// 1) нарезка на шоты: цель 3.2 с, рвём по паузе/точке, 1.6..5.4 с
const shots=[];let cur=[];
const flush=()=>{if(cur.length){shots.push(cur);cur=[];}};
for(let i=0;i<words.length;i++){const w=words[i];cur.push(i);const nx=words[i+1];const st=words[cur[0]].start,len=w.end-st,gap=nx?nx.start-w.end:9,end=/[.!?…]$/.test(w.word);
 if(!nx||(len>=1.6&&(gap>.28||end)&&len>=2.4)||len>=4.2||(len>=3.2&&(gap>.12||end)))flush();}
flush();
// 2) раскладка планов, локаций и эмоций
const scale=['wide','mid','close','mid','over','close','mid','wide'];let li=0,run=0,usedAt={};
const out=[];shots.forEach((idx,n)=>{const t0=words[idx[0]].start,t1=words[idx[idx.length-1]].end,text=idx.map(i=>words[i].word).join(' ');
 if(n>0&&run>=7){let k=(li+1)%locs.length,tries=0;while(usedAt[locs[k]]!=null&&t0-usedAt[locs[k]]<180&&tries++<locs.length)k=(k+1)%locs.length;li=k;run=0;}
 const last=n===shots.length-1;const set=last?locs[0]:locs[li];usedAt[set]=t0;run++;
 const sc=n===0?'close':scale[n%scale.length];
 let mood='calm';for(const [re,m] of MOOD)if(re.test(text)){mood=m;break;}
 const speaker=cast[n%cast.length].id,other=cast.find(c=>c.id!==speaker)||cast[0];
 const actors=[{id:hero,char:cast.find(c=>c.id===hero).char,at:[-.8,sc==='wide'?7:5],moods:[[0,mood]],talk:speaker===hero?[[0,t1-t0]]:[]}];
 if(other.id!==hero)actors.push({id:other.id,char:other.char,at:[1.1,sc==='wide'?7.3:5.3],moods:[[0,speaker===other.id?'calm':'smug']],talk:speaker===other.id?[[0,t1-t0]]:[]});
 const camMoves=['push','pull','push','track'];const sh={w:idx[0],set,actors,camera:{move:camMoves[n%camMoves.length]},texts:[[.05,Math.max(.8,t1-t0-.1),'bubble',text,{actor:speaker}]]};
 if(sc==='close'||sc==='over'){sh.close=speaker;delete sh.camera;}
 if(sc==='over'){sh.fgHeads=[{x:-3.2,z:2.2,s:2.6}];}
 if(mood==='love')sh.fx=[[.2,'cuteRing']];
 if(idx.length>3&&idx.some(i=>NUM.test(words[i].word))&&!out.some(o=>o.insert&&t0-o.t<60)){const k=idx.find(i=>words[i].start>=t0+1.4);if(k!=null&&k!==idx[0])sh.w=k;else{out.push(sh);return;}}
 if(sh.w!==idx[0])out.push({t:t0,insert:{type:'counter',from:0,to:1000000,label:'просмотров',icon:'play'},w:idx[0],camera:{move:'push'}});
 out.push(sh);});
const total=words[words.length-1].end;
const proj={title:P.title||'ролик',fps:30,voice:P.voice||null,style:P.style||'tube',words,cta:{name:P.cta||'IYA2D',at:[Math.max(5,total-8)]},music:P.music||[[Math.round(total*.45),Math.round(total*.7),'tense']],shots:out.map(({t,...r})=>r)};
console.log('const words='+JSON.stringify(words)+';\nconst proj='+JSON.stringify({...proj,words:undefined})+';\nproj.words=words;\nmodule.exports=proj;');
