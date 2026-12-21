"""回歸測試：在真的遊戲（game.html，無頭 Chromium）裡，照獨立求解器算出的最短解把每一關打一遍。

檢查：
  1. 通關、步數＝求解器的最短步數、沒有 JS 錯誤                （引擎規則與求解器交叉驗證）
  2. 開場的觀測表、終端機輸出（去掉時間戳）、提示文字與基準相同   （外部呈現沒有意外跑掉）
用法：
  python tools/regress.py                 比對基準（改完任何東西都先跑這個）
  python tools/regress.py --only 1-3,2-6  只跑指定關卡
  python tools/regress.py --update        重新記錄基準（只有「行為本來就要改」時才用，並同步更新設計文件）
需要：playwright（pip install playwright；playwright install chromium）
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solver import load_campaign, solve, ROOT
from playwright.sync_api import sync_playwright

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "baseline.json")
KEY = {"forward": "w", "left": "a", "right": "d", "shoot": "s"}
OBS_JS = "Array.from({length:api.obsCount()},(_,i)=>[api.obs(i,'obj'),api.obs(i,'x'),api.obs(i,'y'),api.obs(i,'dir'),api.obs(i,'lit')])"


def norm(line):
    return re.sub(r"^\d\d:\d\d\.\d", "", line).strip()


def run_level(browser, key, acts):
    ch, lv = key.split("-")
    page = browser.new_page(viewport={"width": 1430, "height": 930})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(f"file:///{ROOT.replace(os.sep, '/')}/game.html?ch={ch}&lv={lv}&mode=command")
    page.wait_for_timeout(700)
    # 左欄：匿名線人劇情＋任務卡（含收起來的提示）。用 textContent 讀，不受分頁有沒有顯示影響
    rec = {"side": page.evaluate("[document.getElementById('storyBody'), document.getElementById('missionBody')].map(e=>e.textContent.replace(/\\s+/g,' ').trim()).join(' | ')"),
           "obs0": page.evaluate(OBS_JS),
           "limit": page.locator("#cmdCount").inner_text()}
    for a in acts: page.keyboard.press(KEY[a])
    page.keyboard.press("Enter")
    page.wait_for_timeout(len(acts) * 380 + 1500)
    rec["banner"] = page.locator("#banner .big").inner_text()
    rec["steps"] = int(page.locator("#steps").inner_text())
    rec["term"] = [norm(l) for l in page.locator("#logBody > div").all_inner_texts()]
    rec["errors"] = errs
    page.close()
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true"); ap.add_argument("--only", default="")
    args = ap.parse_args()
    levels = load_campaign()
    keys = [k for k in levels if not args.only or k in args.only.split(",")]
    base = json.load(open(BASE, encoding="utf-8")) if os.path.exists(BASE) and not args.update else {}
    new, bad = {}, []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for k in keys:
            steps, acts = solve(levels[k])
            rec = run_level(b, k, acts); rec["solver_steps"] = steps; rec["acts"] = acts; new[k] = rec
            problems = []
            if rec["banner"] != "通 關": problems.append(f"沒通關（{rec['banner']}）")
            if rec["steps"] != steps: problems.append(f"步數 {rec['steps']}≠求解器 {steps}")
            if levels[k].get("minSteps") is not None and levels[k]["minSteps"] != steps: problems.append(f"campaign.js 的 minSteps {levels[k]['minSteps']}≠求解器 {steps}")
            if rec["errors"]: problems.append(f"JS 錯誤 {rec['errors'][:1]}")
            if base and k in base:
                for f in ("side", "obs0", "limit", "term"):
                    if rec[f] != base[k][f]: problems.append(f"{f} 與基準不同")
            elif base: problems.append("基準裡沒有這一關")
            print(("FAIL " if problems else "ok   ") + f"{k} {levels[k]['name']}  steps={rec['steps']}", "; ".join(problems), flush=True)
            if problems: bad.append(k)
        b.close()
    if args.update and bad:
        print("\n有關卡沒通過或資料不一致，不寫入基準：", bad); sys.exit(1)
    if args.update:
        old = json.load(open(BASE, encoding="utf-8")) if os.path.exists(BASE) else {}
        old.update(new); json.dump(old, open(BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("基準已更新:", BASE)
    print("\n結果:", "全部通過" if not bad else f"{len(bad)} 關有問題 → {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
