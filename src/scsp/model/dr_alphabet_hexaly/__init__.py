"""
.. include:: ./README.md
"""

from dataclasses import dataclass
from itertools import chain

import hexaly.optimizer


@dataclass
class Model:
    instance: list[str]
    solution: str | None = None
    best_bound: float = 0.0
    inner_bound: float = 0.0

    def solve(
        self,
        time_limit: int | None = 60,
        log: bool = False,
        *_args,
        seed: int = 0,
        threads: int | None = None,
        **_kwargs,
    ) -> str | None:
        with hexaly.optimizer.HexalyOptimizer() as hxoptimizer:
            assert isinstance(hxoptimizer.model, hexaly.optimizer.HxModel)
            assert isinstance(hxoptimizer.param, hexaly.optimizer.HxParam)
            hxmodel: hexaly.optimizer.HxModel = hxoptimizer.model
            hxparam: hexaly.optimizer.HxParam = hxoptimizer.param

            chars: str = "".join(sorted(set("".join(self.instance))))
            max_len = len(chars) * max(len(s) for s in self.instance)

            cvars = [
                [hxmodel.int(0, max_len // len(chars) - 1) for _c in s]
                for s in self.instance
            ]

            for sidx, s in enumerate(self.instance):
                for cidx, c in enumerate(s):
                    if cidx == 0:
                        continue
                    prev_c = s[cidx - 1]
                    if chars.index(prev_c) < chars.index(c):
                        hxmodel.constraint(cvars[sidx][cidx - 1] <= cvars[sidx][cidx])
                    else:
                        hxmodel.constraint(cvars[sidx][cidx - 1] < cvars[sidx][cidx])

            embeds = [
                hxmodel.array(
                    [len(chars) * x + chars.index(c) for x, c in zip(cvar, s)]
                )
                for cvar, s in zip(cvars, self.instance)
            ]

            hxmodel.minimize(hxmodel.count(hxmodel.union(embeds)))

            hxmodel.close()

            if time_limit is not None:
                hxparam.time_limit = time_limit
            hxparam.verbosity = 1 if log else 0
            hxparam.seed = seed
            if threads is not None:
                hxparam.nb_threads = threads

            hxoptimizer.solve()

            assert isinstance(hxoptimizer.solution, hexaly.optimizer.HxSolution)
            hxsolution: hexaly.optimizer.HxSolution = hxoptimizer.solution

            self.inner_bound = float(hxsolution.get_objective_bound(0))

            if hxsolution.status in {
                hexaly.optimizer.HxSolutionStatus.OPTIMAL,
                hexaly.optimizer.HxSolutionStatus.FEASIBLE,
            }:
                solution = ""
                cvars_val: list[list[int]] = [
                    [x.int_value * len(chars) + chars.index(c) for x, c in zip(cvar, s)]
                    for cvar, s in zip(cvars, self.instance)
                ]
                for idx in sorted(set(chain.from_iterable(cvars_val))):
                    solution += chars[idx % len(chars)]
                self.solution = solution
            else:
                self.solution = None

        return self.solution
