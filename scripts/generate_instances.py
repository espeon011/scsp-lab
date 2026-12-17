"""ベンチマーク用インスタンスを生成して src/scsp/example に保存する.

使い方:
    uv run python scripts/generate_instances.py           # まだ無いファイルだけ作る
    uv run python scripts/generate_instances.py --force   # 既存のファイルも作り直す
    uv run python scripts/generate_instances.py --stats   # NCBI データの重複数を表示

インスタンスは 3 種類ある.

- uniform: 先頭 q 文字の文字種から一様ランダムに文字を選んで並べる. seed 固定で再現できる.
- nucleotide / protein: NCBI Virus から取得した実際の配列 (scripts/ncbi/) を先頭 k 文字で切り,
  重複を除いて先頭 n 本を使う. 取得方法は scripts/ncbi/README.md を参照.

注意: 既存の nucleotide / protein のインスタンスは, 重複除去に set を使っていた旧版
(notebooks/data/generate.py) で作ったもので, 選ばれる配列が Python のハッシュの乱数に
依存していたため再現できない. この版は出現順を保つ dict.fromkeys に直したので再現できるが,
選ばれる配列は旧版と異なる. ベンチマーク結果との対応を保つため, 既定では既存のファイルを上書きしない.
"""

import argparse
import functools
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from scsp import util  # noqa: E402

OUT_DIR = ROOT / "src" / "scsp" / "example"
NCBI_DIR = Path(__file__).resolve().parent / "ncbi"
NUCLEOTIDE_FASTA = NCBI_DIR / "nucleotide_sequences_20250824_7758219.fasta"
PROTEIN_FASTA = NCBI_DIR / "protein_sequences_20250824_5673972.fasta"

UNIFORM = [
    # (q, n, k_min, k_max)
    *[(26, n, 15, 25) for n in (2, 4, 8, 16, 32, 64)],
    *[(5, n, 10, 10) for n in (10, 50, 100, 500)],
    *[(5, n, 20, 20) for n in (10, 50, 100, 500)],
]
NCBI = [
    # (n, k)
    (5, 10), (10, 10), (50, 10),
    (10, 50), (50, 50), (100, 50),
    (50, 100), (100, 100),
    (100, 500),
]  # fmt: skip


def gen_uniform(q: int, n: int, k_min: int, k_max: int, seed: int = 0) -> list[str]:
    """先頭 q 文字の文字種から一様ランダムに長さ k_min 以上 k_max 以下の文字列を n 本作る.

    低確率で全く同じ文字列が生成される可能性があることに注意.
    """
    assert 1 <= q <= 94
    assert n >= 1
    assert 1 <= k_min <= k_max

    characters = string.ascii_letters + string.digits + string.punctuation
    rng = random.Random(seed)
    instance = []
    for _ in range(n):
        k = rng.randint(k_min, k_max)
        instance.append("".join(rng.choices(characters[:q], k=k)))
    return instance


@functools.cache
def read_fasta(path: Path) -> tuple[str, ...]:
    """FASTA ファイルから配列を読む. 配列どうしは空行で区切られている前提."""
    sequences = []
    seq = ""
    started = False
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        if line[0] == "\n":
            started = False
            sequences.append(seq)
            seq = ""
        elif line[0] == ">":
            started = True
        elif started:
            seq += line.strip()
    return tuple(sequences)


def gen_ncbi(path: Path, n: int, k: int, ambiguous: str) -> list[str]:
    """配列を先頭 k 文字で切って重複を除き, 先頭 n 本を返す. ambiguous の文字は取り除く."""
    assert 1 <= n <= 1000
    assert k >= 1

    # set ではなく dict.fromkeys で重複を除き, 出現順を保つ (実行ごとに結果が変わらないように).
    unique = list(dict.fromkeys(s[:k] for s in read_fasta(path)))
    assert n <= len(unique)
    return [s.replace(ambiguous, "")[:k] for s in unique[:n]]


def jobs():
    """(ファイル名, インスタンスを作る関数) を並べる."""
    for q, n, k_min, k_max in UNIFORM:
        name = f"uniform_q{q:0>2}n{n:0>3}k{k_min:0>3}-{k_max:0>3}.txt"
        yield name, functools.partial(gen_uniform, q, n, k_min, k_max)
    for n, k in NCBI:
        yield (
            f"nucleotide_n{n:0>3}k{k:0>3}.txt",
            functools.partial(gen_ncbi, NUCLEOTIDE_FASTA, n, k, "N"),
        )
    for n, k in NCBI:
        yield (
            f"protein_n{n:0>3}k{k:0>3}.txt",
            functools.partial(gen_ncbi, PROTEIN_FASTA, n, k, "X"),
        )


def print_stats() -> None:
    for label, path in [("nucleotide", NUCLEOTIDE_FASTA), ("protein", PROTEIN_FASTA)]:
        sequences = set(read_fasta(path))
        print(f"{label}: unique {len(sequences)}")
        for k in (10, 50, 100, 500):
            print(f"  cut to length {k}: unique {len({s[:k] for s in sequences})}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--force", action="store_true", help="既存のファイルも作り直す")
    parser.add_argument(
        "--stats", action="store_true", help="NCBI データの重複数を表示する"
    )
    args = parser.parse_args()

    if args.stats:
        print_stats()
        return

    for name, generate in jobs():
        path = OUT_DIR / name
        if path.exists() and not args.force:
            print(f"skip   {name} (Already exists)")
            continue
        util.save(generate(), path)
        print(f"write  {name}")


if __name__ == "__main__":
    main()
