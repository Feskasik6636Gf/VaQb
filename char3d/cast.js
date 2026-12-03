const {doll}=require('./doll.js');const {chromium}=require('playwright');const fs=require('fs');
const CAST={
 tema:{top:'#e3363e',pants:'#2f2a30',hair:'#7a4424',hairStyle:'messy',mood:'joy',shoe:'#e3363e'},
 aya:{top:'#efe3d2',top2:'offshoulder',pants:'#3a3f5c',hair:'#b24a24',hairStyle:'bun',lash:1,mood:'calm',iris:'#2f8a6a',shoe:'#fff'},
 grandpa:{top:'#5a6a86',pants:'#2e3340',hair:'#b9b9bd',hairStyle:'bald',glasses:1,mood:'angry',sweat:0,shoe:'#6a4a32'},
 mila:{top:'#8a5ac8',pants:'#f1ece4',hair:'#e8b24a',hairStyle:'bob',lash:1,mood:'shock',iris:'#3a8a5a',shoe:'#c8b8f0'},
 kai:{top:'#2f9a7a',pants:'#3a3a48',hair:'#2b2230',hairStyle:'beanie',beanie:'#3a78d8',mood:'sad',shoe:'#fff',sweat:1},
 wave:{top:'#e3363e',pants:'#2f2a30',hair:'#7a4424',hairStyle:'messy',mood:'joy',wave:1,shoe:'#e3363e'}
};
(async()=>{fs.mkdirSync('out/doll',{recursive:true});const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium',args:['--no-sandbox']});const p=await b.newPage({viewport:{width:800,height:1780}});
for(const [k,o] of Object.entries(CAST)){await p.setContent(`<body style="margin:0;background:transparent"><div style="width:800px">${doll(o).replace('width="400" height="890"','width="800" height="1780"')}</div></body>`);await p.screenshot({path:`out/doll/${k}.png`,omitBackground:true});}
await b.close();console.log('ok')})();
