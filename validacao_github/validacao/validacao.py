"""Validação do seed do NutriDisco.
Uso: python3 -I validacao.py seed_nutridisco.sql tabela_sesai_peso.csv pasta_saida
(1) Peso: seed x tabelas SESAI (escore -3, -2, +2), 60 meses x 2 sexos.
(2) Integridade estrutural das 240 linhas de referência.
(3) Fronteiras: regra do app (> +2 => elevado) x regra lida no disco físico
    (elevado quando o peso truncado a 0,1 kg supera o corte +2)."""
import re, csv, sys, math, json, os
seed_path, sesai_path, outdir = sys.argv[1:4]
os.makedirs(outdir, exist_ok=True)
seed = open(seed_path, encoding='utf-8').read()
ref = {}
for m in re.finditer(r"\('(PESO|ESTATURA)',\s*'([MF])',\s*(\d+),\s*([\d.]+),\s*([\d.]+),\s*([\d.]+|NULL)\)", seed):
    t,s,i,a,b,c = m.groups(); ref[(t,s,int(i))] = (float(a),float(b),None if c=='NULL' else float(c))
res = {'linhas_seed': len(ref)}
# (1) peso x SESAI
sesai = {}
with open(sesai_path, encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        sesai[(r['sexo'],int(r['idade_meses']))] = (float(r['escore_menos_3']),float(r['escore_menos_2']),float(r['escore_mais_2']))
dif = [(k, sesai[k], ref[('PESO',)+k]) for k in sorted(sesai) if sesai[k] != ref[('PESO',)+k]]
res['peso_linhas_comparadas'] = len(sesai); res['peso_divergencias'] = len(dif)
# (2) integridade
prob = []
for t in ('PESO','ESTATURA'):
    for s in 'MF':
        for i in range(60):
            a,b,c = ref[(t,s,i)]
            if not a < b: prob.append((t,s,i,'-3>=-2'))
            if c is not None and not b < c: prob.append((t,s,i,'-2>=+2'))
            if i:
                p = ref[(t,s,i-1)]
                if a < p[0] or b < p[1]: prob.append((t,s,i,'queda'))
                if (a,b) == p[:2]: prob.append((t,s,i,'igual ao mês anterior'))
res['integridade_ocorrencias'] = prob
# (3) fronteiras
def app_peso(p, r):
    if p < r[0]: return 'MUITO_BAIXO'
    if p < r[1]: return 'BAIXO'
    if r[2] is not None and p > r[2]: return 'ELEVADO'
    return 'ADEQUADO'
def disco_peso(p, r):  # disco: compara o peso truncado a 0,1 kg
    pt = math.floor(round(p*100)/10)/10
    if pt < r[0]: return 'MUITO_BAIXO'
    if pt < r[1]: return 'BAIXO'
    if pt > r[2]: return 'ELEVADO'
    return 'ADEQUADO'
n01 = d01 = n02 = d02 = 0; linhas = []
for (t,s,i),r in sorted(ref.items()):
    if t != 'PESO': continue
    lo = round(r[0]-0.5,2); hi = round(r[2]+0.5,2)
    k = int(round(lo*100)); df = []
    while k <= int(round(hi*100)):
        p = k/100
        a, d = app_peso(p,r), disco_peso(p,r)
        if k % 10 == 0:
            n01 += 1; d01 += (a != d)
        n02 += 1
        if a != d: df.append(p)
        k += 1
    d02 += len(df)
    linhas.append((s,i,r[2],len(df),(min(df) if df else ''),(max(df) if df else '')))
res.update({'fronteira_casos_0.1kg':n01,'fronteira_divergentes_0.1kg':d01,
            'fronteira_casos_0.01kg':n02,'fronteira_divergentes_0.01kg':d02})
with open(f'{outdir}/fronteira_peso_por_linha.csv','w',newline='',encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['sexo','idade_meses','escore_mais_2','n_pesos_divergentes_0.01kg','menor','maior']); w.writerows(linhas)
json.dump(res, open(f'{outdir}/resumo_validacao.json','w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
