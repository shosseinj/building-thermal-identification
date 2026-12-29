# Can the controller ride through a biased temperature sensor?

A simulated room sensor reads 2.5 °C too warm for 12 hours. The ordinary Kalman filter follows the faulty signal, and the controller cuts heating. A four-standard-deviation innovation gate rejects the jump in these trials.

![First trial. The actual simulated room temperature falls below 20 degrees during the injected fault with ordinary filtering.](comparison.svg)

[Run summaries](runs.csv) · [Ordinary trace](ordinary.csv) · [Gated trace](gated.csv) · [Controller](experiment.py)

## Closed-loop simulation

The [identification experiment](../study.py) fits a two-state resistance-capacitance model on 14 days of simulated heating. A Kalman filter estimates air and thermal mass temperatures every 30 minutes. Each step solves a six-hour linear programme with perfect outdoor forecasts, a 7 kW heat limit and a penalty of five cost units per degree-hour outside 21–23 °C. Only the first command is applied. Unmodelled daytime heat gains challenge both filters.

| Three-day mean over five seeds | Outside band (°C h) | Heat (kWh) | Rejected readings |
| --- | ---: | ---: | ---: |
| Healthy, either method | 0.99 | 237.13 | 0 |
| Fault, ordinary filter | 24.67 | 222.21 | 0 |
| Fault, gated filter | 0.95 | 237.25 | 24 |

The gate trades extra heating for comfort in this scenario. The simulator and estimator share a model family. A slow drift, a longer outage or a wrong weather forecast could change the result. The estimate during rejection relies on the model alone.

## Independent check on measured temperatures

The [hourly table](rooms.csv) contains kitchen, living-room and bathroom temperatures (T1, T2, T5), averaged from ten-minute readings of [Luis Candanedo's UCI dataset](https://doi.org/10.24432/C5VC8G) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [aggregation code](https://github.com/shosseinj/building-sensor-fusion/blob/main/prepare.py).

Using the first 2,617 hours, regress the next kitchen temperature change on current differences between rooms and an intercept. In the [final 672 hours](forecast.csv), this one-hour predictor achieved **0.1005 °C MAE** versus **0.1096 °C** for persistence. The archive lacks heater commands, so this passive test cannot validate the controller or establish field savings.

## Reproduce

From this directory with Python 3.12, run the following. The experiment refreshes four result tables.

```bash
python -m pip install -r ../requirements.txt
python experiment.py
python -m unittest -v
python plot.py
```
