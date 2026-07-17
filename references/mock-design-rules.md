# HTMLモック表現ルール

HTMLモックの役割は「Data Studio で作るとこうなる」を利用者に事前確認してもらうこと。したがって、Data Studio に存在しない表現が混ざった時点でモックは嘘をつく。以下のルールはすべてこの一点から導かれる。

## 基本

- HTML は `scripts/build_mock_from_manifest.py` からのみ生成する。手書き・手修正しない。
- SVG・Canvas・CSS で外観を**近似**するのは構わない。ただし Data Studio に存在しない表現を追加しない。
- 各可視部品には `data-mock-id` / `data-ds-component` / `data-capability-id` / `data-feasibility` 属性を付ける（ビルドスクリプトが自動付与する）。
- 外部ライブラリ（CDNのチャートライブラリ、Webフォント等）を使わない。使う場合は manifest の `declared_external_assets` へ申告する。

## 禁止されるWeb独自表現

対応する Data Studio 公式機能が確認されない限り、次を出力しない:

- 任意のアニメーション
- ホバー時のカード変形（Data Studio のツールチップ相当を超えるもの）
- モーダルウィンドウ
- アコーディオン
- ページ内の独自タブ（Data Studio のページナビゲーションに対応付ける場合を除く）
- ドラッグ操作
- 独自検索UI（入力ボックスコントロール `control.input_box.native` に対応付ける場合を除く）
- 自由なツールチップ
- 固定サイドバー（Data Studio のナビゲーション設定 left/tab/top に対応付ける場合を除く）
- 独自のレスポンシブ配置・ブレークポイント
- チャート上への任意のHTML重ね合わせ
- 独自CSSだけで実現したグラデーションや装飾（テーマ設定で定義できる範囲を超えるもの）
- Data Studio に存在しないフィルター操作

## 対応付けのルール

- **ページ切り替え**を表現する場合、Data Studio のページナビゲーションまたはボタン (`control.button.native`) に対応付ける。
- **フィルター操作**を再現する場合、どのコントロールを使うか・どのフィールドへ作用するか・適用範囲（レポート/ページ/グループ）を manifest の `control_scope` に記録する。
- **クロスフィルタリング**（チャートをクリックして他チャートを絞り込む）はネイティブ機能なので表現してよいが、静的モックでは注記で示す。

## 数値の由来表示

HTML内のすべての数値には、次のいずれかの由来を明記する（ビルドスクリプトはバッジとして表示する）:

| provenance 値 | 意味 |
|---|---|
| `verified_real` | 実データから検証済み |
| `anonymized_real` | 匿名化した実データ |
| `verification_sample` | 検証用サンプル |
| `placeholder` | 表示イメージ用の仮値 |

仮値 (`placeholder`) を実データの計算結果のように表示しない。個人情報・機密を含む明細行を埋め込まない。

バッジ表示は**注意が必要な由来のみ**: `verified_real` はデフォルト扱いでバッジなし（完成品らしい見た目を保つ）。`placeholder` / `verification_sample` / `anonymized_real` はバッジが付き、実数でないこと・加工済みであることを閲覧者に警告する。manifest への provenance 宣言自体は従来どおり全部品で必須（検証と引き継ぎのため）。

**チャートには必ず実データ系列を渡す。** bar / time_series / line は `sample_values` に系列を書くと実際の比率で描画される。系列が無いとダミー波形（全チャートが同じ形）になり、モックとして数値の偏りが伝わらない。集計済みの値（匿名化・丸め可）を必ず入れること:

```json
"sample_values": { "provenance": "verified_real",
  "categories": ["SKU-002", "SKU-007", "SKU-001"], "values": [38, 12, 0] }   // bar
"sample_values": { "provenance": "verified_real",
  "points": [["W14", 2], ["W15", 5], ["W16", 9]] }                            // time_series/line
```

横棒 (`categories` あり) では系列値ラベルが自動で付き、直接ラベリング（凡例回避）の規範に沿う。

**表示名 (`label`)**: ディメンション/指標に `{"field": "pullRequestCreatedAt", "label": "PR作成日"}` と書くと、テーブル見出し等にフィールド名でなく表示名が使われる。Data Studio 実装ではフィールドチップの編集ポップオーバー「表示名」に対応（チャート単位・静的テキスト。実機確認済み）。as-built 再現では実物の列名と一致させるために必須。

## シリーズの色 (`color` 仕様)

各チャート部品に `color` を指定できる。指定しなければ単色（アクセント1色）:

```json
"color": { "mode": "single" }                                     // 既定。単一指標のカテゴリ比較はこれ
"color": { "mode": "dimension_values",
           "map": { "東京DC": "#3d6fb4", "大阪DC": "#d9822b" } }   // エンティティ識別: 値→色の固定マップ
"color": { "mode": "dimension_values", "focus": "SKU-002" }       // 注目誘導: focus のみアクセント、他はグレー
```

- **`series_order` は禁止**（バリデータがエラーにする）。フィルタで並びが変わると同じエンティティの色が変わるため。Data Studio 実装時も必ず「Dimension values」+ ディメンション値カラーマップ（レポートレベル）を使う
- **同じエンティティは全チャートで同じ色**。map の値が部品間で矛盾するとバリデータがエラーにする（IBCS UNIFY）
- カラーマップは最大6色。超える分は「その他」へ畳むかチャートを分ける
- 複数シリーズの折れ線は `sample_values.series: [{"name": "東京DC", "points": [["W14", 3], ...]}]` 形式。凡例ではなく線の終端に直接ラベルが付く
- Gate 11 の引き継ぎでは、カラーマップを「レポートレベルのディメンション値カラーマップとして設定」と明記する

## 見た目の指針

- Data Studio の既定テーマに寄せる: 白背景、控えめな枠線、Roboto系のシステムフォント、チャートヘッダー（タイトル + 右上のオプションアイコンの位置）。
- フォント・色は manifest の `style` に書かれ、かつテーマ/スタイル設定で再現可能なものだけを使う。
- freeform モックは固定キャンバス（manifest の `canvas` 設定）で描き、responsive モックは12列グリッドのセクション積み上げで描く。
