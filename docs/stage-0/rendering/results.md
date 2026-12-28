# E07 · CPU measurements

Each row contains three fresh processes. Times in seconds, memory in MiB. Noise and paired difference are normalized display RGB values. See [methods](README.md) and [full precision](metrics.json).

| View | Profile | Engine | Prep | Render + write | Wall mean | Wall range | Peak RSS | Stills/h | Noise | Paired MAE |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| FX01 | draft | cycles | 0.27 | 0.18 | 2.71 | 2.28–3.55 | 297 | 1330.8 | 0.0241 | 0.0259 |
| FX01 | draft | mitsuba | 0.15 | 0.22 | 0.57 | 0.53–0.61 | 131 | 6328.1 | 0.0695 | 0.0259 |
| FX01 | preview | cycles | 0.23 | 2.51 | 4.79 | 3.65–6.29 | 277 | 752.1 | 0.0105 | 0.0159 |
| FX01 | preview | mitsuba | 0.26 | 0.76 | 1.40 | 0.81–1.80 | 151 | 2568.0 | 0.0336 | 0.0159 |
| FX02 | draft | cycles | 0.43 | 0.58 | 3.18 | 3.09–3.25 | 288 | 1130.4 | 0.0655 | 0.0653 |
| FX02 | draft | mitsuba | 1.13 | 0.55 | 1.95 | 1.56–2.53 | 341 | 1844.5 | 0.1189 | 0.0653 |
| FX02 | preview | cycles | 0.29 | 6.40 | 9.06 | 8.14–10.34 | 281 | 397.3 | 0.0312 | 0.0377 |
| FX02 | preview | mitsuba | 1.59 | 1.97 | 3.84 | 2.77–4.95 | 361 | 938.3 | 0.0694 | 0.0377 |
| FX03 | draft | cycles | 0.33 | 0.38 | 2.98 | 2.13–3.74 | 297 | 1207.3 | 0.0367 | 0.0418 |
| FX03 | draft | mitsuba | 0.83 | 0.47 | 1.55 | 1.32–1.85 | 284 | 2318.2 | 0.0787 | 0.0418 |
| FX03 | preview | cycles | 0.28 | 3.83 | 6.31 | 6.22–6.38 | 283 | 570.7 | 0.0155 | 0.0278 |
| FX03 | preview | mitsuba | 0.97 | 1.34 | 2.57 | 2.02–2.86 | 304 | 1401.7 | 0.0373 | 0.0278 |
| FX04a | draft | cycles | 1.18 | 0.43 | 4.27 | 3.63–4.85 | 296 | 843.0 | 0.0523 | 0.0425 |
| FX04a | draft | mitsuba | 3.22 | 1.47 | 5.05 | 3.00–7.98 | 520 | 713.1 | 0.1027 | 0.0425 |
| FX04a | preview | cycles | 1.02 | 3.62 | 7.13 | 5.59–8.24 | 295 | 504.7 | 0.0283 | 0.0221 |
| FX04a | preview | mitsuba | 1.95 | 1.63 | 3.83 | 3.36–4.21 | 538 | 939.8 | 0.0581 | 0.0221 |
| FX04b | draft | cycles | 1.04 | 0.44 | 3.84 | 3.44–4.47 | 298 | 938.1 | 0.0442 | 0.0382 |
| FX04b | draft | mitsuba | 3.28 | 1.17 | 4.77 | 3.10–6.07 | 521 | 755.4 | 0.0953 | 0.0382 |
| FX04b | preview | cycles | 1.50 | 3.62 | 7.20 | 6.30–8.24 | 294 | 499.9 | 0.0247 | 0.0209 |
| FX04b | preview | mitsuba | 2.74 | 1.69 | 4.69 | 4.33–5.38 | 540 | 767.3 | 0.0545 | 0.0209 |
