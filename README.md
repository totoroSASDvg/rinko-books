# Rinko Books

[開啟選書書架](https://totorosasdvg.github.io/rinko-books/) · [更新紀錄](https://github.com/totoroSASDvg/rinko-books/actions)

120 本選書，可按主題、平台和版本篩選。從舊版移轉時，先在舊檔的「想讀清單」匯出 JSON，再到新站同一分頁匯入。只在本機瀏覽器儲存勾選紀錄，匯入時合併，不會把個人清單寫入 GitHub。

## 維護與排程

在 Settings → Pages 將 Source 設為 GitHub Actions。排程指定台灣時間每天 07:17，GitHub 可能延後執行。手動更新用 Actions → Rinko Books → Run workflow。部署失敗可查看該次執行紀錄。

- 自動查詢公開書店頁面，金石堂比對商品代號，三民及琅琅讀墨讀取可驗證價格，其他店家僅在商品頁提供可辨識的台幣價格與上架狀態時採用。查不到新資料時保留原本日期與價格。微信讀書每週一檢查已知書頁，京東讀書尚未核實。歷史低價從追蹤起算，不含會員與折扣券。
- 每七天嘗試重新整理金石堂與三民的榜單，依書名關鍵字選出最多五本延伸閱讀。月初依原始順序與榜單匹配計算百大順位。原始書號不變。
- 想讀降價提示顯示在書架內。離線及網站關閉時沒有系統推播。價格資料、封面及書目以各原始平台為準，書封使用網路圖片。
- 本機測試可用 python3 -m http.server -d docs 8000，開啟 http://localhost:8000/ 。執行 python3 refresh.py 更新，python3 validate.py 檢查資料。需要 Python 3 與 curl。
