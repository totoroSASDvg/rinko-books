"""Daily public price observations. One checked URL per book/edition. No credentials on disk."""
import concurrent.futures as cf, re,json,datetime,subprocess,html,sys,os,time
from pathlib import Path
from urllib.parse import quote,urlparse
root=Path(__file__).resolve().parent
assets=root/'docs'
titles=json.loads((assets/'titles.json').read_text())
offers=json.loads((assets/'catalog.json').read_text())
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
day=now.date().isoformat()
def king(src,code):
 for segment in src.split('<h3 class="pdnamebox">')[1:]:
  if not segment.startswith('<a href="/basic/'+code+'/'):continue
  section=segment.split('data-cart-action="nextbuy"')[0]
  p=re.search('特價<b>([1-9][0-9]{1,4})</b>',section)
  if p and 'data-cart-action="add"' in section:return [int(p[1]),'可加入購物車']
  if '已停售' in section or '缺貨' in section:return [0,'缺貨或停售']
def san(src):
 m=re.search('優惠價</div>：.{0,220}?text-danger">([0-9]+)</span> 元',src,re.S)
 if m and '加入購物車' in src and re.search('庫存[： >]+[1-9]',src):return [int(m[1]),'有庫存']
 if '目前無法訂購' in src[:35000] and '優惠價' in src:return [0,'暫停訂購']
def jsonprice(src):
 for data in re.findall(r'<script[^>]+type=["\x27]application/ld\+json["\x27][^>]*>(.*?)</script>',src,re.S|re.I):
  try:item=json.loads(data)
  except ValueError:continue
  if not isinstance(item,dict) or item.get('@type') not in ['Book','Product']:continue
  offer=item.get('offers',{})
  if not isinstance(offer,dict) or offer.get('priceCurrency')!='TWD':continue
  p=str(offer.get('price','')).split('.')[0];status=str(offer.get('availability','')).split('/')[-1]
  if status=='InStock' and p.isdigit() and 20<=int(p)<30000:return [int(p),'有庫存']
  if status in ['OutOfStock','Discontinued']:return [0,'缺貨或停售']
def fetch(url):
 try:
  return subprocess.check_output(['curl','-fsS','--proto','=https','--max-time','16','--max-filesize','3000000',url],stderr=subprocess.DEVNULL).decode('utf8','replace')
 except Exception:return ''
def check(i):
 rows=offers[str(i)]
 q=titles[i-1].split('：')[0].replace('Ⅰ＋Ⅱ','').replace('Deep Work ','')
 if i>110:q=['投資中最簡單的事','軟技能','置身事內','長安的荔枝','價值 張磊','認知覺醒','顯微鏡下的大明','垃圾場長大的自學人生','鄉土中國','蘇東坡傳'][i-111]
 out={}; cache={}
 for k,f,u,pr,n,a in rows:
  if '--fast' in sys.argv and k not in [2,3,5]:continue
  if 'findbook.com.tw/' in u:continue
  if k==8 and now.weekday()!=0 and '--weekly' not in sys.argv:continue
  url='https://www.kingstone.com.tw/search/key/'+quote(q) if k==2 else u
  if url not in cache:cache[url]=fetch(url)
  src=cache[url]
  if not src:continue
  v=None
  if k==2:v=king(src,u.rstrip('/').split('/')[-1])
  elif k==3 and 'property="og:title"' in src:v=san(src)
  elif k==8 and a and html.escape(a,quote=False) in src and 'og:title' in src:v=[0,'平台收錄'] if '此书已下架' not in src and n!='平台標記停售' else [0,'平台標記停售']
  elif k==5 and 'reading.udn.com' in u:
   m=re.search(r'NT\$\s*(\d+)\s*加入購物車',re.sub('<[^>]+>',' ',src))
   if m:v=[int(m[1]),'琅琅讀墨']
  else:v=jsonprice(src)
  if v:out[f'{i}-{k}-{f}']=v
 return out
def prices():
 ids=list(range(1,121)); result={}
 if '--test' in sys.argv:ids=[1,2,3]
 with cf.ThreadPoolExecutor(10) as pool:
  for d in pool.map(check,ids):result.update(d)
 return result

def weekly(s,sm,kg):
 rows=[]
 for n,r,t in re.findall(r'href="/product/index/(\d+)"[^>]*>(\d+)\.<h3>(.*?)</h3>',sm):
  rows.append([int(r),html.unescape(t),'三民','https://www.sanmin.com.tw/product/index/'+n])
 for r,n,t in re.findall(r'class="rankbox">TOP<span>(\d+)</span></div>\s*<div class="coverbox">\s*<a href="/basic/(\d+)/\?lid=book_index_bestseller[^>]*>.{0,550}?<img alt="([^"]+)"',kg,re.S)[:10]:
  rows.append([int(r),html.unescape(t),'金石堂','https://www.kingstone.com.tw/basic/'+n+'/'])
 if not rows:return
 words=[('買在跌|決策|投資|股市|股票|半導體|ETF|晶片','投資與產業'),('退休|理財|金錢|財富','理財'),('AI|程式|資料庫|科技','科技'),('內臟|睡眠|運動|健康|血糖','健康'),('走讀|多益|攝影|旅行|旅遊|英語|日本','旅行與語言')]
 ranked=[]
 for r,t,shop,url in sorted(rows):
  subject=next((label for pattern,label in words if re.search(pattern,t)),'')
  if re.search('套書|套組|贈品|寫真|文具|月曆|試題',t):continue
  ranked.append((0 if subject else 1,r,t,shop+'第 '+str(r)+' 名 · '+(subject or '跨領域'),url))
 new=[];seen=set()
 for _,r,t,desc,url in sorted(ranked):
  key=re.split('[【： （(]',t)[0]
  if not key or key in seen or any(t.startswith(n) for n in titles):continue
  seen.add(key);new.append([t,desc,url])
  if len(new)==5:break
 if new:s.update(week=new,weekDate=day)
 s['chart']=[(t,shop+'第 '+str(r)+' 名',url) for r,t,shop,url in rows]
 s['chartsAt']=day

def apply(s,values):
 if not values:return
 if s.get('date')!=day:s['drops']=[]
 for key,(price,note) in values.items():
  s.setdefault('values',{})[key]=[price,note,day]
  series=s.setdefault('series',{}).setdefault(key,{})
  prior=[dt for dt in sorted(series) if dt<day]
  s['drops']=[entry for entry in s['drops'] if entry[0]!=key]
  if price>0:
   if prior and series[prior[-1]]>price:s['drops'].append([key,series[prior[-1]],price])
   series[day]=price
   low=s.setdefault('low',{});low[key]=min(low.get(key,price),price)
  for dt in prior[:-28]:del series[dt]
 s.update(date=day,count=len(values))

def monthly(s):
 if not s.get('chart'):return
 base=list(range(1,101));hits={}
 for i in base:
  if len(titles[i-1])<3:continue
  hits[i]=sum(1 for t,_,u in s['chart'] if t.startswith(titles[i-1]) or any(x[2]==u for x in offers[str(i)]))
 s['prev']=s.get('rank',base)
 s['rank']=sorted(base,key=lambda i:i-min(hits.get(i,0)*7,14))
 s['ranked']=day

if __name__=='__main__':
 target=assets/'state.json'
 state=json.loads(target.read_text()) if target.exists() else {}
 if not state.get('weekDate') or (now.date()-datetime.date.fromisoformat(state['weekDate'])).days>=7:
  weekly(state,fetch('https://www.sanmin.com.tw/promote/top'),fetch('https://www.kingstone.com.tw/book/bestseller/'))
 results=prices()
 if not results:sys.exit('No verified prices. Keeping last successful state.')
 apply(state,results)
 if state.get('ranked','')[:7]!=day[:7]:monthly(state)
 print(day,len(results),len(state.get('chart',[])),len(state.get('week',[])))
 target.write_text(json.dumps(state,ensure_ascii=False,separators=(',',':')))
