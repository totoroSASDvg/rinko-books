(async function(){

window.zoomBook=function(btn){
 const box=document.querySelector('#viewer'),img=btn.querySelector('img'),big=box.querySelector('img')
 big.src=img.src;big.alt=img.alt;box.querySelector('strong').textContent=btn.closest('article').querySelector('a').textContent
 box.onclick=e=>{if(e.target===box||e.target===big)box.close()};box.showModal()
}
window.addEventListener('beforeprint',()=>document.querySelectorAll('.book img').forEach(x=>x.loading='eager'))

const books=Array.from(document.querySelectorAll('article')),tabs=Array.from(document.querySelectorAll('section button')),shelves=Array.from(document.querySelectorAll('#shelves button')),q=document.querySelector('input'),cat=document.querySelector('select'),list=document.querySelector('#list');
const sets=[Array.from({length:100},(_,i)=>i+1),[2,102,101,15,25,106,18,4,21,33],[1,103,5,3,110,11,19,38,31,48],[12,6,16,13,105,24,104,26,7,10],[107,14,28,108,49,58,32,67,109,44],Array.from({length:10},(_,i)=>111+i)]
const originals=['Shoe Dog','Chip War','Project Hail Mary','Good Strategy/Bad Strategy','The Art of Travel','容疑者Xの献身','Deep Work','Why Fish Don’t Exist','ノルウェイの森','Factfulness'];
const lead=['按名次縮小範圍，再用類型或關鍵字篩選。','從交易紀律讀到半導體研究。先拿最近一筆交易練習，分開記錄決策品質和損益。','先估算退休支出，再比較三桶金與長期配置。第 1、2 本適合搭配閱讀。','給日常生活、IT 工作與旅行的書單。忙碌時先讀《清單革命》，休假可帶《單車失竊記》。','精選海外作者的作品，附原文書名方便找原版。書名連到繁體中文版。','2026/12/16 已核對微信讀書官方書頁。保留平台簡體書名，也可用繁體短書名搜尋。閱讀權限、費用與地區限制以登入後為準。']
const levels=[100,50,30,10];let mode=0,stage=0,active=[],latest="";
const offers=await (await fetch("catalog.json")).json();
const $=s=>document.querySelector(s), stores=['博客來','誠品','金石堂','三民','TAAZE','讀墨','Kobo','HyRead','微信讀書','京東讀書'], shop=$('#shop'),fmt=$('#fmt'),priced=$('#priced'),key='rinko.wish.2026.v1';
const picks=new Set();let saved=true;
try{for(let n of JSON.parse(localStorage.getItem(key)||'[]'))if(Number.isInteger(n)&&n>0&&n<=120)picks.add(n)}catch{saved=false}
const title=b=>b.querySelector('a').textContent
const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
stores.forEach((p,i)=>shop.add(new Option(p,i)))
sets.push(books.map((b,i)=>i+1),[])
lead.push('搜尋含原榜及加選書的 120 部作品。編號 101 至 120 是新增作品。','按勾選時間排列。取消勾選會從清單移除。匯入時合併清單，保留原有選擇。')
const labels=['紙本','電子書']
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
 if(!x)return '<span class="unknown">'+(k>=5&&f===0?'—':'尚未確認')+'</span>'
 const [p,type,url,price,note]=x
 return '<span><a href="'+esc(url)+'" target="_blank" rel="noopener">'+(price?'NT$'+price+' · ':'')+esc(note)+'</a><span class="hint">'+(x[6]||'2026-12-16')+(x[7]?'<br>追蹤最低 $'+x[7]:'')+'</span></span>'
 }
 return '<summary>通路與價格 · '+new Set(data.map(x=>x[0])).size+' 家有紀錄</summary><p class="hint">價格可能變動，點連結確認版次與庫存。</p><span class="line"><b>通路</b><b>紙本</b><b>電子書</b></span>'+stores.map((n,k)=>'<span class="line"><span>'+n+'</span>'+cell(k,0)+cell(k,1)+'</span>').join('')+'<p class="hint">— 不適用。書目頁與館藏不保證可購買。找書網為比價來源。</p>'
}
books.forEach((b,j)=>{
 const i=j+1;b.dataset.id=i
 const wx=offers[i]?.find(x=>x[0]===8)
 const body=b.lastElementChild, left=b.querySelector('aside').parentElement
 const label=document.createElement('label');label.className='wish';label.innerHTML='<input type="checkbox">想讀'
 const box=label.firstChild;box.setAttribute('aria-label','想讀 '+title(b));box.checked=picks.has(i)
 box.onchange=()=>{if(box.checked)picks.add(i);else picks.delete(i);persist();if(mode===7)display(true)}
 left.append(label)
 b.dataset.words=(b.textContent+' '+(b.dataset.alias||'')+' '+(wx?.[5]||'')).toLowerCase()
 if(wx&&j<110){const p=document.createElement('p');p.className='quiet';p.textContent='微信讀書 · '+wx[5]+'（'+wx[4]+'）';body.append(p)}
 let p=document.createElement('p');p.className='low hint';body.append(p)
 const det=document.createElement('details');det.className='market';det.innerHTML=cells(i);body.append(det)
})
function filter(){
 let count=0;const word=q.value.trim().toLowerCase()
 for(const b of active){
 const i=+b.dataset.id
 b.hidden=!!((cat.value&&cat.value!==b.dataset.c)||!(b.dataset.words+' '+(b.querySelector('.orig')?.textContent||'').toLowerCase()).includes(word)||((shop.value||fmt.value||priced.checked)&&!(offers[i]||[]).some(selected)))
 if(!b.hidden){count++;market(i)}
 }
 $('#info').textContent=count+' / '+active.length+' 本　'+(count?(mode===7?'依勾選順序排列':mode===6?'含 20 本加選作品':mode?'依本區推薦順序排列':'依年度排名排列'):mode===7&&!picks.size?'先到任一書單勾選「想讀」，這裡就會顯示。':'沒有符合的紀錄，請調整條件。未核實不代表無販售。')
}
function display(keep=false){
 $('section').hidden=mode!==0;$('#backup').hidden=mode!==7;$('#lead').textContent=lead[mode]
 for(const [arr,idx] of [[tabs,stage],[shelves,mode]])arr.forEach((b,i)=>{b.classList.toggle('on',i===idx);b.setAttribute('aria-pressed',i===idx)})
 if(!keep){q.value=cat.value=shop.value=fmt.value='';priced.checked=false}
 sets[7]=[...picks]
 active=sets[mode].slice(0,mode?120:levels[stage]).map(id=>books[id-1])
 list.replaceChildren(...active)
 active.forEach((b,i)=>{b.querySelector('em').textContent=String(i+1).padStart(2,'0');b.querySelector('.orig')?.remove();b.querySelector('.wish input').checked=picks.has(+b.dataset.id)
 if(mode===4){const el=document.createElement('span');el.className='orig';el.textContent=originals[i];b.querySelector('aside').before(el)}})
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
q.oninput=cat.onchange=shop.onchange=fmt.onchange=priced.onchange=filter;display()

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
 return '<span>'+name+'　'+(a.length?a.at(-1):p===9?'尚未核實':'初始資料')+'</span>'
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
$('#reload').onclick=reload
await reload()
setInterval(()=>{if(!document.hidden&&mode!==7)reload()},1800000)

})().catch(e=>{document.getElementById('updated').textContent='書架資料載入失敗，請重新整理';console.error(e)})