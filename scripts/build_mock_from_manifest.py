#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""mock-manifest.json から制約付きHTMLモックを生成する。

使い方:
  python3 build_mock_from_manifest.py <manifest.json> -o <index.html>

manifest に存在しない部品は一切描画しない。各部品には
data-mock-id / data-ds-component / data-capability-id / data-feasibility が付く。
"""
import argparse
import html
import json
import sys
from pathlib import Path

# コントロール類はラベルをピル内に表示し(実物と同じ)、タイトル行も由来バッジも描かない
NO_TITLE_TYPES_BADGE = {"text", "rectangle", "image", "button",
                        "date_range_control", "dropdown_control", "fixed_size_list_control",
                        "input_box_control", "slider_control", "checkbox_control",
                        "advanced_filter_control", "preset_filter_control",
                        "data_control", "dimension_control"}

PROV_LABEL = {
    "verified_real": "実データ検証済み",
    "anonymized_real": "匿名化実データ",
    "verification_sample": "検証用サンプル",
    "placeholder": "表示イメージ用の仮値",
}

CSS = """
:root { --border:#d1d9e0; --grid:#eef0f2; --text:#1f2328; --sub:#59636e; --accent:#3d6fb4; --pos:#1a7f37; --neg:#c5221f; }
* { box-sizing:border-box; margin:0; }
body { font-family:Roboto,'Helvetica Neue',Arial,'Hiragino Kaku Gothic ProN',Meiryo,sans-serif;
       background:#f6f8fa; color:var(--text); padding:16px;
       font-feature-settings:'tnum'; }
.ds-banner { background:#fef7e0; border:1px solid #f9ab00; border-radius:6px;
             padding:10px 14px; margin-bottom:12px; font-size:13px; }
.ds-page { background:#fff; border:1px solid var(--border); border-radius:8px;
           margin:0 auto 24px; position:relative;
           box-shadow:0 1px 1px rgba(9,30,66,.06), 0 0 1px rgba(9,30,66,.10); }
.ds-page-title { font-size:12px; color:var(--sub); padding:6px 12px;
                 border-bottom:1px solid var(--border); background:#fafafa;
                 border-radius:8px 8px 0 0; }
.ds-comp { background:#fff; border:none; padding:8px 10px; overflow:hidden; }
.ds-comp.ds-inline { display:flex; align-items:center; gap:8px; }
.ds-comp.ds-inline .ds-control { flex:1 1 auto; min-width:0; }
.ds-comp h3 { font-size:12px; font-weight:500; color:var(--sub); margin-bottom:8px;
              text-transform:none; letter-spacing:.2px; }
.ds-kpi { font-size:32px; font-weight:600; font-variant-numeric:tabular-nums;
          letter-spacing:-.5px; line-height:1.15; }
.ds-kpi-cmp { font-size:11px; color:var(--pos); margin-top:2px; }
.ds-badge { display:inline-block; font-size:9px; color:#9aa0a6;
            border:none; background:#f1f3f4; border-radius:8px;
            padding:1px 7px; margin-top:6px; }
.ds-warn { background:#fce8e6; color:var(--neg); }
.ds-grid { display:grid; grid-template-columns:repeat(12,1fr); gap:16px; padding:16px; }
.ds-section-label { grid-column:1/-1; font-size:10px; color:var(--sub);
                    text-transform:uppercase; letter-spacing:.8px; margin-top:4px; }
table.ds-table { border-collapse:collapse; width:100%; font-size:11px;
                 font-variant-numeric:tabular-nums; }
table.ds-table th { text-align:left; color:var(--sub); font-weight:500;
                    border-bottom:1px solid #dadce0; padding:5px 8px; }
table.ds-table th.num, table.ds-table td.num { text-align:right; }
table.ds-table td { border-bottom:1px solid var(--grid); padding:6px 8px; }
.ds-control { display:flex; align-items:center; gap:6px; font-size:12px; height:100%;
              white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
              border:1px solid #dadce0; border-radius:16px; padding:5px 12px;
              background:#fff; color:var(--sub); }
svg text { font-family:inherit; }
"""

# カテゴリカル固定パレット(最大6色 + 脇役グレー)。順番は固定、循環させない。
# 7個目以降のエンティティは「その他」としてグレーに畳む(dataviz 規範)
CATEGORICAL_PALETTE = ["#3d6fb4", "#d9822b", "#2f9e8f", "#8e6cb8", "#c05b5b", "#7f8a4a"]
MUTED_GRAY = "#c4ccd4"


def resolve_series_color(comp, name, idx):
    """component.color 仕様に基づき、シリーズ/エンティティ名 → 色を解決する。

    color: { "mode": "single" | "dimension_values" | "sequential",
             "map": {"東京DC": "#3d6fb4", ...},   # dimension_values の固定割当
             "focus": "SKU-002" }                  # 指定時: focus のみアクセント、他はグレー
    """
    spec = comp.get("color") or {}
    mode = spec.get("mode", "single")
    if spec.get("focus"):
        return CATEGORICAL_PALETTE[0] if name == spec["focus"] else MUTED_GRAY
    if mode == "dimension_values":
        m = spec.get("map") or {}
        if name in m:
            return m[name]
        return CATEGORICAL_PALETTE[idx] if idx < len(CATEGORICAL_PALETTE) else MUTED_GRAY
    return CATEGORICAL_PALETTE[0]


BAR_SERIES = [78, 62, 88, 45, 70, 55, 92, 60]
LINE_SERIES = [30, 42, 38, 55, 50, 66, 72, 68, 80, 84, 78, 90]


def esc(s):
    return html.escape(str(s), quote=True)


def norm_series(sv, fallback):
    """sample_values から実データ系列を取り出す。無ければ fallback(ダミー)を返す。

    受け付ける形:
      {"values": [1,2,3]}
      {"categories": ["a","b"], "values": [1,2]}
      {"points": [["4月", 10], ["5月", 20]]}
    戻り値: (labels or None, 0-100 に正規化した値, 元の値, is_real)
    """
    labels, raw = None, None
    if isinstance(sv, dict):
        if isinstance(sv.get("points"), list) and sv["points"]:
            labels = [str(p[0]) for p in sv["points"]]
            raw = [float(p[1]) for p in sv["points"]]
        elif isinstance(sv.get("values"), list) and sv["values"] and \
                all(isinstance(v, (int, float)) for v in sv["values"]):
            raw = [float(v) for v in sv["values"]]
            cats = sv.get("categories")
            if isinstance(cats, list) and len(cats) == len(raw):
                labels = [str(c) for c in cats]
    if raw is None:
        return None, list(fallback), None, False
    top = max(raw) or 1
    return labels, [v / top * 100 for v in raw], raw, True


def tick_indices(n, w):
    """幅 w px に収まる軸ラベルの添字を返す。最大 w/90 個、先頭と末尾は必ず含める。
    回転はさせない(Datawrapper 規範: 回転ラベルは読みにくく省スペース効果も薄い)。"""
    if n <= 0:
        return []
    max_ticks = max(3, int(w / 90))
    if n <= max_ticks:
        return list(range(n))
    step = (n - 1) / (max_ticks - 1)
    idx = sorted({round(i * step) for i in range(max_ticks)})
    return [i for i in idx if 0 <= i < n]


def fmt_num(v):
    if v == int(v):
        v = int(v)
    return f"{v:,}"


def svg_line(w=280, h=120, sv=None, comp=None):
    comp = comp or {}
    multi = isinstance(sv, dict) and isinstance(sv.get("series"), list) and sv["series"]
    if not multi:
        labels, series, raw, real = norm_series(sv, LINE_SERIES)
        series_list = [{"name": None, "vals": series, "labels": labels}]
        gmax = 100
    else:
        # series: [{"name": "東京DC", "points": [["W14", 3], ...]}, ...]
        gmax = max((float(pt[1]) for s in sv["series"] for pt in s.get("points", [])), default=1) or 1
        series_list = []
        for s in sv["series"]:
            pts = s.get("points", [])
            series_list.append({"name": s.get("name"),
                                "vals": [float(p[1]) / gmax * 100 for p in pts],
                                "labels": [str(p[0]) for p in pts]})
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}">',
           f'<line x1="10" y1="{h-12}" x2="{w-10}" y2="{h-12}" stroke="#eef0f2"/>']
    label_pad = 60 if multi else 0
    # combo 対応: series の "type": "bar" は棒、"line"(既定) は折れ線で描く
    bar_series = [s for s in (sv.get("series") or []) if s.get("type") == "bar"] if multi else []
    if bar_series:
        n = len(bar_series[0].get("points", []))
        slot = (w - 20 - label_pad) / max(1, n)
        for bi, s in enumerate(bar_series):
            color = resolve_series_color(comp, s.get("name"), bi)
            raw = [float(pt[1]) for pt in s.get("points", [])]
            top = max((float(pt[1]) for pt in s.get("points", [])), default=1) or 1
            for i, pt in enumerate(s.get("points", [])):
                v = float(pt[1]) / top * 100
                bh_ = v * (h - 40) / 100
                bw = max(2, slot * 0.6)
                x = 10 + i * slot + (slot - bw) / 2
                out.append(f'<rect x="{x:.0f}" y="{h - 14 - bh_:.0f}" width="{bw:.0f}" '
                           f'height="{max(1, bh_):.0f}" fill="{color}"/>')
                out.append(f'<text x="{x + bw/2:.0f}" y="{h - 17 - bh_:.0f}" text-anchor="middle" '
                           f'font-size="8" fill="#59636e">{fmt_num(raw[i])}</text>')
            last_y = h - 14 - (float(s["points"][-1][1]) / top * 100) * (h - 40) / 100
            out.append(f'<text x="{w - 6 - label_pad + 4}" y="{last_y + 3:.0f}" font-size="9" '
                       f'fill="{color}">{html.escape(str(s.get("name", ""))[:10])}</text>')
    for si, s in enumerate(series_list):
        src = (sv.get("series") or [{}])[si] if multi else {}
        if src.get("type") == "bar":
            continue  # 棒として描画済み
        vals = s["vals"] if len(s["vals"]) >= 2 else s["vals"] * 2
        color = resolve_series_color(comp, s["name"], si) if s["name"] else "#3d6fb4"
        pts = " ".join(f"{10 + i * (w - 20 - label_pad) / (len(vals) - 1):.0f},"
                       f"{h - 14 - v * (h - 34) / 100:.0f}" for i, v in enumerate(vals))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"/>')
        if s["name"]:  # 凡例ではなく線の終端に直接ラベル
            last_y = h - 14 - vals[-1] * (h - 34) / 100
            out.append(f'<text x="{w - 6 - label_pad + 4}" y="{last_y + 3:.0f}" font-size="9" '
                       f'fill="{color}">{html.escape(str(s["name"])[:10])}</text>')
    labels = series_list[0].get("labels")
    if labels:
        n = len(labels)
        show = set(tick_indices(n, w - label_pad))
        out.append("".join(
            f'<text x="{10 + i * (w - 20 - label_pad) / max(1, n - 1):.0f}" y="{h-1}" '
            f'text-anchor="middle" font-size="10" fill="#6e7781">{html.escape(l)}</text>'
            for i, l in enumerate(labels) if i in show))
    out.append("</svg>")
    return "".join(out)


def svg_area(w=280, h=120):
    pts = " ".join(f"{10 + i * (w - 20) / (len(LINE_SERIES) - 1):.0f},{h - 10 - v * (h - 30) / 100:.0f}"
                   for i, v in enumerate(LINE_SERIES))
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}">'
            f'<polygon points="10,{h-10} {pts} {w-10},{h-10}" fill="#3d6fb4" opacity="0.25"/>'
            f'<polyline points="{pts}" fill="none" stroke="#3d6fb4" stroke-width="2"/></svg>')


def svg_bar(w=280, h=120, horizontal=False, sv=None, comp=None):
    labels, series, raw, real = norm_series(sv, BAR_SERIES)
    n = len(series)
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}">']
    if horizontal:
        label_w = 78 if labels else 8
        rh = (h - 8) / n
        for i, v in enumerate(series):
            bw = max(1, v * (w - label_w - 50) / 100)
            y = 4 + i * rh
            bar_color = resolve_series_color(comp or {}, labels[i] if labels else None, i) \
                if (comp or {}).get("color", {}).get("mode") == "dimension_values" \
                   or (comp or {}).get("color", {}).get("focus") else "#3d6fb4"
            out.append(f'<rect x="{label_w}" y="{y:.0f}" width="{bw:.0f}" '
                       f'height="{max(2, rh - 5):.0f}" fill="{bar_color}"/>')
            if labels:
                out.append(f'<text x="{label_w-4}" y="{y + rh/2 + 2:.0f}" text-anchor="end" '
                           f'font-size="9" fill="#5f6368">{html.escape(labels[i][:12])}</text>')
            if raw:
                out.append(f'<text x="{label_w + bw + 4:.0f}" y="{y + rh/2 + 2:.0f}" '
                           f'font-size="9" fill="#202124">{fmt_num(raw[i])}</text>')
    else:
        for i, v in enumerate(series):
            bw = (w - 20) / n - 6
            x = 10 + i * ((w - 20) / n)
            bh_ = v * (h - 34) / 100
            out.append(f'<rect x="{x:.0f}" y="{h - 14 - bh_:.0f}" width="{bw:.0f}" '
                       f'height="{max(1, bh_):.0f}" fill="#3d6fb4"/>')
            if raw:
                out.append(f'<text x="{x + bw/2:.0f}" y="{h - 17 - bh_:.0f}" text-anchor="middle" '
                           f'font-size="8" fill="#202124">{fmt_num(raw[i])}</text>')
            if labels:
                out.append(f'<text x="{x + bw/2:.0f}" y="{h-3}" text-anchor="middle" '
                           f'font-size="8" fill="#6e7781">{html.escape(labels[i][:8])}</text>')
        out.append(f'<line x1="4" y1="{h-14}" x2="{w-4}" y2="{h-14}" stroke="#eef0f2"/>')
    out.append("</svg>")
    return "".join(out)


def svg_pie(w=140, h=120, donut=False):
    hole = '<circle cx="70" cy="60" r="24" fill="#fff"/>' if donut else ""
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}">'
            '<circle cx="70" cy="60" r="48" fill="#3d6fb4"/>'
            '<path d="M70 60 L70 12 A48 48 0 0 1 116 72 Z" fill="#7ba3d6"/>'
            '<path d="M70 60 L116 72 A48 48 0 0 1 88 104 Z" fill="#c3d5ec"/>'
            f'{hole}</svg>')


def svg_gauge(w=200, h=110):
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}">'
            '<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#eef0f2" stroke-width="16"/>'
            '<path d="M20 100 A80 80 0 0 1 130 26" fill="none" stroke="#3d6fb4" stroke-width="16"/>'
            '<text x="100" y="95" text-anchor="middle" font-size="20">68%</text></svg>')


def svg_scatter(w=280, h=120):
    rel = [(0.07, 0.75), (0.18, 0.58), (0.27, 0.67), (0.36, 0.46), (0.46, 0.5),
           (0.57, 0.33), (0.71, 0.38), (0.86, 0.21)]
    dots = "".join(f'<circle cx="{x*w:.0f}" cy="{y*h:.0f}" r="4" fill="#3d6fb4" opacity="0.8"/>' for x, y in rel)
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}">'
            f'<line x1="10" y1="{h-10}" x2="{w-10}" y2="{h-10}" stroke="#d8dde3"/>'
            f'<line x1="10" y1="10" x2="10" y2="{h-10}" stroke="#d8dde3"/>{dots}</svg>')


def svg_geo(w=280, h=120):
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}">'
            f'<rect x="10" y="10" width="{w-20}" height="{h-20}" fill="#e8f0fe" rx="4"/>'
            f'<circle cx="{w*0.32:.0f}" cy="{h*0.42:.0f}" r="{h*0.12:.0f}" fill="#3d6fb4" opacity="0.7"/>'
            f'<circle cx="{w*0.61:.0f}" cy="{h*0.62:.0f}" r="{h*0.08:.0f}" fill="#3d6fb4" opacity="0.7"/>'
            f'<circle cx="{w*0.79:.0f}" cy="{h*0.33:.0f}" r="{h*0.05:.0f}" fill="#3d6fb4" opacity="0.7"/>'
            f'<text x="{w/2:.0f}" y="{h-4}" text-anchor="middle" font-size="10" fill="#5f6368">地図(近似表示)</text></svg>')


def svg_treemap(w=280, h=120):
    rects = [(0, 0, w*0.54, h, "#3d6fb4"), (w*0.54, 0, w*0.28, h*0.58, "#6f95c8"),
             (w*0.82, 0, w*0.18, h*0.58, "#a5bedd"), (w*0.54, h*0.58, w*0.46, h*0.42, "#cddcee")]
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}">'
            + "".join(f'<rect x="{x:.0f}" y="{y:.0f}" width="{ww:.0f}" height="{hh:.0f}" fill="{c}" stroke="#fff"/>'
                      for x, y, ww, hh, c in rects) + "</svg>")


def render_table(comp):
    # 表示名(label)があればフィールド名より優先する
    # (Data Studio のフィールド編集ポップオーバー「表示名」に対応)
    def head_of(x):
        if isinstance(x, dict):
            return x.get("label") or x.get("field", "")
        return x
    dims = [head_of(d) for d in comp.get("dimensions", [])]
    mets = [head_of(m) for m in comp.get("metrics", [])]
    heads = dims + mets
    sv = comp.get("sample_values") or {}
    rows = sv.get("rows") or [["…"] * len(heads)] * 3
    heat = comp.get("style", {}).get("heatmap_columns") or {}

    def hex_rgba(hx, alpha):
        hx = hx.lstrip("#")
        r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
        return f"rgba({r},{g},{b},{alpha:.2f})"

    def is_num(v):
        s = str(v).replace(",", "").replace("%", "").replace("¥", "").replace("-", "", 1)
        return s.replace(".", "", 1).isdigit()
    num_cols = {i for i in range(len(heads))
                if rows and all(is_num(r[i]) or r[i] in ("…", "") for r in rows[:8] if i < len(r))}
    # 列ごとの最大値(ヒートマップの正規化用)
    col_max = {}
    for i, hname in enumerate(heads):
        if hname in heat:
            vals = []
            for r in rows[:8]:
                if i < len(r) and is_num(r[i]):
                    vals.append(float(str(r[i]).replace(",", "").replace("%", "").replace("¥", "")))
            col_max[i] = max(vals) if vals else 1

    def cell(i, c):
        cls = "num" if i in num_cols else ""
        style = ""
        hname = heads[i] if i < len(heads) else None
        if hname in heat and is_num(c) and col_max.get(i):
            v = float(str(c).replace(",", "").replace("%", "").replace("¥", ""))
            alpha = 0.08 + 0.72 * min(1.0, v / col_max[i]) if col_max[i] else 0
            style = f' style="background:{hex_rgba(heat[hname], alpha)}"'
        return f'<td class="{cls}"{style}>{esc(c)}</td>'

    th = "".join(f'<th class="{"num" if i in num_cols else ""}">{esc(x)}</th>' for i, x in enumerate(heads))
    trs = "".join("<tr>" + "".join(cell(i, c) for i, c in enumerate(r)) + "</tr>" for r in rows[:8])
    return f'<table class="ds-table"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'


def render_body(comp, cw=280, ch=120):
    t = comp.get("component_type")
    sv = comp.get("sample_values") or {}
    if t == "scorecard":
        val = esc(sv.get("value", "—"))
        cmp_ = sv.get("comparison")
        cmp_html = f'<div class="ds-kpi-cmp">{esc(cmp_)}</div>' if cmp_ else ""
        return f'<div class="ds-kpi">{val}</div>{cmp_html}'
    if t in ("table", "pivot_table"):
        return render_table(comp)
    if t in ("time_series", "line"):
        return svg_line(w=cw, h=ch, sv=sv, comp=comp)
    if t == "area":
        return svg_area(w=cw, h=ch)
    if t == "bar":
        horiz = "horizontal" in str(comp.get("component_variant", "")) or \
                (isinstance(sv, dict) and sv.get("categories") and len(sv.get("categories", [])) > 0)
        return svg_bar(w=cw, h=ch, horizontal=horiz, sv=sv, comp=comp)
    if t == "pie":
        return svg_pie(donut="donut" in str(comp.get("component_variant", "")))
    if t in ("gauge", "bullet"):
        return svg_gauge(w=min(cw, 260), h=min(ch, 130))
    if t in ("scatter",):
        return svg_scatter(w=cw, h=ch)
    if t == "geo_map":
        return svg_geo(w=cw, h=ch)
    if t == "treemap":
        return svg_treemap(w=cw, h=ch)
    if t == "date_range_control":
        label = (comp.get("title") + ": ") if comp.get("title") else ""
        return f'<div class="ds-control">📅 {esc(label)}{esc(sv.get("value", "過去30日間"))} ▾</div>' 
    if t in ("dropdown_control", "fixed_size_list_control", "advanced_filter_control"):
        label = esc(comp.get("title") or (comp.get("dimensions") or ["選択"])[0])
        return f'<div class="ds-control">{label} ▾</div>'
    if t == "input_box_control":
        return '<div class="ds-control">🔍 ' + esc(comp.get("title", "入力")) + "</div>"
    if t == "slider_control":
        return ('<div class="ds-control"><svg viewBox="0 0 120 12" width="120" height="12">'
                '<line x1="4" y1="6" x2="116" y2="6" stroke="#d8dde3" stroke-width="3"/>'
                '<line x1="30" y1="6" x2="90" y2="6" stroke="#3d6fb4" stroke-width="3"/>'
                '<circle cx="30" cy="6" r="5" fill="#3d6fb4"/><circle cx="90" cy="6" r="5" fill="#3d6fb4"/>'
                "</svg></div>")
    if t == "checkbox_control":
        return '<div class="ds-control">☑ ' + esc(comp.get("title", "条件")) + "</div>"
    if t == "button":
        return f'<div class="ds-control" style="justify-content:center;color:#fff;background:#3d6fb4">{esc(comp.get("title","ボタン"))}</div>'
    if t == "text":
        return f'<div style="font-size:13px">{esc(sv.get("value", comp.get("title", "")))}</div>'
    if t == "image":
        return ('<svg viewBox="0 0 120 60" width="100%" height="60">'
                '<rect width="120" height="60" fill="#e8eaed"/>'
                '<text x="60" y="34" text-anchor="middle" font-size="10" fill="#5f6368">image</text></svg>')
    if t == "rectangle":
        return ""
    return f'<div style="font-size:11px;color:#5f6368">[{esc(t)}]</div>'


def render_component(comp, layout_mode, canvas):
    layout = comp.get("layout") or {}
    if layout_mode == "freeform":
        # Data Studio のキャンバス座標をそのまま px で再現する(縮尺変換すると縦横比が崩れる)
        style = (f"position:absolute;left:{layout['x']}px;top:{layout['y']}px;"
                 f"width:{layout['width']}px;height:{layout['height']}px;")
    else:
        style = f"grid-column:{layout.get('col_start',1)} / span {layout.get('col_span',12)};"

    feas = comp.get("visual_feasibility", "")
    needs_test = feas == "NATIVE_NEEDS_LIVE_TEST" or any(
        "NEEDS_LIVE_TEST" in n for n in comp.get("verification_notes", []) if isinstance(n, str))
    prov = (comp.get("sample_values") or {}).get("provenance")
    _, _, _raw, _real = norm_series(comp.get("sample_values"), [])
    if comp.get("component_type") in ("bar", "time_series", "line", "area") and not _real:
        prov = prov or "placeholder"
    badges = ""
    is_control_like = comp.get("component_type") in NO_TITLE_TYPES_BADGE
    # 実データ検証済みはデフォルト扱いでバッジを出さない。
    # コントロール/コンテンツ類の表示値はデータの主張ではないため由来バッジ自体を描かない
    if prov and prov != "verified_real" and not is_control_like:
        badges += f'<span class="ds-badge">{esc(PROV_LABEL.get(prov, prov))}</span> '
    if needs_test:
        badges += '<span class="ds-badge ds-warn">要実機確認 — 承認対象外</span>'

    title = comp.get("title") or comp.get("mock_id")
    title_html = f"<h3>{esc(title)}</h3>" if comp.get("component_type") not in NO_TITLE_TYPES_BADGE else ""
    comp_class = "ds-comp ds-inline" if is_control_like else "ds-comp"
    # チャートSVGの実描画サイズ: カード内寸(パディングとタイトル行を差し引く)
    lay = comp.get("layout") or {}
    cw = max(120, int(lay.get("width", 300)) - 20)
    ch = max(60, int(lay.get("height", 140)) - (34 if title_html else 16) - (18 if badges else 0))
    return (f'<div class="{comp_class}" style="{style}" '
            f'data-mock-id="{esc(comp["mock_id"])}" '
            f'data-ds-component="{esc(comp["component_type"])}" '
            f'data-capability-id="{esc(",".join(comp.get("capability_ids", [])))}" '
            f'data-feasibility="{esc(feas)}">'
            f"{title_html}{render_body(comp, cw, ch)}{badges}</div>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("-o", "--output", required=True)
    args = ap.parse_args()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))

    from _layout import resolve_layout
    _, g_errors, _ = resolve_layout(manifest)
    if g_errors:
        for e in g_errors:
            print(f"ERROR: {e}")
        return 1

    layout_mode = manifest["layout_mode"]

    # テーマ適用 (as-built 再現や利用者ブランド用)。manifest.theme:
    # { "accent": "#4db6c1", "background": "#fff", "page_background": "#f6f8fa",
    #   "text": "#1f2328", "sub": "#59636e", "font_family": "Roboto, sans-serif" }
    theme = manifest.get("theme") or {}
    canvas = manifest.get("canvas") or {"width": 1200, "height": 900}
    comps = manifest.get("components", [])

    warn = any(c.get("visual_feasibility") == "NATIVE_NEEDS_LIVE_TEST" for c in comps)
    banner = ('<div class="ds-banner">⚠ このモックには実機確認が必要な部品が含まれます。'
              "最終承認はできません。</div>" if warn else "")
    note = ('<div class="ds-banner" style="background:#e8f0fe;border-color:#3d6fb4">'
            "これは Data Studio ネイティブ部品だけで構成した設計モックです。"
            "実際の Data Studio レポートの見た目・動作とは細部が異なります。"
            "モック承認は情報設計への承認であり、実動作の保証ではありません。</div>")

    pages_html = []
    for page in manifest.get("pages", []):
        pid = page["page_id"]
        pcomps = [c for c in comps if c.get("page_id") == pid]
        inner = ""
        if layout_mode == "freeform":
            body = "".join(render_component(c, layout_mode, canvas) for c in pcomps)
            # キャンバスは固定 px。狭い画面では横スクロール(縮小して重ねるより正確さを優先)
            inner = (f'<div style="overflow-x:auto"><div style="position:relative;'
                     f'width:{canvas["width"]}px;height:{canvas["height"]}px;'
                     f'margin:0 auto">{body}</div></div>')
        else:
            sections = []
            seen = []
            for c in pcomps:
                s = (c.get("layout") or {}).get("section", "main")
                if s not in seen:
                    seen.append(s)
            cells = []
            for s in seen:
                cells.append(f'<div class="ds-section-label">{esc(s)}</div>')
                cells += [render_component(c, layout_mode, canvas)
                          for c in pcomps if (c.get("layout") or {}).get("section", "main") == s]
            inner = f'<div class="ds-grid">{"".join(cells)}</div>'
        pages_html.append(
            f'<div class="ds-page" style="max-width:{canvas["width"] + 2}px" data-page-id="{esc(pid)}">'
            f'<div class="ds-page-title">ページ: {esc(page.get("title", pid))}'
            f'（切替は Data Studio のページナビゲーションで実装）</div>{inner}</div>')

    css = CSS
    if theme.get("text"):
        css = css.replace("--text:#1f2328", f"--text:{theme['text']}")
    if theme.get("sub"):
        css = css.replace("--sub:#59636e", f"--sub:{theme['sub']}")
    if theme.get("page_background"):
        css = css.replace("background:#f6f8fa;", f"background:{theme['page_background']};")
    if theme.get("font_family"):
        css = css.replace("font-family:Roboto,'Helvetica Neue',Arial",
                          f"font-family:{theme['font_family']},Roboto,Arial")

    doc = (f"<!doctype html><html lang=\"ja\"><head><meta charset=\"utf-8\">"
           f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
           f"<title>{esc(manifest.get('task_slug', 'mock'))} — Data Studio mock</title>"
           f"<style>{css}</style></head><body "
           f'data-layout-mode="{esc(layout_mode)}" data-manifest-version="{esc(manifest.get("manifest_version", "1"))}">'
           f"{note}{banner}{''.join(pages_html)}</body></html>")

    if theme.get("accent"):
        doc = doc.replace("#3d6fb4", theme["accent"])

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(doc, encoding="utf-8")
    print(f"OK: {len(comps)} 部品 / {len(pages_html)} ページ → {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
