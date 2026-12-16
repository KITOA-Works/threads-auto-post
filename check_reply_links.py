"""posts.json のリプライに入っているリンクが実際に開けるか確認する。

■ 必ずタグを外して叩く(2026-12-16 追加)
  以前はタグ付きURLのまま確認していたため、アソシエイトのレポートに
  自分のアクセスがクリックとして計上されていた。
  (11/30=31件・12/09=61件・12/11=33件。過去30日のクリック139のうち125以上)
  自己クリックは数字を汚すうえ、プログラム上も望ましくないので、
  確認のときは ?tag= 以降を落としてから取得する。
"""
import json
import os
import re
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def strip_tag(url):
    """アソシエイトタグを取り除く(自己クリックを発生させないため)"""
    url = re.sub(r"[?&]tag=[^&]*", "", url)
    return url.replace("?&", "?").rstrip("?&")


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept-Language": "ja,en;q=0.8",
            })
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if e.code == 503 and i < tries - 1:
                time.sleep(6)
                continue
            return e.code
        except Exception as e:  # noqa: BLE001
            if i < tries - 1:
                time.sleep(6)
                continue
            return str(e)[:60]
    return "?"


def main():
    with open(os.path.join(HERE, "posts.json"), encoding="utf-8") as f:
        cfg = json.load(f)

    urls = []
    for i, p in enumerate(cfg["posts"]):
        for m in re.findall(r"https://\S+", p.get("reply") or ""):
            urls.append((i, m))

    ng = 0
    for i, url in urls:
        status = fetch(strip_tag(url))
        ok = status == 200
        if not ok:
            ng += 1
        print(f"{'OK ' if ok else '!! '} {i:>2} {status} {strip_tag(url)[:72]}")
        time.sleep(3)

    print(f"\n確認 {len(urls)}本 / 到達しなかったもの {ng}件")
    print("※ タグを外して確認したため、アソシエイトのクリックには計上されません")


if __name__ == "__main__":
    main()
