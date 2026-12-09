import os, sys
DEV=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import openpyxl, json, datetime as dt, re, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
D=json.load(open(os.path.join(DEV,'holidays.json')))
files={2020:'7a843c6c-12_de_c_20.xlsx',2021:'1d40e435-12._de_c_21.xlsx',2022:'ee009d99-12._de_cembre_22.xlsx',2023:'f486b833-12._de_cembre_23.xlsx',2024:'d8f4b4f3-12._De_cembre_24.xlsx',2025:'9f8bc7ee-12._De_cembre_25.xlsx',2026:'95e4c948-12._De_cembre_2026.xlsm',2027:'684099b9-12_-_De_cembre_2027.xlsm',
       '2023-jan':'187a1ca4-01._janvier_24.xlsx'}
WD=['lu','ma','me','je','ve','sa','di']
def norm(raw):
    n=raw.upper().strip(); half='1/2' in n
    if re.search(r'\([A-Z]{3,}',n): n=re.sub(r'\([A-Z ]+\)','',n)
    n=re.sub(r'1/2\s*T(EMPS)?','',n); n=re.sub(r'\(\d\)','',n)
    n=re.sub(r'\b(32|M1|M2|EN DOUBLE|BARTOLOME)\b','',n).replace('80%','')
    n=re.sub(r'\s+',' ',n).strip().replace('GRNOUILLET','GRENOUILLET')
    if n=='SANCHEZ': n='SANCHEZ B.'
    return n.title(),half
tot_mis=0
for y,f in files.items():
    wb=openpyxl.load_workbook(os.path.join(DEV,'data','')+f,data_only=True); sh=wb.sheetnames[-1]; ws=wb[sh]
    rows=[list(r) for r in ws.iter_rows(values_only=True)]
    # header: first row with >=20 ints incl a run of consecutive days
    hi=None
    for i,r in enumerate(rows):
        ints=[(j,v) for j,v in enumerate(r) if isinstance(v,(int,float)) and not isinstance(v,bool) and 1<=v<=31 and j>0]
        if len(ints)>=20: hi=i;break
    r=rows[hi]; wdrow=rows[hi-1]
    # build date sequence
    ints=[(j,int(v)) for j,v in enumerate(r) if isinstance(v,(int,float)) and not isinstance(v,bool) and j>0]
    seq=[];prev=None
    for j,v in ints:
        if prev is not None and not (v==prev+1 or (v==1 and prev>=28)): break
        seq.append((j,v));prev=v
    Y=2023 if y=='2023-jan' else y
    m=1 if y=='2023-jan' else 12; yy=2024 if y=='2023-jan' else Y; dates=[]
    for j,v in seq:
        if dates and v==1 and dates[-1][1].day>=28: m=1; yy=Y+1
        dates.append((j,dt.date(yy,m,v)))
    # weekday check
    bad=[(d.isoformat(),wdrow[j]) for j,d in dates if isinstance(wdrow[j],str) and wdrow[j].strip().lower()[:2] in WD and WD[d.weekday()]!=wdrow[j].strip().lower()[:2]]
    # ROA block: rows after header until blank / Contrôle
    roa={};k=hi+1
    while k<len(rows) and rows[k][0] and not str(rows[k][0]).lower().startswith('contr'):
        nm,half=norm(str(rows[k][0])); codes={};subs={}
        for j,d in dates:
            key=d.strftime('%m-%d'); c=rows[k][j]; c=str(c).strip().upper() if c is not None else ''
            nxt=[jj for jj,_ in dates if jj>j]; lim=min(nxt) if nxt else j+4
            sub=[str(rows[k][jj]).strip().upper() for jj in range(j+1,min(j+4,lim)) if jj<len(rows[k]) and rows[k][jj] not in (None,'')]
            codes[key]=c; subs[key]=sub
        roa.setdefault(nm,[]).append((half,codes,subs,str(rows[k][0]).strip()))
        k+=1
    app=D['years']['2023' if y=='2023-jan' else str(y)]
    mis=[];subinfo=[]
    for nm,lst in roa.items():
        if nm not in app: mis.append(f'ROA absent de l\'appli: {nm}'); continue
        # merged expectation: half row wins
        for key in lst[0][1]:
            vals=[(h,c[key]) for h,c,_,_ in lst]
            hv=[c for h,c in vals if h and c not in ('','X')]; ov=[c for h,c in vals if not h and c not in ('','X')]
            exp=(hv or ov or [''])[0]
            got=app[nm]['c'].get(key,'<manquant>')
            if (got or '')!=exp: mis.append(f'{nm} {key}: fichier={exp!r} appli={got!r} (lignes: {[l[3] for l in lst]})')
            for h,c,s,raw in lst:
                diff=[x for x in s[key] if x!=c[key] and x not in ('X',)]
                if diff: subinfo.append(f'{raw} {key}: principal={c[key]!r} sous-col={s[key]}')
    extra=[n for n in app if n not in roa and y!='2023-jan']
    tot_mis+=len(mis)
    print(f"===== {y} · onglet « {sh} » · {dates[0][1]} → {dates[-1][1]} ({len(dates)} j) · ROA fichier={sorted(roa)}")
    print('   jours de semaine incohérents:',bad or 'aucun')
    print('   écarts appli/fichier:',len(mis)); [print('     ',x) for x in mis[:15]]
    if extra: print('   ROA dans l\'appli mais pas dans le fichier:',extra)
    print('   sous-colonnes avec un autre code:',len(subinfo)); [print('     ',x) for x in subinfo[:12]]
print('TOTAL écarts',tot_mis)
