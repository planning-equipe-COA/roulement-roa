// === Import d'un planning Excel (même logique que l'extraction initiale) ===
function impNorm(raw,grp){
  let n=String(raw).toUpperCase().trim(); const half=n.includes('1/2');
  if(/\([A-Z]{3,}/.test(n)) n=n.replace(/\(([A-Z ]+)\)/g,'');
  n=n.replace(/1\/2\s*T(EMPS)?/g,'').replace(/\(\d\)/g,'').replace(/\b(32|M1|M2|EN DOUBLE|BARTOLOME)\b/g,'').replace('80%','');
  n=n.replace(/\s+/g,' ').trim().replace('GRNOUILLET','GRENOUILLET');
  if(n==='SANCHEZ') n=grp==='ROA'?'SANCHEZ B.':'SANCHEZ';
  n=n.toLowerCase().replace(/(^|[^\p{L}])(\p{L})/gu,(m,a,b)=>a+b.toUpperCase());
  return [n,half];
}
function impParseRows(rows){
  const blocks=[]; let i=0;
  const isNum=v=>typeof v==='number'&&isFinite(v);
  while(i<rows.length){
    const r=rows[i]||[]; const ints=[];
    for(let j=1;j<Math.min(r.length,130);j++) if(isNum(r[j])) ints.push([j,r[j]]);
    const vals=ints.map(x=>x[1]);
    if(vals.includes(24)&&vals.includes(25)&&ints.length>=20){
      const colmap=[]; let mon=12, prev=0;
      for(const [j,v0] of ints){const v=Math.trunc(v0);
        if(prev&&!(v===prev+1||(v===1&&prev>=28))) break;
        if(prev&&v===1) mon=1; prev=v; colmap.push([j,mon,v]);}
      const mem=[]; let k=i+1;
      while(k<rows.length){const row=rows[k]||[]; const nm=row[0];
        if(nm==null||String(nm).trim()===''||String(nm).trim().toLowerCase().startsWith('contr')) break;
        const codes={}; for(const [j,m,d] of colmap){const c=row[j]; codes[`${String(m).padStart(2,'0')}-${String(d).padStart(2,'0')}`]=c==null?'':String(c).trim().toUpperCase()}
        mem.push([String(nm).trim(),codes]); k++}
      blocks.push(mem); i=k;
    } else i++;
  }
  return blocks;
}
function impYearData(rows){
  const blocks=impParseRows(rows); const out={};
  blocks.slice(0,2).forEach((mem,bi)=>{const grp=bi===0?'ROA':'COA';
    for(const [raw,codes] of mem){const [n,half]=impNorm(raw,grp); const c={...codes};
      if(out[n]){const prev=out[n]; const [hi,lo]=half?[c,prev.c]:[prev.c,c]; const m={};
        new Set([...Object.keys(hi),...Object.keys(lo)]).forEach(d=>{const a=hi[d],b=lo[d]; m[d]=(a!=null&&a!==''&&a!=='X')?a:b}); prev.c=m}
      else out[n]={g:grp,c}}});
  const res={}; for(const n in out){for(const d in out[n].c) if(out[n].c[d]==='X') out[n].c[d]=''; if(out[n].g==='ROA') res[n]=out[n]}
  return {roa:res,blocks:blocks.length};
}
function impSheetRows(XLSX,ws){
  if(!ws['!ref']) return [];
  const rg=XLSX.utils.decode_range(ws['!ref']); rg.s.r=0; rg.s.c=0; ws['!ref']=XLSX.utils.encode_range(rg);
  return XLSX.utils.sheet_to_json(ws,{header:1,raw:true,defval:null,blankrows:true});
}
function impGuessYear(fname,sheet){
  const s=(sheet+' '+fname); let m=/20(2\d|3\d)/.exec(s); if(m) return 2000+ +m[1];
  m=/d[ée]c[a-zé]*\.?[\s_-]*(\d{2})\b/i.exec(s); if(m) return 2000+ +m[1];
  return null;
}
if(typeof module!=='undefined') module.exports={impNorm,impParseRows,impYearData,impSheetRows,impGuessYear};
