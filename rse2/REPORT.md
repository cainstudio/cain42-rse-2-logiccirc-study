# CAIN-42 RSE-2 Report (isolated cycle, 2026-12-16)

Status: AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. LEVEL E: NOT ESTABLISHED. Independent external replications: 0.

## Verdict
1. Meta-evaluator failure cause identified: RSE-1 LOO calibration produced 0 informative pools because hidden-correct candidates were absent; synthetic ambiguity calibration (self-generated, no benchmark hidden leakage) produced informative pools in 10/10 seeds (mean 68.9% of multi-candidate pools).
2. New evaluator architecture did not improve benchmark correctness: synthetic-ambiguity meta selector had no solve/wrong gain over first-fit/MDL on LogicCirc (delta solve -0.0023, p=1; delta wrong +0.0023, p=1).
3. Bit-packed meet-in-the-middle reduced wrong answers from 71.6% to 53.0% (delta -18.6pp, p=0.00195) at ~2x ops, but did not improve solve rate (9.09% vs 9.32%, p=1). Under equal compute (1500 MITM ops/task vs 3000 baseline), solve collapsed to 1/44 per seed and wrong remained high (179/440). Search-depth wall not overcome.
4. Transfer to Grid2D with MDL/inherited selector regressed (solve -3.18pp, p=0.0039; wrong +3.18pp, p=0.0039; ops 2.55x). No transferable discovery established.
5. No multi-generation compounding cycle was triggered because no primary invention met improvement criteria.

## Key measured arms (10 seeds, 44 tasks/seed LogicCirc, 44 tasks/seed Grid)
| Arm | solve | wrong | pool | ops | CPU s |
|---|---:|---:|---:|---:|---:|
| LC_BASE_FIRSTFIT | 9.32% | 71.59% | 3.87 | 653,304 | 0.776 |
| LC_BITPACK_MM | 9.09% | 52.95% | 7.02 | 1,305,735 | 1.635 |
| LC_BITPACK_MM_MDL | 9.09% | 52.95% | 7.02 | 1,305,735 | 1.571 |
| LC_BITPACK_MM_META | 8.86% | 53.18% | 7.02 | 1,305,735 | 1.618 |
| LC_BITPACK_BU_META | 7.05% | 73.86% | 3.87 | 653,304 | 0.852 |
| GD_V13_FIRSTFIT | 73.41% | 9.09% | 0.82 | 411,225 | 4.319 |
| GD_MDL_TRANSFER | 70.23% | 12.27% | 4.02 | 1,047,489 | 11.341 |

## Hypotheses
- H1 (MM search improves solve at <=1.10x ops): NOT SUPPORTED.
- H1b (MM reduces wrong answers): SUPPORTED descriptively and by sign test, but not a correctness breakthrough and cost ~2x.
- H2 (synthetic ambiguity creates informative calibration): SUPPORTED (diagnostic).
- H3 (meta evaluator improves correctness/overfit): NOT SUPPORTED.
- H4 (inherited selector transfers to Grid without regression): REGRESSION.
- H5 (reproducible/verifiable): PASS (offline verifier 9/9, raw summaries recomputed).

## Negative findings preserved
- Candidate count increase ≠ improvement; RSE-2 again shows larger pools can reduce wrong answers without solving more tasks.
- Synthetic ambiguity labels solved the calibration informativeness bottleneck but selector weights did not discriminate real candidate quality.
- Bit-packing + MITM is computationally viable but fails under equal-compute and does not cross the depth wall.
- Grid transfer regressed; no reusable inheritance discovered.

## Artifacts
- PREREGISTRATION.md, engine/rse2_engine.py, engine/base_v13_engine.py, engine/domains.py, experiments/run_rse2.py, experiments/analyze_rse2.py, raw/rse2_rows.jsonl, raw/rse2_seed_summaries.jsonl, raw/rse2_provenance.jsonl, raw/rse2_analysis.json, raw/rse2_environment.json, verifier/verify_rse2_offline.py, raw/equal_compute_followup.txt, notes/EQUAL_COMPUTE_FOLLOWUP.md.

## Next bounded milestone
Investigate why real LogicCirc candidate features do not align with synthetic-ambiguity-trained weights; instrument hidden-correct prevalence in real candidate pools and test domain-adaptive calibration built from solved learn tasks with cross-task held-out candidates. Separately, pursue true search-representation change (e.g., SAT/SMT-based solver for small truth-table circuits or grammar-constrained enumerator) with equal compute; no inherited primitive promoted this cycle.
