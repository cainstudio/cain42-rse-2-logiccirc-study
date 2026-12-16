# Can the engine learn which circuit to pick?

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Negative result, 16 December 2026. Learning which gates are common did not help on puzzle families the engine had not practised on.** This was development work: no plan was published beforehand.

## Why we tried
The [follow-up](../REPORT.md) showed that a bigger search often finds the right circuit, but simple rules rarely pick it. Each puzzle leaves 256 functions that fit. So we tested three ways to pick one.

- **Smallest:** pick a smallest circuit, ties at random.
- **Most ways to write it:** count every way to write each function as a circuit of up to 13 parts, giving shorter ones more weight. No learning.
- **Learned:** the same count, but the weight of each kind of gate is learned from practice puzzles whose answers are known.

## Result
Ten random splits of the 20 generated puzzle families: practise on 10, test on the other 10. Every split has 600 test puzzles.

| Way of picking | Average right |
|---|---:|
| Smallest circuit | 9.8% |
| Most ways to write it, no learning | 12.0% |
| The same, with learned gate weights | 11.6% |

Learning did better than no learning on 4 splits, worse on 5 and the same on 1. The average change was -0.4 points. Counting ways to write a circuit beat picking a smallest one on 8 of 10 splits, by 2.2 points on average. That is a small gain, not yet tested on untouched puzzles. Every split is in [chooser.txt](chooser.txt).

## A trap we fell into first
Our first version practised and tested on different seeds but the same families. A plain lookup table of practice answers then scored 94%, because the generator makes only 36 different answers. We threw that version out. Within one seed, practice and test families are separate: 0 of 4,000 test answers also occurred in practice, so this does not by itself affect studies that kept to one seed.

## Limits
- The ten splits reuse the same 20 families, so they are not independent. We give no p-value.
- The weight given to circuit size in the version without learning (1/24) was chosen on puzzles from these same families, which may flatter it.
- Only one kind of learning was tested: nine weights, tuned by 120 random steps. Other kinds could do better.
- Counting every circuit works only because there are four inputs. Its computing cost was not matched against RSE-2's search, so do not compare these scores with RSE-2's.

## Who did what
Claude, an AI agent, designed the three rules, the learning method and the test. The engine's part was learning the nine weights.

## Check it
`bash verify.sh` in the main folder reruns the first split and compares it. To rerun all ten (about 10 minutes):
```
cd followup && gcc -O3 -o count_programs count_programs.c && ./count_programs > count_programs.bin
gcc -O2 -o learn chooser/learn.c -lm && python3 -B chooser/chooser.py 10 ./learn
```
