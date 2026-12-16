"""Verified Chinese editions selected from a cross-language reading list."""
import concurrent.futures as cf,datetime,html,json,re,subprocess,unicodedata,sys,hashlib
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parent
DATE=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
CACHE=ROOT/'.global-cache';CACHE.mkdir(exist_ok=True)
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s)).lower()
def candidates():
 seen=set();out=[]
 for line in (ROOT/'candidates.tsv').read_text().splitlines():
  if len(line.split('|'))!=5:continue
  t,a,r,l,c=line.split('|')
  if (t,a) in seen:continue
  seen.add((t,a));out.append([t,a,r,l,c])
 return out
def lookup(row):
 title,author,region,lang,category=row
 if title in {'一如既往','投资最重要的事','随机漫步的傻瓜','交易心理分析','被讨厌的勇气','人类简史','智人之上','嫌疑人X的献身','恶意','挪威的森林'}:return None
 path=CACHE/(hashlib.sha256((title+author).encode()).hexdigest()+'.json')
 if path.exists():
  try:data=json.loads(path.read_text())
  except:data={}
 else:
  url='https://weread.qq.com/web/search/global?keyword='+quote(title)+'&maxIdx=0&count=8'
  try:
   data=json.loads(subprocess.check_output(['curl','-fsS','--proto','=https','--connect-timeout','8','--max-time','20',url],stderr=subprocess.DEVNULL))
   path.write_text(json.dumps(data,ensure_ascii=False))
  except Exception:return None
 for x in data.get('books',[]):
  b=x.get('bookInfo',{})
  t=b.get('title','');a=b.get('author','')
  if not norm(t).startswith(norm(title)) or norm(author) not in norm(a):continue
  if any(x in t for x in ['一本书读懂','精华解读','青少版','英文版','导读版','解读版','套装','英汉','中英','英中','双语','漫画','有声','听书']):continue
  if b.get('bookStatus')!=1 or b.get('soldout') or b.get('type')!=0:continue
  if len(re.findall('[\u4e00-\u9fff]',t))<2:continue
  link=b.get('readerLink','').replace('/reader/','/bookDetail/')
  cover=b.get('cover','')
  if not b.get('publisher'):continue
  if not link.startswith('https://weread.qq.com/web/bookDetail/') or not cover.startswith('https://'):continue
  if title in ['今日简史','未来简史','人类简史']:lang='希伯來語'
  return dict(sourceId=str(b['bookId']),title=t,author=a,region=region,originalLanguage=lang,category=category,cover=cover.replace('/s_','/t6_'),url=link,reader=b['readerLink'],publisher=b.get('publisher',''),translator=b.get('translator',''),language='簡體中文',checked=DATE,query=title)
 return None
def author_discovery(state):
 anchors=list({b['author']:b for b in state['books'] if len(norm(b['author']))>=4}.values())
 if not anchors:return []
 start=state.get('authorCursor',0)%len(anchors)
 chosen=(anchors+anchors)[start:start+12]
 state['authorCursor']=(start+12)%len(anchors)
 def get(anchor):
  author=anchor['author']
  query=re.sub(r'\[[^]]+\]|【[^】]+】|（[^）]+）','',author).strip()
  url='https://weread.qq.com/web/search/global?keyword='+quote(query)+'&maxIdx=0&count=8'
  try:data=json.loads(subprocess.check_output(['curl','-fsS','--proto','=https','--connect-timeout','8','--max-time','20',url],stderr=subprocess.DEVNULL))
  except Exception:return []
  out=[]
  for row in data.get('books',[]):
   b=row.get('bookInfo',{});t=b.get('title','')
   if norm(b.get('author',''))!=norm(author):continue
   if b.get('bookStatus')!=1 or b.get('soldout') or b.get('type')!=0 or not b.get('publisher'):continue
   if len(re.findall('[\u4e00-\u9fff]',t))<2 or any(x in t for x in ['一本书读懂','精华','解读','套装','英文','英汉','中英','双语','漫画','有声','青少','导读']):continue
   link=b.get('readerLink','').replace('/reader/','/bookDetail/')
   if not link.startswith('https://weread.qq.com/web/bookDetail/') or not b.get('cover','').startswith('https://'):continue
   out.append(dict(sourceId=str(b['bookId']),title=t,author=author,region=anchor['region'],originalLanguage=anchor['originalLanguage'],category=anchor['category'],cover=b['cover'].replace('/s_','/t6_'),url=link,reader=b['readerLink'],publisher=b['publisher'],translator=b.get('translator',''),language='簡體中文',checked=DATE,query=re.split('[：:（(【]',t)[0],selection='作者延伸'))
  return out
 results=[]
 with cf.ThreadPoolExecutor(4) as pool:
  for rows in pool.map(get,chosen):results.extend(rows)
 return results

def run(full=False):
 out=ROOT/'docs/global.json'
 state=json.loads(out.read_text()) if out.exists() else {'books':[],'cursor':0,'lastAttempt':None}
 base=json.loads((ROOT/'docs/catalog.json').read_text())
 urls={x[2] for data in base.values() for x in data if x[0]==8}
 rows=candidates()
 if full:todo=rows
 else:
  start=state.get('cursor',0)%len(rows);todo=(rows+rows)[start:start+48];state['cursor']=(start+48)%len(rows)
 known={b['sourceId']:b for b in state['books']}
 before=len(known)
 with cf.ThreadPoolExecutor(16) as pool:
  for i,b in enumerate(pool.map(lookup,todo),1):
   if b is not None and b['url'] not in urls:
    if b['sourceId'] in known:b['id']=known[b['sourceId']]['id']
    else:
     same=next((k for k,v in known.items() if norm(v.get('query',''))==norm(b['query']) and norm(v['author'])==norm(b['author'])),None)
     if same:
      b['id']=known[same]['id'];del known[same]
     else:b['id']=121+len(known)
    known[b['sourceId']]=b
   if i%40==0:print('Checked',i,'verified',len(known),flush=True)
 if not full:
  workkeys={(norm(re.split('[：:（(【]',b['title'])[0]),norm(b['author'])) for b in known.values()}
  for b in author_discovery(state):
   wk=(norm(re.split('[：:（(【]',b['title'])[0]),norm(b['author']))
   if b['url'] in urls or b['sourceId'] in known or wk in workkeys:continue
   b['id']=121+len(known);known[b['sourceId']]=b;workkeys.add(wk)
 state.update(books=sorted(known.values(),key=lambda b:b['id']),lastAttempt=DATE,pool=len(rows))
 out.write_text(json.dumps(state,ensure_ascii=False,separators=(',',':')))
 print('Verified Chinese works',len(known),'new',len(known)-before,flush=True)
if __name__=='__main__':run('--full' in sys.argv)
