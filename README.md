# closing-evidence-atlas

An empty search can be a fact about your vocabulary.

Salespeople call it mirroring. Researchers call it verbal mimicry, and they had already run the experiment. I searched for 39 closing techniques using the sales names, collected 11,785 records, and reported that 15 had never been tested. At least three had. One of those papers was in my records the whole time, filed under a different technique.

The numbers failed separately. My code dropped the minus signs, so a technique that backfired counted as one that worked. Fed made-up studies with no effect in them, it found one about half the time. Those results are withdrawn, and the scripts that expose both problems are here to run.

When I finally tested the search on 32 studies I knew existed, it had 15. "Sweetening the Till", a 2002 paper, was one it missed. Eight techniques still have nothing beside them, and I can't tell you whether nobody tested them or I still don't know what the tests are called.

**Don't cite any number from the 2026 results.** The pooled effect sizes are withdrawn, and so is the claim that 15 techniques had never been tested.

## What went wrong

**I searched in the wrong language.** A second search found direct tests of mirroring ([Jacob et al. 2011](https://doi.org/10.1016/j.jretconser.2010.11.006)), bracketing ([Ames and Mason 2015](https://doi.org/10.1037/pspi0000016)) and the puppy-dog close ([Levine et al. 2018](https://doi.org/10.1093/jeea/jvx051)). The bracketing paper was the misfiled one.

**I counted the same studies twice.** All seven effects behind "loss framing works" are also behind "gain framing works". Those studies compare one with the other, so both can't win. Five reviews already in my records had compared them directly and found almost no difference.

**My code threw away the direction.** It turned every result positive, whichever side won.

**I checked the search last.** I should have started with studies I knew existed and confirmed the search could find them.

Every change is dated in [PROTOCOL_DEVIATIONS.md](PROTOCOL_DEVIATIONS.md). Two scripts let you see the problems yourself:

```bash
python3 scripts/check_directions.py      # invents an effect from nothing
python3 scripts/check_known_studies.py   # known studies the search missed
```

## Where the 15 stand now

| Result of the second search | Techniques |
| --- | --- |
| Direct test found | mirroring, bracketing, puppy-dog close |
| Tested for trust, not sales | alternative-choice close |
| A related idea was tested | trial close, accusation audit, reverse-objection |
| Nothing found yet | summary close, Ben Franklin close, sharp-angle close, mutual close plan, multi-threading, isolate-the-objection, SPIN implication, SPIN need-payoff |

"Nothing found yet" doesn't mean untested. The second search used one database, and an AI model read the titles and abstracts. The sources are in [results/second_search_2026-12.tsv](results/second_search_2026-12.tsv).

## What you can use

- [The 39 techniques](taxonomy/techniques.md), with who teaches each one and how it's supposed to work.
- [The search records](search/): 11,785 papers from seven public databases, with the reason each screened one was kept or dropped.
- [The screening rules](search/inclusion_criteria.md), if you want to run a better version.

## How it was done

The search ran on May 10, 2026 across PubMed, OpenAlex, Crossref, Semantic Scholar, arXiv, OSF Registrations and ClinicalTrials.gov. Simple rules dropped the obvious misses, and 6,710 low-scoring records were set aside without being read one by one. An AI model screened 900 titles and abstracts and kept 572. No person has checked a sample of its decisions yet, so treat them as unverified. The last 2,947 records, a quarter of the total, were never screened. The first one in the file is a foot-in-the-door experiment.

I didn't register the plan anywhere, and earlier versions of this page wrongly said "pre-registered". I also didn't search the paid databases (Scopus, Web of Science, PsycInfo) or papers in other languages. More in [LIMITATIONS.md](LIMITATIONS.md).

The full draft in [manuscript/atlas_v0.1.md](manuscript/atlas_v0.1.md) predates the corrections. I've left it up so you can compare.

## What would fix it

1. Search with researchers' words, and prove the search finds known studies before trusting it.
2. Record what was compared and which side won, for every result.
3. Have a person check the screening.

If you know an experiment I missed, open an issue with the link.

Code is MIT. The list and data are CC-BY-4.0.
