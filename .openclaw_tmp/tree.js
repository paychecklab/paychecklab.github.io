
const fs=require('fs');
const parse5=require('/root/.nvm/versions/node/v24.22.2/lib/node_modules/openclaw/node_modules/parse5');
const html=fs.readFileSync(process.argv[2],'utf8');
const doc=parse5.parse(html);
const out=[];
function walk(n,d){
  for(const c of (n.childNodes||[])){
    if(c.tagName){
      if(c.tagName==='div'||c.tagName==='main'||c.tagName==='section'||c.tagName==='header'){
        const cls=(c.attrs||[]).filter(a=>a.name==='class').map(a=>a.value).join('.');
        out.push(('  '.repeat(d))+c.tagName+(cls?('.'+cls):''));
        walk(c,d+1);
      } else {
        walk(c,d);
      }
    }
  }
}
walk(doc,0);
console.log(out.join('\n'));

