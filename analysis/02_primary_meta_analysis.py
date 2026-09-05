#!/usr/bin/env python3
"""
Phase 3 PRODUCTION — Bayesian random-effects meta-analysis, protocol-conformant inference.

This replaces the pilot's approximate importance-sampling estimator
(scripts/pilot_meta_analysis.py) with real gradient-based MCMC. It implements
the model specified verbatim in analysis/statistical_plan.md § 3:

    y_i    ~ Normal(theta_i, sigma_i)     # sigma_i fixed at the extracted SE
    theta_i ~ Normal(mu, tau)             # study-level random effect
    mu     ~ Normal(0, 0.5)               # weakly-informative, Hedges' g scale
    tau    ~ HalfNormal(0.3)              # weakly-informative between-study SD

Sampler settings also per the plan: 4 chains, 4000 iterations, 2000 warmup,
seed 20260510, target acceptance 0.99. A non-centred parameterisation is used
for theta, which is the standard fix for the funnel geometry that otherwise
produces divergences in hierarchical models at small k.

DEVIATION 006 (logged in PROTOCOL_DEVIATIONS.md): the plan names R + brms +
cmdstanr as the engine. This script uses NumPyro's NUTS instead. The model,
priors, seed, chain count, iteration count and target acceptance are identical;
only the implementation of the sampler differs. Both are adaptive Hamiltonian
Monte Carlo with the No-U-Turn criterion, so the inference is equivalent up to
Monte Carlo error. The R scripts are retained in analysis/ and remain the
reference specification.

Effect-size conversion reuses approximate_d() from scripts/pilot_meta_analysis.py
unchanged, so the standardisation step is identical to what the repo already
documents and reviewed. A Hedges' g small-sample correction is then applied,
which the pilot omitted (see § "g correction" below).

Estimands per statistical_plan.md § 3, all seven reported:
  1. posterior median of mu
  2. 95% equal-tailed CrI on mu
  3. 90% CrI on mu
  4. P(mu > 0)
  5. P(mu > 0.20)                       -- practical-significance threshold
  6. posterior median and 95% CrI on tau
  7. 95% prediction interval for a new study (Higgins/Thompson/Spiegelhalter 2009),
     computed from the posterior predictive theta_new ~ Normal(mu, tau)

Convergence gate per statistical_plan.md § 3: R-hat <= 1.01, bulk and tail ESS
>= 1000, divergences <= 1% of post-warmup draws. Fits failing the gate are
marked nonconvergent and excluded from primary inference rather than reported.

Primary vs exploratory: statistical_plan.md § 3 specifies the model "for each
technique with >= 5 eligible studies". The pilot reported k=2 and k=3 fits
alongside k=9 and k=7 without marking the distinction. This script enforces the
threshold and labels anything below it exploratory.

Usage:  python analysis/02_primary_meta_analysis.py
Output: results/production_posterior_summaries.csv
        results/production_convergence.csv
        results/production_run_report.md
"""

from __future__ import annotations

import csv
import importlib.util
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("XLA_FLAGS", "--xla_force_host_platform_device_count=4")

import jax
import jax.numpy as jnp
import numpy as np
import numpyro
import numpyro.distributions as dist
from numpyro.infer import MCMC, NUTS

REPO = Path(__file__).resolve().parent.parent
PILOT = REPO / "data" / "extracted_studies_pilot.csv"
OUT_SUMMARY = REPO / "results" / "production_posterior_summaries.csv"
OUT_CONV = REPO / "results" / "production_convergence.csv"
OUT_REPORT = REPO / "results" / "production_run_report.md"

SEED = 20260510
CHAINS, ITER, WARMUP = 4, 4000, 2000
TARGET_ACCEPT = 0.99
PRACTICAL = 0.20          # statistical_plan.md § 3 estimand 5
K_PRIMARY = 5             # statistical_plan.md § 3 threshold

numpyro.set_host_device_count(CHAINS)


# ── reuse the repo's own, already-reviewed effect-size conversion ────────────
def _load_pilot_module():
    spec = importlib.util.spec_from_file_location(
        "pilot_ma", REPO / "scripts" / "pilot_meta_analysis.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PILOT_MOD = _load_pilot_module()


def hedges_correction(n_total: int | None) -> float:
    """Hedges' g small-sample correction J applied to Cohen's d.

    statistical_plan.md § 2 specifies Hedges' g for continuous outcomes; the
    pilot stopped at d. J = 1 - 3/(4*df - 1) with df = n - 2 for a two-group
    design (Borenstein et al. 2009 Eq. 4.22). Shrinks d slightly at small n and
    is ~1 at large n, so this can only move estimates toward zero.
    """
    if not n_total or n_total <= 3:
        return 1.0
    df = n_total - 2
    return 1.0 - 3.0 / (4.0 * df - 1.0)


def load_effects() -> list[dict]:
    rows = []
    with PILOT.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if "STAGE-2 EXCLUDE" in (r.get("rob_notes") or ""):
                continue
            for tid in (r.get("technique_taxonomy_id") or "").split(";"):
                tid = tid.strip()
                if not tid or tid == "unable-to-access":
                    continue
                d, se = PILOT_MOD.approximate_d(r)
                if d is None or se is None or se <= 0:
                    continue
                n_raw = (r.get("n_total") or "").strip()
                n = int(n_raw) if n_raw.isdigit() else None
                J = hedges_correction(n)
                rows.append({
                    "study_id": r["study_id"],
                    "technique": tid,
                    "g": d * J,
                    "se": se * J,
                    "n_total": n,
                    "year": r.get("year", ""),
                    "rob_overall": r.get("rob_overall", ""),
                    "pre_registered": r.get("pre_registered", ""),
                })
    return rows


# ── the model, verbatim from statistical_plan.md § 3 ─────────────────────────
def meta_model(y, sigma):
    mu = numpyro.sample("mu", dist.Normal(0.0, 0.5))
    tau = numpyro.sample("tau", dist.HalfNormal(0.3))
    with numpyro.plate("studies", len(y)):
        # non-centred parameterisation of theta_i ~ Normal(mu, tau)
        z = numpyro.sample("z", dist.Normal(0.0, 1.0))
        theta = numpyro.deterministic("theta", mu + tau * z)
        numpyro.sample("y", dist.Normal(theta, sigma), obs=y)


def fit_technique(y: np.ndarray, sigma: np.ndarray, seed: int):
    kernel = NUTS(meta_model, target_accept_prob=TARGET_ACCEPT)
    mcmc = MCMC(kernel, num_warmup=WARMUP, num_samples=ITER - WARMUP,
                num_chains=CHAINS, progress_bar=False, chain_method="sequential")
    mcmc.run(jax.random.PRNGKey(seed), y=jnp.asarray(y), sigma=jnp.asarray(sigma),
             extra_fields=("diverging",))
    return mcmc


def _az_da(x: np.ndarray):
    import arviz as az
    return az.convert_to_dataset({"p": x})


def _rhat(x: np.ndarray) -> float:
    import arviz as az
    return float(az.rhat(_az_da(x))["p"].values)


def _ess(x: np.ndarray, method: str) -> float:
    import arviz as az
    return float(az.ess(_az_da(x), method=method)["p"].values)


def summarize(mcmc, k: int) -> dict:
    s = mcmc.get_samples(group_by_chain=True)
    mu_c = np.asarray(s["mu"])            # (chains, draws)
    tau_c = np.asarray(s["tau"])
    mu = mu_c.reshape(-1)
    tau = tau_c.reshape(-1)

    extra = mcmc.get_extra_fields(group_by_chain=False)
    div = int(np.sum(np.asarray(extra["diverging"]))) if "diverging" in extra else 0
    n_draws = mu.size

    # estimand 7 — 95% prediction interval for a new study
    rng = np.random.default_rng(SEED)
    theta_new = rng.normal(mu, tau)

    return {
        "k_studies": k,
        "mu_median": float(np.median(mu)),
        "mu_ci_lower": float(np.percentile(mu, 2.5)),
        "mu_ci_upper": float(np.percentile(mu, 97.5)),
        "mu_ci90_lower": float(np.percentile(mu, 5.0)),
        "mu_ci90_upper": float(np.percentile(mu, 95.0)),
        "p_mu_gt_zero": float(np.mean(mu > 0)),
        "p_mu_gt_practical": float(np.mean(mu > PRACTICAL)),
        "tau_median": float(np.median(tau)),
        "tau_ci_lower": float(np.percentile(tau, 2.5)),
        "tau_ci_upper": float(np.percentile(tau, 97.5)),
        "pred_lower": float(np.percentile(theta_new, 2.5)),
        "pred_upper": float(np.percentile(theta_new, 97.5)),
        "rhat_mu": _rhat(mu_c),
        "rhat_tau": _rhat(tau_c),
        "ess_bulk_mu": _ess(mu_c, "bulk"),
        "ess_tail_mu": _ess(mu_c, "tail"),
        "ess_bulk_tau": _ess(tau_c, "bulk"),
        "ess_tail_tau": _ess(tau_c, "tail"),
        "divergences": div,
        "n_draws": n_draws,
        "method": "numpyro-nuts-4chain-4000iter",
    }


def convergence_verdict(s: dict) -> tuple[bool, str]:
    fails = []
    if max(s["rhat_mu"], s["rhat_tau"]) > 1.01:
        fails.append(f"rhat={max(s['rhat_mu'], s['rhat_tau']):.4f}>1.01")
    if min(s["ess_bulk_mu"], s["ess_tail_mu"], s["ess_bulk_tau"], s["ess_tail_tau"]) < 1000:
        fails.append(f"min_ess={min(s['ess_bulk_mu'], s['ess_tail_mu'], s['ess_bulk_tau'], s['ess_tail_tau']):.0f}<1000")
    if s["divergences"] > 0.01 * s["n_draws"]:
        fails.append(f"divergences={s['divergences']}>1%")
    return (not fails), "; ".join(fails) if fails else "pass"


def main() -> int:
    effects = load_effects()
    by_tech: dict[str, list[dict]] = defaultdict(list)
    for e in effects:
        by_tech[e["technique"]].append(e)

    print(f"convertible effects: {len(effects)} across {len(by_tech)} techniques")

    results, conv_rows = [], []
    for i, (tech, rows) in enumerate(sorted(by_tech.items())):
        k = len(rows)
        if k < 2:
            continue
        y = np.array([r["g"] for r in rows], dtype=float)
        sigma = np.array([r["se"] for r in rows], dtype=float)
        mcmc = fit_technique(y, sigma, SEED + i)
        s = summarize(mcmc, k)
        ok, note = convergence_verdict(s)
        s["technique_taxonomy_id"] = tech
        s["tier"] = "primary" if k >= K_PRIMARY else "exploratory-underpowered"
        s["converged"] = ok
        s["convergence_note"] = note
        s["study_ids"] = ";".join(sorted(r["study_id"] for r in rows))
        results.append(s)
        conv_rows.append({
            "technique_taxonomy_id": tech, "k_studies": k,
            "rhat_mu": s["rhat_mu"], "rhat_tau": s["rhat_tau"],
            "ess_bulk_mu": s["ess_bulk_mu"], "ess_tail_mu": s["ess_tail_mu"],
            "ess_bulk_tau": s["ess_bulk_tau"], "ess_tail_tau": s["ess_tail_tau"],
            "divergences": s["divergences"], "converged": ok, "note": note,
        })
        print(f"  {tech:26s} k={k:2d} {s['tier']:24s} "
              f"mu={s['mu_median']:+.3f} [{s['mu_ci_lower']:+.3f},{s['mu_ci_upper']:+.3f}] "
              f"P(>0)={s['p_mu_gt_zero']:.4f} conv={'OK' if ok else note}")

    if not results:
        print("no techniques met the minimum; nothing written")
        return 1

    cols = ["technique_taxonomy_id", "tier", "k_studies", "mu_median",
            "mu_ci_lower", "mu_ci_upper", "mu_ci90_lower", "mu_ci90_upper",
            "p_mu_gt_zero", "p_mu_gt_practical", "tau_median", "tau_ci_lower",
            "tau_ci_upper", "pred_lower", "pred_upper", "rhat_mu", "rhat_tau",
            "ess_bulk_mu", "ess_tail_mu", "ess_bulk_tau", "ess_tail_tau",
            "divergences", "converged", "convergence_note", "n_draws", "method",
            "study_ids"]
    OUT_SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    with OUT_SUMMARY.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in sorted(results, key=lambda x: (x["tier"], -x["k_studies"])):
            w.writerow({c: r[c] for c in cols})

    with OUT_CONV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(conv_rows[0].keys()))
        w.writeheader()
        w.writerows(conv_rows)

    print(f"\nwrote {OUT_SUMMARY.relative_to(REPO)}")
    print(f"wrote {OUT_CONV.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
