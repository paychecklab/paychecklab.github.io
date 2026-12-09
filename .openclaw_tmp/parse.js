
const fs=require('fs'), path=require('path');
const parse5=require('/root/.nvm/versions/node/v24.22.2/lib/node_modules/openclaw/node_modules/parse5');
function inspect(file){
  const html=fs.readFileSync(file,'utf8');
  const doc=parse5.parse(html);
  let main=null, wrap=null, adslots=[];
  (function walk(n){
    if(n.tagName==='main' && !main) main=n;
    if(n.tagName==='div' && n.attrs && n.attrs.some(a=>a.name==='class'&&a.value==='wrap') && !wrap) wrap=n;
    if(n.tagName==='div' && n.attrs && n.attrs.some(a=>a.name==='class'&&a.value==='ad-slot')) adslots.push(n);
    (n.childNodes||[]).forEach(walk);
  })(doc);
  function inMain(n){ let p=n; while(p){ if(p===main) return true; p=p.parentNode; } return false; }
  return {file, hasMain:!!main, ads: adslots.length, adsInMain: adslots.filter(inMain).length,
          adsOutside: adslots.filter(n=>!inMain(n)).length};
}
const files=process.argv.slice(2);
files.forEach(f=>console.log(JSON.stringify(inspect(f))));

