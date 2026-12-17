"""SCSP モデルのベンチマークを実行し, 結果を JSONL に追記する.

1 回の実行 (モデル, インスタンス, seed) ごとに別プロセスを立ち上げて解く.
ソルバー同士の干渉や, 途中で落ちた実行の影響を他に持ち込まないため.
既に結果がある組は飛ばすので, 中断しても同じコマンドで再開できる.

使い方:
    uv run python bench/run.py --dry-run                         # 何を何回回すかだけ表示
    uv run python bench/run.py                                   # 全モデル × 全インスタンス
    uv run python bench/run.py -m linear1_cpsat -m didp -i 'uniform_q26*' --seeds 3
"""

import argparse
import datetime
import fnmatch
import importlib.metadata
import json
import math
import platform
import socket
import subprocess
import sys
import time
import typing
from pathlib import Path

import scsp
from scsp import registry

RESULT_PREFIX = "@@RESULT@@ "

# 主表に載せるインスタンス (README のベンチマーク表の 9 列).
MAIN_INSTANCES = [
    "uniform_q26n004k015-025.txt",
    "uniform_q26n008k015-025.txt",
    "uniform_q26n016k015-025.txt",
    "uniform_q05n010k010-010.txt",
    "uniform_q05n050k010-010.txt",
    "nucleotide_n010k010.txt",
    "nucleotide_n050k050.txt",
    "protein_n010k010.txt",
    "protein_n050k050.txt",
]

# 規模的に回しても意味がない (メモリ不足・モデル構築が終わらない) 組み合わせ.
# 旧ベンチマーク表で「-」だったものと, それと同等以上に重い定式化.
_LARGE = {
    "uniform_q26n016k015-025.txt",
    "uniform_q05n050k010-010.txt",
    "nucleotide_n050k050.txt",
    "protein_n050k050.txt",
}
_HUGE = {"nucleotide_n050k050.txt", "protein_n050k050.txt"}
EXCLUDE: dict[str, set[str]] = {
    "dp": set(MAIN_INSTANCES) - {"uniform_q26n004k015-025.txt"},
    "linear1_scip": _LARGE,
    "linear1_highs": _LARGE,
    "linear2_scip": _LARGE,
    "linear2_highs": _LARGE,
    "linear2_cpsat": _LARGE,
    "linear1_cpsat": _HUGE,
    "linear1_hexaly": _HUGE,
    "automaton_cpsat": _HUGE,
    "tsp_cpsat": _HUGE,
    "tsp_hexaly": _HUGE,
    "didp_scs3": _LARGE,
}
ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "bench" / "results"


# ---------------------------------------------------------------------------
# ワーカー: 1 実行だけ解いて結果を 1 行の JSON で標準出力に書く
# ---------------------------------------------------------------------------


def worker(job: dict) -> None:
    instance = scsp.example.load(job["instance"])
    model = getattr(scsp.model, job["model"]).Model(instance)
    start = time.monotonic()
    solution = model.solve(
        time_limit=job["time_limit"],
        log=False,
        seed=job["seed"],
        threads=job["threads"],
    )
    elapsed = time.monotonic() - start

    feasible = solution is not None and scsp.util.is_feasible(instance, solution)
    length = len(solution) if solution is not None else None
    bound = float(getattr(model, "best_bound", 0.0) or 0.0)
    inner_bound = getattr(model, "inner_bound", None)
    result = {
        "length": length if feasible else None,
        "bound": bound,
        "inner_bound": inner_bound,
        "optimal": feasible
        and length is not None
        and math.ceil(bound - 1e-6) >= length,
        "status": "ok"
        if feasible
        else ("infeasible" if solution is not None else "no_solution"),
        "time": round(elapsed, 3),
    }
    print(RESULT_PREFIX + json.dumps(result), flush=True)


# ---------------------------------------------------------------------------
# 親: 実行計画を作り, ワーカーを順に起動して結果を保存する
# ---------------------------------------------------------------------------


def git_commit() -> str:
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "src"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        ).stdout
        return sha + ("-dirty" if dirty.strip() else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def cpu_name() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"


def memory_gib() -> float | None:
    """搭載メモリ (GiB). /proc/meminfo の MemTotal から求める."""
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                return round(int(line.split()[1]) / 1024**2, 1)
    except OSError:
        pass
    return None


def solver_version(model_name: str) -> str | None:
    extra = registry.MODELS[model_name].extra
    if extra is None:
        return None
    try:
        # 6 つのソルバーはどれも import 名と配布名が同じ.
        return importlib.metadata.version(registry.EXTRA_MODULES[extra])
    except importlib.metadata.PackageNotFoundError:
        return None


def job_key(job: dict) -> tuple:
    return (
        job["model"],
        job["instance"],
        job["seed"],
        job["time_limit"],
        job["threads"],
    )


def load_done(path: Path) -> set[tuple]:
    if not path.exists():
        return set()
    done = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            done.add(job_key(json.loads(line)))
    return done


def run_job(job: dict, timeout: float) -> dict:
    cmd = [sys.executable, __file__, "--worker", json.dumps(job)]
    start = time.monotonic()
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired:
        return {
            "length": None,
            "bound": None,
            "optimal": False,
            "status": "timeout",
            "time": round(time.monotonic() - start, 3),
        }
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith(RESULT_PREFIX):
            return json.loads(line[len(RESULT_PREFIX) :])
    tail = (proc.stderr or proc.stdout).strip().splitlines()[-5:]
    return {
        "length": None,
        "bound": None,
        "optimal": False,
        "status": f"error (exit {proc.returncode})",
        "error": "\n".join(tail),
        "time": round(time.monotonic() - start, 3),
    }


def main() -> None:
    all_instances = list(typing.get_args(scsp.example.ExampleFileName))

    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "-m", "--model", action="append", help="対象モデル (複数可, 省略時は全モデル)"
    )
    parser.add_argument(
        "-i",
        "--instance",
        action="append",
        help="対象インスタンス (glob 可, 複数可, 省略時は MAIN_INSTANCES)",
    )
    parser.add_argument(
        "--no-exclude", action="store_true", help="EXCLUDE の組み合わせも実行する"
    )
    parser.add_argument("--time-limit", type=int, default=60)
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument(
        "--seeds",
        type=int,
        default=3,
        help="stochastic なモデルの seed 数 (決定的なモデルは常に 1)",
    )
    parser.add_argument(
        "--machine", default=socket.gethostname(), help="結果の保存先ディレクトリ名"
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--worker", help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.worker:
        worker(json.loads(args.worker))
        return

    models = args.model or list(registry.MODELS)
    unknown = [m for m in models if m not in registry.MODELS]
    if unknown:
        raise SystemExit(f"不明なモデル: {unknown}")
    if args.instance:
        instances = [
            i
            for i in all_instances
            if any(fnmatch.fnmatch(i, p) for p in args.instance)
        ]
    else:
        instances = MAIN_INSTANCES

    out_dir = RESULTS_DIR / args.machine
    meta = {
        "machine": args.machine,
        "cpu": cpu_name(),
        "memory_gib": memory_gib(),
        "python": platform.python_version(),
        "commit": git_commit(),
    }

    plan: list[tuple[Path, dict]] = []
    skipped_unavailable = []
    for model in models:
        if not registry.is_available(model):
            skipped_unavailable.append(model)
            continue
        info = registry.MODELS[model]
        seeds = range(args.seeds) if info.stochastic else range(1)
        path = out_dir / f"{model}.jsonl"
        done = load_done(path)
        for instance in instances:
            if not args.no_exclude and instance in EXCLUDE.get(model, set()):
                continue
            for seed in seeds:
                job = {
                    "model": model,
                    "instance": instance,
                    "seed": seed,
                    "time_limit": args.time_limit,
                    "threads": args.threads,
                }
                if job_key(job) not in done:
                    plan.append((path, job))

    if skipped_unavailable:
        print(f"ソルバー未導入のためスキップ: {', '.join(skipped_unavailable)}")
    n_limited = sum(1 for _, j in plan if registry.MODELS[j["model"]].stochastic)
    print(
        f"実行予定: {len(plan)} 回 (うち時間制限まで回りうるもの {n_limited} 回, "
        f"最大でおよそ {n_limited * args.time_limit / 3600:.1f} 時間)"
    )
    print(f"保存先: {out_dir.relative_to(ROOT)}/<model>.jsonl")
    if args.dry_run:
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    timeout = args.time_limit * 3 + 120  # 時間制限を守らない実行の打ち切り
    for idx, (path, job) in enumerate(plan, 1):
        print(
            f"[{idx}/{len(plan)}] {job['model']} {job['instance']} seed={job['seed']} ... ",
            end="",
            flush=True,
        )
        result = run_job(job, timeout)
        record = {
            **job,
            **result,
            **meta,
            "solver_version": solver_version(job["model"]),
            "date": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        mark = "*" if result.get("optimal") else ""
        print(
            f"{result['status']} length={result.get('length')}{mark} bound={result.get('bound')} ({result['time']:.1f}s)"
        )


if __name__ == "__main__":
    main()
