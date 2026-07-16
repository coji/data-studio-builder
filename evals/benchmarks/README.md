# data-studio-builder ベンチマーク履歴

| Iteration | Date | Pass Rate (with skill) | Pass Rate (baseline) | Avg Tokens (with) | Avg Duration (with) |
|-----------|------|------------------------|----------------------|-------------------|---------------------|
| 2 | 2026-07-16 | 100% (22/22) | 27% ± 18% | 90,126 | 429s |

- Iteration 2 はパイプライン検証 (data-pipeline.json / validate_pipeline.py)・細粒度チャート制約 (chart-constraints.json)・スコアカード0ディメンション修正を含むバージョン。
- テストケース: CSV代替入力のゲート順守 / Web独自表現の拒否 / URLのみのBLOCKED処理 / 2タブ→ブレンド→達成率のパイプライン設計。
- ベースラインはスキルなしの素の Claude。時間・トークン増はゲート成果物と検証実行のコスト。
