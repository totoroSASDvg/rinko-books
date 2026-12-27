"""Import explicitly verified Gates Notes 2018-2025 lists; check Chinese editions.

The seed contains search aliases, not verified Chinese titles. Only matching
publisher-backed Chinese platform records enter the shared catalog.
"""
import concurrent.futures as cf
import datetime, hashlib, json, re, unicodedata, urllib.request
from pathlib import Path
from urllib.parse import quote

ROOT=Path(__file__).resolve().parent
DATE=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
CACHE=ROOT/'.gates-cache'
CACHE.mkdir(exist_ok=True)
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s)).lower()

def search(q):
 p=CACHE/(hashlib.sha256(q.encode()).hexdigest()+'.json')
 if p.exists() and datetime.datetime.now().timestamp()-p.stat().st_mtime<7*86400:return json.loads(p.read_text())
 url='https://weread.qq.com/web/search/global?keyword='+quote(q)+'&maxIdx=0&count=8'
 try:
  with urllib.request.urlopen(url,timeout=18) as r:data=json.load(r)
  p.write_text(json.dumps(data,ensure_ascii=False))
  return data
 except Exception:return {}

def lookup(row):
 if row.get('existing'):return row,None
 aliases=row['aliases'];author=row['authorMatch']
 candidates=[]
 for query in aliases+[row['original']]:
  for x in search(query).get('books',[]):
   b=x.get('bookInfo',{});t=b.get('title','');a=b.get('author','')
   if not any(norm(t).startswith(norm(alias)) for alias in aliases):continue
   if not re.search(author,a,re.I):continue
   if b.get('bookStatus')!=1 or b.get('type')!=0 or not b.get('publisher'):continue
   if len(re.findall('[\u4e00-\u9fff]',t))<2 or any(w in t for w in ['英文','双语','导读','解读','精华','青少','漫画','有声','套装']):continue
   link=b.get('readerLink','');cover=b.get('cover','')
   if not link.startswith('https://weread.qq.com/web/reader/') or not cover.startswith('https://'):continue
   candidates.append(b)
  if candidates:return row,candidates[0]
 return row,None

def run():
 seed=json.loads((ROOT/'gates_history_seed.json').read_text())
 global_path=ROOT/'docs/global.json';state=json.loads(global_path.read_text())
 celeb_path=ROOT/'docs/celebrities.json';celebs=json.loads(celeb_path.read_text())
 catalog=json.loads((ROOT/'docs/catalog.json').read_text())
 urls={x[2]:int(i) for i,offers in catalog.items() for x in offers if x[0]==8}
 known={b['sourceId']:b for b in state['books']}
 mentions={b['bookId']:b for b in celebs['books']}
 history=[]
 with cf.ThreadPoolExecutor(max_workers=5) as pool:
  results=list(pool.map(lookup,seed))
 for row,b in results:
  row=dict(row);book_id=row.pop('existing',None)
  if b:
   url=b['readerLink'].replace('/reader/','/bookDetail/')
   if str(b['bookId']) in known:book_id=known[str(b['bookId'])]['id']
   elif url in urls:book_id=urls[url]
   else:
    book_id=max([120]+[v['id'] for v in known.values()])+1
    added=dict(id=book_id,sourceId=str(b['bookId']),title=b['title'],author=b['author'],region=row['region'],originalLanguage='英語',category=row['category'],cover=b['cover'].replace('/s_','/t6_'),url=url,reader=b['readerLink'],publisher=b['publisher'],translator=b.get('translator',''),language='簡體中文',checked=DATE,query=row['aliases'][0],selection='蓋茲歷年書單')
    known[added['sourceId']]=added
  row.update(bookId=book_id,checked=DATE,status='已核實中文' if book_id else '中文版本待核實')
  row.pop('authorMatch');row.pop('aliases')
  history.append(row)
  if book_id:
   item=mentions.setdefault(book_id,dict(bookId=book_id,original=row['original'],why='可從原推薦來源了解蓋茲的選書理由，再按自己的興趣試讀。',mentions=[]))
   for entry in row['lists']:
    mention=dict(person='gates',year=entry['year'],kind=entry.get('kind','夏季書單' if entry['season']=='summer' else '年終書單'),source='Gates Notes '+str(entry['year'])+('夏季書單' if entry['season']=='summer' else '年終書單'),url=entry['url'],note=entry.get('note',''))
    key=(mention['person'],mention['year'],mention['url'])
    if not any((m['person'],m['year'],m['url'])==key for m in item['mentions']):item['mentions'].append(mention)
 state['books']=sorted(known.values(),key=lambda b:b['id'])
 celebs.update(checked=DATE,books=list(mentions.values()))
 celebs['people'][0]['coverage']='2012年度十大及2018–2025夏季與年終書單；2026季節與其他補核選書見全部原文紀錄，不代表連續歷年已齊'
 history_data=dict(checked=DATE,person='gates',scope='2018–2025夏季與年終書單',books=history)
 global_path.write_text(json.dumps(state,ensure_ascii=False,separators=(',',':')))
 celeb_path.write_text(json.dumps(celebs,ensure_ascii=False,indent=2)+'\n')
 (ROOT/'docs/gates-history.json').write_text(json.dumps(history_data,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(dict(history=len(history),chinese=sum(bool(x['bookId']) for x in history),pending=[(x['original'],x['author']) for x in history if not x['bookId']],global_books=len(state['books'])+120),ensure_ascii=False),flush=True)

if __name__=='__main__':run()


