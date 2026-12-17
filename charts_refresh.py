"""Refresh official bookstore lists independently; retain last good data on failure."""
import concurrent.futures as cf
import datetime,json,re,unicodedata,urllib.request
from pathlib import Path
from urllib.parse import urljoin,quote
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent
TODAY=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
SOURCES=[
 dict(id='sanmin',name='三民',country='台灣',url='https://www.sanmin.com.tw/promote/top',category='總榜',period='榜期未公開；依官方當次頁面',rankType='rank'),
 dict(id='king',name='金石堂',country='台灣',url='https://www.kingstone.com.tw/bestseller/shop/book/',category='分類暢銷榜',period='門市＋網路銷售，雙週更新；起訖日未公開',rankType='rank'),
 dict(id='kino',name='紀伊國屋',country='日本',url='https://www.kinokuniya.co.jp/disp/CKnRankingPageCList.jsp?dispNo=107002001001&vTp=w',category='綜合週榜',period='',rankType='rank'),
 dict(id='bam',name='Books-A-Million',country='美國',url='https://www.booksamillion.com/bambestsellers?mobile=no',category='小說暢銷',period='官方每週更新；起訖日未公開',rankType='order'),
 dict(id='water',name='Waterstones',country='英國',url='https://www.waterstones.com/books/bestsellers',category='全書暢銷排序',period='即時頁面；統計期間未公開',rankType='order')]
def text(x):return x.get_text(' ',strip=True) if x else ''
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t)).lower()
def core(t):return norm(re.split(r'[:：〔【（(〖]',t)[0])
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; RinkoBooks/1.0)'})
 with urllib.request.urlopen(req,timeout=35) as r:return r.read().decode(r.headers.get_content_charset() or 'utf-8',errors='replace')
def parse(src,raw):
 s=BeautifulSoup(raw,'html.parser');charts=[];kind=src['id']
 def entry(a,author,rank,cover=''):
  title=text(a)
  if not title or not a.get('href'):raise ValueError('Missing title or link')
  url=urljoin(src['url'],a['href']);isbn=re.search(r'(97[89]\d{10})(?:\D|$)',url)
  return dict(title=title,author=author,rank=rank if src['rankType']=='rank' else None,position=rank,url=url,isbn=isbn[1] if isbn else '',cover=urljoin(src['url'],cover) if cover else '')
 if kind=='king':
  for sec in s.select('section.bboardonefield'):
   rows=[]
   for li in sec.select('li.modProList'):
    a=li.select_one('.modProName a');r=li.select_one('.modProRank span');img=li.select_one('img')
    rows.append(entry(a,text(li.select_one('.modProAuthor a')),int(text(r)),img.get('src','') if img else ''))
   charts.append(dict(category=text(sec.select_one('h2')),items=rows[:10]))
 elif kind=='kino':
  rows=[]
  for li in s.select('.rankingList'):
   a=li.select_one('h3 a');rank=li.select_one('.rankingLabel span');img=li.select_one('.listphoto img')
   rows.append(entry(a,text(li.select_one('.details p')),int(text(rank)),img.get('src','') if img else ''))
  period=next((t for t in s.stripped_strings if re.fullmatch(r'\d+月\d+日 ～ \d+月\d+日のベストセラー',t)),None)
  if not period:raise ValueError('Weekly period missing')
  charts=[dict(category=src['category'],period=period+'（來源未標年份，擷取日 '+TODAY+'）',items=[r for r in rows if r['rank']<=10])]
 elif kind=='sanmin':
  rows=[]
  for li in s.select('.sProduct'):
   a=li.select_one('.Title a');r=re.match(r'(\d+)\.',text(a))
   if not r:continue
   img=li.select_one('img');row=entry(a,text(li.select_one('.Author .text-green')).removesuffix('-著'),int(r[1]),img.get('data-src','') if img else '')
   row['title']=text(a.select_one('h3'));rows.append(row)
  charts=[dict(category=src['category'],items=rows[:10])]
 elif kind=='water':
  selected=s.select_one('option[value="bestselling"][selected]')
  if not selected:raise ValueError('Page no longer sorted by bestsellers')
  rows=[]
  for a in s.select('a.title[href^="/book/"]')[:10]:
   wrap=a.find_parent(class_='inner');img=wrap.select_one('img');rows.append(entry(a,text(wrap.select_one('.author')),len(rows)+1,img.get('data-src','') if img else ''))
  charts=[dict(category=src['category'],items=rows)]
 elif kind=='bam':
  sec=next((v for v in s.select('.feature2-control') if text(v.select_one('.moduleHeaderLeft'))=='Fiction'),None)
  if not sec:raise ValueError('Fiction bestseller section missing')
  rows=[]
  for li in sec.select('li[data-cnstrc-item-name]')[:10]:
   a=li.select_one('.product-image-text > a');img=li.select_one('img');row=entry(a,text(a.select_one('div')),len(rows)+1,img.get('data-splide-lazy','') if img else '')
   row['title']=li['data-cnstrc-item-name'];rows.append(row)
  charts=[dict(category=src['category'],items=rows)]
 if not charts:raise ValueError('No recognized chart')
 for chart in charts:
  items=chart['items'];ranks=[x['rank'] if x['rank'] is not None else x['position'] for x in items]
  if not 5<=len(items)<=10 or ranks!=list(range(1,len(items)+1)):raise ValueError('Incomplete or invalid top ten: '+str(ranks))
  chart.setdefault('period',src['period'])
 return charts

def enrich(sources):
 # Identity merges require matching title AND author. Explicit cross-language aliases
 # carry an official source; unknown editions remain pending, never machine-translated.
 aliases=json.loads((ROOT/'chart_aliases.json').read_text())
 works={}
 for source in sources:
  for chart in source.get('charts',[]):
   for b in chart['items']:
    k=core(b['title'])+'|'+norm(b['author']);b['workKey']=k
    b['chinese']=dict(status='中文版本待核實')
    if source['country']=='台灣' and re.search('[\u4e00-\u9fff]',b['title']):
     b['chinese']=dict(status='中文書目已核實',title=b['title'],url=b['url'],language='中文；版次以官方書頁為準')
    for alias in aliases:
     if core(b['title']) in [core(t) for t in alias['titles']]:
      b['workKey']=alias['id'];b['chinese']=alias['chinese'];break
    # Same exact English title/author can share a Chinese edition verified elsewhere.
    if b['chinese'].get('url'):works[b['workKey']]=b['chinese']
 for source in sources:
  for chart in source.get('charts',[]):
   for b in chart['items']:
    if b['workKey'] in works:b['chinese']=works[b['workKey']]

def run():
 p=ROOT/'docs/charts.json';data=json.loads(p.read_text()) if p.exists() else {'sources':[]}
 old={s['id']:s for s in data['sources']}
 def update(src):
  try:
   charts=parse(src,fetch(src['url']))
   return dict(**src,charts=charts,lastAttempt=TODAY,lastSuccess=TODAY,status='ok',error='')
  except Exception as e:
   return dict(**src,charts=old.get(src['id'],{}).get('charts',[]),lastAttempt=TODAY,lastSuccess=old.get(src['id'],{}).get('lastSuccess'),status='failed',error=type(e).__name__+': '+str(e)[:180])
 with cf.ThreadPoolExecutor(max_workers=5) as pool:sources=list(pool.map(update,SOURCES))
 enrich(sources)
 data=dict(lastAttempt=TODAY,schedule='每日台灣時間 07:17 排程檢查；實際執行可能延遲',sources=sources)
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 print([(s['id'],s['status'],sum(len(c['items']) for c in s['charts']),s['error']) for s in sources])
if __name__=='__main__':run()
