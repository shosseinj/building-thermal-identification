# Estimating building thermal mass from heating data

[Thermal twin](twin/) · [Calibration code](study.py) · [Holdout errors](results/errors.csv)

On the final week of 20 simulated heating sequences, adding a thermal mass state reduced mean room-temperature RMSE from 0.887 to 0.121 °C. Unmeasured daytime heat gains more than doubled the remaining error.

The [20-sequence results](results/mismatch.csv) summarise the repeated experiment. The [example trajectory](results/trajectory.csv) and [errors](results/errors.csv) describe one run.

![Free-running temperatures over the final seven days for seed 8. The dots are noisy observations.](results/figure.svg)

*Free-running temperatures over the final seven days for seed 8. The dots are noisy observations.*

## Simulated zone  ·  21 days at 30-minute intervals

Random three-hour heating steps excite the zone. Bounded least squares fits each model to the first 14 days. Both trajectories continue through the next 336 samples without a reset or a temperature update. The experiment supplies outdoor temperature and heater power throughout the holdout.

| Model | Seed 8 RMSE | 20-run mean | Hidden gain mean |
|:---|---:|---:|---:|
| Air only, 1R1C | 0.974 °C | 0.887 °C | 1.095 °C |
| Air and mass, 2R2C | 0.116 °C | 0.121 °C | 0.314 °C |

## Where the residual error comes from

The simulator itself has two states and 0.12 °C measurement noise. The close fit is therefore a recovery check. Adding 1.2 kW from 09:00 to 17:00 while withholding it from both estimators tests a more demanding case. A field trial would also need to separate occupancy effects from changes in envelope resistance.

Air receives outdoor heat flow (Tout − Tair)/Rout, heater input and mass flow (Tmass − Tair)/Rmass. The mass receives the opposite internal flow. Both temperatures advance with a half-hour Euler step. Resistances are in K/kW and capacities in kWh/K. The one-state fit omits mass flow.

Compare the [parameter estimates](results/2R2C.csv) with the generating values in `TRUE`. The [20-seed experiment](results/mismatch.csv) contains 80 fits across model orders and gain conditions. [verify_model.m](verify_model.m) provides an optional MATLAB replay of the exported trajectory. The automated tests cover the Python implementation.

## Reproduce the results

Run from the repository root in a fresh Python 3.12 environment. The bundled inputs and fixed random seeds allow offline execution after installation.

```bash
python -m pip install -r requirements.txt
python study.py
python uncertainty.py
python -m unittest -v
```

The scripts overwrite the generated files in [results](results/). Set `PRINT_FIGURES` to an existing directory to export additional PDF and PNG copies.
