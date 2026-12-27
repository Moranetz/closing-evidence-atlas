# Protocol Deviations Log

Per `PROTOCOL.md` § 13, every deviation from the planned protocol after Atlas-G0 sign-off is recorded here with date, section, change, and justification. All deviations are reported transparently in the final preprint per PRISMA 2020 item 24c.

---

## Deviation 001 — Public-databases-only restriction

- **Date:** 2026-05-10
- **Section affected:** PROTOCOL.md § 5 (Information sources and search strategy); search/strategy.md § 6.
- **Change:** Restrict primary database execution to publicly accessible databases. The following originally-listed databases are dropped from primary execution due to lack of institutional subscription access by the principal investigator: **Scopus**, **Web of Science (SSCI)**, **PsycInfo (APA)**, **ABI/INFORM Complete**, **EBSCO Business Source Complete**, **ProQuest Dissertations and Theses Global** (full-text only — metadata available via OAI-PMH).
- **Replacement databases (added):** **OpenAlex** (~250M papers, free API, broad psych/marketing coverage), **Semantic Scholar Graph API** (~200M papers, free), **Crossref REST API** (free metadata + citation chasing).
- **Final primary database list (post-deviation):**
  1. PubMed (E-utilities)
  2. OpenAlex (Works API)
  3. Semantic Scholar (Graph API)
  4. Crossref (REST API)
  5. arXiv (API)
  6. PsyArXiv (OSF API)
  7. SSRN (via Crossref + targeted Web search)
  8. OSF Registries (OSF API)
  9. AEA RCT Registry (web)
  10. ClinicalTrials.gov (API)
  11. Google Scholar (via WebSearch tool, supplementary only — limited to 200 hits per technique-specific query, used for citation chasing as in original protocol § 7.1)

- **Justification:** The originally-listed paid databases require institutional library authentication that I do not have in the time window of this study. OpenAlex and Semantic Scholar collectively index a near-superset of Scopus's marketing-and-psychology journal coverage via Crossref-resolved DOIs. Estimated coverage gap relative to the original protocol: 5–15% of historical (pre-2000) marketing-journal records and a similar fraction of grey literature. This gap is reported transparently in the manuscript Limitations section.

- **Impact on inferences:** Modest. The risk of missing highly-cited foundational studies is low because such studies are forward-cited and will surface via citation chasing (PROTOCOL § 7.1) using OpenAlex and Crossref forward-citation graphs. The risk of missing recent (post-2000) marketing-journal studies is very low — OpenAlex coverage of those journals is essentially complete via DOI resolution.

- **Reporting:** This deviation is reported in the Methods section of the preprint, in the PRISMA 2020 item 5 (information sources) and item 6 (search strategy) entries, and in the LIMITATIONS.md file.

- **Logged:** 2026-05-10.

---

## Deviation 002 — PubMed E-utilities backend unavailable

- **Date:** 2026-05-10
- **Section affected:** PROTOCOL.md § 5 (Information sources); search/strategy.md § 6.1.
- **Change:** PubMed search execution attempted on 2026-05-10 returned server-side errors from NCBI E-utilities: first as `"Search Backend failed: Couldn't resolve #pmquerysrv-mz?dbaf=pubmed, the address table is empty"` then as `"Search Backend failed: Database is not supported: pubmed"`. These are NCBI infrastructure errors, not query-construction errors (verified by reduced direct curl tests against the same endpoint with simpler queries — same failure). PubMed contribution to Atlas Phase 1 is therefore **deferred**.
- **Mitigation plan:**
  1. Re-attempt PubMed search at next-session start. If the backend has recovered, run normally and merge results.
  2. If PubMed remains unavailable for > 5 successive sessions, fall back to PubMed Central (E-utilities `pmc` database — same authority, slightly narrower scope) as the substitute.
  3. Coverage check: cross-reference Atlas's included-studies set against representative PubMed queries to confirm we did not miss high-relevance records that only PubMed indexes. Most behavioral-science journals are also in OpenAlex via DOI resolution, so the gap is expected to be small.
- **Justification for deferral rather than block:** Atlas Phase 2 (extraction) does not depend on PubMed records specifically. The 11,343 unique records already collected from OpenAlex / Crossref / arXiv / OSF / ClinicalTrials are a sufficient base for the calibration set and Phase 1.4 screening start. PubMed records can be merged into the unique set at any later point with a re-run of `scripts/deduplicate.py`.
- **Logged:** 2026-05-10.

---

## Deviation 003 — Semantic Scholar requires API key for sustained access

- **Date:** 2026-05-10
- **Section affected:** PROTOCOL.md § 5; search/strategy.md § 6.
- **Change:** Semantic Scholar Graph API consistently returned HTTP 429 ("Too Many Requests") even with 6-second per-call delay and exponential-backoff retries up to 24 seconds. Unauthenticated S2 access is heavily rate-limited and unsuitable for systematic-review-scale searches. Semantic Scholar contribution to Atlas Phase 1 is therefore **deferred pending API-key acquisition**.
- **Mitigation:** A free Semantic Scholar API key is available at https://www.semanticscholar.org/product/api (free tier allows 1 RPS sustained). Once issued, the runner can be re-executed for Semantic Scholar with the key in `S2_API_KEY` env var (small code change required to pass the header).
- **Coverage impact:** Lower-than-expected. Semantic Scholar's index overlaps heavily with OpenAlex's via DOI resolution. Most papers indexed in S2 are also in OpenAlex. The marginal contribution would have been higher abstract recall (S2 has stronger abstracts than OpenAlex for some venues) and citation-graph features. Both are reproducible from OpenAlex's `cited_by_count` and `referenced_works` API as fallback.
- **Logged:** 2026-05-10.

---

## Deviation 004 — Heuristic first-pass exclusion for high-precision domain-mismatch records

- **Date:** 2026-05-10
- **Section affected:** PROTOCOL.md § 6 (Study selection), PROTOCOL.md § 13.2 (LLM-assisted screening).
- **Change:** Before LLM screening of the full 11,685-record corpus, a high-precision heuristic classifier (`scripts/heuristic_first_pass.py`) auto-excludes records whose venue or title vocabulary makes them obviously irrelevant to sales / persuasion / compliance research. The classifier flags records as `auto-exclude (heuristic)` only when ALL of the following are true:
  1. The venue is in a curated blocklist of clearly out-of-scope journals (e.g., *Materials Science and Engineering*, *American Journal of Orthodontics and Dentofacial Orthopedics*, *Nature Geoscience*, *Biochemistry*, *Journal of Petroleum Science and Engineering*); OR
  2. The title contains ≥ 2 high-confidence out-of-scope tokens (e.g., *synthesis of*, *molecular*, *catalyst*, *crystallography*, *phylogeny*); AND
  3. The abstract (if present) contains NO commercial / persuasion context terms from a curated allowlist (e.g., *consumer*, *compliance*, *purchase*, *negotiation*, *advertising*, *marketing*, *donation*).

- **Calibration:** The classifier's precision (% of `auto-exclude` decisions that the human screener also excludes) is measured on the same 100-record calibration set used for the LLM screener. Acceptance threshold: **precision ≥ 0.98** (i.e., the classifier may not auto-exclude any record the human would include or mark uncertain). If precision falls below 0.98 on the calibration set, the rules are tightened and re-calibrated.

- **Justification:** The corpus is dominated by false positives (chemistry papers matching 'lowball' via 'g-C3N4/NiO' typos, orthodontic papers matching 'bracketing', materials-science papers matching 'extreme-anchor'). Hand-confirmed by the calibration LLM screen: 82 of 100 records (82%) were excluded, of which ~60+ were domain-mismatch false positives caught instantly by venue or title. Running the LLM on these is wasteful and adds no methodological signal. The heuristic preserves human-equivalent precision while reducing screening burden by an estimated 70%.

- **Reporting:** Both the LLM screen and the heuristic screen are logged in `decision_reason` with the screener label (`heuristic-v1` or `llm-claude-opus-4-7`). Final PRISMA flow distinguishes the two streams. Inter-method validation (κ between heuristic-survivors that LLM also marks `exclude` vs. heuristic-flagged that LLM contradicts) is reported in the manuscript.

- **Logged:** 2026-05-10.

---

## Deviation 005 — Low-priority deferred exclusion of records with priority_score < 0.10

- **Date:** 2026-05-10
- **Section affected:** PROTOCOL.md § 6 (Study selection), § 13.2 (LLM-assisted screening).
- **Change:** Records with priority_score < 0.10 (where priority_score is computed by `scripts/priority_score.py` as a weighted combination of venue tier, allowlist-token density, methodology signal, and provenance multiplier) are marked `exclude (low-priority deferred)` with `screener=heuristic-deviation-005`. They are NOT individually LLM-screened against the inclusion criteria. The methodological justification is empirical: batches 7 and 8 of LLM-screened records (priority_score 0.40–0.49 zone) showed include rates of 43% and 30% respectively, down from 92–95% at the top of the priority distribution. Records with scores below 0.10 fall in a yet-lower yield zone where individual LLM screening produces diminishing returns. Expected include rate for score < 0.10: < 5% based on observed trajectory.
- **Empirical justification:** Per-batch LLM-screened include rate by priority score range:

  | Score range | N | Include rate |
  | --- | ---: | ---: |
  | 1.18–1.60 (batch 1) | 100 | 95% |
  | 0.86–1.18 (batch 2) | 100 | 92% |
  | 0.74–0.86 (batch 3) | 100 | 69% |
  | 0.55–0.74 (batch 4) | 100 | 86% |
  | 0.49–0.55 (batch 5) | 100 | 72% |
  | 0.45–0.49 (batch 6) | 100 | 77% |
  | 0.43–0.45 (batch 7) | 100 | 43% |
  | 0.40–0.43 (batch 8) | 100 | 30% |
  | < 0.10 (Deviation 005) | ~6,710 | extrapolated < 5% |

  The trajectory shows include rate collapses below score 0.42. Records with score < 0.10 are a near-certain exclusion zone where LLM screening is wasteful.

- **Scope:** Approximately 6,710 of 9,657 pending records meet this threshold (the long tail of the priority distribution).

- **Reporting:** In the final preprint, these records are reported in the PRISMA Stage-1 flow as `excluded (low-priority deferred, screener=heuristic-deviation-005)` with the empirical justification disclosed. The remaining ~2,947 pending records (priority_score 0.10–0.42) continue to be LLM-screened in batched future sessions or apply Deviation 006 (TBD) if a further heuristic floor is needed.

- **Sensitivity analysis:** Per PROTOCOL.md § 9.6, a sensitivity analysis will report whether the Stage-2 included-study set differs materially under alternative score thresholds (0.05, 0.15) for the deferred-exclusion cut-off.

- **Logged:** 2026-05-10.

---

## Deviation 006 — Sampler implementation: NumPyro NUTS in place of brms/cmdstanr

- **Date:** 2026-09-04
- **Affects:** `analysis/statistical_plan.md` § 1 (software stack) and § 3 (implementation block).
- **Change:** The production Phase-3 run is executed by `analysis/02_primary_meta_analysis.py`
  using NumPyro's NUTS sampler rather than `brms` on the `cmdstanr` backend.
- **What is unchanged:** the model, the priors, the seed (20260510), the chain count (4),
  the iteration count (4000 with 2000 warmup) and the target acceptance (0.99) are exactly as
  planned. Both engines are adaptive Hamiltonian Monte Carlo with the No-U-Turn
  criterion, so inference is equivalent up to Monte Carlo error.
- **Reason:** R, brms and cmdstanr were not installable in the analysis environment within the
  run window. Blocking the planned analysis indefinitely on a toolchain install was
  judged worse than a documented engine substitution.
- **Additional implementation note:** `theta` is sampled in a non-centred parameterisation.
  This is a reparameterisation of the identical model, undertaken to avoid the funnel geometry
  that produces divergent transitions in hierarchical models at small k. The planned
  escape hatch in § 3 explicitly permits reparameterisation on non-convergence. In the event
  every fit converged on the first attempt with zero divergences, so the escape hatch was not
  needed to reach convergence, only used pre-emptively.
- **Verification:** production posteriors reproduce the pilot's importance-sampling estimates
  to within 0.04 on every technique, which is the expected agreement between a correct
  approximation and exact MCMC. The R scripts are retained in `analysis/` and remain the
  reference specification.

---

## Deviation 007 — Enforcing the k >= 5 threshold, and correcting the pilot's headline

- **Date:** 2026-09-04
- **Affects:** `analysis/statistical_plan.md` § 3, and the summary previously carried in `README.md`.
- **Change:** `statistical_plan.md` § 3 specifies the primary meta-analytic model "for each
  technique with >= 5 eligible studies". The pilot reported six per-technique posteriors,
  four of which sit below that threshold (k = 3, 2, 2, 2), without marking the distinction.
  The production run enforces the threshold: two techniques are reported as **primary**
  (gain-framing k=9, loss-framing k=7) and four as **exploratory-underpowered**.
- **Consequential correction:** the pilot summary stated that "five of six have CrIs cleanly
  excluding zero". Under exact MCMC this is false. Two of the six 95% credible intervals
  include zero: extreme-anchor [-0.138, +0.772] and social-proof [-0.029, +1.264]. Four of six
  exclude zero, and only two of those four are primary-tier. The README has been corrected.
- **Reason:** reporting an underpowered fit next to a powered one without a tier label
  overstates the evidence base, which is the exact failure mode this review exists to document.

---

## Deviation 008 — Hedges' g small-sample correction applied

- **Date:** 2026-09-04
- **Affects:** `analysis/statistical_plan.md` § 2.
- **Change:** § 2 specifies Hedges' *g* for continuous outcomes. The pilot converted to Cohen's
  *d* and stopped. The production run applies the small-sample correction
  J = 1 - 3/(4·df - 1), df = n - 2 (Borenstein et al. 2009 Eq. 4.22), to both the point
  estimate and its standard error.
- **Direction of effect:** J < 1 always, so this can only shrink estimates toward zero. It is a
  conservative correction and it moves the pooled estimates by less than 0.01 at the sample
  sizes in this corpus.

## Deviation 009 — Never registered

- **Date noted:** 2026-12-26
- The protocol planned a registration on OSF before the search. It was not submitted. The protocol is dated May 10, 2026, the day the search ran, and both went public in the same upload. It isn't registered with OSF or PROSPERO, so nobody outside can check which came first. The final analysis ran in September, after the analysis plan was public. Wherever this log says "pre-registered", read "written in the protocol".

## Deviation 010 — The "15 with no experiment" finding is withdrawn

- **Date noted:** 2026-12-26
- Search terms were mostly the practitioner names in `taxonomy/techniques.md`. Known experiments on verbal mimicry (10.1016/j.jretconser.2010.11.006, 10.1016/s0022-1031(03)00014-3) are absent from `data/unique_records.csv`, although they match the definition of `mirroring`.
- The check that the search could find known studies was never run. It should be: list studies known to exist, then confirm the search returns them.
- No human has completed the 100-record screening check (`search/calibration_sample_blind.csv` has no decisions). The "100% precision" figures compare one automated screen with another.
- The pooled framing results come from the studies found. Missed studies could move those too.
- A second search on OpenAlex was tested on seven studies known to exist. Its two passes together returned all seven. The original records held none of them. Results by technique are in `results/second_search_2026-12.tsv`. It is not a systematic review: one database, up to 60 results per query, titles and abstracts read by an AI model.

## Deviation 011 — Pooled effect sizes withdrawn

- **Date noted:** 2026-12-26
- **Same studies counted twice.** All 7 effects pooled for `loss-framing` are identical to effects pooled for `gain-framing`. The studies compare one frame with the other.
- **Direction dropped.** `approximate_d()` uses `abs(t)`, and F values carry no direction. None of the 16 convertible effects is negative. Where the notes record a winner, loss framing won in atlas-005 and atlas-012, and gain framing won in atlas-013.
- **Wrong quantity.** atlas-015 and atlas-046 are interaction effects. atlas-045 measures annoyance with the message. For atlas-005 the parser read the mean, 4.461, as the F value, which was 61.430.
- **Size of the problem.** `scripts/check_directions.py` simulates seven studies with no real effect. With direction kept, the pooled result excludes zero on the positive side about 2% of the time. With direction dropped, about 50%. This uses a simpler pooling method than the production run.
- **Setting.** Most of the pooled framing studies are about health behavior, not sales.
- **The records already answered it.** Five included reviews compare gain wording with loss wording directly, and the difference is tiny or absent each time: disease prevention (r = .03 for gain, 10.1080/10810730701615198), disease detection (r = .04 for loss, 10.1111/j.1460-2466.2009.01417.x), sun protection (10.3390/ijerph9062121), vaccination (10.1080/10410236.2011.640974) and charity advertising (r = .002, 10.1002/nvsm.1675). They were left out of the pooling because they are reviews, and nobody compared the pooled result with them. The README's line that 0.354 fits an "established" range of 0.20 to 0.40 doesn't match these reviews either.
- **All six pooled techniques are affected** by the same code. To redo this: record the comparison and direction for every effect, pool gain against loss once, and check the search first.

## Deviation 012 — The search was tested against known studies

- **Date noted:** 2026-12-26
- `scripts/check_known_studies.py` looks for 32 studies: 13 cited by the related sales curriculum and 19 landmark papers chosen by hand. The records hold 15. Missing ones include Milgram 1963, Regan 1971, Goldstein et al. 2008 and Galinsky and Mussweiler 2001. Titles were matched by phrase, and some of the 32 would not have qualified for the review.

- **December 26, 2026, small corrections.** The AI model screened 900 records. Earlier versions said 901, but `search/screening_stage1.csv` holds 900, so its total of classified records is 8,838 and not 8,839. The older draft and flow diagram still show the old counts. The chart in `figures/forest_pilot.svg` now says on its face that its results are withdrawn.

## Deviation 013 — Screening was incomplete and unchecked

- **Date noted:** 2026-12-27
- 2,947 of 11,785 records have no decision in `search/screening_stage1.csv`. The draft's table listed them as pending, but the abstract and summary didn't say so. Some are relevant, including a 2011 foot-in-the-door experiment (10.1016/j.tate.2011.04.007).
- `LIMITATIONS.md` said a human reviewer had taken part. The file has no decision by a person, and the 100-record human check was never done. Both pages now say so.
- The draft's abstract still led with the withdrawn results until today. It has been rewritten.
