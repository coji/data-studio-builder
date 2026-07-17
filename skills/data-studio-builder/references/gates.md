# ゲート詳細手順

このスキルは、元データを確認せずに一般的なダッシュボード案やHTMLモックを作成してはいけない。各ゲートの成果物は `.data-studio-work/<task-slug>/` 配下に置く。

```
.data-studio-work/<task-slug>/
├── source-selection.json
├── source-profile.json
├── visualization-brief.json
├── dashboard-spec.json
├── data-pipeline.json
├── expected-results.json
├── mock/
│   ├── index.html
│   ├── mock-manifest.json
│   ├── implementation-map.csv
│   ├── feasibility-report.md
│   └── approval.json
└── actual-vs-mock-report.md
```

---

## Gate 1: 元スプレッドシートの指定

最初に、対象となる元スプレッドシートを確定する。Data Studio の Google Sheets コネクタは**一つのワークシート（タブ）へ接続する**仕様なので、URLだけでは確定扱いにしない。タブ名と範囲まで確認する。複数タブを使う場合は、それぞれを別のデータソース候補として記録する。

`source-selection.json` に最低限記録する項目:
`spreadsheet_url` / `spreadsheet_id` / `worksheet_name` / `optional_range` / `header_row` / `access_method` / `access_status` / `contains_sensitive_data` / `data_owner` / `selected_at`

- アクセスできない場合、アクセスできたふりをしない。CSVエクスポート・列一覧・匿名化サンプルなど代替入力を提示し、`access_status` を `BLOCKED` または要検証にする。
- 元データに個人情報や機密が含まれる場合、HTMLモックへ明細行を埋め込まない。モックでは匿名化データまたは集計値だけを使う。

## Gate 2: 目的仮説の構築（デフォルト: ドラフトファースト）

**このゲートで利用者へ質問しない。** 代わりに、データの中身と依頼文から「なぜ可視化したいのか」を推論し、仮説として明文化する。モックは仮説の提示物であり、外れていても議論が核心から始められる。「とりあえず全部載せる」モックを作らないこと。

次の連鎖で考え、`visualization-brief.json` に記録する:

1. **証拠を集める**: source-profile（列の構成・粒度・期間・値の分布）と依頼文の語彙（「経営会議用に」「まず」「毎週見たい」等）から、目的を推測する手がかりを列挙する。
2. **目的仮説を2〜3本立てる** (`purpose_hypotheses`): それぞれ「誰が・何を判断するために・どの頻度で見るか」+ 根拠。もっともらしい順に並べ、1本を採用 (`chosen`) する。
3. **採用仮説から「見たいもの」を導く** (`key_questions`): その判断に必要な業務上の問いを重要度順に3〜5個。各問いが Gate 3 の question_id になる。
4. **各問いに型を当てる**: `references/dashboard-design-rules.md` のチャート選択表から型を選ぶ（円/ゲージ回避・2軸禁止などのセオリーを適用）。この対応が Gate 5 の入力になる。
5. **採用しなかった仮説は議論ポイントとして保持**: Gate 10 の提示時に「もし◯◯が主目的なら、△△を足します/変えます」の形で添える。復帰を速くするための保険。

残りのブリーフ項目（閲覧端末 / 画面サイズ / ページ数 / 情報密度 / ブランドカラー / 承認者など）は採用仮説と整合する仮定で埋め、`"basis": "stated" | "ASSUMPTION"` を付ける。

記録する項目:
主な利用者 / 利用者が判断したいこと / 見た後に取る行動 / 確認頻度 / 最も重要な業務上の質問 / 主要指標と厳密な定義 / 比較対象 / 必要な期間 / 必要な絞り込み条件 / 必要な詳細レベル / 主に閲覧する端末 / 想定する画面サイズ / 必要なページ / 希望する情報密度 / ブランドカラーやロゴ / 避けたい表現 / 業務上の承認者

- 「何を表示したいか」ではなく「その表示を見て何を判断するのか」を仮定として言語化する。曖昧なまま暗黙にチャートを選ばない（仮定を明文化してから選ぶ）。
- 元データに存在しない指標・未定義の指標をモックへ表示しない。指標の定義に複数の解釈があるときは、最も一般的な解釈を採用して `ASSUMPTION` に明記する（例: 売上=キャンセル除外後、と仮定）。
- 作業を止めて質問してよいのは、仮定では前に進めない事項だけ（例: アクセス不能でデータの形すら分からない）。

### インタビューモード（オプション）

利用者が「質問モードで」「要件を詰めてから作って」等と明示したときだけ、上記項目のうち未確定のものを**一度にまとめて**質問してから進める。利用者が明示しない限りこのモードを使わない。

## Gate 3: 元データと目的の対応確認

元スプレッドシートをプロファイリングし（列名・型・値の分布・行数・欠損を `source-profile.json` へ）、目的に必要な情報が存在するか確認する。

各業務上の質問について `dashboard-spec.json` に記録する項目:
`question_id` / `business_question` / `required_metric` / `required_dimension` / `required_date_field` / `source_worksheet` / `source_range` / `source_columns` / `aggregation` / `filters` / `calculated_fields` / `join_requirement` / `expected_result` / `data_availability` / `unresolved_items`

- 列名だけで意味を断定しない。「売上」「顧客」「新規」「完了」「担当者」など複数解釈が可能な列・値は、実データの値の分布から最も妥当な解釈を選んで `ASSUMPTION` として記録する（解釈次第で数値が大きく変わるものは、モック提示時の議論ポイント先頭に置く）。作業は止めない。
- 必要なデータが不足している場合、見た目だけのモックで実現可能に見せない。不足データ・追加が必要な列・代替可能な指標を報告する。
- 主要な数値の期待値（例: 直近月の売上合計）を `expected-results.json` に記録し、Gate 12 の検証に使う。

### Gate 3b: データパイプラインの設計

元データがそのままチャートに出せることは稀である。必要な変換の全体を `data-pipeline.json` に DAG として設計する（テンプレート: `assets/data-pipeline.template.json`）。

ノード種別: `source_worksheet`（元タブ）→ `derived_worksheet`（スプシ上の作業シート。QUERY/ピボット等の transform を実装可能な粒度で記述）→ `data_source`（Data Studio 接続。1データソース=1タブ）→ `blend`（結合キー・種類・**粒度検証**）→ `calculated_field`（式。関数は `library/functions/` に実在するもののみ）→ `filter` / `chart` / `control`。

作成・変更のたびに必ず実行する:

```bash
uv run scripts/validate_pipeline.py data-pipeline.json           # 系譜の全検証
uv run scripts/validate_pipeline.py data-pipeline.json --order   # 構築順の確認
```

- 各ノードは出力 `columns` を宣言し、下流はそこに実在する列しか参照できない（バリデータが検査する）。
- blend は `grain_verified: true` と根拠（`grain_note`）がないと通らない。結合キーのユニーク性を実データで確認してから true にする。
- 上流が BLOCKED のままのチャートは作れない（推移的に検査される）。

### やり直しの作法（言ったり来たりを安くする）

途中でダメだと分かったら、HTML やチャート定義を直接直さず、**壊れた段のノードを直して下流を機械的に追う**:

1. `uv run scripts/validate_pipeline.py data-pipeline.json --impact <直すノード>` で影響を受ける下流ノード（最終チャートの mock_id まで）を列挙する。
2. 影響下流の status を PLANNED に戻し、ノードを修正して再検証する。
3. 影響を受けた mock_id に対応する mock-manifest.json の部品を見直し、validate → build → parity を再実行する。
4. ゼロからやり直す場合も、pipeline の source ノードだけ残して下流を作り直せば、確認済みの事実（列の意味・粒度・アクセス状態）は失われない。

修正が「どの段のせいか」を必ず特定してから直す。チャートの見た目をいじって隠さない。

## Gate 4: ネイティブ機能カタログ

`references/data-studio-native-capabilities.json` がスキルに同梱されている。モックで使う機能はすべてこのカタログの `native_or_external: "native"` のエントリに対応させる。

- 公式ドキュメントの確認は、Webではなくローカルの `library/`（`scripts/sync_reference_library.py` が同期する markdown キャッシュ）を参照する。作業開始時に `--check` で鮮度を確認しておくこと。
- カタログにない機能が必要になったら、`library/` の該当ドキュメント（なければ `source_claims` へURLを追加して同期）で確認してからカタログへ追加する。確認できない機能を「たぶん可能」でカタログへ追加しない（`verification_status: "NEEDS_LIVE_TEST"` として登録し、承認対象から外す）。
- Community Visualization・URL埋め込み・独自Webアプリ・独自HTML/JavaScript を、ネイティブチャートの代替として使わない。利用者が明示的に許可した場合のみ `EXTERNAL_EXCEPTION` として別案に記載し、ネイティブ実装と明確に区別する。

## Gate 5: 実現可能性の事前監査

チャートの型を選ぶ前に `references/dashboard-design-rules.md` の選択表を参照する。利用者の要望がセオリーに反する場合（4項目以上の円グラフ、ゲージ、2軸コンボ等）は、黙って従わず・黙って変えず、理由と代替案を添えて提案する。

HTMLを生成する前に、予定するすべての部品を Data Studio 機能へ対応付け、各部品について確認する:

- 対応するネイティブ部品がある
- 必要なディメンションと指標を元データから作れる
- 集計方法が明確である
- 計算フィールドが Data Studio で表現可能である（式中の各関数を `library/functions/<関数名>.md` で確認する。存在しない関数・シグネチャ違いは BLOCKED_BY_DEFINITION）
- 必要な結合で数値が水増しされない
- 必要なフィルターと適用範囲を設定できる
- 必要な操作がネイティブのコントロールで実現できる
- 予定する外観が Style / Theme 設定に存在する（`references/chart-constraints.json` の `style_sections` = そのチャートの公式スタイル設定一覧。ここに無い見せ方は原則不可。曖昧なら `library/` の該当リファレンス全文を読み、根拠となる文を feasibility-report.md へ引用する）
- **各部品の表示スロットの中身が Data Studio で出せるものか**（`references/expressibility.json` — 部品ごとのスロット別に auto / static_editable / impossible を公式引用付きで整理済み。モックに置く各表示内容について「これは自動で出るのか、手で書く静的テキストか、そもそも不可能か」を突合する。典型的な罠: スコアカード比較欄の自然文、ゲージ/バレットの動的目標値、凡例・データラベルの自由文言、特定1本だけの色替え、テキスト部品へのデータ埋め込み。`cross_cutting` の全チャート共通制約も必ず読む。手で書く静的テキストを使う場合は「手動更新前提」を implementation-map に明記する）
- ディメンション・指標の個数と型がそのチャートの要件を満たす（例: Pie は1ディメンション、Sankey は2ディメンション、ブレークダウン指定時は指標1つ — validate_mock_manifest.py が機械検査する）
- 予定する配置が選択したレイアウトモードで可能である
- 対応する公式根拠がある

ステータスは次のいずれか:
`NATIVE_CONFIRMED` / `NATIVE_NEEDS_LIVE_TEST` / `EXTERNAL_EXCEPTION` / `UNSUPPORTED` / `BLOCKED_BY_DATA` / `BLOCKED_BY_DEFINITION`

- 対応できない要素が一つでもあれば、そのままHTMLへ描画しない。代わりに Data Studio で実現可能な最も近い表現を提示する。
- 承認対象の最終モックには原則 `NATIVE_CONFIRMED` の要素だけを含める。`NATIVE_NEEDS_LIVE_TEST` を候補モックに含める場合はモック上に明確な警告を表示し、最終承認を許可しない。
- 結果を `mock/feasibility-report.md` にまとめる。

## Gate 6: レイアウトモードの決定

`layout_mode` に `freeform` または `responsive` を指定し、混在させない。

**freeform**: Data Studio で設定するキャンバス幅・高さを先に決め、HTMLも同じ縦横比で作る。各要素に `page` / `x` / `y` / `width` / `height` を記録する。

**responsive**: レスポンシブレポートと同じ制約で設計する。
- セクション単位で構成し、12列グリッドとして扱う
- 要素を重ねない。前面/背面の配置を使わない
- 固定キャンバスサイズを前提にしない
- レスポンシブレポート非対応の線や矢印を使わない
- フィルターの適用範囲をページまたはセクション単位で記録する

HTML独自のブレークポイントや並べ替えを追加しない。

## Gate 7: mock-manifest.json の作成

HTMLを直接書き始めない。最初に `mock-manifest.json` を作成し、`scripts/validate_mock_manifest.py` を通過させる。データ系部品には `data_node`（data-pipeline.json のノードID）を持たせ、`--pipeline data-pipeline.json` 付きで検証する（フィールドがそのノードの出力列に実在するかまで機械検査される）。各部品の必須フィールドとサンプルは `assets/mock-manifest.template.json` を参照。

各部品には最低限: `mock_id` / `page_id` / `business_question_id` / `component_type` / `component_variant` / `source_worksheet` / `source_range` / `dimensions` / `metrics` / `aggregations` / `calculated_fields` / `date_range` / `filters` / `control_scope` / `interactions` / `layout` / `style` / `sample_values` / `capability_ids` / `source_claim_ids` / `visual_feasibility` / `data_feasibility` / `verification_notes`

## Gate 8: 制約付きHTMLモックの生成

HTMLは `scripts/build_mock_from_manifest.py` で生成する。manifest に存在しない部品をHTMLへ直接追加しない。生成される各要素には `data-mock-id` / `data-ds-component` / `data-capability-id` / `data-feasibility` 属性が付く。

表現ルールと禁止事項は `references/mock-design-rules.md` を参照。生成後は `references/dashboard-design-rules.md` 末尾の**デザイン自己チェック10項目**を実施し、結果を `mock/feasibility-report.md` に記録する。該当があれば manifest に戻って直す（HTMLの手修正はしない）。HTML内の数値には由来（実データから検証済み / 匿名化した実データ / 検証用サンプル / 表示イメージ用の仮値）を明記する。仮値を実データの計算結果のように表示しない。

## Gate 9: HTMLとmanifestの一致検証

HTML生成後に `scripts/check_html_manifest_parity.py` を実行する。検証項目:

- HTML内のすべての可視部品が manifest に存在し、その逆も成り立つ
- すべての部品に component_type があり、それが機能カタログに存在する
- 使用したスタイル・操作がカタログの許可範囲内である
- レイアウトモードの制約に違反していない
- `UNSUPPORTED` の要素が承認対象画面に存在しない
- 外部ライブラリが未申告で使用されていない
- 実データの機密情報がHTMLへ含まれていない

一つでも違反があれば終了コードは非0になり、モックを承認可能状態にしない。

## Gate 10: 利用者によるモック確認

検証済みHTMLモックを提示する。**モックが議論の起点**であり、ここが仮定を検証する場になる。提示時は次の構成で添える:

1. モック本体（これが主役。説明より先に見せる）
2. 採用した目的仮説を一文で（「経営会議で前月の売上動向を確認する用途と読みました」）
3. 置いた仮定のうち、**数値や構成を左右するもの上位3〜5件**（例: 売上=キャンセル除外、達成率=単月）
4. 採用しなかった仮説を「もし◯◯が主目的なら△△に変えます」の形で1〜2件
5. 確認したい観点: 情報の優先順位 / 表示する指標 / チャート選択 / ページ構成 / フィルターの配置 / 文字サイズと情報密度 / 色や余白 / 不足している業務上の質問

仮定の全量は visualization-brief.json にあるので、提示ではぶちまけない。利用者の反応に応じて修正 → 再生成のループを回す。

回答を `mock/approval.json` へ記録する（`mock_version` / `approved` / `approved_by` / `approved_at` / `approved_scope` / `requested_changes` / `unresolved_items`）。

- `approved` が true になるまで Data Studio の構築へ進まない。
- 修正依頼はHTMLの手修正ではなく、`dashboard-spec.json` と `mock-manifest.json` を先に修正し、再検証・再生成する。
- モック承認は情報設計・チャート構成・配置・見た目の方向性への承認であり、Data Studio での実動作確認を意味しない。この点を利用者に明示する。

## Gate 11: 実装への引き継ぎ

承認済みモックから `implementation-map.csv` を生成する。各行: `mock_id`, `page`, `ds_component_type`, `data_source`, `worksheet`, `range`, `dimension`, `metric`, `aggregation`, `calculated_field`, `filter`, `control_scope`, `interaction`, `style_settings`, `x`, `y`, `width`, `height`, `capability_claim`, `implementation_status`, `verification_result`

- 実装者がHTMLを見ながら推測する必要がない状態にする。
- CSS値をそのまま Data Studio へ移植しない。各CSS表現を対応する Theme / Style / Layout 設定へ変換して記載する。

## Gate 12: 実装後のモック比較

Data Studio 実装後、実レポートと承認済みモックを比較し `actual-vs-mock-report.md` に記録する: 一致した要素 / 異なる要素とその理由（Data Studio の制約・データ検証・追加要望のいずれか）/ 再承認が必要な変更 / 実際の数値検証結果（`expected-results.json` との突合）。

- ブラウザや編集画面へアクセスできない場合、比較を実施済みと報告しない。
- 見た目が一致していても、指標・集計・フィルター・結合・期待値が一致しなければ PASS にしない。
