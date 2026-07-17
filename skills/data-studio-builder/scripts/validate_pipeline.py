#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""data-pipeline.json (データ変換の DAG) を端から端まで検証する。

検査内容:
- DAG 構造 (node_id 一意 / inputs 実在 / 循環なし)
- 列の系譜: 各ノードが参照する列が、入力ノードの出力列に実在するか
- ブレンド: 結合キーが両側に存在し型が一致するか、粒度検証(水増しリスク)の宣言
- 計算フィールド: 式中の関数が library/functions/ に実在するか、参照列が実在するか
- ステータス伝播: BLOCKED な上流を持つノードは VERIFIED にできない

使い方:
  uv run scripts/validate_pipeline.py <pipeline.json>
  uv run scripts/validate_pipeline.py <pipeline.json> --impact <node_id>   # 変更時の下流影響一覧
  uv run scripts/validate_pipeline.py <pipeline.json> --order              # 構築順(トポロジカル順)

終了コード: 0=合格 / 1=違反あり / 2=入力エラー
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
NODE_TYPES = {"source_worksheet", "derived_worksheet", "data_source",
              "blend", "calculated_field", "filter", "chart", "control"}
STATUSES = {"PLANNED", "VERIFIED", "BLOCKED"}
FUNC_RE = re.compile(r"([A-Z][A-Z0-9_]{1,30})\s*\(")


def load_function_index():
    """library/functions/ の関数名集合(小文字・アンダースコア除去)を返す。"""
    idx_path = SKILL_DIR / "library" / "index.json"
    try:
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
        return {slug.replace("-", "").replace("_", "") for slug in idx.get("functions", {})}
    except (OSError, json.JSONDecodeError):
        return None  # ライブラリ未同期なら関数チェックはスキップ(警告)


def topo_sort(nodes):
    order, seen, visiting = [], set(), set()

    def visit(nid):
        if nid in seen:
            return True
        if nid in visiting:
            return False
        visiting.add(nid)
        for dep in nodes[nid].get("inputs", []):
            if dep in nodes and not visit(dep):
                return False
        visiting.discard(nid)
        seen.add(nid)
        order.append(nid)
        return True

    for nid in nodes:
        if not visit(nid):
            return None
    return order


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pipeline")
    ap.add_argument("--impact", metavar="NODE_ID", help="このノード変更時の下流影響を表示")
    ap.add_argument("--order", action="store_true", help="構築順を表示")
    args = ap.parse_args()

    try:
        pl = json.loads(Path(args.pipeline).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: 入力を読めません: {e}")
        return 2

    errors, warnings = [], []
    nodes = {}
    for n in pl.get("nodes", []):
        nid = n.get("node_id")
        if not nid:
            errors.append("node_id のないノードがある")
            continue
        if nid in nodes:
            errors.append(f"{nid}: node_id が重複")
        nodes[nid] = n

    for nid, n in nodes.items():
        if n.get("type") not in NODE_TYPES:
            errors.append(f"{nid}: type={n.get('type')} は不正 (許可: {sorted(NODE_TYPES)})")
        if n.get("status") not in STATUSES:
            errors.append(f"{nid}: status は {sorted(STATUSES)} のいずれか")
        for dep in n.get("inputs", []):
            if dep not in nodes:
                errors.append(f"{nid}: 入力 {dep} が存在しない")

    order = topo_sort(nodes)
    if order is None:
        errors.append("パイプラインに循環がある")
        order = list(nodes)

    # 下流マップ
    downstream = {nid: set() for nid in nodes}
    for nid, n in nodes.items():
        for dep in n.get("inputs", []):
            if dep in downstream:
                downstream[dep].add(nid)

    if args.impact:
        if args.impact not in nodes:
            print(f"ERROR: ノード {args.impact} が存在しない")
            return 2
        affected, stack = [], [args.impact]
        seen = set()
        while stack:
            cur = stack.pop()
            for d in sorted(downstream.get(cur, [])):
                if d not in seen:
                    seen.add(d)
                    affected.append(d)
                    stack.append(d)
        print(f"{args.impact} を変更すると影響する下流 {len(affected)} ノード:")
        for a in affected:
            n = nodes[a]
            mock = f" (mock_id: {n['mock_id']})" if n.get("mock_id") else ""
            print(f"  - {a} [{n.get('type')}]{mock}: {n.get('description', '')}")
        return 0

    if args.order:
        print("構築順:")
        for nid in order:
            n = nodes[nid]
            print(f"  {nid} [{n.get('type')}] status={n.get('status')}")
        return 0

    # BLOCKED の推移的伝播: 上流のどこかが BLOCKED なら下流全体が実質 BLOCKED
    effectively_blocked = set()
    for nid in order:
        n = nodes[nid]
        if n.get("status") == "BLOCKED" or \
           any(dep in effectively_blocked for dep in n.get("inputs", [])):
            effectively_blocked.add(nid)

    # 列の解決(トポロジカル順に inherit を展開)
    resolved = {}
    fn_index = load_function_index()
    if fn_index is None:
        warnings.append("library/functions が未同期のため関数チェックをスキップ。"
                        "sync_reference_library.py を実行すること")

    for nid in order:
        n = nodes[nid]
        t = n.get("type")
        cols = n.get("columns")
        in_cols = {}   # 入力ノードごとの列 {input_id: {name: type}}
        for dep in n.get("inputs", []):
            in_cols[dep] = resolved.get(dep, {})
        union_in = {k: v for d in in_cols.values() for k, v in d.items()}

        if t in ("source_worksheet",):
            if not isinstance(cols, list) or not cols:
                errors.append(f"{nid}: source_worksheet は columns (name/type) が必須")
                resolved[nid] = {}
                continue
            if not n.get("worksheet_name"):
                errors.append(f"{nid}: worksheet_name が必須(タブ名まで確定する)")
            resolved[nid] = {c["name"]: c.get("type", "text") for c in cols}
            continue

        if not n.get("inputs") and t != "source_worksheet":
            errors.append(f"{nid}: {t} は inputs が必須")

        if cols == "inherit":
            if len(in_cols) != 1:
                errors.append(f"{nid}: columns='inherit' は入力が1つのときだけ使える")
            resolved[nid] = dict(union_in)
        elif isinstance(cols, list):
            resolved[nid] = {c["name"]: c.get("type", "text") for c in cols}
        else:
            resolved[nid] = dict(union_in)

        # uses_columns の系譜チェック
        for dep, used in (n.get("uses_columns") or {}).items():
            src = resolved.get(dep)
            if dep not in nodes:
                errors.append(f"{nid}: uses_columns の {dep} が存在しない")
                continue
            if dep not in n.get("inputs", []) and nodes.get(dep, {}).get("type") != "calculated_field":
                warnings.append(f"{nid}: uses_columns の {dep} が inputs に含まれていない")
            for col in used:
                if src is not None and col not in src:
                    errors.append(f"{nid}: 列『{col}』が {dep} の出力に存在しない "
                                  f"(存在する列: {sorted(src)[:8]}…)")

        if t == "derived_worksheet":
            tr = n.get("transform") or {}
            if not tr.get("kind") or not tr.get("formula"):
                errors.append(f"{nid}: derived_worksheet は transform.kind と formula が必須"
                              "(実装者がスプシで再現できる粒度で書く)")
            if not isinstance(cols, list):
                errors.append(f"{nid}: derived_worksheet は出力 columns の宣言が必須")

        elif t == "data_source":
            if len(n.get("inputs", [])) != 1:
                errors.append(f"{nid}: data_source の入力はワークシート1つ(1データソース=1タブ)")
            else:
                it = nodes.get(n["inputs"][0], {}).get("type")
                if it not in ("source_worksheet", "derived_worksheet"):
                    errors.append(f"{nid}: data_source の入力は source/derived_worksheet のみ (実際: {it})")

        elif t == "blend":
            ins = n.get("inputs", [])
            if not (2 <= len(ins) <= 5):
                errors.append(f"{nid}: blend の入力は2〜5データソース (実際: {len(ins)})")
            join = n.get("join") or {}
            jt = join.get("type")
            if jt not in ("left_outer", "right_outer", "inner", "full_outer", "cross"):
                errors.append(f"{nid}: join.type={jt} は不正")
            if jt != "cross":
                keys = join.get("keys") or []
                if not keys:
                    errors.append(f"{nid}: 結合キーがない")
                left_cols = resolved.get(ins[0], {}) if ins else {}
                right_cols = resolved.get(ins[1], {}) if len(ins) > 1 else {}
                for k in keys:
                    lk, rk = k.get("left"), k.get("right")
                    if lk not in left_cols:
                        errors.append(f"{nid}: 左キー『{lk}』が {ins[0] if ins else '?'} に存在しない")
                    if rk not in right_cols:
                        errors.append(f"{nid}: 右キー『{rk}』が {ins[1] if len(ins)>1 else '?'} に存在しない")
                    if lk in left_cols and rk in right_cols and left_cols[lk] != right_cols[rk]:
                        errors.append(f"{nid}: 結合キーの型不一致 {lk}({left_cols[lk]}) vs {rk}({right_cols[rk]})")
            if not n.get("grain_verified"):
                errors.append(f"{nid}: grain_verified が true でない。結合キーの粒度(ユニーク性)を"
                              "検証し、水増しが起きない根拠を grain_note に書くこと")

        elif t == "calculated_field":
            expr = n.get("expression", "")
            if not expr:
                errors.append(f"{nid}: expression が必須")
            out = n.get("output_column")
            if not (isinstance(out, dict) and out.get("name")):
                errors.append(f"{nid}: output_column (name/type) が必須")
            else:
                for dep_cols in [resolved]:
                    pass
                resolved[nid] = dict(union_in)
                resolved[nid][out["name"]] = out.get("type", "number")
            if fn_index is not None:
                for fn in FUNC_RE.findall(expr):
                    if fn.replace("_", "").lower() not in fn_index:
                        errors.append(f"{nid}: 関数 {fn} が library/functions に存在しない"
                                      "(存在しない関数を式に使わない)")
            # 式が参照する列: 入力列名のうち式に現れるものを確認
            referenced = [c for c in union_in if c in expr]
            if union_in and not referenced:
                warnings.append(f"{nid}: 式が入力ノードのどの列も参照していないように見える。"
                                "列名の綴りを確認すること")
            continue  # resolved は設定済み

        elif t == "filter":
            f = n.get("field")
            if not f:
                errors.append(f"{nid}: filter は field が必須")
            elif union_in and f not in union_in:
                errors.append(f"{nid}: フィルター対象列『{f}』が入力に存在しない")
            if n.get("scope") not in ("report", "page", "group", "chart", None):
                errors.append(f"{nid}: scope={n.get('scope')} は不正")

        elif t in ("chart", "control"):
            blocked_deps = [d for d in n.get("inputs", []) if d in effectively_blocked]
            if blocked_deps:
                errors.append(f"{nid}: BLOCKED な上流 {blocked_deps} に(間接的にでも)依存したまま"
                              "チャート化できない。上流を解決するか BLOCKED として報告すること")

        # ステータス伝播: 上流に(推移的に)BLOCKED があるのに VERIFIED は矛盾
        if n.get("status") == "VERIFIED" and nid in effectively_blocked:
            errors.append(f"{nid}: 上流に BLOCKED があるのに VERIFIED になっている")

    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        print(f"\nFAIL: {len(nodes)} ノード中 {len(errors)} 件の違反")
        return 1
    n_charts = sum(1 for n in nodes.values() if n.get("type") == "chart")
    print(f"OK: {len(nodes)} ノード (チャート {n_charts} 件) の系譜を検証 ({len(warnings)} 警告)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
