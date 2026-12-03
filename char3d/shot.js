const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const srv=http.createServer((q,s)=>{const f=path.join(__dirname,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.statusCode=404;return s.end()}s.setHeader('Content-Type',f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream');s.end(d)})}).listen(8765);
(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium',args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});const p=await b.newPage({viewport:{width:1280,height:1280}});
p.on('console',m=>console.log('console:',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
const jobs=JSON.parse(process.argv[2]);
for(const [name,qs] of jobs){await p.goto('http://localhost:8765/'+(process.env.PG||'hero.html')+'?'+qs);await p.waitForFunction('window.READY',null,{timeout:60000});await p.locator('canvas').screenshot({path:'out/'+name+'.png'});console.log('ok',name);}
await b.close();srv.close();})();
