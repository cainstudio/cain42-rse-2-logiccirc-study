# CAIN-42 RSE-2: why better search does not solve LogicCirc

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

External verification of CAIN-42: [Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) (signed paid offline review, 165 checks across 100 repositories) · [Darla Brown](https://zenodo.org/records/25246277) (signed reproduction of the frozen KSR-81R engine, 14 of 14 main checks; run output not public yet). Neither covers this study, which is an internal study.

## Result, 16 December 2026: negative, and now explained
RSE-2 tried to break a known wall: CAIN-42's engines solve only about 9% of LogicCirc, a set of small logic-circuit puzzles. It tested a new search and a new way of choosing between candidate answers. **Neither solved more tasks.**

A follow-up looked for the reason. Each puzzle shows 8 of the 16 rows of a truth table, so **256 different circuits fit every puzzle perfectly**. With ten times the search budget, the right circuit is among the candidates in **62%** of puzzles, but simple rules pick it in only 9% to 16%. So the harder part is choosing between circuits that all fit.

> **Correction, 16 December 2026 (v1.0.1).** The first version of this page said that even a perfect search would solve only 12.1%, and that the wall was not search. That was wrong. 12.1% assumes ties between equally small circuits are broken at random. With every tie broken correctly, a smallest-circuit rule could reach 27%, and other rules could go higher. A bigger search also does help to *find* the right circuit. RSE-2's own results are unchanged.

## RSE-2: ten seeds (141-150)
| Version | Right | Wrong | No answer |
|---|---:|---:|---:|
| **Logic circuits** (440 answers) | | | |
| Baseline search | 9.3% | 71.6% | 19.1% |
| New search (bit-packed, meet in the middle) | 9.1% | 53.0% | 38.0% |
| New search + new evaluator | 8.9% | 53.2% | 38.0% |
| New search at the baseline's compute | 2.3% | 40.7% | 57.0% |
| **Grid puzzles** (440 answers) | | | |
| Baseline | 73.4% | 9.1% | 17.5% |
| Smallest-program rule carried over | 70.2% | 12.3% | 17.5% |

- **H1, the new search solves more:** not supported. It also used twice the operations.
- **H2, made-up practice puzzles give the evaluator something to learn from:** supported, as a diagnostic only.
- **H3, the new evaluator chooses better:** not supported.
- **H4, the gains carry over to grids:** it got worse (-3.2 points, p = 0.004).
- **Generations:** nothing worth passing on was found, so no second generation was run.

## Follow-up: where the right circuits go
There are only 65,536 functions of four inputs, so the smallest circuit for each one can be computed exactly.

| On RSE-2's 440 tasks | Right |
|---|---:|
| RSE-2 baseline | 9.3% |
| Perfect search, pick a smallest fitting circuit, ties at random | 12.1% |
| The same, if every tie were broken correctly (upper bound for this rule) | 27% |

**Absent, or found and lost?** On the 224 distinct tasks ([data](followup/absent_or_lost.txt)):

| RSE-2's bottom-up search | Right circuit among the candidates | First one picked is right | Smallest one is right |
|---|---:|---:|---:|
| 3,000 operations (RSE-2's budget) | 8.9% | 6.2% | 5.8% |
| 30,000 operations | 61.6% | 8.5% | 15.6% |
| 300,000 operations | 79.9% | 8.5% | 15.6% |

At RSE-2's budget the right circuit is mostly never found. With more search it is mostly found and then not chosen.

In 73% of tasks, at least one wrong circuit is smaller than the true one. So an evaluator that sees only circuit size and the rows shown has little to go on.

**Asking for evidence helps.** On 400 new tasks, the solver could ask for extra rows. With three, choosing the rows on which small circuits disagree most solved 57.2%, against 48.5% for random rows (better on 17 of 20 seeds). With one extra row it was slightly worse. This makes the task easier, so do not compare it with the scores above. Details: [followup/REPORT.md](followup/REPORT.md).

**Can the engine learn to choose? Not this way.** We let it learn which gates are common from practice puzzles, then tested it on puzzle families it had not seen. It picked the right circuit in 11.6% of puzzles, against 12.0% for the same rule without learning and 9.8% for picking a smallest circuit. Development only. Details: [followup/chooser/REPORT.md](followup/chooser/REPORT.md).

## Read these limits
1. **The plan was not published beforehand.** File times on our server show it was written about four minutes before the results, but outsiders cannot check that. Treat RSE-2 as exploratory. The follow-up had no plan at all.
2. **"Fewer wrong answers" is not better judgement.** RSE-2's report calls H1b supported. That test was not in the plan, and the new search mainly answered fewer tasks (62% against 81%) and got no more right.
3. **The plan and the run differ.** The plan said the new evaluator would be tested on grids. The runner tested a simple smallest-program rule there instead.
4. **The tasks are not all different.** The same 24 hand-written puzzles appear in all ten seeds, in both domains, so the seeds are not fully independent and the p-values are too confident.
5. **Neither 12.1% nor 27% is a ceiling for every rule.** Both describe picking a smallest circuit.
6. The table of all functions works only because there are four inputs.
7. A code comment in `domains.py` says 9 rows are shown. The code shows 8.
8. RSE-2 refers to an earlier pilot, RSE-1, that has not been published.

## Who did what
AI agents designed and wrote all of this. One agent ran RSE-2; another (Claude) reran it and wrote the follow-up and this page. Asking for the most disputed row is a standard idea, called active learning. None of it is a discovery by CAIN-42.

## Check it
Python 3 (standard library) and a C compiler. The whole check takes a few minutes.
```
bash verify.sh
```
It checks the file hashes, runs RSE-2's own checks, reruns all of RSE-2 and compares every row, and recomputes the follow-up. `rse2/` is exactly as the first agent left it, apart from Python cache files. [This check has already found 0 differences in 3,080 rows](followup/RERUN.txt), CPU time aside.

Earlier work: [V13](https://github.com/cainstudio/cain42-superorganism-v13-meta-eval-transfer), where these puzzles come from.
