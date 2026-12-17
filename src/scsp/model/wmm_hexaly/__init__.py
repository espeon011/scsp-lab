"""
.. include:: ./README.md
"""

from dataclasses import dataclass
from functools import cached_property

import hexaly.optimizer


@dataclass
class Model:
    instance: list[str]
    solution: str | None = None
    best_bound: float = 0.0

    @cached_property
    def chars(self) -> str:
        return "".join(sorted(set("".join(self.instance))))

    @cached_property
    def indices_1d_to_2d(self) -> list[tuple[int, int]]:
        ans: list[tuple[int, int]] = []
        counter = 0
        for s in self.instance:
            ans.append((counter, counter + len(s)))
            counter += len(s)
        return ans

    def priorities_1d_to_2d[T](self, priorities1d: list[T]) -> list[list[T]]:
        return [priorities1d[start:end] for start, end in self.indices_1d_to_2d]

    def wmm(self, priorities2d: list[list[int]]) -> str:
        max_len = len(self.instance) * max(len(s) for s in self.instance)
        indices = tuple(0 for _ in self.instance)
        solution = ""

        # while not all(idx == len(s) for idx, s in zip(indices, self.instance)):
        for _ in range(max_len):
            if all(idx == len(s) for idx, s in zip(indices, self.instance)):
                break

            counts = [
                sum(
                    priorities2d[sidx][idx]
                    for sidx, (idx, s) in enumerate(zip(indices, self.instance))
                    if idx < len(s) and s[idx] == c
                )
                for c in self.chars
            ]
            next_char = self.chars[counts.index(max(counts))]

            solution += next_char
            indices = tuple(
                idx + 1 if idx < len(s) and s[idx] == next_char else idx
                for idx, s in zip(indices, self.instance)
            )

        return solution

    def objective(self, priorities1d: hexaly.optimizer.HxExternalArgumentValues) -> int:
        priorities2d = self.priorities_1d_to_2d(
            [priorities1d.get_int_value(i) for i in range(len(priorities1d))]
        )
        solution = self.wmm(priorities2d)
        return len(solution)

    def create_external_function(
        self, hxmodel: hexaly.optimizer.HxModel
    ) -> hexaly.optimizer.HxExpression:
        """目的関数となる外部関数を作る. サブクラスで差し替えられるように分けている."""
        return hxmodel.create_int_external_function(self.objective)

    def solve(
        self,
        time_limit: int | None = 60,
        log: bool = False,
        initial_weights: list[list[int]] | None = None,
        *args,
        seed: int = 0,
        threads: int | None = None,
        **kwargs,
    ) -> str | None:
        with hexaly.optimizer.HexalyOptimizer() as hxoptimizer:
            assert isinstance(hxoptimizer.model, hexaly.optimizer.HxModel)
            assert isinstance(hxoptimizer.param, hexaly.optimizer.HxParam)
            hxmodel: hexaly.optimizer.HxModel = hxoptimizer.model
            hxparam: hexaly.optimizer.HxParam = hxoptimizer.param

            # 重みの最大値は初期重みが与えられた場合は初期重みの最大値の 2 倍,
            # 初期重みが与えられなかった場合は文字種数とする.
            max_weight = (
                max(
                    max(w, len(s))
                    for s, ws in zip(self.instance, initial_weights)
                    for w in ws
                )
                if initial_weights
                else len(self.chars)
            )

            priorities1d = [
                hxmodel.int(1, max_weight)
                for s in self.instance
                for cidx, _ in enumerate(s)
            ]

            func = self.create_external_function(hxmodel)
            func.external_context.lower_bound = 0
            func.external_context.upper_bound = sum(len(s) for s in self.instance)

            hxmodel.minimize(func(*priorities1d))
            hxmodel.close()

            if initial_weights is not None:
                priorities2d = self.priorities_1d_to_2d(priorities1d)
                for ps, ws in zip(priorities2d, initial_weights):
                    for p, w in zip(ps, ws):
                        p.set_value(w)

            if time_limit is not None:
                hxparam.time_limit = time_limit
            hxparam.verbosity = 1 if log else 0
            hxparam.seed = seed
            if threads is not None:
                hxparam.nb_threads = threads

            hxoptimizer.solve()

            assert isinstance(hxoptimizer.solution, hexaly.optimizer.HxSolution)
            solution: hexaly.optimizer.HxSolution = hxoptimizer.solution
            assert isinstance(solution.status, hexaly.optimizer.HxSolutionStatus)
            status = solution.status
            if status in {
                hexaly.optimizer.HxSolutionStatus.OPTIMAL,
                hexaly.optimizer.HxSolutionStatus.FEASIBLE,
            }:
                priorities1d_value: list[int] = [p.int_value for p in priorities1d]
                priorities2d_value = self.priorities_1d_to_2d(priorities1d_value)
                self.solution = self.wmm(priorities2d_value)

            return self.solution
