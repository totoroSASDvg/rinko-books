(async()=>{
 const $=s=>document.querySelector(s),e=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
 const convert=window.OpenCC?.Converter({from:'tw',to:'cn'})||((x)=>x),norm=x=>convert(String(x)).toLowerCase().normalize('NFKC')
 const response=await fetch('radar.json',{cache:'no-store'});if(!response.ok)throw Error()
 const data=await response.json(),sources=new Map(data.sources.map(s=>[s.id,s]))
 for(const v of [...new Set(data.sources.map(s=>s.region).concat(data.books.map(b=>b.region)))].sort())$('#rr').add(new Option(v,v))
 for(const v of new Set(data.sources.map(s=>s.kind)))$('#rk').add(new Option(v,v))
 for(const s of data.sources)$('#rs').add(new Option(s.name,s.id))
 function render(){
  const q=norm($('#rq').value),region=$('#rr').value,kind=$('#rk').value,source=$('#rs').value,zh=$('#rc').checked
  const matchesSource=s=>(!region||s.region===region)&&(!kind||s.kind===kind)&&(!source||s.id===source)
  const shownSources=data.sources.filter(s=>matchesSource(s)&&(!q||norm(s.name+' '+s.region+' '+s.kind).includes(q)))
  const books=data.books.filter(b=>(!zh||b.chinese)&&(!region||b.region===region||b.mentions.some(m=>sources.get(m.source)?.region===region))&&(!source||b.mentions.some(m=>m.source===source))&&(!kind||b.mentions.some(m=>sources.get(m.source)?.kind===kind))&&(!q||norm([b.original,b.chinese,b.author,b.region,b.category,b.why,...b.mentions.map(m=>sources.get(m.source)?.name)].join(' ')).includes(q)))
  function independent(b){return new Set(b.mentions.filter(m=>m.independent!==false).map(m=>m.source)).size}
  books.sort((a,b)=>independent(b)-independent(a)||(a.priority||99)-(b.priority||99))
  $('#rsummary').textContent='顯示 '+books.length+' / '+data.books.length+' 本已整理推薦 · '+shownSources.length+' / '+data.sources.length+' 個來源入口 · 資料日期 '+data.updated
  $('#rbooks').innerHTML=books.length?books.map(b=>'<div class="rcard"><span class="rbadge '+(b.chinese?'':'rwaiting')+'">'+(b.chinese?'已核實 '+e(b.edition):'中文譯本待查')+'</span><h3>'+e(b.chinese||b.original)+'</h3>'+(b.chinese?'<p class="original">'+e(b.original)+'</p>':'')+'<p class="hint">'+e(b.author)+' · '+e(b.region)+' · '+e(b.category)+'</p><p>'+e(b.why)+'</p><ul>'+b.mentions.map(m=>'<li><a target="_blank" rel="noopener" href="'+e(m.url)+'">'+e(sources.get(m.source)?.name)+'</a> · '+e(m.claim)+(m.independent===false?'（同一獎項資訊）':'')+'</li>').join('')+'</ul><p class="hint">'+independent(b)+' 項獨立推薦依據 · 核對 '+e(b.checked)+'</p>'+(b.bookId?'<button data-book="'+b.bookId+'">到書庫勾選想讀</button>':b.chineseUrl?'<a class="reading" target="_blank" rel="noopener" href="'+e(b.chineseUrl)+'">查看中文版書頁</a>':'<p class="hint">尚未核實不表示沒有譯本，待找到出版資料後更新。</p>')+'</div>').join(''):'<p>此條件下尚未整理到符合的推薦書。可調整篩選，或開啟下方來源入口繼續找。</p>'
  for(const btn of document.querySelectorAll('[data-book]'))btn.onclick=()=>window.dispatchEvent(new CustomEvent('shelf:book',{detail:{id:+btn.dataset.book}}))
  $('#rsources').innerHTML=shownSources.length?shownSources.map(s=>'<div class="scard"><span class="rbadge">'+e(s.region)+' · '+e(s.kind)+'</span><h3><a href="'+e(s.url)+'" target="_blank" rel="noopener">'+e(s.name)+'</a></h3><p>'+data.books.filter(b=>b.mentions.some(m=>m.source===s.id)).length+' 本推薦已整理'+(s.feedSuccess?' · 書訊成功更新 '+e(s.feedSuccess):s.reachable?' · 頁面連線成功 '+e(s.reachable):s.attempt?' · '+e(s.attempt)+' 嘗試存取，保留官方入口':' · 尚未自動擷取個別書目')+'</p></div>').join(''):'<p>這個條件沒有來源入口，請調整篩選。</p>'
  const news=(data.news||[]).filter(n=>(!source||n.source===source)&&(!region||sources.get(n.source)?.region===region)&&(!kind||sources.get(n.source)?.kind===kind)&&(!q||norm(n.title+' '+n.titleZh+' '+sources.get(n.source)?.name).includes(q)))
  $('#rncount').textContent='（'+news.length+'）'
  $('#rnews').innerHTML=news.length?news.map(n=>'<p><a href="'+e(n.url)+'" target="_blank" rel="noopener">'+e(n.titleZh||sources.get(n.source)?.name+' 新增外文書訊')+'</a><br><span class="hint">'+e(sources.get(n.source)?.name)+' · 取得日期 '+e(n.checked)+'</span></p><details><summary>查看原文標題</summary>'+e(n.title)+'</details>').join(''):'<p>目前沒有符合條件的書訊。</p>'
 }
 for(const id of ['#rq','#rr','#rk','#rs','#rc'])$(id)[id==='#rq'?'oninput':'onchange']=render
 render()
})().catch(()=>{document.querySelector('#rsummary').textContent='暫時無法載入全球雷達，請重新整理。'})
