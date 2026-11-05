#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

required=(
  "AGENTS.md"
  "docs/PLAN.md"
  "docs/product/prd.md"
  "docs/domain/pgx.md"
  "docs/domain/vcf-input.md"
  "feature_list.json"
  "progress.md"
  "session-handoff.md"
)

for f in "${required[@]}"; do
  if [[ ! -s "$f" ]]; then
    echo "missing or empty: $f" >&2
    exit 1
  fi
done

echo "docs ok"

if [[ -f pyproject.toml ]]; then
  UV_BIN="${UV:-uv}"
  if ! command -v "$UV_BIN" >/dev/null 2>&1; then
    echo "uv not found; set UV=/path/to/uv" >&2
    exit 1
  fi
  "$UV_BIN" sync --extra star --extra dev --extra postgres
  "$UV_BIN" run ruff check .
  "$UV_BIN" run ruff format --check .
  "$UV_BIN" run pytest -q
  echo "code checks ok"
else
  echo "code scaffold not initialized yet (F003); skipped uv/ruff/pytest"
fi
