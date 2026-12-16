# RSE-2b: where LogicCirc's right circuits go

> **Corrected on 16 December 2026 (v1.0.1).** The first version called 12.1% the ceiling and said the wall was not search depth. 12.1% assumes random tie-breaking. With every tie broken correctly the same rule could reach 27%, and a later check (`absent_or_lost.txt`) shows that ten times the search budget puts the right circuit among the candidates in 62% of tasks. The corrected text is below; the first version is in the git history.

16 December 2026. Exploratory follow-up to RSE-2, written by an AI agent (Claude). Not preregistered.
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## Finding
Each task shows 8 of 16 truth-table rows, so 256 different circuits fit every task perfectly. At RSE-2's budget the right circuit is mostly not found. At ten times the budget it is mostly found (62%) and then not chosen (9% to 16%).

The smallest circuit for all 65,536 four-input functions can be computed exactly in under a second (`minsize.c`). That gives an unlimited-budget search. On RSE-2's own 440 scored tasks:

| | Solved |
|---|---|
| RSE-2 baseline | 9.3% |
| RSE-2 bit-packed, meet in the middle | 9.1% |
| Perfect search, then pick a smallest fitting circuit, ties at random | 12.1% |
| The same with every tie broken correctly: upper bound for this rule | 27% |

In 73% of tasks at least one wrong circuit is strictly smaller than the true one.

## What this explains
- **Search (RSE-2, H1):** more search finds many more right circuits, but a simple picking rule turns few of them into solved tasks.
- **Evaluator (RSE-2, H3):** judged only on size and the rows shown, the true circuit usually looks no better than several wrong ones. A useful evaluator needs other information, such as which kinds of circuit tend to be true. Whether that can be learned fairly has not been tested here.

## A direction that does work: ask for the right rows
400 new tasks, seeds 1001-1020. The solver may ask for extra rows. SPLIT asks for the row on which small fitting circuits disagree most; RANDOM asks for any unseen row.

| Extra rows | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| RANDOM | 9.3% | 19.5% | 32.8% | 48.5% | 63.3% | 75.6% |
| SPLIT | 9.3% | 18.0% | 33.5% | **57.2%** | **75.9%** | **87.5%** |

With 3 extra rows SPLIT won on 17 of 20 seeds. With 1 it was slightly worse.

## Limits
- Asking for rows changes the task, so these scores do not compare with earlier LogicCirc results.
- Neither 12.1% nor 27% limits every possible rule. Both describe picking a smallest circuit.
- RSE-2's 24 hand-written tasks are identical in all 10 seeds, so its 440 tasks are 224 distinct ones and its seeds are not fully independent.
- `SPLIT` is a standard idea (active learning, query by committee), designed here by the AI agent, not by CAIN.
- A table of every function works only because there are 4 inputs. It does not scale past about 5.

## Check it
`cd followup && gcc -O3 -o minsize minsize.c && ./minsize > size.bin && python3 -B ceiling.py` (seconds; needs a C compiler and the `rse2/` folder beside this one).
