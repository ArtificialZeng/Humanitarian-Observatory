"""Rebuild the published plan comparisons. Requires openpyxl. No network."""
from pathlib import Path
import hashlib, json, itertools, re, csv, os, statistics
import openpyxl
os.chdir(Path(__file__).resolve().parent)
files=json.load(open('inputs.json'))
def read(f,sheet=0):
    raw=Path(f+'.xlsx')
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==files[raw.name]['sha256']
    w=openpyxl.load_workbook(raw,data_only=True,read_only=True)
    rows=[(k,r)for k,r in enumerate(w.worksheets[sheet].values,1) if r and r[0]]
    assert rows[0][1][2:4]==('People in need','People targeted')
    return rows[1:]
def save(file,fields,rows):
    with open(file+'.csv','w',newline='')as f:
        w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def num(a):
    if a is None or str(a).strip()=='-':return None
    assert isinstance(a,(float,int)) and a>=0 and int(a)==a,a
    return int(a)
def clean(v):return re.sub('^:[a-z]+: *','',v.strip())
def plans(key):
    d={}
    for k,row in read(key):
        country,kind=row[:2]
        if kind.strip()!='HNRP':continue
        assert clean(country) not in d
        d[clean(country)]=[num(row[2]),num(row[3]),k]
    return d
old,base,current=[plans(y)for y in ['2025_12','2026_1','2027_0']]
rank=sorted(current,key=lambda x:-current[x][0])
pick=rank[:4]
assert [len(old),len(base),len(rank)]==[23,20,21] and set(base)<set(rank)
types={r[0]:r[1] for k,r in read('2027_0')}
sector={}
for k,r in read('2027_0',1):
    key=r[0],r[1]
    assert key not in sector and r[0]in types
    sector[key]=[*map(num,r[2:5]),k]
def totals(a):return [sum(v)for v in zip(*a)]
def ed(c):return sector[c,'Education']
def complete(c):return (c,'Education')in sector and ed(c)[0] is not None
available=[c for c,s in sector if s=='Education']
eligible=[c for c in rank if complete(c)]
alltargets=sum(ed(c)[1] for c in available)
assert all(ed(c)[1]>=ed(c)[2]>=0 and (not complete(c)or ed(c)[0]>=ed(c)[1]) for c in available)
def outcome(pop):
    need,goal,priority=totals(ed(c)[:3]for c in pop)
    return [len(pop),need,goal,priority,need-goal,goal/need,priority/need,need-goal-alltargets]
assert pick==['Sudan','Democratic Republic of the Congo','Yemen','Afghanistan']
curr=outcome(pick)
assert len(eligible)==16 and len(available)==18 and alltargets==20385142 and curr[:5]==[4,29955593,5850870,4597915,24104723]
rows=[]
for c in rank+[x for x in available if x not in current]:
    n,t,k=current.get(c,[None]*3)
    a,b,p,i=sector.get((c,'Education'),[None]*4)
    rows.append([rank.index(c)+1 if c in current else None,c,types[c],k,n,t,i,a,b,p,a-b if a else None,b/a if a else None])
save('education','rank plan type plan_row overall_need overall_target sector_row need targeted prioritized gap target_fraction',rows)
tests=[]
def test(title,L):
    if all(complete(c) for c in L):tests.append([title,' | '.join(L),*outcome(L)])
for k in range(1,len(rank)+1):test('top '+str(k),rank[:k])
test('all available with need',[c for c in available if complete(c)])
test('HNRPs with need',eligible)
test('other HNRPs with need',eligible[4:])
test('2026 need rank',sorted(base,key=lambda c:-base[c][0])[:4])
test('2027 overall target rank',sorted(rank,key=lambda c:-current[c][1])[:4])
fund=[r[0]for k,r in sorted([(k,r)for k,r in read('2027_0')if r[1]=='HNRP'],key=lambda item:-item[1][5])]
test('2027 requirements in USD',fund[:4])
test('2027 education need rank',sorted(eligible,key=lambda c:-ed(c)[0])[:4])
for c in pick:test('replace '+c,[x for x in rank[:5]if x!=c])
fields='test members size need targeted prioritized gap target_fraction priority_fraction gap_minus_18_targets'
save('sensitivity',fields,tests)
combos=[['subset',' | '.join(z),*outcome(z)]for z in itertools.combinations(eligible,4)]
save('four_plan_sets',fields,combos)
ss=sorted(set.intersection(*[{s for x,s in sector if c==x and sector[x,s][0]}for c in pick]))
bysector=[]
for s in ss:
    v=[sector[c,s] for c in pick]
    n,t,p=totals(r[:3] for r in v)
    assert all(r[0]>=r[1]>=r[2] for r in v)
    bysector.append([s,n,t,p,t/n,p/n,statistics.mean(r[1]/r[0] for r in v),*[r[3]for r in v]])
bysector.sort(key=lambda x:x[4])
assert len(bysector)==7
save('comparators','sector need targeted prioritized target_fraction priority_fraction equal_plan_fraction Sudan_row DRC_row Yemen_row Afghanistan_row',bysector)
assert all(base[c][0] and current[c][0]for c in base)
def change(c):
    x,y,i=base[c];n,t,j=current[c]
    return [c,i,j,x,y,n,t,n-x,t-y,t/n-y/x]
pairs=sorted([change(c)for c in base],key=lambda v:-v[8])
save('matched','plan row26 row27 need26 target26 need27 target27 change_in_need change_in_target change_in_target_fraction',pairs)
delta=sum(v[8]for v in pairs)
div=totals(v[3:7]for v in pairs)
assert delta==17544674
versions=[]
for key in ('2025_12','2026_1','2027_0'):
    raw=read(key)
    for group,subset in [('all rows',raw),('HNRP only',[(i,r)for i,r in raw if r[1].strip()=='HNRP']),('plans matching 2026 HNRP list',[(i,r)for i,r in raw if r[1].strip()=='HNRP' and clean(r[0])in base]),('same strict HNRPs across all three',[(i,r)for i,r in raw if r[1].strip()=='HNRP' and clean(r[0])in base and clean(r[0])in old])]:
        need=[num(r[2])for i,r in subset];goal=[num(r[3])for i,r in subset]
        versions.append([key,group,len(subset),None if None in need else sum(need),sum(goal),need.count(None)])
save('launch','file sample plans need target missing_need',versions)
summary={'pick':pick,'four':curr,'targets18':alltargets,'all17':outcome([c for c in available if complete(c)]),'HNRP':outcome(eligible),'overall4':totals(current[c][:2]for c in pick),'sets':len(combos),'exceed':sum(x[-1]>0 for x in combos),'common20':div,'common_change':delta,'pair_increases':sum(r[8]>0 for r in pairs)}
Path('metrics.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
def pair(L):
    n,t=totals(current[x][:2]for x in L)
    z=outcome(L)
    return [len(L),n,t,t/n,z[1],z[2],z[3],z[5],z[4],statistics.mean(ed(x)[1]/ed(x)[0] for x in L),statistics.mean(current[x][1]/current[x][0]for x in L)]
names='plans need target general_rate edu_need edu_target edu_priority edu_rate gap edu_equal overall_equal'.split()
def contrast(method,A,B):
    assert not(set(A)&set(B)) and set(A+B)<=set(eligible)
    a,b=pair(A),pair(B)
    return [method,*a,*b,a[3]-b[3],a[7]-b[7],a[9]-b[9],' | '.join(A),' | '.join(B)]
comparison=[contrast('top '+str(i),eligible[:i],eligible[i:]) for i in range(1,16)]
for c in eligible:
    comparison.append(contrast('drop '+c,[v for v in pick if c!=v],[v for v in eligible[4:]if c!=v]))
for title,ref in [('2026 need, same HNRPs',[v for v in sorted(base,key=lambda v:-base[v][0]) if v in eligible]),('2027 overall target',sorted(eligible,key=lambda v:-current[v][1])),('2027 education need',sorted(eligible,key=lambda v:-ed(v)[0])),('complete for seven sectors',[c for c in eligible if all((c,s)in sector and sector[c,s][0]for s in ss)])]:
    comparison.append(contrast(title,ref[:4],ref[4:]))
save('groups','method '+' '.join('a_'+x for x in names)+' '+' '.join('b_'+x for x in names)+' overall_difference education_difference equal_difference a_members b_members',comparison)
diffs=[]
for s in ss:
    parts=[]
    for L in [pick,eligible[4:]]:
        R=[sector[c,s] for c in L if (c,s)in sector and sector[c,s][0]]
        n,t,p=totals(r[:3]for r in R)
        parts.extend([len(R),n,t,p,t/n,statistics.mean(r[1]/r[0]for r in R)])
    diffs.append([s,*parts,parts[4]-parts[10],parts[5]-parts[11]])
save('sectors','name a_count a_need a_target a_prioritized a_rate a_mean b_count b_need b_target b_prioritized b_rate b_mean diff diff_equal',sorted(diffs,key=lambda r:r[-2]))
print('Main comparison',comparison[3][:-2])
print('Deletion range',min(r[-4]for r in comparison[15:31]),max(r[-4]for r in comparison[15:31]))
grid=[]
for s in ss:
    for k in range(1,16):
        def group(C):
            good=[sector[c,s] for c in C if (c,s)in sector and sector[c,s][0]]
            if not good:return (0,None,None,None)
            n,t=totals(row[:2] for row in good)
            return len(good),n,t,t/n
        A=group(eligible[:k]);B=group(eligible[k:])
        grid.append([s,k,*A,*B,A[3]-B[3]if A[0]and B[0]else None])
    vals=[r[-1]for r in grid if r[0]==s and r[-1]!=None]
    print(s,len(vals),sum(v<0 for v in vals))
save('sector_splits','sector k a_count a_need a_target a_rate b_count b_need b_target b_rate difference',grid)
