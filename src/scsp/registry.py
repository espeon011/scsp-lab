"""
各モデルのメタデータ (分類・必要なソルバー・性質・文献) の一覧.

ベンチマークの実行条件の決定と, ドキュメントの表の自動生成に使う.
モデルを追加したら `MODELS` にも 1 行追加すること.
"""

import importlib.util
from dataclasses import dataclass, field
from typing import Literal

Construction = Literal["forward", "reduction", "other"]
"""解の構成法. forward: 前から 1 文字ずつ取ってくる, reduction: 大きい解から削減, other: その他."""

Search = Literal["greedy", "beam", "exhaustive", "local"]
"""探索法. greedy: 貪欲, beam: ビームサーチ, exhaustive: 全探索, local: 局所探索 (Hexaly)."""

Extra = Literal["cpsat", "highs", "scip", "choco", "hexaly", "didp", "numba"]

EXTRA_MODULES: dict[Extra, str] = {
    "cpsat": "ortools",
    "highs": "highspy",
    "scip": "pyscipopt",
    "choco": "pychoco",
    "hexaly": "hexaly",
    "didp": "didppy",
    "numba": "numba",
}
"""extra と, それで入る (import 名での) パッケージの対応."""

EXTRA_LABELS: dict[Extra, str] = {
    "cpsat": "CP-SAT",
    "highs": "HiGHS",
    "scip": "SCIP",
    "choco": "Choco",
    "hexaly": "Hexaly",
    "didp": "DIDPPy",
    "numba": "Numba",
}
"""extra の表示名 (サイトの表などで使う)."""


@dataclass(frozen=True)
class ModelInfo:
    title: str
    """一言説明."""
    construction: Construction
    search: tuple[Search, ...]
    """探索法. DIDP (CABS) のように複数に当てはまるものは複数書く."""
    extra: Extra | None = None
    """必要なソルバーの extra. 純 Python なら None."""
    exact: bool = False
    """元の問題の最適解に到達でき, 最適性を証明しうるか.
    探索範囲を制限しているもの (DR_ALPHABET_*) や局所探索は False."""
    stochastic: bool = False
    """同じ入力でも実行ごとに結果が変わりうるか.
    乱数・マルチスレッド・時間制限での打ち切りのいずれかがあれば True.
    True のモデルだけベンチマークを複数 seed で回す."""
    references: tuple[str, ...] = field(default=())
    """`REFERENCES` のキー."""
    requires: tuple[Extra, ...] = field(default=())
    """ソルバー以外に必要な extra (例: numba)."""

    @property
    def extras(self) -> tuple[Extra, ...]:
        """インストールに必要な extra をすべて並べたもの."""
        return ((self.extra,) if self.extra else ()) + self.requires


MODELS: dict[str, ModelInfo] = {
    # --- 純 Python ---
    "dp": ModelInfo(
        "動的計画法",
        "forward",
        ("exhaustive",),
        exact=True,
        references=("timkovskii1989",),
    ),
    "alphabet": ModelInfo(
        "アルファベットアルゴリズム", "other", ("greedy",), references=("barone2001",)
    ),
    "alphabet_reduction": ModelInfo(
        "アルファベットアルゴリズム + 後処理",
        "reduction",
        ("greedy",),
        references=("barone2001",),
    ),
    "mm": ModelInfo(
        "Majority Merge", "forward", ("greedy",), references=("jiang1995",)
    ),
    "wmm": ModelInfo(
        "Weighted Majority Merge", "forward", ("greedy",), references=("branke1998",)
    ),
    "la_sh": ModelInfo(
        "Look-Ahead Sum-Height", "forward", ("greedy",), references=("ning2005",)
    ),
    "la_sw": ModelInfo("Look-Ahead Sum-Weight", "forward", ("greedy",)),
    "dr": ModelInfo(
        "Deposition and Reduction", "reduction", ("greedy",), references=("ning2006",)
    ),
    "ibs_scs": ModelInfo(
        "IBS_SCS",
        "forward",
        ("beam",),
        references=("mousavi2012", "mayerhofer2022"),
    ),
    "ael": ModelInfo(
        "AEL によるビームサーチ",
        "forward",
        ("beam",),
        references=("mayerhofer2022",),
    ),
    "descending": ModelInfo(
        "2 文字列の SCS を長い方から順にマージ", "other", ("greedy",)
    ),
    # --- 整数線形計画 (位置変数) ---
    "linear1_scip": ModelInfo(
        "整数線形計画モデル (SCIP)",
        "other",
        ("exhaustive",),
        "scip",
        exact=True,
        stochastic=True,
    ),
    "linear1_highs": ModelInfo(
        "整数線形計画モデル (HiGHS)",
        "other",
        ("exhaustive",),
        "highs",
        exact=True,
        stochastic=True,
    ),
    "linear1_cpsat": ModelInfo(
        "整数線形計画モデル (CP-SAT)",
        "other",
        ("exhaustive",),
        "cpsat",
        exact=True,
        stochastic=True,
    ),
    "linear1_choco": ModelInfo(
        "整数線形計画モデル (Choco)",
        "other",
        ("exhaustive",),
        "choco",
        exact=True,
        stochastic=True,
    ),
    "linear1_hexaly": ModelInfo(
        "整数線形計画モデル (Hexaly)", "other", ("local",), "hexaly", stochastic=True
    ),
    # --- 整数線形計画 (バイナリ) ---
    "linear2_scip": ModelInfo(
        "MILP バイナリ定式化 (SCIP)",
        "other",
        ("exhaustive",),
        "scip",
        exact=True,
        stochastic=True,
    ),
    "linear2_highs": ModelInfo(
        "MILP バイナリ定式化 (HiGHS)",
        "other",
        ("exhaustive",),
        "highs",
        exact=True,
        stochastic=True,
    ),
    "linear2_cpsat": ModelInfo(
        "MILP バイナリ定式化 (CP-SAT)",
        "other",
        ("exhaustive",),
        "cpsat",
        exact=True,
        stochastic=True,
    ),
    # --- その他の定式化 ---
    "automaton_cpsat": ModelInfo(
        "オートマトン制約 (CP-SAT)",
        "other",
        ("exhaustive",),
        "cpsat",
        exact=True,
        stochastic=True,
    ),
    "tsp_cpsat": ModelInfo(
        "順序制約付き TSP (CP-SAT)",
        "other",
        ("exhaustive",),
        "cpsat",
        exact=True,
        stochastic=True,
    ),
    "tsp_hexaly": ModelInfo(
        "順序制約付き TSP (Hexaly)", "other", ("local",), "hexaly", stochastic=True
    ),
    # --- WMM の重みを最適化 ---
    "wmm_hexaly": ModelInfo(
        "WMM の重みを Hexaly の決定変数に",
        "forward",
        ("local",),
        "hexaly",
        stochastic=True,
    ),
    "wmm_hexaly_init": ModelInfo(
        "WMM_HEXALY で初期重みを WMM と同じに",
        "forward",
        ("local",),
        "hexaly",
        stochastic=True,
    ),
    "wmm_hexaly_numba": ModelInfo(
        "WMM_HEXALY の外部関数を Numba で高速化",
        "forward",
        ("local",),
        "hexaly",
        stochastic=True,
        requires=("numba",),
    ),
    "wmm_hexaly_numba_init": ModelInfo(
        "WMM_HEXALY_NUMBA で初期重みを WMM と同じに",
        "forward",
        ("local",),
        "hexaly",
        stochastic=True,
        requires=("numba",),
    ),
    "wmm_hexaly_cfunc": ModelInfo(
        "WMM_HEXALY の外部関数を C 関数として登録 (実験的)",
        "forward",
        ("local",),
        "hexaly",
        stochastic=True,
        requires=("numba",),
    ),
    "wmm_hexaly_cfunc_init": ModelInfo(
        "WMM_HEXALY_CFUNC で初期重みを WMM と同じに",
        "forward",
        ("local",),
        "hexaly",
        stochastic=True,
        requires=("numba",),
    ),
    # --- DIDP ---
    "didp": ModelInfo(
        "DIDP (CABS)",
        "forward",
        ("beam", "exhaustive"),
        "didp",
        exact=True,
        stochastic=True,
        references=("okaduki_zenn", "okaduki_opt100"),
    ),
    "didp_scs3": ModelInfo(
        "DIDP + 3 文字列 SCS の dual bound",
        "forward",
        ("beam", "exhaustive"),
        "didp",
        exact=True,
        stochastic=True,
    ),
    "didp_charcount": ModelInfo(
        "DIDP + 文字数の dual bound",
        "forward",
        ("beam", "exhaustive"),
        "didp",
        exact=True,
        stochastic=True,
    ),
    # --- アルファベット解からの削減 ---
    "dr_alphabet_cpsat": ModelInfo(
        "アルファベット解から削減 (CP-SAT)",
        "reduction",
        ("exhaustive",),
        "cpsat",
        stochastic=True,
    ),
    "dr_alphabet_choco": ModelInfo(
        "アルファベット解から削減 (Choco)",
        "reduction",
        ("exhaustive",),
        "choco",
        stochastic=True,
    ),
    "dr_alphabet_hexaly": ModelInfo(
        "アルファベット解から削減 (Hexaly)",
        "reduction",
        ("local",),
        "hexaly",
        stochastic=True,
    ),
}


REFERENCES: dict[str, str] = {
    "jiang1995": "Tao Jiang and Ming Li. 1995. On the Approximation of Shortest Common Supersequences and Longest Common Subsequences. SIAM J. Comput. 24, 5, 1122–1139. https://doi.org/10.1137/S009753979223842X",
    "mousavi2012": "Sayyed Rasoul Mousavi, Fateme Bahri, Farzaneh Sadat Tabataba. 2012. An enhanced beam search algorithm for the Shortest Common Supersequence Problem. Engineering Applications of Artificial Intelligence 25, 3, 457–467. https://doi.org/10.1016/j.engappai.2011.08.006",
    "mayerhofer2022": "Jonas Mayerhofer, Markus Kirchweger, Marc Huber, Günther Raidl. 2022. A Beam Search for the Shortest Common Supersequence Problem Guided by an Approximate Expected Length Calculation. In Evolutionary Computation in Combinatorial Optimization (EvoCOP 2022), LNCS 13222, 127–142. https://doi.org/10.34726/3442",
    "barone2001": "Paolo Barone, Paola Bonizzoni, Gianluca Della Vedova, and Giancarlo Mauri. 2001. An approximation algorithm for the shortest common supersequence problem: an experimental analysis. In Proceedings of SAC '01, 56–60. https://doi.org/10.1145/372202.372275",
    "branke1998": "Branke, J., Middendorf, M. & Schneider, F. 1998. Improved heuristics and a genetic algorithm for finding short supersequences. OR Spektrum 20, 39–45. https://doi.org/10.1007/BF01545528",
    "timkovskii1989": "Timkovskii, V.G. 1989. Complexity of common subsequence and supersequence problems and related problems. Cybern Syst Anal 25, 565–580. https://doi.org/10.1007/BF01075212",
    "okaduki_opt100": "https://github.com/okaduki/opt100 (2025-09-09 アクセス)",
    "ning2005": "Ning, K., Choi, K. P., Leong, H. W., & Zhang, L. 2005. A post-processing method for optimizing synthesis strategy for oligonucleotide microarrays. Nucleic Acids Research 33, 17, e144. https://doi.org/10.1093/nar/gni147",
    "okaduki_zenn": "https://zenn.dev/okaduki/articles/7f9a3f3c54bc98 (2025-09-09 アクセス)",
    "ning2006": "Ning, K., Leong, H.W. 2006. Towards a better solution to the shortest common supersequence problem: the deposition and reduction algorithm. BMC Bioinformatics 7 (Suppl 4), S12. https://doi.org/10.1186/1471-2105-7-S4-S12",
}


def is_available(name: str) -> bool:
    """モデル `name` に必要なソルバーがインストールされているか."""
    return all(
        importlib.util.find_spec(EXTRA_MODULES[extra]) is not None
        for extra in MODELS[name].extras
    )
