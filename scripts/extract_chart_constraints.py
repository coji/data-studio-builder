#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""library/ の各チャートリファレンスから細粒度制約を抽出し
references/chart-constraints.json を生成する。

チャートごとに以下を機械抽出する:
- style_sections: 「Style the chart」配下の設定セクション名(=公式に存在するスタイル設定の一覧)
- data_sections: 「Set up the chart data」配下のセクション名
- limits_text: 「Limits of ...」セクションの原文
- dimension_text / metric_text: ディメンション・指標要件の原文(先頭部)
- breakdown_limits_metrics: 「ブレークダウン指定時は指標1つに制限」規則の検出

同期(sync_reference_library.py)後に再実行すれば公式ドキュメントへ追従する。
使い方: uv run scripts/extract_chart_constraints.py
"""
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
LIBRARY = SKILL_DIR / "library"
CATALOG = SKILL_DIR / "references" / "data-studio-native-capabilities.json"
OUT = SKILL_DIR / "references" / "chart-constraints.json"

# source_claim_id → component_type の対応(チャートリファレンスのみ)
CHART_CLAIMS = {
    "SC-10": "table", "SC-11": "pivot_table", "SC-12": "scorecard",
    "SC-13": "time_series", "SC-14": "line", "SC-15": "bar",
    "SC-16": "area", "SC-17": "pie", "SC-18": "geo_map", "SC-19": "geo_map",
    "SC-20": "scatter", "SC-21": "bullet", "SC-22": "gauge",
    "SC-23": "treemap", "SC-24": "sankey", "SC-25": "waterfall",
    "SC-26": "boxplot", "SC-27": "candlestick", "SC-28": "timeline",
    "SC-29": "funnel", "SC-86": "histogram",
}
CONTROL_CLAIMS = {
    "SC-30": "date_range_control", "SC-31": "dropdown_control",
    "SC-32": "input_box_control", "SC-33": "slider_control",
    "SC-34": "checkbox_control", "SC-35": "advanced_filter_control",
    "SC-36": "preset_filter_control", "SC-37": "data_control",
    "SC-38": "dimension_control",
}

BREAKDOWN_RULE = re.compile(
    r"breakdown dimension[^.]*limited to a single metric", re.I)


def section(text, pattern):
    m = re.search(pattern, text, re.S)
    return m.group(1).strip() if m else None


def subsections(body):
    return re.findall(r"^### (.+?) ?$", body, re.M) if body else []


def subsection_texts(body, limit=4000):
    """### セクションごとの本文を {名前: 本文} で返す(#### 小項目も本文に含む)。"""
    if not body:
        return {}
    out = {}
    parts = re.split(r"^### (.+?) ?$", body, flags=re.M)
    # parts = [先頭, name1, body1, name2, body2, ...]
    for i in range(1, len(parts) - 1, 2):
        name, text = parts[i].strip(), parts[i + 1]
        text = re.sub(r"\n{2,}", "\n", text).strip()
        out[name] = text[:limit]
    return out


def clean(s, limit=800):
    if not s:
        return None
    s = " ".join(s.split())
    return s[:limit]


def main():
    index = json.loads((LIBRARY / "index.json").read_text(encoding="utf-8"))["entries"]
    out = {"generated_from": "library cache (sync_reference_library.py)",
           "charts": {}, "controls": {}}

    for cid, ctype in CHART_CLAIMS.items():
        ent = index.get(cid)
        if not ent:
            continue
        text = (LIBRARY / ent["file"]).read_text(encoding="utf-8")
        style_body = section(text, r"## Style the chart ?\n(.*?)(?=\n## |\Z)")
        data_body = section(text, r"## Set up the chart data ?\n(.*?)(?=\n## Style|\Z)")
        rec = out["charts"].setdefault(ctype, {
            "source_claim_ids": [], "style_sections": [], "data_sections": [],
            "limits_text": None, "dimension_text": None, "metric_text": None,
            "breakdown_limits_metrics": False,
        })
        rec["source_claim_ids"].append(cid)
        rec["style_sections"] = sorted(set(rec["style_sections"]) | set(subsections(style_body)))
        rec["data_sections"] = sorted(set(rec["data_sections"]) | set(subsections(data_body)))
        # 各セクションの本文(=設定項目ごとの説明・選択肢・適用条件)
        rec.setdefault("style_options", {}).update(subsection_texts(style_body))
        rec.setdefault("data_options", {}).update(subsection_texts(data_body))
        rec["limits_text"] = rec["limits_text"] or clean(
            section(text, r"## Limits of [^\n]*\n(.*?)(?=\n## )"))
        rec["dimension_text"] = rec["dimension_text"] or clean(
            section(text, r"### Dimension ?\n(.*?)(?=\n#### |\n### )"), 400)
        rec["metric_text"] = rec["metric_text"] or clean(
            section(text, r"### Metric ?\n(.*?)(?=\n#### |\n### )"), 400)
        if BREAKDOWN_RULE.search(text):
            rec["breakdown_limits_metrics"] = True

    for cid, ctype in CONTROL_CLAIMS.items():
        ent = index.get(cid)
        if not ent:
            continue
        text = (LIBRARY / ent["file"]).read_text(encoding="utf-8")
        heads = re.findall(r"^## (.+?) ?$", text, re.M)
        # コントロールはページ全体が短いので本文をセクション単位で保持
        parts = re.split(r"^## (.+?) ?$", text, flags=re.M)
        sections = {}
        for i in range(1, len(parts) - 1, 2):
            body = re.sub(r"\n{2,}", "\n", parts[i + 1]).strip()
            sections[parts[i].strip()] = body[:4000]
        out["controls"][ctype] = {"source_claim_ids": [cid], "sections": heads,
                                  "section_texts": sections}

    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    n = len(out["charts"])
    print(f"OK: {n} チャート / {len(out['controls'])} コントロールの制約を抽出 → {OUT}")
    missing = [c for c in out["charts"].values() if not c["style_sections"]]
    if missing:
        print(f"WARNING: style_sections が空のチャートが {len(missing)} 件")
    return 0


if __name__ == "__main__":
    sys.exit(main())
