(async()=>{
const panel=document.querySelector('#bookstore-charts'),h=t=>String(t??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
try{
 const r=await fetch('charts.json');if(!r.ok)throw Error();const data=await r.json();let view='stores';
 panel.innerHTML='<p class="hint">'+h(data.schedule)+'。更新失敗會保留上次資料，超過14天的舊榜不計入共同上榜。暢銷反映購買熱度，閱讀價值可搭配名人書單判斷。</p><div class="chart-views" role="group" aria-label="榜單檢視"><button data-view="stores" class="on">每家書店前10名</button><button data-view="shared">多家共同上榜</button></div><div class="chart-filters"><select id="chart-country" aria-label="榜單國家"><option value="">全部國家</option></select><select id="chart-store" aria-label="榜單書店"><option value="">全部書店</option></select><select id="chart-category" aria-label="榜單類別"><option value="">全部類別</option></select><input id="chart-search" type="search" aria-label="搜尋榜單" placeholder="書名、作者、中文書名"><label><input id="chart-chinese" type="checkbox">只看已核實中文書目</label></div><p id="chart-status" role="status"></p><div id="chart-results"></div>';
 const $=s=>panel.querySelector(s),country=$('#chart-country'),store=$('#chart-store'),category=$('#chart-category'),query=$('#chart-search'),chinese=$('#chart-chinese');
 for(const value of new Set(data.sources.map(s=>s.country)))country.add(new Option(value,value));
 for(const s of data.sources)store.add(new Option(s.name,s.id));
 for(const value of new Set(data.sources.flatMap(s=>(s.charts||[]).map(c=>c.category))))category.add(new Option(value,value));
 const cn=b=>'<p class="hint">'+h(b.chinese.status)+(b.chinese.url?' · <a href="'+h(b.chinese.url)+'" target="_blank" rel="noopener">'+h(b.chinese.title)+'</a>':' · <a href="https://www.sanmin.com.tw/search/index/?qu='+encodeURIComponent(b.title+' '+b.author)+'" target="_blank" rel="noopener">查找中文版</a>')+'</p>';
 const rank=(s,b)=>s.rankType==='rank'?'第 '+b.rank+' 名':'暢銷頁第 '+b.position+' 項（無官方名次）';
 const book=(s,b)=>'<li><p><strong>'+h(rank(s,b))+'</strong> · <a href="'+h(b.url)+'" target="_blank" rel="noopener">'+h(b.title)+'</a></p><p class="hint">'+h(b.author)+'</p>'+cn(b)+'</li>';
 const norm=t=>(window.OpenCC?.Converter({from:'tw',to:'cn'})||((s)=>s))(String(t)).toLowerCase().normalize('NFKC');
 const matches=b=>(!chinese.checked||b.chinese.url)&&(!query.value||norm([b.title,b.author,b.chinese.title||''].join(' ')).includes(norm(query.value)));
 function render(){
  const sources=data.sources.filter(s=>(!country.value||s.country===country.value)&&(!store.value||s.id===store.value));let html='',count=0;
  if(view==='stores'){
   for(const s of sources){
    let body='';
    for(const c of s.charts||[]){if(category.value&&category.value!==c.category)continue;const rows=c.items.filter(matches);if(!rows.length)continue;count+=rows.length;body+='<details class="chart-category" open><summary>'+h(c.category)+' · '+c.items.length+' 項</summary><p class="hint">榜期：'+h(c.period)+'</p><ol>'+rows.map(b=>book(s,b)).join('')+'</ol></details>'}
    html+='<div class="chart-store"><h2>'+h(s.country)+' · '+h(s.name)+'</h2><p class="hint">最近成功擷取：'+h(s.lastSuccess||'尚無')+' · 最近嘗試：'+h(s.lastAttempt)+'<br>'+(s.status==='failed'?'本次更新失敗，保留上次榜單。':'')+(s.rankType==='order'?'以官方暢銷頁排序顯示，非官方編號排名。':'依官方名次。')+'</p><a class="source" href="'+h(s.url)+'" target="_blank" rel="noopener">官方榜單</a>'+body+(!body?'<p>目前篩選無資料。</p>':'')+'</div>';
   }
  }else{
   const works=new Map(),now=new Date();
   for(const s of sources){if(!s.lastSuccess||(now-new Date(s.lastSuccess+'T00:00:00+08:00'))/86400000>14)continue;for(const c of s.charts||[]){if(category.value&&category.value!==c.category)continue;for(const b of c.items){if(!matches(b))continue;const w=works.get(b.workKey)||{b,stores:new Set(),mentions:[]};w.stores.add(s.id);w.mentions.push({s,c,b});works.set(b.workKey,w)}}}
   const shared=[...works.values()].filter(w=>w.stores.size>=2).sort((a,b)=>b.stores.size-a.stores.size);count=shared.length;
   html='<p class="hint">至少兩家書店上榜才列入。同店多分類、不同版本只計一家；不同榜期不相加計算名次，這不是全球銷量排名。跨語言僅合併已核實同一作品者。</p>'+shared.map(w=>'<div class="chart-store"><h2>'+h(w.b.chinese.title||w.b.title)+' · '+w.stores.size+' 家</h2>'+cn(w.b)+'<ul>'+w.mentions.map(({s,c,b})=>'<li><a href="'+h(b.url)+'" target="_blank" rel="noopener">'+h(s.name)+'</a> · '+h(c.category)+' · '+h(rank(s,b))+'<br><span class="hint">榜期 '+h(c.period)+' · 擷取 '+h(s.lastSuccess)+'</span></li>').join('')+'</ul></div>').join('');
   if(!shared.length)html+='<p>目前條件下，沒有核實為同一作品的共同上榜書。可清除國家、書店或類別篩選。</p>';
  }
  $('#chart-results').innerHTML=html;$('#chart-status').textContent=sources.length+' 家書店 · '+count+(view==='stores'?' 筆榜單紀錄':' 部共同上榜作品');
 }
 for(const b of panel.querySelectorAll('[data-view]'))b.onclick=()=>{view=b.dataset.view;for(const t of panel.querySelectorAll('[data-view]')){t.classList.toggle('on',t===b);t.setAttribute('aria-pressed',String(t===b))}render()};
 country.onchange=store.onchange=category.onchange=chinese.onchange=query.oninput=render;render();
}catch{panel.textContent='榜單載入失敗，請重新整理後再試。'}
})();
