"""全モデルを小さいインスタンスで 1 回ずつ解き, 解が実行可能かを確認する.

全モデルを 1 つのプロセスで順に解くので, ソルバー同士の共有ライブラリの
衝突 (以前の ortools と highspy のような) もここで検出できる.

使い方:
    uv run python scripts/smoke.py                       # 全モデル
    uv run python scripts/smoke.py linear1_highs linear1_cpsat
    uv run python scripts/smoke.py --instance uniform_q26n004k015-025.txt --time-limit 30
"""

import argparse
import importlib.metadata
import time
import traceback

import scsp
from scsp import registry

SOLVER_PACKAGES = ["ortools", "highspy", "hexaly", "pyscipopt", "pychoco", "didppy"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="*", help="省略時は全モデル")
    parser.add_argument("--instance", default="nucleotide_n005k010.txt")
    parser.add_argument("--time-limit", type=int, default=10)
    parser.add_argument("--log", action="store_true")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--threads", type=int, default=None)
    args = parser.parse_args()

    for pkg in SOLVER_PACKAGES:
        try:
            print(f"{pkg:10s} {importlib.metadata.version(pkg)}")
        except importlib.metadata.PackageNotFoundError:
            print(f"{pkg:10s} (not installed)")
    print()

    mismatch = set(scsp.model.__all__) ^ set(registry.MODELS)
    if mismatch:
        raise SystemExit(f"registry と model の一覧が一致しません: {sorted(mismatch)}")
    names = args.models or scsp.model.__all__
    instance = scsp.example.load(args.instance)
    print(f"instance: {args.instance} ({len(instance)} strings)\n")

    results: list[tuple[str, str, int | None, float | None, float]] = []
    for name in names:
        print(f"=== {name} ===", flush=True)
        if not registry.is_available(name):
            results.append((name, "SKIP", None, None, 0.0))
            continue
        start = time.monotonic()
        try:
            model = getattr(scsp.model, name).Model(instance)
            solution = model.solve(
                time_limit=args.time_limit,
                log=args.log,
                seed=args.seed,
                threads=args.threads,
            )
            elapsed = time.monotonic() - start
            if solution is None:
                status = "NO SOLUTION"
            elif scsp.util.is_feasible(instance, solution):
                status = "OK"
            else:
                status = "INFEASIBLE"
            length = len(solution) if solution is not None else None
            results.append((name, status, length, model.best_bound, elapsed))
        except Exception:  # noqa: BLE001 落ちても記録して次のモデルへ進む
            traceback.print_exc()
            results.append((name, "ERROR", None, None, time.monotonic() - start))

    print()
    print(f"{'model':20s} {'status':12s} {'length':>6s} {'bound':>8s} {'time':>7s}")
    for name, status, length, bound, elapsed in results:
        bound_str = f"{bound:.1f}" if bound is not None else "-"
        print(
            f"{name:20s} {status:12s} {length or '-'!s:>6s} {bound_str:>8s} {elapsed:6.1f}s"
        )

    failed = [r[0] for r in results if r[1] not in {"OK", "SKIP"}]
    if failed:
        raise SystemExit(f"\n失敗: {', '.join(failed)}")
    print("\nすべて OK")


if __name__ == "__main__":
    main()
