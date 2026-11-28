"""Build the one-page overview (docs/overview.pdf, docs/overview.png).

The market-implied multiples and the flip point are recomputed with equityresearch's own
functions, using the leg inputs in scripts/run_implied.py and the diluted share count
stated in REPORT.md (fetching it again needs SEC EDGAR). Scenario growth, the rating gates
and the Lilly multiple are read from REPORT.md.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

from _page import BAD, BLUE, GOOD, INK, INK2, M, ORANGE, YELLOW, Page

ROOT = Path(__file__).resolve().parents[1]
REPO_URL = "github.com/narasimhamungi/jnj-initiation-report"


def load_run_implied():
    sys.path.insert(0, str(ROOT / "src"))
    spec = importlib.util.spec_from_file_location("run_implied", ROOT / "scripts" / "run_implied.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def num(s: str) -> float:
    return float(s.replace("−", "-").replace("+", "").replace("%", ""))


def main() -> None:
    ri = load_run_implied()
    from equityresearch.market_implied import crossover, implied_residual

    rep = (ROOT / "REPORT.md").read_text(encoding="utf-8")
    shares = float(re.search(r"Diluted shares ([\d,]+)", rep).group(1).replace(",", ""))
    res = implied_residual(market_cap=ri.PRICE * shares, net_debt=ri.NET_DEBT, fit_leg=ri.MEDTECH,
                           residual_leg=ri.INNOVATIVE_MEDICINE, consolidated_revenue=ri.CONSOLIDATED_REVENUE)
    flip = crossover(res)
    im = ri.INNOVATIVE_MEDICINE
    lilly = float(re.search(r"Eli Lilly trades at\s+([\d.]+)x", rep).group(1))

    scen = {}
    for name in ("Bear", "Base", "Bull"):
        row = re.search(rf"^\| {name} \|(.+)\|$", rep, re.M).group(1).split("|")
        scen[name] = [num(c.strip().strip("*")) for c in row]
    years = re.search(r"^\| \| (FY26.*?) \| 5y CAGR \|$", rep, re.M).group(1).split(" | ")
    eps = re.search(r"FY2030 EPS: \*\*\$([\d.]+) / \$([\d.]+) / \$([\d.]+)\*\*", rep).groups()
    gates = re.findall(r"^\| `(\w+)` \| (\*\*FAIL\*\*|pass)(?: [-—] (.+?))? \|$", rep, re.M)
    rating = re.search(r"\*\*Rating: ([A-Z ]+)\*\*", rep).group(1)

    p = Page("J&J initiation: what the market pays for pharma",
             "An initiation-of-coverage report on J&J. Every standard valuation method fails its own fitness test, "
             "so the report values the one segment that passes (MedTech) and asks what the market is already "
             "paying for the rest. The rating is issued only if stated gates pass.")
    y = p.flow(["SEC financials\n(Trellis)", "Segment scenarios,\ndated drivers", "Method tests\n(ValuationLab)",
                "Market-implied\npharma multiple", "Claims register", "Rating gates"], p.y0 + 2)
    mid = next(pt for pt in res.points if pt.fit_label == "mid")
    fails = sum(g[1] != "pass" for g in gates)
    y = p.tiles([(f"{mid.residual_multiple:.1f}x", "EV/revenue the market implies\nfor Innovative Medicine"),
                 (f"{im.peer_multiple_median:.1f}x", "pharma peer median\n(PFE, MRK, ABBV, BMY)"),
                 (f"{flip.fit_multiple:.2f}x", "MedTech mark at which 'above\nevery pharma peer' flips"),
                 (rating, f"{fails} of {len(gates)} rating gates fail")], y + 5)

    ax = p.chart(M + 34, y + 12, 148, 34, "Innovative Medicine EV/revenue: market-implied vs pharma peers, x",
                 grid="x")
    ax.axvspan(im.peer_multiple_low, im.peer_multiple_high, color="#9cc4f2", alpha=0.45, lw=0)
    ax.axvline(im.peer_multiple_median, color=BLUE, lw=1.2)
    ax.text(im.peer_multiple_median + 0.15, 2.75, f"peer median {im.peer_multiple_median:.1f}x", ha="left",
            va="center", fontsize=6, color=BLUE)
    ax.text((im.peer_multiple_low + im.peer_multiple_high) / 2, -0.75,
            f"pharma peer range {im.peer_multiple_low:.1f}-{im.peer_multiple_high:.1f}x", ha="center",
            fontsize=6, color=INK2)
    for i, pt in enumerate(res.points):
        ax.scatter(pt.residual_multiple, i, color=ORANGE, s=30, zorder=3)
        ax.text(pt.residual_multiple + 0.25, i, f"{pt.residual_multiple:.1f}x", va="center", fontsize=6.3)
    ax.scatter(lilly, 2.75, marker="D", color=INK2, s=16, zorder=3)
    ax.text(lilly - 0.3, 2.75, f"Eli Lilly {lilly:.1f}x, not in the four-peer set", ha="right", va="center",
            fontsize=5.8, color=INK2)
    ax.set_yticks(range(3), [f"MedTech at peer {pt.fit_label}" for pt in res.points], fontsize=6.4)
    ax.set_ylim(3.1, -1.1)
    ax.set_xlim(0, lilly * 1.12)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)

    y2 = y + 12 + 34 + 16
    ax2 = p.chart(M, y2, 84, 40, "Revenue growth by scenario, %")
    cols = {"Bear": ORANGE, "Base": INK2, "Bull": BLUE}
    for name, vals in scen.items():
        ax2.plot(range(len(years)), vals[:-1], marker="o", ms=3.5, lw=1.8, color=cols[name])
        off = {"Bull": 0.35, "Base": -0.35, "Bear": 0.0}[name]
        ax2.text(len(years) - 1 + 0.15, vals[-2] + off, f"{name} {vals[-1]:+.2f}% CAGR", va="center", fontsize=6,
                 color=cols[name])
    ax2.axhline(0, color=INK2, lw=0.6)
    ax2.set_xticks(range(len(years)), years, fontsize=6.3)
    ax2.set_xlim(-0.3, len(years) + 1.4)

    p.heading("Rating gates", M + 104, y2 - 6, size=8)
    yy = p.table(M + 104, y2, [("Gate", 0, "l"), ("Result", 22, "l")],
                 [[g, "FAIL" if r != "pass" else "pass"] for g, r, _ in gates], row_h=5.2, size=6.6)
    reasons = [f"{g}: {why}" for g, r, why in gates if r != "pass" and why]
    yy = p.bullets(reasons, yy + 2, width=60, size=6.4, bullet=False, x=M + 104)
    p.bullets([f"FY2030 EPS, bear / base / bull: ${eps[0]} / ${eps[1]} / ${eps[2]}"], yy + 1, width=60,
              size=6.4, bullet=False, x=M + 104)

    y3 = y2 + 40 + 11
    y3 = p.bullets([
        (f"Subtracting MedTech's value from J&J's ${res.enterprise_value / 1e9:,.0f}bn enterprise value leaves "
         f"{min(pt.residual_multiple for pt in res.points):.1f}-{max(pt.residual_multiple for pt in res.points):.1f}x "
         f"revenue for Innovative Medicine, about twice the {im.peer_multiple_median:.1f}x peer median at every mark."),
        (f"'Above every pharma peer' holds only while MedTech is marked below {flip.fit_multiple:.2f}x, inside its own "
         "peer range, so the report states the weaker claim: above the median."),
        (f"Bull is {scen['Bull'][-1] - scen['Base'][-1]:.2f}pp of revenue CAGR above base once acquired growth is "
         "stripped out of MedTech; management's double-digit target is roughly twice the bull case."),
        "Pharma dispersion is one company: Eli Lilly at 16.1x. Adding Amgen tightens the set.",
    ], y3, width=128, size=7)
    p.footer(f"Implied multiples and the flip point recomputed with src/equityresearch/market_implied.py from the leg "
             f"inputs in scripts/run_implied.py and {shares:,.0f} diluted shares at ${ri.PRICE:.2f} (REPORT.md). "
             f"Scenarios, gates and the Lilly multiple read from REPORT.md. Built by scripts/build_overview.py. "
             f"{REPO_URL}", y3)
    p.save(ROOT / "docs")


if __name__ == "__main__":
    main()
