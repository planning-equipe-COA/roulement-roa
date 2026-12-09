import os, sys
DEV=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import openpyxl, re, json, sys
FILES = {
 2020:('7a843c6c-12_de_c_20.xlsx',"DEC 20 "),
 2021:('1d40e435-12._de_c_21.xlsx',"DEC 21 "),
 2022:('ee009d99-12._de_cembre_22.xlsx',"déc 22 en cours"),
 2023:('f486b833-12._de_cembre_23.xlsx',"dec 23 "),
 2024:('d8f4b4f3-12._De_cembre_24.xlsx',"DEC 2024 EN COURS"),
 2025:("9f8bc7ee-12._De_cembre_25.xlsx","TS DEC 2025 absence Blanckaert"),
 2026:('95e4c948-12._De_cembre_2026.xlsm',sys.argv[1] if len(sys.argv)>1 else "DEC 2026 PLANIFIE New TS ROA"),
 2027:('684099b9-12_-_De_cembre_2027.xlsm',"DECEMBRE 2027 THEORIQUE"),
}
def parse(year, f, sh):
    ws = openpyxl.load_workbook(os.path.join(DEV,'data','')+f, data_only=True)[sh]
    rows = list(ws.iter_rows(values_only=True))
    blocks=[]
    i=0
    while i < len(rows):
        r = rows[i]
        ints = [(j,v) for j,v in enumerate(r) if isinstance(v,(int,float)) and j>0 and j<130 and not isinstance(v,bool)]
        # header row: contains 24,25,31,1 in sequence
        vals=[v for _,v in ints]
        if 24 in vals and 25 in vals and len(ints)>=20:
            colmap={}; mon=12
            prev=0
            for j,v in ints:
                v=int(v)
                if prev and not (v==prev+1 or (v==1 and prev>=28)): break
                if prev and v==1: mon=1
                prev=v
                colmap[j]=(mon,v)
            # restrict to sequence region
            members=[]
            k=i+1
            while k < len(rows):
                nm = rows[k][0]
                if nm is None or str(nm).strip()=='' or str(nm).strip().lower().startswith('contr'): break
                codes={}
                for j,(m,d) in colmap.items():
                    c = rows[k][j] if j < len(rows[k]) else None
                    codes[f"{m:02d}-{d:02d}"] = (str(c).strip().upper() if c is not None else '')
                members.append((str(nm).strip(), codes))
                k+=1
            blocks.append(members)
            i=k
        else: i+=1
    return blocks
if __name__=='__main__':
    for y,(f,sh) in FILES.items():
        b = parse(y,f,sh)
        print('=====',y,sh,'blocks',len(b))
        for bi,mem in enumerate(b):
            print(' block',bi)
            for nm,c in mem:
                print('   %-24s'%nm, ' '.join(c.get(k,'?') or '.' for k in ['12-24','12-25','12-31','01-01']))
