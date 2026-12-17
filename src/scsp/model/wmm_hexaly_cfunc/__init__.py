"""
.. include:: ./README.md
"""

from collections.abc import Callable
from dataclasses import dataclass, field

import hexaly.optimizer
import numba
import numpy as np
import numpy.typing as npt
from numba import types
from numba.core.ccallback import CFunc

from .. import wmm_hexaly_numba
from ..wmm_hexaly_numba import wmm_length

# 外部関数の C レベルのシグネチャ: (optimizer, 引数, ユーザーデータ) -> 整数.
_NATIVE_SIG = types.int64(types.voidptr, types.voidptr, types.voidptr)


def make_native_objective(
    codes: npt.NDArray[np.int64],
    starts: npt.NDArray[np.int64],
    lens: npt.NDArray[np.int64],
    nchars: int,
    get_int: Callable[[int, int], int],
) -> CFunc:
    """引数の読み出しから WMM までを丸ごと機械語にした C 関数を作る.

    get_int は C 関数 `hx_arguments_get_int(引数, 位置)` (の ctypes ラッパー).
    インスタンスの配列は定数としてコンパイル結果に埋め込まれる.
    """
    n = len(codes)

    @numba.cfunc(_NATIVE_SIG)
    def native(_optimizer, arguments, _userdata):
        weights = np.empty(n, dtype=np.int64)
        for i in range(n):
            weights[i] = get_int(arguments, i)
        return wmm_length(codes, starts, lens, weights, nchars)

    return native


@dataclass
class Model(wmm_hexaly_numba.Model):
    # 作った C 関数を solve() の間, 解放されないよう持っておく.
    _natives: list = field(default_factory=list, init=False, repr=False)

    def create_external_function(
        self, hxmodel: hexaly.optimizer.HxModel
    ) -> hexaly.optimizer.HxExpression:
        # 注意: Hexaly Python API の非公開の内部関数を使っている.
        # Hexaly のバージョンアップで動かなくなる可能性がある.
        hx = hexaly.optimizer
        codes, starts, lens = self.arrays
        native = make_native_objective(
            codes, starts, lens, len(self.chars), hx._hx_arguments_get_int
        )
        assert native.address is not None
        native_ptr = hx._hx_int_native_function_type(native.address)
        self._natives.append((native, native_ptr))

        handle = hxmodel._handle
        func_id = hx._hx_create_int_external_function(
            handle.optimizer_ptr, native_ptr, None
        )
        # Python の公開 API と違い "fromGilLanguage" を立てないので,
        # Hexaly は複数スレッドから同時にこの関数を呼ぶ.
        return hx.HxExpression(handle, func_id)
