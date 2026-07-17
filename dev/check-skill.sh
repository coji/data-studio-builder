#!/usr/bin/env bash
# 配布前の健全性チェック。同梱JSON(カタログ・表現可能性・制約・テンプレート)が
# 壊れていないか、スクリプトが構文エラーなく読めるかを見る。
# リリース(.skill zip のビルド)前に GitHub Actions から実行される。

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL_DIR="${REPO_ROOT}/skills/data-studio-builder"

fail=0

echo "==> JSON の構文チェック"
while IFS= read -r -d '' f; do
  if ! python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$f" 2>/dev/null; then
    echo "  FAIL: ${f#"${REPO_ROOT}/"}"
    fail=1
  fi
done < <(find "${SKILL_DIR}" "${REPO_ROOT}/.claude-plugin" -name '*.json' -print0)

echo "==> Python スクリプトの構文チェック"
if ! python3 -m compileall -q "${SKILL_DIR}/scripts" > /dev/null; then
  echo "  FAIL: scripts/ に構文エラー"
  fail=1
fi

echo "==> SKILL.md の frontmatter"
if ! head -1 "${SKILL_DIR}/SKILL.md" | grep -q '^---$'; then
  echo "  FAIL: SKILL.md に frontmatter がない"
  fail=1
fi
for key in name description; do
  if ! grep -q "^${key}:" "${SKILL_DIR}/SKILL.md"; then
    echo "  FAIL: SKILL.md の frontmatter に ${key} がない"
    fail=1
  fi
done

echo "==> バージョンの一致"
plugin_v=$(python3 -c "import json;print(json.load(open('${REPO_ROOT}/.claude-plugin/plugin.json'))['version'])")
market_v=$(python3 -c "import json;print(json.load(open('${REPO_ROOT}/.claude-plugin/marketplace.json'))['plugins'][0]['version'])")
if [ "${plugin_v}" != "${market_v}" ]; then
  echo "  FAIL: plugin.json (${plugin_v}) と marketplace.json (${market_v}) のバージョンが違う"
  fail=1
fi

if [ "${fail}" -eq 0 ]; then
  echo "OK (version ${plugin_v})"
else
  echo "チェックに失敗しました"
fi
exit "${fail}"
