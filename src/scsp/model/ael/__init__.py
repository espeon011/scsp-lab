"""
.. include:: ./README.md
"""

import copy
import math
from bisect import bisect_left
from dataclasses import dataclass

DELTA = 1e-20
"""確率が DELTA 以下なら 0, 1 - DELTA 以上なら 1 とみなす."""


def make_prob_table(num_chars: int, max_len: int) -> list[list[float]]:
    """
    以下の値が入っている 2 次元配列 p を返す:
    p[q][k] = 一様ランダムに生成された長さ q の文字列 w と長さ k の文字列 y に対して, w が y の subsequence になる確率
    """

    nrow = max_len + 1
    ncol = num_chars * max_len + 1

    ret = [[0.0 for _k in range(ncol)] for _q in range(nrow)]
    for q in range(nrow):
        for k in range(ncol):
            if q == 0:
                ret[q][k] = 1.0
            elif q > k:
                ret[q][k] = 0.0
            else:
                tmp1 = 1.0 / num_chars * ret[q - 1][k - 1]
                tmp2 = (num_chars - 1) / num_chars * ret[q][k - 1]
                ret[q][k] = tmp1 + tmp2

    return ret


def prob_supersequence_exist(
    log_prob_table: list[list[float]], num_chars: int, lens: list[int], k: int
) -> float:
    """
    長さがそれぞれ lens の一様ランダムな文字列たちに, 長さ k の共通超配列が存在する確率の近似値を返す:
    1 - (1 - prod(p[q][k] for q in lens)) ** (num_chars ** k)

    log_prob_table には make_prob_table が返す p の対数を渡す.
    num_chars ** k は大きすぎ, 積は小さすぎて直接は計算できないため, 対数で計算する.
    """

    log_prod = sum(log_prob_table[q][k] for q in lens)
    if log_prod == -math.inf:
        return 0.0
    prod = math.exp(log_prod)
    if prod >= 1.0:
        return 1.0

    # log(-log(1 - prod)). prod が小さいときは log(prod) に等しい.
    log_rate = math.log(-math.log1p(-prod)) if prod > 1e-16 else log_prod
    exponent = k * math.log(num_chars) + log_rate
    return -math.expm1(-math.exp(min(exponent, 700.0)))


class State:
    def __init__(self, instance: list[str]):
        self.instance = instance
        self.positions = [0 for _ in instance]
        self.solution = ""

    def is_feasible(self) -> bool:
        return all(pos == len(s) for s, pos in zip(self.instance, self.positions))

    def is_usable(self, c: str) -> bool:
        for pos, s in zip(self.positions, self.instance):
            if pos < len(s) and s[pos] == c:
                return True

        return False

    def use(self, char: str) -> State:
        new_state = copy.deepcopy(self)
        new_state.solution += char
        for idx, (s, pos) in enumerate(zip(self.instance, new_state.positions)):
            if pos < len(s) and s[pos] == char:
                new_state.positions[idx] += 1
        return new_state

    def dominate(self, other: State) -> bool:
        geq = all(pos1 >= pos2 for pos1, pos2 in zip(self.positions, other.positions))
        neq = any(pos1 != pos2 for pos1, pos2 in zip(self.positions, other.positions))
        return geq and neq

    def heuristic(
        self, log_prob_table: list[list[float]], num_chars: int, cutoff: int
    ) -> float:
        """
        残りの文字列を一様ランダムとみなしたときの SCS 長の期待値の近似 (AEL). 小さいほど良い.
        """

        lens = [
            max(0, len(s) - pos - cutoff)
            for s, pos in zip(self.instance, self.positions)
        ]
        lower = max(lens)
        upper = num_chars * lower

        def prob_exist(k: int) -> float:
            return prob_supersequence_exist(log_prob_table, num_chars, lens, k)

        # E(Y) = upper - sum(prob_exist(k) for k in range(lower, upper)).
        # prob_exist は k について単調なので, 0 とも 1 ともみなせない範囲 [begin, end) を二分探索で求め, その範囲だけ足す.
        ks = range(lower, upper)
        begin = lower + bisect_left(ks, True, key=lambda k: prob_exist(k) > DELTA)
        end = lower + bisect_left(
            ks, True, lo=begin - lower, key=lambda k: prob_exist(k) >= 1.0 - DELTA
        )
        return end - sum(prob_exist(k) for k in range(begin, end))


@dataclass
class Model:
    instance: list[str]
    solution: str | None = None
    best_bound: float = 0.0

    def solve(
        self,
        beta: int = 100,
        kappa: int = 7,
        gamma: int | None = 20,
        *args,
        **kwargs,
    ) -> str | None:
        chars = "".join(sorted(set("".join(self.instance))))
        max_len = max(len(s) for s in self.instance)
        if gamma is None:
            gamma = max_len
        prob_table = make_prob_table(len(chars), min(max_len, gamma))
        log_prob_table = [
            [math.log(p) if p > 0.0 else -math.inf for p in row] for row in prob_table
        ]
        states: list[State] = [State(self.instance)]

        while True:
            # Step 1: Extension
            new_states: list[State] = []
            for state in states:
                for char in chars:
                    if state.is_usable(char):
                        new_state = state.use(char)
                        if new_state.is_feasible():
                            self.solution = new_state.solution
                            return self.solution
                        else:
                            new_states.append(new_state)

            # 位置が全て一致する状態は以降の結果も同じなので 1 つだけ残す.
            new_states = list({tuple(s.positions): s for s in new_states}.values())

            # Step 2: Evaluation of candidate solutions
            cutoff = max(
                0,
                max(
                    len(s) - pos
                    for state in new_states
                    for s, pos in zip(self.instance, state.positions)
                )
                - gamma,
            )
            # 残りの長さをそのまま使うと評価値に同点が多くなるため, 全状態で共通の長さだけ短くみなす.

            # Step 3: Dominance pruning
            new_states.sort(
                key=lambda state: state.heuristic(log_prob_table, len(chars), cutoff)
            )
            kappa_best_list = new_states[:kappa]
            new_states = [
                new_state
                for new_state in new_states
                if all(not better.dominate(new_state) for better in kappa_best_list)
            ]

            # Step 4: Selection
            states = new_states[:beta]
