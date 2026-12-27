"""Update public recommendation archives. Unknown translations are retained as originals.

Source parsers are deliberately scoped to recommendation sections. Failed sources
retain their last good snapshot and expose a separate attempt/success status.
"""
import concurrent.futures as cf
import datetime,hashlib,json,re,urllib.request
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from charts_refresh import norm,core
ROOT=Path(__file__).resolve().parent
TODAY=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
CACHE=ROOT/'.celebrity-cache';CACHE.mkdir(exist_ok=True)
WARNINGS={} # Per-source partial fetch failures; never erase the last good snapshot.
LOCAL={} # Used only by offline parser tests and the initial verified import.
def fetch(url):
 if url in LOCAL:return Path(LOCAL[url]).read_text()
 p=CACHE/(hashlib.sha256(url.encode()).hexdigest()+'.html')
 if p.exists() and datetime.datetime.now().timestamp()-p.stat().st_mtime<86400:return p.read_text()
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
 with urllib.request.urlopen(req,timeout=25) as r:t=r.read().decode('utf-8',errors='replace')
 p.write_text(t);return t

def txt(node):return node.get_text(' ',strip=True) if node else ''
def record(title,author,url,year=None,kind='公開推薦書單',note=''):
 return dict(original=title.strip(),author=author.strip(),year=year,kind=kind,url=url,note=note or ('來源未逐本註明推薦年份。' if year is None else ''))
def oprah(url):
 s=BeautifulSoup(fetch(url),'html.parser');rows=[]
 data=json.loads(s.select_one('#__NEXT_DATA__').string)['props']['pageProps']
 total=data['embeddedListicleSlideCount'];slides=list(data['slides']);list_id=data['embeddedListicleId']
 def page(number):return json.loads(fetch('https://www.oprahdaily.com/api/listicle-slides?id='+list_id+'&page='+str(number)+'&mediaPagesCount=1'))
 with cf.ThreadPoolExecutor(max_workers=5) as pool:
  for more in pool.map(page,range(2,(total+19)//20+1)):slides.extend(more)
 if len(slides)!=total:raise ValueError('Expected '+str(total)+' book-club entries, received '+str(len(slides)))
 for b in slides:
  t=BeautifulSoup(b.get('name',''),'html.parser').get_text(' ',strip=True)
  m=re.match(r'(.+?),?\s+by\s+(.+)',t)
  if not m:raise ValueError('Unrecognized book title/author: '+t)
  rows.append(record(m[1].rstrip(','),m[2],url,kind='歐普拉書會選書'))
 return rows

def naval(url):
 s=BeautifulSoup(fetch(url),'html.parser');rows=[];active=False;seen=set();author=''
 for node in s.select('.sqs-block-content h1,.sqs-block-content h2,.sqs-block-content p,.sqs-block-content li'):
  if node.name=='h1':
   if txt(node)=='Books':active=True;continue
   if active:break
  if not active:continue
  for a in node.find_all('a',href=True):
   if not any(h in a['href'] for h in ['amzn.to','amazon.com','barnesandnoble.com','audible.com']):continue
   t=txt(a)
   if t.startswith(':') or len(t)<3 or norm(t) in seen:continue
   if t=='#2':t='Jed Talks #2'
   m=re.search(r'\bby (.+?)(?:[.\[]|$)',txt(node));author=m[1].strip() if m else ''
   seen.add(norm(t));rows.append(record(t,author,url,kind='《納瓦爾寶典》公開閱讀清單',note='來源頁標示 Updated 2024；此為清單更新年，並非每本推薦年份。'))
 if len(rows)<35:raise ValueError('Reading list incomplete')
 return rows

def obama(url):
 s=BeautifulSoup(fetch(url),'html.parser');links={urljoin(url,a['href']) for a in s.select('a[href]') if '/stories/' in a['href'] and re.search('favorites|favorite.*book|summer-reading',a['href'])}
 def page(link):
  p=BeautifulSoup(fetch(link),'html.parser');rows=[];active=False;year=re.search(r'20\d{2}',txt(p.select_one('main h1'))+' '+link);year=int(year[0]) if year else None
  for h in p.select('main h2,main h3,main h4,main h5,main h6'):
   if h.name=='h2':active=bool(re.search(r'book|reading',txt(h),re.I));continue
   if active:
    a=txt(h.find_next_sibling('p')).removeprefix('by ')
    rows.append(record(txt(h),a,link,year,'夏季書單' if 'summer' in link else '年度喜愛書單'))
  return rows
 rows=[]
 with cf.ThreadPoolExecutor(max_workers=5) as pool:
  for result in pool.map(page,sorted(links)):rows.extend(result)
 if not rows:raise ValueError('No structured book sections')
 return rows

def waki(url):
 s=BeautifulSoup(fetch(url),'html.parser');links={a['href'] for a in s.select('main a[href]') if re.search(r'/20\d{2}-favorite-books/$',a['href'])}
 def page(link):
  p=BeautifulSoup(fetch(link),'html.parser');rows=[];year=int(re.search(r'20\d{2}',link)[0]);main=p.select_one('.entry-content')
  if not main:return rows
  for h in main.select('h2,h3,h4'):
   t=txt(h);m=re.match(r'\d+[.、．]\s*(.+)',__import__('unicodedata').normalize('NFKC',t))
   if m:
    names=re.findall(r'[《〈「](.*?)[》〉」]',t) or [m[1]]
    for name in names:rows.append(record(name.strip(),'',link,year,'年度最愛書單',note='書名依瓦基中文原文；作者與版次另以出版書目核對。'))
  if not rows:raise ValueError('Yearly recommendation headings missing: '+link)
  return rows
 rows=[]
 with cf.ThreadPoolExecutor(max_workers=5) as pool:
  for result in pool.map(page,sorted(links)):rows.extend(result)
 if not rows:raise ValueError('No annual book lists')
 return rows

def numbered_books(body,link,year):
 # Only numbered title/author lines inside the article, never sidebar links.
 rows=[]
 for p in BeautifulSoup(body,'html.parser').select('p,h2,h3,li'):
  m=re.match(r'\d+[.)]\s*(.+?)\s+by\s+(.+?)(?:\s*\(|$)',txt(p))
  if m:
   author=m[2].strip()
   own=bool(re.search(r'Adam Grant|Some Bald Guy',author,re.I))
   rows.append(record(m[1].strip(),author,link,year,'作者本人新作' if own else '新書推薦',
    '推薦者自己的著作，不當作對其他作者的獨立推薦。' if own else ''))
 return rows

def grant_public_article(body,link):
 """Parse a registered author-owned public LinkedIn page, not its comments."""
 s=BeautifulSoup(body,'html.parser');meta=None
 for node in s.select('script[type="application/ld+json"]'):
  try:data=json.loads(node.string or '')
  except (ValueError,TypeError):continue
  if isinstance(data,dict) and data.get('@type')=='Article':meta=data;break
 if not meta or meta.get('author',{}).get('name')!='Adam Grant':raise ValueError('文章署名不符Adam Grant')
 date=meta.get('datePublished','')
 if not re.match(r'^20\d{2}-\d{2}-\d{2}',date):raise ValueError('缺少原始發表日期')
 main=s.select_one('.article-main__content')
 if not main:raise ValueError('缺少可界定的文章正文')
 rows=numbered_books(str(main),link,int(date[:4]))
 # A self-authored book is not a recommendation of another author.
 return [r for r in rows if r['kind']!='作者本人新作']

def grant(url):
 import xml.etree.ElementTree as ET
 rows=[];errors=[];links=set()
 try:
  root=ET.fromstring(fetch(url))
  for item in root.findall('.//item'):
   if not re.search(r'\bbooks?\b',item.findtext('title',''),re.I):continue
   link=item.findtext('link','')
   body=item.findtext('{http://purl.org/rss/1.0/modules/content/}encoded','') or item.findtext('description','')
   year=re.search(r'20\d{2}',item.findtext('pubDate',''));year=int(year[0]) if year else None
   parsed=numbered_books(body,link,year);rows.extend(parsed)
   if not parsed and link:links.add(link)
  if not rows:errors.append('RSS 未提供可辨識的逐本書單')
 except Exception as e:errors.append('RSS: '+str(e))
 # Public archive is a separate fallback, not a replacement success for a failed RSS.
 if errors or links:
  try:
   archive=BeautifulSoup(fetch('https://adamgrant.substack.com/archive'),'html.parser')
   for a in archive.select('a[href]'):
    link=urljoin(url,a['href'])
    if link.startswith('https://adamgrant.substack.com/p/') and re.search(r'\bbooks?\b',txt(a),re.I):links.add(link)
  except Exception as e:errors.append('公開 archive: '+str(e))
  for link in sorted(links):
   try:
    page=BeautifulSoup(fetch(link),'html.parser');body=page.select_one('.body.markup') or page.select_one('.available-content')
    date=page.select_one('time[datetime]');year=int(date['datetime'][:4]) if date else None
    if not body or year is None:raise ValueError('缺少文章正文或發表年份')
    rows.extend(numbered_books(str(body),link,year))
   except Exception as e:errors.append(link+': '+str(e))
 if not rows:
  # Retry only manually verified, registered public posts belonging to this author.
  seed=json.loads((ROOT/'celebrity_history_seed.json').read_text())
  public_links={r['url'] for r in seed if r['person']=='grant' and r['url'].startswith('https://www.linkedin.com/pulse/')}
  for link in sorted(public_links):
   try:
    parsed=grant_public_article(fetch(link),link)
    if not parsed:raise ValueError('公開文章無可辨識的他人書籍推薦')
    rows.extend(parsed)
   except Exception as e:errors.append('已核實公開文章: '+str(e))
 if not rows:raise ValueError('; '.join(errors)[:600] or 'No numbered book recommendations')
 if errors:WARNINGS['grant']=errors
 return rows

def munger(url):
 s=BeautifulSoup(fetch(url),'html.parser');rows=[]
 # The publisher's accessible table uses title / author / publisher columns.
 for tr in s.select('tr'):
  cols=tr.select('td')
  if len(cols)>=2 and txt(cols[0]):rows.append(record(txt(cols[0]),txt(cols[1]),url,kind='蒙格與編者考夫曼共同列名的附錄選書',note='出版社附錄署名 Charlie Munger and Peter Kaufman；不等同逐本有蒙格本人獨立背書。'))
 if not rows:
  # Public client bundle embeds the publisher's RecommendedReading component.
  for script in s.select('script[src]'):
   link=urljoin(url,script['src'])
   if '/immutable/chunks/' not in link:continue
   body=fetch(link)
   if 'RecommendedReading__Main' not in body:continue
   for title,author in re.findall(r'ry,\{children:"((?:\\.|[^"\\])*)"\}\).*?rb,\{children:"((?:\\.|[^"\\])*)"\}',body):
    rows.append(record(title,author,url,kind='蒙格與編者考夫曼共同列名的附錄選書',note='出版社附錄署名 Charlie Munger and Peter Kaufman；不等同逐本有蒙格本人獨立背書。'))
   break
 if len(rows)<20:raise ValueError('Publisher reading appendix incomplete')
 return rows

def gates_page(body,link,year,kind):
 s=BeautifulSoup(body,'html.parser')
 # Dynamic reader may contain many other articles. Refuse an unscoped document.
 article=s.select_one('main article') or s.select_one('article')
 if not article:
  main=s.select_one('main')
  if main and len(main.select('h1'))==1:article=main
 if not article:raise ValueError('動態頁未提供可界定的文章正文；保留人工核實資料')
 rows=[]
 for p in article.select('p,h2,h3,li'):
  text=txt(p);m=re.match(r'Best (?:Fiction|Nonfiction|Listen):\s*(.+?),?\s+by\s+(.+?)\.?$',text,re.I)
  if not m:
   # Official seasonal lists put title + author together in the leading link.
   a=p.find('a',recursive=False) or p.find('strong',recursive=False)
   lead=text if p.name=='li' and p.parent.name=='ol' else txt(a) if a else text if p.name in ['h2','h3'] else ''
   m=re.match(r'(?:\d+[.)]\s*)?(.+?),?\s+by\s+(.+?)\.?$',lead,re.I)
  if m:rows.append(record(m[1].rstrip(','),m[2],link,year,kind))
 if not rows:raise ValueError('No explicitly identified book title/author lines')
 return rows

def gates(url):
 errors=[];links=set();rows=[]
 try:
  s=BeautifulSoup(fetch(url),'html.parser')
  links={urljoin(url,a['href']) for a in s.select('a[href]') if re.search(r'(?:summer|holiday)[-_](?:books|list|best)[-_]?20\d{2}',a['href'])}
  if not links:errors.append('官方入口為動態空殼，無季節書單連結')
 except Exception as e:errors.append('官方入口: '+str(e))
 # Retry individually verified recent URLs even when the JS-driven hub is empty.
 seed=json.loads((ROOT/'celebrity_history_seed.json').read_text())
 links.update(r['url'] for r in seed if r['person']=='gates' and (r.get('year') or 0)>=int(TODAY[:4])-1 and '/reading-lists/reader/' in r['url'])
 for link in sorted(links):
  try:
   year=int(re.search(r'20\d{2}',link)[0])
   rows.extend(gates_page(fetch(link),link,year,'夏季書單' if 'summer' in link else '年終書單'))
  except Exception as e:errors.append(link+': '+str(e))
 if not rows:raise ValueError('; '.join(errors)[:600] or 'No seasonal book pages')
 if errors:WARNINGS['gates']=errors
 return rows

SOURCES=[
 dict(id='gates',url='https://www.gatesnotes.com/books/reading-lists',scope='2012年度十大、2018–2025季節及2026夏季3本／年終5本；2013–2017仍待補核，動態頁失敗保留資料',parser=gates),
 dict(id='buffett',url='https://www.berkshirehathaway.com/letters/letters.html',scope='已核對股東信、出版社及1996／2004股東會具體推薦；未涵蓋全部歷年股東會',parser=None),
 dict(id='munger',url='https://stripe.press/poor-charlies-almanack/recommended-reading',scope='出版社推薦閱讀附錄；另保留已核對演講推薦',parser=munger),
 dict(id='obama',url='https://www.obama.org/stories/obama-picks/',scope='基金會入口所列夏季與年度書單；不含入口未連結的舊年',parser=obama),
 dict(id='oprah',url='https://www.oprahdaily.com/entertainment/books/g23067476/oprah-book-club-list/',scope='官方書會總表；以逐本成功擷取數為準',parser=oprah),
 dict(id='naval',url='https://www.navalmanack.com/navals-recommended-reading',scope='公開版「Books」區；不包含 Blogs／Other Recommendations',parser=naval),
 dict(id='grant',url='https://adamgrant.substack.com/feed',scope='公開RSS及archive備援；另核實2015發表的2016新書清單與2021本人署名書單，不涵蓋全部歷年文章',parser=grant),
 dict(id='waki',url='https://readingoutpost.com/tag/yearly-favorite/',scope='年度最愛選書分類；其他專家受訪推薦不歸到瓦基本人',parser=waki)]

def run(force=False, refresh_sources=True):
 p=ROOT/'docs/celebrity-history.json';data=json.loads(p.read_text()) if p.exists() else dict(books=[],sources=[])
 if refresh_sources and not force and data.get('lastAttempt') and (datetime.date.fromisoformat(TODAY)-datetime.date.fromisoformat(data['lastAttempt'])).days<7:return
 WARNINGS.clear()
 old={s['id']:s for s in data['sources']};allrows=data['books'];keys={(r['person'],core(r['original']),r['year'],r['url']) for r in allrows}
 def add(person,row):
  key=(person,core(row['original']),row['year'],row['url'])
  if key not in keys:allrows.append(dict(person=person,**row));keys.add(key)
 # Preserve every verified historical seed, including untranslated books.
 hist=json.loads((ROOT/'docs/gates-history.json').read_text())
 for b in hist['books']:
  for e in b['lists']:
   row=record(b['original'],b['author'],e['url'],e['year'],e.get('kind','夏季書單' if e['season']=='summer' else '年終書單'));row['bookId']=b['bookId'];add('gates',row)
 celebs=json.loads((ROOT/'docs/celebrities.json').read_text());catalog=json.loads((ROOT/'docs/global.json').read_text());known={b['id']:b for b in catalog['books']}
 for b in celebs['books']:
  for m in b['mentions']:
   row=record(b['original'],known.get(b['bookId'],{}).get('author',''),m['url'],m['year'],m['kind'],m['note']);row['bookId']=b['bookId'];add(m['person'],row)
 # Manually checked metadata records have a primary source, never third-party claims.
 seed_path=ROOT/'celebrity_history_seed.json'
 if seed_path.exists():
  for row in json.loads(seed_path.read_text()):
   person=row['person'];add(person,{k:v for k,v in row.items() if k!='person'})
 def update(source):
  src={k:v for k,v in source.items() if k!='parser'};prev=old.get(src['id'],{})
  for k in ('manualChecked','manualScope'):
   if k in prev:src[k]=prev[k]
  try:
   if source['parser'] is None:
    # Historical scope is explicit; changes to the archive are detected by checksum.
    body=fetch(src['url']);digest=hashlib.sha256(body.encode()).hexdigest()
    src.update(archiveChanged=bool(prev.get('digest') and digest!=prev['digest']),digest=digest)
    rows=[];status='archive-checked'
   else:
    rows=source['parser'](src['url']);status='partial' if WARNINGS.get(src['id']) else 'ok'
   src.update(lastAttempt=TODAY,lastSuccess=TODAY,status=status,error='; '.join(WARNINGS.get(src['id'],[]))[:500]);return src,rows
  except Exception as e:
   for k in ('digest','archiveChanged'):
    if k in prev:src[k]=prev[k]
   src.update(lastAttempt=TODAY,lastSuccess=prev.get('lastSuccess'),status='failed',error=type(e).__name__+': '+str(e)[:500]);return src,[]
 if refresh_sources:
  with cf.ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(update,SOURCES))
 else:results=[(dict(old[s['id']]),[]) for s in SOURCES]
 for src,rows in results:
  for row in rows:add(src['id'],row)
 # Verified title aliases only. A match never derives a Chinese title by translation.
 aliases=json.loads((ROOT/'celebrity_aliases.json').read_text()) if (ROOT/'celebrity_aliases.json').exists() else []
 original_ids={core(b['original']):b['bookId'] for b in celebs['books']}
 for row in allrows:
  row['bookId']=row.get('bookId') or original_ids.get(core(row['original']))
  for a in aliases:
   if core(row['original']) in [core(t) for t in a['originals']] and (not a.get('authorMatch') or re.search(a['authorMatch'],row['author'],re.I)):
    row['workKey']=a.get('workKey',row.get('workKey'));row['bookId']=a.get('bookId',row['bookId']);row['chinese']=a.get('chinese');row['editionNote']=a.get('editionNote','');break
  if row.get('bookId'):row['status']='已核實中文版'
  elif row.get('chinese'):row['status']='中文書名已確認，出版版本待核實'
  elif row['person']=='waki' and re.search('[\u4e00-\u9fff]',row['original']):row['status']='中文原始選書，版次待核實'
  else:row['status']='中文版本待核實'
  if row.get('bookId') and row['bookId'] not in {b['bookId'] for b in celebs['books']}:
   celebs['books'].append(dict(bookId=row['bookId'],original=row['original'],why='可開啟原推薦來源了解選書理由。',mentions=[]))
  if row.get('bookId'):
   b=next(b for b in celebs['books'] if b['bookId']==row['bookId']);m=dict(person=row['person'],year=row['year'],kind=row['kind'],source='原始推薦書單',url=row['url'],note=(row['note']+' '+row.get('editionNote','')).strip())
   if not any((v['person'],v['year'],v['url'])==(m['person'],m['year'],m['url']) for v in b['mentions']):b['mentions'].append(m)
 # Merge aliases of the same verified work within one source/year, while keeping
 # separate years and sources. Prefer Waki's actual Chinese heading over a
 # reconstructed English alias copied from the shared book shelf.
 clean=[];seen_records=set()
 for row in sorted(allrows,key=lambda r: 0 if r['person']=='waki' and re.search('[\u4e00-\u9fff]',r['original']) else 1):
  key=(row['person'],('id:'+str(row['bookId'])) if row.get('bookId') else row.get('workKey') or core(row['original']),row['year'],row['url'])
  if key not in seen_records:clean.append(row);seen_records.add(key)
 allrows=clean
 for src,_ in results:
  rows=[r for r in allrows if r['person']==src['id']];src['works']=len({('id:'+str(r['bookId'])) if r.get('bookId') else r.get('workKey') or core(r['original']) for r in rows});src['chineseWorks']=len({r['bookId'] for r in rows if r.get('bookId')});print(src['id'],src['status'],src['works'],src['chineseWorks'],flush=True)
 celebs['checked']=TODAY
 (ROOT/'docs/celebrities.json').write_text(json.dumps(celebs,ensure_ascii=False,indent=2)+'\n')
 data.update(lastAttempt=TODAY if refresh_sources else data.get('lastAttempt'),schedule='每週檢查公開來源；失敗保留前次紀錄',books=allrows,sources=[s for s,_ in results])
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':run()


