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

has_pixi_manifest=false
if [[ -f pixi.toml ]]; then
  has_pixi_manifest=true
elif [[ -f pyproject.toml ]] && grep -q '^\[tool\.pixi' pyproject.toml; then
  has_pixi_manifest=true
fi

if [[ "$has_pixi_manifest" == true ]]; then
  PIXI_BIN="${PIXI:-pixi}"
  export PIXI_CACHE_DIR="${PIXI_CACHE_DIR:-$PWD/.pixi-cache}"
  if ! command -v "$PIXI_BIN" >/dev/null 2>&1; then
    echo "pixi not found; install it or set PIXI=/path/to/pixi" >&2
    exit 1
  fi
  "$PIXI_BIN" install
  if [[ -d src || -d tests ]]; then
    "$PIXI_BIN" run check
    echo "code checks ok"
  else
    echo "pixi env ready; code not scaffolded yet (F003)"
  fi
else
  echo "pixi manifest not initialized yet (F003); skipped pixi/ruff/pytest"
fi
