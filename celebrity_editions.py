"""Resolve curated original/Chinese title aliases against publisher-backed records.
Aliases are search hints; title + author must both match before assigning a book ID.
"""
import concurrent.futures as cf,datetime,json
from pathlib import Path
from gates_import import lookup,DATE
ROOT=Path(__file__).resolve().parent

def run():
 status_path=ROOT/'docs/edition-check.json';status=json.loads(status_path.read_text()) if status_path.exists() else {}
 if status.get('checked') and (datetime.date.fromisoformat(DATE)-datetime.date.fromisoformat(status['checked'])).days<7:return
 rows=json.loads((ROOT/'edition_queries.json').read_text());aliases=json.loads((ROOT/'celebrity_aliases.json').read_text());known_aliases={t for a in aliases if a.get('bookId') for t in a['originals']}
 rows=[r for r in rows if r['original'] not in known_aliases]
 catalog=json.loads((ROOT/'docs/catalog.json').read_text())
 catalog_urls={offer[2]:int(i) for i,offers in catalog.items() for offer in offers}
 state=json.loads((ROOT/'docs/global.json').read_text());known={b['sourceId']:b for b in state['books']};matched=[];pending=[]
 with cf.ThreadPoolExecutor(max_workers=6) as pool:results=list(pool.map(lookup,rows))
 for row,b in results:
  if not b:pending.append(row['original']);continue
  if str(b['bookId']) in known:book=known[str(b['bookId'])]
  elif b['readerLink'].replace('/reader/','/bookDetail/') in catalog_urls:
   url=b['readerLink'].replace('/reader/','/bookDetail/');book=dict(id=catalog_urls[url],url=url)
  else:
   book=dict(id=max([120]+[v['id'] for v in known.values()])+1,sourceId=str(b['bookId']),title=b['title'],author=b['author'],region=row.get('region','美國'),originalLanguage=row.get('originalLanguage','英語'),category=row['category'],cover=b['cover'].replace('/s_','/t6_'),url=b['readerLink'].replace('/reader/','/bookDetail/'),reader=b['readerLink'],publisher=b['publisher'],translator=b.get('translator',''),language='簡體中文',checked=DATE,query=row['aliases'][0],selection='名人書單中文版本核實')
   known[book['sourceId']]=book
  aliases.append(dict(originals=[row['original']],bookId=book['id'],evidence=book['url']));matched.append(row['original'])
 state['books']=sorted(known.values(),key=lambda b:b['id'])
 (ROOT/'docs/global.json').write_text(json.dumps(state,ensure_ascii=False,separators=(',',':')))
 (ROOT/'celebrity_aliases.json').write_text(json.dumps(aliases,ensure_ascii=False,indent=2)+'\n')
 status_path.write_text(json.dumps(dict(checked=DATE,matched=matched,pending=pending),ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(dict(verified=len(matched),pending=len(pending),total=len(state['books'])+120),ensure_ascii=False),flush=True)
if __name__=='__main__':run()

