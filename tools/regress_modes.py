"""功能回歸（補 regress.py 沒涵蓋的範圍）。regress.py 只測「指令篇」整串送出；這支測其他週目與已修過的錯誤：

  1. 遊玩篇：用鍵盤一步一步重播 20 關
  2. 腳本篇：用 Blockly 積木重播 20 關
  3. 函式積木裡放動作積木，能正常執行
  4. 觀測越界：有光＝false，其他欄位＝-1
  5. 在輸入框裡打字不會觸發遊戲鍵（打 r 不重載、w/a/s/d 不被攔截）
  6. 關卡編輯器：匯入再匯出，規則欄位不丟失，最短解不變
  7. 選單只連到 campaign.js 真的有資料的關卡

用法：python tools/regress_modes.py            全部
      python tools/regress_modes.py --only 1-3,2-6    只重播指定關卡（第 3～7 項照跑）
      python tools/regress_modes.py --skip-replay     只跑第 3～7 項（快，約 20 秒）
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from solver import load_campaign, solve
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + ROOT.replace(os.sep, "/") + "/"
KEY = {"forward": "w", "left": "a", "right": "d", "shoot": "s"}
BLOCK = {"forward": "sp_forward", "left": "sp_turn_left", "right": "sp_turn_right", "shoot": "sp_shoot"}
results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(("ok   " if ok else "FAIL ") + name + (f"  {detail}" if detail and not ok else ""), flush=True)


def chain(acts):
    node = None
    for a in reversed(acts):
        node = {"type": BLOCK[a], **({"next": {"block": node}} if node else {})}
    return node


def new_page(browser, qs, errs):
    page = browser.new_page(viewport={"width": 1430, "height": 930})
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(URL + "game.html?" + qs); page.wait_for_timeout(700)
    return page


def replay_play(browser, key, acts, steps):
    ch, lv = key.split("-"); errs = []
    page = new_page(browser, f"ch={ch}&lv={lv}&mode=play", errs)
    for a in acts:
        page.keyboard.press(KEY[a]); page.wait_for_timeout(90)
    page.wait_for_timeout(600)
    banner = page.locator("#banner .big").inner_text(); got = int(page.locator("#steps").inner_text()); page.close()
    return banner == "通 關" and got == steps and not errs, f"banner={banner} steps={got}/{steps} errs={errs[:1]}"


def replay_script(browser, key, acts, steps):
    ch, lv = key.split("-"); errs = []
    page = new_page(browser, f"ch={ch}&lv={lv}&mode=script", errs)
    ws = {"blocks": {"languageVersion": 0, "blocks": [{**chain(acts), "x": 10, "y": 10}]}}
    page.evaluate("w=>Blockly.serialization.workspaces.load(w, Blockly.getMainWorkspace())", ws)
    page.click("#btnRun")
    page.wait_for_function("document.getElementById('btnRun').disabled===false", timeout=len(acts) * 700 + 8000)
    banner = page.locator("#banner .big").inner_text(); got = int(page.locator("#steps").inner_text()); page.close()
    return banner == "通 關" and got == steps and not errs, f"banner={banner} steps={got}/{steps} errs={errs[:1]}"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only", default=""); ap.add_argument("--skip-replay", action="store_true")
    args = ap.parse_args()
    levels = load_campaign()
    keys = [k for k in levels if not args.only or k in args.only.split(",")]
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        if not args.skip_replay:
            for k in keys:
                steps, acts = solve(levels[k])
                ok, d = replay_play(b, k, acts, steps); check(f"遊玩篇重播 {k}", ok, d)
            for k in keys:
                steps, acts = solve(levels[k])
                ok, d = replay_script(b, k, acts, steps); check(f"腳本篇積木重播 {k}", ok, d)

        # 3. 函式積木
        errs = []; page = new_page(b, "ch=1&lv=1&mode=script", errs)
        page.evaluate("""()=>Blockly.serialization.workspaces.load({blocks:{languageVersion:0,blocks:[
            {type:'procedures_defnoreturn',x:10,y:10,fields:{NAME:'f'},inputs:{STACK:{block:{type:'sp_forward'}}}},
            {type:'procedures_callnoreturn',x:10,y:220,extraState:{name:'f'}}]}}, Blockly.getMainWorkspace())""")
        page.click("#btnRun"); page.wait_for_function("document.getElementById('btnRun').disabled===false", timeout=8000)
        check("函式積木裡的動作能執行", page.locator("#steps").inner_text() == "1" and not errs, f"steps={page.locator('#steps').inner_text()} errs={errs[:1]}")
        # 4. 觀測越界
        lit, x = page.evaluate("[api.obs(99,'lit'), api.obs(99,'x')]")
        check("觀測越界：有光＝false、其他＝-1", lit is False and x == -1, f"lit={lit} x={x}")
        # 5. 輸入框打字不觸發遊戲鍵
        page.evaluate("window.__marker=1; const i=document.createElement('input'); i.id='probe'; document.body.appendChild(i); i.focus();")
        page.keyboard.type("rwasdf ")
        page.wait_for_timeout(400)
        marker = page.evaluate("window.__marker"); typed = page.evaluate("document.getElementById('probe')?.value")   # 頁面被重載的話兩個都會是空的
        check("輸入框打字不觸發遊戲鍵", marker == 1 and typed == "rwasdf " and page.locator("#steps").inner_text() == "1",
              f"marker={marker} value={typed!r}")
        page.close()

        # 5b. 漸進式揭露：預設只露出需要的資訊
        pp = new_page(b, "ch=2&lv=9&mode=play", []); pc = new_page(b, "ch=2&lv=9&mode=command", [])
        states = lambda pg: pg.evaluate("['storyCard','missionCard','obs','infoBox'].map(i=>document.getElementById(i).open)")
        check("左欄四個摺疊框：劇情、任務預設展開，觀測、說明預設收合", states(pc) == [True, True, False, False], str(states(pc)))
        check("一週目不顯示觀測框", (not pp.is_visible("#obs")) and pc.is_visible("#obs"))
        pc.click("#obs > summary"); obs_open = pc.is_visible("#obs .obsTbl"); pc.click("#obs > summary"); obs_closed = not pc.is_visible("#obs .obsTbl")
        check("觀測框可展開、再收合", obs_open and obs_closed, f"{obs_open}/{obs_closed}")
        menu0 = pp.is_visible("#sysMore"); pp.click("#btnMore"); menu1 = pp.is_visible("#sysMore"); pp.click("#btnStatus"); menu2 = pp.is_visible("#sysMore")
        check("系統指令收在「⋯」選單：預設收起、點開、點指令後收回", (not menu0) and menu1 and (not menu2), f"{menu0}/{menu1}/{menu2}")
        tip0 = pp.is_visible("#tipBody"); pp.click("#tipBtn"); tip1 = pp.is_visible("#tipBody")
        check("提示預設收起、按了才展開", (not tip0) and tip1, f"{tip0}/{tip1}")
        # 點地圖格子 → 展開「物件說明」
        box = pc.locator("#stage canvas").first.bounding_box(); k = box["width"] / 440
        pc.mouse.click(box["x"] + (3 * 40 + 20) * k, box["y"] + (3 * 40 + 20) * k); pc.wait_for_timeout(200)
        check("點地圖格子會展開物件說明", pc.evaluate("document.getElementById('infoBox').open") is True)
        # 地圖有放大（桌面 1430×930，原本固定 440 寬）
        check("桌面地圖放大（寬 ≥ 520px）", box["width"] >= 520, f"寬 {box['width']:.0f}")
        # 破壞鈕：沒有封包的關卡不顯示；有封包的顯示
        pn = new_page(b, "ch=1&lv=1&mode=play", [])
        check("沒有封包的關卡不顯示破壞鈕，有封包的顯示", (not pn.is_visible("[data-act=shoot]")) and pp.is_visible("[data-act=shoot]"))
        # 動作鍵：前進與左右轉同為黃色圖示
        icons = pn.evaluate("[...document.querySelectorAll('[data-act=forward] img, [data-act=left] img, [data-act=right] img')].map(i=>i.getAttribute('src'))")
        check("前進、左轉、右轉使用導航式箭頭圖示", icons == ["assets/openmoji/sp-turn-left.svg", "assets/openmoji/sp-forward.svg", "assets/openmoji/sp-turn-right.svg"], str(icons))   # 畫面由左到右：左轉、前進、右轉
        pn.close(); pp.close(); pc.close()

        # 5c. 新手提示：週目第一次說明、新概念小卡、按鈕文字標籤（都只出現一次、記在瀏覽器）
        ctx = b.new_context(viewport={"width": 1430, "height": 930}); q = ctx.new_page(); q.goto(URL + "game.html?ch=1&lv=2&mode=play"); q.wait_for_timeout(500)
        txt = q.inner_text("#coach") if q.is_visible("#coach") else ""
        labels0 = q.evaluate("[...document.querySelectorAll('#ctrlRow .lbl')].map(b=>b.dataset.label)")
        check("第一次進來：顯示週目說明與新概念小卡，動作鍵有文字標籤", "一週目" in txt and "防火牆" in txt and "前進" in labels0 and "左轉" in labels0, f"{txt!r} {labels0}")
        q.click("[data-act=forward]"); q.wait_for_timeout(200)
        gone = not q.is_visible("#coach"); fwd = q.evaluate("document.querySelector('[data-act=forward]').classList.contains('lbl')"); left = q.evaluate("document.querySelector('[data-act=left]').classList.contains('lbl')")
        check("做第一個動作後小卡消失、按過的按鈕不再有標籤，沒按過的還在", gone and (not fwd) and left, f"{gone}/{fwd}/{left}")
        q.reload(); q.wait_for_timeout(500)
        check("重新載入後不再出現已看過的小卡，標籤記得已學會的按鈕", (not q.is_visible("#coach")) and (not q.evaluate("document.querySelector('[data-act=forward]').classList.contains('lbl')")))
        q.close()
        q = ctx.new_page(); q.add_init_script("localStorage.setItem('sp_coach_mode_command','1'); localStorage.setItem('sp_coach_wall','1')")
        q.goto(URL + "game.html?ch=1&lv=6&mode=command"); q.wait_for_timeout(500)
        txt = q.inner_text("#coach") if q.is_visible("#coach") else ""
        check("第一次遇到鑰匙：出現鑰匙說明（一次一個新概念）", "鑰匙" in txt and "二週目" not in txt, repr(txt))
        q.close(); ctx.close()

        # 5d. 滲透資訊＝情報（出發前就知道的）＋探測（忍者現在感覺到的）
        g = levels["2-7"]["data"][0]; gx, gy = g["x"], g["y"]
        pi = new_page(b, "ch=2&lv=7&mode=command", []); pi.click("#obs > summary")
        txt = pi.inner_text("#obs")
        check("滲透資訊含「情報」「探測」兩張表", pi.locator("#obs table").count() == 2 and "情報" in txt and "探測" in txt, txt[:40])
        got = pi.evaluate("[api.intelCount(), api.intel(0,'x'), api.intel(0,'y'), api.intel(0,'obj'), api.intel(5,'lit'), api.intel(9,'x'), api.obsCount() >= 4]")
        check("情報 API：第 0 筆＝目標卷軸，越界有光＝false／其他＝-1，探測表索引不變", got == [1, gx, gy, 5, False, -1, True], str(got))
        pi.click("#btnMore"); pi.click("#btnIntel"); pi.wait_for_timeout(150)
        out = pi.inner_text("#logBody")
        check("intel() 印出情報表（含卷軸座標）", "intel()" in out and f"({gx},{gy})" in out, out[-80:])
        pi.evaluate("""()=>Blockly.serialization.workspaces.load({blocks:{languageVersion:0,blocks:[{type:'sp_goal_x',x:10,y:10},{type:'sp_goal_y',x:10,y:60}]}}, Blockly.getMainWorkspace())""")
        code = pi.evaluate("Blockly.JavaScript.workspaceToCode(Blockly.getMainWorkspace())")
        check("目標 X／Y 積木產生 api.intel(0, …)", "api.intel(0, 'x')" in code and "api.intel(0, 'y')" in code, code)
        pp2 = new_page(b, "ch=2&lv=7&mode=play", [])
        pp2.click("#btnMore")
        check("一週目沒有情報／探測按鈕", (not pp2.is_visible("#btnIntel")) and (not pp2.is_visible("[data-a=senseObs]")))
        pi.close(); pp2.close()

        # 6. 編輯器匯入匯出往返
        page = b.new_page(viewport={"width": 1430, "height": 930}); eerrs = []; page.on("pageerror", lambda e: eerrs.append(str(e)))
        page.goto(URL + "editor.html"); page.wait_for_timeout(600)
        bad = []
        for k, L in levels.items():
            page.evaluate("t=>{document.getElementById('json').value=t; document.getElementById('btnImport').click();}", json.dumps(L, ensure_ascii=False))
            out = page.evaluate("levelObj()")
            for f in ("walls", "bulbs", "data", "tools", "ninja", "grid", "keys", "locks", "limits", "hint"):
                if json.dumps(out.get(f), sort_keys=True) != json.dumps(L.get(f), sort_keys=True) and not (L.get(f) in (None, [], {}) and out.get(f) in (None, [], {})):
                    bad.append(f"{k}.{f}")
            re_steps = page.evaluate("o=>{const r=SP.solve(o); return r?r.steps:null}", out)
            if re_steps != solve(L)[0]: bad.append(f"{k} 最短解 {re_steps}≠{solve(L)[0]}")
        check("編輯器匯入再匯出，規則欄位與最短解不變（20 關）", not bad and not eerrs, f"{bad[:6]} {eerrs[:1]}")
        page.close()

        # 7. 選單
        page = b.new_page(viewport={"width": 1430, "height": 930}); page.goto(URL + "index.html"); page.wait_for_timeout(600)
        counts = {c: page.locator(f'a.dot[data-ch="{c}"]').count() for c in range(1, 6)}
        want = {c: sum(1 for k in levels if k.startswith(f"{c}-")) for c in range(1, 6)}
        check("選單只連到已建置的關卡", counts == want, f"連結數 {counts}，關卡數 {want}")
        page.close(); b.close()

    bad = [r for r in results if not r[1]]
    print(f"\n結果：{len(results) - len(bad)}/{len(results)} 通過" + ("" if not bad else f"，失敗 {len(bad)} 項"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
