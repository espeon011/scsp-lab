"""
SCSP を解くアルゴリズム, ヒューリスティック, 数理最適化モデル.
"""

import importlib
from types import ModuleType
from typing import TYPE_CHECKING

from ..registry import EXTRA_MODULES

if TYPE_CHECKING:
    from . import (
        ael,
        alphabet,
        alphabet_reduction,
        automaton_cpsat,
        descending,
        didp,
        didp_charcount,
        didp_scs3,
        dp,
        dr,
        dr_alphabet_choco,
        dr_alphabet_cpsat,
        dr_alphabet_hexaly,
        ibs_scs,
        la_sh,
        la_sw,
        linear1_choco,
        linear1_cpsat,
        linear1_hexaly,
        linear1_highs,
        linear1_scip,
        linear2_cpsat,
        linear2_highs,
        linear2_scip,
        mm,
        tsp_cpsat,
        tsp_hexaly,
        wmm,
        wmm_hexaly,
        wmm_hexaly_cfunc,
        wmm_hexaly_cfunc_init,
        wmm_hexaly_init,
        wmm_hexaly_numba,
        wmm_hexaly_numba_init,
    )

__all__ = [
    "ael",
    "alphabet",
    "alphabet_reduction",
    "automaton_cpsat",
    "descending",
    "didp",
    "didp_charcount",
    "didp_scs3",
    "dp",
    "dr",
    "dr_alphabet_choco",
    "dr_alphabet_cpsat",
    "dr_alphabet_hexaly",
    "ibs_scs",
    "la_sh",
    "la_sw",
    "linear1_choco",
    "linear1_cpsat",
    "linear1_hexaly",
    "linear1_highs",
    "linear1_scip",
    "linear2_cpsat",
    "linear2_highs",
    "linear2_scip",
    "mm",
    "tsp_cpsat",
    "tsp_hexaly",
    "wmm",
    "wmm_hexaly",
    "wmm_hexaly_cfunc",
    "wmm_hexaly_cfunc_init",
    "wmm_hexaly_init",
    "wmm_hexaly_numba",
    "wmm_hexaly_numba_init",
]


# ソルバーの import 名から, それを入れる extra を引く.
_SOLVER_EXTRAS = {module: extra for extra, module in EXTRA_MODULES.items()}


def __getattr__(name: str) -> ModuleType:
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    try:
        return importlib.import_module(f".{name}", __name__)
    except ModuleNotFoundError as e:
        root = (e.name or "").split(".")[0]
        extra = _SOLVER_EXTRAS.get(root)
        if extra is None:
            raise
        raise ModuleNotFoundError(
            f"モデル {name!r} には {root} が必要です. "
            f"scsp-lab[{extra}] をインストールしてください.",
            name=e.name,
        ) from e


def __dir__() -> list[str]:
    return sorted(__all__)
