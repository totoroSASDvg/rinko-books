import json, pathlib, re
read=lambda x: pathlib.Path('docs/'+x).read_text()
s=json.loads(read('state.json'))
c=json.loads(read('catalog.json'))
assert len(json.loads(read('titles.json')))==len(c)==read('index.html').count('<article ')==120
g=json.loads(read('global.json'))
assert len({b['sourceId'] for b in g['books']})==len(g['books'])
assert [b['id'] for b in g['books']]==list(range(121,121+len(g['books'])))
for b in g['books']:
 assert b['url'].startswith('https://weread.qq.com/web/bookDetail/')
 assert b['reader'].startswith('https://weread.qq.com/web/reader/')
 assert b['cover'].startswith('https://')
 assert b['language']=='簡體中文' and b['checked'] and b['publisher']
assert sorted(s['rank'])==list(range(1,101))
for k,(price,note,date) in s['values'].items():
 i,p,f=k.split('-')
 assert any(x[:2]==[int(p),int(f)] for x in c[i])
 assert 0<=price<=30000 and len(note)<50
for _,_,url in s['chart']+s['week']:assert url.startswith(('https://www.kingstone.com.tw/','https://www.sanmin.com.tw/'))
assert not re.search(r'localhost|chatgpt\.site|/api/shelf|大夜班|雲林|代購網站',read('index.html')+read('app.js'))
print('Validated',len(s['values']),'offers')

radar=json.loads(read('radar.json'))
source_ids={s['id'] for s in radar['sources']}
assert len(source_ids)==len(radar['sources'])
assert len({b['id'] for b in radar['books']})==len(radar['books'])
for source in radar['sources']:
 assert source['url'].startswith('https://')
for b in radar['books']:
 assert b['mentions'] and all(m['source'] in source_ids and m['url'].startswith('https://') for m in b['mentions'])
 if b.get('chinese'):assert b.get('bookId') or b.get('chineseUrl','').startswith('https://')
for n in radar.get('news',[]):assert n['source'] in source_ids and n['url'].startswith('https://')
print('Radar validated',len(source_ids),'sources',len(radar['books']),'books')

celebrities=json.loads(read('celebrities.json'))
people={p['id'] for p in celebrities['people']}
assert len(people)==len(celebrities['people'])==8
known_books=set(range(1,121))|{b['id'] for b in g['books']}
assert len({b['bookId'] for b in celebrities['books']})==len(celebrities['books'])
represented=set()
for b in celebrities['books']:
 assert b['bookId'] in known_books and b['mentions'] and b['why']
 assert len({m['person'] for m in b['mentions']})==len(b['mentions'])
 for m in b['mentions']:
  assert m['person'] in people and m['url'].startswith('https://')
  assert m['source'] and m['kind']
  assert m['year'] is None or 1900<=m['year']<=int(celebrities['checked'][:4])
  if m['year'] is None: assert m['note']
  represented.add(m['person'])
assert represented==people
print('Celebrity shelf validated',len(people),'people',len(celebrities['books']),'books')

