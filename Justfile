host := `hostname`

# レシピ一覧を表示する
default:
    @just --list

# 解法ページを生成する
gen:
    uv run python scripts/gen_docs.py

# 解法ページとベンチマークページを組み立てる
doc: gen
    uv run zensical build --clean
    uv run python scripts/gen_bench.py

# サイトをローカルで確認する (http://<ホスト名>:7000)
doc-serve: gen
    uv run zensical serve -a 0.0.0.0:7000 --external-origin http://{{host}}:7000

# 全モデルの動作確認. 例: just smoke linear1_cpsat --time-limit 30
smoke *args:
    uv run python scripts/smoke.py {{args}}

# インスタンスを生成する (既存のファイルは上書きしない). 例: just gen-instances --stats
gen-instances *args:
    uv run python scripts/generate_instances.py {{args}}

# ベンチマーク. 例: just bench --dry-run
bench *args:
    uv run python bench/run.py {{args}}
