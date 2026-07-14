---
title: 
course: 
week: 
date: 
summary:
---

## 第 3 步：Mermaid 先用這個寫法

Mermaid 最穩的方式是讓 Markdown 內出現 Mermaid 區塊，再由頁面載入 Mermaid script 去渲染。Mermaid 官方與實務範例都支援用 CDN script 在頁面載入後把圖表轉成 SVG。[5][3][1]

但你現在的 `markdown.markdown()` 預設只會把：

<pre><code>```mermaid
graph TD
A --> B
```</code></pre>

轉成普通的 code block，不一定會自動變成 `<div class="mermaid">`。  
所以我們下一步要**小改 `build.py`**，把 Mermaid code block 特別轉成 Mermaid 容器。

## 第 4 步：修改 `build.py` 支援 Mermaid

你在 `build.py` 加入這個 helper：

```python
def convert_mermaid_blocks(body: str) -> str:
    pattern = r"```mermaid\s*\n(.*?)```"
    return re.sub(pattern, r'<div class="mermaid">\1</div>', body, flags=re.DOTALL)
```

然後把原本：

```python
html = markdown.markdown(
    body,
    extensions=["fenced_code", "tables", "toc"]
)
```

改成：

```python
body = convert_mermaid_blocks(body)

html = markdown.markdown(
    body,
    extensions=["fenced_code", "tables", "toc"],
    output_format="html5"
)
```

這樣你的 Markdown 裡如果有：

<pre><code>```mermaid
graph TD
  A[Student] --> B[Markdown]
  B --> C[build.py]
  C --> D[GitHub Pages]
```</code></pre>

最後頁面就能被 Mermaid script 正常渲染成圖。[3][1][5]

## 第 5 步：測試一篇技術筆記

你現在找一篇 `.md`，加上這些內容測試：

```md
# Site Build Workflow

## Python Example

```python
from pathlib import Path
print(Path("notes").resolve())
```

## Bash Example

```bash
python scripts/build.py
```

## Mermaid Example

```mermaid
graph TD
  A[Markdown Notes] --> B[build.py]
  B --> C[dist/]
  C --> D[GitHub Pages]
```
```

如果 `base.html` 和 `build.py` 都改好，本機預覽時就應該同時看到：
- 高亮過的 Python/Bash code
- Mermaid 圖表[1][4]

## 第 6 步：重新 build 與預覽

改完後執行：

```powershell
python scripts/build.py
python -m http.server 8000 -d dist
```

然後打開本機站點測試。  
如果本機正常，再 `git add . && git commit && git push`，GitHub Actions 就會把新版部署上去。[6][7]

## 第 7 步：這一步做完的價值

這一步做完之後，你的網站就不只是「Markdown 能看」，而是開始變成真正適合你這種資安/鑑識筆記的展示站：

- 程式碼更好讀
- 架構圖能直接寫在 Markdown
- 報告時不用臨時截圖畫圖
- 平時筆記與上台內容共用同一份來源[2][1]

## 你現在先做這兩件事

1. 把 `templates/base.html` 換成我上面那版  
2. 在 `build.py` 加入 `convert_mermaid_blocks()` 那段

然後重新跑：

```powershell
python scripts/build.py
```

接著把其中一篇測試用 Markdown 貼給我，或直接告訴我：
- code block 有沒有高亮
- mermaid 有沒有成功變圖

如果你要，我下一步可以直接幫你做 **自動抓第一段當 summary**，讓你幾乎不用再手動寫摘要。