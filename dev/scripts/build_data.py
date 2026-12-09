import os, sys
DEV=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import json, re, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parse import parse, FILES
VARIANTS = {2026:{'quatre':"DEC 2026 QUATRE Mi Temps",'planifie':"DEC 2026 PLANIFIE New TS ROA"}}
STATUS = {y:'réalisé' for y in range(2020,2026)}; STATUS[2026]='planifié'; STATUS[2027]='théorique'
DATES=['12-24','12-25','12-31','01-01']
WORK={'M','S','N','J','TN'}
def norm(raw, grp):
    n=raw.upper().strip()
    half = '1/2' in n
    n=re.sub(r'\(([A-Z ]+)\)','',n) if re.search(r'\([A-Z]{3,}',n) else n
    n=re.sub(r'1/2\s*T(EMPS)?','',n); n=re.sub(r'\(\d\)','',n)
    n=re.sub(r'\b(32|M1|M2|EN DOUBLE|BARTOLOME)\b','',n).replace('80%','')
    n=re.sub(r'\s+',' ',n).strip().replace('GRNOUILLET','GRENOUILLET')
    if n=='SANCHEZ': n = 'SANCHEZ B.' if grp=='ROA' else 'SANCHEZ'
    return n.title(), half
def year_data(y, sheet):
    f,_=FILES[y]
    blocks=parse(y,f,sheet)
    out={}
    for bi,mem in enumerate(blocks[:2]):
        grp='ROA' if bi==0 else 'COA'
        for raw,codes in mem:
            n,half=norm(raw,grp)
            c=dict(codes)
            if n in out:
                prev=out[n]
                hi,lo=(c,prev['c']) if half else (prev['c'],c)
                merged={}
                for d in set(hi)|set(lo):
                    a,b=hi.get(d),lo.get(d)
                    merged[d]= a if a not in (None,'','X') else b
                prev['c']=merged
            else:
                out[n]={'g':grp,'c':c}
    for n in out:
        for d in out[n]['c']:
            if out[n]['c'][d] in ('X',): out[n]['c'][d]=''
    return {n:v for n,v in out.items() if v['g']=='ROA'}
data={'years':{}, 'status':STATUS}
for y,(f,sh) in FILES.items():
    if y==2026:
        data['years']['2026']=year_data(2026,VARIANTS[2026]['quatre'])
        data['years']['2026p']=year_data(2026,VARIANTS[2026]['planifie'])
    else:
        data['years'][str(y)]=year_data(y,sh)
json.dump(data,open(os.path.join(DEV,'holidays.json'),'w'),ensure_ascii=False)
for y,d in data['years'].items():
    print(y, {g:sorted(n for n in d if d[n]['g']==g) for g in ('ROA','COA')})

# --- Jour de l'An 2024 : fichier de janvier 2024 (feuille validée), 1er bloc = ROA
import openpyxl
ws=openpyxl.load_workbook(os.path.join(DEV,'data','187a1ca4-01._janvier_24.xlsx'),data_only=True)['janv 24 validé']
assert ws['B4'].value==1
r=5
while ws.cell(r,1).value:
    n,_=norm(str(ws.cell(r,1).value),'ROA')
    if n in data['years']['2023']:
        for k in range(7):
            assert ws.cell(4,2+4*k).value==k+1
            data['years']['2023'][n]['c'][f'01-{k+1:02d}']=str(ws.cell(r,2+4*k).value or '').strip().upper()
    else: print('!! non trouvé',n)
    r+=1
json.dump(data,open(os.path.join(DEV,'holidays.json'),'w'),ensure_ascii=False)
print({n:{k:v['c'].get(k) for k in ['12-24','12-25','12-31','01-01','01-07']} for n,v in data['years']['2023'].items()})
import os;print('size',os.path.getsize(os.path.join(DEV,'holidays.json')))
