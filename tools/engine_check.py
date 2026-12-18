"""js/engine.js 的 SP.solve 對上 tools/solver.py：20 關最短步數必須一致（兩份獨立實作交叉驗證）。
用法：python tools/engine_check.py"""
import os, sys, pathlib
sys.path.insert(0, os.path.dirname(__file__))
import solver
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
camp = solver.load_campaign()
bad = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((ROOT / "game.html").as_uri() + "?ch=1&lv=1&mode=command"); pg.wait_for_timeout(500)
    for key, L in camp.items():
        want = solver.solve(L)[0]
        got = pg.evaluate("L=>{const r=SP.solve(L);return r?r.steps:null}", L)
        ok = want == got
        bad += not ok
        print(("OK  " if ok else "FAIL"), key, "python", want, "js", got)
    b.close()
if errs: print("頁面錯誤:", errs); bad += 1
print("全部一致" if not bad else f"{bad} 項不一致"); sys.exit(1 if bad else 0)
