import re,glob,html,hashlib,json
alnum=lambda s: re.sub(r'[^a-z0-9 ]',' ',s.lower())
def maintext(f):
    s=open(f,encoding='utf-8',errors='ignore').read()
    m=re.search(r'(?s)<main>(.*?)</main>',s)
    if not m: return None,None
    b=re.sub(r'(?is)<script[^>]*>.*?</script>','',m.group(1))
    t=html.unescape(re.sub(r'(?s)<[^>]+>',' ',b))
    return re.sub(r'\s+',' ',t).strip(), s

files=sorted(glob.glob('*-salary-calculator/index.html'))
pages={f:maintext(f) for f in files}
# word counts
print('pages',len(pages))
for f,(t,s) in list(pages.items())[:1]:
    print('sample words',len(re.findall(r'[A-Za-z]{2,}',t)))

# 5-gram overlap between all pairs
def gram(t,n=5):
    w=re.findall(r'[a-z]{2,}',t.lower())
    return set(tuple(w[i:i+n]) for i in range(len(w)-n+1))
g={f:gram(t) for f,(t,s) in pages.items() if t}
fs=list(g)
worst=(0,None)
for i in range(len(fs)):
    for j in range(i+1,len(fs)):
        a,b=g[fs[i]],g[fs[j]]
        if not a or not b: continue
        inter=len(a&b); ov=inter/min(len(a),len(b))
        if ov>worst[0]: worst=(ov,(fs[i],fs[j]))
print('worst pair 5-gram overlap %.1f%%' % (worst[0]*100), worst[1])
print('avg overlap %.1f%%' % (sum(len(g[fs[i]]&g[fs[j]])/min(len(g[fs[i]]),len(g[fs[j]])) for i in range(len(fs)) for j in range(i+1,len(fs)))/(len(fs)*(len(fs)-1)/2)*100))
