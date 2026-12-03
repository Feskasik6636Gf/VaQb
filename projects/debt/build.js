// Генератор project.js для «What if you could see what everyone owes you» (Nova).
// Запуск: node build.js  → project.js. Раскадровка по фразам (seg.js) + таблица правок по якорным фразам.
const fs=require('fs');
const words=require('./words.json').words;
const seg=require('./seg.js');
let S=seg(words);
const norm=s=>s.toLowerCase().replace(/(\d),(\d)/g,'$1$2').replace(/[^a-z0-9' ]/g,' ').replace(/\s+/g,' ').trim();
const wn=i=>norm(words[i].word);
// поиск последовательности слов (по токенам) в диапазоне
function findSeq(text,a,b,from){const toks=norm(text).split(' ');for(let i=a;i<=b-toks.length+1;i++){let ok=true;for(let k=0;k<toks.length;k++){const w=wn(i+k).split(' ').join('');if(w!==toks[k].split(' ').join('')){ok=false;break}}if(ok)return[i,i+toks.length-1]}return null}

// ---- принудительные разрезы (шот начинается с этих слов) ----
const SPLITS=["Your mom's line is empty","Then you notice something","You hold a door","You split your fries","You covered her for the test","Everybody's paid","You do the math again","Then she takes","Even the hoodie"];
for(const sp of SPLITS){const k=S.findIndex(s=>findSeq(sp,s.i0,s.i1));if(k<0){console.error('нет разреза:',sp);continue}
 const s=S[k],r=findSeq(sp,s.i0,s.i1);if(r[0]===s.i0)continue;
 const mk=(a,b)=>({w:a,i0:a,i1:b,t0:words[a].start,t1:words[b].end,text:words.slice(a,b+1).map(x=>x.word).join(' ')});
 S.splice(k,1,mk(s.i0,r[0]-1),mk(r[0],s.i1));}

// ---- актёры ----
const MOM={age:41,fig:'girl',shape:'oval',hair:'bob',hairCol:'#5a3a22',outfit:'cardigan',top:'#8e6fb4',pants:'#4a4a55',shoe:'#3a2a22'};
const CH={
 nova:'nova', marcus:'tobi', ferrell:'вера', kid1:'сэм', dev:'jay', poppy:'leya', brandt:'директор',
 lunch:{age:55,fig:'chubby',shape:'round',hair:'bun2',hairCol:'#8a8a8a',outfit:'apron',top:'#e8e0d0',pants:'#4a5a6a'},
 dunn:{age:42,fig:'muscle',shape:'square',hair:'cap',hairCol:'#222',outfit:'tracksuit',top:'#2e5fb0',pants:'#2e5fb0',acc:'mustache'},
 jules:'мия', jaden:'zed', mom:MOM, gran:'валентина', dad:'олег',
 janitor:{age:62,fig:'slim',shape:'oval',hair:'balding',hairCol:'#777',outfit:'overall',top:'#566a7a',pants:'#566a7a',acc:'mustache'},
 busdriver:{age:50,fig:'chubby',shape:'wide',hair:'cap',hairCol:'#333',outfit:'hivis',top:'#d8a82a',pants:'#333',acc:'glasses'},
 bandgirl:'лили', upper:'ник', prof:'профессор', stranger:'ярик', pass1:'лиза', pass2:'богдан',
 kidA:'kira', kidB:'bruno', kidC:'mir', kidD:'tobi',
 youngNova:{age:5,fig:'girl',hair:'pony',hairCol:'#3a2418',outfit:'dress',top:'#e8636b'},
 youngJules:{age:5,fig:'girl',hair:'braids',hairCol:'#2a1a10',outfit:'tee',top:'#6bc1e8'},
};
const GOLD='#ffd24a';
const SETZ={lockerRoom:-2.6};

// ---- сцены: начало (якорь) → локация, состав, фон ----
const SC=[
 ['Marcus stands','classroom',['marcus','nova','ferrell','kid1'],'ambSchool'],
 ['After class','lockerRoom',['nova','marcus'],'ambSchool'],
 ['By lunch','cafeteria',['nova','dev'],'ambSchool'],
 ['Your little sister','kitchen',['nova','poppy'],'ambRoom'],
 ['the diary she','bedroom',['poppy','nova'],'ambRoom'],
 ['At breakfast','kitchen',['poppy','nova'],'ambRoom'],
 ['Principal Brandt','hallway',['nova','brandt'],'ambSchool'],
 ['The lunch lady','cafeteria',['nova','lunch'],'ambSchool'],
 ["Your mom's line is empty",'livingRoom',['mom','dad','gran','nova'],'ambRoom'],
 ['You figure','livingRoom',['nova','mom'],'ambRoom'],
 ['For one whole week','schoolYard',['nova','kidA','kidB'],'ambStreet'],
 ['Nobody cuts','cafeteria',['nova','kidA','kidB'],'ambSchool'],
 ['Nobody copies','library',['nova','kid1'],'ambSchool'],
 ['Nobody laughs','lockerRoom',['nova','kidA'],'ambSchool'],
 ['You walk down the hallway','hallway',['nova','kidA','kidB','upper'],'ambSchool'],
 ['The bus driver','busStop',['nova','busdriver','kidB'],'ambStreet'],
 ['Coach Dunn','schoolGym',['nova','dunn'],'ambSchool'],
 ['Even the janitor','schoolGym',['nova','janitor'],'ambSchool'],
 ['You feel like a king.','basketball',['nova','kidA'],'ambStreet'],
 ['Then you notice','scienceLab',['nova','kid1','kidA'],'ambSchool'],
 ['You lend a pencil','scienceLab',['nova','kid1'],'ambSchool'],
 ['You hold a door','hallway',['nova','kidB'],'ambSchool'],
 ['You cover for','scienceLab',['nova','kidC'],'ambSchool'],
 ['You split your fries','fastFood',['nova','kidA'],'ambSchool'],
 ['Every time, a number','playground',['nova','kidD'],'ambStreet'],
 ['A girl in the band','musicRoom',['nova','bandgirl'],'ambSchool'],
 ['A kid in the grade','schoolYard',['nova','upper'],'ambSchool'],
 ['You never have to','parkSunset',['nova','kidA','kidB'],'ambStreet'],
 ['In December','hallway',['nova','kid1'],'ambSchool'],
 ['You win with','schoolGym',['nova','kidA'],'ambCrowd'],
 ['Psychologists call','scienceLab',['prof'],'ambOffice'],
 ['In one famous','streetDay',['stranger','pass1'],'ambStreet'],
 ['People can','hallway',['kidA','kidB','nova'],'ambStreet'],
 ['Dev stops sitting','cafeteria',['dev','nova'],'ambSchool'],
 ['You find him in the library','library',['nova','dev'],'ambOffice'],
 ['The hallway goes quiet','hallway',['nova','kidA','kidB'],'ambSchool'],
 ['you find out about Jaden','schoolYard',['nova','kidA'],'ambStreet'],
 ['You catch him','convenience',['nova','jaden'],'ambOffice'],
 ['Then you do the worst','diningEvening',['nova','poppy','mom'],'ambRoom'],
 ['That night, there','hallway',['nova','poppy'],'ambRoom'],
 ['she doesn','kitchen',['poppy','nova'],'ambRoom'],
 ['Jules is the only','cafeteria',['jules','nova'],'ambSchool'],
 ["She's been your best",'playground',['youngNova','youngJules'],'ambNature'],
 ['Her line was always','cafeteria',['jules','nova'],'ambSchool'],
 ["don't worry about it",'cafeteria',['nova','jules'],'ambSchool'],
 ['You covered her for the test','classroom',['nova','jules'],'ambSchool'],
 ['You gave her your hoodie','snowStreet',['nova','jules'],'ambStreet'],
 ['A thousand tiny','cafeteria',['jules','nova'],'ambSchool'],
 ['You sit in your room','teenRoomDay',['nova'],'ambRoom'],
 ['So you do something','livingRoom',['nova'],'ambRoom'],
 ['You walk down to the kitchen','kitchen',['mom','nova'],'ambRoom'],
 ['She drives you to school','road',['mom','nova'],'ambStreet'],
 ['180 school days','suburbs',['mom','nova'],'ambStreet'],
 ["And that's only the rides",'kitchen',['mom','nova'],'ambRoom'],
 ['On the Monday after','classroom',['jules','nova'],'ambSchool'],
 ['In June','assembly',['nova','brandt','marcus'],'ambCrowd'],
 ['Your mom is in the third','assembly',['mom','gran','nova'],'ambCrowd'],
 ['You do the math again','assembly',['nova','marcus'],'ambCrowd'],
 ['Dev is at your lunch','cafeteria',['dev','nova'],'ambSchool'],
 ['Jules is on the bench','busStop',['jules','nova'],'ambStreet'],
 ["That night, Poppy's",'bedroom',['poppy','nova'],'ambRoom'],
 ['On Tuesday','bedroom',['nova'],'ambRoom'],
 ['You make coffee','kitchen',['nova'],'ambRoom'],
 ["You carry the mug",'hallway',['nova','mom'],'ambRoom'],
 ['She sits up','bedroom',['mom','nova'],'ambRoom'],
 ["there's a new group",'classroom',['marcus','nova','ferrell','kid1'],'ambSchool'],
 ['And sometimes, late','bedroom',['nova'],'ambRoom'],
 ['would you want','classroom',['nova','marcus','ferrell','kid1'],'ambSchool'],
];

// ---- правки по шотам (якорь → спецификация), порядок = порядок в ролике ----
// pl: wide|mid|close|over   cam: push|pull|panL|panR|punch|hold|track   who: [ids]   sp: говорит весь шот
// q: [[id,'цитата']]   m: {id:'mood'|[[t,'mood']]}  g: {id:'gest'|[[t,'gest']]}  r: {id:[[t,'react']]}
// mv: {id:[x,z]} идёт   pos: {id:[x,z]}   pose: {id:'sit'}   n: [[id,'text',color,t0,t1]] неон   th: [id,'text']
// tag:[id,'text',dx,dy]  fx:[[t,'id',{}]]  ins:{...}  title:'..'  crowd:{..}  fg:[[x,z]]  prop:{id:'phone'}
const O=[
 {s:'Marcus stands',pl:'wide',cam:'push',who:['marcus','nova','ferrell','kid1'],g:{marcus:'point',ferrell:'clap',kid1:'clap'},m:{nova:'wow',marcus:'smug',kid1:'joy'},pose:{nova:'sit'},crowd:{x:[-4,4],z:[9,12],n:8,blurFar:6}},
 {s:'I made every',pl:'close',who:['nova','ferrell'],close:'nova',m:{nova:'sad',ferrell:'joy'},g:{ferrell:'clap'},th:['nova','I made every single one myself.'],pose:{nova:'sit'}},
 {s:'So does everyone',pl:'wide',cam:'pull',who:['nova','kid1','ferrell','marcus'],m:{nova:'shock',kid1:'joy'},g:{kid1:'clap',ferrell:'clap',marcus:'cheer'},pose:{nova:'sit'},crowd:{x:[-5,5],z:[9,13],n:14,blurFar:8}},
 {s:"Above Marcus's head",pl:'mid',cam:'push',who:['marcus','nova'],m:{marcus:'smug',nova:'shock'},n:[['marcus','OWES YOU',GOLD]],fx:[[.3,'sparkles',{target:'marcus'}]],g:{marcus:'hips'}},
 {s:'One whole weekend',pl:'wide',cam:'push',ins:{type:'note',lines:['OWES YOU:','1 WHOLE WEEKEND','6 SETS OF HOMEWORK','1 APOLOGY'],cross:false}},
 {s:'Marcus looks right',pl:'close',who:['marcus','nova'],close:'marcus',m:{marcus:'smug'},q:[['marcus','Thanks for the notes, Nova.']],g:{marcus:'thumbsUp'}},
 {s:'You rub your eyes',pl:'mid',cam:'panL',who:['nova','marcus','ferrell'],m:{nova:'shock'},g:{nova:'wipe'},n:[['marcus','1 APOLOGY',GOLD]],pose:{nova:'sit'}},
 {s:'Owes you. One detention',pl:'over',who:['ferrell','nova'],close:'ferrell',m:{ferrell:'calm',nova:'wow'},n:[['ferrell','1 DETENTION THAT WASN’T YOURS',GOLD]],fg:[[-3.2,2.3]]},
 {s:'You look at the kid',pl:'mid',cam:'push',who:['kid1','nova'],m:{kid1:'worry',nova:'wow'},n:[['kid1','3 PENCILS · 1 SECRET',GOLD]],g:{kid1:'pocket'}},
 {s:'You can see everyone',pl:'wide',cam:'pull',who:['nova','kid1','ferrell','marcus'],m:{nova:'wow'},crowd:{x:[-5,5],z:[9,13],n:14,blurFar:6},fx:[[.5,'sparkles',{}]],n:[['kid1','',GOLD]].slice(0,0)},
 {s:'And there are three',pl:'close',who:['nova'],close:'nova',m:{nova:'worry'},g:{nova:'think'},fx:[[1.2,'question',{target:'nova'}]]},
 {s:'After class, you catch',pl:'wide',cam:'track',who:['nova','marcus'],mv:{nova:[-0.4,6.2]},pos:{nova:[-3.2,6.4],marcus:[1.6,6.2]},m:{marcus:'calm'},face:{marcus:-1}},
 {s:"You don't plan",pl:'close',who:['nova'],close:'nova',m:{nova:'worry'},g:{nova:'think'}},
 {s:'You just read it off',pl:'mid',cam:'push',who:['nova','marcus'],q:[['nova','You owe me an apology.']],g:{nova:'point'},n:[['marcus','1 APOLOGY',GOLD]],m:{marcus:'worry'}},
 {s:"Marcus's mouth opens",pl:'close',who:['marcus','nova'],close:'marcus',m:{marcus:'shock'},q:[['marcus',"I'm sorry."]]},
 {s:"I'm really sorry",pl:'mid',cam:'punch',who:['marcus','nova'],q:[['marcus',"I'm really sorry. I didn't even want to do it, I just..."]],m:{marcus:'fear'},r:{marcus:[[2.4,'flinch']]},g:{marcus:'handsFace'}},
 {s:'He looks as surprised',pl:'close',who:['marcus'],close:'marcus',m:{marcus:'wow'},n:[['marcus','1 APOLOGY',GOLD]]},
 {s:'one line flickers',ins:{type:'note',lines:['1 APOLOGY'],cross:true},cam:'push'},
 {s:"That's the rule",pl:'mid',cam:'pull',who:['nova','marcus'],title:'SAY IT. THEY PAY.',m:{nova:'smug',marcus:'worry'},g:{nova:'point'},fx:[[.2,'chapter',{}]].slice(0,0)},
 {s:'They never know why',pl:'wide',cam:'pull',who:['nova','marcus'],mv:{marcus:[3.6,6.8]},m:{marcus:'worry'},face:{marcus:1}},
 {s:"By lunch, you've",pl:'wide',cam:'track',who:['nova','dev'],mv:{nova:[-1.2,6.5]},pos:{nova:[-4,6.6],dev:[1.6,6.4]},g:{dev:'talk'},prop:{nova:'book'}},
 {s:'The ledger counts',pl:'mid',cam:'push',who:['nova','dev'],g:{nova:'money'},fx:[[1.2,'sparkles',{target:'nova'}]],m:{nova:'smug'}},
 {s:'lies covered',pl:'close',who:['nova'],close:'nova',m:{nova:'smug'},g:{nova:'think'}},
 {s:'Your best friend Dev',pl:'mid',cam:'push',who:['dev','nova'],n:[['dev','11 RIDES TO HOCKEY',GOLD]],m:{dev:'joy',nova:'smug'},g:{dev:'cheer'}},
 {s:'You say it and he stops',pl:'close',who:['dev'],close:'dev',m:{dev:'shock'},r:{dev:[[.6,'flinch']]}},
 {s:"My mom's driving",pl:'mid',cam:'panR',who:['dev','nova'],sp:'dev',q:[['dev',"My mom's driving you home today. Also, you're coming to dinner."]],m:{dev:'worry',nova:'smug'},g:{dev:'talk'}},
 {s:'He looks confused',pl:'close',who:['dev'],close:'dev',m:{dev:'worry'},th:['dev','Why am I saying this?']},
 {s:'Your little sister',pl:'mid',cam:'push',who:['poppy','nova'],n:[['poppy','9 SECRETS KEPT',GOLD]],m:{poppy:'joy',nova:'smug'},g:{poppy:'wave'}},
 {s:'the diary she',pl:'mid',cam:'pull',who:['poppy'],pos:{poppy:[-.4,5.4]},prop:{poppy:'book'},m:{poppy:'shy'},tag:['poppy','THE DIARY',150,-250],g:{poppy:'book'}},
 {s:'At breakfast',pl:'wide',cam:'panL',who:['poppy','nova'],mv:{poppy:[-.2,5.6]},pos:{poppy:[2.4,5.6],nova:[-1.4,5.6]},tag:['poppy','WAFFLES → YOU',140,-260],m:{poppy:'worry'}},
 {s:"I don't know why",pl:'close',who:['poppy'],close:'poppy',m:{poppy:'worry'},q:[['poppy',"I don't know why I'm doing this."]]},
 {s:"Don't question it",pl:'close',who:['nova','poppy'],close:'nova',m:{nova:'smug'},q:[['nova',"Don't question it."]]},
 {s:'Principal Brandt',pl:'mid',cam:'push',who:['brandt','nova'],n:[['brandt','1 DETENTION YOU NEVER EARNED',GOLD]],m:{brandt:'calm'},g:{brandt:'crossed'}},
 {s:'You say it softly',pl:'over',who:['nova','brandt'],close:'nova',g:{nova:'talk'},m:{nova:'smug'},fg:[[-3.2,2.4]]},
 {s:'He stands there',pl:'close',cam:'hold',who:['brandt'],close:'brandt',m:{brandt:'shock'},fx:[[.8,'sweat',{target:'brandt'}]]},
 {s:'Then he signs',pl:'mid',cam:'panR',who:['brandt','nova'],q:[['brandt','Take Friday off.']],g:{brandt:'book'},prop:{brandt:'book'},m:{brandt:'tired'},fx:[[1.6,'check',{}]]},
 {s:'The lunch lady',pl:'mid',cam:'push',who:['lunch','nova'],n:[['lunch','1 SCOOP SKIPPED',GOLD]],m:{lunch:'sad'},g:{lunch:'shrug'}},
 {s:'You get tater tots',pl:'close',who:['nova','lunch'],close:'nova',m:{nova:'joy'},g:{nova:'cheer'},fx:[[.6,'sparkles',{target:'nova'}]]},
 {s:"Your mom's line is empty",pl:'wide',cam:'push',who:['mom','dad','gran','nova'],pos:{mom:[-1.6,6.8],dad:[0.4,6.4],gran:[2.4,6.8],nova:[-4,6.4]},n:[['mom','—','#cfd2d8']],m:{mom:'calm'}},
 {s:"Your dad's line",pl:'mid',cam:'panR',who:['dad','gran','nova'],pos:{dad:[-1,5.6],gran:[1.6,5.8],nova:[-3.6,5.6]},n:[['dad','—','#cfd2d8'],['gran','—','#cfd2d8']],m:{dad:'joy',gran:'joy'},g:{gran:'wave'}},
 {s:'You figure they just',pl:'close',who:['nova'],close:'nova',m:{nova:'calm'},g:{nova:'shrug'}},
 {s:'Or the power',pl:'mid',cam:'pull',who:['nova','mom'],m:{nova:'smug'},g:{nova:'think',mom:'coffee'}},
 {s:"You don't think about it",pl:'close',who:['nova'],close:'nova',g:{nova:'wipe'},m:{nova:'calm'}},
 {s:'Not for a long time',pl:'wide',cam:'pull',who:['nova','mom','dad','gran'],mv:{nova:[-5,6.4]},pos:{nova:[-2.2,6.4]},m:{nova:'calm'}},
 {s:'For one whole week',pl:'wide',cam:'track',who:['nova','kidA','kidB'],title:'WEEK ONE',mv:{nova:[1.5,6.6]},pos:{nova:[-3.5,6.6],kidA:[1.4,7],kidB:[3.4,7.4]},m:{nova:'joy',kidA:'worry',kidB:'worry'},g:{nova:'cheer'},crowd:{x:[-5,5],z:[9,13],n:10,blurFar:6}},
 {s:'Nobody cuts',pl:'wide',cam:'push',who:['nova','kidA','kidB'],mv:{nova:[0.6,6]},pos:{nova:[-3,6.2],kidA:[-.6,6.2],kidB:[1.4,6.4]},mvO:{kidA:[-2.4,7.6],kidB:[3,7.6]},m:{kidA:'worry',kidB:'worry',nova:'smug'},crowd:{x:[-5,5],z:[8,12],n:8,blurFar:6}},
 {s:'Nobody copies',pl:'mid',cam:'push',who:['nova','kid1'],g:{kid1:'pocket'},m:{kid1:'shy',nova:'smug'},prop:{kid1:'book'}},
 {s:'Nobody laughs',pl:'close',who:['nova','kidA'],close:'nova',m:{nova:'smug'},fx:[[.8,'sparkles',{target:'nova'}]],g:{nova:'hips'}},
 {s:'You walk down the hallway',pl:'wide',cam:'track',who:['nova','kidA','kidB','upper'],mv:{nova:[1.8,6.4]},pos:{nova:[-3.8,6.4],kidA:[-1,7],kidB:[1,7.4],upper:[3.2,7]},n:[['kidA','1 FAVOR',GOLD,0,2.6],['kidB','2 PENCILS',GOLD,.8,2.6]],crowd:{x:[-5,5],z:[9,13],n:10,blurFar:6},m:{nova:'smug'}},
 {s:'person has a little',pl:'mid',cam:'push',who:['nova','kidA','upper'],n:[['upper','3 RIDES',GOLD],['kidA','1 LIE',GOLD]],m:{nova:'wow'}},
 {s:'And you read it like',ins:{type:'note',lines:['TODAY’S MENU:','1 SEAT · 1 APOLOGY','1 LIE TO DAD','A BAG OF COUGH DROPS'],cross:false},cam:'push'},
 {s:'The bus driver',pl:'mid',cam:'push',who:['busdriver','nova'],n:[['busdriver','1 SEAT · 2ND WEEK OF 6TH GRADE',GOLD]],m:{busdriver:'calm'},g:{busdriver:'crossed'}},
 {s:'You say it and the kid',pl:'wide',cam:'track',who:['nova','kidB','busdriver'],pos:{nova:[-1.4,6.4],kidB:[1.2,6.4],busdriver:[3.6,6.6]},mv:{kidB:[4.8,7.4]},m:{kidB:'worry',nova:'smug'},g:{nova:'point'}},
 {s:'Coach Dunn',pl:'mid',cam:'push',who:['dunn','nova'],n:[['dunn','1 APOLOGY (DODGEBALL)',GOLD]],m:{dunn:'angry'},g:{dunn:'fists'}},
 {s:'He gives it at practice',pl:'wide',cam:'pull',who:['dunn','nova'],g:{dunn:'cheer'},m:{dunn:'shy'},crowd:{x:[-5,5],z:[8,12],n:12,blurFar:6},fx:[[.6,'exclaim',{target:'dunn'}]],sp:'dunn'},
 {s:'Even the janitor',pl:'mid',cam:'panL',who:['janitor','nova'],n:[['janitor','A BAG OF COUGH DROPS',GOLD]],m:{janitor:'calm'},g:{janitor:'pocket'}},
 {s:"You decide you'll let",pl:'close',who:['nova'],close:'nova',m:{nova:'smug'},g:{nova:'wave'}},
 {s:'You feel like a king.',pl:'wide',cam:'pull',who:['nova','kidA'],pos:{nova:[0,6.4],kidA:[-2.8,7.2]},g:{nova:'cheer'},m:{nova:'joy',kidA:'worry'},fx:[[.5,'sparkles',{target:'nova'}]]},
 {s:'You feel like a king who',pl:'close',who:['nova'],close:'nova',m:{nova:[[0,'smug'],[3,'worry']]},g:{nova:'crossed'}},
 {s:'Then you notice',pl:'mid',cam:'push',who:['nova','kid1'],m:{nova:'worry'},g:{nova:'think'}},
 {s:"The numbers aren't random",pl:'close',who:['nova'],close:'nova',m:{nova:'worry'},th:['nova','11 … 12 … 13?']},
 {s:'They only grow',pl:'mid',cam:'push',who:['nova','kid1'],n:[['kid1','3 PENCILS  →  4',GOLD]],g:{nova:'point'},m:{kid1:'joy'}},
 {s:'So you start',pl:'mid',cam:'push',who:['nova','kid1'],g:{nova:'pocket'},prop:{kid1:'book'},n:[['kid1','+1',GOLD]],m:{nova:'joy',kid1:'joy'}},
 {s:'You hold a door',pl:'wide',cam:'track',who:['nova','kidB'],mv:{kidB:[2,6.4]},pos:{nova:[-.8,6.4],kidB:[-3.4,6.4]},g:{nova:'point'},n:[['kidB','+1',GOLD]],m:{kidB:'shy'}},
 {s:'You cover for',pl:'mid',cam:'pull',who:['nova','kidC'],m:{kidC:'worry',nova:'smug'},g:{kidC:'handsFace',nova:'thumbsUp'},n:[['kidC','+1',GOLD]]},
 {s:'You split your fries',pl:'mid',cam:'push',who:['nova','kidA'],g:{nova:'hug'},m:{kidA:'joy'},n:[['kidA','+1',GOLD]],fx:[[.8,'sparkles',{target:'kidA'}]]},
 {s:'Every time, a number',pl:'close',who:['kidD'],close:'kidD',m:{kidD:'joy'},n:[['kidD','6',GOLD,0,1],['kidD','7',GOLD,1,2.2],['kidD','8',GOLD,2.2,4]]},
 {s:'You call it planting',pl:'mid',cam:'pull',who:['nova','kidD'],g:{nova:'point'},tag:['nova','PLANTING',130,-240],m:{nova:'evil'}},
 {s:'11 kids owe you',ins:{type:'counter',from:11,to:112,label:'KIDS OWE YOU',dur:2.2},cam:'push'},
 {s:'A girl in the band',pl:'mid',cam:'panR',who:['bandgirl','nova'],n:[['bandgirl','A RIDE · A CHARGER · HER WHOLE TUESDAY',GOLD]],m:{bandgirl:'shy'},g:{bandgirl:'phone'}},
 {s:'A kid in the grade',pl:'mid',cam:'push',who:['upper','nova'],n:[['upper','1 LIE TOLD TO HIS DAD',GOLD]],m:{upper:'worry'},g:{upper:'pocket'}},
 {s:'You never have to ask',pl:'close',who:['nova'],close:'nova',m:{nova:'smug'},g:{nova:'crossed'}},
 {s:'They just look at you',pl:'wide',cam:'pull',who:['nova','kidA','kidB'],pos:{nova:[0,6.4],kidA:[-3.2,7.4],kidB:[3.2,7.6]},m:{kidA:'worry',kidB:'worry'},crowd:{x:[-5,5],z:[9,13],n:12,blurFar:6}},
 {s:'In December',pl:'wide',cam:'track',who:['nova','kid1'],mv:{nova:[1.6,6.4]},pos:{nova:[-3.2,6.4],kid1:[1,7]},tag:['nova','VOTE NOVA',110,-250],m:{nova:'smug'}},
 {s:'You walk the hall',pl:'mid',cam:'push',who:['nova','kid1'],q:[['nova',"I'd like a vote."],['kid1','Of course, obviously.']],m:{kid1:'worry',nova:'smug'}},
 {s:'You win with',ins:{type:'counter',from:0,to:91,label:'% OF THE VOTE',dur:1.6},cam:'push'},
 {s:'The other 9',ins:{type:'counter',from:0,to:9,label:'% DIDN’T SHOW UP',dur:1.6},cam:'push'},
 {s:'At the victory party',pl:'wide',cam:'pull',who:['nova','kidA'],crowd:{x:[-5,5],z:[7,12],n:24,blurFar:6},m:{nova:'joy',kidA:'joy'},g:{nova:'cheer',kidA:'clap'},fx:[[.8,'confetti',{}]]},
 {s:'You read every receipt',pl:'close',who:['nova'],close:'nova',m:{nova:'wow'},fx:[[.5,'sparkles',{target:'nova'}]]},
 {s:'340 gold lines',ins:{type:'map',dots:340,label:'340 GOLD LINES'},cam:'push'},
 {s:'Psychologists call',pl:'mid',cam:'push',who:['prof'],title:'RECIPROCITY',m:{prof:'smug'},g:{prof:'point'},fx:[[.4,'underline',{}]].slice(0,0)},
 {s:'In one famous',pl:'mid',cam:'push',who:['stranger','pass1'],prop:{stranger:'coffee'},tag:['stranger','FREE SODA',130,-250],g:{stranger:'hugOpen'},m:{pass1:'joy',stranger:'joy'}},
 {s:'A few minutes later',pl:'mid',cam:'panR',who:['stranger','pass1'],tag:['stranger','RAFFLE TICKETS',130,-250],g:{stranger:'point'},m:{pass1:'worry'}},
 {s:'The people who got',ins:{type:'counter',from:1,to:2,prefix:'×',label:'AS MANY RAFFLE TICKETS',dur:1.6},cam:'push'},
 {s:'even when they',pl:'close',who:['pass1'],close:'pass1',m:{pass1:'disgust'},g:{pass1:'crossed'},fx:[[1,'question',{target:'pass1'}]]},
 {s:"People can't stand",pl:'close',who:['kidA'],close:'kidA',m:{kidA:'tired'},r:{kidA:[[1,'slump']]},fx:[[.8,'gloom',{target:'kidA'}]]},
 {s:'They will do almost',pl:'mid',cam:'push',who:['kidA','kidB'],m:{kidA:'tired',kidB:'tired'},r:{kidA:[[1.6,'slump']],kidB:[[2,'lean']]}},
 {s:'You are collecting',pl:'wide',cam:'pull',who:['nova','kidA','kidB'],pos:{nova:[-1,6.4],kidA:[-3.2,7.2],kidB:[2.6,7.4]},m:{kidA:'tired',kidB:'tired'},g:{nova:'crossed'},crowd:{x:[-5,5],z:[9,13],n:14,blurFar:6},fx:[[.6,'gloom',{}]]},
 {s:"You don't think about what",pl:'close',who:['nova'],close:'nova',g:{nova:'shrug'},m:{nova:'calm'}},
 {s:'They carry it into the hallway',set:'hallway',pl:'wide',cam:'track',who:['kidA','kidB','kidC'],mv:{kidA:[2,7],kidB:[3.6,7.4],kidC:[1,6.6]},pos:{kidA:[-3.8,7],kidB:[-2,7.4],kidC:[-5,6.6]},m:{kidA:'tired',kidB:'tired',kidC:'tired'}},
 {s:'They carry it into every',set:'hallway',pl:'mid',cam:'push',who:['nova','kidA'],m:{kidA:'worry',nova:'calm'},g:{kidA:'pocket'},r:{kidA:[[1,'slump']]}},
 {s:'And it makes them smaller',pl:'wide',cam:'pull',set:'hallway',who:['nova','kidA','kidB','kidC'],pos:{nova:[0,5.2],kidA:[-3,8],kidB:[3,8.4],kidC:[0,9.2]},m:{kidA:'sad',kidB:'sad',kidC:'sad'},crowd:{x:[-5,5],z:[10,14],n:12,blurFar:8},fx:[[.6,'gloom',{}]]},
 {s:'Dev stops sitting',pl:'wide',cam:'panR',who:['dev','nova'],pos:{dev:[-1,6.4],nova:[2.2,6.4]},mv:{dev:[-5,7.2]},m:{dev:'worry',nova:'sad'},crowd:{x:[-6,6],z:[9,12],n:8,blurFar:6}},
 {s:'His tray just',pl:'mid',cam:'push',who:['dev'],pos:{dev:[-2.2,6]},m:{dev:'sad'},crowd:{x:[-5,0],z:[7,10],n:5,blurFar:6},g:{dev:'pocket'}},
 {s:'You find him in the library',pl:'mid',cam:'push',who:['dev','nova'],pos:{dev:[1.2,5.6],nova:[-1.8,5.6]},pose:{dev:'sit'},q:[['nova',"What's going on?"]],m:{dev:'sad'},g:{nova:'talk'}},
 {s:"It's like hanging out",pl:'close',who:['dev'],close:'dev',q:[['dev',"It's like hanging out with a bank, he says."]],m:{dev:'tired'},pose:{dev:'sit'}},
 {s:'Every time I see you',pl:'mid',cam:'panL',who:['dev','nova'],pos:{dev:[1.2,5.6],nova:[-1.8,5.6]},pose:{dev:'sit'},q:[['dev','Every time I see you, I owe you something new.']],m:{dev:'worry',nova:'worry'},g:{nova:'shrug'}},
 {s:'He looks right at you',pl:'close',who:['dev','nova'],close:'dev',q:[['dev','Yes, I do.']],m:{dev:'angry'},pose:{dev:'sit'}},
 {s:'14 rides',pl:'over',who:['dev','nova'],close:'dev',n:[['dev','14 RIDES',GOLD]],m:{dev:'sad',nova:'shock'},pose:{dev:'sit'},fg:[[-3.2,2.4]]},
 {s:'The hallway goes quiet',pl:'wide',cam:'pull',who:['nova','kidA','kidB'],mv:{nova:[0.4,6]},pos:{nova:[-3.4,6],kidA:[2,7.4],kidB:[3.8,7.8]},m:{kidA:'fear',kidB:'fear'},crowd:{x:[-5,5],z:[9,13],n:8,blurFar:6}},
 {s:'Everybody says, hey',pl:'mid',cam:'push',who:['nova','kidA'],q:[['kidA','hey']],m:{kidA:'worry'},g:{kidA:'wave'}},
 {s:'Kids hold doors',pl:'mid',cam:'panR',who:['kidB','nova'],pos:{kidB:[1.6,5.6],nova:[-2.2,5.8]},m:{kidB:'fear'},r:{kidB:[[1,'tremble']]},g:{kidB:'pocket'}},
 {s:'Nobody teases you',pl:'close',who:['nova'],close:'nova',m:{nova:'sad'}},
 {s:'Nobody invites you',pl:'wide',cam:'pull',set:'schoolYard',who:['nova'],pos:{nova:[0,6.4]},m:{nova:'sad'},crowd:{x:[-6,6],z:[9,13],n:14,blurFar:8},r:{nova:[[2,'slump']]}},
 {s:'you find out about Jaden',ins:{type:'phone',mode:'chat',title:'Class group',msgs:[[.2,'Jaden’s party!!','them'],[1.1,'everyone but you','them']]},cam:'push'},
 {s:'You catch him',pl:'mid',cam:'push',who:['nova','jaden'],q:[['nova',"Why wasn't I invited?"]],m:{jaden:'shy',nova:'angry'},g:{jaden:'pocket',nova:'shrug'}},
 {s:'If you',pl:'close',who:['jaden'],close:'jaden',q:[['jaden',"If you're there, everybody has to be extra nice. It's exhausting."]],m:{jaden:'tired'}},
 {s:'He gives you a bag',pl:'mid',cam:'pull',who:['jaden','nova'],g:{jaden:'money'},prop:{jaden:'money'},m:{jaden:'worry',nova:'worry'}},
 {s:'His number goes up',pl:'close',who:['nova','jaden'],close:'nova',n:[['jaden','+1',GOLD]],m:{nova:'worry'}},
 {s:"But now you can't",pl:'close',cam:'punch',who:['nova'],close:'nova',m:{nova:'fear'},fx:[[.4,'dollyZoom',{}]]},
 {s:'Then you do the worst',pl:'wide',cam:'push',who:['nova','poppy','mom'],pos:{nova:[-2.4,6.4],poppy:[0.4,6.6],mom:[3,6.8]},m:{nova:'evil',poppy:'joy',mom:'calm'}},
 {s:"She's nine and",pl:'close',who:['poppy'],close:'poppy',m:{poppy:'shy'},fx:[[.8,'blushPulse',{target:'poppy'}]]},
 {s:'You can see it in the way',pl:'mid',cam:'push',who:['poppy','nova'],m:{poppy:'joy',nova:'smug'},r:{poppy:[[.6,'nod'],[1.8,'nod']]},g:{poppy:'talk'}},
 {s:'you whisper it',pl:'over',who:['nova','poppy'],close:'nova',g:{nova:'talk'},r:{nova:[[.4,'lean']]},m:{nova:'evil'},fg:[[-3.4,2.4]]},
 {s:'You owe me nine',pl:'mid',cam:'push',who:['nova','poppy'],q:[['nova',"You owe me nine secrets. I'll take one. Who do you like?"]],n:[['poppy','9 SECRETS',GOLD]],m:{nova:'evil',poppy:'worry'}},
 {s:'Her fork stops',pl:'close',who:['poppy'],close:'poppy',q:[['poppy',"Please don't."]],m:{poppy:'fear'}},
 {s:"But the ledger",pl:'close',cam:'hold',who:['poppy'],close:'poppy',q:[['poppy','Theo.']],m:{poppy:'sad'},th:['nova','…']},
 {s:'Her whole face',pl:'close',who:['poppy'],close:'poppy',m:{poppy:'shy'},fx:[[.2,'blushPulse',{target:'poppy'}]]},
 {s:"Mom doesn't hear",pl:'mid',cam:'panL',who:['mom','nova'],pos:{mom:[1.8,5.6],nova:[-1.8,5.6]},m:{mom:'joy',nova:'worry'},g:{mom:'coffee'}},
 {s:'Poppy puts her fork',pl:'wide',cam:'track',who:['poppy','nova','mom'],pos:{poppy:[-.6,6.4],nova:[-3,6.4],mom:[3,6.6]},mv:{poppy:[-6.4,8]},m:{poppy:'sad'},r:{nova:[[1.2,'slump']]}},
 {s:'That night, there',pl:'mid',cam:'push',who:['nova'],pos:{nova:[-1.4,5.6]},m:{nova:'sad'},mv:{nova:[0.4,5.6]}},
 {s:'No accountants',ins:{type:'note',lines:['NO','ACCOUNTANTS'],cross:false},cam:'push'},
 {s:'she doesn',pl:'mid',cam:'panR',who:['poppy','nova'],pos:{poppy:[-2.2,5.6],nova:[1.8,5.6]},m:{poppy:'calm',nova:'sad'},g:{poppy:'crossed'},n:[['poppy','—','#cfd2d8']]},
 {s:'She doesn',pl:'close',who:['poppy'],close:'poppy',m:{poppy:'calm'}},
 {s:"You'd give a whole",pl:'close',cam:'hold',who:['nova'],close:'nova',m:{nova:'cry'},fx:[[.8,'tears',{target:'nova'}]]},
 {s:'Jules is the only',pl:'wide',cam:'push',who:['jules','nova'],pos:{jules:[-1.8,6.4],nova:[1.8,6.4]},m:{jules:'joy',nova:'calm'},g:{jules:'talk'}},
 {s:"She's been your best",pl:'wide',cam:'pull',who:['youngNova','youngJules'],pos:{youngNova:[-1.2,6.2],youngJules:[1,6.2]},m:{youngNova:'joy',youngJules:'joy'},g:{youngNova:'cheer',youngJules:'cheer'},fx:[[0,'vhsRewind',{}]],tag:['youngNova','AGE 4',130,-170]},
 {s:'Her line was always',pl:'mid',cam:'push',who:['jules','nova'],n:[['jules','—','#cfd2d8']],m:{jules:'joy'},pos:{jules:[-1.8,5.6],nova:[1.8,5.6]}},
 {s:'You loved that',pl:'close',who:['nova','jules'],close:'nova',m:{nova:'love'},fx:[[.6,'hearts',{target:'nova'}]]},
 {s:'Then you look up',pl:'close',cam:'punch',who:['jules','nova'],close:'jules',n:[['jules','22',GOLD]],m:{jules:'joy'},fx:[[.8,'exclaim',{target:'nova'}]]},
 {s:"You didn't mean to",pl:'mid',cam:'push',who:['nova','jules'],pos:{nova:[-1.8,5.6],jules:[1.8,5.6]},g:{nova:'money'},prop:{nova:'money'},m:{jules:'worry',nova:'joy'}},
 {s:"don't worry about it",pl:'close',who:['nova','jules'],close:'nova',q:[['nova',"don't worry about it."]],m:{nova:'joy'},g:{nova:'wave'}},
 {s:'You covered her',pl:'mid',cam:'panR',who:['nova','jules'],pos:{nova:[-1.8,5.6],jules:[1.8,5.6]},g:{nova:'point'},m:{jules:'worry',nova:'smug'}},
 {s:'You gave her your hoodie',pl:'mid',cam:'push',who:['nova','jules'],pos:{nova:[-1.8,5.6],jules:[1.6,5.6]},m:{jules:'fear'},r:{jules:[[.4,'tremble']]},g:{nova:'hugOpen'}},
 {s:'A thousand tiny',ins:{type:'note',lines:['FRIES · THE TEST','THE HOODIE','+ 1,000 TINY FAVORS','ALL ON THE TAB'],cross:false},cam:'push'},
 {s:"By March",ins:{type:'counter',from:22,to:38,label:'JULES OWES YOU',dur:2},cam:'push'},
 {s:'why do you keep',pl:'close',who:['jules'],close:'jules',q:[['jules','why do you keep doing stuff for me?']],m:{jules:'worry'}},
 {s:'It feels like',pl:'mid',cam:'pull',who:['jules','nova'],q:[['jules',"It feels like you're charging me."],['nova',"I'm not,"]],m:{jules:'sad',nova:'worry'},pos:{jules:[-1.8,5.6],nova:[1.8,5.6]}},
 {s:'She looks at your face',pl:'close',cam:'hold',who:['jules'],close:'jules',n:[['jules','38',GOLD]],m:{jules:'sad'}},
 {s:'She looks down',pl:'mid',cam:'push',who:['jules','nova'],q:[['jules','Okay.']],m:{jules:'sad',nova:'sad'},pos:{jules:[-1.8,5.6],nova:[1.8,5.6]}},
 {s:'You sit in your room',pl:'mid',cam:'push',who:['nova'],pos:{nova:[0,5.4]},pose:{nova:'sit'},m:{nova:'sad'},th:['nova','Why can’t I feel good about it?']},
 {s:'So you do something',pl:'wide',cam:'track',who:['nova'],pos:{nova:[-4,6.4]},mv:{nova:[3,6.2]},m:{nova:'worry'}},
 {s:'You walk down to the kitchen',pl:'wide',cam:'push',who:['mom','nova'],pos:{mom:[1.6,6.2],nova:[-3.4,6.4]},pose:{mom:'back'},mv:{nova:[-.6,6.2]},g:{mom:'wipe'},m:{nova:'worry'}},
 {s:'still in her work cardigan',pl:'close',who:['mom'],close:'mom',pose:{mom:'back'},g:{mom:'wipe'},m:{mom:'tired'}},
 {s:'Her line is empty',pl:'mid',cam:'push',who:['mom'],n:[['mom','—','#cfd2d8']],pose:{mom:'back'},g:{mom:'wipe'},pos:{mom:[0,5.4]}},
 {s:"It's always been",pl:'close',cam:'hold',who:['mom'],close:'mom',pose:{mom:'back'},g:{mom:'wipe'},m:{mom:'calm'}},
 {s:'You look at it for',pl:'close',who:['nova'],close:'nova',m:{nova:'sad'}},
 {s:'For the first time, you wonder',pl:'close',cam:'push',who:['nova'],close:'nova',m:{nova:'worry'},th:['nova','What would her ledger say about me?']},
 {s:"You can't see what",pl:'close',who:['nova'],close:'nova',m:{nova:'sad'},g:{nova:'think'}},
 {s:'You can only do math',pl:'mid',cam:'push',who:['nova'],pos:{nova:[0,5.4]},g:{nova:'think'},th:['nova','2 × 180 × 6 = ?'],m:{nova:'worry'}},
 {s:'She drives you',pl:'wide',cam:'panR',who:['mom','nova'],pos:{mom:[-1.8,6.6],nova:[1.4,6.6]},m:{mom:'calm',nova:'sleepy'},tag:['mom','EVERY MORNING',130,-250]},
 {s:'home every afternoon',pl:'wide',cam:'panL',who:['mom','nova'],pos:{mom:[-1.8,6.6],nova:[1.4,6.6]},m:{mom:'joy',nova:'tired'},tag:['mom','EVERY AFTERNOON',130,-250]},
 {s:'180 school days',ins:{type:'timeline',from:'GRADE 1',marks:[[.9,'GRADE 6','#3a8af0']],span:[.1,.9],spanLabel:'6 YEARS × 180 DAYS × 2 RIDES'},cam:'push'},
 {s:'2,160 rides',ins:{type:'counter',from:0,to:2160,label:'RIDES',dur:1.8},cam:'push'},
 {s:"And that's only",pl:'mid',cam:'push',who:['mom','nova'],pos:{mom:[1.6,5.6],nova:[-1.8,5.6]},pose:{mom:'back'},g:{mom:'wipe'},m:{nova:'worry'}},
 {s:'Nobody has ever said',pl:'close',who:['nova'],close:'nova',m:{nova:'sad'}},
 {s:'Nobody has ever written',pl:'mid',cam:'pull',who:['mom','nova'],pos:{mom:[1.4,5.6],nova:[-1.8,5.6]},facing:{mom:[[2.4,-1]]},pose:{mom:'back'},poses:{mom:[[2.2,'idle']]},m:{mom:'calm'}},
 {s:"You've been quiet",pl:'mid',cam:'push',who:['mom','nova'],pos:{mom:[1.4,5.6],nova:[-1.8,5.6]},q:[['mom',"You've been quiet."],['nova','Nothing.']],m:{mom:'worry',nova:'sad'}},
 {s:'She scoops extra',pl:'mid',cam:'panL',who:['mom','nova'],pos:{mom:[1.4,5.6],nova:[-1.8,5.6]},g:{mom:'coffee'},prop:{mom:'coffee'},m:{mom:'love',nova:'sad'},fx:[[1.4,'hearts',{target:'mom'}]]},
 {s:'Her line is still empty',pl:'close',who:['mom'],close:'mom',n:[['mom','—','#cfd2d8']],m:{mom:'love'}},
 {s:'She has never been',pl:'wide',cam:'pull',who:['mom','nova'],pos:{mom:[1.8,6.8],nova:[-1.8,6.8]},m:{mom:'love',nova:'sad'},r:{nova:[[1,'slump']]}},
 {s:'On the Monday after',pl:'mid',cam:'push',who:['jules','nova'],pos:{jules:[-1.8,5.6],nova:[1.8,5.6]},pose:{nova:'sit'},m:{jules:'sad',nova:'worry'},tag:['jules','GALLON BAG',130,-170]},
 {s:'there are 31 things',ins:{type:'note',lines:['31 THINGS:','A PACK OF GUM','A PHONE CHARGER'],cross:false},cam:'push'},
 {s:'A blue hoodie',pl:'close',who:['nova'],close:'nova',m:{nova:'shock'},g:{nova:'hug'},pose:{nova:'sit'}},
 {s:'A gift card',ins:{type:'note',lines:['A GIFT CARD','TO THE MILKSHAKE PLACE'],cross:false},cam:'push'},
 {s:'Everyone has a sticky note',pl:'mid',cam:'push',who:['nova','jules'],pos:{nova:[1.8,5.6],jules:[-1.8,5.6]},pose:{nova:'sit'},m:{nova:'worry'},tag:['nova','STICKY NOTES',130,-170]},
 {s:'February 2',ins:{type:'note',lines:['FEBRUARY 2','FEBRUARY 19','MARCH 6'],cross:false},cam:'push'},
 {s:'She spent her whole',pl:'mid',cam:'push',who:['jules','nova'],pos:{jules:[-1.8,5.6],nova:[1.8,5.6]},pose:{nova:'sit'},q:[['jules',"I paid it back. I counted. We're even."]],m:{jules:'sad',nova:'sad'},sp:'jules'},
 {s:'Above her head, for the first',pl:'close',cam:'hold',who:['jules'],close:'jules',m:{jules:'calm'},fx:[[1,'check',{}]].slice(0,0)},
 {s:'She walks to the door',pl:'wide',cam:'pull',who:['jules','nova'],pos:{jules:[-.6,6.4],nova:[2.4,6.4]},mv:{jules:[-5,7.6]},pose:{nova:'sit'},m:{nova:'sad',jules:'sad'}},
 {s:"You've never wanted anyone",pl:'close',who:['nova'],close:'nova',m:{nova:'cry'},fx:[[.6,'tears',{target:'nova'}]]},
 {s:'than you want her',pl:'close',cam:'push',who:['nova'],close:'nova',m:{nova:'sad'}},
 {s:'the last assembly',pl:'wide',cam:'push',who:['nova','brandt'],pos:{nova:[-3,7.6],brandt:[1,7.2]},crowd:{x:[-6,6],z:[10,15],n:36,blurFar:10},m:{nova:'calm'}},
 {s:'You are class president',pl:'wide',cam:'track',who:['nova','brandt'],pos:{nova:[-4,7.6],brandt:[2.4,7.2]},mv:{nova:[0,7]},crowd:{x:[-6,6],z:[10,15],n:36,blurFar:10},m:{nova:'worry'}},
 {s:'The principal hands',pl:'mid',cam:'push',who:['brandt','nova'],pos:{brandt:[-1.6,5.6],nova:[1.4,5.6]},g:{brandt:'point'},m:{brandt:'joy',nova:'worry'}},
 {s:'600 people',pl:'wide',cam:'pull',who:['nova'],pos:{nova:[0,5]},crowd:{x:[-6,6],z:[9,15],n:48,blurFar:10},tag:['nova','600 PEOPLE',150,-250],m:{nova:'fear'}},
 {s:'Above every one',pl:'wide',cam:'push',who:['nova'],pos:{nova:[0,5]},crowd:{x:[-6,6],z:[9,15],n:48,blurFar:10},fx:[[.3,'godRays',{}],[1,'sparkles',{}]],m:{nova:'wow'}},
 {s:'A sea of numbers',pl:'wide',cam:'pull',who:['nova'],pos:{nova:[0,5]},crowd:{x:[-6,6],z:[9,16],n:56,blurFar:12},fx:[[.6,'sparkles',{}]],m:{nova:'wow'}},
 {s:'Marcus sits with',pl:'mid',cam:'push',who:['marcus'],pos:{marcus:[0,5.4]},pose:{marcus:'sit'},m:{marcus:'fear'},g:{marcus:'worry'}},
 {s:'His line is 41',pl:'close',who:['marcus'],close:'marcus',n:[['marcus','41',GOLD]],pose:{marcus:'sit'},m:{marcus:'fear'}},
 {s:'You have been collecting',pl:'close',who:['nova'],close:'nova',m:{nova:'worry'}},
 {s:'He looks as scared',pl:'close',who:['marcus'],close:'marcus',m:{marcus:'fear'},r:{marcus:[[.5,'tremble']]},pose:{marcus:'sit'}},
 {s:"You've never tried",pl:'close',cam:'push',who:['nova'],close:'nova',m:{nova:[[0,'worry'],[2,'evil']]}},
 {s:'Say it into the mic',pl:'close',who:['nova'],close:'nova',m:{nova:'evil'},g:{nova:'point'}},
 {s:'600 people would pay',pl:'wide',cam:'pull',who:['nova'],pos:{nova:[0,5]},crowd:{x:[-6,6],z:[9,15],n:48,blurFar:10},tag:['nova','EARLY DISMISSAL',-150,-250],m:{nova:'evil'}},
 {s:'A standing ovation',pl:'wide',cam:'push',who:['nova'],pos:{nova:[0,5]},crowd:{x:[-6,6],z:[9,15],n:48,blurFar:10},fx:[[.6,'confetti',{}]],m:{nova:'smug'}},
 {s:'However long you',pl:'close',who:['nova'],close:'nova',m:{nova:[[0,'smug'],[.8,'worry']]}},
 {s:'You look out across',pl:'mid',cam:'panL',who:['nova'],pos:{nova:[0,5.4]},m:{nova:'worry'}},
 {s:'Then you look up',pl:'close',cam:'push',who:['nova'],close:'nova',m:{nova:'wow'},fx:[[.5,'exclaim',{target:'nova'}]]},
 {s:'Your mom is in the third',pl:'mid',cam:'push',who:['mom','gran'],pos:{mom:[-1.2,5.4],gran:[1.6,5.6]},m:{mom:'joy',gran:'joy'}},
 {s:'She',pl:'mid',cam:'push',who:['mom'],pos:{mom:[0,5.4]},g:{mom:'phone'},prop:{mom:'phone'},m:{mom:'joy'}},
 {s:'She took the afternoon',pl:'close',who:['mom'],close:'mom',m:{mom:'love'},fx:[[.8,'hearts',{target:'mom'}]]},
 {s:"You didn't even tell",pl:'close',who:['nova'],close:'nova',m:{nova:'wow'}},
 {s:'Gran has a tiny',pl:'mid',cam:'push',who:['gran','mom'],pos:{gran:[1,5.4],mom:[-1.8,5.6]},g:{gran:'wave'},m:{gran:'joy',mom:'joy'}},
 {s:'Their lines',pl:'mid',cam:'pull',who:['mom','gran'],pos:{mom:[-1.4,5.4],gran:[1.6,5.6]},n:[['mom','—','#cfd2d8'],['gran','—','#cfd2d8']],m:{mom:'love',gran:'love'}},
 {s:'Nobody in that whole',pl:'wide',cam:'pull',who:['nova'],pos:{nova:[0,5]},crowd:{x:[-6,6],z:[9,15],n:48,blurFar:10},m:{nova:'calm'}},
 {s:'You do the math again',pl:'close',who:['nova'],close:'nova',th:['nova','2,160'],m:{nova:'worry'}},
 {s:'You lean toward the micro',pl:'mid',cam:'push',who:['nova'],pos:{nova:[0,5.4]},m:{nova:'calm'},r:{nova:[[.4,'lean']]}},
 {s:"Everybody's paid",pl:'close',cam:'punch',who:['nova'],close:'nova',q:[['nova',"Everybody's paid."]],m:{nova:'calm'},fx:[[.6,'flash',{}]]},
 {s:'The gold goes out',pl:'wide',cam:'pull',who:['nova','kidA','kidB','kidC'],pos:{nova:[0,5],kidA:[-3,7.4],kidB:[0,8],kidC:[3,7.4]},crowd:{x:[-6,6],z:[10,15],n:40,blurFar:10},n:[['kidA','7',GOLD,0,1.2],['kidB','12',GOLD,.3,1.6],['kidC','3',GOLD,.6,2]],m:{nova:'wow'}},
 {s:"Marcus's number",pl:'mid',cam:'push',who:['marcus'],pos:{marcus:[0,5.4]},pose:{marcus:'sit'},n:[['marcus','41',GOLD,0,1.4],['marcus','12',GOLD,1.4,2.8]],m:{marcus:'fear'}},
 {s:'then nothing',pl:'wide',cam:'pull',who:['marcus','nova'],pos:{marcus:[2,6.4],nova:[-2,6.4]},pose:{marcus:'sit'},crowd:{x:[-6,6],z:[10,15],n:36,blurFar:10},m:{marcus:'worry',nova:'wow'}},
 {s:'You see 600 faces',pl:'close',who:['nova'],close:'nova',m:{nova:'wow'}},
 {s:'And for the first time since',pl:'wide',cam:'pull',who:['nova'],pos:{nova:[0,5]},crowd:{x:[-6,6],z:[9,15],n:48,blurFar:10},fx:[[.5,'sparkles',{}]],m:{nova:'joy'}},
 {s:'You never see another',pl:'close',who:['nova'],close:'nova',m:{nova:'calm'}},
 {s:'You walk off the stage',pl:'wide',cam:'track',who:['nova'],pos:{nova:[-2,6.4]},mv:{nova:[4,6.4]},g:{nova:'pocket'},m:{nova:'smug'}},
 {s:'Marcus is waiting',pl:'mid',cam:'push',who:['marcus','nova'],pos:{marcus:[1.8,5.6],nova:[-1.6,5.6]},q:[['marcus','I need to say something.']],m:{marcus:'fear',nova:'worry'}},
 {s:'He walks to the micro',pl:'wide',cam:'track',who:['marcus'],pos:{marcus:[-3,6.4]},mv:{marcus:[2,6.4]},m:{marcus:'fear'},crowd:{x:[-6,6],z:[10,15],n:30,blurFar:10}},
 {s:'His legs shake',pl:'mid',cam:'push',who:['marcus'],pos:{marcus:[0,5.4]},m:{marcus:'fear'},r:{marcus:[[.2,'tremble']]}},
 {s:'The slides in',pl:'close',who:['marcus'],close:'marcus',q:[['marcus',"The slides in Ms. Ferrell's class. I didn't make them. Nova did."]],m:{marcus:'worry'}},
 {s:'Everyone claps',pl:'wide',cam:'push',who:['kidA','kidB','nova'],pos:{kidA:[-3,6.8],kidB:[3,7],nova:[0,6.4]},g:{kidA:'clap',kidB:'clap'},m:{kidA:'joy',kidB:'joy',nova:'shy'},crowd:{x:[-6,6],z:[10,15],n:30,blurFar:10}},
 {s:'And then the right one',pl:'close',who:['nova'],close:'nova',m:{nova:'shy'},fx:[[.3,'sparkles',{target:'nova'}],[1,'hearts',{target:'nova'}]]},
 {s:'Nobody told him',pl:'close',who:['marcus'],close:'marcus',m:{marcus:'calm'}},
 {s:'You check above',pl:'mid',cam:'pull',who:['marcus','nova'],pos:{marcus:[1.6,5.6],nova:[-1.6,5.6]},m:{marcus:'shy',nova:'wow'}},
 {s:'You will never know',pl:'close',cam:'hold',who:['nova'],close:'nova',m:{nova:'sad'}},
 {s:'Dev is at your lunch',pl:'wide',cam:'push',who:['dev','nova'],pos:{dev:[-4,6.6],nova:[1.4,6.4]},mv:{dev:[-1,6.4]},pose:{nova:'sit'},m:{dev:'calm',nova:'worry'},prop:{dev:'book'}},
 {s:"You don't ask",pl:'close',who:['nova'],close:'nova',m:{nova:'calm'}},
 {s:"you'll never know who owes",pl:'wide',cam:'panR',who:['nova','dev'],pos:{nova:[-2.4,6.6],dev:[-.4,6.6]},pose:{nova:'sit',dev:'sit'},crowd:{x:[-6,6],z:[9,13],n:14,blurFar:8},m:{nova:'calm'}},
 {s:"You'll never know who isn't",pl:'mid',cam:'push',who:['nova','dev'],pos:{nova:[-1.8,5.6],dev:[1.8,5.6]},pose:{nova:'sit',dev:'sit'},m:{nova:'worry',dev:'calm'},g:{nova:'think'}},
 {s:'And you decide',pl:'close',cam:'push',who:['nova'],close:'nova',m:{nova:'joy'}},
 {s:'Jules is on the bench',pl:'wide',cam:'push',who:['jules','nova'],pos:{jules:[-1.2,6.6],nova:[3.4,6.8]},mv:{nova:[1.2,6.6]},pose:{jules:'sit'},m:{jules:'sad',nova:'worry'}},
 {s:'You sit down and hand',pl:'mid',cam:'push',who:['jules','nova'],pos:{jules:[-1.6,5.6],nova:[1.6,5.6]},pose:{jules:'sit',nova:'sit'},g:{nova:'money'},prop:{nova:'book'},m:{jules:'worry',nova:'calm'}},
 {s:'Keep it',pl:'close',who:['nova'],close:'nova',q:[['nova',"Keep it. That's 31 things. I know. I wasn't counting."]],m:{nova:'worry'},pose:{nova:'sit'}},
 {s:'She raises an eyebrow',pl:'mid',cam:'panR',who:['jules','nova'],pos:{jules:[-1.6,5.6],nova:[1.6,5.6]},pose:{jules:'sit',nova:'sit'},q:[['jules','You were.'],['nova','Yeah, you say. I was.']].slice(0,1).concat([['nova','I was.']]),m:{jules:'smug',nova:'shy'}},
 {s:'I stopped',pl:'close',who:['nova','jules'],close:'nova',q:[['nova','I stopped.']],m:{nova:'calm'},pose:{nova:'sit'}},
 {s:'Then she takes',pl:'close',cam:'push',who:['jules','nova'],close:'jules',g:{jules:'thumbsUp'},m:{jules:'love'},pose:{jules:'sit'}},
 {s:'she gives you a gummy',pl:'mid',cam:'push',set:'cafeteria',who:['jules','nova'],pos:{jules:[-1.6,5.6],nova:[1.6,5.6]},g:{jules:'money'},prop:{jules:'money'},m:{jules:'joy',nova:'joy'},fx:[[1,'hearts',{target:'jules'}]]},
 {s:"You can't tell if",pl:'close',cam:'push',who:['nova'],close:'nova',m:{nova:'love'},th:['nova','Paying me back… or just giving?'],fx:[[1.4,'sparkles',{target:'nova'}]]},
 {s:"That night, Poppy's",pl:'mid',cam:'push',who:['nova'],pos:{nova:[-2,5.6]},mv:{nova:[0,5.6]},m:{nova:'calm'}},
 {s:'No accountants is still',ins:{type:'note',lines:['NO','ACCOUNTANTS'],cross:true},cam:'push'},
 {s:'You knock on the frame',pl:'mid',cam:'push',who:['poppy','nova'],pos:{poppy:[1.8,5.6],nova:[-1.8,5.6]},m:{poppy:'calm',nova:'shy'},g:{nova:'wave'}},
 {s:"And you can't see it",pl:'wide',cam:'pull',who:['poppy','nova'],pos:{poppy:[2,6.4],nova:[-1.6,6.4]},pose:{nova:'floor'},m:{nova:'calm',poppy:'calm'}},
 {s:'You promise not',pl:'close',who:['nova'],close:'nova',m:{nova:'calm'},pose:{nova:'floor'}},
 {s:'She watches you',pl:'close',cam:'hold',who:['poppy'],close:'poppy',m:{poppy:'calm'}},
 {s:'Then she tells you',pl:'mid',cam:'push',who:['poppy','nova'],pos:{poppy:[1.8,5.6],nova:[-1.8,5.6]},pose:{nova:'floor'},g:{poppy:'talk'},sp:'poppy',m:{poppy:'shy',nova:'love'},fx:[[1.8,'hearts',{target:'poppy'}]]},
 {s:'On Tuesday',pl:'close',cam:'push',who:['nova'],close:'nova',m:{nova:'sleepy'},title:'6:10 AM',fx:[[.2,'zzz',{target:'nova'}]]},
 {s:'You make coffee',pl:'mid',cam:'push',who:['nova'],pos:{nova:[0,5.4]},g:{nova:'coffee'},prop:{nova:'coffee'},m:{nova:'worry'},r:{nova:[[2.4,'flinch']]},fx:[[2.4,'exclaim',{target:'nova'}]]},
 {s:'You carry the mug',pl:'wide',cam:'track',who:['nova'],pos:{nova:[-4,6.4]},mv:{nova:[3,6.4]},prop:{nova:'coffee'},g:{nova:'coffee'},m:{nova:'shy'}},
 {s:'She sits up',pl:'mid',cam:'push',who:['mom','nova'],pos:{mom:[1.6,5.6],nova:[-1.8,5.6]},poses:{mom:[[0,'lie'],[.6,'sit']]},m:{mom:'sleepy',nova:'shy'},prop:{nova:'coffee'}},
 {s:'What did I do',pl:'close',who:['mom'],close:'mom',q:[['mom','What did I do to deserve this?']],m:{mom:'wow'}},
 {s:'About 2,160',pl:'mid',cam:'pull',who:['mom','nova'],pos:{mom:[1.6,5.6],nova:[-1.8,5.6]},q:[['nova','About 2,160 rides,']],tag:['nova','2,160 RIDES',130,-250],m:{nova:'love',mom:'worry'}},
 {s:'She holds your face',pl:'close',cam:'push',who:['mom','nova'],close:'mom',q:[['mom',"I'll take it."]],g:{mom:'hug'},m:{mom:'love'},fx:[[1.2,'hearts',{target:'mom'}]]},
 {s:"there's a new group",pl:'wide',cam:'push',who:['marcus','nova','ferrell','kid1'],pos:{marcus:[1.8,6.6],nova:[-1.8,6.6],ferrell:[0,8.2],kid1:[3.6,7]},pose:{nova:'sit',marcus:'sit'},m:{nova:'calm',marcus:'calm'},title:'SEPTEMBER'},
 {s:'Ms. Ferrell hands',pl:'mid',cam:'push',who:['ferrell','nova'],pos:{ferrell:[1.4,5.6],nova:[-1.8,5.6]},pose:{nova:'sit'},g:{ferrell:'point'},m:{ferrell:'joy'}},
 {s:'Marcus slides',pl:'mid',cam:'panL',who:['marcus','nova'],pos:{marcus:[1.8,5.6],nova:[-1.8,5.6]},pose:{marcus:'sit',nova:'sit'},g:{marcus:'book'},prop:{marcus:'book'},m:{marcus:'calm'}},
 {s:'You slide yours back',pl:'close',who:['nova','marcus'],close:'nova',pose:{nova:'sit'},g:{nova:'book'},prop:{nova:'book'},m:{nova:'calm'}},
 {s:'He takes a long look',pl:'close',cam:'push',who:['marcus'],close:'marcus',pose:{marcus:'sit'},m:{marcus:'calm'},g:{marcus:'think'}},
 {s:"He doesn't take your name",pl:'mid',cam:'push',who:['marcus','nova'],pos:{marcus:[1.8,5.6],nova:[-1.8,5.6]},pose:{marcus:'sit',nova:'sit'},m:{marcus:'joy',nova:'wow'}},
 {s:'In front of the class',pl:'mid',cam:'pull',who:['marcus','nova','ferrell'],pos:{marcus:[0.6,5.6],nova:[-2.2,5.6],ferrell:[3,6.4]},g:{marcus:'point'},m:{marcus:'joy',nova:'shy'}},
 {s:'Nova did every',pl:'mid',cam:'push',who:['marcus','nova'],pos:{marcus:[1.8,5.6],nova:[-1.8,5.6]},q:[['marcus','Nova did every one of these. Thanks for the notes, Nova.'],['nova','Anytime.']],m:{marcus:'joy',nova:'joy'},g:{marcus:'thumbsUp'},crowd:{x:[-5,5],z:[9,12],n:8,blurFar:6},fx:[[3.2,'sparkles',{target:'nova'}]]},
 {s:"You don't look above",pl:'close',cam:'hold',who:['nova'],close:'nova',m:{nova:'joy'}},
 {s:'And sometimes, late',pl:'mid',cam:'push',who:['nova'],pos:{nova:[0,5.4]},m:{nova:'worry'},g:{nova:'think'}},
 {s:'you still wonder',pl:'close',cam:'push',who:['nova'],close:'nova',m:{nova:'worry'},n:[['nova','?',GOLD]]},
 {s:'would you want',pl:'wide',cam:'pull',who:['nova','marcus','ferrell','kid1'],pos:{nova:[-1.2,6.6],marcus:[1.8,6.6],ferrell:[0,8.2],kid1:[3.6,7]},pose:{nova:'sit'},n:[['nova','?',GOLD]],m:{nova:'worry',marcus:'joy'},crowd:{x:[-5,5],z:[9,12],n:8,blurFar:6}},
];

// ---- привязка правок к шотам ----
const spec=new Array(S.length).fill(null);
let cursor=0;
for(const o of O){
 let k=-1;for(let i=cursor;i<S.length;i++){if(S[i].text.includes(o.s)){k=i;break}}
 if(k<0){console.error('НЕ НАЙДЕН якорь:',o.s,'(после шота',cursor,')');continue}
 spec[k]=o;cursor=k+1;
}
// сцены → индекс
const scIdx=[];{let c=0;for(const sc of SC){let k=-1;for(let i=c;i<S.length;i++){if(S[i].text.includes(sc[0])){k=i;break}}if(k<0){console.error('НЕТ сцены:',sc[0]);continue}scIdx.push([k,sc]);c=k}}
scIdx.sort((a,b)=>a[0]-b[0]);
const sceneOf=k=>{let r=scIdx[0][1];for(const [i,sc] of scIdx){if(i<=k)r=sc;else break}return r};

// ---- настроения по словам для шотов без правок ----
const MOOD=[[/scared|panic|afraid/i,'fear'],[/smile|laugh|best|win|joy|cheer/i,'joy'],[/quiet|alone|empty|never|nobody/i,'sad'],[/red|blush/i,'shy'],[/angry|loud/i,'angry'],[/confus|worry|wonder/i,'worry']];
const camSeq=['push','push','pull','push','panR','push','push','pull','panL','push','push','punch'];
const planSeq=['mid','close','wide','mid','over','close','mid','wide'];
let lastCam=[];

const shots=[];
const T=(a)=>+a.toFixed(2);
S.forEach((sh,k)=>{
 const sc=sceneOf(k),o=spec[k]||{};
 const dur=sh.t1-sh.t0;
 const out={};
 if(k>0)out.w=sh.w;
 if(o.ins){Object.assign(out,{insert:o.ins,camera:{move:o.cam||'push'}});shots.push(out);return}
 let who=o.who||sc[2].slice(0,2);
 const set=o.set||sc[1];
 out.set=set;out.amb=sc[3];
 let pl=o.pl||planSeq[k%planSeq.length];
 let cm=o.cam||camSeq[k%camSeq.length];if(cm==='hold'&&dur>3.6)cm='push';
 const pos={};
 const defPos=(n,i)=>{ if(n===1)return[0,5.4]; const w=pl==='wide'?2.2:1.8; const z=pl==='wide'?6.8:5.6; return[(-1+2*i/(n-1))*w*1.0,z]};
 const focusId=o.close||who[0];let oi=0;
 who.forEach((id,i)=>{
  if(o.pos&&o.pos[id]){const p=o.pos[id];pos[id]=[pl==='wide'?p[0]*.9:p[0]*.7,p[1]]}
  else if((pl==='close'||pl==='over')&&who.length>0){ if(id===focusId)pos[id]=[0.2,5.2]; else {pos[id]=[(oi%2?-1:1)*(2.8+0.8*Math.floor(oi/2)),5.6];oi++} }
  else pos[id]=defPos(who.length,i)});
 const NARROW={hallway:2.3,lockerRoom:2.6};const lim=NARROW[set];
 if(lim)for(const id in pos)pos[id]=[Math.max(-lim,Math.min(lim,pos[id][0])),pos[id][1]];
 const dz=SETZ[set]||0;for(const id in pos)pos[id]=[pos[id][0],+(pos[id][1]+dz).toFixed(2)];
 // перемещения тоже сдвигаем по z
 if(o.mv){o.mvz={};for(const id in o.mv){let x=o.mv[id][0]*(pl==='wide'?.9:.7);if(lim)x=Math.max(-lim,Math.min(lim,x));o.mvz[id]=[x,o.mv[id][1]+dz]}}
 // говорящие
 const talk={};
 const bub=[];
 (o.q||[]).forEach(([id,text])=>{
   const r=findSeq(text.replace(/[….]+$/,'').replace(/'/g,"'"),sh.i0,sh.i1);
   let a,b;if(r){a=r[0];b=r[1]}else{ // запасной вариант: весь шот
     console.error('цитата не найдена в шоте',k,':',text,'|',sh.text);a=sh.i0;b=sh.i1}
   const t0=Math.max(0,words[a].start-sh.t0-.05),t1=words[b].end-sh.t0+.15;
   (talk[id]=talk[id]||[]).push([T(t0),T(t1)]);
   bub.push([T(t0),T(t1),'bubble','',{actor:id}]); // пустой пузырь → слова в такт голосу
 });
 if(o.sp&&!o.q)talk[o.sp]=[[0,T(dur)]];
 const mood=id=>{const m=o.m&&o.m[id];if(m)return Array.isArray(m)?m:[[0,m]];
   let mm='calm';for(const [re,mo] of MOOD)if(re.test(sh.text)){mm=mo;break}return[[0,id==='nova'?(mm==='calm'?'calm':mm):mm]]};
 const actors=who.map((id,i)=>{
  const a={id,char:CH[id],at:pos[id],moods:mood(id)};
  if(o.g&&o.g[id])a.gestures=Array.isArray(o.g[id])?o.g[id]:[[0.2,o.g[id]]];
  else if(talk[id])a.gestures=[[0.1,'talk']];
  if(o.r&&o.r[id])a.reacts=o.r[id];
  if(o.mvz&&o.mvz[id])a.moves=[{t0:0.1,t1:T(Math.max(1,dur-.2)),to:o.mvz[id]}];
  if(talk[id])a.talk=talk[id];
  if(o.pose&&o.pose[id])a.pose=o.pose[id];
  if(o.poses&&o.poses[id])a.poses=o.poses[id];
  if(o.prop&&o.prop[id])a.prop=o.prop[id];
  if(o.facing&&o.facing[id])a.facing=o.facing[id];
  if(o.face&&o.face[id]===-1)a.flip=true;
  // автоходьба для оживления: часть шотов wide/mid — персонаж проходит 0.9–1.4 м
  if(!a.moves&&!a.pose&&!a.poses&&!talk[id]&&(pl==='wide'||pl==='mid')&&dur>2.4&&cm!=='hold'&&((k+i)%3===0)&&!o.ins){
    const dx=(a.at[0]>0?-1:1)*(pl==='wide'?1.4:.9);const L2=lim||2.8;const nx=Math.max(-L2,Math.min(L2,a.at[0]+dx));
    a.moves=[{t0:.25,t1:T(Math.max(1.4,dur-.35)),to:[+nx.toFixed(2),a.at[1]]}];a.autoFace=true;}
  // «живость»: если у актёра нет действия — лёгкое движение
  if(!a.gestures&&!a.moves&&!a.pose&&!a.poses&&!a.reacts){a.reacts=[[T(Math.min(.8,dur*.3)),i%2?'nod':'lean']]}
  return a;});
 out.actors=actors;
 // камера
 const cam={move:cm};
 if(o.mv&&Object.keys(o.mv).length&&cm!=='hold'){cam.move=cm==='push'||cm==='pull'?'track':cm;cam.follow=Object.keys(o.mv)[0];}
 if(pl==='close'||pl==='over'){out.close=o.close||who[0];if(pl==='close'){cam.bgBlur=3}}
 out.camera=cam;
 if(o.fg)out.fgHeads=o.fg;else if(pl==='over'&&!o.fg)out.fgHeads=[[-3.2,2.4]];
 if(o.crowd){out.crowd={...o.crowd};if(lim)out.crowd.x=[-(lim-.4),lim-.4]}
 // тексты
 const texts=[...bub];
 if(o.n)o.n.forEach(([id,text,color,t0,t1])=>{texts.push([t0!=null?t0:.15,t1!=null?t1:T(dur-.05),'neon',text,{actor:id,color}])});
 if(o.th)texts.push([.15,T(Math.max(1,dur-.1)),'thought',o.th[1],{actor:o.th[0]}]);
 if(o.tag){const [id,text,dx,dy]=o.tag;texts.push([.2,T(Math.max(1,dur-.1)),'tag',text,{actor:id,dx,dy}])}
 if(o.title)texts.push([.1,T(Math.max(1.2,dur-.05)),'title',o.title,{y:210,color:GOLD}]);
 if(texts.length)out.texts=texts;
 if(o.fx)out.fx=o.fx.filter(f=>f.length);
 shots.push(out);
});

const total=words[words.length-1].end;
const proj={title:'debt',fps:30,voice:'voice.mp3',voiceOffset:0,
 cta:{name:'What If',at:[130,-18]},
 music:[[132,160,'mystery'],[262,285,'sad'],[372,398,'sad'],[438,500,'sad'],[538,545,'sad'],[587,641,'epic'],[700,760,'romantic']],
 shots};
fs.writeFileSync('project.js','// Сгенерировано build.js — правь build.js, не этот файл.\nconst words=require(\'./words.json\').words;\nconst P='+JSON.stringify(proj)+';\nP.words=words;\nmodule.exports=P;\n');
console.log('шотов',shots.length,'правок',spec.filter(Boolean).length,'из',O.length);
if(process.env.SCENES){scIdx.forEach(([k,sc])=>console.log(k,Math.round(S[k].t0*30)+10,sc[1],S[k].text.slice(0,40)))}
