# PROJECT.md — Shadow Protocol（暗影協定）

## 這是什麼

**Shadow Protocol** 是 LeafLune 戰術空間（SS）旗下的**潛行策略 × 資訊安全 × AI 教育**同步回合制策略遊戲。

玩家操控數位戰場上的智能程式、在光明與陰影之間進行攻防：忍者的潛行、守衛的掃描、陷阱的佈置——這些都是真實的資安攻防演算法模擬。

**不只是遊戲、是讓學生自然理解加密、入侵偵測、AI 策略的互動學習環境**。

---

## LL 三軸定位

- **空間軸**：對外（SS 子產品、有用戶會玩）
- **時間軸**：未來 → 現在（MVP v0.1 開發中、Live Demo 可玩）
- **內容軸**：玩樂 × 學習（Edutainment 中間偏玩樂）

**所屬品牌**：SS（Strategy Space 戰術空間）旗下、不是獨立平台。

---

## 線上 Live Demo

🕹️ <https://strategy-space.leaflune.org/shadow-protocol/>（正式對外網址，由 SS 站掛在子路徑；2026-12-15 起）
　　底層仍是 Cloudflare Pages 直接上傳：<https://shadow-protocol-2rw.pages.dev/>（預設網址，部署目標不變）。舊的 Vercel 網址已不再使用。
　　注意：兩個網址的 localStorage 不互通（通關進度 `sp_cleared` 各存各的）；專案內連結一律用相對路徑，才能掛在子路徑下。

---

## 架構概覽

```
shadow-protocol/
├── CLAUDE.md       通用員工手冊（從 MM 複製）
├── PROJECT.md      本檔
├── README.md       對外介紹（給玩家 / 訪客）
├── TODO.md         待辦 + ⬡ MM 同步表
├── cover.png       封面圖
├── index.html      關卡選擇畫面（章節 / 手動·二周目 / 10 關進度）— 玩家入口
├── game.html       實戰引擎（Konva）：移動 / 燈泡光區遮擋 / 踏光暴露 / 過關存檔
├── dev.html        腳本模式開發版（Blockly + 守衛 AI 手電筒·巡邏沙盒）
├── editor.html     關卡編輯器（「佈防模式」，匯出同 schema JSON）
├── campaign.js     關卡資料 CAMPAIGN registry（官方關卡 / 佈防 / PvP 共用 schema）
├── cyberBlockly.html   Blockly 編輯器頁面（早期實驗）
├── show-grid.html  網格除錯頁
│
├── docs/           硬約束文件（規格、改了會壞）
│   ├── ShadowProtocol_MVP_v0.1.md
│   ├── Shadow Protocol｜控制模式與可見性規格（Final Draft）.md
│   ├── ShadowProtocol_Mode_Visibility_Spec.md
│   └── ShadowProtocol_ProgramSystem.md
│
├── notes/          軟敘述（世界觀、設計想法、白皮書）
│   ├── Shadow_Protocol_世界觀與系統總覽.md
│   ├── ShadowPath_陰影之路.md
│   ├── ShadowProtocol_MirrorModes.md
│   ├── Shadow_Protocol_Whitepaper_v2.0.md
│   └── 💠 Cyber Protocol：暗影協定.md
│
└── archive/        歷史備份（舊版 HTML / 不再使用文件）
    ├── LL_Universe_MasterPlan_v1.md（應去 MM 看最新版）
    ├── index_20251108.html
    └── index_20260401.html
```

---

## 核心玩法（從 README 提煉）

### 同步回合制（Simultaneous Turns）
玩家與 AI 同時提交行動、同時結算——消除等待感、製造策略張力。

### 光影系統
- **陰影格**：加密通道、程式完全隱身
- **光照格**：開放通道、暴露在掃描下
- 熄燭 / 投石 / 設陷影響戰場光影格局

### 聽覺系統
聲音穿牆傳播、不同動作不同聲源半徑、可洩露位置也可製造誘餌。

### 四種玩法（2026-12-18 定案，`?mode=` 參數）

> **2026-12-24 決定：玩家看得到的畫面一律只用「遊玩篇／指令篇／腳本篇／智能篇」，不使用「幾週目」這個遊戲圈術語**（國小學生可能看不懂）。「一～四週目」只留作開發文件裡的內部說法。

| 週目 | mode | 篇名 | 玩法 |
|---|---|---|---|
| 一週目 | `play` 🕹️ | 遊玩篇 | 控制區／鍵盤按了就動，不限次數 |
| 二週目 | `command` 📟 | 指令篇 | 鍵盤區打字、一次送出整串 `run("AWWD")`，每關有送出次數限制 |
| 三週目 | `script` | 腳本篇 | Blockly 積木寫腳本 |
| 四週目 | `ai` | 智能篇 | 尚未開放。一份通用決策檔（給 Kev）從第 1 關連續打到第 50 關，評通關率；規格見 [`docs/SP四週目_通用決策檔規格.md`](docs/SP四週目_通用決策檔規格.md) |

介面按鈕分三類：鍵盤（打字，僅指令篇）／控制（動到忍者，有時間戳）／系統（`intel() list() info(x,y) story() mission() status() help() clear() reset() exit()`，不動遊戲世界、不加時間戳）。左欄資訊都有對應的終端機指令（匿名線人＝`story()`、任務＝`mission()`、滲透資訊＝情報 `intel()`＋探測 `list()`、物件說明＝`info(x,y)`），手機直立時左欄整欄隱藏。

### 劇情（`js/story.js`）
匿名線人負責講故事：我們是「俠盜」，只偷證據、不拿錢、不破壞、不留後門（三行規，每章第 1 關顯示），反派是偷看小朋友東西賺錢的公司（第一章「偷聽鳥科技」、第二章「亮眼遊戲」）。20 關的劇情文字在 `js/story.js`（初稿，由 colombo 定稿）；玩法提示仍是 `campaign.js` 的 `hint`，顯示在「任務」卡片。對象是中小學生。

### 早期三種控制模式（舊紀錄）

| 模式 | 說明 | 提示符 |
|------|------|--------|
| **直控 Direct** | 按鍵即行動、適合新手 | `:` |
| **指令 Command** | 一次規劃 N 步、提交後執行 | `>` |
| **腳本 Script** | Blockly 積木撰寫 AI 自動行為 | `$` |

---

## 開發現況

> 最後同步：2026-07-17（依實際程式碼、非文件推測）。**本節是舊紀錄**，最新現況（Junior／Senior 範圍、已完成與未完成項目）見 [`docs/SP版本規劃_Junior與Senior.md`](docs/SP版本規劃_Junior與Senior.md) §四。

- **可玩關卡**：第一章 10 關已建置（`campaign.js`）—— 忍者潛入偷卷軸、避燈泡光區、算最短解 ⭐
- **實戰引擎** `game.html`：Konva 繪製、Bresenham 光線遮擋的燈泡光區、踏光即暴露、步數 vs `minSteps` 評比、`sp_cleared` localStorage 存進度
- **關卡選擇** `index.html`：章節列表 + 10 關進度點 + 手動 / 二周目切換
- **關卡編輯器** `editor.html`（佈防模式）：可視化編關、匯出同 schema JSON
- **腳本模式** `dev.html`：Blockly 積木 + 守衛 AI（手電筒 / 巡邏 / FOV）沙盒，開發中
- **schema 野心**：`campaign.js` 一份 schema 通吃 官方關卡 / 佈防編輯 / PvP 攻城篇分享碼 / BFS 安全係數評估器；已預留 `guards / lasers / smoke / packet` 欄位（第一章關卡尚未用到、玩法未全接線）
- **歷史里程碑**：MVP v0.1（直控 + 開燈 + 撿卷過關）已達成，規格封存於 [`docs/ShadowProtocol_MVP_v0.1.md`](docs/ShadowProtocol_MVP_v0.1.md)（階段性目標、不再更動）
- **Live Demo**：[strategy-space.leaflune.org/shadow-protocol](https://strategy-space.leaflune.org/shadow-protocol/)（底層 Cloudflare Pages）

---

## 演進方向：Agentic Curriculum

> 2026-05-13 浮現的戰略方向、未來 PoC 起點

Shadow Protocol 的離散網格 + 元件少 + 規則清楚的結構、**完美適合**「Generator + Tester」對抗式關卡生成架構：

```
Generator Agent  →  生成 10×10 關卡（牆/燭/卷/出口配置）
       ↓
Tester Agent    →  BFS/A* 求解、量化難度分數
       ↓
Curriculum Curator → 100 關按難度排序、形成階梯
       ↓
玩家體驗            → 不是手刻關卡、是 AI 生成 + 階梯化的 curriculum
```

**教育意義升級**：
- 玩家玩 SP 的同時、體驗 PCGML（Procedural Content Generation via ML）
- 跟 RR（強化教室）的 curriculum learning 教學主線**完美呼應**
- 老師可指著遊戲說：「這 30 關不是手刻、是 AI 設計階梯化的結果」

落地三階段：
- **Phase 0** PoC：純 Python 寫 Generator + Tester、跑 100 關、看難度分布（1 週）
- **Phase 1**：整合進 SP MVP、玩家實玩驗證體感（2 週）
- **Phase 2**（可選）：對抗式迭代、Generator 學會生「有趣」關卡

詳細任務見 [`TODO.md`](TODO.md)。

---

## 已知坑 / 注意事項

- `archive/index_20260401.html` 是舊的 Blockly 開發版（與 `dev.html` 同源），**非**現行 `index.html`——現行 `index.html` 已改為關卡選擇畫面
- `archive/LL_Universe_MasterPlan_v1.md` 是舊版 LL 總藍圖、**已過時**、最新版請去 `matrix-manager/UNIVERSE.md`
- `CLAUDE.md` 從 `matrix-manager/CLAUDE.md` 同步複製、不可自己改寫

---

## 部署

- 平台：**Cloudflare Pages，直接上傳（direct upload）**，不是 git 連動、不在 Vercel。
- **部署指令：`python tools/deploy.py`**（先 `--dry-run` 看清單）。它只把「遊戲本體」（選單、遊戲、編輯器、關卡資料、圖示與字體、固定版本函式庫、封面）複製到 `.deploy/` 再上傳。
- **絕對不要用 `wrangler pages deploy .`**：Pages 直接上傳會公開整個資料夾所有檔案（`.assetsignore` 無效），包含 CLAUDE.md、docs/、notes/、archive/ 等內部文件。要公開新檔案，改 `tools/deploy.py` 的 `PUBLIC` 清單。
- 版控：本機 git（2026-12-02 起，尚無 GitHub 遠端）；重構前快照標籤 `pre-refactor`。
- 改完程式先跑回歸：`python tools/regress.py`（說明見 `tools/README.md`）。第三方函式庫固定版本、放在 `vendor/`（見 `vendor/README.md`），遊戲不依賴外部網站。

---

## 開發規範

- commit 訊息：繁體中文
- HTML 多版本歷史：舊版進 `archive/`、`index.html` 是 current
- 設計文件改動：硬約束（規格、API）進 `docs/`、軟敘述（世界觀、想法）進 `notes/`
- 重大架構決策寫進 `meetings/`（在 `matrix-manager/meetings/`）

---

## 相關文件

- **版本規劃（Junior＝書籍版範圍＋大 MVP／Senior）**：[`docs/SP版本規劃_Junior與Senior.md`](docs/SP版本規劃_Junior與Senior.md)
- MVP 規格：[`docs/ShadowProtocol_MVP_v0.1.md`](docs/ShadowProtocol_MVP_v0.1.md)
- 世界觀總覽：[`notes/Shadow_Protocol_世界觀與系統總覽.md`](notes/Shadow_Protocol_世界觀與系統總覽.md)
- 白皮書 v2：[`notes/Shadow_Protocol_Whitepaper_v2.0.md`](notes/Shadow_Protocol_Whitepaper_v2.0.md)
- LL 宇宙狀態：[`matrix-manager/UNIVERSE.md`](../matrix-manager/UNIVERSE.md)
