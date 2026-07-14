# 115-1_FJU

# 115-1_FJU Markdown Site Workflow

這個 repository 用來管理本學期的課程作業與筆記，內容以 Markdown 撰寫，經由 `build.py` 轉換成靜態 HTML，最後透過 GitHub Actions 部署到 GitHub Pages。[1]

## 專案目標

這個 workflow 的目標是把「平常寫筆記」和「上台展示內容」合併成同一份來源，減少重工。

核心原則如下：

- `notes/` 是唯一內容來源。
- `scripts/build.py` 是唯一建站腳本。
- `templates/base.html` 是文章頁模板。
- `dist/` 是輸出結果，不是主要編輯區。

## 目錄結構

```text
.
├─ notes/
│  ├─ digital-forensics/
│  │  └─ 01-intro.md
│  ├─ ai-security/
│  │  └─ 01-prompt-injection.md
│  └─ networks/
│     └─ 01-tcpdump-analysis.md
├─ scripts/
│  └─ build.py
├─ templates/
│  └─ base.html
├─ dist/
└─ .github/
   └─ workflows/
      └─ pages.yml
```

`notes/` 底下的第一層資料夾名稱會被視為科目 slug，`build.py` 會用它來建立首頁分組與科目頁。

## Markdown 撰寫規則

每篇筆記建議放在對應科目的資料夾下，例如：

```text
notes/digital-forensics/02-windows-artifacts.md
```

最簡單的內容可以只有：

```md
# Windows Artifacts Overview

## Prefetch
Prefetch 可以用來觀察程式執行痕跡。
```

`build.py` 會優先使用母資料夾名稱推導科目名稱；如果沒有 front matter，也會嘗試從第一個 `#` 標題取得文章標題。

## Front Matter 規則

Front matter 是選填，不是必填。[2]

若需要補充排序、日期或摘要，可以在 Markdown 最上方加入：

```md
---
week: "01"
date: "2026-09-15"
summary: "這篇文章的 1 句摘要。"
---

# 文章標題
```

建議保留以下欄位：

- `week`：課程週次
- `date`：作業或上課日期
- `summary`：首頁或科目頁摘要

如果 front matter 內寫了 `course` 或 `title`，`build.py` 會優先採用 front matter 的值；若不想手動指定科目，請不要填 `course`。[3]

## build.py 的邏輯

目前 `build.py` 的核心邏輯如下：

1. 掃描 `notes/` 內所有 `.md` 檔案。
2. 以母資料夾名稱作為科目分類依據。
3. 將 Markdown 轉換為 HTML。
4. 自動生成：
   - 首頁 `dist/index.html`
   - 科目頁 `dist/<subject>/index.html`
   - 單篇頁 `dist/<subject>/<page>/index.html`
5. GitHub Actions 將 `dist/` 部署到 GitHub Pages。[1]

## 本機使用流程

### 安裝套件

```powershell
pip install markdown jinja2 pyyaml
```

這三個套件分別負責 Markdown 轉換、HTML 模板渲染與 YAML front matter 解析。

### 本機建站

```powershell
python scripts/build.py
```

執行後，`dist/` 會重新生成完整靜態網站內容。

### 本機預覽

```powershell
python -m http.server 8000 -d dist
```

瀏覽器打開：

```text
http://127.0.0.1:8000
```

## 部署流程

GitHub Pages 採用 GitHub Actions custom workflow 進行部署，會先 build，再將 `dist/` 上傳為 Pages artifact，最後自動 deploy 到網站。[1][4]

日常更新流程如下：

```powershell
git add .
git commit -m "update notes"
git push
```

只要 push 到 `main`，workflow 就會重新執行部署。[1]

## 推薦寫作習慣

建議平常遵守這些規則：

- 每科固定一個資料夾。
- 檔名用 `01-xxx.md`、`02-xxx.md` 這種格式，方便排序。
- 標題至少有一個 `#`。
- 需要首頁摘要時再補 `summary`。
- 需要週次與日期時再補 `week`、`date`。

## 常見問題

### 首頁顯示「科目名稱」而不是真正科目

通常代表 front matter 裡仍然寫著：

```yaml
course: "科目名稱"
```

由於 `build.py` 會優先採用 front matter 的值，所以如果要自動吃母資料夾名稱，應刪掉 `course` 欄位。[3]

### 標題顯示成「文章標題」

通常代表 front matter 仍然保留範例值：

```yaml
title: "文章標題"
```

如果希望改由 Markdown 第一個 `#` 自動抓標題，請刪掉 `title` 欄位。

### build 後看不到新內容

先確認：

- Markdown 是否真的放在 `notes/` 下面。
- 檔案副檔名是否為 `.md`。
- 有沒有重新執行 `python scripts/build.py`。
- push 後 GitHub Actions workflow 是否為綠色。[1]

## 維護原則

這個專案的設計目標不是做功能很多的 CMS，而是維持一個簡單、穩定、低維護的學期筆記與報告發布流程。

之後若要擴充，建議優先順序如下：

1. 自動從檔名推導 `week`
2. 自動抓第一段當 `summary`
3. 程式碼高亮與 Mermaid 支援
4. 首頁與科目頁視覺優化
5. AI Agent 協助整理內容與產生簡報版頁面[5][6]