"""Independent check using only the Python standard library and worksheet XML."""
import csv,zipfile,hashlib,re,json,os,itertools
from pathlib import Path
import xml.etree.ElementTree as ET
from fractions import Fraction as F
os.chdir(Path(__file__).resolve().parent)
def xml(fn,k):
    with zipfile.ZipFile(fn)as z:
        a=[''.join(x.itertext())for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        ws=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%k))
        for row in ws.findall('.//{*}row'):
            if int(row.get('r'))==1:continue
            d={}
            for cell in row.findall('{*}c'):
                key=cell.get('r').rstrip('1234567890');v=cell.findtext('{*}v')
                if v is None:continue
                d[key]=a[int(v)] if cell.get('t')=='s' else v
            if d.get('A'):yield int(row.get('r')),d
for name,d in json.load(open('inputs.json')).items():
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==d['sha256']
src='2027_0.xlsx'
plans={r['A']:(i,r)for i,r in xml(src,1)}
assert len(plans)==29
loc={r['B']:r for _,r in xml(src,3)}
assert set(loc)==set(plans)
for c,(i,r)in plans.items():
    assert [r[k] for k in 'BCDEFG']==[loc[c][k]for k in 'CDEFGH'],c
sector={(r['A'],r['B']):(i,r) for i,r in xml(src,2)}
assert len(sector)==len(list(xml(src,2)))
education={c:r for (c,s),(_,r)in sector.items() if s=='Education'}
def value(r,col):
    v=F(r[col])
    assert v.denominator==1 and v>=0
    return int(v)
assert len(education)==18 and sum(value(r,'D')for r in education.values())==20385142
country=sorted([c for c in education if plans[c][1]['B']=='HNRP' and 'C' in education[c]],key=lambda c:value(plans[c][1],'C'),reverse=True)
assert len(country)==16
def records(n):return list(csv.DictReader(open(n+'.csv')))
def same(n,x):assert abs(float(n)-float(x))<1e-10,(n,x)
for row in records('education'):
    c=row['plan']
    if row['type']=='HNRP':
        assert plans[c][0]==int(row['plan_row'])
        assert int(row['overall_need'])==value(plans[c][1],'C')
    if not row['sector_row']:
        assert c not in education and not row['targeted']
        continue
    assert int(row['sector_row'])==sector[c,'Education'][0]
    for f,k in zip(['need','targeted','prioritized'],'CDE'):
        if not row[f]:assert k not in education[c]
        else:assert int(row[f])==value(education[c],k)
def total(countries,s='Education'):
    if s=='general':rows=[plans[c][1]for c in countries]
    else:rows=[sector[c,s][1]for c in countries if (c,s)in sector and 'C' in sector[c,s][1]]
    return tuple(sum(value(r,k)for r in rows)for k in 'CDE')
def check(group,x,pref):
    n,t,p=total(group);a,b,_=total(group,'general')
    for k,v in zip('plans need target general_rate edu_need edu_target edu_priority edu_rate gap edu_equal overall_equal'.split(),
       [len(group),a,b,F(b,a),n,t,p,F(t,n),n-t,sum(F(value(education[c],'D'),value(education[c],'C')) for c in group)/len(group),sum(F(value(plans[c][1],'D'),value(plans[c][1],'C'))for c in group)/len(group)]):same(x[pref+'_'+k],v)
splits=records('groups')
for i,r in enumerate(splits):
    L,R=(r[k+'_members'].split(' | ')for k in ['a','b'])
    if i<15:assert L+R==country and len(L)==i+1
    check(L,r,'a');check(R,r,'b')
    for name,f in [('education_difference','edu_rate'),('overall_difference','general_rate'),('equal_difference','edu_equal')]:
        same(r[name],float(r['a_'+f])-float(r['b_'+f]))
assert len(splits)==35
assert all(float(d['education_difference'])<0 and float(d['equal_difference'])<0 for d in splits[:15])
assert total(country[:4])==(29955593,5850870,4597915)and total(country[4:])==(23434290,13082544,8417093)
assert total(country[:4],'general')[:2]==(94488417,60024990) and total(country[4:],'general')[:2]==(83750076,53124769)
for r in records('sector_splits'):
    k=int(r['k']);s=r['sector']
    u,v,_=total(country[:k],s);n,t,_=total(country[k:],s)
    same(r['difference'],F(v,u)-F(t,n))
    assert int(r['a_need'])==u and int(r['b_target'])==t
assert len(records('sector_splits'))==105
assert len(records('four_plan_sets'))==1820
counter=0
for four in itertools.combinations(country,4):
    n,t,p=total(four)
    counter+=n-t>20385142
assert counter==7
def prior(y):return {re.sub(r'^:[a-z]{2}: +','',r['A'].strip()):r for i,r in xml(y,1) if r['B'].strip()=='HNRP'}
b=prior('2026_1.xlsx');a=prior('2025_12.xlsx')
assert len(b)==20 and len(set(a)&set(b))==19
for col,ans in [('C',1438495),('D',17544674)]:assert sum(value(plans[c][1],col)-value(r,col) for c,r in b.items())==ans
for r in records('matched'):
    c=r['plan']
    assert int(r['change_in_target'])==value(plans[c][1],'D')-value(b[c],'D')
print('3 hashes, 29 duplicated plan records, 18 education rows, 35 contrasts, 105 sector splits, 1,820 subsets, 20 matched changes verified')
