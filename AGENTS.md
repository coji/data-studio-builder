# AGENTS.md

このリポジトリは [`data-studio-builder`](./skills/data-studio-builder/SKILL.md) という Agent Skill を配布するためのものです。
スキル本体は `skills/data-studio-builder/` にあり、`SKILL.md` と `references/`・`scripts/`・`assets/`・`library/` で構成されます。

## このスキルについて

Google Data Studio（旧 Looker Studio）のダッシュボードを、Googleスプレッドシートを起点に設計・構築するスキルです。「データ確認 → 実現可能性監査 → HTMLモックを一発提示 → モックを叩き台に議論・承認 → 実装引き継ぎ → 実装後検証」という12ゲートのワークフローで進めます。

設計は3つの不変条件に貫かれています。

- **実データを見ずに提案しない**: 列・型・欠損・分布を確認してから可視化を決める
- **HTMLは手書きせずマニフェストから生成する**: モックは `scripts/build_mock_from_manifest.py` の出力のみ。手で書くと Data Studio にない表現が混ざる
- **カタログにない表現を出さない**: 使ってよいのは `references/data-studio-native-capabilities.json` に登録された公式ドキュメント裏付きのネイティブ機能だけ。「HTMLで書けた」ことは「Data Studio で作れる」ことの証拠にならない

ユーザーへの質問は最小限です。依頼を受けたらまず目的の仮説を立ててモックを一発で出し、議論はモックの上で行います（ドラフトファースト）。

詳しい工程は [`SKILL.md`](./skills/data-studio-builder/SKILL.md)、ユースケース別の進め方は [`references/workflows.md`](./skills/data-studio-builder/references/workflows.md) を参照してください。

## openskills 経由で読み込む場合

```bash
npx openskills install coji/data-studio-builder
npx openskills sync
```

## 開発

- 配布前の健全性チェック: `dev/check-skill.sh`（同梱JSONの構文、スクリプトの構文、frontmatter、バージョン一致）
- コミット時に自動で回す場合: `git config core.hooksPath .githooks`
- 評価: `evals/` に評価用のプロンプトとベンチマーク結果があります

## 変更するときの注意

- `references/data-studio-native-capabilities.json` に機能を追加するときは、先に `source_claims` へ公式ドキュメントのURLを足し、`uv run scripts/sync_reference_library.py` で `library/` に取り込んでから、その内容を根拠として引用します。裏付けのない機能をカタログに入れないでください
- `library/` と `references/chart-constraints.json` は生成物です。手で編集せず、同期・再生成スクリプトを通してください
- バージョンを上げるときは `.claude-plugin/plugin.json` と `.claude-plugin/marketplace.json` の両方を同じ値にします（`dev/check-skill.sh` が一致を検査します）
