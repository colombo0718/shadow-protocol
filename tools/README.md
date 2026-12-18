# tools/ — 回歸安全網

目的：改了程式之後，**機器自己判斷有沒有跑掉**（AI 看不到畫面、沒有跨對話記憶，需要這道錨）。

| 檔案 | 作用 |
|---|---|
| `solver.py` | **獨立的規則實作**（Python）：光區、移動、鑰匙／鎖、惡意封包，算每關最短解與動作序列。和遊戲引擎各寫一份，用來**交叉驗證**。 |
| `regress.py` | 在真的遊戲（無頭 Chromium）裡，照 `solver.py` 的最短解把每一關打一遍。 |
| `regress_modes.py` | **功能回歸**：遊玩篇／腳本篇（Blockly）逐關重播、函式積木、觀測越界、輸入框打字不觸發遊戲鍵、編輯器匯入再匯出、選單只連已建置關卡。補 `regress.py` 沒涵蓋的範圍。 |
| `engine_check.py` | `js/engine.js` 的求解器與 `solver.py` 對 20 關最短步數交叉驗證。 |
| `baseline.json` | 基準：每關的提示、開場觀測表、可發送次數、終端機輸出（去掉時間戳）、最短解。 |

## 用法
```
python tools/regress.py                 # 改完任何東西都先跑這個（約 3 分鐘）
python tools/regress.py --only 1-3,2-6  # 只跑指定關卡
python tools/regress.py --update        # 重新記錄基準（有關卡沒通過時會拒絕寫入）
python tools/regress_modes.py          # 功能回歸（約 4 分鐘；--skip-replay 只跑修過的錯誤，約 20 秒）
```
需要 `pip install playwright` 與 `playwright install chromium`。

## 檢查什麼
1. 通關、**步數＝求解器的最短步數**、`campaign.js` 的 `minSteps` 正確、沒有 JS 錯誤（引擎規則與求解器不一致就會失敗）。
2. 開場觀測表、終端機輸出、提示文字、次數文字與基準相同（外部呈現沒有意外改變）。

## 何時可以 `--update`
**只有「行為本來就要改」時**（例如改了提示文字、終端機用語、觀測表格式），而且要**同步更新設計文件**（`docs/SP遊戲設計_攻防全循環.md`）。純重構（搬程式、拆檔）不該需要更新基準；如果跑出差異，代表外部呈現被改到了，先回報、不要直接覆蓋基準。

## 改規則時
遊戲引擎與 `solver.py` 兩邊都要改；改完 `regress.py` 的「步數＝求解器」會抓出兩邊不一致。

## 注意
- 本資料夾不影響遊戲執行。**注意**：Cloudflare Pages 直接上傳會公開資料夾內所有檔案（`.assetsignore` 無效），所以部署請用 `python tools/deploy.py`（只放行清單內的遊戲本體），不要直接 `wrangler pages deploy .`。
- 關卡資料用的最短解也可用 `python tools/solver.py` 列出並與 `campaign.js` 的 `minSteps` 對照。
