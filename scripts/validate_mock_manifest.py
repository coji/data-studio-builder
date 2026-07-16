#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""mock-manifest.json を機能カタログと照合して検証する。

使い方:
  python3 validate_mock_manifest.py <manifest.json> --catalog <catalog.json>

終了コード: 0=合格(警告があっても可) / 1=違反あり / 2=入力エラー
"""
import argparse
import json
import sys
from pathlib import Path

FEASIBILITY = {
    "NATIVE_CONFIRMED", "NATIVE_NEEDS_LIVE_TEST", "EXTERNAL_EXCEPTION",
    "UNSUPPORTED", "BLOCKED_BY_DATA", "BLOCKED_BY_DEFINITION",
}
PROVENANCE = {"verified_real", "anonymized_real", "verification_sample", "placeholder"}
REQUIRED_COMPONENT_FIELDS = [
    "mock_id", "page_id", "component_type", "capability_ids",
    "visual_feasibility", "data_feasibility", "layout",
]
CHART_FIELDS = ["business_question_id", "source_worksheet", "dimensions", "metrics"]
NON_DATA_TYPES = {"text", "image", "rectangle", "button",
                  "date_range_control", "dropdown_control", "fixed_size_list_control",
                  "input_box_control", "slider_control", "checkbox_control",
                  "advanced_filter_control", "preset_filter_control",
                  "data_control", "dimension_control"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--catalog", default=str(Path(__file__).resolve().parent.parent
                                             / "references" / "data-studio-native-capabilities.json"))
    ap.add_argument("--constraints", default=str(Path(__file__).resolve().parent.parent
                                                 / "references" / "chart-constraints.json"))
    ap.add_argument("--pipeline", help="data-pipeline.json を指定すると、各部品の data_node と"
                                       "フィールド実在をパイプラインと照合する")
    args = ap.parse_args()

    try:
        manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
        catalog = json.loads(Path(args.catalog).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: 入力を読めません: {e}")
        return 2
    try:
        constraints = json.loads(Path(args.constraints).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        constraints = {"charts": {}, "controls": {}}

    caps = {c["capability_id"]: c for c in catalog.get("capabilities", [])}
    errors, warnings = [], []

    # grid 指定があれば px 座標に解決してから検証(座標の手書きを不要にする)
    from _layout import resolve_layout
    _, g_errors, g_warnings = resolve_layout(manifest)
    errors += g_errors
    warnings += g_warnings

    # パイプライン照合の準備: 各ノードの出力列を解決(validate_pipeline.py と同じ規則の簡易版)
    node_cols = None
    if args.pipeline:
        try:
            pl = json.loads(Path(args.pipeline).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            print(f"ERROR: pipeline を読めません: {e}")
            return 2
        pnodes = {n["node_id"]: n for n in pl.get("nodes", []) if n.get("node_id")}
        node_cols = {}
        remaining = list(pnodes)
        for _ in range(len(pnodes) + 1):   # 依存順に解決できるまで反復
            for nid in list(remaining):
                n = pnodes[nid]
                deps = n.get("inputs", [])
                if any(d in pnodes and d not in node_cols for d in deps):
                    continue
                union = {k: v for d in deps for k, v in node_cols.get(d, {}).items()}
                cols = n.get("columns")
                if isinstance(cols, list):
                    node_cols[nid] = {c["name"]: c.get("type", "text") for c in cols}
                else:
                    node_cols[nid] = dict(union)
                out = n.get("output_column")
                if isinstance(out, dict) and out.get("name"):
                    node_cols[nid][out["name"]] = out.get("type", "number")
                remaining.remove(nid)
            if not remaining:
                break

    layout_mode = manifest.get("layout_mode")
    if layout_mode not in ("freeform", "responsive"):
        errors.append("layout_mode は freeform か responsive を指定する")
    if layout_mode == "freeform":
        canvas = manifest.get("canvas") or {}
        if not (canvas.get("width") and canvas.get("height")):
            errors.append("freeform では canvas.width / canvas.height が必須")

    pages = {p.get("page_id") for p in manifest.get("pages", [])}
    if not pages:
        errors.append("pages が空")

    seen_ids = set()
    for comp in manifest.get("components", []):
        cid = comp.get("mock_id", "<no mock_id>")
        for f in REQUIRED_COMPONENT_FIELDS:
            if f not in comp:
                errors.append(f"{cid}: 必須フィールド {f} がない")
        if cid in seen_ids:
            errors.append(f"{cid}: mock_id が重複")
        seen_ids.add(cid)

        if comp.get("page_id") not in pages:
            errors.append(f"{cid}: page_id {comp.get('page_id')} が pages に存在しない")

        ctype = comp.get("component_type")
        cap_ids = comp.get("capability_ids", [])
        if not cap_ids:
            errors.append(f"{cid}: capability_ids が空")
        matched = False
        for cap_id in cap_ids:
            cap = caps.get(cap_id)
            if cap is None:
                errors.append(f"{cid}: capability {cap_id} がカタログに存在しない")
                continue
            if cap.get("component_type") == ctype:
                matched = True
            if cap.get("native_or_external") != "native" and \
               comp.get("visual_feasibility") != "EXTERNAL_EXCEPTION":
                errors.append(f"{cid}: 非ネイティブ capability {cap_id} を EXTERNAL_EXCEPTION 以外で使用")
            if cap.get("verification_status") == "NEEDS_LIVE_TEST":
                warnings.append(f"{cid}: capability {cap_id} は NEEDS_LIVE_TEST。"
                                "モックに警告を表示し、最終承認対象へ含めないこと")
            modes = cap.get("supported_layout_modes")
            if modes and layout_mode not in modes:
                errors.append(f"{cid}: capability {cap_id} は layout_mode={layout_mode} に非対応")
        if cap_ids and not matched:
            errors.append(f"{cid}: component_type {ctype} に一致する capability がない")

        for key in ("visual_feasibility", "data_feasibility"):
            v = comp.get(key)
            if v and v not in FEASIBILITY:
                errors.append(f"{cid}: {key}={v} は不正 (許可値: {sorted(FEASIBILITY)})")
            if v == "UNSUPPORTED":
                errors.append(f"{cid}: UNSUPPORTED の部品はモックへ含められない")

        if ctype not in NON_DATA_TYPES:
            # dimensions/metrics はカタログの min が 1 以上の場合のみ必須
            # (スコアカードはディメンション0、timeline は指標0が正しい)
            dim_min, metric_min = 1, 1
            for cap_id in cap_ids:
                cap = caps.get(cap_id) or {}
                dr, mr = cap.get("dimension_requirements"), cap.get("metric_requirements")
                if isinstance(dr, dict) and isinstance(dr.get("min"), int):
                    dim_min = dr["min"]
                if isinstance(mr, dict) and isinstance(mr.get("min"), int):
                    metric_min = mr["min"]
            for f in CHART_FIELDS:
                if f == "metrics" and metric_min == 0:
                    continue
                if f == "dimensions" and dim_min == 0:
                    continue
                if not comp.get(f):
                    errors.append(f"{cid}: データ系部品に {f} がない")
            for m in comp.get("metrics", []):
                if isinstance(m, dict) and not m.get("aggregation"):
                    errors.append(f"{cid}: metric {m.get('field')} に aggregation がない")

        # 細粒度チェック: ディメンション/指標の個数をカタログ要件と照合
        if ctype not in NON_DATA_TYPES:
            ndims = len(comp.get("dimensions", []))
            nmets = len(comp.get("metrics", []))
            for cap_id in cap_ids:
                cap = caps.get(cap_id) or {}
                dr, mr = cap.get("dimension_requirements"), cap.get("metric_requirements")
                if isinstance(dr, dict):
                    lo, hi = dr.get("min"), dr.get("max")
                    if isinstance(lo, int) and ndims < lo:
                        errors.append(f"{cid}: ディメンション {ndims} 個は {cap_id} の下限 {lo} 未満")
                    if isinstance(hi, int) and ndims > hi:
                        errors.append(f"{cid}: ディメンション {ndims} 個は {cap_id} の上限 {hi} 超過")
                if isinstance(mr, dict):
                    lo, hi = mr.get("min"), mr.get("max")
                    if isinstance(lo, int) and nmets < lo:
                        errors.append(f"{cid}: 指標 {nmets} 個は {cap_id} の下限 {lo} 未満")
                    if isinstance(hi, int) and nmets > hi:
                        errors.append(f"{cid}: 指標 {nmets} 個は {cap_id} の上限 {hi} 超過")
            # ブレークダウン指定時は指標1つ(公式リファレンスから抽出した規則)
            cinfo = constraints.get("charts", {}).get(ctype) or {}
            if cinfo.get("breakdown_limits_metrics") and \
               (comp.get("breakdown_dimension") or ndims >= 2) and nmets > 1:
                errors.append(f"{cid}: {ctype} はブレークダウンディメンション指定時、指標は1つに制限される")
            # スタイル設定が公式の Style セクションに対応するか(参考情報として警告)
            style_secs = {s.lower().replace(" ", "_") for s in cinfo.get("style_sections", [])}
            baseline = {s.lower() for s in catalog.get("common", {}).get("style_baseline", [])}
            for key in (comp.get("style") or {}):
                k = key.lower()
                if style_secs and k not in style_secs and k not in baseline and \
                   not any(k in s or s in k for s in style_secs | baseline):
                    warnings.append(f"{cid}: style.{key} は {ctype} の公式スタイル設定"
                                    f"(chart-constraints.json)に見当たらない。Gate 5 で根拠を確認すること")

        # パイプライン照合: data_node の存在とフィールドの実在
        if node_cols is not None and ctype not in NON_DATA_TYPES:
            dn = comp.get("data_node")
            if not dn:
                errors.append(f"{cid}: pipeline 使用時はデータ系部品に data_node が必須")
            elif dn not in node_cols:
                errors.append(f"{cid}: data_node {dn} が pipeline に存在しない")
            else:
                avail = node_cols[dn]
                fields = [d.get("field") if isinstance(d, dict) else d
                          for d in comp.get("dimensions", [])]
                fields += [m.get("field") if isinstance(m, dict) else m
                           for m in comp.get("metrics", [])]
                for f in fields:
                    if f and f not in avail:
                        errors.append(f"{cid}: フィールド『{f}』が {dn} の出力列に存在しない "
                                      f"(存在: {sorted(avail)[:8]}…)")

        sv = comp.get("sample_values")
        if sv is not None:
            prov = sv.get("provenance") if isinstance(sv, dict) else None
            if prov not in PROVENANCE:
                errors.append(f"{cid}: sample_values.provenance は {sorted(PROVENANCE)} のいずれか")

        layout = comp.get("layout") or {}
        if layout_mode == "freeform":
            for k in ("x", "y", "width", "height"):
                if not isinstance(layout.get(k), (int, float)):
                    errors.append(f"{cid}: freeform では layout.{k} (数値) が必須")
        else:
            if not layout.get("section"):
                errors.append(f"{cid}: responsive では layout.section が必須")
            cs, sp = layout.get("col_start"), layout.get("col_span")
            if not (isinstance(cs, int) and isinstance(sp, int) and 1 <= cs <= 12 and 1 <= sp <= 12 and cs + sp <= 13):
                errors.append(f"{cid}: responsive では layout.col_start/col_span を12列グリッド内で指定")

    # 色仕様の検査: series_order 禁止・UNIFY(同一エンティティ=同一色)・色数上限
    ALLOWED_COLOR_MODES = {"single", "dimension_values", "sequential"}
    value_color_map = {}   # エンティティ値 → (色, 最初に使った mock_id)
    for comp in manifest.get("components", []):
        cid = comp.get("mock_id", "?")
        spec = comp.get("color")
        if spec is None:
            # ブレークダウン(複数シリーズ)があるのに色仕様が無い場合は注意喚起
            sv = comp.get("sample_values") or {}
            if isinstance(sv.get("series"), list) and len(sv.get("series", [])) > 1:
                warnings.append(f"{cid}: 複数シリーズがあるのに color 仕様が無い。"
                                "識別が目的なら mode=dimension_values で値→色を固定すること")
            continue
        mode = spec.get("mode")
        if mode == "series_order":
            errors.append(f"{cid}: color.mode=series_order は禁止。フィルタで並びが変わると"
                          "同じエンティティの色が変わり閲覧者の学習を破壊する。"
                          "識別には dimension_values(値→色の固定マップ)を使うこと")
        elif mode is not None and mode not in ALLOWED_COLOR_MODES:
            errors.append(f"{cid}: color.mode={mode} は不正 (許可: {sorted(ALLOWED_COLOR_MODES)})")
        cmap = spec.get("map") or {}
        if len(set(cmap.values())) > 6:
            warnings.append(f"{cid}: カラーマップが6色を超えている。识別可能な上限を超えるため"
                            "『その他』へ畳むかチャートを分けること")
        for value, color in cmap.items():
            prev = value_color_map.get(value)
            if prev and prev[0].lower() != str(color).lower():
                errors.append(f"{cid}: 『{value}』に {color} が割られているが、"
                              f"{prev[1]} では {prev[0]}。同じエンティティは全チャートで"
                              "同じ色にすること(IBCS UNIFY / レポートレベルのカラーマップで統一)")
            else:
                value_color_map.setdefault(value, (str(color), cid))

    # freeform: 部品同士の重なり検出(Data Studio では前面/背面で合法だが、
    # 意図しない重なりはモックを壊すので、装飾系(rectangle/image)以外は警告する)
    if layout_mode == "freeform":
        boxes = []
        for comp in manifest.get("components", []):
            lay = comp.get("layout") or {}
            if all(isinstance(lay.get(k), (int, float)) for k in ("x", "y", "width", "height")) \
               and comp.get("component_type") not in ("rectangle", "image"):
                boxes.append((comp.get("mock_id"), comp.get("page_id"),
                              lay["x"], lay["y"], lay["width"], lay["height"]))
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                if a[1] != b[1]:
                    continue
                ox = min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2])
                oy = min(a[3] + a[5], b[3] + b[5]) - max(a[3], b[3])
                if ox > 0 and oy > 0:
                    warnings.append(f"{a[0]} と {b[0]} が重なっている "
                                    f"(重なり {ox:.0f}x{oy:.0f}px)。意図した前面/背面配置か確認すること")

    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    n = len(manifest.get("components", []))
    if errors:
        print(f"\nFAIL: {n} 部品中 {len(errors)} 件の違反")
        return 1
    print(f"OK: {n} 部品を検証 ({len(warnings)} 件の警告)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
