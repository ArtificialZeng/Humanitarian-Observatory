import csv,json
from pathlib import Path
def read(k):return list(csv.DictReader(open(k+'.csv')))
zh='苏丹|刚果民主共和国|也门|阿富汗|叙利亚|缅甸|南苏丹|乌克兰|委内瑞拉|哥伦比亚|海地|尼日利亚|索马里|乍得|马里|巴勒斯坦被占领土|布基纳法索|莫桑比克|尼日尔|喀麦隆|中非共和国|巴布亚新几内亚'.split('|')
a=read('education')
for r,c in zip(a,zh,strict=True):r['zh']=c
s=read('sectors');szh=['教育','保护','住所、土地与安置点协调','供水、环境卫生和个人卫生','卫生服务','营养','粮食安全']
for r,c in zip(s,szh,strict=True):
 r['zh']=c;r['lower']=sum(float(j['difference'])<0 for j in read('sector_splits')if j['sector']==r['name'])
assert [x['name'].split()[0]for x in s]==['Education','Protection','Shelter,','Water,','Health','Nutrition','Food']
d={'rows':a,'sectors':s,'groups':read('groups')[:15],'url':json.load(open('inputs.json'))['2027_0.xlsx']['url']}
Path('EducationGap.html').write_text(Path('story.html').read_text().replace('/*DATA*/',json.dumps(d,ensure_ascii=False)))
