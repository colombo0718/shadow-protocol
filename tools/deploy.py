"""部署：只把「遊戲本體」複製到暫存資料夾再上傳（Cloudflare Pages direct upload）。

為什麼不直接 `wrangler pages deploy .`：Pages 直接上傳會把資料夾裡**所有檔案**公開（.assetsignore 無效），
包括 docs／notes／archive／CLAUDE.md 等內部文件。這支腳本只放行 PUBLIC 清單裡的東西。

用法：
  python tools/deploy.py --dry-run     只列出會上傳哪些檔案，不上傳
  python tools/deploy.py               複製到 .deploy/ 並上傳
要公開新的檔案時，改下面的 PUBLIC。
"""
import argparse, os, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, ".deploy")

# 放行清單：檔案或資料夾（相對專案根目錄）
PUBLIC = [
    "index.html", "game.html", "editor.html", "campaign.js", "js",
    "assets",            # OpenMoji 圖示、內嵌字體
    "vendor",            # 固定版本的 Konva／Blockly（離線也能玩）
    "cover.png",
    "home-mock.html",    # （暫時）假首頁，只在 pages.dev 給 colombo 看版面；定案後移除這一行。不可同步到 SS 專案庫
]


def stage():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    files = []
    for item in PUBLIC:
        src = os.path.join(ROOT, item)
        if not os.path.exists(src): raise SystemExit(f"清單裡的 {item} 不存在")
        if os.path.isdir(src):
            for r, _, fs in os.walk(src):
                for f in fs:
                    p = os.path.join(r, f); rel = os.path.relpath(p, ROOT)
                    os.makedirs(os.path.dirname(os.path.join(OUT, rel)), exist_ok=True); shutil.copy2(p, os.path.join(OUT, rel)); files.append(rel)
        else:
            shutil.copy2(src, os.path.join(OUT, item)); files.append(item)
    return files


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); a = ap.parse_args()
    files = stage()
    print(f"放行 {len(files)} 個檔案：")
    for f in files[:12]: print("  ", f)
    if len(files) > 12: print("   …")
    if a.dry_run: sys.exit(0)
    subprocess.check_call("npx wrangler pages deploy .deploy --project-name=shadow-protocol --branch=master", shell=True, cwd=ROOT)
