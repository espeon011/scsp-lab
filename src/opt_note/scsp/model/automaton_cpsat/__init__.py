"""
.. include:: ./README.md
"""

from dataclasses import dataclass

from ortools.sat.python import cp_model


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
        max_len = sum(len(s) for s in self.instance)
        chars = "".join(sorted(set("".join(self.instance))))

        cpmodel = cp_model.CpModel()
        cpsolver = cp_model.CpSolver()

        cvars = [
            cpmodel.new_int_var(lb=0, ub=len(chars), name="") for _ in range(max_len)
        ]

        for s in self.instance:
            transition_triples = (
                [
                    (idx, jdx + 1, (idx + 1 if c == next_char else idx))
                    for idx, next_char in enumerate(s)
                    for jdx, c in enumerate(chars)
                ]
                + [(idx, 0, idx) for idx, _ in enumerate(s)]
                + [(len(s), 0, len(s))]
                + [(len(s), jdx + 1, len(s)) for jdx, _ in enumerate(chars)]
            )
            cpmodel.add_automaton(
                transition_expressions=cvars,
                starting_state=0,
                final_states=[len(s)],
                transition_triples=transition_triples,
            )

        valids = [cpmodel.new_bool_var("") for _ in cvars]
        for cvar, valid in zip(cvars, valids):
            cpmodel.add(cvar == 0).only_enforce_if(~valid)
        cpmodel.minimize(sum(valids))

        cpsolver.parameters.log_search_progress = log
        if time_limit is not None:
            cpsolver.parameters.max_time_in_seconds = time_limit
        cpsolver.parameters.random_seed = seed
        if threads is not None:
            cpsolver.parameters.num_workers = threads
        status = cpsolver.solve(cpmodel)
        self.best_bound = cpsolver.best_objective_bound

        if status in {cp_model.OPTIMAL, cp_model.FEASIBLE}:
            solution = ""
            for cvar in cvars:
                cidx = cpsolver.value(cvar) - 1
                if cidx >= 0:
                    solution += chars[cidx]
            self.solution = solution
        else:
            self.solution = None

        return self.solution
