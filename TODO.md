# TODO.md — Shadow Protocol

---

## ⬡ MM 同步

| title | status | importance | energy | effort | due | next_action | tags |
|-------|--------|------------|--------|--------|-----|-------------|------|
| 觀戰 UI（既有等待中項目）| queued | 2 | m | 240 | | 等 MVP 主體穩定再上 | SP,ui |
| Agentic Curriculum Phase 0 PoC | idea | 2 | h | 480 | | 純 Python Generator + Tester 跑 100 關 | SP,curriculum,research |
| Agentic Curriculum Phase 1 整合 | idea | 2 | h | 720 | | Generator 輸出整合進 SP MVP | SP,curriculum,integration |
| MVP v0.1 收尾 | active | 2 | m | 360 | | 直控模式六類事件完整測試 | SP,mvp |
| 文件治理整理（已完成）| done | 2 | l | 60 | | — | SP,governance |

---

## 宣傳片（Promo）— 連環圖 motion comic（改天 GPU 空檔做）

> AI 生成影片（VACE）動態太亂，改走「連環圖」路線：靜圖＋簡單運鏡＋BGM。
> 靜圖已驗證 Qwen-Image 品質佳、模型理解七鏡分鏡（見 `promo_shot1~7.mp4` 理解度草稿）。

- [ ] 7 鏡 × 3–4 張靜圖 ≈ 20 張（Qwen-Image、3D綠世界·青忍者背刀·紅警衛·四色語言、走位鐵律：忍者永在掩體/警衛背後）
      > GPU 卡點：Qwen 20B 需 ~40GB，但 ollama 佔 64GB 給 AI 客服。二選一：A 借空檔停 ollama 全速(~15分)／B CPU offload 不碰服務(~2-3hr)
- [ ] ffmpeg：Ken Burns 推拉 + 淡入淡出 + 片尾漩渦疊「暗影協定/SHADOW PROTOCOL」動態字 + BGM（免版權賽博樂）
- [ ] 素材：本尊 `ninja3_seed20.png`+`ninja3d_212.png`、警衛 `guard_202.png`、`SB_scene*_v2.png`
- 詳見 memory `sp-promo-video` 與 meeting `2026-07-03-SS-SP-VACE定裝與宣傳片生產.md`

---

## MVP v0.1 收尾（既有）

- [ ] 直控模式六類事件完整實作 + 終端輸出對齊
  > 詳見 `docs/ShadowProtocol_MVP_v0.1.md` Section 2
- [ ] 視覺層 Konva 結構驗收（gridLayer / wallsLayer / itemsLayer / actorsLayer）
- [ ] 10×10 網格邊界處理（牆 / 越界判斷）
- [ ] 蠟燭 / 卷軸 / 出口物件互動測試
- [x] Live Demo 部署：Cloudflare Pages（`python tools/deploy.py`），正式網址 strategy-space.leaflune.org/shadow-protocol/（早期寫 Vercel，已不用）

---

## 四個週目的限制（2026-12-18 定調）

- [ ] 一週目：指令上限（10 個以上、寬鬆）
  > 倍率待定（例如最短步數的 1.5～2 倍）；每按一次動作鍵算一個指令
- [ ] 三週目：時間限制（第一個動作開始倒數，不含寫積木的時間）
  > 腳本約 0.15 秒一步，手動按一步至少 1 秒；時限＝最短步數 × 係數（係數待定）
- [ ] 四週目：通用決策檔（規格見 `docs/SP四週目_通用決策檔規格.md`）
  > 需等 50 關到齊；先做「天花板測試」（完美答題的通用策略在現有關卡的通關率）
- [ ] 第 3～5 章關卡（雷射迴廊／巡邏突破／總攻核心）與三間公司設定
  > 公司名稱與惡行待 colombo 定；是否同屬一個財閥待定
- [ ] 20 關劇情文字（`js/story.js`）由 colombo 定稿

---

## 觀戰 UI（等 MVP 主體完成）

- [ ] 觀戰模式設計（讓非玩家看別人玩）
- [ ] 跟 SS 平台對接（如果未來要做天梯 / 排位）
- [ ] UI 完成後、SP 從「等觀戰 UI 才上」狀態畢業

---

## Agentic Curriculum（新方向、2026-05-13 規劃）

> 詳細 framing 見 `PROJECT.md` 末段「演進方向」

### Phase 0：PoC（最小驗證、1 週）

- [ ] 寫 Generator（純 Python）
  > 輸入：難度參數（牆密度 / 燭數 / 最短路徑長 / 分支因子）
  > 輸出：10×10 關卡 JSON（牆 / 燭 / 卷 / 出口 / spawn）
- [ ] 寫 Tester（純 Python）
  > BFS / A* 求最短解、計算難度分數
- [ ] 跑 100 次、輸出難度分布圖（histogram）
- [ ] 人工 review 10 個關卡、確認 Tester 評分合理
- [ ] 確認 Generator 能 detect「無解關卡」（要能讓 Tester 篩掉）

### Phase 1：整合進 SP MVP（2 週）

- [ ] Generator 輸出對齊 SP 既有關卡 JSON 格式
- [ ] 把 100 關按難度排序、塞進 SP Chapter 1-3
- [ ] Tester 算出的最短解、給玩家當 hint（提示「最少 X 步可解」）
- [ ] SP UI 加「難度顯示」（★★★★★）
- [ ] 體感驗證：玩 5 關、看體感難度跟 Tester 評分一致嗎
- [ ] 不一致 → 調 Tester 難度公式

### Phase 2：對抗式迭代（可選、後期）

- [ ] 設計「無聊關卡 / 太難關卡」penalty
- [ ] Generator 根據 reward 調參
- [ ] 接近 GAN 結構、但 ROI 後期評估

---

## 已完成

- [x] MVP v0.1 規格初稿（`docs/ShadowProtocol_MVP_v0.1.md`）
- [x] 世界觀文件、白皮書 v2、控制模式規格等設計文件
- [x] Live Demo 部署 Vercel
- [x] 文件治理整理：建 docs/ notes/ archive/、CLAUDE.md 從 MM 複製、新建 PROJECT.md + TODO.md（2026-05-13）

---

## 擱置

- 多人連線（同步回合制、複雜度高）
  > 擱置原因：MVP 還沒完、單機優先

- 「Cyber Protocol：暗影協定」品牌分支
  > 擱置原因：notes/ 內有相關文件、但目前以 Shadow Protocol 為主名稱
