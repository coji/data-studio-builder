"""freeform モックのグリッドレイアウト解決。

manifest の layout_grid 設定と各部品の grid 指定から、px 座標を機械計算する。
座標を手で書かせないことで、ガター(部品間余白)と行の整列を構造的に保証する。

manifest 側:
  "layout_grid": { "columns": 12, "gutter": 16, "margin": 24, "canvas_width": 1200 }
部品側:
  "grid": { "row": 1, "col": 1, "span": 3, "height": 100 }
    row:    行バンド番号(1始まりの整数。同じ row の部品は同じ行に横に並ぶ)
    col:    開始カラム(1..columns)
    span:   カラム数
    height: 部品の高さ px(同じ row 内の最大値がその行の高さになる)

行の y 座標は前の行の高さ + gutter の累積で自動決定される。
canvas.height も自動計算されるため手書き不要。
"""

DEFAULT_GRID = {"columns": 12, "gutter": 16, "margin": 24, "canvas_width": 1200}

# 行の高さの推奨トークン(デザイン規範と対応)
ROW_HEIGHT_TOKENS = {"kpi": 100, "control": 44, "note": 56, "chart": 280,
                     "chart_tall": 340, "table": 360, "title": 44}


def resolve_layout(manifest):
    """grid 指定を px の layout に解決して components を書き換え、canvas を返す。

    grid の無い部品は既存の layout(絶対座標)をそのまま使う(後方互換)。
    戻り値: (canvas_dict, errors, warnings)
    """
    errors, warnings = [], []

    # 再現モード(faithful): as-built 取り込み用。grid 正規化を行わず、
    # スキャンで実測した絶対座標(layout px)をそのまま使う。
    # 提案モード(既定): grid 指定から座標を計算し、規範レイアウトを適用する。
    if manifest.get("render_mode") == "faithful":
        max_bottom = 0
        for comp in manifest.get("components", []):
            lay = comp.get("layout") or {}
            if all(isinstance(lay.get(k), (int, float)) for k in ("x", "y", "width", "height")):
                max_bottom = max(max_bottom, lay["y"] + lay["height"])
            else:
                errors.append(f"{comp.get('mock_id')}: render_mode=faithful では layout(x/y/width/height) が必須")
        canvas = dict(manifest.get("canvas") or {})
        canvas.setdefault("width", 1200)
        if max_bottom:
            canvas["height"] = max(int(canvas.get("height") or 0), int(max_bottom + 24))
        manifest["canvas"] = canvas
        return canvas, errors, warnings

    grid_conf = {**DEFAULT_GRID, **(manifest.get("layout_grid") or {})}
    cols = grid_conf["columns"]
    gutter = grid_conf["gutter"]
    margin = grid_conf["margin"]
    canvas_w = grid_conf["canvas_width"]
    col_w = (canvas_w - 2 * margin - (cols - 1) * gutter) / cols

    pages = {}
    for comp in manifest.get("components", []):
        g = comp.get("grid")
        if not g:
            continue
        pages.setdefault(comp.get("page_id"), []).append(comp)

    for page_id, comps in pages.items():
        # 行ごとの検証と高さ決定
        rows = {}
        for comp in comps:
            g = comp["grid"]
            cid = comp.get("mock_id", "?")
            row, col, span = g.get("row"), g.get("col"), g.get("span")
            height = g.get("height")
            if isinstance(height, str):
                height = ROW_HEIGHT_TOKENS.get(height)
                if height is None:
                    errors.append(f"{cid}: grid.height トークン '{g.get('height')}' は不正 "
                                  f"(利用可能: {sorted(ROW_HEIGHT_TOKENS)})")
                    continue
            if not (isinstance(row, int) and row >= 1):
                errors.append(f"{cid}: grid.row は1以上の整数")
                continue
            if not (isinstance(col, int) and isinstance(span, int)
                    and 1 <= col <= cols and 1 <= span <= cols and col + span <= cols + 1):
                errors.append(f"{cid}: grid.col/span が {cols} 列グリッドに収まらない")
                continue
            if not (isinstance(height, (int, float)) and 32 <= height <= 800):
                errors.append(f"{cid}: grid.height は 32..800px またはトークン "
                              f"{sorted(ROW_HEIGHT_TOKENS)} で指定")
                continue
            rows.setdefault(row, []).append((comp, col, span, height))

        # 同一行内のカラム重複チェックと行の充填率チェック
        for row_no, items in sorted(rows.items()):
            used = []
            covered = 0
            for comp, col, span, height in sorted(items, key=lambda x: x[1]):
                for (c2, s2, id2) in used:
                    if col < c2 + s2 and c2 < col + span:
                        errors.append(f"{comp.get('mock_id')}: row {row_no} で {id2} と"
                                      f"カラムが重複 (col {col}..{col+span-1} vs {c2}..{c2+s2-1})")
                used.append((col, span, comp.get("mock_id")))
                covered += span
            if covered < cols - 2 and len(items) > 0:
                warnings.append(f"page {page_id} row {row_no}: {cols}列中 {covered} 列しか"
                                f"使われていない。スカスカに見える原因になる。span を広げるか"
                                f"部品を同じ行にまとめること")

        # y 座標の解決
        y = margin
        for row_no in sorted(rows):
            items = rows[row_no]
            row_h = max(h for _, _, _, h in items)
            for comp, col, span, height in items:
                x = margin + (col - 1) * (col_w + gutter)
                w = span * col_w + (span - 1) * gutter
                comp["layout"] = {"x": round(x), "y": round(y),
                                  "width": round(w), "height": round(height)}
            y += row_h + gutter

        pages[page_id] = y - gutter + margin  # ページの必要高さ

    canvas = dict(manifest.get("canvas") or {})
    canvas["width"] = canvas_w
    if pages:
        canvas["height"] = max(int(h) for h in pages.values())
    manifest["canvas"] = canvas
    return canvas, errors, warnings
