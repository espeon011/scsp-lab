"""bench/results の JSONL を集計して, サイトのベンチマークページを生成する.

出力: docs/benchmark.md

使い方:
    uv run python scripts/gen_bench.py                      # 結果のマシンが 1 台ならそれを使う
    uv run python scripts/gen_bench.py --machine alhaitham  # マシンを指定
"""

import argparse
import re
import sys
from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "bench"))

from run import MAIN_INSTANCES  # ty: ignore # pyrefly: ignore

from scsp import registry

RESULTS_DIR = ROOT / "bench" / "results"
OUT = ROOT / "docs" / "benchmark.md"

NOTES = [
    "パラメータを持つアルゴリズムは既定値で実行した.",
    "    - `ibs_scs`: $\\beta = 100$, $\\kappa = 7$.",
    "    - `ael`: $\\beta = 100$, $\\kappa = 7$, $\\gamma = 20$.",
    "    - `la_sh`, `la_sw`: $m = 3$, $l = 1$.",
    "    - `dr`: Deposition, Reduction の両プロセスとも $(3, 1)$-LA-SH.",
]


def load(machine: str | None) -> pl.DataFrame:
    machines = sorted(d.name for d in RESULTS_DIR.iterdir() if d.is_dir())
    if machine is None:
        if len(machines) != 1:
            raise SystemExit(f"--machine で選んでください: {machines}")
        machine = machines[0]
    files = sorted((RESULTS_DIR / machine).glob("*.jsonl"))
    if not files:
        raise SystemExit(f"{RESULTS_DIR / machine} に結果がありません")
    # ファイルごとに列が多少違っても (error 列など) 縦に結合できるようにする.
    df = pl.concat([pl.read_ndjson(f) for f in files], how="diagonal_relaxed")
    return df.filter(pl.col("instance").is_in(MAIN_INSTANCES))


def instance_header(name: str) -> str:
    """インスタンス名から表の見出し (種類とパラメータ) を作る."""
    stem = name.removesuffix(".txt")
    if m := re.fullmatch(r"uniform_q(\d+)n(\d+)k(\d+)-(\d+)", stem):
        q, n, k1, k2 = (int(x) for x in m.groups())
        k = f"$k={k1}$" if k1 == k2 else f"${k1} \\leq k \\leq {k2}$"
        return f"UNIFORM <br> $q={q}$ <br> {k} <br> $n={n}$"
    if m := re.fullmatch(r"(nucleotide|protein)_n(\d+)k(\d+)", stem):
        kind, n, k = m.group(1).upper(), int(m.group(2)), int(m.group(3))
        return f"{kind} <br> $k={k}$ <br> $n={n}$"
    return stem


def summarize(df: pl.DataFrame) -> pl.DataFrame:
    """(モデル, インスタンス) ごとに seed をまとめる."""
    return df.group_by("model", "instance").agg(
        pl.len().alias("runs"),
        pl.col("length").drop_nulls().len().alias("solved"),
        pl.col("length").median().alias("median"),
        pl.col("length").min().alias("min"),
        pl.col("length").max().alias("max"),
        pl.col("optimal").all().alias("all_optimal"),
        pl.col("time").median().alias("time"),
    )


def fmt_length(value: float) -> str:
    # 中央値は seed 数が偶数のとき .5 になりうる.
    return f"{value:g}"


def main_table(summary: pl.DataFrame) -> list[str]:
    # インスタンスごとの最良の中央値. 表で太字にする.
    best = dict(summary.group_by("instance").agg(pl.col("median").min()).iter_rows())
    cells = {(r["model"], r["instance"]): r for r in summary.iter_rows(named=True)}

    header = (
        "| モデル | " + " | ".join(instance_header(i) for i in MAIN_INSTANCES) + " |"
    )
    lines = [header, "| :--- |" + " ---: |" * len(MAIN_INSTANCES)]
    for model in registry.MODELS:
        if not any((model, i) in cells for i in MAIN_INSTANCES):
            continue
        row = [f"[{model}](models/{model}.md)"]
        for inst in MAIN_INSTANCES:
            r = cells.get((model, inst))
            if r is None:
                row.append("-")
                continue
            if r["solved"] == 0:
                row.append("解なし")
                continue
            text = fmt_length(r["median"])
            if r["all_optimal"]:
                text += "*"
            if r["median"] == best[inst]:
                text = f"**{text}** 🥇"
            if r["solved"] < r["runs"]:
                text += " †"
            row.append(text)
        lines.append("| " + " | ".join(row) + " |")
    return lines


def spread_table(summary: pl.DataFrame) -> list[str]:
    stochastic = [m for m, info in registry.MODELS.items() if info.stochastic]
    cells = {(r["model"], r["instance"]): r for r in summary.iter_rows(named=True)}
    header = (
        "| モデル | " + " | ".join(instance_header(i) for i in MAIN_INSTANCES) + " |"
    )
    lines = [header, "| :--- |" + " :---: |" * len(MAIN_INSTANCES)]
    for model in stochastic:
        if not any((model, i) in cells for i in MAIN_INSTANCES):
            continue
        row = [f"[{model}](models/{model}.md)"]
        for inst in MAIN_INSTANCES:
            r = cells.get((model, inst))
            if r is None:
                row.append("-")
            elif r["solved"] == 0:
                row.append("解なし")
            elif r["min"] == r["max"]:
                row.append(f"{r['min']}")
            else:
                row.append(f"{r['min']} – {r['max']}")
        lines.append("| " + " | ".join(row) + " |")
    return lines


def bounds_table(df: pl.DataFrame) -> list[str]:
    per_inst = df.group_by("instance").agg(
        pl.col("length").min().alias("best"),
        pl.col("bound").max().alias("bound"),
        pl.col("optimal").any().alias("proved"),
    )
    rows = {r["instance"]: r for r in per_inst.iter_rows(named=True)}
    lines = [
        "| インスタンス | 最良解 | 最良下界 | 最適性の証明 |",
        "| :--- | ---: | ---: | :---: |",
    ]
    for inst in MAIN_INSTANCES:
        r = rows[inst]
        bound = f"{r['bound']:g}" if r["bound"] else "-"
        proved = "✓" if r["proved"] else ""
        name = instance_header(inst).replace(" <br> ", " ")
        lines.append(f"| {name} | {r['best']} | {bound} | {proved} |")
    return lines


def conditions(df: pl.DataFrame) -> list[str]:
    def uniq(col: str) -> str:
        return ", ".join(
            str(v) for v in df.get_column(col).drop_nulls().unique().sort().to_list()
        )

    versions = (
        df.filter(pl.col("solver_version").is_not_null())
        .with_columns(
            pl.col("model")
            .map_elements(lambda m: registry.MODELS[m].extra, return_dtype=pl.String)
            .alias("extra")
        )
        .group_by("extra")
        .agg(pl.col("solver_version").unique().sort())
        .sort("extra")
    )
    dates = df.get_column("date").str.slice(0, 10)
    lines = [f"- CPU: {uniq('cpu')}"]
    if "memory_gib" in df.columns:
        lines.append(f"- メモリ: {uniq('memory_gib')} GiB")
    lines += [
        f"- 時間制限: {uniq('time_limit')} 秒, スレッド数: {uniq('threads')}",
        "- seed: 確率的なモデルは 3 つ (0, 1, 2), それ以外は 1 つ",
        f"- Python: {uniq('python')}",
        "- ソルバー: "
        + ", ".join(
            f"{registry.EXTRA_LABELS[extra]} {'/'.join(vs)}"
            for extra, vs in versions.iter_rows()
        ),
        f"- 実行日: {dates.min()} – {dates.max()}",
        f"- コミット: {uniq('commit')}",
    ]
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--machine", help="bench/results の下のディレクトリ名")
    args = parser.parse_args()

    df = load(args.machine)
    summary = summarize(df)
    lines = [
        # 表が横に広いので, 左右のサイドバーを隠して本文の幅を広げる.
        "---",
        "hide:",
        "  - toc",
        "---",
        "",
        "# ベンチマーク",
        "",
        "各モデルを主要な 9 インスタンスで実行した結果. 値は得られた共通超配列の長さ (小さいほど良い).",
        "",
        "## 実行条件",
        "",
        *conditions(df),
        "",
        "## 結果",
        "",
        "確率的なモデルは seed ごとの結果の中央値.",
        "",
        *main_table(summary),
        "",
        "- **太字** 🥇: そのインスタンスで最良 (中央値どうしの比較).",
        "- `*`: すべての実行で最適性を証明できた.",
        "- `†`: 一部の seed で時間内に解が見つからなかった. 見つかった seed だけの中央値.",
        "- `-`: 規模的に意味がないため実行していない.",
        "- 解なし: 時間内に解が 1 つも見つからなかった.",
        *[f"- {n}" if not n.startswith(" ") else n for n in NOTES],
        "",
        "## 最良解と下界",
        "",
        "全モデル・全 seed を通しての最良値.",
        "",
        *bounds_table(df),
        "",
        "## seed によるばらつき",
        "",
        "確率的なモデルの, seed ごとの結果の最小値 – 最大値.",
        "",
        *spread_table(summary),
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"generated {OUT.relative_to(ROOT)} ({df.height} runs)")


if __name__ == "__main__":
    main()
