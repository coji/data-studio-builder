#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""生成済みHTMLモックと mock-manifest.json の一致を検証する。

使い方:
  python3 check_html_manifest_parity.py <index.html> <manifest.json> --catalog <catalog.json>

終了コード: 0=合格 / 1=違反あり / 2=入力エラー
"""
import argparse
import json
import re
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("manifest")
    ap.add_argument("--catalog", default=str(Path(__file__).resolve().parent.parent
                                             / "references" / "data-studio-native-capabilities.json"))
    args = ap.parse_args()
    try:
        doc = Path(args.html).read_text(encoding="utf-8")
        manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
        catalog = json.loads(Path(args.catalog).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: 入力を読めません: {e}")
        return 2

    caps = {c["capability_id"]: c for c in catalog.get("capabilities", [])}
    errors, warnings = [], []

    # HTML内の部品を抽出
    html_comps = {}
    for m in re.finditer(r'data-mock-id="([^"]*)"[^>]*data-ds-component="([^"]*)"'
                         r'[^>]*data-capability-id="([^"]*)"[^>]*data-feasibility="([^"]*)"', doc):
        html_comps[m.group(1)] = {
            "component_type": m.group(2),
            "capability_ids": [c for c in m.group(3).split(",") if c],
            "feasibility": m.group(4),
        }

    man_comps = {c["mock_id"]: c for c in manifest.get("components", [])}

    for mid in html_comps.keys() - man_comps.keys():
        errors.append(f"HTMLの部品 {mid} が manifest に存在しない")
    for mid in man_comps.keys() - html_comps.keys():
        errors.append(f"manifest の部品 {mid} が HTML に存在しない")

    for mid in html_comps.keys() & man_comps.keys():
        h, m = html_comps[mid], man_comps[mid]
        if h["component_type"] != m.get("component_type"):
            errors.append(f"{mid}: component_type 不一致 (html={h['component_type']}, manifest={m.get('component_type')})")
        if h["feasibility"] == "UNSUPPORTED":
            errors.append(f"{mid}: UNSUPPORTED の部品がHTMLに存在する")
        if h["feasibility"] == "NATIVE_NEEDS_LIVE_TEST":
            warnings.append(f"{mid}: 要実機確認。最終承認対象へ含めないこと")
        for cap_id in h["capability_ids"]:
            cap = caps.get(cap_id)
            if cap is None:
                errors.append(f"{mid}: capability {cap_id} がカタログに存在しない")
            elif cap.get("native_or_external") != "native" and h["feasibility"] != "EXTERNAL_EXCEPTION":
                errors.append(f"{mid}: 非ネイティブ capability {cap_id} を未申告で使用")
        if not h["capability_ids"]:
            errors.append(f"{mid}: capability_id が空")

    # 外部リソースの検出
    declared = set(manifest.get("declared_external_assets", []))
    for m in re.finditer(r'(?:src|href)="(https?://[^"]+)"', doc):
        if m.group(1) not in declared:
            errors.append(f"未申告の外部リソース: {m.group(1)}")
    if re.search(r"<script", doc, re.IGNORECASE):
        errors.append("モックHTMLに <script> は使用できない（静的モックのみ）")
    if "@import" in doc:
        errors.append("外部CSSの @import は使用できない")

    # 禁止表現の簡易検出
    for pat, msg in [
        (r"@keyframes|animation\s*:", "CSSアニメーションは禁止"),
        (r":hover\s*\{[^}]*transform", "ホバー時の変形は禁止"),
        (r"position\s*:\s*fixed", "固定サイドバー等の position:fixed は禁止"),
        (r"@media", "HTML独自のブレークポイントは禁止"),
    ]:
        if re.search(pat, doc):
            errors.append(msg)

    # 機密キーワードの簡易チェック（明細埋め込みの検出補助）
    for kw in manifest.get("sensitive_keywords", []):
        if kw and kw in doc:
            errors.append(f"機密キーワード『{kw}』がHTMLに含まれている")

    # レイアウトモード整合
    mode = re.search(r'data-layout-mode="([^"]*)"', doc)
    if mode and mode.group(1) != manifest.get("layout_mode"):
        errors.append(f"layout_mode 不一致 (html={mode.group(1)}, manifest={manifest.get('layout_mode')})")

    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        print(f"\nFAIL: {len(errors)} 件の違反。モックを承認可能状態にしないこと")
        return 1
    approvable = "（承認可能）" if not warnings else "（警告あり: 最終承認は不可）"
    print(f"OK: HTML {len(html_comps)} 部品 = manifest {len(man_comps)} 部品 {approvable}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
