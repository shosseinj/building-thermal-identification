"""Half-hour synthetic control and a separate hourly field-data replay."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from study import generate, fit, TRUE, DT, TRAIN


def matrices(p, dt=DT):
    r, rm, c, cm, _ = p
    if min(r, rm, c, cm, dt) <= 0:
        raise ValueError("Thermal parameters must be positive")
    a = np.array([[1-dt*(1/r+1/rm)/c, dt/(rm*c)], [dt/(rm*cm), 1-dt/(rm*cm)]])
    return a, np.array([dt/c, 0.]), np.array([dt/(c*r), 0.])


def control(model, x, weather, price):
    """Minimise bill and soft comfort violations over the next six hours."""
    a, b, d = model
    n = len(weather)
    mapping = np.zeros((2, n))
    rows, base = [], []
    for i, t in enumerate(weather):
        x = a @ x + d*t
        mapping = a @ mapping
        mapping[:, i] += b
        rows.append(mapping[0].copy())
        base.append(x[0])
    h, base = np.array(rows), np.array(base)
    # The same nonnegative slack bounds violations above and below the band.
    A = np.block([[h, -np.eye(n)], [-h, -np.eye(n)]])
    result = linprog(np.r_[price, np.full(n, 5.)]*DT, A, np.r_[23-base, base-21],
                     bounds=[(0, 7)]*n + [(0,None)]*n, method="highs")
    if not result.success:
        raise RuntimeError(result.message)
    return result.x[0]


def update(x, cov, obs, gated):
    innovation = obs-x[0]
    var = cov[0,0] + .12**2
    if gated and abs(innovation) > 4*np.sqrt(var):
        return x, cov, True
    gain = cov[:,0]/var
    return x + gain*innovation, cov - np.outer(gain, cov[0]), False


def loop(seed, fitted, gated, fault):
    rng = np.random.default_rng(seed)
    t = np.arange(48*3+12)*DT
    ambient = 12 + 5*np.sin((t-9)*np.pi/12) + rng.normal(0,.35,len(t))
    price = np.where((t%24 >= 17) & (t%24 < 21), .31, .12)
    model = a, b, d = matrices(fitted)
    A, B, D = matrices(TRUE)
    state = np.array([22.,21.])
    x, P = np.array([22.,22.]), np.diag([.04, .8])
    rows = []
    for i in range(len(t)-12):
        bad = fault and 54 <= i < 78
        z = state[0] + 2.5*bad + rng.normal(0,.12)
        x, P, rejected = update(x,P,z,gated)
        u = control(model, x, ambient[i:i+12], price[i:i+12])
        rows.append((i, state[0], z, x[0], rejected, bad, u, price[i]*u*DT))
        x = a@x+b*u+d*ambient[i]
        P = a@P@a.T+np.diag([.06**2,.01**2])
        state = A@state+B*(u + .25*(10 <= t[i]%24 < 17))+D*ambient[i]
    return pd.DataFrame(rows, columns="step true_C sensor_C estimate_C rejected fault heat_kW cost".split())


def field():
    # Passive forecast only. The meter archive has no heater commands.
    data = pd.read_csv(HERE/'rooms.csv').to_numpy()
    cut = len(data)-672
    air = data[:,0]
    design = np.c_[np.ones(len(data)), data[:,1:] - air[:,None]]
    coefs = np.linalg.lstsq(design[:cut-1], np.diff(air[:cut]), rcond=None)[0]
    lag = air[cut-1:-1]
    pred = lag + design[cut-1:-1] @ coefs
    return pd.DataFrame(dict(measured_C=air[cut:], persistence_C=lag, coupled_C=pred))


def run():
    rows = []
    for seed in range(5):
        fitted = fit(generate(seed).iloc[:TRAIN], 2)
        for fault in [False, True]:
            for gated in [False, True]:
                d = loop(seed, fitted, gated, fault)
                if seed == 0 and fault:
                    d.to_csv(HERE/('gated.csv' if gated else 'ordinary.csv'),
                             index=False, float_format='%.5f')
                viol = np.maximum(0, np.abs(d.true_C-22)-1)
                rows.append(dict(seed=seed, fault=fault, gated=gated,
                                 degree_hours=DT*viol.sum(), kWh=d.heat_kW.sum()*DT,
                                 cost=d.cost.sum(), rejected=d.rejected.sum(),
                                 false_rejects=(d.rejected & ~d.fault).sum()))
    results = pd.DataFrame(rows)
    results.to_csv(HERE/'runs.csv', index=False, float_format='%.6f')
    print(results.groupby(['fault','gated']).mean().round(4))
    measured = field()
    measured.to_csv(HERE/'forecast.csv', index=False, float_format='%.6f')
    print(measured.sub(measured.measured_C, axis=0).abs().mean())


if __name__ == '__main__':
    run()
