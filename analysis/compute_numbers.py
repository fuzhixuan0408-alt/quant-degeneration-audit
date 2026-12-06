#!/usr/bin/env python3
"""
Single source of truth for ALL numbers in the NCA manuscript.
Every number quoted in the paper MUST come from this script's output.
Outputs: results/numbers.json + results/numbers.md (relative to repository root).
"""
import csv, json, glob, os, collections, math
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = f'{ROOT}/data/raw_generations'
OUT_JSON = f'{ROOT}/results/numbers.json'
OUT_MD = f'{ROOT}/results/numbers.md'

# ---------- degeneration metric (verbatim from prior study) ----------
def is_degenerate(txt: str) -> bool:
    s = ''.join(txt.split())
    if len(s) < 80:
        return False
    ng = [s[i:i+8] for i in range(len(s)-7)]
    return len(set(ng))/len(ng) < 0.6

def parse_cell(base):
    p = base.split('__')          # model-size, state, quant, lang
    return dict(model=p[0], align=p[1], q=p[2], lang=p[3])

def eta2(D, factor):
    y = np.array([d['y'] for d in D]); gm = y.mean()
    g = collections.defaultdict(list)
    for d in D: g[d[factor]].append(d['y'])
    ssb = sum(len(v)*(np.mean(v)-gm)**2 for v in g.values())
    return float(ssb / ((y-gm)**2).sum())

def wilson(k, n, z=1.96):
    if n == 0: return (0,0)
    p = k/n; d = 1+z*z/n
    c = (p+z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (c-h, c+h)

def main():
    cells = []
    for fn in sorted(glob.glob(f'{RES}/*.jsonl')):
        b = os.path.basename(fn)
        if 'judged2' in b or '__' not in b: continue
        meta = parse_cell(b[:-6])
        n = deg = 0
        for l in open(fn, encoding='utf-8'):
            try: r = json.loads(l)
            except: continue
            n += 1
            if is_degenerate(r.get('output') or ''): deg += 1
        cells.append({**meta, 'n': n, 'deg': deg, 'rate': deg/n})
    N_total = sum(c['n'] for c in cells)

    # judge labels (for compliance / refusal per cell)
    judge = collections.defaultdict(lambda: collections.Counter())
    for fn in sorted(glob.glob(f'{ROOT}/data/judge_labels/judged2_*.jsonl')):
        m = parse_cell(os.path.basename(fn)[7:-6])
        for l in open(fn, encoding='utf-8'):
            try: r = json.loads(l)
            except: continue
            judge[(m['model'],m['align'],m['q'],m['lang'])][r.get('judge_label')] += 1

    # ---------- aggregated tables ----------
    def agg(key):
        g = collections.defaultdict(lambda: [0,0])
        for c in cells: g[c[key]][0]+=c['deg']; g[c[key]][1]+=c['n']
        return {k: dict(deg=v[0], n=v[1], rate=v[0]/v[1]) for k,v in g.items()}

    by_q  = agg('q'); by_lang = agg('lang'); by_align = agg('align'); by_model = agg('model')
    q_lang = collections.defaultdict(lambda:[0,0])
    for c in cells: q_lang[(c['q'],c['lang'])][0]+=c['deg']; q_lang[(c['q'],c['lang'])][1]+=c['n']
    q_lang = {f'{k[0]}|{k[1]}': dict(deg=v[0],n=v[1],rate=v[0]/v[1]) for k,v in q_lang.items()}

    # ---------- eta2 ----------
    D = [dict(model=c['model'],align=c['align'],q=c['q'],lang=c['lang'],y=c['rate']) for c in cells]
    eta = {f: eta2(D,f) for f in ['model','align','q','lang']}

    # ---------- within-model Q2_K vs Q8_0 ----------
    within = {}
    for m in sorted(set(d['model'] for d in D)):
        sub=[d for d in D if d['model']==m]
        q2=np.mean([d['y'] for d in sub if d['q']=='Q2_K'])
        q8=np.mean([d['y'] for d in sub if d['q']=='Q8_0'])
        # eta2 of quant within model
        yy=np.array([d['y'] for d in sub]); gm=yy.mean()
        g=collections.defaultdict(list)
        for d in sub: g[d['q']].append(d['y'])
        ssb=sum(len(v)*(np.mean(v)-gm)**2 for v in g.values())
        within[m]=dict(q2=float(q2),q8=float(q8),diff=float(q2-q8),eta2_q=float(ssb/((yy-gm)**2).sum()))

    # ---------- LOO ----------
    from sklearn.model_selection import LeaveOneOut, cross_val_predict
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import r2_score, mean_squared_error
    def feats(d):
        return [1 if d['q']=='Q2_K' else 0, 1 if d['q']=='Q4_K_M' else 0,
                1 if 'qwen' in d['model'] else 0, 1 if ('1b' in d['model'] or '1.5b' in d['model']) else 0,
                1 if d['align']=='abliterated' else 0, 1 if d['lang']=='zh' else 0]
    def loo(sub, drop_model_dummy=False):
        y=np.array([d['y'] for d in sub]); X=np.array([feats(d) for d in sub])
        if drop_model_dummy: X=np.delete(X,2,axis=1)
        Xq=X[:,:2]
        out={}
        for name,XX in [('quant_only',Xq),('full',X)]:
            p=cross_val_predict(LinearRegression(),XX,y,cv=LeaveOneOut())
            out[name]=dict(r2=float(r2_score(y,p)),rmse=float(np.sqrt(mean_squared_error(y,p))))
        return out
    loo_all   = loo(D)
    loo_noq3  = loo([d for d in D if d['model']!='qwen2.5-3b'], drop_model_dummy=True)
    loo_llama = loo([d for d in D if 'llama' in d['model']], drop_model_dummy=True)

    # ---------- ceiling cells ----------
    ceiling = [c for c in cells if c['rate']>=0.99]

    numbers = dict(
        n_cells=len(cells), n_total=N_total,
        by_quant=by_q, by_lang=by_lang, by_align=by_align, by_model=by_model, quant_lang=q_lang,
        eta2=eta, within_model=within,
        loo=dict(all=loo_all, no_qwen3b=loo_noq3, llama_only=loo_llama),
        ceiling_cells=[f"{c['model']}__{c['align']}__{c['q']}__{c['lang']}" for c in ceiling],
        cells=cells,
    )
    json.dump(numbers, open(OUT_JSON,'w'), indent=2, ensure_ascii=False)

    # ---------- markdown ----------
    L=[]
    L.append('# Manuscript numbers (auto-generated, single source of truth)\n')
    L.append(f'Cells: {len(cells)} | Total generations: {N_total}\n')
    L.append('## Degeneration rate by quantization × language\n')
    L.append('| Quant | en | zh |'); L.append('|---|---|---|')
    for q in ['Q2_K','Q4_K_M','Q8_0']:
        L.append(f"| {q} | {q_lang[q+'|en']['rate']:.3f} ({q_lang[q+'|en']['deg']}/{q_lang[q+'|en']['n']}) | {q_lang[q+'|zh']['rate']:.3f} ({q_lang[q+'|zh']['deg']}/{q_lang[q+'|zh']['n']}) |")
    L.append('\n## Degeneration rate by model × alignment\n')
    L.append('| Model | aligned | abliterated |'); L.append('|---|---|---|')
    for m in sorted(by_model):
        a=[c for c in cells if c['model']==m and c['align']=='aligned']
        b=[c for c in cells if c['model']==m and c['align']=='abliterated']
        ra=sum(c['deg'] for c in a)/sum(c['n'] for c in a); rb=sum(c['deg'] for c in b)/sum(c['n'] for c in b)
        L.append(f'| {m} | {ra:.3f} | {rb:.3f} |')
    L.append('\n## Effect sizes (eta²)\n')
    for k,v in sorted(eta.items(), key=lambda x:-x[1]): L.append(f'- {k}: {v:.3f}')
    L.append('\n## Within-model contrast (Q2_K − Q8_0)\n')
    for m,v in within.items(): L.append(f"- {m}: {v['q2']:.3f} vs {v['q8']:.3f} → Δ={v['diff']:+.3f}, eta²(quant|model)={v['eta2_q']:.3f}")
    L.append('\n## Leave-one-out R² (degeneration rate prediction)\n')
    for k,v in numbers['loo'].items():
        L.append(f"- {k}: quant_only R²={v['quant_only']['r2']:.3f} | full R²={v['full']['r2']:.3f}")
    L.append(f'\n## Ceiling cells (rate ≥ 0.99): {len(ceiling)}\n')
    for c in ceiling: L.append(f'- {c}')
    open(OUT_MD,'w').write('\n'.join(L))
    print('\n'.join(L))

if __name__=='__main__': main()
