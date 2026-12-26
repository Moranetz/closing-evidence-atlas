# closing-evidence-atlas

I went looking for real experiments behind 39 sales-closing techniques. My first answer was wrong. This is the list, the search, the code and a log of each mistake.

**Don't cite any number from the 2026 results.** The pooled effect sizes are withdrawn, and so is the claim that 15 techniques had never been tested.

## What went wrong

**I searched in the wrong language.** I used the names salespeople use. Researchers call mirroring "verbal mimicry", so its experiments never came up. A second search found direct tests of mirroring ([Jacob et al. 2011](https://doi.org/10.1016/j.jretconser.2010.11.006)), bracketing ([Ames and Mason 2015](https://doi.org/10.1037/pspi0000016)) and the puppy-dog close ([Levine et al. 2018](https://doi.org/10.1093/jeea/jvx051)). The bracketing paper had been in my records all along, filed under another technique.

**I counted the same studies twice.** All seven effects behind "loss framing works" are also behind "gain framing works". Those studies compare one with the other, so both can't win. Five reviews already in my records had compared them directly and found almost no difference.

**My code threw away the direction.** It turned every result positive, whichever side won. I tested that on made-up studies with no effect in them, and it found an effect about half the time.

**I checked the search last.** I should have started with studies I knew existed and confirmed the search could find them. When I finally did, it had 15 of 32.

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
- [The search records](search/): 11,785 papers from seven public databases, with the reason each was kept or dropped.
- [The screening rules](search/inclusion_criteria.md), if you want to run a better version.

## How it was done

The search ran on May 10, 2026 across PubMed, OpenAlex, Crossref, Semantic Scholar, arXiv, OSF Registrations and ClinicalTrials.gov. Simple rules dropped the obvious misses, and 6,710 low-scoring records were set aside without being read one by one. An AI model screened 901 titles and abstracts. That left 572 papers. No person has checked a sample of its decisions yet, so treat them as unverified.

I didn't register the plan anywhere, and earlier versions of this page wrongly said "pre-registered". I also didn't search the paid databases (Scopus, Web of Science, PsycInfo) or papers in other languages. More in [LIMITATIONS.md](LIMITATIONS.md).

The full draft in [manuscript/atlas_v0.1.md](manuscript/atlas_v0.1.md) predates the corrections. I've left it up so you can compare.

## What would fix it

1. Search with researchers' words, and prove the search finds known studies before trusting it.
2. Record what was compared and which side won, for every result.
3. Have a person check the screening.

If you know an experiment I missed, open an issue with the link.

Code is MIT. The list and data are CC-BY-4.0.
