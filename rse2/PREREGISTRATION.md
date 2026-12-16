# RSE-2 Preregistration (isolated, 2026-12-16)

Status: AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. LEVEL E: NOT ESTABLISHED. Independent external replications: 0.

## Scope
Isolated pilot-confirmatory cycle addressing two V13/RSE-1 blockers:
B1 Meta-evaluator calibration yields zero informative pools on LogicCirc.
B2 LogicCirc search depth/budget wall (correct programs not found).

## Frozen design
- Domains: LogicCircDSL (primary), Grid2DDSL (independent transfer/generalization domain). Existing V13 domain generators used unchanged.
- Seeds: 141-150 (10 fresh seeds). No tuning on these seeds.
- Per-task op budget: 3000 primitive evaluations (same as V13). Equal-compute ledger reported.
- Arms (LogicCirc):
  - LC_G0_PLAIN: baseline bottom-up, no OE, first-fit (V13 style).
  - LC_V13_FIRSTFIT: alg pruning + lib + OE, first-fit (V13 effective baseline).
  - LC_BITPACK_MM: bit-packed 8-bit vector evaluation + meet-in-the-middle binary composition + OE + alg/lib, first-fit. (search invention)
  - LC_BITPACK_MM_META: same search + evaluator trained on SYNTHETIC AMBIGUITY calibration (no hidden test leakage). (meta invention)
- Arms (Grid2D transfer):
  - GD_G0_PLAIN, GD_V13_FIRSTFIT, GD_BITPACK_EQUIV_MM? (bitpack not natural; use same MM/search improvements where applicable) / GD_MM_META.
For Grid2D, bit-packing uses integer tuple hashing already; main transfer test is MM+meta evaluator trained via synthetic ambiguity.
- Metrics: solve_rate, wrong_rate (train-ok hidden-fail), unanswered, mean_pool, total_ops, wall_cpu_s, calibration_informative_pools, calibration_anyok_rate, search_nodes.

## Hypotheses (pilot-confirmatory, 10 seeds)
H1 (search): LC_BITPACK_MM solves >= +10pp more than LC_V13_FIRSTFIT on LogicCirc at <=1.10x total ops. (addresses depth wall)
H2 (meta calibration signal): synthetic-ambiguity calibration yields informative_pools >= 20% of calibration tasks (vs 0% observed in RSE-1 LOO) and non-degenerate weights.
H3 (meta utility): LC_BITPACK_MM_META reduces wrong_rate vs LC_BITPACK_MM by >=3pp OR improves solve_rate by >=2pp (same search/op budget).
H4 (transfer): GD_MM_META or GD_MM shows no regression >2pp vs GD_V13_FIRSTFIT and improves >=2pp on at least one metric; evaluator weights transfer without hidden leakage.
H5 (honesty): any improvement must be reproducible by rerun script and offline verifier; negative results preserved.

## Decision rules
SUPPORTED only if direction matches and paired seed sign test p_holm < 0.05 (or p<0.05 for single primary). Otherwise NOT SUPPORTED / INCONCLUSIVE. Pilot-scale; no AGI/RSI claim.

## Leakage controls
- No hidden test rows used in search, calibration, evaluator training, or model selection.
- Synthetic ambiguity tasks generated from random programs / learn-task train splits only.
- Held-out test tasks evaluated once per arm.

## Artifacts
code, raw JSONL, summary JSON, analysis, verifier, this prereg.
