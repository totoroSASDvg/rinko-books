import json, pathlib, re
read=lambda x: pathlib.Path('docs/'+x).read_text()
s=json.loads(read('state.json'))
c=json.loads(read('catalog.json'))
assert len(json.loads(read('titles.json')))==len(c)==read('index.html').count('<article ')==120
assert sorted(s['rank'])==list(range(1,101))
for k,(price,note,date) in s['values'].items():
 i,p,f=k.split('-')
 assert any(x[:2]==[int(p),int(f)] for x in c[i])
 assert 0<=price<=30000 and len(note)<50
for _,_,url in s['chart']+s['week']:assert url.startswith(('https://www.kingstone.com.tw/','https://www.sanmin.com.tw/'))
assert not re.search(r'localhost|chatgpt\.site|/api/shelf|大夜班|雲林|代購網站',read('index.html')+read('app.js'))
print('Validated',len(s['values']),'offers')
