"""Download and extract the public DWP source (standard-library only)."""
import csv, pathlib, urllib.request, zipfile, xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).parent
DATA=ROOT/'data'
DATA.mkdir(exist_ok=True)
URL='https://assets.publishing.service.gov.uk/media/69b809619d8b52961a62b49a/children-in-low-income-families-local-area-statistics-2022-2025.ods'
FILE=DATA/'children-in-low-income-families-2022-2025.ods'
if not FILE.exists(): urllib.request.urlretrieve(URL,FILE)
ns={'t':'urn:oasis:names:tc:opendocument:xmlns:table:1.0','x':'urn:oasis:names:tc:opendocument:xmlns:text:1.0'}
root=ET.fromstring(zipfile.ZipFile(FILE).read('content.xml'))
records=[]
for t in root.findall('.//t:table',ns):
    if t.get('{'+ns['t']+'}name')!='2_AHC_Relative_LA':continue
    for row in t.findall('t:table-row',ns):
        vals=[]
        for c in row:
            n=int(c.get('{'+ns['t']+'}number-columns-repeated','1'))
            v=' '.join(''.join(p.itertext()) for p in c.findall('.//x:p',ns))
            vals.extend([v]*min(n,20))
        if len(vals)>=6 and vals[1].startswith('E090'):
            records.append((vals[1],vals[0],int(vals[3].replace(',','')),float(vals[5].replace('%',''))))
assert len(records)==33 and len(set(x[0] for x in records))==33
assert all(x[2]>0 and 0<=x[3]<=100 for x in records)
with (DATA/'london_child_poverty_2025.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['area_code','local_authority','children_low_income_ahc','low_income_pct']);w.writerows(records)
print('London local authority counts:',sum(x[2] for x in records))
