# data-studio-builder

Google Data Studio（旧 Looker Studio）のダッシュボードを、スプレッドシートを起点に**設計 → 検証済みHTMLモック → 承認 → 実装引き継ぎ → 実装後検証**まで進める Claude Code スキル。

## なにが違うのか

**モックが嘘をつかない。** HTMLモックは自由なWebデザインではなく、Data Studio のネイティブ部品だけで構成される制約付きレンダリングです。「HTMLでは描けるが Data Studio では作れない」表現（アニメーション、モーダル、スコアカードへの自然文、動的な目標値…）は、公式ドキュメント由来の機械検査が弾きます。

**質問攻めにしない。** データと依頼文から目的仮説を立て、まず一発でモックを提示し、それを叩き台に議論します（ドラフトファースト）。仮説と仮定はすべて成果物に記録され、モック提示時に要点だけ添えられます。

**データ変換も設計対象。** 派生シート → データソース → ブレンド → 計算フィールドの変換パイプラインを DAG として記述し、列の系譜・結合の粒度（数値の水増し検査）・関数の実在を機械検証します。途中で設計が変わっても `--impact` で下流影響を機械的に追えます。

## 構成

```
SKILL.md                 スキル本体 (12ゲートのワークフロー)
references/
  gates.md               ゲート詳細手順
  data-studio-native-capabilities.json  機能カタログ (58 capabilities / 83 公式ソース)
  expressibility.json    表示スロット単位の表現可能性 (35部品×140スロット)
  chart-constraints.json チャート/コントロールの設定項目全文 (自動生成)
  dashboard-design-rules.md  情報設計・チャート選択の規範 (Few/Tufte/IBCS/FT)
  visual-craft.md        ビジュアル規範の具体値 (8pxグリッド/タイポ/グレー階層)
  mock-design-rules.md   モックの表現ルール (禁止表現・色システム・実データ系列)
scripts/
  validate_pipeline.py       データ変換DAGの系譜検証 + 影響分析
  validate_mock_manifest.py  モック部品のカタログ照合・色UNIFY・レイアウト検査
  build_mock_from_manifest.py  manifest → HTML (グリッドレイアウト・実データ比率描画)
  check_html_manifest_parity.py  HTML と manifest の一致検証
  sync_reference_library.py  公式ドキュメントのローカル同期 (83ページ+関数86個)
  extract_chart_constraints.py  ライブラリから細粒度制約を再生成
assets/                  成果物テンプレート
library/                 公式ドキュメントのローカルキャッシュ (自動同期)
evals/                   テストケースとベンチマーク履歴
```

## セットアップ

```bash
# スクリプトは依存ゼロ (Python 3.9+)。uv 推奨、無ければ python3 で可
uv run scripts/sync_reference_library.py --check   # ライブラリ鮮度確認 (90日で要更新)
```

初回は `uv run scripts/sync_reference_library.py` で公式ドキュメントを取得し、`uv run scripts/extract_chart_constraints.py` で制約を再生成する。

## ベンチマーク

スキルあり 100% (22/22) vs 素の Claude 27%（詳細は `evals/benchmarks/`）。ゲート順守、Web独自表現の拒否、アクセス不能時のBLOCKED処理、ブレンド+計算フィールドのパイプライン設計で差が出る。

## ライセンス

MIT
