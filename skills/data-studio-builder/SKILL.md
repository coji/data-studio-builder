---
name: data-studio-builder
description: >
  Google Data Studio (一時期の名称は Looker Studio) のダッシュボードを、Googleスプレッドシートを起点に
  「データ確認 → 実現可能性監査 → 制約付きHTMLモックを一発提示 → モックを叩き台に議論・承認 →
  実装引き継ぎ → 実装後検証」のドラフトファーストなゲート式ワークフローで設計・構築するスキル。
  最終成果物を Google Data Studio / Looker Studio / データポータルで実装するとユーザーが明示した
  新規作成・設計・モック・追加・修正にだけ使う。単なる「レポート」「ダッシュボード」「データ可視化」
  「スプレッドシートの共有・定例レポート」では使わない。通常のHTMLレポート、Webサイト、Webアプリ、
  React等の自由なWebダッシュボード、PDF、スライド、他のBI製品は対象外。出力先が不明な場合も使わない。
license: MIT
---

# Data Studio Builder

Data Studio ダッシュボードの設計・モック・実装引き継ぎを、検証可能なゲート式で進めるスキル。

## このスキルの中心思想

**HTMLモックは自由なWebデザインではない。** モックは「Data Studio のネイティブ部品だけで再現可能な設計」を利用者が事前確認するための成果物である。HTMLで表現できることではなく、Data Studio で実装できることを基準にする。

これを守るために、3つの不変条件を置く:

1. **元データを見ずに提案しない。** スプレッドシートの実際の列と値を確認するまで、チャート案もモックも作らない。
2. **HTMLを直接書かない。** 先に `mock-manifest.json`（各部品 = どの Data Studio 部品 + どのフィールド + どの集計か）を書き、検証を通してから HTML をスクリプト生成する。
3. **カタログにない表現を出さない。** 使ってよい部品・スタイル・操作は `references/data-studio-native-capabilities.json` に登録されたネイティブ機能だけ。「HTMLで書けた」ことは「Data Studio で作れる」ことの証拠にならない。

## 最初にやること: スコープ判定

最初に、最終成果物が Data Studio / Looker Studio / データポータルであることを依頼文から確認する。明示されていなければ、このスキルの制約・マニフェスト・生成スクリプトを一切適用せず、通常のHTML/Web制作など適切な方法へ委ねる。既存の `.data-studio-work/` があることだけを発火理由にしない。

対象内なら `references/workflows.md` に従い、**新規作成（UC1）/ 既存への追加（UC2a差分・UC2bインテーク）/ 修正（UC3）**のどれかを判定してから動く。`.data-studio-work/` に既存の設計図があればゼロから作り直さず差分モードで進める。スキル外で作られた既存ダッシュボードは as-built インテーク（スクショ+データソースから設計図を復元）から始める。修正依頼は症状（見た目/数値/定義変更）から壊れた段を診断してから直す。

## ワークフロー（12ゲート）

各ゲートの詳細手順・記録項目・禁止事項は `references/gates.md` を読むこと。以下は流れの地図。

| Phase | Gate | 内容 | 成果物 |
|---|---|---|---|
| A. 入力確定 | G1 | 元スプレッドシート確定（URL+タブ+範囲、アクセス確認） | `source-selection.json` |
| | G2 | 目的仮説の構築（データ+依頼文から仮説2〜3本 → 採用1本 → 見たい問い → 型選択。質問はインタビューモード指定時のみ） | `visualization-brief.json` |
| | G3 | データと目的の対応確認（列の業務的意味、欠損の報告） | `dashboard-spec.json` |
| | G3b | データパイプライン設計（派生シート→データソース→ブレンド→計算フィールドの DAG）→ `scripts/validate_pipeline.py` | `data-pipeline.json` |
| B. 実現可能性 | G4 | ネイティブ機能カタログ照合 | `references/data-studio-native-capabilities.json` |
| | G5 | 全部品の事前監査（NATIVE_CONFIRMED 等のステータス付与） | spec 更新 |
| | G6 | レイアウトモード決定（freeform / responsive、混在禁止） | spec 更新 |
| C. モック | G7 | `mock-manifest.json` 作成 → `scripts/validate_mock_manifest.py` | `mock/mock-manifest.json` |
| | G8 | `scripts/build_mock_from_manifest.py` で HTML 生成 | `mock/index.html` |
| | G9 | `scripts/check_html_manifest_parity.py` で一致検証 | 検証ログ |
| | G10 | 利用者によるモック確認・承認 | `mock/approval.json` |
| D. 実装 | G11 | 実装引き継ぎ資料の生成 | `mock/implementation-map.csv` |
| | G12 | 実装後、実レポートとモックの比較 | `actual-vs-mock-report.md` |

作業ファイルは案件ごとに `.data-studio-work/<task-slug>/` に置く。テンプレートは `assets/` にある。

## 進め方の原則

- **ドラフトファースト。質問攻めにしない。** デフォルトの動きは「データと依頼文から**目的仮説**を立てる → 仮説から見たいもの（業務上の問い）を導く → ベストプラクティスで型を選ぶ → パイプラインを設計してモックを一発提示 → モックを叩き台に議論」。モックは仮説の提示物であり、全部載せの幕の内弁当にしない。未確定事項は質問せず、妥当な仮定を置いて `ASSUMPTION` として成果物に記録し、モック提示時に「置いた仮定と議論ポイント」として**まとめて**添える。作業を止めて利用者に聞いてよいのは、仮定では前に進めない事項（元データにまったくアクセスできない、複数タブのどれが対象か見当がつかない等）だけ。利用者が明示的にヒアリングを求めたとき（「質問モードで」「要件を詰めてから」等）のみ、Gate 2 を対話式で行う**インタビューモード**に切り替える。
- **ゲートを飛ばさない。前のゲートの成果物がない状態で次へ進まない。** ただし利用者が既に答えている情報は再質問せず、成果物へ転記して進む。
- **アクセスできないものを、できたふりをしない。** スプレッドシートへアクセスできなければ状態を BLOCKED とし、CSVエクスポート・列一覧・匿名化サンプルなどの代替入力を提案する。
- **仮値と実データを混ぜない。** モック内の数値には由来（実データ検証済み / 匿名化実データ / 検証用サンプル / 表示イメージ用の仮値）を必ず明記する。個人情報・機密を含む明細行をモックへ埋め込まない。
- **修正は壊れた段から。** データはパイプライン（`data-pipeline.json`）を DAG として流れる: 元タブ → 作業シート → データソース → ブレンド → 計算フィールド → チャート/フィルター。どこかを直すときは HTML やチャートを手でいじらず、壊れた段のノードを直し、`validate_pipeline.py --impact` で下流影響を列挙してから、影響を受けた manifest 部品 → 再検証 → 再生成の順に進める（詳細は gates.md の「やり直しの作法」）。
- **承認の意味を正しく伝える。** モック承認は情報設計・チャート構成・見た目の方向性への承認であり、Data Studio での実動作の保証ではない。

## リファレンスライブラリ（初回セットアップ）

毎回Webの公式ドキュメントを確認しに行くのは遅いので、公式ドキュメントはローカルの `library/` に markdown としてキャッシュし、それを参照する。

- **作業開始時に必ず鮮度チェックを実行する**: `uv run scripts/sync_reference_library.py --check`
  - exit 0 → ライブラリは新鮮。`library/` の markdown を根拠として使ってよい
  - exit 1 → 未取得または90日超。`uv run scripts/sync_reference_library.py --if-stale` で更新してから進む（数秒〜十数秒で終わる）
- 初回（`library/` が存在しない）は `uv run scripts/sync_reference_library.py` で全件取得する。
- ネットワークが使えない場合は既存キャッシュをそのまま使い、キャッシュもない機能は `NEEDS_LIVE_TEST` 扱いにする。取得できたふりをしない。
- カタログへ新しい機能を追加するときは、まず `source_claims` にURLを追加してから同期し、`library/` に保存された内容を根拠として引用する。
- **計算フィールドの式を書く・監査するときは `library/functions/<関数名>.md` を参照する**（全関数の個別リファレンス。function-list ページから自動発見して同期される）。そこに存在しない関数を式に使わない。

## スクリプト

各スクリプトは PEP 723 インラインメタデータ付きで、依存はゼロ（標準ライブラリのみ）。`uv` があれば `uv run` で、なければ素の `python3` でそのまま動く。まず `uv` を試し、無ければ `python3` にフォールバックすること（Cowork などどの環境でも動かすため）。

```bash
uv run scripts/validate_pipeline.py <data-pipeline.json>              # データ変換DAGの系譜検証
uv run scripts/validate_pipeline.py <data-pipeline.json> --impact <node>  # 修正時の下流影響一覧
uv run scripts/validate_mock_manifest.py <manifest.json> --pipeline <data-pipeline.json>
uv run scripts/build_mock_from_manifest.py <manifest.json> -o <mock/index.html>
uv run scripts/check_html_manifest_parity.py <mock/index.html> <manifest.json>
uv run scripts/sync_reference_library.py --check           # ライブラリ鮮度確認
uv run scripts/extract_chart_constraints.py                # 同期後に細粒度制約を再生成
```

`--catalog` は省略時にスキル同梱の `references/data-studio-native-capabilities.json` を自動で使う。

validate → build → parity の順で実行し、いずれかが非0終了したらモックを承認可能状態にしない。

## リファレンス

- `references/gates.md` — 各ゲートの詳細手順（作業開始時に必読）
- `references/data-studio-native-capabilities.json` — ネイティブ機能カタログ。`verification_status` が `NEEDS_LIVE_TEST` の機能を候補モックに使う場合はモック上に警告を表示し、最終承認対象へ含めない
- `references/mock-design-rules.md` — HTMLモックの表現ルール（禁止されるWeb独自表現の一覧を含む）
- `references/expressibility.json` — **表示スロット単位の表現可能性データ（Gate 5 で必ず突合）**。全35部品・140スロットについて「自動で出せる / 手書きの静的 / 不可能」を公式ドキュメント引用付きで整理。スコアカード比較欄に自然文は不可、ゲージ/バレットの目標値は静的数値のみ、テキスト部品にデータ埋め込み不可、といった『HTMLでは描けるが Data Studio では出せない』罠のカタログ。`DOC_SILENT — NEEDS_LIVE_TEST` 印は実機確認まで承認対象にしない。300KB近いので対象部品のスロットだけを引くこと
- `references/visual-craft.md` — **ビジュアル・クラフト規範（具体値）**。8pxスペーシング、タイポグラフィ階層（KPI32/タイトル12/軸11、ウェイト2種）、グレー3階層の実hex値、カード/影/角丸の統一則、チャートのマイクロタイポグラフィ、「安っぽく見える」チェック10項目。Gate 10 のレビューと Gate 11 のテーマ変換で使う
- `references/dashboard-design-rules.md` — **デザイン規範（必読）**。チャート選択のセオリー（円/ゲージを避ける条件、2軸禁止等）、レイアウト（KPI左上・3層構造・5秒ルール）、色（グレー+アクセント1色）、タイポグラフィ（コンパクト表記・右揃え・桁統一）、Tufteのノイズ削減、KPIカードの型。Gate 2/5/7 で適用し、Gate 8 の後に自己チェック10項目を実施する
- `references/chart-constraints.json` — チャート19種/コントロール9種の設定項目の網羅ライブラリ。チャートごとに `data_options`（Setup タブに入れられる項目: ディメンション・指標・並べ替え・インタラクション等の説明原文）と `style_options`（Style タブの各設定が何をどう変えるか・選択肢・適用条件の説明原文）、`limits_text`（上限）を持つ。`uv run scripts/extract_chart_constraints.py` が `library/` から自動生成する。**ライブラリを再同期したら必ず再生成すること**。300KB超あるため全読みせず、対象チャートだけを `python3 -c "import json; print(json.load(open('references/chart-constraints.json'))['charts']['bar']['style_options']['Bar chart'])"` のように引くこと。決めきれなければ `library/` の該当リファレンス全文を読む
