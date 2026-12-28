# 更新規則（俾所有自動工具，包括 Grok）

呢個倉庫有兩部分，共用同一個網址：

| 部分 | 檔案 | 由邊個整內容 |
| --- | --- | --- |
| 主網站：大表、馬膽、賽果、投注簿、收風等 | `index.html` `js/` `css/` `data/meetings/` `data/index.json` | Grok |
| 完整分析 | `pro/` `data/pro/` | Claude 出 JSON，Grok 上載 |

## 每次開始前

`git pull` 攞最新版。唔好用舊副本覆蓋任何檔案。

如果你係用 GitHub 連接器改檔案，而唔係用 git：先喺自己部雲端電腦 clone 最新版，喺嗰度行下面嘅指令，再將有變嘅檔案寫返上 GitHub（通常係 `data/pro/<id>.json`、`data/pro/index.json`，有時仲有 `data/pro/silks.json`）。

## 賽前

1. 照舊加 `data/meetings/<id>.json` 同 `data/index.json`。
2. 收到 `<id>.json` 完整分析檔（例如 `2027-01-01-st.json`）就行：

   ```
   python3 scripts/add-pro-day.py <收到嘅檔案>
   ```

3. 出「錯誤」：停手，將訊息原文交返用戶，唔好自己改 JSON。
4. 出「留意」：可以繼續，但要將內容話俾用戶知。
5. 一齊 commit 同 push。

臨場更新：收到同名新檔，再行一次就會覆蓋。

## 賽後

照舊更新賽果同投注簿。`data/pro/` 唔使改。

## 唔好做

- 唔好刪走 `js/app.js` 入面嘅 `renderProEntry`，佢負責「完整分析」按鈕。
- 唔好改 `pro/index.html`，除非用戶指明。
- 唔好自己計或者估 `data/pro/` 嘅數字。
