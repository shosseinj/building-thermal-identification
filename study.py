"""Fit two lumped thermal models to an excited, synthetic zone."""

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from figure import OUT, TEAL, RUST, INK, GRAY, plt, save

DT = 0.5
TRAIN = 14 * 48
TRUE = [2.7, 0.85, 2.8, 18.0, 21.0]


def rollout(params, outside, heat, initial=21.0):
    """Explicit Euler. States are temperatures at the start of each interval."""
    if len(params) == 2:
        r, c = params
        f = 0
    else:
        r, rm, c, cm, mass = params
    air = initial
    output = []
    for temp, q in zip(outside, heat, strict=True):
        output.append(air)
        if len(params) > 2:
            f = (mass - air) / rm
            mass -= DT * f / cm
        air += DT * ((temp - air) / r + f + q) / c
    return np.array(output)


def generate(seed=8):
    rng = np.random.default_rng(seed)
    hrs = np.arange(21 * 48) * DT
    weather = (
        11 + 5 * np.sin(2 * np.pi * (hrs - 9) / 24) + 2 * np.sin(2 * np.pi * hrs / 150)
    )
    # Random step heating excites both the fast air and slower mass dynamics.
    power = np.repeat(rng.uniform(0.7, 6.5, len(hrs) // 6), 6)
    air = rollout(TRUE, weather, power)
    return pd.DataFrame(
        dict(
            hour=hrs,
            outdoor_C=weather,
            heat_kW=power,
            observed_C=air + rng.normal(0, 0.12, len(air)),
        )
    )


def fit(train, order):
    if order == 1:
        guess, lower, upper = [2, 5], [0.8, 1], [8, 50]
    elif order == 2:
        guess, lower, upper = (
            [2, 1.2, 4, 15, 20],
            [0.8, 0.5, 1.7, 5, 15],
            [7, 4, 12, 80, 27],
        )
    else:
        raise ValueError("Choose one or two states")
    u = train.outdoor_C.to_numpy()
    q = train.heat_kW.to_numpy()
    z = train.observed_C.to_numpy()
    result = least_squares(
        lambda p: rollout(p, u, q) - z, guess, bounds=(lower, upper), x_scale="jac"
    )
    if not result.success:
        raise RuntimeError(result.message)
    return result.x


def main():
    df = generate()
    metrics = []
    fig, ax = plt.subplots(figsize=(8.6, 3.2))
    test = df.iloc[TRAIN:]
    day = (test.hour - test.hour.iloc[0]) / 24
    ax.scatter(day, test.observed_C, s=6, color=GRAY, alpha=0.5, label="Noisy sensor")
    for n, col, key in [(1, RUST, "1R1C"), (2, TEAL, "2R2C")]:
        p = fit(df.iloc[:TRAIN], n)
        pred = rollout(p, df.outdoor_C, df.heat_kW)
        df[key] = pred
        err = pred[TRAIN:] - test.observed_C.to_numpy()
        metrics.append((key, np.sqrt(np.mean(err**2)), np.mean(np.abs(err))))
        names = (
            ["R_out", "C_air"]
            if n == 1
            else ["R_out", "R_mass", "C_air", "C_mass", "T_mass_initial"]
        )
        pd.DataFrame({"parameter": names, "estimate": p}).to_csv(
            OUT / (key + ".csv"), index=False
        )
        ax.plot(day, pred[TRAIN:], color=col, lw=1.6, label=key)
    ax.set(
        xlim=(0, 7), xlabel="Days after calibration", ylabel="Indoor temperature (°C)"
    )
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1))
    save(fig)
    df.to_csv(OUT / "trajectory.csv", index=False, float_format="%.7f")
    scores = pd.DataFrame(metrics, columns=["model", "RMSE_C", "MAE_C"])
    scores.to_csv(OUT / "errors.csv", index=False)
    print(scores.to_string(index=False))


if __name__ == "__main__":
    main()
