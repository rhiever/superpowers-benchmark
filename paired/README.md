# Paired Codex study

[Article](https://www.randalolson.com/2026/12/12/superpowers-plugin-coding-agent/) | [Results by model](results.csv) | [Task manifest](../data/tasks.json)

Across 42 issues, plain Codex solved 53.8% of attempts and adapted Superpowers solved 52.3%. The paired difference was −1.58 percentage points (95% interval −4.59 to +1.21). Mean runtime rose 92% and mean estimated cost rose 87%.

## Reproduce the analysis

From the repository root with Python 3.12 or newer, run these commands in a virtual environment.

```sh
cd paired
python -m pip install -r requirements.txt
python analyze.py
python charts.py
```

The scripts regenerate results.csv, print the delegation comparison, and draw the 3 figures. Local fonts and spacing may differ from the article. No agent calls or credentials are needed.

## Design

The study used the 42 issues and grading rules in the parent repository. Each model had 5 fresh attempts per issue per workflow at high reasoning effort. The adapted Superpowers v7.0.2 workflow treated requirements as settled and implemented the plan inline. The 60-minute limit included reviewer waits. Graders tested saved patches even at timeout.

In attempts.csv, pair rows by task, model, and repeat. A score of 1 means all required checks passed. Technical startup failures invalidated 40 of 840 matched sets. We excluded the entire affected set before comparing workflows. The file contains the remaining 800 pairs. Blank USD fields exclude 7 pairs with incomplete usage from cost analysis only. Costs are estimates from token usage across the main agent and subagents, including cached inputs. The CSV supplies the per-attempt estimates as inputs.

Average repeats within each issue and model, then give each combination equal weight. Solve rates are fractions. Changes are percentage points for solves and percent changes in the arithmetic means for minutes and USD. The 95% percentile intervals use 10,000 paired bootstrap draws of repositories within each suite, preserving suite weights. Model intervals are unadjusted for multiple comparisons.

## Delegation experiment

In delegation.csv, compare inline implementation with subagent implementation and review under Superpowers. These pairs form a separate comparison and can reuse inline attempts. The main and coding columns estimate role costs from thread activity. The total includes review and other work. Use both members of each pair for cost or omit the pair.

Luna took 45% longer across 210 pairs and cost 34% more across 177 complete cost pairs. The 33 delegated timeouts lack complete costs. Terra, Sol, and Astra have only 49, 6, and 7 complete cost pairs respectively. These partial samples support descriptive comparisons only.
