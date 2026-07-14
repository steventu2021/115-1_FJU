每次新增作業，就固定照這個順序：

在 notes/<subject>/ 新增 .md

本機執行：
``` Powershell
python scripts/build.py
```
本機簡單預覽：

``` Powershell
python -m http.server 8000 -d dist
```

Commit + push：

``` Powershell
git add .
git commit -m "Add <subject> note"
git push
```

這樣每次 push 都會自動觸發 workflow，然後把新的 dist/ 發布到 Pages。