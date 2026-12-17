"""
.. include:: ./README.md
"""

from dataclasses import dataclass

from .. import wmm_hexaly_cfunc


@dataclass
class Model:
    instance: list[str]
    solution: str | None = None
    best_bound: float = 0.0

    def solve(
        self,
        time_limit: int | None = 60,
        log: bool = False,
        *args,
        seed: int = 0,
        threads: int | None = None,
        **kwargs,
    ) -> str | None:
        initial_weights = [
            [len(s) - cidx for cidx, _ in enumerate(s)] for s in self.instance
        ]
        model = wmm_hexaly_cfunc.Model(self.instance)
        self.solution = model.solve(
            time_limit,
            log,
            initial_weights,
            seed=seed,
            threads=threads,
        )
        return self.solution
