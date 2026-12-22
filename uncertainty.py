"""Assess parameter stability and deliberate mismatch on unmodelled heat gains."""

import numpy as np
import pandas as pd
from study import OUT, generate, TRAIN, fit, rollout, TRUE


def evaluate():
    rows = []
    for seed in range(20):
        df = generate(seed)
        for mismatch in [False, True]:
            x = df.copy()
            if mismatch:
                # Gains exist in the plant but cannot be seen by either estimator.
                gains = 1.2 * ((x.hour % 24 >= 9) & (x.hour % 24 < 17))
                x.observed_C += rollout(TRUE, x.outdoor_C, x.heat_kW + gains) - rollout(
                    TRUE, x.outdoor_C, x.heat_kW
                )
            for order in (1, 2):
                p = fit(x.iloc[:TRAIN], order)
                err = (
                    rollout(p, x.outdoor_C, x.heat_kW)[TRAIN:]
                    - x.observed_C.to_numpy()[TRAIN:]
                )
                rows.append(
                    (
                        seed,
                        mismatch,
                        order,
                        np.sqrt(np.mean(err**2)),
                        err.mean(),
                        p[0],
                        p[-2] if order == 2 else np.nan,
                    )
                )
    return pd.DataFrame(
        rows,
        columns=[
            "seed",
            "unobserved_heat",
            "states",
            "RMSE_C",
            "bias_C",
            "R_out",
            "C_mass",
        ],
    )


if __name__ == "__main__":
    results = evaluate()
    print(
        results.groupby(["unobserved_heat", "states"]).RMSE_C.agg(
            ["mean", "std", "median"]
        )
    )
    results.to_csv(OUT / "mismatch.csv", index=False)
