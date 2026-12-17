"""
WMM_HEXALY の外部関数 (WMM 本体) を Numba で JIT コンパイルしたもの.
"""

from dataclasses import dataclass
from functools import cached_property

import hexaly.optimizer
import numba
import numpy as np
import numpy.typing as npt

from .. import wmm_hexaly


@numba.njit(cache=True, nogil=True)
def wmm_length(
    codes: npt.NDArray[np.int64],
    starts: npt.NDArray[np.int64],
    lens: npt.NDArray[np.int64],
    weights: npt.NDArray[np.int64],
    nchars: int,
) -> int:
    """重み付き WMM で構築した共通超配列の長さを返す.

    codes, weights は全文字列を連結したもので, 文字列 i は
    codes[starts[i] : starts[i] + lens[i]] に対応する.
    同点の場合は文字コードの小さい文字を選ぶ (Python 版の wmm と同じ).
    """
    n = lens.shape[0]
    idx = np.zeros(n, dtype=np.int64)
    counts = np.zeros(nchars, dtype=np.int64)
    remaining = 0
    for i in range(n):
        if lens[i] > 0:
            remaining += 1

    length = 0
    while remaining > 0:
        counts[:] = 0
        for i in range(n):
            if idx[i] < lens[i]:
                p = starts[i] + idx[i]
                counts[codes[p]] += weights[p]

        best = 0
        for c in range(1, nchars):
            if counts[c] > counts[best]:
                best = c

        length += 1
        for i in range(n):
            if idx[i] < lens[i] and codes[starts[i] + idx[i]] == best:
                idx[i] += 1
                if idx[i] == lens[i]:
                    remaining -= 1

    return length


@dataclass
class Model(wmm_hexaly.Model):
    @cached_property
    def arrays(
        self,
    ) -> tuple[npt.NDArray[np.int64], npt.NDArray[np.int64], npt.NDArray[np.int64]]:
        """(codes, starts, lens) を返す. 文字コードは self.chars での位置."""
        code_of = {c: i for i, c in enumerate(self.chars)}
        codes = np.array([code_of[c] for s in self.instance for c in s], dtype=np.int64)
        lens = np.array([len(s) for s in self.instance], dtype=np.int64)
        starts = np.zeros(len(self.instance), dtype=np.int64)
        starts[1:] = np.cumsum(lens)[:-1]
        return codes, starts, lens

    def objective(self, priorities1d: hexaly.optimizer.HxExternalArgumentValues) -> int:
        codes, starts, lens = self.arrays
        n = len(codes)
        weights = np.fromiter(
            (priorities1d.get_int_value(i) for i in range(n)), dtype=np.int64, count=n
        )
        return int(wmm_length(codes, starts, lens, weights, len(self.chars)))

    def solve(self, *args, **kwargs) -> str | None:
        # JIT コンパイルを時間制限の外で済ませておく.
        codes, starts, lens = self.arrays
        wmm_length(
            codes, starts, lens, np.ones(len(codes), dtype=np.int64), len(self.chars)
        )
        return super().solve(*args, **kwargs)
