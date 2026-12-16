"""Fetch public book-news feeds and check a rotating set of discovery sources."""
import concurrent.futures as cf,datetime,json,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent;PATH=ROOT/'docs/radar.json'
DAY=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
def fetch(url):
 if not url.startswith('https://'):return ''
 try:return subprocess.check_output(['curl','-fsSL','--proto','=https','--connect-timeout','8','--max-time','16','--max-filesize','2000000',url],stderr=subprocess.DEVNULL).decode('utf-8','replace')
 except Exception:return ''
def run():
 data=json.loads(PATH.read_text());old=data.get('lastAttempt')
 if old and (datetime.date.fromisoformat(DAY)-datetime.date.fromisoformat(old)).days<7:return
 sources=data['sources'];start=data.get('cursor',0)%len(sources);todo=(sources+sources)[start:start+8]
 def check(s):
  src=fetch(s['url'])
  s['attempt']=DAY
  if src and len(src)>1000 and re.search(r'<(?:title|h1)[ >]',src,re.I) and not re.search('Just a moment|Access Denied|Verify you are human',src,re.I):
   s.update(reachable=DAY)
  return s
 with cf.ThreadPoolExecutor(4) as p:list(p.map(check,todo))
 fresh=[]
 for id,url in [('guardian','https://www.theguardian.com/books/rss'),('npr','https://feeds.npr.org/1032/rss.xml')]:
  src=fetch(url)
  try:root=ET.fromstring(src)
  except ET.ParseError:continue
  prior={n['url']:n for n in data.get('news',[]) if n['source']==id}
  rows=[]
  for item in root.findall('./channel/item')[:6]:
   title=item.findtext('title');link=item.findtext('link');date=item.findtext('pubDate')
   if not title or not link or not link.startswith('https://'):continue
   host=urlparse(link).netloc;allowed={'guardian':'theguardian.com','npr':'npr.org'}[id]
   if host!=allowed and not host.endswith('.'+allowed):continue
   news=dict(source=id,title=title,url=link,published=date,checked=DAY)
   if prior.get(link,{}).get('title')==title and prior[link].get('titleZh'):news['titleZh']=prior[link]['titleZh']
   rows.append(news)
  if rows:
   fresh.extend(rows)
   for s in sources:
    if s['id']==id:s['feedSuccess']=DAY
   data['news']=[n for n in data.get('news',[]) if n['source']!=id]+rows
 # Known translation-title searches are candidates only. Publish a Chinese edition
 # after the official catalog matches both the title and the author.
 from global_refresh import lookup
 queries=[(b,q) for b in data['books'] if not b.get('chinese') for q in b.get('translationSearch',[])]
 def translation(pair):
  b,q=pair
  return b,lookup([q[0],q[1],b['region'],'待核實',b['category']])
 with cf.ThreadPoolExecutor(4) as pool:
  for b,result in pool.map(translation,queries):
   if not result or b.get('chinese'):continue
   b.update(chinese=result['title'],edition='簡體中文',chineseUrl=result['url'],chineseChecked=DAY)
   b['why']='已找到中文出版書目，可先試讀，再決定是否加入閱讀計畫。'
 if fresh:data['updated']=DAY
 data['lastAttempt']=DAY;data['cursor']=(start+8)%len(sources)
 PATH.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
 print('Radar',DAY,'feed items',len(fresh),'sources checked',len(todo))
if __name__=='__main__':run()
