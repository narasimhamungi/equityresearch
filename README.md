# J&J initiation: what the market pays for pharma

[![CI](https://github.com/narasimhamungi/jnj-initiation-report/actions/workflows/ci.yml/badge.svg)](https://github.com/narasimhamungi/jnj-initiation-report/actions/workflows/ci.yml)

An initiation-of-coverage report on Johnson & Johnson: [REPORT.md](REPORT.md). The usual ending is a rating and a target price. Here every standard valuation method fails its own fitness test (the DCF is 82% terminal value, two sourced precedents sit 2.6x apart, the pharma comps span 3.0x), so the report values the one segment that passes, MedTech, and asks what the market is already paying for the rest.

The answer is about 9.0x revenue for Innovative Medicine, roughly twice the pharma peer median. The rating is NO CALL because two of four stated gates fail, and the report names them.

Scenario inputs are sourced to J&J's FY2025 results, the 2026 IRA effective dates and the 27 July 2026 talc 8-K. Three items sit outside the numbers and are disclosed on every run: the $5.5bn talc cash, acquisition spend (modelled buybacks run about 2.3x actual because the sweep has no M&A line), and equity-compensation issuance.

Built on [sec-three-statement-model](https://github.com/narasimhamungi/sec-three-statement-model) (SEC XBRL statements and forecast) and [dcf-comps-valuation](https://github.com/narasimhamungi/dcf-comps-valuation) (DCF, comps, precedents, sum-of-the-parts). The Python package is `equityresearch`.

[![One-page overview](docs/overview.png)](docs/overview.pdf)

## What it found

**1. The market implicitly prices Innovative Medicine near 9.0x revenue.** MedTech is the
only structurally fit leg (peer spread 1.5x against a 2.0x bar). Subtracting its EV range
from J&J's enterprise value leaves 8.4x–9.3x revenue for Innovative Medicine, against a
pharma peer range of 3.4x–8.6x. Above the peer **median** at every mark; above every
**peer** unless MedTech is worth more than 4.48x, the 84th percentile of its own peer
range. The conclusion is stated with that boundary, not without it.

**2. Wide pharma dispersion is one company.** Eli Lilly trades at 16.1x revenue. Adding
Amgen at 6.6x *tightens* the set. So the peer group is one company away from usable, and
the claim names it rather than asserting sector-wide heterogeneity.

**3. Adding peers cannot establish that heterogeneity.** Adding Lilly and Amgen widens
the min/max spread from 2.5x to 4.7x, but that statistic is **monotonic in sample size**
,  it widens whatever you add, including draws from a single distribution. Simulated from
one tight lognormal, mean spread runs 1.7x at four peers, 1.9x at six, 2.2x at ten. The
sector-wide claim is registered UNSUPPORTED and the thesis does not use it; the narrower
claim in finding 2 is supported and is used.

**4. The 2.0x disqualification bar is not scale-free.** At four peers with the observed
dispersion, pure sampling exceeds it 68% of the time. The fitness verdicts still stand , 
both legs use four peers, so the monotonicity cancels, but the threshold should not be
quoted as a clean test.

**5. Two silent data hazards decide the revenue trend.** J&J's fiscal years end on the
Sunday nearest 31 December, so FY2020–FY2022 closed in early January; keyed by calendar
year, each lands a year late and FY2022 collides with FY2023, dropping an entire fiscal
year across every line item with nothing failing. Separately, SEC's `companyconcept`
endpoint returns HTTP 200 with zero facts for tags that `companyfacts` populates, which
would reduce one peer to a single usable field per year. Trellis handles both, with
tests; J&J's derived revenue CAGR is **4.58%** (3.34% with calendar-year keying).

## Recommendation

**NO CALL.** Two of four gates fail. `anchor`: the SOTP's MedTech leg is structurally
fit, but it reaches 36% of revenue against an 80% bar, anchoring a rating on it would
price the other 64% by assumption and report the result as though it had been valued.
`robustness`: the peer-max comparison flips inside MedTech's own peer range. A rating
issued here would restate the uncertainty with a number written over it.

The thesis rests at the level of its weakest link, **inferred**, and the report says so.

## The report

**[REPORT.md](REPORT.md)** is the initiation report itself, industry and competitive
position, forecast, valuation, catalysts, risks, thesis and recommendation. The findings
below are its headline results.

## What is in it

| Module | What it does |
|---|---|
| `scenarios.py` | Bull/Base/Bear as **time-varying driver schedules**, not flat ±X% tilts. A patent cliff is a dated event; a flat driver can only say "permanently worse". |
| `segment_bridge.py` | Growth is stated per **segment**; the consolidated driver is derived from those paths with weights recomputed each year. Mix shift falls out rather than being assumed. |
| `shares.py` | Diluted weighted-average share count from XBRL. Not available upstream, Trellis's schema has no share count and ValuationLab uses the provider's basic figure. |
| `market_implied.py` | Backs the one fit leg out of market capitalisation to find what the market implicitly pays for the rest, with a solved **flip point** for where the conclusion reverses. |
| `scenario_valuation.py` | Bridges scenario forecasts to the DCF and **decomposes the spread** into explicit-period and terminal-value channels. |
| `dispersion.py` | Scale-free dispersion statistics and a leave-one-out, because the measure used upstream cannot test the claim made with it. |
| `claims.py` | Every material claim tiered Demonstrated / Inferred / Assumed / Unsupported with its source, and a gate that stops an unsupported claim entering the thesis. |
| `recommendation.py` | Issues a rating only when stated gates pass; otherwise **NO CALL**, naming the gate. |

181 tests. Every module was mutation-tested, deliberately broken to confirm the tests
catch it; the two surviving mutations are documented where they sit.

## Run it

```bash
pip install -e ".[dev]"          # pulls Trellis at v0.2.0
python -m pytest tests -q

export TRELLIS_USER_AGENT="you@example.com"
export VALUATIONLAB_PATH=/path/to/valuationlab

python scripts/run_report.py          # the full report
python scripts/run_implied.py         # market-implied multiple and flip point
python scripts/check_dispersion.py --live
python scripts/run_scenarios.py --checklist   # what is still unsourced
python scripts/build_overview.py      # rebuild docs/overview.pdf (offline)
```

## What is not here

The report's own list is [§8 of REPORT.md](REPORT.md#8-what-this-report-does-not-contain):
talc cash, acquisition spend, equity-compensation issuance, a scenario-level DCF, and
primary research. One code-level gap sits here rather than there:

Peer multiples in `run_implied.py` are **copied** from ValuationLab's printed output
rather than imported, because that repo exposes its sum-of-the-parts as stdout. They go
stale silently if its snapshots refresh; the script says so in its own output. The fix is
a return value in ValuationLab.
