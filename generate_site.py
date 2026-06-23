#!/usr/bin/env python3
"""
MK Group - サービス一覧サイト ジェネレーター
GitHub Pages 用 静的サイトを生成・管理するスクリプト

使い方:
  python generate_site.py           # index.html を生成（デフォルト）
  python generate_site.py --check   # リンク先URLを確認
  python generate_site.py --serve   # ローカルでプレビュー (http://localhost:8000)
"""

import argparse
import http.server
import os
import shutil
import socketserver
import urllib.request
import urllib.error
from pathlib import Path

# ── サービス定義 ─────────────────────────────────────────────
SERVICES = [
    {
        "id": "taxi",
        "label": "タクシー・\nハイヤー",
        "color": "#d9373e",
        "url": "https://www.mk-group.co.jp/kyoto",
        "icon": "taxi",
    },
    {
        "id": "bus",
        "label": "観光バス・\nドライバー手配",
        "color": "#4caf65",
        "url": "https://www.mk-bus.com/",
        "icon": "bus",
    },
    {
        "id": "oil",
        "label": "ガソリンスタンド\n車検・洗車",
        "color": "#2563b0",
        "url": "https://www.mk-group.co.jp/oil/",
        "icon": "gas",
    },
    {
        "id": "car_sales",
        "label": "車両売買・\nレンタカー",
        "color": "#5aaed4",
        "url": "#",          # ← URLが決まったら変更してください
        "icon": "cars",
    },
    {
        "id": "repair",
        "label": "認証整備工場\n修理・鈑金",
        "color": "#c9922a",
        "url": "#",          # ← URLが決まったら変更してください
        "icon": "gear",
    },
    {
        "id": "insurance",
        "label": "各種保険",
        "color": "#d985a5",
        "url": "#",          # ← URLが決まったら変更してください
        "icon": "heart",
    },
    {
        "id": "sports",
        "label": "スポーツ・\nアミューズメント",
        "color": "#7ab233",
        "url": "https://mkciel.net/",
        "icon": "bowling",
    },
    {
        "id": "travel",
        "label": "旅行・\nバスツアー",
        "color": "#3aadce",
        "url": "https://www.mk-group.co.jp/mktravel/",
        "icon": "travel",
    },
    {
        "id": "security",
        "label": "警備・\n防犯設備",
        "color": "#8b2252",
        "url": "#",          # ← URLが決まったら変更してください
        "icon": "guard",
    },
]

PARTNERS = [
    {"name": "スズキ\nカーズ",  "url": "https://www.suzuki.co.jp/"},
    {"name": "カーセブン",      "url": "#"},
    {"name": "アクア\nクララ",  "url": "#"},
    {"name": "ドコモ\nショップ","url": "https://www.docomo.ne.jp/"},
    {"name": "ローソン",        "url": "https://www.lawson.co.jp/"},
]

OUTPUT_DIR = Path(__file__).parent


def check_urls():
    """すべてのURLが有効か確認する"""
    print("🔍 URL確認中...\n")
    all_urls = [s["url"] for s in SERVICES] + [p["url"] for p in PARTNERS]
    all_urls = [u for u in all_urls if u != "#"]

    ok = 0
    ng = 0
    for url in all_urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                print(f"  ✅ {resp.status}  {url}")
                ok += 1
        except urllib.error.HTTPError as e:
            print(f"  ⚠️  {e.code}  {url}")
            ng += 1
        except Exception as e:
            print(f"  ❌ エラー  {url}  ({e})")
            ng += 1

    print(f"\n結果: ✅ {ok} 件OK  ❌ {ng} 件NG")
    print("（#のURLは未設定のためスキップしました）")


def serve_local(port: int = 8000):
    """ローカルでプレビューサーバーを起動する"""
    os.chdir(OUTPUT_DIR)
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"🌐 プレビュー起動: http://localhost:{port}")
        print("   終了するには Ctrl+C を押してください\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nサーバーを停止しました")


def print_deploy_guide():
    """GitHub Pages デプロイ手順を表示"""
    print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  GitHub Pages デプロイ手順
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. GitHubでリポジトリ「mktaxitest」を作成（まだなければ）

2. ローカルでGitを初期化してpush:
     cd mktaxitest/
     git init
     git add .
     git commit -m "MKグループ サービス一覧ページ 初版"
     git branch -M main
     git remote add origin https://github.com/mktraveltour/mktaxitest.git
     git push -u origin main

3. GitHubリポジトリ → Settings → Pages
     Source: Deploy from a branch
     Branch: main  /  (root)
   「Save」をクリック

4. 数分後に公開URL:
   https://mktraveltour.github.io/mktaxitest/

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
URLを変更したいときは、このファイル (generate_site.py) の
SERVICES リストの "url" 欄を書き換えて再生成してください。
""")


def main():
    parser = argparse.ArgumentParser(description="MK Group サイト管理スクリプト")
    parser.add_argument("--check", action="store_true", help="リンク先URLを確認する")
    parser.add_argument("--serve", action="store_true", help="ローカルプレビューを起動する")
    parser.add_argument("--port", type=int, default=8000, help="ローカルサーバーのポート番号")
    args = parser.parse_args()

    if args.check:
        check_urls()
    elif args.serve:
        serve_local(args.port)
    else:
        # デフォルト: デプロイ手順を表示
        print("✅ ファイル構成:")
        for f in sorted(OUTPUT_DIR.glob("*")):
            if f.is_file():
                size = f.stat().st_size
                print(f"   {f.name}  ({size:,} bytes)")
        print()
        print_deploy_guide()


if __name__ == "__main__":
    main()
