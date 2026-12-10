"""Read-only audit of exported XLSX OOXML. No spreadsheet dependency."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parent
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def inspect(path):
    formulas={};errors=[];cells={}
    with ZipFile(path) as z:
        for name in z.namelist():
            if not (name.startswith('xl/worksheets/sheet') and name.endswith('.xml')):continue
            t=ET.fromstring(z.read(name));f={};vals={}
            for c in t.findall('.//m:c',NS):
                addr=c.attrib['r'];form=c.find('m:f',NS);v=c.find('m:v',NS)
                if form is not None:f[addr]=form.text
                if c.attrib.get('t')=='e':errors.append((name,addr,v.text if v is not None else 'error'))
                if v is not None:vals[addr]=v.text
            formulas[name]=f;cells[name]=vals
    return formulas,errors,cells
if __name__=='__main__':
    old,_,_=inspect(ROOT/'legacy/stage3/FIN360_Module3_Stage3_Master.xlsx');new,err,vals=inspect(ROOT/'FIN360_Module3_Final_Master.xlsx')
    mismatches=[(sh,c) for sh,cells in old.items() for c,f in cells.items() if new.get(sh,{}).get(c)!=f]
    if mismatches or err:raise RuntimeError(f'Workbook audit failed: {len(mismatches)} inherited formulas changed; errors: {err[:10]}')
    # Last sheet is dashboard; cached values are valid for supplied default config only.
    d=vals['xl/worksheets/sheet46.xml'];assert int(float(d['B17']))==960, d.get('B17')
    print(f'PASS: {sum(map(len,old.values()))} inherited formulas unchanged; {sum(map(len,new.values()))} total formulas; {len(new)} sheets; 960 cached reconciliation passes; zero stored formula errors.')
