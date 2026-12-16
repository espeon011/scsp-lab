host := `hostname`

# レシピ一覧を表示する
default:
    @just --list

# 解法ページを生成する
gen:
    uv run python scripts/gen_docs.py

# サイトをビルドする
doc: gen
    uv run zensical build --clean

# サイトをローカルで確認する (http://<ホスト名>:8000)
doc-serve: gen
    uv run zensical serve -a 0.0.0.0:8000 --external-origin http://{{host}}:8000

# 全モデルの動作確認. 例: just smoke linear1_cpsat --time-limit 30
smoke *args:
    uv run python scripts/smoke.py {{args}}

# ベンチマーク. 例: just bench --dry-run
bench *args:
    uv run python bench/run.py {{args}}
