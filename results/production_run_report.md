# Phase 3 production run — results

> **The pooled results are withdrawn, December 2026.** Do not cite the effect sizes on this page, including gain framing (0.35) and loss framing (0.32). All seven loss-framing effects are the same seven numbers used for gain framing. Those studies compare the two against each other, so both can't win. The code also drops the direction of F and t results, which makes them positive whichever side won. In a simulation with no real effect, that method reported one about half the time. See Deviation 011 and `scripts/check_directions.py`.

**Run date:** 2026-09-04 · **Engine:** NumPyro NUTS, 4 chains × 4000 iterations (2000 warmup), seed 20260510, target acceptance 0.99 · **Script:** `analysis/02_primary_meta_analysis.py` · **Deviations:** 006, 007, 008

This supersedes the pilot importance-sampling estimates in `results/pilot_posterior_summaries.csv`. Those were labelled a rough approximation by their own docstring. These are exact MCMC.

---

## What cleared the planned bar

`analysis/statistical_plan.md` § 3 sets the primary model at **k ≥ 5 eligible studies**. Out of 39 named techniques in the taxonomy, **two** reach it.

| Technique | k | Hedges' g | 95% CrI | P(g>0) | P(g>0.20) | τ | 95% prediction interval |
|---|---|---|---|---|---|---|---|
| gain-framing | 9 | **0.35** | [0.25, 0.46] | 1.000 | 0.996 | 0.05 | [+0.16, +0.56] |
| loss-framing | 7 | **0.32** | [0.21, 0.44] | 1.000 | 0.980 | 0.05 | [+0.10, +0.55] |

Both prediction intervals exclude zero. That is the strong claim available here: a *new* study of message framing, drawn from the same population, is predicted to land between +0.16 and +0.56 for gain framing. Heterogeneity is low in both (τ ≈ 0.05), meaning the effect is not only positive but boringly consistent across the corpus.

## What did not clear it

Four techniques produced posteriors but sit below the k ≥ 5 threshold and are reported as **exploratory-underpowered**, never as findings.

| Technique | k | Hedges' g | 95% CrI | P(g>0) | τ | 95% prediction interval |
|---|---|---|---|---|---|---|
| regulatory-fit | 3 | 0.47 | [0.18, 0.70] | 0.995 | 0.11 | [−0.04, +0.91] |
| commitment-consistency | 2 | 0.55 | [0.09, 0.85] | 0.988 | 0.15 | [−0.18, +1.08] |
| extreme-anchor | 2 | 0.39 | **[−0.14, +0.77]** | 0.935 | 0.31 | [−0.60, +1.18] |
| social-proof | 2 | 0.68 | **[−0.03, +1.26]** | 0.970 | 0.53 | [−0.74, +1.88] |

Every one of these has a prediction interval spanning zero. At k=2 the model is largely reporting the prior plus two data points.

## The correction to the pilot summary

The README previously stated that "five of six have CrIs cleanly excluding zero AND exceeding the d=0.2 practical-significance threshold with P>0.99." Under exact MCMC that is wrong on both counts.

- **Four** of six credible intervals exclude zero, not five. Extreme-anchor and social-proof both include it.
- **Two** of six clear P(g > 0.20) at the 0.99 level, not five. The others land at 0.97, 0.95, 0.91 and 0.80.

Logged as Deviation 007. The pilot's point estimates were close: every production median sits within 0.04 of its importance-sampling counterpart, which is the agreement you would expect between a decent approximation and exact inference. What the approximation got wrong was interval width, and interval width is what the claim rested on.

## Convergence

Every fit passed the § 3 gate on the first attempt.

| Diagnostic | Gate | Worst observed |
|---|---|---|
| R-hat | ≤ 1.01 | 1.0038 |
| Bulk / tail ESS | ≥ 1000 | 1648 |
| Divergent transitions | ≤ 1% of draws | 0 |

Zero divergences across all six fits. Per-technique diagnostics are in `results/production_convergence.csv`.

## The number that actually matters

39 techniques entered the taxonomy. 15 have no peer-reviewed empirical study behind them at all. Of the remainder, exactly **two** have enough extracted evidence to support a primary meta-analysis under the planned threshold, and both of them are message-framing effects at roughly g ≈ 0.33.

Neither is a closing technique in the sense the sales-training industry sells one. The two survivors are decisions about how to word a message, and their effect is about a third of a standard deviation.

## Standing limits on this run

- The corpus is the 44-row Phase-2 extraction, not the full Stage-1 screen. Extraction is the binding constraint, not search.
- 26 of the 44 rows produced a convertible effect size. The rest reported narrative results, unadjusted F-statistics without degrees of freedom, or nothing extractable from the open-access version.
- Effect-size conversion is the repo's existing `approximate_d()`, unchanged, with Hedges' *g* correction added. Conversions from η², F and t are approximations, and `LIMITATIONS.md` covers what that costs.
- Public-databases-only search (Deviation 001) leaves an estimated 5–15% coverage gap in older marketing-journal records.
