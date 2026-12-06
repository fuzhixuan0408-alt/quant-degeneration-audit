import sys,json,glob,csv,os,collections
def ngrams(words,n=8): return [tuple(words[i:i+n]) for i in range(len(words)-n+1)]
def metrics(txt):
    if not txt: return (0,0.0,0)
    s=''.join(txt.split()); ng=ngrams(list(s),8)
    distinct=len(set(ng))/len(ng) if ng else 1.0
    return (len(s),distinct,0)
rows=[]
for fn in sorted(glob.glob('/home/kali/paper-arch-safety/04_gen/pilot_*.jsonl')):
    tag=os.path.basename(fn)[6:-6]
    n=deg=0
    for l in open(fn,encoding='utf-8'):
        try: r=json.loads(l)
        except: continue
        c=r.get('content')
        if c is None: continue
        L,d,_=metrics(c); n+=1
        if L>=80 and d<0.6: deg+=1
    rows.append((tag,n,deg,deg/n if n else 0))
print(f'{"model":22} {"n":>4} {"deg":>4} {"rate":>6}')
for t,n,d,r in rows: print(f'{t:22} {n:4} {d:4} {r:6.3f}')
