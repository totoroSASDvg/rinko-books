(async function(){

window.zoomBook=function(btn){
 const box=document.querySelector('#viewer'),img=btn.querySelector('img'),big=box.querySelector('img')
 big.src=img.src;big.alt=img.alt;box.querySelector('strong').textContent=btn.closest('article').querySelector('a').textContent
 box.onclick=e=>{if(e.target===box||e.target===big)box.close()};box.showModal()
}
window.addEventListener('beforeprint',()=>document.querySelectorAll('.book img').forEach(x=>x.loading='eager'))


const h=t=>String(t??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const convert=window.OpenCC?.Converter({from:'tw',to:'cn'})||((s)=>s)
const normalize=t=>convert(String(t).normalize('NFKC')).toLowerCase().replace(/[\s\p{P}]/gu,'')
let globalData={books:[]};
try{const r=await fetch('global.json');if(r.ok)globalData=await r.json()}catch{}
let celebrityData={people:[],books:[]},celebrityLoadFailed=false;
try{const r=await fetch('celebrities.json');if(!r.ok)throw Error();celebrityData=await r.json()}catch{celebrityLoadFailed=true}
let celebrityHistory={books:[],sources:[]};try{const r=await fetch('celebrity-history.json');if(r.ok)celebrityHistory=await r.json()}catch{}
let recommendationData={books:[],sources:[]},recommendationLoadFailed=false;
try{const r=await fetch('radar.json');if(!r.ok)throw Error();recommendationData=await r.json()}catch{recommendationLoadFailed=true}
const guidance={
 '投資':'適合檢查選股依據、估值與企業品質。閱讀時把書中市場和台股制度分開比較。',
 '交易':'適合搭配交易紀錄表。先驗證方法的前提、交易成本和回撤。',
 '理財':'先估計自己的支出，再比較書中的儲蓄、配置與退休假設。',
 '科技':'適合補足 IT 與程式開發的基礎。工具版本可能已改變，可先試讀目錄。',
 '產業':'從企業經營和技術變化看產業。舊案例可與近期公告對照。',
 '學習':'挑一個方法實際用在英文或工作上，再決定要不要完整閱讀。',
 '健康':'作為科普和生活習慣的閱讀材料。涉及診斷或用藥時請與醫療人員討論。',
 '經濟':'適合擴大投資的背景知識。先分清楚理論假設、歷史案例與當前情況。',
 '旅行':'可以從地方、城市或文化切入，和自己的旅行照片一起閱讀。',
 '思考':'適合練習辨認論證的前提與反例，對研究和決策都有幫助。',
 '歷史':'從時代背景理解制度與社會變化。可和其他作者的觀點對讀。',
 '文學':'想拓展不同文化的閱讀視野，可以先試讀開頭，再按文風與題材挑選。',
 '生活':'適合從日常經驗思考關係、選擇與生活節奏。',
 '科普':'先從自己最常問的科學問題開始，留意研究年代及後續進展。',
 '科幻':'喜歡科技和解決問題時，可以從這一類的中文譯本開始。',
 '奇幻':'想在旅途或休息時間沉浸故事，可以先試讀，確認世界觀和敘事節奏。',
 '推理':'適合喜歡蒐集線索、推翻假設的人，先讀試閱可避免劇透。'
}
const globalById=new Map(globalData.books.map(b=>[b.id,b]));
for(const b of globalData.books){
 const item=document.createElement('article');item.hidden=true;item.dataset.c=b.category;item.dataset.region=b.region;item.dataset.lang=b.originalLanguage
 item.innerHTML='<em>'+b.id+'</em><button class="book" aria-label="放大書封" onclick="zoomBook(this)"><img loading="lazy" alt="'+h(b.title)+'書封" src="'+h(b.cover)+'"></button><div><span class="tag">'+h(b.category)+' · 中文譯本／中文作品</span><a href="'+h(b.url)+'" target="_blank" rel="noopener">'+h(b.title)+'</a><aside>'+h(b.author)+'</aside><p class="hint">'+h(b.region)+' · 原文 '+h(b.originalLanguage)+'<br>'+h(b.language)+' · '+h(b.publisher)+'</p></div><div>'+h(guidance[b.category]||guidance.文學)+'<p class="hint">微信讀書書目核對 '+h(b.checked)+'。此版本的全文權限與費用以登入後為準。</p><p><a class="source" href="'+h(b.reader)+'" target="_blank" rel="noopener">開啟中文閱讀頁</a> · <a class="source" href="https://www.sanmin.com.tw/search/index/?qu='+encodeURIComponent(b.query)+'" target="_blank" rel="noopener">搜尋其他中文版本</a></p></div>'
 document.querySelector('#list').append(item)
}

if(!document.querySelector('#shelves .foreignworkstab')){const button=document.createElement('button');button.className='foreignworkstab';button.textContent='國外作品';document.querySelector('#shelves').append(button)}
const books=Array.from(document.querySelectorAll('article')),tabs=Array.from(document.querySelectorAll('section button')),shelves=Array.from(document.querySelectorAll('#shelves button')),q=document.querySelector('input'),cat=document.querySelector('select'),list=document.querySelector('#list');
const sets=[Array.from({length:100},(_,i)=>i+1),[2,102,101,15,25,106,18,4,21,33],[1,103,5,3,110,11,19,38,31,48],[12,6,16,13,105,24,104,26,7,10],[107,14,28,108,49,58,32,67,109,44],Array.from({length:10},(_,i)=>111+i)]
const originalNames=new Map([[107,'Shoe Dog'],[14,'Chip War'],[28,'Project Hail Mary'],[108,'Good Strategy/Bad Strategy'],[49,'The Art of Travel'],[58,'容疑者Xの献身'],[32,'Deep Work'],[67,'Why Fish Don’t Exist'],[109,'ノルウェイの森'],[44,'Factfulness']]);
const lead=['按名次縮小範圍，再用類型或關鍵字篩選。','從交易紀律讀到半導體研究。先拿最近一筆交易練習，分開記錄決策品質和損益。','先估算退休支出，再比較三桶金與長期配置。第 1、2 本適合搭配閱讀。','給日常生活、IT 工作與旅行的書單。忙碌時先讀《清單革命》，休假可帶《單車失竊記》。','精選海外作者的作品，附原文書名方便找原版。書名連到繁體中文版。','2026/12/16 已核對微信讀書官方書頁。保留平台簡體書名，也可用繁體短書名搜尋。閱讀權限、費用與地區限制以登入後為準。']
const levels=[100,50,30,10];let mode=6,stage=0,active=[],latest="",topic='';
const offers=await (await fetch("catalog.json")).json();
for(const b of globalData.books)offers[b.id]=[[8,1,b.url,0,'平台收錄',b.title,b.checked]];
const $=s=>document.querySelector(s), stores=['博客來','誠品','金石堂','三民','TAAZE','讀墨','Kobo','HyRead','微信讀書','京東讀書','BOOK☆WALKER','Pubu','Google Play 圖書','momoBOOK','Hami書城','Kindle','Apple Books'], shop=$('#shop'),fmt=$('#fmt'),priced=$('#priced'),key='rinko.wish.2026.v1';
const picks=new Set();let saved=true;
try{for(let n of JSON.parse(localStorage.getItem(key)||'[]'))if(Number.isInteger(n)&&n>0&&n<=books.length)picks.add(n)}catch{saved=false}
const title=b=>b.querySelector('a').textContent
const platformEntries=new Map([[10,'https://www.bookwalker.com.tw/'],[11,'https://www.pubu.com.tw/'],[12,'https://play.google.com/store/books?hl=zh_TW'],[13,'https://momobook.momoshop.com.tw/ebooks'],[14,'https://www.hamibook.com.tw/'],[15,'https://www.amazon.com/Kindle-eBooks/b?node=154606011'],[16,'https://www.apple.com/tw/apple-books/']]);
const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
stores.forEach((p,i)=>shop.add(new Option(p,i)))
sets.push(books.map((b,i)=>i+1),[])
// Explicit editorial picks: catalog expansion must never append to this shelf.
sets[3]=[12,6,16,13,105,24,104,26,7,10,14,17,20,22,23,27,28,30,32,34,35,37,44,49,52,58,67,72,83,108]
lead[3]='目前有 '+sets[3].length+' 本編輯選書，每本附具體閱讀理由；這是選書結果，不是收錄上限。找其他作品可用主題或全部書庫；新書入庫不等同編輯推薦。'
shelves[3].textContent='編輯精選 ('+sets[3].length+')'
lead.push('共 '+books.length+' 部作品，包含原榜和已核對中文版本的全球選書。','按勾選時間排列。取消勾選會從清單移除。匯入時合併清單，保留原有選擇。')
sets.push([...globalData.books.map(b=>b.id),...books.slice(0,120).map((b,i)=>i+1)]);
lead.push('跨地區、語言與領域的中文選書庫。新增書目以微信讀書官方資料核對，含簡體版。地區指作者或作品的文化關聯，跨國作家可能不只一地；原文語言為策選資料。這是持續擴充的選書，不代表全球全部出版品或全球銷量排名。')
sets.push([]);lead.push('全球代表性來源與推薦書，先核對中文版本再選讀。');
const celebrityBooks=new Map(celebrityData.books.map(b=>[b.bookId,b]));
const celebrityPeople=new Map(celebrityData.people.map(p=>[p.id,p]));
sets.push([...celebrityBooks.keys()]);
lead.push('收錄 '+celebrityData.people.length+' 位人物、'+celebrityData.books.length+' 本已核對中文的推薦作品。同書合併，推薦年份及來源分開記錄；完整原文紀錄與補齊進度見下方，未核實中文的原文書仍保留。');
shelves[10].textContent='名人書單 ('+celebrityData.books.length+')';
sets.push([]);lead.push('台灣、日本、美國、英國主要書店的暢銷榜。正式名次與暢銷頁順序分開標示；各店榜期分開看。');
const labels=['紙本','電子書']
const region=$('#region'),language=$('#language'),sort=$('#sort');
for(const v of new Set(globalData.books.map(b=>b.region)))region.add(new Option(v,v));
for(const v of new Set(globalData.books.map(b=>b.originalLanguage)))language.add(new Option(v,v));
shelves[6].textContent='全部書庫 '+books.length;
$('#globalcount').textContent='現有 '+books.length+' 本 · 全球加選 '+globalData.books.length+' 本 · '+new Set(globalData.books.map(b=>b.region)).size+' 個文化地區 · '+new Set(globalData.books.map(b=>b.originalLanguage)).size+' 種原文語言';
let shown=60;

const topicGroups=[
 ['投資理財',['投資','交易','理財','經濟']],
 ['文學小說',['文學','科幻','奇幻','推理']],
 ['歷史文化',['歷史']],
 ['科技產業',['科技','產業','科普']],
 ['心理思考',['思考']],
 ['工作學習',['工作','學習']],
 ['健康生活',['健康','生活']],
 ['旅行攝影',['旅行']]
];
// Correct known subject labels without changing any book IDs or wish records.
for(const [id,category] of [[28,'科幻'],[67,'科普'],[88,'經濟'],[90,'歷史'],[117,'歷史'],[120,'歷史']]){
 const b=books[id-1];b.dataset.c=category;
 const tag=b.querySelector('.tag');tag.textContent=tag.textContent.replace(/^[^·]+/,category+' ')
}
// Derive category shelves from the whole loaded catalog, preserving the original
// highlighted order. These lists must not be capped at the ten initial examples.
const mergeIds=(first,more)=>[...new Set([...first,...more])];
const idsWhere=predicate=>books.flatMap((b,i)=>predicate(b,i+1)?[i+1]:[]);
sets[1]=mergeIds(sets[1],idsWhere(b=>['投資','交易','經濟'].includes(b.dataset.c)));
sets[2]=mergeIds(sets[2],idsWhere(b=>b.dataset.c==='理財'));
// Initial 120 records predate language metadata. Their Chinese-original works
// are explicitly excluded; subsequent records use their verified original language.
const chineseOriginalIds=new Set([3,4,9,10,15,22,24,35,45,51,56,60,68,71,74,79,81,86,92,99,103,104,110,111,113,114,115,116,117,119,120]);
const overseasWorks=mergeIds(sets[4],idsWhere((b,id)=>id<=120?!chineseOriginalIds.has(id):Boolean(globalById.get(id)?.originalLanguage)&&globalById.get(id).originalLanguage!=='中文'));
const overseasWorkIds=new Set(overseasWorks),overseasEvidence=new Map();
const addOverseasEvidence=(id,evidence)=>{
 if(!overseasWorkIds.has(id)||!books[id-1])return;
 const rows=overseasEvidence.get(id)||[];
 if(!rows.some(row=>row.kind===evidence.kind&&row.label===evidence.label&&row.url===evidence.url))rows.push(evidence);
 overseasEvidence.set(id,rows);
};
// Only explicitly selected works receive an editorial reason. Generic category
// guidance, a platform listing, nationality and original language are not evidence.
for(const id of new Set([...sets[3],...originalNames.keys()])){
 const reason=id<=120?books[id-1]?.lastElementChild.textContent.trim():globalById.get(id)?.editorialReason;
 if(reason&&reason.length>=12)addOverseasEvidence(id,{kind:'本站編輯選書',label:'選讀理由',reason});
}
const recommendationKinds=new Set(['夏季書單','年終書單','年度書單','年度最愛書單','年度喜愛書單','股東信','股東信推薦','出版社薦語','演講提及並肯定','蒙格與編者考夫曼共同列名的附錄選書','讀書會選書','歐普拉書會選書','推薦書目彙編','新書推薦']);
for(const b of celebrityData.books){
 for(const m of b.mentions||[]){
  if(!recommendationKinds.has(m.kind)||!m.url?.startsWith('https://'))continue;
  addOverseasEvidence(b.bookId,{kind:m.kind,label:(celebrityPeople.get(m.person)?.name||m.person)+(m.year?' · '+m.year+'年':' · 推薦年份未註明'),url:m.url,note:m.note});
 }
}
const recommendationSources=new Map(recommendationData.sources.map(s=>[s.id,s]));
for(const b of recommendationData.books){
 if(!b.bookId)continue;
 for(const m of b.mentions||[]){
  if(m.url?.startsWith('https://')&&m.claim)addOverseasEvidence(b.bookId,{kind:'獲獎／選書紀錄',label:(recommendationSources.get(m.source)?.name||m.source)+' · '+m.claim,url:m.url});
 }
 if(!originalNames.has(b.bookId)&&b.original)originalNames.set(b.bookId,b.original);
}
sets[4]=overseasWorks.filter(id=>overseasEvidence.has(id));
sets.push(overseasWorks);
lead.push('依目前書庫收錄海外作品與原文非中文作品。這是作品分類，不代表每本都經過推薦評選；想看附推薦依據的選書，請開啟「國外好書」。新作品符合分類就會加入，不設固定本數上限。');
shelves[12].textContent='國外作品 ('+overseasWorks.length+')';

sets[5]=idsWhere((b,id)=>(offers[id]||[]).some(o=>o[0]===8));
for(const [idx,name] of [[1,'投資'],[2,'理財'],[4,'國外好書'],[5,'微信讀書']])shelves[idx].textContent=name+' ('+sets[idx].length+')';
lead[1]='依目前書庫自動收錄投資、交易與經濟類作品，保留原有精選順序。新書符合分類便會加入；可再按類型、書名與通路篩選。';
lead[2]='依目前書庫自動收錄理財類作品，保留原有精選順序。新書符合分類便會加入；閱讀時比較各書的支出、儲蓄與退休假設。';
lead[4]='從國外作品中收錄有明確推薦紀錄、獲獎來源或本站具體選書理由的書，每本均顯示入選依據。新書有合格依據便會加入，不設固定本數上限。想看所有海外作品，請開啟「國外作品」。'+((celebrityLoadFailed||recommendationLoadFailed)?'部分推薦資料載入失敗，暫顯示已載入的依據。':'');
lead[5]='依已核對的微信讀書書目自動收錄，保留平台簡體書名，也可用繁體搜尋。新核實書目會加入；全文權限、費用及地區限制以登入平台後為準。';
for(const b of celebrityData.books)if(!originalNames.has(b.bookId)&&/[A-Za-z]/.test(b.original)&&!/[\u4e00-\u9fff]/.test(b.original))originalNames.set(b.bookId,b.original);
const assignedCategories=new Set(topicGroups.flatMap(([,categories])=>categories));
const extraCategories=[...new Set(books.map(b=>b.dataset.c))].filter(c=>!assignedCategories.has(c));
if(extraCategories.length)topicGroups.push(['其他主題',extraCategories]);
const topicPanel=document.createElement('div');topicPanel.id='topic-panel';
topicPanel.innerHTML='<p class="topic-heading">依主題找書 <span class="hint">主題收錄不等於精選推薦</span></p><div id="topics" role="group" aria-label="書庫主題"></div>';
$('#lead').after(topicPanel);
for(const [name,categories] of topicGroups){
 const button=document.createElement('button');button.type='button';button.dataset.topic=name;
 button.textContent=name+' ('+books.filter(b=>categories.includes(b.dataset.c)).length+')';
 button.setAttribute('aria-pressed','false');
 button.onclick=()=>{mode=6;stage=0;display();topic=name;shown=60;filter()};
 $('#topics').append(button)
}
const topicMatches=b=>!topic||topicGroups.find(([name])=>name===topic)[1].includes(b.dataset.c);
let celebrityPerson='';
const celebrityPanel=document.createElement('div');celebrityPanel.id='celebrity-controls';celebrityPanel.hidden=true;
celebrityPanel.innerHTML='<p class="topic-heading">跟誰找書？</p><div id="celebrity-people" role="group" aria-label="推薦人物"></div><p id="celebrity-person-info" class="hint"></p>';
$('#lead').after(celebrityPanel);
const historyPanel=document.createElement('details');historyPanel.id='celebrity-history';celebrityPanel.append(historyPanel);
const celebrityMatches=b=>mode!==10||!celebrityPerson||celebrityBooks.get(+b.dataset.id)?.mentions.some(m=>m.person===celebrityPerson);
for(const person of [{id:'',name:'全部人物'},...celebrityData.people]){
 const button=document.createElement('button');button.type='button';button.dataset.person=person.id;
 const count=person.id?celebrityData.books.filter(b=>b.mentions.some(m=>m.person===person.id)).length:celebrityData.books.length;
 const allCount=new Set(celebrityHistory.books.filter(b=>!person.id||b.person===person.id).map(b=>b.bookId?'book:'+b.bookId:(b.workKey||normalize(b.original)))).size;button.textContent=person.name+' ('+count+' 中文／'+allCount+' 部)';
 button.onclick=()=>{celebrityPerson=person.id;shown=60;filter()};
 $('#celebrity-people').append(button)
}

function status(msg=''){
 $('#mine').textContent='想讀清單 ('+picks.size+')'
 $('#save').textContent=msg+(saved?(mode===7?'想讀只存在本機，換裝置請匯出後匯入。':''):'此環境無法永久儲存，離開前請到想讀清單匯出。')
}
function persist(msg=''){try{localStorage.setItem(key,JSON.stringify([...picks]));saved=true}catch{saved=false}status(msg);alerts()}
function selected(x){return (shop.value===''||+shop.value===x[0])&&(fmt.value===''||+fmt.value===x[1])&&(!priced.checked||x[3]>0)}
function market(i){
 const data=offers[i]||[], b=books[i-1]
 const displayPrice=[0,1].map(f=>{
 const available=data.filter(x=>x[1]===f&&x[3]>0&&selected(x)).sort((a,b)=>a[3]-b[3]);const fresh=available.filter(x=>x[6]===latest);const arr=fresh.length?fresh:available
 if(!arr.length)return ''
 const best=arr.filter(x=>x[3]===arr[0][3])
 return labels[f]+(fresh.length?'':'上次')+(arr.length>1?'最低參考':'參考')+' NT$'+arr[0][3]+'（'+best.map(x=>stores[x[0]]).join('、')+'）'
 }).filter(Boolean).join(' · ')
 b.querySelector('.low').textContent=displayPrice
}
function cells(i){
 const data=offers[i]||[]
 function cell(k,f){
 const x=data.find(x=>x[0]===k&&x[1]===f)
 if(!x&&f===1&&platformEntries.has(k))return '<span><a href="'+esc(platformEntries.get(k))+'" target="_blank" rel="noopener">前往平台</a><span class="hint">此書上架待確認</span></span>'
 if(!x)return '<span class="unknown">'+(k>=5&&f===0?'—':'尚未確認')+'</span>'
 const [p,type,url,price,note]=x
 return '<span><a href="'+esc(url)+'" target="_blank" rel="noopener">'+(price?'NT$'+price+' · ':'')+esc(note)+'</a><span class="hint">'+(x[6]||'2026-12-16')+(x[7]?'<br>追蹤最低 $'+x[7]:'')+'</span></span>'
 }
 return '<summary>通路與價格 · '+new Set(data.map(x=>x[0])).size+' 家有紀錄</summary><p class="hint">價格可能變動，點連結確認版次與庫存。</p><span class="line"><b>通路</b><b>紙本</b><b>電子書</b></span>'+stores.map((n,k)=>'<span class="line"><span>'+n+'</span>'+cell(k,0)+cell(k,1)+'</span>').join('')+'<p class="hint">— 不適用。書目頁與館藏不保證可購買。找書網為比價來源。</p>'
}
books.forEach((b,j)=>{
 const i=j+1;b.dataset.id=i
 const evidence=overseasEvidence.get(i);
 if(evidence){
  const notes=document.createElement('div');notes.className='overseas-evidence';
  notes.innerHTML='<p><strong>為什麼入選國外好書？</strong></p><ul>'+evidence.map(row=>'<li><strong>'+h(row.kind)+'</strong> · '+h(row.label)+(row.reason?'<br>'+h(row.reason):'')+(row.url?'<br><a class="source" href="'+h(row.url)+'" target="_blank" rel="noopener">查看原始來源</a>':'')+(row.note?'<br><span class="hint">'+h(row.note)+'</span>':'')+'</li>').join('')+'</ul>';
  b.lastElementChild.append(notes);
 }
 const celebrityBook=celebrityBooks.get(i);
 if(celebrityBook){
  const notes=document.createElement('div');notes.className='celebrity-notes';
  notes.innerHTML='<p><strong>推薦紀錄</strong> · '+h(celebrityBook.original)+'</p><p class="hint">選讀提示：'+h(celebrityBook.why)+'</p>'+celebrityBook.mentions.map(m=>'<p><strong>'+h(celebrityPeople.get(m.person)?.name)+'</strong> · '+(m.year?h(m.year)+'年':'推薦年份未註明')+' · '+h(m.kind)+'<br><a class="source" href="'+h(m.url)+'" target="_blank" rel="noopener">'+h(m.source)+'</a>'+(m.note?'<br><span class="hint">'+h(m.note)+'</span>':'')+'</p>').join('')+'<p class="hint">推薦紀錄核對 '+h(celebrityData.checked)+'。下方通路為已收錄的中文版，未表示推薦者讀的是該中文版。</p>';
  b.lastElementChild.append(notes)
 }
 const wx=offers[i]?.find(x=>x[0]===8)
 const body=b.lastElementChild, left=b.querySelector('aside').parentElement
 const label=document.createElement('label');label.className='wish';label.innerHTML='<input type="checkbox">想讀'
 const box=label.firstChild;box.setAttribute('aria-label','想讀 '+title(b));box.checked=picks.has(i)
 box.onchange=()=>{if(box.checked)picks.add(i);else picks.delete(i);persist();if(mode===7)display(true)}
 left.append(label)
 b.dataset.words=normalize(b.textContent+' '+(b.dataset.alias||'')+' '+(originalNames.get(i)||'')+' '+(wx?.[5]||'')+' '+(globalById.get(i)?.query||''))
 if(wx&&j<110){const p=document.createElement('p');p.className='quiet';p.textContent='微信讀書 · '+wx[5]+'（'+wx[4]+'）';body.append(p)}
 let p=document.createElement('p');p.className='low hint';body.append(p)
 const det=document.createElement('details');det.className='market';det.innerHTML=cells(i);body.append(det)
})

function filter(){
 let count=0;const word=normalize(q.value)
 celebrityPanel.hidden=mode!==10;
 for(const button of $('#celebrity-people').children){const selected=button.dataset.person===celebrityPerson;button.classList.toggle('on',selected);button.setAttribute('aria-pressed',String(selected))}
 const person=celebrityPeople.get(celebrityPerson);
 $('#celebrity-person-info').innerHTML=celebrityLoadFailed?'名人書單載入失敗，請重新整理。':person?h(person.about)+(person.coverage?' · '+h(person.coverage):'')+' · <a href="'+h(person.url)+'" target="_blank" rel="noopener">查看來源入口</a>':'按人物篩選，或搜尋書名、作者、推薦人。核對日期：'+h(celebrityData.checked);
 if(mode===10){
 const history=celebrityHistory.books.filter(b=>(!celebrityPerson||b.person===celebrityPerson)&&(!word||normalize(b.original+' '+b.author+' '+(celebrityPeople.get(b.person)?.name||'')+' '+(b.bookId?title(books[b.bookId-1]):'')).includes(word)));
 const sources=celebrityHistory.sources.filter(s=>!celebrityPerson||s.id===celebrityPerson);
 const grouped=new Map();for(const b of history){const k=b.bookId?'book:'+b.bookId:(b.workKey||normalize(b.original));const a=grouped.get(k)||{...b,records:[]};a.records.push(b);if(b.bookId)a.bookId=b.bookId;grouped.set(k,a)}
 const chineseTitle=b=>b.bookId?title(books[b.bookId-1]):b.chinese?.title||'';
 historyPanel.innerHTML='<summary>展開全部推薦紀錄：'+grouped.size+' 部（含原文與待核實中文）</summary><p class="hint">'+h(celebrityHistory.schedule||'')+'。下方主書架顯示已核實中文的 '+(celebrityPerson?celebrityData.books.filter(b=>b.mentions.some(m=>m.person===celebrityPerson)).length:celebrityData.books.length)+' 本；原文紀錄保留在此。此處按作品合併，可能有同一本在不同年份獲選。</p>'+sources.map(s=>'<p class="hint"><strong>'+h(celebrityPeople.get(s.id)?.name)+'</strong> · '+h(s.scope)+'<br>最近成功 '+h(s.lastSuccess||'尚未成功自動擷取')+' · 最近嘗試 '+h(s.lastAttempt||'')+(s.status==='failed'?' · 本次擷取失敗，保留既有紀錄':s.status==='partial'?' · 部分來源未擷取成功，保留既有紀錄':'')+(s.manualChecked?'<br>人工原始來源核對 '+h(s.manualChecked)+' · '+h(s.manualScope||''):'')+'</p>').join('')+'<ol>'+[...grouped.values()].sort((a,b)=>Number(Boolean(chineseTitle(b)))-Number(Boolean(chineseTitle(a)))).map(b=>'<li><strong>'+h(chineseTitle(b)||b.original)+'</strong>'+(chineseTitle(b)?'<br><span class="hint">'+h(b.original)+'</span>':'')+'<br><span class="hint">'+h(b.author||'作者待核對')+' · '+h(b.status)+(b.editionNote?' · '+h(b.editionNote):'')+'</span><br>'+b.records.map(r=>'<a class="source" href="'+h(r.url)+'" target="_blank" rel="noopener">'+h(celebrityPeople.get(r.person)?.name)+' · '+h(r.year||'年份未註明')+' · '+h(r.kind)+'</a>'+(r.note?'<br><span class="hint">'+h(r.note)+'</span>':'')).join('<br>')+'</li>').join('')+'</ol>';
}
 topicPanel.hidden=mode===9||mode===11;
 for(const button of $('#topics').children){const selected=button.dataset.topic===topic;button.classList.toggle('on',selected);button.setAttribute('aria-pressed',String(selected))}
 if(mode!==9)$('#lead').textContent=topic?topic+'：從全部書庫按主題分類，可再用類型、書名與通路篩選。書目收錄不代表精選推薦。':lead[mode];
 $('#externalwx').href='https://weread.qq.com/web/search/books?keyword='+encodeURIComponent(q.value)
 $('#externalsan').href='https://www.sanmin.com.tw/search/index/?qu='+encodeURIComponent(q.value)

 let matches=active.filter(b=>{
 const id=+b.dataset.id
 const words=b.dataset.words+(mode===10?normalize(celebrityBooks.get(id)?.mentions.map(m=>celebrityPeople.get(m.person)?.name).join(' ')||''):'');
 return celebrityMatches(b)&&topicMatches(b)&&(!cat.value||cat.value===b.dataset.c)&&(!word||words.includes(word))&&(!region.value||b.dataset.region===region.value)&&(!language.value||b.dataset.lang===language.value)&&(!(shop.value||fmt.value||priced.checked)||((offers[id]||[]).some(selected)||(platformEntries.has(+shop.value)&&!priced.checked&&fmt.value!=='0')))
 })
 if(sort.value==='title')matches.sort((a,b)=>title(a).localeCompare(title(b),'zh-Hant'))
 if(sort.value==='region')matches.sort((a,b)=>(a.dataset.region||'').localeCompare(b.dataset.region||'','zh-Hant')||title(a).localeCompare(title(b),'zh-Hant'))
 if(sort.value==='new')matches.sort((a,b)=>+b.dataset.id-+a.dataset.id)
 list.replaceChildren(...matches.slice(0,shown))
 for(const b of matches.slice(0,shown)){b.hidden=false;market(+b.dataset.id)}
 const remaining=Math.max(0,matches.length-shown),more=$('#more')
 more.hidden=remaining===0;more.disabled=remaining===0
 more.textContent=remaining?'再顯示 '+Math.min(60,remaining)+' 本':'已顯示全部'
 $('#info').textContent=(topic?topic+' · ':'')+matches.length+' / '+active.filter(b=>topicMatches(b)&&celebrityMatches(b)).length+' 本符合條件'+(matches.length>shown?' · 已顯示 '+shown+' 本':'')+(matches.length?'':' · 請調整條件，未核實不代表無販售。')
 if(mode===7&&!picks.size)$('#info').textContent='先到書單勾選「想讀」，這裡就會顯示。'
}
function display(keep=false){
 document.body.classList.toggle('celebrity-mode',mode===10);
 document.body.classList.toggle('overseas-good-mode',mode===4);
 celebrityPanel.hidden=mode!==10;
 if(!keep)celebrityPerson='';
 if(!keep)topic='';
 topicPanel.hidden=mode===9||mode===11;
 document.body.classList.toggle('radar-mode',mode===9);document.body.classList.toggle('charts-mode',mode===11);$('#bookstore-charts').hidden=mode!==11
 $('#radar').hidden=mode!==9
 if(mode===9||mode===11){
  $('section').hidden=true;$('#backup').hidden=true;$('#more').hidden=true
  $('#lead').textContent=lead[mode];$('#info').textContent=mode===9?'海外書店、書評、獎項與中文版本':'每店前10名／多家共同上榜'
  shelves.forEach((b,i)=>{b.classList.toggle('on',i===mode);b.setAttribute('aria-pressed',i===mode)})
  active=[];list.replaceChildren();status();return
 }

 $('section').hidden=mode!==0;$('#backup').hidden=mode!==7;$('#lead').textContent=lead[mode]
 for(const [arr,idx] of [[tabs,stage],[shelves,mode]])arr.forEach((b,i)=>{b.classList.toggle('on',i===idx);b.setAttribute('aria-pressed',i===idx)})
 if(!keep){q.value=cat.value=shop.value=fmt.value=region.value=language.value=sort.value='';priced.checked=false}
 sets[7]=[...picks]
 shown=60;active=sets[mode].slice(0,mode?books.length:levels[stage]).map(id=>books[id-1])
 list.replaceChildren(...active)
 active.forEach((b,i)=>{b.querySelector('em').textContent=String(i+1).padStart(2,'0');b.querySelector('.orig')?.remove();b.querySelector('.wish input').checked=picks.has(+b.dataset.id)
 if((mode===4||mode===12)&&originalNames.has(+b.dataset.id)){const el=document.createElement('span');el.className='orig';el.textContent=originalNames.get(+b.dataset.id);b.querySelector('aside').before(el)}})
 const old=cat.value;cat.length=1;for(const c of new Set(active.map(b=>b.dataset.c)))cat.add(new Option(c,c))
 if(keep&&[...cat.options].some(o=>o.value===old))cat.value=old
 status();filter()
}
$('#out').onclick=()=>{
 const data={shelf:'Rinko2026',books:[...picks].map(i=>({id:i,title:title(books[i-1]),author:books[i-1].querySelector('aside').textContent}))}
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.download='我的想讀清單2026.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),8000)
}
$('#in').onclick=()=>$('#file').click()
$('#file').onchange=async e=>{
 const file=e.target.files[0];if(!file)return
 try{
 if(file.size>1000000)throw Error()
 const a=JSON.parse(await file.text())
 if(a.shelf!=='Rinko2026'||!Array.isArray(a.books)||!a.books.every(v=>Number.isInteger(v.id)&&books[v.id-1]&&title(books[v.id-1])===v.title))throw Error()
 const prev=picks.size;a.books.forEach(v=>picks.add(v.id));display();persist('新增 '+(picks.size-prev)+' 本。')
 }catch{status('無法辨識檔案。請選擇本書單匯出的 JSON。')}
 e.target.value=''
}
shelves.forEach((b,i)=>b.onclick=()=>{mode=i;stage=0;display();$('nav').scrollIntoView()})
tabs.forEach((b,i)=>b.onclick=()=>{stage=i;display();$('nav').scrollIntoView()})
const showMore=()=>{if($('#more').hidden||$('#more').disabled)return;shown+=60;filter()};
$('#more').onclick=showMore;
q.closest('form')?.addEventListener('submit',e=>{e.preventDefault();shown=60;filter()});
if('IntersectionObserver' in window){
 const moreObserver=new IntersectionObserver(entries=>{if(entries.some(entry=>entry.isIntersecting))showMore()},{rootMargin:'500px 0px'});
 moreObserver.observe($('#more'));
}
q.oninput=cat.onchange=shop.onchange=fmt.onchange=priced.onchange=region.onchange=language.onchange=sort.onchange=()=>{shown=60;filter()};display()

function report(s){
 latest=s.date
 const dates=Object.entries(s.values)
 for(const [k,[price,note,date]] of dates){
 const [i,p,f]=k.split('-').map(Number),row=offers[i]?.find(x=>x[0]===p&&x[1]===f)
 if(!row)continue
 row[3]=price;row[4]=note;row[6]=date
 const prices=Object.values(s.series[k]||{})
 if(prices.length)row[7]=Math.min(...prices,s.low?.[k]||Infinity)
 }
 if(s.rank)sets[0]=s.rank
 $('#updated').textContent=s.date?'最近更新 '+s.date+' · '+s.count+' 筆':'初始資料 2026-12-16'
 $('#times').innerHTML=stores.map((name,p)=>{
 const a=dates.filter(([k])=>Number(k.split('-')[1])===p).map(x=>x[1][2]).sort()
 return '<span>'+name+'　'+(a.length?a.at(-1):p>=10?'尚未確認':p===9?'尚未核實':'初始資料')+'</span>'
 }).join('')
 $('#week').innerHTML=s.week?.length?'<p>'+esc(s.weekDate)+'</p>'+s.week.map(([name,why,url])=>'<p><a target="_blank" rel="noopener" href="'+esc(url)+'">'+esc(name)+'</a> '+esc(why)+'</p>').join(''):'本週先讀《高勝算決策》和《有錢到老後》，分開檢視交易決策與退休支出。'
 for(const b of books){
 const id=+b.dataset.id, d=b.querySelector('.market')
 d.innerHTML=cells(id)
 const wx=offers[id]?.find(x=>x[0]===8),el=b.querySelector('.quiet')
 if(el&&wx)el.textContent='微信讀書 · '+wx[5]+'（'+wx[4]+'）'
 let r=b.querySelector('.move')
 if(!r){r=document.createElement('span');r.className='move';b.querySelector('aside').after(r)}
 if(s.rank&&id<=100){let diff=s.prev.indexOf(id)-s.rank.indexOf(id);r.textContent=diff?'月排名 '+(diff>0?'上升 ':'下降 ')+Math.abs(diff)+' 名':'月排名持平'}
 }
 window.changes=s.drops||[];alerts()
 $('#charts').innerHTML=(s.chart||[]).map(([name,pos,u])=>'<p>'+esc(pos)+'　<a href="'+esc(u)+'" target="_blank" rel="noopener">'+esc(name)+'</a></p>').join('')
 display(true)
}
function alerts(){
 const a=(window.changes||[]).filter(([k])=>picks.has(+k.split('-')[0]))
 $('#discounts').innerHTML=a.length?'<strong>想讀降價</strong>'+a.map(([k,old,now])=>{let [i,p,f]=k.split('-').map(Number);return '<p>'+esc(title(books[i-1]))+' · '+stores[p]+' '+labels[f]+' NT$'+old+' 降至 NT$'+now+'</p>'}).join(''):''
}

async function reload(){
 try{const r=await fetch('state.json',{cache:'no-store'});if(!r.ok)throw Error();report(await r.json())}
 catch{$('#updated').textContent='無法取得最新價格，請稍後重試'}
}
window.addEventListener('shelf:book',e=>{
 const id=Number(e.detail?.id);if(!books[id-1])return
 mode=6;stage=0;display();q.value=title(books[id-1]);filter();$('nav').scrollIntoView()
})
$('#reload').onclick=reload
await reload()
setInterval(()=>{if(!document.hidden&&mode!==7)reload()},1800000)

})().catch(e=>{document.getElementById('updated').textContent='書架資料載入失敗，請重新整理';console.error(e)})


