#! /usr/bin/env sh
ORIGIN="${MARIMO_ORIGIN:-http://$(hostname):2718}"
MARIMO_OPTS="--headless --host 0.0.0.0 --sandbox --no-token --allow-origins $ORIGIN"

if [ $# -eq 0 ]; then
  NOTEBOOK_DIR="notebooks"
  uv run marimo edit $MARIMO_OPTS "$NOTEBOOK_DIR/$(tv files $NOTEBOOK_DIR)"
else
  uv run marimo edit $MARIMO_OPTS "$1"
fi
