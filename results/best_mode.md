# Results summary

Mean of repeats; ± is the 95% confidence interval (t-distribution).

## chat

| Users | Mode | Tokens/s total | Speedup vs none | Mean latency (s) | Accept rate | J/token |
|---|---|---|---|---|---|---|
| 1 | none | 18.5 ± 0.0 | 1.00 ± 0.00 | 10.9 | n/a | 1.053 |
| 1 | draft | 22.9 ± 2.1 | 1.24 ± 0.11 | 8.7 | 0.51 | 0.766 |
| 1 | ngram | 18.5 ± 0.0 | 1.00 ± 0.00 | 10.9 | n/a | 1.052 |
| 1 | ngram4 | 18.9 ± 0.2 | 1.02 ± 0.01 | 10.7 | 0.09 | 1.037 |
| 2 | none | 22.2 ± 4.1 | 1.00 ± 0.00 | 16.8 | n/a | 0.865 |
| 2 | draft | 29.1 ± 8.7 | 1.33 ± 0.52 | 13.0 | 0.53 | 0.617 |
| 2 | ngram | 21.1 ± 4.5 | 0.96 ± 0.21 | 18.0 | 0.05 | 0.916 |
| 2 | ngram4 | 24.9 ± 3.6 | 1.14 ± 0.30 | 14.4 | 0.10 | 0.771 |
| 3 | none | 23.7 ± 2.9 | 1.00 ± 0.00 | 23.1 | n/a | 0.794 |
| 3 | draft | 33.7 ± 8.0 | 1.43 ± 0.41 | 17.1 | 0.53 | 0.525 |
| 4 | none | 32.2 ± 5.7 | 1.00 ± 0.00 | 21.9 | n/a | 0.591 |
| 4 | draft | 37.0 ± 2.9 | 1.16 ± 0.16 | 19.3 | 0.52 | 0.463 |
| 4 | ngram | 32.3 ± 7.6 | 1.02 ± 0.32 | 22.3 | 0.05 | 0.597 |
| 4 | ngram4 | 29.4 ± 7.7 | 0.94 ± 0.36 | 24.1 | 0.10 | 0.660 |
| 5 | none | 38.4 ± 10.5 | 1.00 ± 0.00 | 23.5 | n/a | 0.512 |
| 5 | draft | 44.1 ± 2.0 | 1.20 ± 0.37 | 20.3 | 0.53 | 0.389 |
| 6 | none | 48.2 ± 5.5 | 1.00 ± 0.00 | 20.9 | n/a | 0.393 |
| 6 | draft | 45.5 ± 5.6 | 0.94 ± 0.04 | 22.6 | 0.52 | 0.377 |
| 8 | none | 71.9 ± 4.9 | 1.00 ± 0.00 | 18.1 | n/a | 0.264 |
| 8 | draft | 58.8 ± 5.2 | 0.82 ± 0.07 | 23.3 | 0.53 | 0.283 |
| 8 | ngram | 69.8 ± 3.4 | 0.97 ± 0.06 | 18.7 | 0.10 | 0.271 |
| 8 | ngram4 | 62.0 ± 8.5 | 0.86 ± 0.09 | 20.9 | 0.10 | 0.310 |

**Best mode by user count (highest tokens/s):**

- 1 user(s): draft (22.9 tok/s)
- 2 user(s): draft (29.1 tok/s)
- 3 user(s): draft (33.7 tok/s)
- 4 user(s): draft (37.0 tok/s)
- 5 user(s): draft (44.1 tok/s)
- 6 user(s): none (48.2 tok/s)
- 8 user(s): none (71.9 tok/s)

**Crossover (judged by the 95% CI of the speedup):**

- draft: clearly faster up to 4 user(s), clearly slower from 6 users; crossover lies between [1u 1.24x (faster), 2u 1.33x (no clear difference), 3u 1.43x (faster), 4u 1.16x (faster), 5u 1.20x (no clear difference), 6u 0.94x (slower), 8u 0.82x (slower)]
- ngram: never clearly faster or slower than plain decoding [1u 1.00x (no clear difference), 2u 0.96x (no clear difference), 4u 1.02x (no clear difference), 8u 0.97x (no clear difference)]
- ngram4: never clearly faster; clearly slower from 8 users [1u 1.02x (no clear difference), 2u 1.14x (no clear difference), 4u 0.94x (no clear difference), 8u 0.86x (slower)]

## summarize

| Users | Mode | Tokens/s total | Speedup vs none | Mean latency (s) | Accept rate | J/token |
|---|---|---|---|---|---|---|
| 1 | none | 16.7 ± 0.2 | 1.00 ± 0.00 | 8.1 | n/a | 1.148 |
| 1 | draft | 18.7 ± 0.8 | 1.12 ± 0.04 | 7.1 | 0.46 | 0.937 |
| 1 | ngram | 16.6 ± 0.2 | 1.00 ± 0.00 | 8.1 | 0.00 | 1.151 |
| 1 | ngram4 | 17.4 ± 0.9 | 1.04 ± 0.04 | 7.8 | 0.09 | 1.110 |
| 2 | none | 17.5 ± 1.7 | 1.00 ± 0.00 | 15.7 | n/a | 1.067 |
| 2 | draft | 20.6 ± 2.8 | 1.18 ± 0.21 | 13.4 | 0.46 | 0.836 |
| 2 | ngram | 16.9 ± 1.8 | 0.97 ± 0.05 | 16.0 | 0.02 | 1.106 |
| 2 | ngram4 | 17.7 ± 1.8 | 1.02 ± 0.12 | 15.5 | 0.09 | 1.061 |
| 3 | none | 18.7 ± 2.9 | 1.00 ± 0.00 | 21.7 | n/a | 1.005 |
| 3 | draft | 22.5 ± 1.9 | 1.23 ± 0.26 | 17.5 | 0.46 | 0.756 |
| 4 | none | 23.0 ± 2.5 | 1.00 ± 0.00 | 23.2 | n/a | 0.799 |
| 4 | draft | 22.6 ± 2.4 | 0.99 ± 0.18 | 23.1 | 0.46 | 0.753 |
| 4 | ngram | 23.0 ± 5.3 | 1.02 ± 0.32 | 23.3 | 0.01 | 0.816 |
| 4 | ngram4 | 22.6 ± 1.3 | 0.99 ± 0.15 | 23.2 | 0.09 | 0.819 |
| 5 | none | 25.7 ± 2.7 | 1.00 ± 0.00 | 25.5 | n/a | 0.717 |
| 5 | draft | 26.0 ± 1.9 | 1.02 ± 0.09 | 25.2 | 0.45 | 0.653 |
| 6 | none | 32.1 ± 3.7 | 1.00 ± 0.00 | 24.2 | n/a | 0.572 |
| 6 | draft | 29.1 ± 3.2 | 0.92 ± 0.17 | 26.7 | 0.46 | 0.583 |
| 8 | none | 59.1 ± 2.0 | 1.00 ± 0.00 | 17.1 | n/a | 0.311 |
| 8 | draft | 39.0 ± 1.9 | 0.66 ± 0.04 | 26.5 | 0.46 | 0.423 |
| 8 | ngram | 58.6 ± 4.2 | 0.99 ± 0.07 | 17.2 | 0.03 | 0.314 |
| 8 | ngram4 | 52.4 ± 1.5 | 0.89 ± 0.02 | 19.8 | 0.10 | 0.355 |

**Best mode by user count (highest tokens/s):**

- 1 user(s): draft (18.7 tok/s)
- 2 user(s): draft (20.6 tok/s)
- 3 user(s): draft (22.5 tok/s)
- 4 user(s): ngram (23.0 tok/s)
- 5 user(s): draft (26.0 tok/s)
- 6 user(s): none (32.1 tok/s)
- 8 user(s): none (59.1 tok/s)

**Crossover (judged by the 95% CI of the speedup):**

- draft: clearly faster up to 1 user(s), clearly slower from 8 users; crossover lies between [1u 1.12x (faster), 2u 1.18x (no clear difference), 3u 1.23x (no clear difference), 4u 0.99x (no clear difference), 5u 1.02x (no clear difference), 6u 0.92x (no clear difference), 8u 0.66x (slower)]
- ngram: never clearly faster or slower than plain decoding [1u 1.00x (no clear difference), 2u 0.97x (no clear difference), 4u 1.02x (no clear difference), 8u 0.99x (no clear difference)]
- ngram4: clearly faster up to 1 user(s), clearly slower from 8 users; crossover lies between [1u 1.04x (faster), 2u 1.02x (no clear difference), 4u 0.99x (no clear difference), 8u 0.89x (slower)]
