#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""公式ドキュメントをローカルの markdown ライブラリへ同期する。

機能カタログ (data-studio-native-capabilities.json) の source_claims にある
URL を取得し、markdown へ変換して library/ に保存する。毎回Webを見に行く
代わりに、このライブラリを参照する。

使い方:
  python3 sync_reference_library.py                 # 初回取得 or 全件更新
  python3 sync_reference_library.py --check         # 鮮度確認のみ(取得しない)
  python3 sync_reference_library.py --if-stale      # 古いものだけ再取得
  python3 sync_reference_library.py --max-age-days 90

終了コード:
  0 = ライブラリは新鮮(または同期成功)
  1 = --check で古い/欠落エントリあり(同期を推奨)
  2 = 取得エラー(ネットワーク不可など。既存キャッシュはそのまま)
"""
import argparse
import json
import re
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CATALOG = SKILL_DIR / "references" / "data-studio-native-capabilities.json"
LIBRARY = SKILL_DIR / "library"
INDEX = LIBRARY / "index.json"
UA = "Mozilla/5.0 (compatible; data-studio-builder-skill/1.0)"

SKIP_TAGS = {"script", "style", "nav", "header", "footer", "noscript", "svg", "iframe"}
BLOCK_TAGS = {"p", "div", "section", "article", "li", "tr", "br"}
HEADINGS = {"h1": "# ", "h2": "## ", "h3": "### ", "h4": "#### ", "h5": "##### ", "h6": "###### "}


class TextExtractor(HTMLParser):
    """<main>/<article> があればその中だけを抽出し、ナビ等のノイズを除く。"""

    def __init__(self, gate_on_main=True):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0
        self.pending_prefix = ""
        self.gate_on_main = gate_on_main
        self.main_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("main", "article"):
            self.main_depth += 1
        if tag in SKIP_TAGS:
            self.skip_depth += 1
        elif tag in HEADINGS:
            self.parts.append("\n\n")
            self.pending_prefix = HEADINGS[tag]
        elif tag == "li":
            self.parts.append("\n- ")
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")
        elif tag in ("td", "th"):
            self.parts.append(" | ")

    def handle_endtag(self, tag):
        if tag in ("main", "article") and self.main_depth:
            self.main_depth -= 1
        if tag in SKIP_TAGS and self.skip_depth:
            self.skip_depth -= 1
        elif tag in HEADINGS:
            self.pending_prefix = ""
            self.parts.append("\n")

    def handle_data(self, data):
        if self.skip_depth or (self.gate_on_main and not self.main_depth):
            return
        text = data.strip()
        if not text:
            return
        if self.pending_prefix:
            self.parts.append(self.pending_prefix)
            self.pending_prefix = ""
        self.parts.append(text + " ")


def html_to_markdown(raw):
    p = TextExtractor(gate_on_main=True)
    p.feed(raw)
    text = "".join(p.parts)
    if len(text.strip()) < 200:  # <main> が無いページはページ全体から抽出
        p = TextExtractor(gate_on_main=False)
        p.feed(raw)
        text = "".join(p.parts)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"^-\s*$", "", text, flags=re.MULTILINE)  # 空のリスト項目を除去
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


class LinkExtractor(HTMLParser):
    """<main>/<article> 内のリンクだけを収集する。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.main_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("main", "article"):
            self.main_depth += 1
        if tag == "a" and self.main_depth:
            href = dict(attrs).get("href", "")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag):
        if tag in ("main", "article") and self.main_depth:
            self.main_depth -= 1


def slugify(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s[:60] or "page"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def load_index():
    if INDEX.exists():
        return json.loads(INDEX.read_text(encoding="utf-8"))
    return {"entries": {}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="鮮度確認のみ")
    ap.add_argument("--if-stale", action="store_true", help="古い/欠落エントリだけ取得")
    ap.add_argument("--max-age-days", type=int, default=90)
    args = ap.parse_args()

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    claims = catalog.get("source_claims", {})
    index = load_index()
    now = datetime.now(timezone.utc)

    stale = []
    for cid, claim in claims.items():
        ent = index["entries"].get(cid)
        if not ent or not (LIBRARY / ent["file"]).exists():
            stale.append((cid, "未取得"))
            continue
        age = (now - datetime.fromisoformat(ent["fetched_at"])).days
        if age > args.max_age_days:
            stale.append((cid, f"{age}日前に取得"))

    if args.check:
        fns = index.get("functions", {})
        if not fns:
            stale.append(("functions", "関数リファレンス未取得"))
        else:
            old = sum(1 for e in fns.values()
                      if (now - datetime.fromisoformat(e["fetched_at"])).days > args.max_age_days)
            if old:
                stale.append(("functions", f"{old}/{len(fns)} 件が期限切れ"))
        if stale:
            for cid, why in stale:
                url = claims[cid]["url"] if cid in claims else ""
                print(f"STALE: {cid} ({why}) {url}")
            print(f"\n{len(stale)} 件が要更新。sync_reference_library.py を実行してください")
            return 1
        print(f"OK: ライブラリは新鮮 ({len(claims)} 件 + 関数 {len(index.get('functions', {}))} 件, "
              f"上限 {args.max_age_days} 日)")
        return 0

    targets = [c for c, _ in stale] if args.if_stale else list(claims)

    LIBRARY.mkdir(exist_ok=True)
    failures = 0
    for cid in targets:
        claim = claims[cid]
        url = claim["url"]
        try:
            raw = fetch(url)
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            print(f"FAIL: {cid} {url} — {e}")
            failures += 1
            continue
        md = html_to_markdown(raw)
        fname = f"{cid}-{slugify(claim.get('title', cid))}.md"
        fetched_at = now.isoformat(timespec="seconds")
        body = (f"---\nsource_claim_id: {cid}\ntitle: {claim.get('title','')}\n"
                f"url: {url}\nfetched_at: {fetched_at}\n---\n\n{md}\n")
        (LIBRARY / fname).write_text(body, encoding="utf-8")
        index["entries"][cid] = {"file": fname, "url": url, "fetched_at": fetched_at,
                                 "title": claim.get("title", "")}
        print(f"OK: {cid} → library/{fname} ({len(md)} chars)")

    # 関数リファレンス: function-list から関数ページを自動発見して同期
    fn_claim = next((c for c in claims.values() if c["url"].endswith("/function-list")), None)
    if fn_claim:  # 各関数ページの鮮度はループ内で個別に判定する
        index.setdefault("functions", {})
        try:
            raw = fetch(fn_claim["url"])
            lp = LinkExtractor()
            lp.feed(raw)
            slugs = sorted({
                re.sub(r"[#?].*$", "", h).rsplit("/", 1)[-1]
                for h in lp.links if "/data-studio/" in h
            } - {"function-list", "about-calculated-fields", "use-functions-in-calculated-fields", ""})
            fdir = LIBRARY / "functions"
            fdir.mkdir(parents=True, exist_ok=True)
            fetched = skipped = 0
            for slug in slugs:
                ent = index["functions"].get(slug)
                if ent and (fdir / ent["file"]).exists():
                    age = (now - datetime.fromisoformat(ent["fetched_at"])).days
                    if age <= args.max_age_days:
                        skipped += 1
                        continue
                url = f"https://docs.cloud.google.com/data-studio/{slug}"
                try:
                    md = html_to_markdown(fetch(url))
                except (urllib.error.URLError, OSError, TimeoutError):
                    failures += 1
                    continue
                fetched_at = now.isoformat(timespec="seconds")
                (fdir / f"{slug}.md").write_text(
                    f"---\nfunction: {slug}\nurl: {url}\nfetched_at: {fetched_at}\n---\n\n{md}\n",
                    encoding="utf-8")
                index["functions"][slug] = {"file": f"{slug}.md", "url": url, "fetched_at": fetched_at}
                fetched += 1
            print(f"OK: 関数リファレンス {fetched} 件取得 / {skipped} 件は新鮮 → library/functions/")
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            print(f"FAIL: function-list の取得に失敗 — {e}")
            failures += 1

    # index に載っていない孤児ファイルを掃除(タイトル変更などで古い名前が残るため)
    valid = {e["file"] for e in index["entries"].values()} | {"index.json"}
    for f in LIBRARY.glob("*.md"):
        if f.name not in valid:
            f.unlink()
            print(f"CLEAN: 孤児ファイル library/{f.name} を削除")

    index["last_sync"] = now.isoformat(timespec="seconds")
    INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    if failures:
        print(f"\n{failures} 件の取得に失敗。既存キャッシュがあればそれを使い、"
              "なければ該当機能を NEEDS_LIVE_TEST 扱いにすること")
        return 2
    print(f"\nOK: {len(targets)} 件を同期 → {INDEX}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
